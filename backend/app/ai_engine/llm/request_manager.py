"""
LLM Request Manager
--------------------
Bounds how many LLM HTTP calls are ever in flight at once, independently
of OCR/document processing concurrency, so a large batch of low-confidence
documents can't fire a burst of simultaneous provider requests and get
silently rate-limited (the exact failure mode this replaces - see
llm_classifier.py's previous bare `except Exception: return None`, which
swallowed 429s indistinguishably from every other failure).

Design
------
- A single dedicated `ThreadPoolExecutor` sized to
  `settings.LLM_MAX_CONCURRENT_REQUESTS` acts as BOTH the concurrency cap
  and the queue: submitting more calls than there are worker slots simply
  queues them in the executor's internal queue rather than dropping them
  or running them all at once. This is intentionally separate from
  whatever thread pool OCR/document processing uses - the two never share
  workers, so LLM throttling never blocks unrelated documents' OCR.
- `submit()` blocks the calling thread until a result or final failure is
  available. This is intentional given the existing synchronous
  architecture: an OCR worker thread waiting on its own document's LLM
  call does not block *other* OCR worker threads, which are free to keep
  processing other documents on their own threads the entire time.
- Every attempt (including intermediate retries) is logged with
  structured fields via loguru's `.bind()`, and every rate-limit (429)
  occurrence is additionally recorded in `RateLimitMonitor` for
  dashboards/alerting without needing to grep logs.
- Retry eligibility is decided by `classify_error()`, which works across
  all three current providers (OpenAI, Anthropic, Gemini) without
  importing any provider SDK's exception classes directly - it checks the
  generic `status_code`/`code` attribute the OpenAI and Anthropic SDKs
  both expose, then falls back to matching the exception's type name
  against known patterns (covers Gemini's google.api_core exceptions,
  whose class names like `ResourceExhausted`/`DeadlineExceeded` are
  stable across SDK versions even though their base classes differ from
  OpenAI/Anthropic's). This keeps the manager provider-agnostic and
  resilient to SDK version bumps, matching how `providers/__init__.py`
  already treats provider modules as an interchangeable, unimported-SDK
  tolerant interface.
"""
from __future__ import annotations

import random
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from typing import Callable, Optional

from loguru import logger


class LLMQueueTimeoutError(Exception):
    """
    Raised when a request waited longer than
    settings.LLM_QUEUE_WAIT_TIMEOUT_SECONDS for a result - covers time
    spent queued behind the concurrency cap AND time spent across
    retries/backoff, since from the caller's perspective both are just
    "how long am I willing to wait for this document's LLM result".
    Callers that already catch generic Exception (e.g.
    llm_classifier.classify_with_llm) handle this identically to any
    other failure - it exists as a distinct type mainly so tests and
    logs can tell "gave up waiting" apart from "provider said no".
    """


# ---------------------------------------------------------------------
# Error classification - decides retry eligibility across all providers
# ---------------------------------------------------------------------
RETRYABLE_CATEGORIES = {"rate_limit", "timeout", "server_error", "connection_error", "unknown"}
NON_RETRYABLE_CATEGORIES = {"auth_error", "invalid_request"}


def classify_error(exc: BaseException) -> str:
    """
    Returns one of: rate_limit, timeout, server_error, connection_error,
    auth_error, invalid_request, unknown.

    Unknown errors default to retryable (bounded by max_retries) rather
    than non-retryable - the whole point of this manager is to not lose
    a document's LLM fallback to a transient hiccup, and an unrecognized
    exception is far more likely to be a transient SDK/network quirk
    than a permanent one. Auth/invalid-request errors are explicitly
    excluded from that default since retrying those wastes time and
    quota on something that will never succeed.
    """
    status_code = getattr(exc, "status_code", None)
    if not isinstance(status_code, int):
        status_code = getattr(exc, "code", None)

    if isinstance(status_code, int):
        if status_code == 429:
            return "rate_limit"
        if 500 <= status_code < 600:
            return "server_error"
        if status_code in (401, 403):
            return "auth_error"
        if status_code in (400, 404, 422):
            return "invalid_request"

    name_lower = type(exc).__name__.lower()

    if any(s in name_lower for s in ("ratelimit", "resourceexhausted", "toomanyrequests")):
        return "rate_limit"
    if any(s in name_lower for s in ("timeout", "deadlineexceeded")):
        return "timeout"
    if any(s in name_lower for s in ("connection", "serviceunavailable")):
        return "connection_error"
    if "internalservererror" in name_lower:
        return "server_error"
    if any(s in name_lower for s in ("authentication", "unauthenticated", "permissiondenied")):
        return "auth_error"
    if any(s in name_lower for s in ("invalidargument", "badrequest", "invalidrequest")):
        return "invalid_request"

    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, ConnectionError):
        return "connection_error"

    return "unknown"


def is_retryable(category: str) -> bool:
    return category in RETRYABLE_CATEGORIES


