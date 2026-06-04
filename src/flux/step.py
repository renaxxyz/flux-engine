"""Step abstraction for pipeline tasks."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, Optional

from flux.retry import RetryPolicy


class StepStatus(Enum):
    """Execution status of a pipeline step."""
    PENDING = auto()
    RUNNING = auto()
    SUCCESS = auto()
    FAILED = auto()
    SKIPPED = auto()
    RETRYING = auto()


@dataclass
class StepResult:
    """Result of a step execution."""
    step_name: str
    status: StepStatus
    output: Any = None
    error: Optional[Exception] = None
    duration: float = 0.0
    attempts: int = 1
    metadata: dict = field(default_factory=dict)


@dataclass
class Step:
    """A single task unit in a pipeline.

    Args:
        name: Unique step identifier.
        func: Callable to execute.
        depends_on: List of step names this step depends on.
        retry_policy: Retry configuration for failures.
        params: Additional parameters passed to func.
        timeout: Maximum execution time in seconds.
        description: Human-readable description.
    """
    name: str
    func: Callable[..., Any]
    depends_on: list[str] = field(default_factory=list)
    retry_policy: Optional[RetryPolicy] = None
    params: dict[str, Any] = field(default_factory=dict)
    timeout: Optional[float] = None
    description: str = ""
    _id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    _status: StepStatus = StepStatus.PENDING

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Step name cannot be empty")
        if not callable(self.func):
            raise TypeError(f"Step func must be callable, got {type(self.func)}")

    @property
    def status(self) -> StepStatus:
        return self._status

    @status.setter
    def status(self, value: StepStatus) -> None:
        self._status = value

    @property
    def is_ready(self) -> bool:
        """Check if step is ready to execute (pending)."""
        return self._status == StepStatus.PENDING

    @property
    def is_complete(self) -> bool:
        """Check if step has finished (success or failed)."""
        return self._status in (StepStatus.SUCCESS, StepStatus.FAILED, StepStatus.SKIPPED)

    def execute(self, context: "Context") -> StepResult:
        """Execute this step with the given context.

        Args:
            context: Shared execution context.

        Returns:
            StepResult with output or error.
        """
        import time
        self._status = StepStatus.RUNNING
        start = time.monotonic()
        attempts = 0
        last_error = None

        policy = self.retry_policy or RetryPolicy(max_retries=1)

        for attempt in range(policy.max_retries):
            attempts = attempt + 1
            try:
                import inspect
                sig = inspect.signature(self.func)
                params = list(sig.parameters.keys())

                if len(params) == 0:
                    output = self.func()
                elif len(params) == 1:
                    output = self.func(context)
                else:
                    dep_outputs = {d: context.get(d) for d in self.depends_on}
                    output = self.func(context, **dep_outputs, **self.params)

                duration = time.monotonic() - start
                self._status = StepStatus.SUCCESS
                return StepResult(
                    step_name=self.name,
                    status=StepStatus.SUCCESS,
                    output=output,
                    duration=duration,
                    attempts=attempts,
                )
            except Exception as e:
                last_error = e
                if attempt < policy.max_retries - 1:
                    self._status = StepStatus.RETRYING
                    delay = policy.get_delay(attempt)
                    time.sleep(delay)
                continue

        duration = time.monotonic() - start
        self._status = StepStatus.FAILED
        return StepResult(
            step_name=self.name,
            status=StepStatus.FAILED,
            error=last_error,
            duration=duration,
            attempts=attempts,
        )

    def __repr__(self) -> str:
        return f"Step(name={self.name!r}, status={self._status.name}, deps={self.depends_on})"
