"""Registered-agent discovery with factual local materialization evidence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.agents.loader import AgentLoader, AgentSummary
from harpia.agents.materialization import (
    _owned_agent_file,
    _read_native_regular_bytes,
    _stack_agent_file,
    plan_agent_skill_materialization,
)
from harpia.agents.planning import (
    bounded_materialization_scopes,
    resolve_agent_plan,
)
from harpia.agents.reviewer_models import resolve_reviewer_model_assignment
from harpia.config.global_config import load_global_config
from harpia.config.project_config import ProjectConfig
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import ListAgentsRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.skills.contextual import BoundSkillSelection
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
    loader: AgentLoader,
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
            loader=loader,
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
    loader: AgentLoader,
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
        agent = loader.load(agent_id)
        role_skill_ids = set(agent.metadata.skills)
        binding = next(
            (
                item
                for item in project_config.skill_bindings
                if item.agent_id == agent_id
            ),
            None,
        )
        bound_skill_ids = tuple(binding.skill_ids) if binding else ()
        bound_set = set(bound_skill_ids)
        approved_stack_skill_ids = tuple(
            skill_id
            for skill_id in inventory.required_skill_ids
            if skill_id not in role_skill_ids and skill_id not in bound_set
        )
        task_scope, component_scope = bounded_materialization_scopes(agent_id)
        resolved = resolve_agent_plan(
            agent_id,
            resource_root=resources,
            project_policy=project_config.policy,
            project_root=root,
            harness=harness,
            task_scope=task_scope,
            component_scope=component_scope,
            approved_stack_skill_ids=approved_stack_skill_ids,
            bound_selection=(
                BoundSkillSelection(
                    role=agent.metadata.role,
                    skill_ids=list(bound_skill_ids),
                )
                if bound_skill_ids
                else None
            ),
        )
        if tuple(inventory.required_skill_ids) != resolved.skill_plan.skill_ids:
            return False
        skills = plan_agent_skill_materialization(root, harness, resolved)
        verify_existing_skill_artifacts(root, skills, require_all=True)
        project_models = tuple(
            declaration.model
            for declaration in project_config.agents
            if declaration.agent == harness
        )
        model = resolve_reviewer_model_assignment(
            project_models, installation_models[:2]
        ).by_agent_id.get(agent_id)
        if agent_id in {"planner", "adopter"}:
            planned = _owned_agent_file(
                root,
                harness,
                agent_id,
                project_policy=project_config.policy,
                primary=True,
            )
        else:
            planned = _stack_agent_file(resolved, harness, model=model)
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
                loader=loader,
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
