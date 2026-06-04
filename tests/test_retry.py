"""Tests for RetryPolicy."""

from flux.retry import RetryPolicy


def test_retry_policy_defaults():
    rp = RetryPolicy()
    assert rp.max_retries == 3
    assert rp.backoff_factor == 1.0
    assert rp.max_delay == 60.0


def test_retry_delay_calculation():
    rp = RetryPolicy(backoff_factor=1.0, jitter=False)
    assert rp.get_delay(0) == 1.0
    assert rp.get_delay(1) == 2.0
    assert rp.get_delay(2) == 4.0


def test_retry_max_delay():
    rp = RetryPolicy(backoff_factor=100.0, max_delay=5.0, jitter=False)
    assert rp.get_delay(5) == 5.0


def test_retry_should_retry():
    rp = RetryPolicy(retryable_exceptions=(ValueError, TypeError))
    assert rp.should_retry(ValueError("test"))
    assert rp.should_retry(TypeError("test"))
    assert not rp.should_retry(RuntimeError("test"))


def test_retry_on_callback():
    called = []
    def on_retry(attempt, error):
        called.append((attempt, str(error)))
    
    rp = RetryPolicy(on_retry=on_retry)
    assert rp.on_retry is not None
