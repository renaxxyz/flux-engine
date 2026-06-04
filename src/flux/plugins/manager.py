"""Plugin discovery and management."""

from __future__ import annotations

import importlib
from pathlib import Path
from typing import Any, Optional


class PluginError(Exception):
    """Plugin loading error."""
    pass


class PluginManager:
    """Manages plugin discovery, loading, and lifecycle.

    Plugins are Python modules that expose a ``register()`` function
    which receives the pipeline builder.
    """

    def __init__(self) -> None:
        self._plugins: dict[str, Any] = {}
        self._loaded: set[str] = set()

    def discover(self, path: str | Path) -> list[str]:
        """Discover plugins in a directory.

        Args:
            path: Directory containing plugin modules.

        Returns:
            List of discovered plugin names.
        """
        plugin_dir = Path(path)
        if not plugin_dir.is_dir():
            return []

        discovered = []
        for f in plugin_dir.glob("*.py"):
            if f.name.startswith("_"):
                continue
            discovered.append(f.stem)
        return discovered

    def load(self, name: str, module_path: Optional[str] = None) -> Any:
        """Load a plugin by name.

        Args:
            name: Plugin name.
            module_path: Full module path (e.g., 'my_plugins.plugin_a').

        Returns:
            Loaded plugin module.

        Raises:
            PluginError: If loading fails.
        """
        if name in self._loaded:
            return self._plugins[name]

        try:
            path = module_path or name
            module = importlib.import_module(path)
            if hasattr(module, "register"):
                module.register(self)
            self._plugins[name] = module
            self._loaded.add(name)
            return module
        except Exception as e:
            raise PluginError(f"Failed to load plugin '{name}': {e}")

    def get(self, name: str) -> Any:
        """Get a loaded plugin."""
        return self._plugins.get(name)

    @property
    def loaded(self) -> list[str]:
        """List loaded plugin names."""
        return list(self._loaded)

    def unload_all(self) -> None:
        """Unload all plugins."""
        self._plugins.clear()
        self._loaded.clear()
