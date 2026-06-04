"""Tests for Step."""

import pytest
from flux.step import Step, StepResult, StepStatus
from flux.context import Context
from flux.retry import RetryPolicy


def test_step_creation():
    s = Step("test", lambda ctx: 42)
    assert s.name == "test"
    assert s.status == StepStatus.PENDING


def test_step_empty_name():
    with pytest.raises(ValueError):
        Step("", lambda: None)


def test_step_not_callable():
    with pytest.raises(TypeError):
        Step("bad", "not_callable")


def test_step_execute_no_deps():
    s = Step("add", lambda ctx: 1 + 1)
    ctx = Context()
    result = s.execute(ctx)
    assert result.status == StepStatus.SUCCESS
    assert result.output == 2


def test_step_execute_with_context():
    def fetch(ctx):
        return {"data": [1, 2, 3]}
    
    s = Step("fetch", fetch)
    ctx = Context()
    result = s.execute(ctx)
    assert result.output == {"data": [1, 2, 3]}


def test_step_execute_failure():
    def fail(ctx):
        raise ValueError("boom")
    
    s = Step("fail", fail)
    ctx = Context()
    result = s.execute(ctx)
    assert result.status == StepStatus.FAILED
    assert isinstance(result.error, ValueError)


def test_step_retry_on_failure():
    attempt = [0]
    
    def flaky(ctx):
        attempt[0] += 1
        if attempt[0] < 3:
            raise RuntimeError("not yet")
        return "done"
    
    policy = RetryPolicy(max_retries=3, backoff_factor=0.01)
    s = Step("flaky", flaky, retry_policy=policy)
    ctx = Context()
    result = s.execute(ctx)
    assert result.status == StepStatus.SUCCESS
    assert result.attempts == 3


def test_step_result():
    r = StepResult("test", StepStatus.SUCCESS, output=42, duration=0.5)
    assert r.step_name == "test"
    assert r.status == StepStatus.SUCCESS
    assert r.output == 42


def test_step_is_complete():
    s = Step("test", lambda ctx: 1)
    assert not s.is_complete
    s.status = StepStatus.SUCCESS
    assert s.is_complete


def test_step_repr():
    s = Step("my_step", lambda ctx: None)
    assert "my_step" in repr(s)
