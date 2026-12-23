"""Project-local `.harpia/project.yml` parsing and validation."""

from __future__ import annotations

import os
import re
import stat
import uuid
from datetime import UTC, datetime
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

from .global_config import HarnessName

Permission = Literal["allow", "approve", "deny"]
_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_FAMILY_ID = re.compile(r"fam_[0-9a-f]{32}\Z")
_INSTANCE_ID = re.compile(r"inst_[0-9a-f]{32}\Z")
_CREATED_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")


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
    host_mounts: Literal["approve"] = "approve"
    destructive: Literal["approve"] = "approve"


class ProjectPolicy(BaseModel):
    """Semantic project permissions, independent of shell command spelling."""

    model_config = ConfigDict(extra="forbid")

    preset: Literal["free-with-git-restrictions"]
    # Repository-relative filesystem access is fixed to allow.
    filesystem_outside_read: Permission = "approve"
    filesystem_outside_write: Permission = "approve"
    shell: Literal["allow"] = "allow"
    git: GitPolicy = Field(default_factory=GitPolicy)
    docker: DockerPolicy = Field(default_factory=DockerPolicy)
    network: Permission = "allow"
    secrets: Permission = "allow"
    direct_agent_installation_access: Literal["deny"] = "deny"
    harness_mcp_startup: Literal["allow"] = "allow"
    subagent_spawning: Permission = "allow"
    mcp_access: Literal["allow"] = "allow"
    unknown_operations: Literal["approve"] = "approve"

    @property
    def filesystem(self) -> Literal["allow"]:
        """Compatibility view for repository-relative filesystem access."""
        return "allow"

    @classmethod
    def free_with_git_restrictions(cls) -> ProjectPolicy:
        """Return the fixed permissive policy used by Harpia development setup."""
        return cls(
            preset="free-with-git-restrictions",
            filesystem_outside_read="approve",
            filesystem_outside_write="approve",
            shell="allow",
            git=GitPolicy(
                inspection="allow",
                local_mutations="allow",
                remote_writes="deny",
                destructive="deny",
                worktree="approve",
            ),
            docker=DockerPolicy(
                inspection="allow",
                builds_and_runs="approve",
                privileged="deny",
                host_mounts="approve",
                destructive="approve",
            ),
            network="allow",
            secrets="allow",
            direct_agent_installation_access="deny",
            harness_mcp_startup="allow",
            subagent_spawning="allow",
            mcp_access="allow",
            unknown_operations="approve",
        )


class AgentModelDeclaration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agent: HarnessName
    model: str = Field(min_length=1)

    @field_validator("model")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized or any(char.isspace() for char in normalized):
            raise ValueError("model identifiers must not contain whitespace")
        return normalized


