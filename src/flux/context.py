"""Shared execution context for pipeline steps."""

from __future__ import annotations

import threading
from typing import Any, Optional


class Context:
    """Thread-safe shared context passed to all pipeline steps.

    Stores step outputs and shared state. Steps read dependency
    outputs from the context and write their own results back.
    """

    def __init__(self, initial: Optional[dict[str, Any]] = None) -> None:
        self._data: dict[str, Any] = initial or {}
        self._lock = threading.Lock()
        self._metadata: dict[str, Any] = {
            "pipeline_name": None,
            "run_id": None,
            "start_time": None,
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from the context."""
        with self._lock:
            return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a value in the context."""
        with self._lock:
            self._data[key] = value

    def update(self, data: dict[str, Any]) -> None:
        """Bulk update context values."""
        with self._lock:
            self._data.update(data)

    def has(self, key: str) -> bool:
        """Check if key exists."""
        with self._lock:
            return key in self._data

    def keys(self) -> list[str]:
        """Get all keys."""
        with self._lock:
            return list(self._data.keys())

    def to_dict(self) -> dict[str, Any]:
        """Export context as dictionary."""
        with self._lock:
            return dict(self._data)

    def set_metadata(self, key: str, value: Any) -> None:
        """Set pipeline metadata."""
        self._metadata[key] = value

    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get pipeline metadata."""
        return self._metadata.get(key, default)

    def __contains__(self, key: str) -> bool:
        return self.has(key)

    def __getitem__(self, key: str) -> Any:
        with self._lock:
            return self._data[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.set(key, value)

    def __repr__(self) -> str:
        return f"Context(keys={list(self._data.keys())})"
