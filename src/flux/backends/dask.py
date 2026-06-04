"""Dask distributed execution backend."""

from __future__ import annotations

from typing import Any, Optional

from flux.context import Context
from flux.executor import Executor
from flux.step import Step, StepResult, StepStatus


class DaskExecutor(Executor):
    """Execute steps using Dask distributed.

    Args:
        address: Dask scheduler address. None for local cluster.
        num_workers: Number of Dask workers.
    """

    def __init__(self, address: Optional[str] = None, num_workers: int = 4) -> None:
        self.address = address
        self.num_workers = num_workers
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from dask.distributed import Client
            except ImportError:
                raise ImportError("Dask distributed required: pip install dask[distributed]")
            if self.address:
                self._client = Client(self.address)
            else:
                self._client = Client(n_workers=self.num_workers)
        return self._client

    def execute_step(self, step: Step, context: Context) -> StepResult:
        client = self._get_client()
        future = client.submit(step.execute, context)
        return future.result()

    def execute_parallel(self, steps: list[Step], context: Context) -> list[StepResult]:
        client = self._get_client()
        futures = [client.submit(step.execute, context) for step in steps]
        return [f.result() for f in futures]

    def shutdown(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
