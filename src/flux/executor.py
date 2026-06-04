"""Execution backends for running pipeline steps."""

from __future__ import annotations

import concurrent.futures
import time
from abc import ABC, abstractmethod
from typing import Any, Optional

from flux.context import Context
from flux.step import Step, StepResult


class Executor(ABC):
    """Base executor interface."""

    @abstractmethod
    def execute_step(self, step: Step, context: Context) -> StepResult:
        """Execute a single step."""
        ...

    @abstractmethod
    def execute_parallel(self, steps: list[Step], context: Context) -> list[StepResult]:
        """Execute multiple steps in parallel."""
        ...

    def shutdown(self) -> None:
        """Cleanup resources."""
        pass


class LocalExecutor(Executor):
    """Sequential local executor. Runs steps one at a time."""

    def execute_step(self, step: Step, context: Context) -> StepResult:
        return step.execute(context)

    def execute_parallel(self, steps: list[Step], context: Context) -> list[StepResult]:
        return [step.execute(context) for step in steps]


class ParallelExecutor(Executor):
    """Thread/process pool executor for parallel step execution.

    Args:
        max_workers: Maximum concurrent workers.
        use_processes: Use process pool instead of thread pool.
    """
    def __init__(self, max_workers: int = 4, use_processes: bool = False) -> None:
        self.max_workers = max_workers
        self.use_processes = use_processes
        self._pool: Optional[concurrent.futures.Executor] = None

    def _get_pool(self) -> concurrent.futures.Executor:
        if self._pool is None:
            if self.use_processes:
                self._pool = concurrent.futures.ProcessPoolExecutor(self.max_workers)
            else:
                self._pool = concurrent.futures.ThreadPoolExecutor(self.max_workers)
        return self._pool

    def execute_step(self, step: Step, context: Context) -> StepResult:
        return step.execute(context)

    def execute_parallel(self, steps: list[Step], context: Context) -> list[StepResult]:
        pool = self._get_pool()
        futures = {pool.submit(step.execute, context): step for step in steps}
        results: list[StepResult] = []
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
        return results

    def shutdown(self) -> None:
        if self._pool:
            self._pool.shutdown(wait=True)
            self._pool = None
