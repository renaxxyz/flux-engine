"""State persistence for pipeline execution."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional


class StateStore:
    """Persistent state store for saving/resuming pipeline execution.

    Args:
        path: Directory to store state files.
    """

    def __init__(self, path: str | Path = ".flux/state") -> None:
        self._path = Path(path)
        self._path.mkdir(parents=True, exist_ok=True)

    def save(self, run_id: str, data: dict[str, Any]) -> None:
        """Save pipeline state."""
        state_file = self._path / f"{run_id}.json"
        with open(state_file, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def load(self, run_id: str) -> Optional[dict[str, Any]]:
        """Load pipeline state."""
        state_file = self._path / f"{run_id}.json"
        if state_file.exists():
            with open(state_file, "r") as f:
                return json.load(f)
        return None

    def list_runs(self) -> list[str]:
        """List all saved run IDs."""
        return [f.stem for f in self._path.glob("*.json")]

    def delete(self, run_id: str) -> bool:
        """Delete a saved state."""
        state_file = self._path / f"{run_id}.json"
        if state_file.exists():
            state_file.unlink()
            return True
        return False
