"""Event bus for reactive pipeline monitoring."""

from __future__ import annotations

import threading
from collections import defaultdict
from typing import Any, Callable


class EventBus:
    """Publish-subscribe event system for pipeline events.

    Supports wildcard subscriptions with ``*`` pattern.
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._lock = threading.Lock()

    def on(self, event: str, callback: Callable[[dict[str, Any]], None]) -> None:
        """Subscribe to an event.

        Args:
            event: Event name (e.g., 'step:success', 'pipeline:*').
            callback: Handler function receiving event data dict.
        """
        with self._lock:
            self._handlers[event].append(callback)

    def off(self, event: str, callback: Callable) -> None:
        """Unsubscribe from an event."""
        with self._lock:
            if event in self._handlers:
                self._handlers[event] = [h for h in self._handlers[event] if h != callback]

    def emit(self, event: str, data: dict[str, Any] | None = None) -> None:
        """Emit an event to all subscribers.

        Args:
            event: Event name.
            data: Event payload.
        """
        data = data or {}
        data["event"] = event

        with self._lock:
            handlers = list(self._handlers.get(event, []))
            # Check wildcard subscriptions
            parts = event.split(":")
            if len(parts) > 1:
                wildcard = f"{parts[0]}:*"
                handlers.extend(self._handlers.get(wildcard, []))
            handlers.extend(self._handlers.get("*", []))

        for handler in handlers:
            try:
                handler(data)
            except Exception:
                pass  # Don't let handler errors break pipeline

    def clear(self) -> None:
        """Remove all handlers."""
        with self._lock:
            self._handlers.clear()
