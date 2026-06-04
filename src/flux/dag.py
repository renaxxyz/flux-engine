"""Directed Acyclic Graph for dependency resolution."""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Iterator

from flux.step import Step


class CycleDetectedError(Exception):
    """Raised when a cycle is detected in the DAG."""
    pass


class DAG:
    """Directed Acyclic Graph for resolving step execution order.

    Supports topological sorting, cycle detection, and
    level-based parallel execution planning.
    """

    def __init__(self) -> None:
        self._nodes: dict[str, Step] = {}
        self._edges: dict[str, set[str]] = defaultdict(set)
        self._reverse_edges: dict[str, set[str]] = defaultdict(set)

    def add_node(self, step: Step) -> None:
        """Add a step as a node."""
        self._nodes[step.name] = step

    def add_edge(self, from_step: str, to_step: str) -> None:
        """Add a dependency edge (from_step must run before to_step)."""
        self._edges[from_step].add(to_step)
        self._reverse_edges[to_step].add(from_step)

    @property
    def nodes(self) -> list[Step]:
        """Get all steps."""
        return list(self._nodes.values())

    def get_step(self, name: str) -> Step:
        """Get step by name."""
        return self._nodes[name]

    def predecessors(self, name: str) -> set[str]:
        """Get all steps that must run before this one."""
        return self._reverse_edges.get(name, set())

    def successors(self, name: str) -> set[str]:
        """Get all steps that run after this one."""
        return self._edges.get(name, set())

    def topological_sort(self) -> list[str]:
        """Return steps in topological order.

        Raises:
            CycleDetectedError: If a cycle exists.
        """
        in_degree: dict[str, int] = {n: 0 for n in self._nodes}
        for node in self._nodes:
            for successor in self._edges.get(node, set()):
                in_degree[successor] = in_degree.get(successor, 0) + 1

        queue = deque(n for n, d in in_degree.items() if d == 0)
        result: list[str] = []

        while queue:
            node = queue.popleft()
            result.append(node)
            for successor in self._edges.get(node, set()):
                in_degree[successor] -= 1
                if in_degree[successor] == 0:
                    queue.append(successor)

        if len(result) != len(self._nodes):
            remaining = set(self._nodes.keys()) - set(result)
            raise CycleDetectedError(f"Cycle detected involving: {remaining}")

        return result

    def execution_levels(self) -> list[list[str]]:
        """Group steps into parallel execution levels.

        Steps in the same level have no dependencies on each other
        and can run concurrently.

        Returns:
            List of levels, each containing step names.
        """
        levels: list[list[str]] = []
        completed: set[str] = set()
        remaining = set(self._nodes.keys())

        while remaining:
            level = []
            for name in remaining:
                deps = self._reverse_edges.get(name, set())
                if deps.issubset(completed):
                    level.append(name)
            if not level:
                raise CycleDetectedError("Cannot determine execution levels")
            levels.append(sorted(level))
            completed.update(level)
            remaining -= set(level)

        return levels

    def validate(self) -> list[str]:
        """Validate the DAG and return any issues."""
        issues: list[str] = []
        for step in self._nodes.values():
            for dep in step.depends_on:
                if dep not in self._nodes:
                    issues.append(f"Step '{step.name}' depends on unknown step '{dep}'")
        try:
            self.topological_sort()
        except CycleDetectedError as e:
            issues.append(str(e))
        return issues

    def __len__(self) -> int:
        return len(self._nodes)

    def __contains__(self, name: str) -> bool:
        return name in self._nodes

    def __iter__(self) -> Iterator[Step]:
        return iter(self._nodes.values())
