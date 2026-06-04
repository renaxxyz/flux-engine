"""Middleware system for pre/post processing hooks."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Middleware(ABC):
    """Base middleware interface.

    Middleware can hook into level execution boundaries to add
    cross-cutting concerns like logging, validation, or resource management.
    """

    @abstractmethod
    def before_level(self, level: list[str], context: Any) -> None:
        """Called before a level of steps executes."""
        ...

    @abstractmethod
    def after_level(self, level: list[str], context: Any) -> None:
        """Called after a level of steps completes."""
        ...


class MiddlewareManager:
    """Manages middleware chain execution."""

    def __init__(self) -> None:
        self._middleware: list[Middleware] = []

    def add(self, middleware: Middleware) -> None:
        """Add middleware to the chain."""
        self._middleware.append(middleware)

    def before_level(self, level: list[str], context: Any) -> None:
        """Execute all before_level hooks."""
        for mw in self._middleware:
            mw.before_level(level, context)

    def after_level(self, level: list[str], context: Any) -> None:
        """Execute all after_level hooks in reverse order."""
        for mw in reversed(self._middleware):
            mw.after_level(level, context)


class LoggingMiddleware(Middleware):
    """Middleware that logs pipeline execution."""

    def __init__(self, logger: Any = None) -> None:
        import logging
        self.logger = logger or logging.getLogger("flux.middleware")

    def before_level(self, level: list[str], context: Any) -> None:
        self.logger.info(f"Executing level: {level}")

    def after_level(self, level: list[str], context: Any) -> None:
        self.logger.info(f"Completed level: {level}")


class TimingMiddleware(Middleware):
    """Middleware that tracks execution timing."""

    def __init__(self) -> None:
        self._times: dict[str, float] = {}

    def before_level(self, level: list[str], context: Any) -> None:
        import time
        for name in level:
            self._times[f"{name}:start"] = time.monotonic()

    def after_level(self, level: list[str], context: Any) -> None:
        import time
        for name in level:
            start = self._times.get(f"{name}:start", 0)
            self._times[name] = time.monotonic() - start

    def get_times(self) -> dict[str, float]:
        return {k: v for k, v in self._times.items() if ":start" not in k}