class ProjectIdentity(BaseModel):
    """Opaque local family/instance identity; display names are not keys."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    family_id: str
    family_name: str = Field(min_length=1)
    instance_id: str
    created_at: str
    derived_from_instance_id: str | None = None

    @field_validator("family_id")
    @classmethod
    def validate_family_id(cls, value: str) -> str:
        if not _FAMILY_ID.fullmatch(value):
            raise ValueError(
                "family_id must be fam_ followed by 32 lowercase hex characters."
            )
        return value

    @field_validator("instance_id")
    @classmethod
    def validate_instance_id(cls, value: str) -> str:
        if not _INSTANCE_ID.fullmatch(value):
            raise ValueError(
                "instance_id must be inst_ followed by 32 lowercase hex characters."
            )
        return value

    @field_validator("derived_from_instance_id")
    @classmethod
    def validate_derived_from_instance_id(cls, value: str | None) -> str | None:
        if value is not None and not _INSTANCE_ID.fullmatch(value):
            raise ValueError(
                "derived_from_instance_id must be inst_ followed by "
                "32 lowercase hex characters."
            )
        return value

    @field_validator("created_at")
    @classmethod
    def validate_created_at(cls, value: str) -> str:
        if not _CREATED_AT.fullmatch(value):
            raise ValueError("created_at must be YYYY-MM-DDTHH:MM:SSZ in UTC.")
        try:
            datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError as exc:
            raise ValueError(
                "created_at must be a real calendar date and time in UTC."
            ) from exc
        return value

    @field_validator("family_name")
    @classmethod
    def normalize_family_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Family name must not be blank.")
        return normalized

    @model_validator(mode="after")
    def validate_derivation(self) -> ProjectIdentity:
        if (
            self.derived_from_instance_id is not None
            and self.derived_from_instance_id == self.instance_id
        ):
            raise ValueError("An instance must not derive from itself.")
        return self


def _utc_now_created_at() -> str:
    now = datetime.now(UTC)
    return (
        f"{now.year:04d}-{now.month:02d}-{now.day:02d}"
        f"T{now.hour:02d}:{now.minute:02d}:{now.second:02d}Z"
    )


def create_project_identity(
    family_name: str,
    *,
    family_id: str | None = None,
    instance_id: str | None = None,
    derived_from_instance_id: str | None = None,
    created_at: str | None = None,
) -> ProjectIdentity:
    """Mint a fresh local identity, or use injected IDs (tests/factories)."""

    return ProjectIdentity(
        family_id=family_id or f"fam_{uuid.uuid4().hex}",
        family_name=family_name,
        instance_id=instance_id or f"inst_{uuid.uuid4().hex}",
        created_at=created_at if created_at is not None else _utc_now_created_at(),
        derived_from_instance_id=derived_from_instance_id,
    )


class ProjectInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    description: str = ""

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


AgentGenerationProfile = Literal["onboarding", "developer", "standard"]


class AgentSkillInventory(BaseModel):
    """Canonical agent identity and required skills materialized for a project."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    agent_id: str = Field(min_length=1, max_length=64)
    required_skill_ids: list[str] = Field(default_factory=list)
    generation_profile: AgentGenerationProfile | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @field_validator("agent_id")
    @classmethod
    def validate_agent_id(cls, value: str) -> str:
        value = value.strip()
        if not value or any(
            not (c.islower() or c.isdigit() or c == "-") for c in value
        ):
            raise ValueError("agent inventory IDs must be lowercase kebab-case")
        return value

    @field_validator("required_skill_ids")
    @classmethod
    def validate_skill_ids(cls, values: list[str]) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError("agent inventory skill IDs must be unique")
        if any(not _IDENTIFIER.fullmatch(value) for value in values):
            raise ValueError("agent inventory skill IDs must be lowercase kebab-case")
        return values


