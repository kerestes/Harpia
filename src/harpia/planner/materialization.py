"""Canonical planner resources, policy projection, and native renderers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from harpia.config.project_config import ProjectPolicy
from harpia.config.resources import resource_root
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)


class PlannerResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    role: str = Field(min_length=1)
    skills: list[str]
    policy_profile: str = Field(min_length=1)


class SkillResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    description: str = Field(min_length=1)


@dataclass(frozen=True)
class HarnessPolicyCapabilities:
    """Restrictions that the native planner format can enforce."""

    filesystem: bool
    shell: bool
    network: bool
    secrets: bool


class PlannerMaterializationError(ValueError):
    """Raised when planner resources or materialization inputs are invalid."""


@dataclass(frozen=True)
class PlannerPolicy:
    filesystem: str
    shell: str
    network: str
    secrets: str
    direct_agent_installation_access: Literal["deny"] = "deny"
    protected_paths: tuple[str, ...] = (".harpia", ".opencode", ".codex", ".claude")


@dataclass(frozen=True)
class PlannerMaterialization:
    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]
    degradations: tuple[str, ...]
    policy: PlannerPolicy
    capabilities: HarnessPolicyCapabilities


def _resource(name: str) -> tuple[PlannerResource, str]:
    path = resource_root() / "libraries" / "agents" / "planner.md"
    try:
        text = path.read_text(encoding="utf-8")
        raw, body = text.split("---", 2)[1:]
        metadata = PlannerResource.model_validate(yaml.safe_load(raw))
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise PlannerMaterializationError(
            f"Invalid or unavailable planner resource: {path}"
        ) from exc
    if metadata.id != name:
        raise PlannerMaterializationError(
            f"Planner resource identifier must be {name!r}."
        )
    return metadata, body.lstrip()


def _skill_resource() -> tuple[SkillResource, str]:
    path = resource_root() / "libraries" / "skills" / "project-discovery" / "SKILL.md"
    try:
        source = path.read_text(encoding="utf-8")
        raw, _body = source.split("---", 2)[1:]
        metadata = SkillResource.model_validate(yaml.safe_load(raw))
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise PlannerMaterializationError(
            f"Invalid or unavailable discovery skill resource: {path}"
        ) from exc
    if metadata.name != path.parent.name or not re.fullmatch(
        r"[a-z0-9]+(?:-[a-z0-9]+)*", metadata.name
    ):
        raise PlannerMaterializationError(
            "Discovery skill name must match its parent and use a portable "
            "lowercase identifier."
        )
    return metadata, source


def load_planner_resources() -> tuple[
    tuple[PlannerResource, str], tuple[SkillResource, str]
]:
    """Load and validate canonical planner and discovery resources."""
    return _resource("planner"), _skill_resource()


def project_planner_policy(project: ProjectPolicy) -> PlannerPolicy:
    """Project policy is an upper bound; planner permissions never broaden it."""
    return PlannerPolicy(
        project.filesystem, project.shell, project.network, project.secrets
    )


def harness_policy_capabilities(harness: str) -> HarnessPolicyCapabilities:
    """Return restrictions supported by each native renderer."""
    if harness == "OpenCode":
        return HarnessPolicyCapabilities(True, True, True, True)
    if harness == "Codex":
        return HarnessPolicyCapabilities(True, True, True, False)
    if harness == "Claude Code":
        return HarnessPolicyCapabilities(True, True, False, False)
    raise PlannerMaterializationError(f"Unsupported selected harness: {harness}")


def _degradations(
    policy: PlannerPolicy, capabilities: HarnessPolicyCapabilities
) -> tuple[str, ...]:
    requested = (
        ("filesystem", policy.filesystem, capabilities.filesystem),
        ("shell", policy.shell, capabilities.shell),
        ("network", policy.network, capabilities.network),
        ("secrets", policy.secrets, capabilities.secrets),
    )
    return tuple(
        f"{name} restriction cannot be enforced by the selected harness"
        for name, value, supported in requested
        if value != "allow" and not supported
    )


def _policy_text(policy: PlannerPolicy) -> str:
    return (
        "\n## Effective Harpia policy\n\n"
        f"- filesystem: `{policy.filesystem}`\n- shell: `{policy.shell}`\n"
        f"- network: `{policy.network}`\n- secrets: `{policy.secrets}`\n"
        "- direct access to the managed installation directory: `deny`\n"
        "- protected paths: `.harpia/`, native harness configuration, and "
        "the managed installation directory\n"
    )


def _render(
    harness: str,
    root: Path,
    policy: PlannerPolicy,
    *,
    primary: bool,
    include_discovery_skill: bool,
) -> tuple[ProjectFile, ...]:
    (agent, agent_body), (_skill, skill_text) = load_planner_resources()
    body = agent_body + _policy_text(policy)
    mode = "primary" if primary else "subagent"
    if harness == "OpenCode":
        agent_path = root / ".opencode/agents/planner.md"
        skill_path = root / ".opencode/skills/project-discovery/SKILL.md"
        agent_text = (
            f"---\ndescription: {agent.description}\nmode: {mode}\n---\n" + body
        )
    elif harness == "Codex":
        agent_path = root / ".codex/agents/planner.toml"
        skill_path = root / ".agents/skills/project-discovery/SKILL.md"
        # Instructions are TOML basic string; no model is intentionally emitted.
        escaped = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        agent_text = (
            f'name = "planner"\ndescription = "{agent.description}"\n'
            f'instructions = "{escaped}"\n'
        )
    elif harness == "Claude Code":
        agent_path = root / ".claude/agents/planner.md"
        skill_path = root / ".claude/skills/project-discovery/SKILL.md"
        agent_text = (
            f"---\nname: {agent.id}\ndescription: {agent.description}\n---\n" + body
        )
    else:
        raise PlannerMaterializationError(f"Unsupported selected harness: {harness}")
    files = [ProjectFile(agent_path, agent_text)]
    if include_discovery_skill:
        files.append(ProjectFile(skill_path, skill_text))
    return tuple(files)


def plan_planner_materialization(
    root: Path,
    harness: str,
    policy: ProjectPolicy,
    *,
    replace_targets: tuple[Path, ...] = (),
    primary: bool = True,
    include_discovery_skill: bool = True,
) -> PlannerMaterialization:
    """Build a deterministic, root-contained no-overwrite plan without writing."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise PlannerMaterializationError(f"Project root is not a directory: {root}")
    effective = project_planner_policy(policy)
    capabilities = harness_policy_capabilities(harness)
    degradations = _degradations(effective, capabilities)
    generated = _render(
        harness,
        root,
        effective,
        primary=primary,
        include_discovery_skill=include_discovery_skill,
    )
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    for item in generated:
        if item.path.exists() or item.path.is_symlink():
            if item.path in replace_targets:
                files.append(
                    ProjectFile(item.path, item.content, replace_existing=True)
                )
            else:
                preserved.append(item.path)
        else:
            files.append(item)
    return PlannerMaterialization(
        tuple(files), tuple(preserved), degradations, effective, capabilities
    )


def materialize_planner(
    root: Path,
    harness: str,
    policy: ProjectPolicy,
    *,
    preview: bool = False,
    confirm_degradations: bool = False,
) -> tuple[PlannerMaterialization, ProjectWriteTransaction | None]:
    planned = plan_planner_materialization(root, harness, policy)
    if planned.degradations and not confirm_degradations and not preview:
        raise PlannerMaterializationError(
            "Planner policy degradation requires explicit confirmation."
        )
    if preview or not planned.files:
        return planned, None
    transaction = write_project_files(ProjectWritePlan(root, planned.files))
    return planned, transaction


__all__ = [
    "PlannerMaterialization",
    "PlannerMaterializationError",
    "PlannerPolicy",
    "HarnessPolicyCapabilities",
    "PlannerResource",
    "SkillResource",
    "load_planner_resources",
    "materialize_planner",
    "plan_planner_materialization",
    "project_planner_policy",
    "harness_policy_capabilities",
]
