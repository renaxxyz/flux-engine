"""Pipeline builder with fluent API."""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Optional

from flux.context import Context
from flux.dag import DAG
from flux.events import EventBus
from flux.executor import Executor, LocalExecutor
from flux.middleware import MiddlewareManager
from flux.monitor import PipelineMonitor
from flux.serializer import PipelineSerializer
from flux.state import StateStore
from flux.step import Step, StepResult, StepStatus


class PipelineError(Exception):
    """Pipeline execution error."""
    pass


class Pipeline:
    """Main pipeline builder with fluent API.

    Example::

        pipeline = Pipeline("my-pipeline") \
            .add(Step("fetch", fetch_data)) \
            .add(Step("process", process, depends_on=["fetch"])) \
            .add(Step("save", save, depends_on=["process"]))

        result = pipeline.run({"input": "data.csv"})
    """

    def __init__(self, name: str, description: str = "") -> None:
        self.name = name
        self.description = description
        self._steps: dict[str, Step] = {}
        self._dag = DAG()
        self._event_bus = EventBus()
        self._middleware = MiddlewareManager()
        self._state_store: Optional[StateStore] = None
        self._monitor = PipelineMonitor()
        self._run_id = uuid.uuid4().hex[:12]

    def add(self, step: Step) -> "Pipeline":
        """Add a step to the pipeline (fluent API).

        Args:
            step: Step to add.

        Returns:
            Self for chaining.

        Raises:
            ValueError: If step name already exists.
        """
        if step.name in self._steps:
            raise ValueError(f"Step '{step.name}' already exists in pipeline")

        self._steps[step.name] = step
        self._dag.add_node(step)

        for dep in step.depends_on:
            if dep not in self._steps:
                raise ValueError(f"Step '{step.name}' depends on unknown step '{dep}'")
            self._dag.add_edge(dep, step.name)

        return self

    def with_executor(self, executor: Executor) -> "Pipeline":
        """Set the execution backend."""
        self._executor = executor
        return self

    def with_middleware(self, middleware: "Middleware") -> "Pipeline":
        """Add middleware to the pipeline."""
        self._middleware.add(middleware)
        return self

    def with_state_store(self, store: StateStore) -> "Pipeline":
        """Set state persistence store."""
        self._state_store = store
        return self

    def on(self, event: str, callback: "Callable") -> "Pipeline":
        """Register an event callback."""
        self._event_bus.on(event, callback)
        return self

    @property
    def dag(self) -> DAG:
        """Get the underlying DAG."""
        return self._dag

    @property
    def steps(self) -> list[Step]:
        """Get all steps in insertion order."""
        return list(self._steps.values())

    def validate(self) -> list[str]:
        """Validate the pipeline and return any issues."""
        issues = self._dag.validate()
        if not self._steps:
            issues.append("Pipeline has no steps")
        return issues

    def run(
        self,
        initial: Optional[dict[str, Any]] = None,
        executor: Optional[Executor] = None,
        dry_run: bool = False,
    ) -> "PipelineResult":
        """Execute the pipeline.

        Args:
            initial: Initial context data.
            executor: Override execution backend.
            dry_run: If True, only validate without executing.

        Returns:
            PipelineResult with all step outputs.

        Raises:
            PipelineError: On validation or execution failure.
        """
        issues = self.validate()
        if issues:
            raise PipelineError(f"Validation failed: {issues}")

        if dry_run:
            return PipelineResult(self.name, self._run_id, {}, True)

        executor = executor or getattr(self, "_executor", LocalExecutor())
        context = Context(initial or {})
        context.set_metadata("pipeline_name", self.name)
        context.set_metadata("run_id", self._run_id)
        context.set_metadata("start_time", time.time())

        self._event_bus.emit("pipeline:start", {"name": self.name, "run_id": self._run_id})
        self._monitor.start(self.name, self._run_id)

        results: dict[str, StepResult] = {}
        execution_order = self._dag.execution_levels()

        for level in execution_order:
            steps = [self._steps[name] for name in level]
            self._middleware.before_level(level, context)

            if len(steps) == 1:
                step_results = [steps[0].execute(context)]
            else:
                step_results = executor.execute_parallel(steps, context)

            for result in step_results:
                results[result.step_name] = result
                self._monitor.record_step(result)

                if result.status == StepStatus.SUCCESS:
                    context.set(result.step_name, result.output)
                    self._event_bus.emit("step:success", {
                        "step": result.step_name,
                        "duration": result.duration,
                    })
                else:
                    self._event_bus.emit("step:failed", {
                        "step": result.step_name,
                        "error": str(result.error),
                    })
                    raise PipelineError(
                        f"Step '{result.step_name}' failed: {result.error}"
                    )

            self._middleware.after_level(level, context)

        self._event_bus.emit("pipeline:complete", {"name": self.name, "run_id": self._run_id})
        self._monitor.finish()

        if self._state_store:
            self._state_store.save(self._run_id, context.to_dict())

        return PipelineResult(self.name, self._run_id, results, False)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Pipeline":
        """Load pipeline from YAML file."""
        data = PipelineSerializer.load_yaml(path)
        return cls._from_dict(data)

    @classmethod
    def from_json(cls, path: str | Path) -> "Pipeline":
        """Load pipeline from JSON file."""
        data = PipelineSerializer.load_json(path)
        return cls._from_dict(data)

    @classmethod
    def _from_dict(cls, data: dict) -> "Pipeline":
        import importlib
        pipeline = cls(data.get("name", "unnamed"), data.get("description", ""))
        step_map: dict[str, Step] = {}

        for step_def in data.get("steps", []):
            module_path, func_name = step_def["func"].rsplit(".", 1)
            module = importlib.import_module(module_path)
            func = getattr(module, func_name)
            step = Step(
                name=step_def["name"],
                func=func,
                depends_on=step_def.get("depends_on", []),
                params=step_def.get("params", {}),
            )
            step_map[step.name] = step
            pipeline.add(step)

        return pipeline

    def __repr__(self) -> str:
        return f"Pipeline(name={self.name!r}, steps={len(self._steps)})"


class PipelineResult:
    """Result of a complete pipeline execution."""

    def __init__(
        self,
        pipeline_name: str,
        run_id: str,
        step_results: dict[str, StepResult],
        dry_run: bool,
    ) -> None:
        self.pipeline_name = pipeline_name
        self.run_id = run_id
        self.step_results = step_results
        self.dry_run = dry_run

    @property
    def success(self) -> bool:
        return all(r.status == StepStatus.SUCCESS for r in self.step_results.values())

    @property
    def failed_steps(self) -> list[str]:
        return [name for name, r in self.step_results.items() if r.status == StepStatus.FAILED]

    @property
    def total_duration(self) -> float:
        return sum(r.duration for r in self.step_results.values())

    def get(self, step_name: str) -> Any:
        """Get output of a specific step."""
        result = self.step_results.get(step_name)
        if result and result.status == StepStatus.SUCCESS:
            return result.output
        return None

    def summary(self) -> dict[str, Any]:
        """Get execution summary."""
        return {
            "pipeline": self.pipeline_name,
            "run_id": self.run_id,
            "success": self.success,
            "total_duration": round(self.total_duration, 3),
            "steps": {
                name: {
                    "status": r.status.name,
                    "duration": round(r.duration, 3),
                    "attempts": r.attempts,
                }
                for name, r in self.step_results.items()
            },
        }

    def __repr__(self) -> str:
        status = "SUCCESS" if self.success else "FAILED"
        return f"PipelineResult({self.pipeline_name}, {status}, {len(self.step_results)} steps)"
