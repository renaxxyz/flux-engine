"""Tests for Context."""

from flux.context import Context


def test_context_get_set():
    ctx = Context()
    ctx.set("key", "value")
    assert ctx.get("key") == "value"


def test_context_default():
    ctx = Context()
    assert ctx.get("missing", "default") == "default"


def test_context_contains():
    ctx = Context({"a": 1})
    assert "a" in ctx
    assert "b" not in ctx


def test_context_update():
    ctx = Context()
    ctx.update({"a": 1, "b": 2})
    assert ctx.get("a") == 1
    assert ctx.get("b") == 2


def test_context_item_access():
    ctx = Context({"x": 10})
    assert ctx["x"] == 10
    ctx["y"] = 20
    assert ctx["y"] == 20


def test_context_to_dict():
    ctx = Context({"a": 1, "b": 2})
    d = ctx.to_dict()
    assert d == {"a": 1, "b": 2}


def test_context_metadata():
    ctx = Context()
    ctx.set_metadata("run_id", "abc123")
    assert ctx.get_metadata("run_id") == "abc123"
