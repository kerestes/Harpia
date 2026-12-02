"""Installation-local registry of initialized projects."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .project_config import AgentModelDeclaration, ProjectPolicy


class RegisteredProject(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    address: str = Field(min_length=1)
    harness: str = Field(min_length=1)
    policy: ProjectPolicy
    agents: list[AgentModelDeclaration] = Field(default_factory=list)


class ProjectRegistry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1] = 1
    projects: list[RegisteredProject] = Field(default_factory=list)


class ProjectRegistryError(ValueError):
    """Raised when the installed core registry cannot be read or updated."""


def registry_path(managed_root: Path) -> Path:
    """Return the registry path inside the managed Harpia installation."""

    return managed_root / "runtime" / "projects.yml"


def load_registry(path: Path) -> ProjectRegistry:
    try:
        if not path.exists():
            return ProjectRegistry()
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return ProjectRegistry.model_validate(data)
    except (OSError, UnicodeError, yaml.YAMLError, ValidationError) as exc:
        raise ProjectRegistryError(f"Invalid Harpia project registry: {path}") from exc


def register_project(path: Path, project: RegisteredProject) -> bool:
    """Register a project, returning false when the exact record already exists."""

    try:
        registry = load_registry(path)
        for existing in registry.projects:
            if existing.address == project.address or existing.name == project.name:
                if existing == project:
                    return False
                raise ProjectRegistryError(
                    f"A different project is already registered at {existing.address}."
                )
        registry.projects.append(project)
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f".{path.name}.tmp")
        try:
            temporary.write_text(
                yaml.safe_dump(registry.model_dump(mode="json"), sort_keys=False),
                encoding="utf-8",
            )
            temporary.replace(path)
        except OSError:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            raise
        return True
    except OSError as exc:
        raise ProjectRegistryError(
            f"Cannot update Harpia project registry: {path}"
        ) from exc
