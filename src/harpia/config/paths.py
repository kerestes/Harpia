"""Canonical paths for Harpia's managed installation."""

from __future__ import annotations

from pathlib import Path

from .platform_paths import legacy_platform_paths as LinuxPaths
from .platform_paths import LinuxPaths as LinuxPathImplementation


def managed_installation_path() -> Path:
    """Return Harpia's managed installation directory under platformdirs."""

    # The shell bootstrap must be usable before Harpia dependencies are
    # installed. The fallback mirrors platformdirs' Linux user-config policy;
    # an installed platformdirs remains authoritative whenever available.
    return LinuxPaths().managed_root()


def user_data_path() -> Path:
    """Return Harpia's platform-resolved durable user data directory."""

    return LinuxPaths().data_root()


def secret_directory_path() -> Path:
    """Return the durable directory for Harpia credentials."""

    paths = LinuxPaths()
    if not isinstance(paths, LinuxPathImplementation):
        raise NotImplementedError("Windows credential storage is not implemented")
    return paths.secrets(user_data_path())


def coordination_index_path() -> Path:
    """Return the durable central coordination index path."""

    return LinuxPaths().coordination_index(user_data_path())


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

    return LinuxPaths().environment(managed_installation_path())
