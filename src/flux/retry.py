"""Retry policies for step execution."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Optional, Type


@dataclass
class RetryPolicy:
    """Configurable retry policy with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts.
        backoff_factor: Multiplier for delay between retries.
        max_delay: Maximum delay in seconds.
        jitter: Add random jitter to prevent thundering herd.
        retryable_exceptions: Tuple of exception types to retry on.
        on_retry: Optional callback invoked on each retry.
    """
    max_retries: int = 3
    backoff_factor: float = 1.0
    max_delay: float = 60.0
    jitter: bool = True
    retryable_exceptions: tuple[Type[Exception], ...] = (Exception,)
    on_retry: Optional[Callable[[int, Exception], None]] = None
    _attempt_delays: list[float] = field(default_factory=list, init=False)

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for the given attempt number.

        Uses exponential backoff: delay = backoff_factor * (2 ** attempt)

        Args:
            attempt: Current attempt number (0-indexed).

        Returns:
            Delay in seconds.
        """
        delay = min(self.backoff_factor * (2 ** attempt), self.max_delay)
        if self.jitter:
            delay *= (0.5 + random.random())
        self._attempt_delays.append(delay)
        return delay

    def should_retry(self, exception: Exception) -> bool:
        """Check if the exception is retryable."""
        return isinstance(exception, self.retryable_exceptions)

    def __repr__(self) -> str:
        return (f"RetryPolicy(max_retries={self.max_retries}, "
                f"backoff={self.backoff_factor}, max_delay={self.max_delay})")
