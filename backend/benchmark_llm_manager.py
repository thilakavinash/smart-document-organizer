"""
Benchmark: LLM Request Manager vs. direct unthrottled provider calls.

This is a SYNTHETIC benchmark using a fake provider that simulates a
realistic rate-limit ceiling (configurable below) - it does not call any
real LLM API, so it costs nothing to run and produces the same numbers
every time modulo simulated network jitter. It exists to let you verify
the manager's behavior with real, reproducible numbers on your own
machine, not to claim specific production accuracy/throughput figures
for your actual Gemini/Claude/OpenAI quota, which this script has no
way of knowing.

Run:
    python benchmark_llm_manager.py

Scenario simulated: a batch of documents all needing LLM fallback at
once (the exact situation that triggered silent failures before - see
the id=19-23 database dump earlier in this conversation), fired with
unlimited concurrency ("before") vs. through LLMRequestManager
("after").
"""
from __future__ import annotations

import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from app.ai_engine.llm.request_manager import LLMRequestManager, classify_error


# ---------------------------------------------------------------------
# Simulated provider: real per-call latency, and returns a 429-shaped
# error once more than SIMULATED_RATE_LIMIT_CEILING calls are in flight
# at the same instant - modeling a real provider's concurrent-request
# quota rather than a request/minute quota, since that's the failure
# mode diagnosed earlier (a burst of simultaneous calls, not a slow
# drip over a minute).
# ---------------------------------------------------------------------
SIMULATED_RATE_LIMIT_CEILING = 2
SIMULATED_CALL_LATENCY_SECONDS = (0.15, 0.35)  # realistic-ish API latency range


class SimulatedRateLimitError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.status_code = 429


class _FakeProviderState:
    def __init__(self):
        self.lock = threading.Lock()
        self.in_flight = 0
        self.total_calls = 0
        self.total_rate_limited = 0


def make_fake_provider_call(state: _FakeProviderState):
    def _call() -> str:
        with state.lock:
            state.in_flight += 1
            state.total_calls += 1
            over_limit = state.in_flight > SIMULATED_RATE_LIMIT_CEILING

        try:
            if over_limit:
                with state.lock:
                    state.total_rate_limited += 1
                raise SimulatedRateLimitError("simulated 429: too many concurrent requests")

            time.sleep(random.uniform(*SIMULATED_CALL_LATENCY_SECONDS))
            return '{"document_type": "Unclassified", "confidence": 0.5, "reasoning": "sim"}'
        finally:
            with state.lock:
                state.in_flight -= 1

    return _call


@dataclass
class BenchmarkResult:
    label: str
    total_documents: int
    succeeded: int
    failed: int
    total_retries: int
    wall_clock_seconds: float
    rate_limit_events: int

    @property
    def success_rate(self) -> float:
        return round(100 * self.succeeded / self.total_documents, 1)

    @property
    def throughput_docs_per_sec(self) -> float:
        return round(self.total_documents / self.wall_clock_seconds, 2)

    def print_summary(self) -> None:
        print(f"\n--- {self.label} ---")
        print(f"  Documents:            {self.total_documents}")
        print(f"  Succeeded:            {self.succeeded} ({self.success_rate}%)")
        print(f"  Failed:               {self.failed}")
        print(f"  Rate-limit events:    {self.rate_limit_events}")
        print(f"  Total retries:        {self.total_retries}")
        print(f"  Wall clock:           {self.wall_clock_seconds:.2f}s")
        print(f"  Throughput:           {self.throughput_docs_per_sec} docs/sec")


