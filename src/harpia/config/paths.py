"""Canonical paths for Harpia's managed installation."""

from __future__ import annotations

import os
from pathlib import Path


def _fallback_managed_installation_path() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME")
    if config_home:
        return Path(config_home).expanduser() / "harpia"
    return Path.home() / ".config" / "harpia"


def managed_installation_path() -> Path:
    """Return Harpia's managed installation directory under platformdirs."""

    # The shell bootstrap must be usable before Harpia dependencies are
    # installed. The fallback mirrors platformdirs' Linux user-config policy;
    # an installed platformdirs remains authoritative whenever available.
    try:
        from platformdirs import user_config_path
    except ModuleNotFoundError:
        return _fallback_managed_installation_path()
    return Path(user_config_path("harpia", appauthor=False))


def virtual_environment_path() -> Path:
    """Return the future isolated Python environment path."""

    return managed_installation_path() / ".venv"
