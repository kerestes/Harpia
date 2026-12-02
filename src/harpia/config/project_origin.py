"""Trusted resolution of an initialized Harpia project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .project_config import ProjectConfig, ProjectConfigError, load_project_config
from .project_registry import (
    ProjectRegistryError,
    RegisteredProject,
    load_registry,
    registry_path,
)


class ProjectOriginError(ValueError):
    """The requested directory is not a registered Harpia project."""


@dataclass(frozen=True)
class ProjectOrigin:
    directory: Path
    metadata: ProjectConfig
    registration: RegisteredProject


def resolve_project_origin(
    project_directory: Path,
    *,
    managed_root: Path | None = None,
    registry: Path | None = None,
) -> ProjectOrigin:
    """Resolve and authenticate a project against local metadata and registry."""
    directory = project_directory.expanduser().resolve()
    if not directory.is_dir():
        raise ProjectOriginError(f"Project directory is not a directory: {directory}")
    try:
        metadata = load_project_config(directory / ".harpia" / "project.yml")
    except ProjectConfigError as exc:
        raise ProjectOriginError(str(exc)) from exc
    address = str(directory)
    if (
        metadata.project.invocation_address is None
        or str(Path(metadata.project.invocation_address).expanduser().resolve())
        != address
    ):
        raise ProjectOriginError("Project metadata does not match its directory")
    registry_path_value = registry or registry_path(
        (managed_root or _default_managed_root()).expanduser().resolve()
    )
    try:
        loaded = load_registry(registry_path_value)
    except ProjectRegistryError as exc:
        raise ProjectOriginError(str(exc)) from exc
    matches = [
        item
        for item in loaded.projects
        if str(Path(item.address).expanduser().resolve()) == address
    ]
    if len(matches) != 1:
        raise ProjectOriginError("Project is not registered exactly once")
    return ProjectOrigin(directory, metadata, matches[0])


def _default_managed_root() -> Path:
    from harpia.install.flow import managed_installation_path

    return managed_installation_path()
