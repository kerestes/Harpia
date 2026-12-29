"""Dependency-light path selection for supported platform implementations."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Protocol


class PlatformPaths(Protocol):
    def managed_root(self) -> Path: ...
    def data_root(self) -> Path: ...
    def coordination_index(self, data_root: Path | None = None) -> Path: ...
    def external_launcher(self, name: str) -> Path: ...
    def environment(self, root: Path) -> Path: ...
    def interpreter(self, environment: Path) -> Path: ...
    def config(self, root: Path) -> Path: ...
    def launcher(self, root: Path, name: str) -> Path: ...


class LinuxPaths:
    def managed_root(self) -> Path:
        try:
            from platformdirs import user_config_path
        except ModuleNotFoundError:
            config_home = os.environ.get("XDG_CONFIG_HOME")
            base = (
                Path(config_home).expanduser()
                if config_home
                else Path.home() / ".config"
            )
            return base / "harpia"
        return Path(user_config_path("harpia", appauthor=False))

    def data_root(self) -> Path:
        try:
            from platformdirs import user_data_path
        except ModuleNotFoundError:
            data_home = os.environ.get("XDG_DATA_HOME")
            base = (
                Path(data_home).expanduser()
                if data_home
                else Path.home() / ".local" / "share"
            )
            return base / "harpia"
        return Path(user_data_path("harpia", appauthor=False))

    def secrets(self, data_root: Path | None = None) -> Path:
        return (self.data_root() if data_root is None else data_root) / "secrets"

    def coordination_index(self, data_root: Path | None = None) -> Path:
        root = self.data_root() if data_root is None else data_root
        return root / "coordination-index.yml"

    def external_launcher(self, name: str) -> Path:
        return Path(os.path.abspath(os.path.expanduser(f"~/.local/bin/{name}")))

    def environment(self, root: Path) -> Path:
        return root / ".venv"

    def interpreter(self, environment: Path) -> Path:
        return environment / "bin" / "python"

    def config(self, root: Path) -> Path:
        return root / "config.yml"

    def launcher(self, root: Path, name: str) -> Path:
        return root / "bin" / name


def select_platform_paths(platform: str | None = None) -> PlatformPaths:
    """Select an implemented platform, refusing all others."""
    platform = sys.platform if platform is None else platform
    if platform.startswith("linux"):
        return LinuxPaths()
    if platform == "win32":
        from .windows_paths import WindowsPaths

        return WindowsPaths()
    raise NotImplementedError(f"No path implementation for platform: {platform}")


def legacy_platform_paths() -> PlatformPaths:
    """Select supported paths; retain legacy paths for other platforms."""
    if sys.platform.startswith("linux") or sys.platform == "win32":
        return select_platform_paths()
    return LinuxPaths()
