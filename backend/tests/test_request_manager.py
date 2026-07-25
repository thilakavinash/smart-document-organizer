import threading
import time

import pytest

from app.ai_engine.llm.request_manager import (
    LLMQueueTimeoutError,
    LLMRequestManager,
    classify_error,
    is_retryable,
)


# ---------------------------------------------------------------------
# Fake exceptions mimicking the real SDKs' shape without requiring the
# actual openai/anthropic/google-generativeai packages installed.
# ---------------------------------------------------------------------
class FakeStatusError(Exception):
    def __init__(self, message: str, status_code: int):
        super().__init__(message)
        self.status_code = status_code


class FakeRateLimitError(Exception):
    """Mimics google.api_core.exceptions.ResourceExhausted's naming."""


class ResourceExhausted(Exception):
    pass


class DeadlineExceeded(Exception):
    pass


class PermissionDenied(Exception):
    pass


class InvalidArgument(Exception):
    pass


# ---------------------------------------------------------------------
# classify_error / is_retryable
# ---------------------------------------------------------------------
class TestClassifyError:
    def test_status_code_429_is_rate_limit(self):
        assert classify_error(FakeStatusError("rate limited", 429)) == "rate_limit"

    def test_status_code_500_is_server_error(self):
        assert classify_error(FakeStatusError("boom", 503)) == "server_error"

    def test_status_code_401_is_auth_error(self):
        assert classify_error(FakeStatusError("nope", 401)) == "auth_error"

    def test_status_code_400_is_invalid_request(self):
        assert classify_error(FakeStatusError("bad", 400)) == "invalid_request"

    def test_gemini_resource_exhausted_is_rate_limit(self):
        assert classify_error(ResourceExhausted("quota")) == "rate_limit"

    def test_gemini_deadline_exceeded_is_timeout(self):
        assert classify_error(DeadlineExceeded("slow")) == "timeout"

    def test_gemini_permission_denied_is_auth_error(self):
        assert classify_error(PermissionDenied("no")) == "auth_error"

    def test_gemini_invalid_argument_is_invalid_request(self):
        assert classify_error(InvalidArgument("bad")) == "invalid_request"

    def test_stdlib_timeout_error_is_timeout(self):
        assert classify_error(TimeoutError("slow")) == "timeout"

    def test_stdlib_connection_error_is_connection_error(self):
        assert classify_error(ConnectionError("dropped")) == "connection_error"

    def test_unrecognized_exception_defaults_to_unknown_and_retryable(self):
        category = classify_error(ValueError("something weird"))
        assert category == "unknown"
        assert is_retryable(category) is True

    def test_auth_and_invalid_request_are_not_retryable(self):
        assert is_retryable("auth_error") is False
        assert is_retryable("invalid_request") is False

    def test_rate_limit_timeout_server_connection_are_retryable(self):
        for category in ("rate_limit", "timeout", "server_error", "connection_error"):
            assert is_retryable(category) is True


# ---------------------------------------------------------------------
# Fixture: a fresh manager per test, always shut down after
# ---------------------------------------------------------------------
@pytest.fixture
def manager():
    mgr = LLMRequestManager(
        max_concurrent_requests=2,
        max_retries=3,
        backoff_base_seconds=0.01,  # fast for tests
        backoff_max_seconds=0.05,
        queue_wait_timeout_seconds=5.0,
    )
    yield mgr
    mgr.shutdown(wait=True)


# ---------------------------------------------------------------------
# Successful requests
# ---------------------------------------------------------------------
class TestSuccessfulRequests:
    def test_successful_call_returns_result_with_no_retries(self, manager):
        calls = []

        def fake_call():
            calls.append(1)
            return "hello"

        result = manager.submit(fake_call, provider="claude", model="claude-sonnet-4-6")
        assert result == "hello"
        assert len(calls) == 1


# ---------------------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------------------
class TestRateLimiting:
    def test_rate_limit_error_is_retried_and_recorded(self, manager):
        attempts = {"count": 0}

        def flaky_call():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise FakeStatusError("rate limited", 429)
            return "recovered"

        result = manager.submit(flaky_call, provider="gemini", model="gemini-1.5-flash")
        assert result == "recovered"
        assert attempts["count"] == 2

        stats = manager.get_rate_limit_stats()
        assert stats["counts_by_provider"]["gemini"] == 1
        assert stats["total"] == 1

    def test_rate_limit_stats_reset(self, manager):
        def always_rate_limited():
            raise FakeStatusError("rate limited", 429)

        with pytest.raises(FakeStatusError):
            manager.submit(always_rate_limited, provider="openai", model="gpt-4o-mini")

        assert manager.get_rate_limit_stats()["total"] > 0
        manager.rate_limit_monitor.reset()
        assert manager.get_rate_limit_stats()["total"] == 0


