"""Ray distributed execution backend."""

from __future__ import annotations

from typing import Optional

from flux.context import Context
from flux.executor import Executor
from flux.step import Step, StepResult


class RayExecutor(Executor):
    """Execute steps using Ray.

    Args:
        num_cpus: Number of CPUs for Ray cluster.
    """

    def __init__(self, num_cpus: Optional[int] = None) -> None:
        self.num_cpus = num_cpus
        self._initialized = False

    def _init_ray(self) -> None:
        if not self._initialized:
            try:
                import ray
            except ImportError:
                raise ImportError("Ray required: pip install ray")
            if not ray.is_initialized():
                ray.init(num_cpus=self.num_cpus)
            self._initialized = True

    def execute_step(self, step: Step, context: Context) -> StepResult:
        self._init_ray()
        import ray
        remote_execute = ray.remote(step.execute)
        return ray.get(remote_execute.remote(context))

    def execute_parallel(self, steps: list[Step], context: Context) -> list[StepResult]:
        self._init_ray()
        import ray
        futures = [ray.remote(step.execute).remote(context) for step in steps]
        return ray.get(futures)

    def shutdown(self) -> None:
        if self._initialized:
            import ray
            ray.shutdown()
            self._initialized = False