# ---------------------------------------------------------------------
# Rate-limit monitoring
# ---------------------------------------------------------------------
class RateLimitMonitor:
    """Thread-safe counters for rate-limit occurrences, queryable for
    monitoring/alerting without needing an external metrics backend."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._counts: dict = defaultdict(int)
        self._last_seen: dict = {}

    def record(self, provider: str) -> None:
        with self._lock:
            self._counts[provider] += 1
            self._last_seen[provider] = time.time()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "counts_by_provider": dict(self._counts),
                "last_seen_by_provider": dict(self._last_seen),
                "total": sum(self._counts.values()),
            }

    def reset(self) -> None:
        with self._lock:
            self._counts.clear()
            self._last_seen.clear()


# ---------------------------------------------------------------------
# The manager
# ---------------------------------------------------------------------
class LLMRequestManager:
    def __init__(
        self,
        max_concurrent_requests: int,
        max_retries: int,
        backoff_base_seconds: float,
        backoff_max_seconds: float,
        queue_wait_timeout_seconds: Optional[float] = None,
    ) -> None:
        self._executor = ThreadPoolExecutor(
            max_workers=max(1, max_concurrent_requests),
            thread_name_prefix="llm-request",
        )
        self.max_retries = max_retries
        self.backoff_base_seconds = backoff_base_seconds
        self.backoff_max_seconds = backoff_max_seconds
        self.queue_wait_timeout_seconds = queue_wait_timeout_seconds
        self.rate_limit_monitor = RateLimitMonitor()

    def _backoff_delay(self, attempt: int) -> float:
        base = min(self.backoff_base_seconds * (2 ** (attempt - 1)), self.backoff_max_seconds)
        return base + random.uniform(0, base * 0.25)  # jitter avoids thundering-herd retries

    def _do_call_with_retry(
        self,
        call_fn: Callable[[], str],
        *,
        provider: str,
        model: str,
        document_id: Optional[int],
        job_id: Optional[int],
    ) -> str:
        attempt = 0
        started_at = time.time()
        log = logger.bind(provider=provider, model=model, document_id=document_id, job_id=job_id)

        while True:
            attempt += 1
            attempt_started = time.time()
            try:
                result = call_fn()
                elapsed = time.time() - attempt_started
                log.bind(
                    success=True,
                    retry_count=attempt - 1,
                    response_time_seconds=round(elapsed, 3),
                    total_response_time_seconds=round(time.time() - started_at, 3),
                ).info("llm_request_succeeded")
                return result

            except Exception as exc:  # noqa: BLE001 - classified immediately below, never silently swallowed
                category = classify_error(exc)
                elapsed = time.time() - attempt_started

                if category == "rate_limit":
                    self.rate_limit_monitor.record(provider)

                retryable = is_retryable(category) and attempt <= self.max_retries

                log.bind(
                    success=False,
                    retry_count=attempt - 1,
                    response_time_seconds=round(elapsed, 3),
                    failure_reason=str(exc)[:500],
                    failure_category=category,
                    will_retry=retryable,
                ).warning("llm_request_attempt_failed")

                if not retryable:
                    log.bind(
                        success=False,
                        retry_count=attempt - 1,
                        total_response_time_seconds=round(time.time() - started_at, 3),
                        failure_reason=str(exc)[:500],
                        failure_category=category,
                    ).error("llm_request_failed_final")
                    raise

                time.sleep(self._backoff_delay(attempt))

    def submit(
        self,
        call_fn: Callable[[], str],
        *,
        provider: str,
        model: str,
        document_id: Optional[int] = None,
        job_id: Optional[int] = None,
    ) -> str:
        """
        Queues `call_fn` for execution under the manager's global
        concurrency cap and blocks until a result or final failure is
        available. `call_fn` should be a zero-arg callable (e.g.
        `lambda: provider_module.call(prompt=..., model=..., api_key=..., timeout=...)`).
        """
        future = self._executor.submit(
            self._do_call_with_retry,
            call_fn,
            provider=provider,
            model=model,
            document_id=document_id,
            job_id=job_id,
        )
        try:
            return future.result(timeout=self.queue_wait_timeout_seconds)
        except FutureTimeoutError as exc:
            logger.bind(provider=provider, model=model, document_id=document_id, job_id=job_id).error(
                "llm_request_queue_timeout"
            )
            raise LLMQueueTimeoutError(
                f"LLM request for provider={provider!r} did not complete within "
                f"{self.queue_wait_timeout_seconds}s (queueing + retries)"
            ) from exc

    def get_rate_limit_stats(self) -> dict:
        return self.rate_limit_monitor.snapshot()

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait)


def _build_default_manager() -> LLMRequestManager:
    from app.config import settings

    return LLMRequestManager(
        max_concurrent_requests=settings.LLM_MAX_CONCURRENT_REQUESTS,
        max_retries=settings.LLM_MAX_RETRIES,
        backoff_base_seconds=settings.LLM_RETRY_BACKOFF_BASE_SECONDS,
        backoff_max_seconds=settings.LLM_RETRY_BACKOFF_MAX_SECONDS,
        queue_wait_timeout_seconds=settings.LLM_QUEUE_WAIT_TIMEOUT_SECONDS,
    )


# Process-wide singleton - the executor and rate-limit counters MUST be
# shared across every call site to actually enforce a global concurrency
# cap and produce meaningful monitoring numbers. Import this, don't
# construct your own LLMRequestManager.
llm_request_manager = _build_default_manager()
