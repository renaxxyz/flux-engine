"""Pipeline execution monitoring."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from flux.step import StepResult


@dataclass
class StepMetrics:
    """Metrics for a single step."""
    name: str
    duration: float = 0.0
    status: str = "PENDING"
    attempts: int = 0
    start_time: float = 0.0
    end_time: float = 0.0


class PipelineMonitor:
    """Tracks pipeline execution metrics."""

    def __init__(self) -> None:
        self._pipeline_name: str = ""
        self._run_id: str = ""
        self._start_time: float = 0.0
        self._end_time: float = 0.0
        self._step_metrics: dict[str, StepMetrics] = {}

    def start(self, pipeline_name: str, run_id: str) -> None:
        """Record pipeline start."""
        self._pipeline_name = pipeline_name
        self._run_id = run_id
        self._start_time = time.monotonic()

    def record_step(self, result: StepResult) -> None:
        """Record step execution metrics."""
        self._step_metrics[result.step_name] = StepMetrics(
            name=result.step_name,
            duration=result.duration,
            status=result.status.name,
            attempts=result.attempts,
        )

    def finish(self) -> None:
        """Record pipeline completion."""
        self._end_time = time.monotonic()

    @property
    def total_duration(self) -> float:
        if self._end_time:
            return self._end_time - self._start_time
        return time.monotonic() - self._start_time

    def summary(self) -> dict[str, Any]:
        """Get execution summary."""
        return {
            "pipeline": self._pipeline_name,
            "run_id": self._run_id,
            "total_duration": round(self.total_duration, 3),
            "steps": {
                name: {
                    "duration": round(m.duration, 3),
                    "status": m.status,
                    "attempts": m.attempts,
                }
                for name, m in self._step_metrics.items()
            },
        }
