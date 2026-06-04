"""Tests for EventBus."""

from flux.events import EventBus


def test_event_subscribe_emit():
    bus = EventBus()
    received = []
    bus.on("test", lambda data: received.append(data))
    bus.emit("test", {"value": 42})
    assert len(received) == 1
    assert received[0]["value"] == 42


def test_event_wildcard():
    bus = EventBus()
    received = []
    bus.on("step:*", lambda data: received.append(data))
    bus.emit("step:success", {"step": "a"})
    bus.emit("step:failed", {"step": "b"})
    assert len(received) == 2


def test_event_unsubscribe():
    bus = EventBus()
    received = []
    handler = lambda data: received.append(data)
    bus.on("test", handler)
    bus.emit("test", {})
    bus.off("test", handler)
    bus.emit("test", {})
    assert len(received) == 1


def test_event_clear():
    bus = EventBus()
    bus.on("test", lambda d: None)
    bus.clear()
    assert len(bus._handlers) == 0