class AgentSkillBinding(BaseModel):
    """Project-owned optional skills confirmed for one target agent."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    agent_id: str = Field(min_length=1, max_length=64)
    skill_ids: list[str] = Field(min_length=1)

    @field_validator("agent_id")
    @classmethod
    def validate_agent_id(cls, value: str) -> str:
        value = value.strip()
        if not value or not _IDENTIFIER.fullmatch(value):
            raise ValueError("skill binding agent IDs must be lowercase kebab-case")
        return value

    @field_validator("skill_ids")
    @classmethod
    def validate_skill_ids(cls, values: list[str]) -> list[str]:
        normalized = [value.strip() for value in values]
        if len(normalized) != len(set(normalized)):
            raise ValueError("skill binding IDs must be unique")
        if any(not _IDENTIFIER.fullmatch(value) for value in normalized):
            raise ValueError("skill binding IDs must be lowercase kebab-case")
        return normalized


class ProjectConfig(BaseModel):
    """Machine-readable Harpia metadata; prose stays in context Markdown."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[2]
    identity: ProjectIdentity
    project: ProjectInfo
    stack: StackSelection
    harnesses: list[str]
    libraries: LibraryVersions
    policy: ProjectPolicy | None = None
    agents: list[AgentModelDeclaration] = Field(default_factory=list)
    agent_inventory: list[AgentSkillInventory] = Field(default_factory=list)
    skill_bindings: list[AgentSkillBinding] = Field(default_factory=list)
    skill_binding_completed: bool = False

    @field_validator("schema_version", mode="before")
    @classmethod
    def validate_schema_version(cls, value: object) -> object:
        # Exact-integer policy: only int 2 loads. `type(...) is int` rejects
        # 2.0, "2", and True (bool is an int subclass, so isinstance would
        # not be strict enough despite True != 2 here).
        if type(value) is not int or value != 2:
            raise ValueError("schema_version must be the integer 2.")
        return value

    @model_validator(mode="after")
    def validate_project_contract(self) -> ProjectConfig:
        if (self.stack.id is None) != (self.stack.catalog_version is None):
            raise ValueError(
                "Stack ID and catalog version must either both be set or both be null."
            )
        inventory_ids = [entry.agent_id for entry in self.agent_inventory]
        if len(inventory_ids) != len(set(inventory_ids)):
            raise ValueError("Project agent inventory contains duplicate agents.")
        binding_agents = [entry.agent_id for entry in self.skill_bindings]
        if len(binding_agents) != len(set(binding_agents)):
            raise ValueError("Project skill bindings contain duplicate agents.")
        if bool(self.skill_bindings) != self.skill_binding_completed:
            raise ValueError(
                "Project skill bindings and completion marker must agree."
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


def _read_project_config_bytes(path: Path, *, no_follow: bool) -> bytes:
    try:
        if not no_follow:
            return path.read_bytes()
        parent_fd = os.open(
            path.parent,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        try:
            descriptor = os.open(
                path.name,
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                dir_fd=parent_fd,
            )
            try:
                descriptor_stat = os.fstat(descriptor)
                if not stat.S_ISREG(descriptor_stat.st_mode):
                    raise OSError("project config is not a regular file")
                chunks: list[bytes] = []
                while True:
                    chunk = os.read(descriptor, 1024 * 1024)
                    if not chunk:
                        break
                    chunks.append(chunk)
                return b"".join(chunks)
            finally:
                os.close(descriptor)
        finally:
            os.close(parent_fd)
    except OSError as exc:
        raise ProjectConfigError(f"Cannot read Harpia project config: {path}") from exc


def _validate_project_config(raw_bytes: bytes, path: Path) -> ProjectConfig:
    try:
        raw_data = yaml.safe_load(raw_bytes.decode("utf-8"))
    except UnicodeDecodeError as exc:
        message = f"Invalid YAML in Harpia project config: {path}"
        raise ProjectConfigError(message) from exc
    except yaml.YAMLError as exc:
        message = f"Invalid YAML in Harpia project config: {path}"
        raise ProjectConfigError(message) from exc

    try:
        config = ProjectConfig.model_validate(raw_data)
        if config.agent_inventory or config.skill_bindings:
            from harpia.agents.loader import load_agent_registry
            from harpia.config.resources import resource_root
            from harpia.skills.loader import load_skill_registry

            root = resource_root()
            agent_ids = {entry.id for entry in load_agent_registry(root).agents}
            skill_registry = load_skill_registry(root)
            skill_ids = {entry.id for entry in skill_registry.skills}
            for item in config.agent_inventory:
                # The planner is a registered canonical agent, so inventory
                # validation needs no legacy planner allowance.
                if item.agent_id not in agent_ids:
                    raise ValueError("unknown canonical agent in inventory")
                if not set(item.required_skill_ids) <= skill_ids:
                    raise ValueError("unknown canonical skill in agent inventory")
            for binding in config.skill_bindings:
                if binding.agent_id not in agent_ids:
                    raise ValueError("unknown canonical agent in skill bindings")
                if not set(binding.skill_ids) <= skill_ids:
                    raise ValueError("unknown canonical skill in skill bindings")
                if any(
                    skill_registry.by_id(skill_id).classification == "identity"
                    for skill_id in binding.skill_ids
                ):
                    raise ValueError("identity skills cannot be project-bound")
        return config
    except (ValidationError, ValueError) as exc:
        raise ProjectConfigError(f"Invalid Harpia project config: {path}") from exc


def load_project_config_with_bytes(
    path: Path, *, no_follow: bool = False
) -> tuple[ProjectConfig, bytes]:
    """Load project metadata and retain the bytes used for semantic validation."""
    raw_bytes = _read_project_config_bytes(path, no_follow=no_follow)
    return _validate_project_config(raw_bytes, path), raw_bytes


def load_project_config(path: Path, *, no_follow: bool = False) -> ProjectConfig:
    """Load and validate a Harpia project YAML file."""
    config, _raw_bytes = load_project_config_with_bytes(path, no_follow=no_follow)
    return config
