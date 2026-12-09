"""Canonical paths for Harpia's managed installation."""

from __future__ import annotations

import os
from pathlib import Path


def _fallback_managed_installation_path() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME")
    if config_home:
        return Path(config_home).expanduser() / "harpia"
    return Path.home() / ".config" / "harpia"


def _fallback_user_data_path() -> Path:
    data_home = os.environ.get("XDG_DATA_HOME")
    if data_home:
        return Path(data_home).expanduser() / "harpia"
    return Path.home() / ".local" / "share" / "harpia"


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


def user_data_path() -> Path:
    """Return Harpia's platform-resolved durable user data directory."""

    try:
        from platformdirs import user_data_path as platform_user_data_path
    except ModuleNotFoundError:
        return _fallback_user_data_path()
    return Path(platform_user_data_path("harpia", appauthor=False))


def secret_directory_path() -> Path:
    """Return the durable directory for Harpia credentials."""

    return user_data_path() / "secrets"


def coordination_index_path() -> Path:
    """Return the durable central coordination index path."""

    return user_data_path() / "coordination-index.yml"


def paths_overlap(first: Path, second: Path) -> bool:
    """Return whether two resolved paths share either storage domain."""

    try:
        first_resolved = first.expanduser().resolve(strict=False)
        second_resolved = second.expanduser().resolve(strict=False)
        return (
            first_resolved == second_resolved
            or first_resolved.is_relative_to(second_resolved)
            or second_resolved.is_relative_to(first_resolved)
        )
    except (OSError, RuntimeError, ValueError):
        # An unresolvable path cannot be proven safe for destructive lifecycle
        # operations, so callers must fail closed.
        return True


def virtual_environment_path() -> Path:
    """Return the future isolated Python environment path."""

    return managed_installation_path() / ".venv"
