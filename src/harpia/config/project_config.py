"""Project-local `.harpia/project.yml` parsing and validation."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

Permission = Literal["allow", "approve", "deny"]


class GitPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inspection: Literal["allow"] = "allow"
    local_mutations: Permission = "allow"
    remote_writes: Permission = "deny"
    destructive: Permission = "deny"
    worktree: Permission = "deny"


class DockerPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inspection: Literal["allow"] = "allow"
    builds_and_runs: Literal["approve"] = "approve"
    privileged: Literal["deny"] = "deny"
    host_mounts: Literal["deny"] = "deny"
    destructive: Literal["deny"] = "deny"


class ProjectPolicy(BaseModel):
    """Semantic project permissions, independent of shell command spelling."""

    model_config = ConfigDict(extra="forbid")

    preset: Literal["free-with-git-restrictions"]
    filesystem: Literal["allow"] = "allow"
    shell: Literal["allow"] = "allow"
    git: GitPolicy = Field(default_factory=GitPolicy)
    docker: DockerPolicy = Field(default_factory=DockerPolicy)
    network: Permission = "allow"
    secrets: Literal["deny"] = "deny"
    direct_agent_installation_access: Literal["deny"] = "deny"
    harness_mcp_startup: Literal["allow"] = "allow"
    subagent_spawning: Literal["allow"] = "allow"
    mcp_access: Literal["allow"] = "allow"
    unknown_operations: Literal["deny"] = "deny"

    @classmethod
    def free_with_git_restrictions(cls) -> ProjectPolicy:
        return cls(preset="free-with-git-restrictions")


class AgentModelDeclaration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agent: str = Field(min_length=1)
    model: str = Field(min_length=1)

    @field_validator("agent", "model")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized or any(char.isspace() for char in normalized):
            raise ValueError("agent and model identifiers must not contain whitespace")
        return normalized


class ProjectInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    description: str = ""
    invocation_address: str | None = None

    @property
    def address(self) -> str | None:
        """Compatibility accessor for the normalized invocation address."""

        return self.invocation_address

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Project name must not be blank.")
        return normalized


class StackSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str | None = None
    catalog_version: int | None = Field(default=None, gt=0)

    @field_validator("id")
    @classmethod
    def normalize_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Stack ID must not be blank.")
        return normalized


class LibraryVersions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agents_version: int | None = None
    skills_version: int | None = None


class ProjectConfig(BaseModel):
    """Machine-readable Harpia metadata; prose stays in context Markdown."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1]
    project: ProjectInfo
    stack: StackSelection
    harnesses: list[str]
    libraries: LibraryVersions
    policy: ProjectPolicy | None = None
    agents: list[AgentModelDeclaration] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_project_contract(self) -> ProjectConfig:
        if (self.stack.id is None) != (self.stack.catalog_version is None):
            raise ValueError(
                "Stack ID and catalog version must either both be set or both be null."
            )
        if len(self.agents) > 2:
            raise ValueError("A project may declare at most two agents.")
        if self.agents and len(self.harnesses) != 1:
            raise ValueError("Agent declarations require exactly one selected harness.")
        if self.agents and any(
            agent.agent != self.harnesses[0] for agent in self.agents
        ):
            raise ValueError("Agent names must exactly match the selected harness.")
        if self.policy is not None and not self.harnesses:
            raise ValueError("A project policy requires a selected harness.")
        return self


class ProjectConfigError(ValueError):
    """Raised when project configuration is absent or invalid."""


def load_project_config(path: Path) -> ProjectConfig:
    """Load and validate a Harpia project YAML file."""

    try:
        raw_data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ProjectConfigError(f"Cannot read Harpia project config: {path}") from exc
    except yaml.YAMLError as exc:
        message = f"Invalid YAML in Harpia project config: {path}"
        raise ProjectConfigError(message) from exc

    try:
        return ProjectConfig.model_validate(raw_data)
    except ValidationError as exc:
        raise ProjectConfigError(f"Invalid Harpia project config: {path}") from exc


def find_project_root(start: Path) -> Path | None:
    """Find the nearest directory containing `.harpia/project.yml`."""

    candidate = start.expanduser().resolve()
    if candidate.is_file():
        candidate = candidate.parent

    for directory in (candidate, *candidate.parents):
        if (directory / ".harpia" / "project.yml").is_file():
            return directory
    return None
