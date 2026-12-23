"""Registered-agent discovery with factual local materialization evidence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.agents.loader import AgentLoader, AgentSummary
from harpia.agents.materialization import (
    _read_native_regular_bytes,
    plan_agent_skill_materialization,
    plan_inventory_agent,
)
from harpia.config.global_config import load_global_config
from harpia.config.project_config import ProjectConfig
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import ListAgentsRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.skills.materialization import verify_existing_skill_artifacts


@dataclass(frozen=True)
class AgentListItem:
    id: str
    description: str
    exposure: str
    role: str
    permission_profile: str
    skills: tuple[str, ...]
    materialized: bool
    materialized_harness: str | None


@dataclass(frozen=True)
class ListAgentsResult:
    agents: tuple[AgentListItem, ...]
    resolved_root: Path | None = None
    instance_id: str | None = None


def _native_target(root: Path, harness: str, agent_id: str) -> Path:
    directory, suffix = {
        "OpenCode": (".opencode", ".md"),
        "Codex": (".codex", ".toml"),
        "Claude Code": (".claude", ".md"),
    }[harness]
    return root / directory / "agents" / f"{agent_id}{suffix}"


def _item(
    summary: AgentSummary,
    *,
    root: Path | None,
    harness: str | None,
    inventory_ids: frozenset[str],
    project_config: ProjectConfig | None,
    installation_models: tuple[str, ...],
    resources: Path,
) -> AgentListItem:
    materialized = False
    if root is not None and harness is not None and summary.id in inventory_ids:
        target = _native_target(root, harness, summary.id)
        materialized = _matches_materialized_definition(
            root,
            harness,
            summary.id,
            target,
            project_config=project_config,
            installation_models=installation_models,
            resources=resources,
        )
    return AgentListItem(
        id=summary.id,
        description=summary.description,
        exposure=summary.exposure,
        role=summary.role,
        permission_profile=summary.permission_profile,
        skills=summary.skills,
        materialized=materialized,
        materialized_harness=harness if materialized else None,
    )


def _matches_materialized_definition(
    root: Path,
    harness: str,
    agent_id: str,
    target: Path,
    *,
    project_config: ProjectConfig | None,
    installation_models: tuple[str, ...],
    resources: Path,
) -> bool:
    """Require both inventory and exact renderer-owned native bytes."""
    if (
        project_config is None
        or target.is_symlink()
        or not target.is_file()
    ):
        return False
    try:
        inventory = next(
            item
            for item in project_config.agent_inventory
            if item.agent_id == agent_id
        )
        planned, resolved = plan_inventory_agent(
            root, harness, project_config, inventory, installation_models,
            resources=resources,
        )
        if tuple(inventory.required_skill_ids) != resolved.skill_plan.skill_ids:
            return False
        skills = plan_agent_skill_materialization(root, harness, resolved)
        verify_existing_skill_artifacts(root, skills, require_all=True)
        if root / planned.path != target:
            return False
        return _read_native_regular_bytes(root, target) == planned.content.encode(
            "utf-8"
        )
    except (OSError, StopIteration, ValueError):
        return False


def list_agents(
    request: ListAgentsRequest, *, root: Path | None = None
) -> ListAgentsResult:
    """List the registry; when a directory is given, report local evidence."""
    if not isinstance(request, ListAgentsRequest):
        raise ValueError("list_agents requires a typed request")
    resolved_root: Path | None = None
    instance_id: str | None = None
    harness: str | None = None
    inventory_ids: frozenset[str] = frozenset()
    project_config: ProjectConfig | None = None
    installation_models: tuple[str, ...] = ()
    if request.directory is not None:
        instance = resolve_local_instance(request.directory, no_follow_metadata=True)
        resolved_root = instance.directory
        instance_id = instance.instance_id
        global_config = load_global_config()
        harness = selected_project_harness(instance.metadata.harnesses)
        installation_models = tuple(global_config.harness.model_preferences)
        project_config = instance.metadata
        inventory_ids = frozenset(
            item.agent_id for item in instance.metadata.agent_inventory
        )
    loader = AgentLoader(root)
    resources = (
        resource_root()
        if root is None
        else loader.agents_root.parent.parent
    )
    summaries = loader.list_all_metadata()
    return ListAgentsResult(
        tuple(
            _item(
                summary,
                root=resolved_root,
                harness=harness,
                inventory_ids=inventory_ids,
                project_config=project_config,
                installation_models=installation_models,
                resources=resources,
            )
            for summary in summaries
        ),
        resolved_root,
        instance_id,
    )


__all__ = ["AgentListItem", "ListAgentsResult", "list_agents"]
