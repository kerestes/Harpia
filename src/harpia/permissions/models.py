"""Typed capability and bounded path models for agent permissions."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Capability = Literal[
    "filesystem.read",
    "filesystem.write",
    "shell",
    "git",
    "docker",
    "network",
    "secrets",
    "mcp",
    "subagent.spawn",
    "coordinate",
    "harness_mcp_startup",
    "direct_agent_installation_access",
]
_CAPABILITIES = {
    "filesystem.read",
    "filesystem.write",
    "shell",
    "git",
    "docker",
    "network",
    "secrets",
    "mcp",
    "subagent.spawn",
    "coordinate",
    "harness_mcp_startup",
    "direct_agent_installation_access",
}


class PermissionError(ValueError):
    """Raised when a permission boundary cannot be represented safely."""


def normalize_path(value: str) -> str:
    value = str(value).strip().replace("\\", "/")
    if not value or value.startswith("/") or value.startswith("~"):
        raise PermissionError("permission paths must be non-empty and relative")
    if value == ".":
        return value
    if len(value) >= 2 and value[1] == ":":
        raise PermissionError("permission paths must not contain a drive prefix")
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise PermissionError("permission paths must not contain traversal segments")
    return "/".join(parts)


PathKind = Literal["project", "external", "system", "installed_harpia"]


class EvaluatedPath(BaseModel):
    """Typed classification of a filesystem target at the permission boundary."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: Path
    kind: PathKind

    @property
    def is_project_contained(self) -> bool:
        return self.kind == "project"


class PermissionBoundary(BaseModel):
    """A caller-supplied narrowing constraint, never a grant."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    capabilities: frozenset[str] | None = None
    read_paths: tuple[str, ...] | None = None
    write_paths: tuple[str, ...] | None = None
    experiment_artifact_paths: tuple[str, ...] | None = None
    temporary_workspace_paths: tuple[str, ...] | None = None
    future_task_paths: tuple[str, ...] | None = None
    name: str = Field(default="scope", min_length=1)

    @field_validator("capabilities")
    @classmethod
    def validate_capabilities(
        cls, value: frozenset[str] | None
    ) -> frozenset[str] | None:
        if value is not None and not value.issubset(_CAPABILITIES):
            raise PermissionError("unknown permission capability")
        return value

    @field_validator(
        "read_paths", "write_paths", "experiment_artifact_paths", "future_task_paths"
    )
    @classmethod
    def validate_paths(cls, value: tuple[str, ...] | None) -> tuple[str, ...] | None:
        if value is None:
            return None
        try:
            result = tuple(dict.fromkeys(normalize_path(item) for item in value))
        except PermissionError:
            raise
        return result

    @field_validator("experiment_artifact_paths")
    @classmethod
    def validate_experiment_artifacts(
        cls, value: tuple[str, ...] | None
    ) -> tuple[str, ...] | None:
        if value is None:
            return None
        artifact_root = ".harpia/experiments"
        if any(
            path != artifact_root and not path.startswith(artifact_root + "/")
            for path in value
        ):
            raise PermissionError(
                "experiment artifact paths must remain under .harpia/experiments"
            )
        return value

    @field_validator("temporary_workspace_paths")
    @classmethod
    def validate_temporary_workspaces(
        cls, value: tuple[str, ...] | None
    ) -> tuple[str, ...] | None:
        if value is None:
            return None
        result = []
        for item in value:
            path = str(item).strip().replace("\\", "/")
            if not path.startswith("/tmp/") or any(
                part in {".", ".."} for part in path.split("/")[1:]
            ):
                raise PermissionError(
                    "temporary workspaces must be bounded descendants of /tmp"
                )
            if path not in result:
                result.append(path)
        return tuple(result)

    @field_validator("future_task_paths")
    @classmethod
    def validate_future_tasks(
        cls, value: tuple[str, ...] | None
    ) -> tuple[str, ...] | None:
        if value is None:
            return None
        result = tuple(dict.fromkeys(normalize_path(item) for item in value))
        if any(
            path != ".harpia/tasks/future"
            and not path.startswith(".harpia/tasks/future/")
            for path in result
        ):
            raise PermissionError(
                "future task paths must remain under .harpia/tasks/future"
            )
        return result


class HarnessCapabilities(BaseModel):
    """Native controls the selected harness can enforce."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    filesystem_read: bool = True
    filesystem_write: bool = True
    shell: bool = True
    git: bool = True
    docker: bool = True
    network: bool = True
    secrets: bool = True
    path_scopes: bool = True

    @classmethod
    def for_harness(cls, harness: str) -> HarnessCapabilities:
        if harness == "OpenCode":
            return cls()
        if harness == "Codex":
            return cls(secrets=False, path_scopes=False)
        if harness == "Claude Code":
            return cls(network=False, secrets=False, path_scopes=False)
        raise PermissionError(f"unsupported harness: {harness}")