# ---------------------------------------------------------------------
# Retries (general)
# ---------------------------------------------------------------------
class TestRetries:
    def test_retries_then_succeeds_within_attempt_limit(self, manager):
        attempts = {"count": 0}

        def flaky_call():
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise FakeStatusError("server error", 503)
            return "ok"

        result = manager.submit(flaky_call, provider="claude", model="claude-sonnet-4-6")
        assert result == "ok"
        assert attempts["count"] == 3

    def test_exhausts_retries_and_raises_final_exception(self, manager):
        attempts = {"count": 0}

        def always_fails():
            attempts["count"] += 1
            raise FakeStatusError("still down", 503)

        with pytest.raises(FakeStatusError):
            manager.submit(always_fails, provider="claude", model="claude-sonnet-4-6")

        # max_retries=3 -> 1 initial attempt + 3 retries = 4 total attempts
        assert attempts["count"] == 4

    def test_non_retryable_auth_error_fails_immediately_no_retry(self, manager):
        attempts = {"count": 0}

        def auth_fails():
            attempts["count"] += 1
            raise FakeStatusError("bad key", 401)

        with pytest.raises(FakeStatusError):
            manager.submit(auth_fails, provider="openai", model="gpt-4o-mini")

        assert attempts["count"] == 1  # no retries at all

    def test_non_retryable_invalid_request_fails_immediately(self, manager):
        attempts = {"count": 0}

        def bad_request():
            attempts["count"] += 1
            raise InvalidArgument("malformed prompt")

        with pytest.raises(InvalidArgument):
            manager.submit(bad_request, provider="gemini", model="gemini-1.5-flash")

        assert attempts["count"] == 1


# ---------------------------------------------------------------------
# Timeout handling
# ---------------------------------------------------------------------
class TestTimeoutHandling:
    def test_timeout_error_is_retried(self, manager):
        attempts = {"count": 0}

        def slow_then_fast():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise TimeoutError("took too long")
            return "eventually"

        result = manager.submit(slow_then_fast, provider="openai", model="gpt-4o-mini")
        assert result == "eventually"
        assert attempts["count"] == 2

    def test_overall_queue_wait_timeout_raises_distinct_error(self):
        mgr = LLMRequestManager(
            max_concurrent_requests=1,
            max_retries=0,
            backoff_base_seconds=0.01,
            backoff_max_seconds=0.01,
            queue_wait_timeout_seconds=0.05,  # very tight budget
        )
        try:
            def too_slow():
                time.sleep(0.5)
                return "too late"

            with pytest.raises(LLMQueueTimeoutError):
                mgr.submit(too_slow, provider="claude", model="claude-sonnet-4-6")
        finally:
            mgr.shutdown(wait=True)  # let the slow background call actually finish before teardown


# ---------------------------------------------------------------------
# Semaphore / concurrency behavior
# ---------------------------------------------------------------------
class TestConcurrencyControl:
    def test_never_exceeds_max_concurrent_requests(self):
        max_concurrent = 2
        mgr = LLMRequestManager(
            max_concurrent_requests=max_concurrent,
            max_retries=0,
            backoff_base_seconds=0.01,
            backoff_max_seconds=0.01,
            queue_wait_timeout_seconds=10.0,
        )
        in_flight = {"current": 0, "peak": 0}
        lock = threading.Lock()

        def tracked_call():
            with lock:
                in_flight["current"] += 1
                in_flight["peak"] = max(in_flight["peak"], in_flight["current"])
            time.sleep(0.1)
            with lock:
                in_flight["current"] -= 1
            return "done"

        try:
            threads = [
                threading.Thread(
                    target=lambda: mgr.submit(tracked_call, provider="claude", model="m")
                )
                for _ in range(6)
            ]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=10)

            assert in_flight["peak"] <= max_concurrent
        finally:
            mgr.shutdown(wait=True)


# ---------------------------------------------------------------------
# Queued requests - more submissions than concurrency slots all complete
# ---------------------------------------------------------------------
class TestQueueing:
    def test_more_requests_than_concurrency_all_eventually_complete(self):
        mgr = LLMRequestManager(
            max_concurrent_requests=2,
            max_retries=0,
            backoff_base_seconds=0.01,
            backoff_max_seconds=0.01,
            queue_wait_timeout_seconds=10.0,
        )
        results = []
        lock = threading.Lock()

        def make_call(n):
            def _call():
                time.sleep(0.02)
                return f"result-{n}"
            return _call

        try:
            threads = []
            for i in range(10):
                def worker(idx=i):
                    r = mgr.submit(make_call(idx), provider="claude", model="m")
                    with lock:
                        results.append(r)
                t = threading.Thread(target=worker)
                threads.append(t)
                t.start()
            for t in threads:
                t.join(timeout=10)

            assert len(results) == 10
            assert set(results) == {f"result-{i}" for i in range(10)}
        finally:
            mgr.shutdown(wait=True)
