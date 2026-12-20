"""Fail-closed repository and installed-resource agent loader."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError, model_validator

from harpia.config.resources import resource_root
from harpia.skills.loader import Skill, SkillLoader
from harpia.skills.models import SkillRegistry

from .models import AgentEntry, AgentMetadata

REGISTRY_FILENAME = "registry.yml"


class AgentRegistryError(ValueError):
    """Raised when the explicit agent allowlist is invalid."""


class AgentResourceError(AgentRegistryError):
    """Raised when a selected agent resource is unavailable or inconsistent."""


class AgentRegistry(BaseModel):
    """Versioned, strict agent-resource allowlist."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int
    agents: tuple[AgentEntry, ...]

    @model_validator(mode="after")
    def validate_registry(self) -> AgentRegistry:
        if self.schema_version != 1:
            raise ValueError("agent registry schema_version must be 1")
        ids = [entry.id for entry in self.agents]
        if len(ids) != len(set(ids)):
            raise ValueError("agent registry contains duplicate IDs")
        sources = [entry.source for entry in self.agents]
        if len(sources) != len(set(sources)):
            raise ValueError("agent registry contains duplicate sources")
        return self

    def by_id(self, agent_id: str) -> AgentEntry:
        for entry in self.agents:
            if entry.id == agent_id:
                return entry
        raise AgentResourceError(f"Unknown agent ID: {agent_id}")


@dataclass(frozen=True)
class Agent:
    metadata: AgentMetadata
    body: str
    source: Path
    skills: tuple[Skill, ...] = ()


@dataclass(frozen=True)
class AgentSummary:
    """Body-free registered-agent metadata for discovery."""

    id: str
    description: str
    exposure: str
    role: str
    permission_profile: str
    skills: tuple[str, ...]


def _agents_root(root: Path | None) -> Path:
    base = (root or resource_root()).expanduser().resolve()
    # Accept either a Harpia resource root or the agent library itself for tests
    # and callers that already resolved the library boundary.
    if base.name == "agents" and base.is_dir():
        return base
    return base / "libraries" / "agents"


def _skills_resource_root(agents_root: Path) -> Path:
    return agents_root.parent / "skills"


def _validate_skill_bindings(
    registry: AgentRegistry, skills: SkillRegistry
) -> None:
    for agent in registry.agents:
        for skill_id in agent.skills:
            try:
                skill = skills.by_id(skill_id)
            except KeyError as exc:
                raise AgentRegistryError(
                    f"Unknown agent skill {skill_id!r} for {agent.id!r}"
                ) from exc
            if skill.classification == "contextual" or "role" not in skill.activations:
                raise AgentRegistryError(
                    f"Skill {skill_id!r} is not compatible with agent role "
                    f"{agent.id!r}"
                )


def _read_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise AgentRegistryError(f"Cannot read agent registry: {path}") from exc


def load_agent_registry(root: Path | None = None) -> AgentRegistry:
    """Load and strictly validate the explicit registry, without scanning agents."""

    agents_root = _agents_root(root)
    path = agents_root / REGISTRY_FILENAME
    try:
        registry = AgentRegistry.model_validate(_read_yaml(path))
    except (ValidationError, AgentRegistryError) as exc:
        if isinstance(exc, AgentRegistryError):
            raise
        raise AgentRegistryError(f"Invalid agent registry: {path}: {exc}") from exc
    for entry in registry.agents:
        source = (agents_root / entry.source).resolve()
        try:
            source.relative_to(agents_root.resolve())
        except ValueError as exc:
            raise AgentRegistryError(
                f"Agent source escapes library root: {entry.source}"
            ) from exc
        if not source.is_file():
            raise AgentResourceError(f"Missing registered agent resource: {source}")
    if any(entry.skills for entry in registry.agents):
        skills = SkillLoader(_skills_resource_root(agents_root)).registry
        _validate_skill_bindings(registry, skills)
    return registry


def _parse_agent(path: Path) -> tuple[AgentMetadata, str]:
    try:
        source = path.read_text(encoding="utf-8")
        if not source.startswith("---\n"):
            raise ValueError("missing frontmatter")
        _start, raw, body = source.split("---", 2)
        metadata = AgentMetadata.model_validate(yaml.safe_load(raw))
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise AgentResourceError(f"Invalid agent resource: {path}") from exc
    body = body.lstrip("\n")
    if not body.strip():
        raise AgentResourceError(f"Agent resource has no instructions: {path}")
    return metadata, body


class AgentLoader:
    """Resolve explicitly selected IDs from one repository/installed root."""

    def __init__(self, root: Path | None = None) -> None:
        self.agents_root = _agents_root(root)
        self.registry = load_agent_registry(root)
        self.skill_loader = (
            SkillLoader(_skills_resource_root(self.agents_root))
            if any(entry.skills for entry in self.registry.agents)
            else None
        )

    def load(self, agent_id: str) -> Agent:
        entry = self.registry.by_id(agent_id)
        source = (self.agents_root / entry.source).resolve()
        metadata, body = _parse_agent(source)
        metadata_data = metadata.model_dump(mode="json")
        entry_data = entry.model_dump(mode="json", exclude={"source"})
        if any(metadata_data[key] != entry_data[key] for key in entry_data):
            raise AgentResourceError(
                f"Agent metadata does not match registry: {source}"
            )
        skills = (
            tuple(self.skill_loader.load(skill_id) for skill_id in entry.skills)
            if self.skill_loader is not None
            else ()
        )
        return Agent(metadata=metadata, body=body, source=source, skills=skills)

    def load_many(self, agent_ids: list[str] | tuple[str, ...]) -> tuple[Agent, ...]:
        if len(set(agent_ids)) != len(agent_ids):
            raise AgentResourceError("Agent selection contains duplicate IDs")
        return tuple(self.load(agent_id) for agent_id in agent_ids)

    def list_all_metadata(self) -> tuple[AgentSummary, ...]:
        """Return deterministic metadata without exposing instruction bodies."""
        return tuple(
            AgentSummary(
                id=agent.metadata.id,
                description=agent.metadata.description,
                exposure=agent.metadata.exposure,
                role=agent.metadata.role,
                permission_profile=agent.metadata.permission_profile,
                skills=tuple(agent.metadata.skills),
            )
            for agent in (self.load(entry.id) for entry in self.registry.agents)
        )


def load_agent(agent_id: str, root: Path | None = None) -> Agent:
    return AgentLoader(root).load(agent_id)


def load_agents(
    agent_ids: list[str] | tuple[str, ...], root: Path | None = None
) -> tuple[Agent, ...]:
    return AgentLoader(root).load_many(agent_ids)


__all__ = [
    "REGISTRY_FILENAME",
    "Agent",
    "AgentSummary",
    "AgentEntry",
    "AgentLoader",
    "AgentRegistry",
    "AgentRegistryError",
    "AgentResourceError",
    "load_agent",
    "load_agent_registry",
    "load_agents",
]