# ---------------------------------------------------------------------
# BEFORE: direct calls, unlimited concurrency (mirrors the old
# `provider.call(...)` invoked straight from N OCR worker threads with
# no LLM-specific concurrency cap - a bare `except Exception: return None`
# means a rate-limited call just silently disappears as a failure).
# ---------------------------------------------------------------------
def run_before(num_documents: int, ocr_concurrency: int) -> BenchmarkResult:
    state = _FakeProviderState()
    call_fn = make_fake_provider_call(state)
    succeeded = 0
    failed = 0

    started = time.time()
    with ThreadPoolExecutor(max_workers=ocr_concurrency) as executor:
        futures = [executor.submit(call_fn) for _ in range(num_documents)]
        for future in as_completed(futures):
            try:
                future.result()
                succeeded += 1
            except Exception:
                failed += 1  # exactly what the old bare `except Exception: return None` did
    elapsed = time.time() - started

    return BenchmarkResult(
        label="BEFORE (direct calls, no concurrency limit, no retry)",
        total_documents=num_documents,
        succeeded=succeeded,
        failed=failed,
        total_retries=0,
        wall_clock_seconds=elapsed,
        rate_limit_events=state.total_rate_limited,
    )


# ---------------------------------------------------------------------
# AFTER: routed through LLMRequestManager (concurrency cap + retry).
# ---------------------------------------------------------------------
def run_after(num_documents: int, ocr_concurrency: int, manager: LLMRequestManager) -> BenchmarkResult:
    state = _FakeProviderState()
    succeeded = 0
    failed = 0
    total_retries = 0
    retries_lock = threading.Lock()

    def submit_one():
        nonlocal succeeded, failed, total_retries
        call_fn = make_fake_provider_call(state)
        attempts_before = state.total_calls
        try:
            manager.submit(call_fn, provider="gemini", model="gemini-1.5-flash")
            with retries_lock:
                succeeded += 1
        except Exception:
            with retries_lock:
                failed += 1

    started = time.time()
    # Simulate OCR's own thread pool firing LLM fallbacks concurrently -
    # the manager's internal executor is what actually throttles these,
    # independent of this outer pool's size.
    with ThreadPoolExecutor(max_workers=ocr_concurrency) as executor:
        futures = [executor.submit(submit_one) for _ in range(num_documents)]
        for future in as_completed(futures):
            future.result()
    elapsed = time.time() - started

    return BenchmarkResult(
        label="AFTER (LLMRequestManager: capped concurrency + retry/backoff)",
        total_documents=num_documents,
        succeeded=succeeded,
        failed=failed,
        total_retries=max(0, state.total_calls - num_documents),
        wall_clock_seconds=elapsed,
        rate_limit_events=state.total_rate_limited,
    )


def main():
    num_documents = 20
    ocr_concurrency = 6  # mirrors the OCR thread pool concurrency mentioned earlier

    print("=" * 70)
    print(f"Simulated batch: {num_documents} documents needing LLM fallback")
    print(f"Simulated provider tolerates {SIMULATED_RATE_LIMIT_CEILING} concurrent requests")
    print(f"OCR-side concurrency (fires LLM calls): {ocr_concurrency}")
    print("=" * 70)

    before = run_before(num_documents, ocr_concurrency)
    before.print_summary()

    manager = LLMRequestManager(
        max_concurrent_requests=2,
        max_retries=3,
        backoff_base_seconds=0.05,  # small for a fast local benchmark; production default is 2.0s
        backoff_max_seconds=0.5,
        queue_wait_timeout_seconds=30.0,
    )
    try:
        after = run_after(num_documents, ocr_concurrency, manager)
    finally:
        manager.shutdown(wait=True)
    after.print_summary()

    print("\n" + "=" * 70)
    print("COMPARISON")
    print("=" * 70)
    print(f"  Success rate:  {before.success_rate}%  ->  {after.success_rate}%")
    print(f"  Failed docs:   {before.failed}  ->  {after.failed}")
    print(
        f"  Wall clock:    {before.wall_clock_seconds:.2f}s  ->  {after.wall_clock_seconds:.2f}s "
        f"(manager trades some speed for reliability by design)"
    )
    print(f"  Total retries: {before.total_retries}  ->  {after.total_retries}")
    print(
        "\nNote: backoff_base_seconds above is set artificially low (0.05s) so this "
        "benchmark finishes in a few seconds locally. Production uses "
        "settings.LLM_RETRY_BACKOFF_BASE_SECONDS (default 2.0s) - real retry timing "
        "will be slower than shown here, trading latency for not burning through "
        "provider rate-limit windows."
    )


if __name__ == "__main__":
    main()
