"""Pipeline serialization to JSON and YAML."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class PipelineSerializer:
    """Serialize and deserialize pipeline definitions."""

    @staticmethod
    def load_json(path: str | Path) -> dict[str, Any]:
        """Load pipeline definition from JSON file."""
        with open(path, "r") as f:
            return json.load(f)

    @staticmethod
    def load_yaml(path: str | Path) -> dict[str, Any]:
        """Load pipeline definition from YAML file."""
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML is required: pip install pyyaml")
        with open(path, "r") as f:
            return yaml.safe_load(f)

    @staticmethod
    def to_json(pipeline_data: dict[str, Any], path: str | Path) -> None:
        """Save pipeline definition to JSON."""
        with open(path, "w") as f:
            json.dump(pipeline_data, f, indent=2)

    @staticmethod
    def to_yaml(pipeline_data: dict[str, Any], path: str | Path) -> None:
        """Save pipeline definition to YAML."""
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML is required: pip install pyyaml")
        with open(path, "w") as f:
            yaml.dump(pipeline_data, f, default_flow_style=False)
