"""Resolve an approved stack and materialize its canonical agents and skills."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    CANONICAL_PRIMARY_AGENT_IDS,
    OPTIONAL_GATE_AGENT_IDS,
    plan_stack_agent_materialization,
)
from harpia.agents.planning import resolve_agent_plan
from harpia.config.coordination_index import (
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    register_or_reconcile_local_instance,
)
from harpia.config.global_config import load_global_config
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import AgentSkillInventory
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import ImplementStackRequest
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)
from harpia.skills import ApprovedStackPlan, plan_skill_materialization

ALWAYS_SELECTED_AGENTS = (
    *CANONICAL_PRIMARY_AGENT_IDS,
    "reviewer",
    "reviewer-2",
    *OPTIONAL_GATE_AGENT_IDS,
    "context-reviewer",
)
COMPONENT_AGENT_MAP = {
    "backend": ("backend-developer",),
    "frontend": ("frontend-developer", "screen-design-reviewer"),
    "storage": ("database-specialist", "dba-reviewer"),
}


@dataclass(frozen=True)
class ImplementStackResult:
    agent_ids: tuple[str, ...]
    skill_ids: tuple[str, ...]
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...]
    transaction: ProjectWriteTransaction | None = None
    family_id: str | None = None
    instance_id: str | None = None
    resolved_root: Path | None = None
    coordination: CoordinationState | None = None
    coordination_diagnostic: RegistrationDiagnostic | None = None


def select_stack_agents(plan: ApprovedStackPlan) -> tuple[str, ...]:
    """Choose registered agent IDs from explicit selected stack components."""
    agents = list(ALWAYS_SELECTED_AGENTS)
    if plan.backend_language is not None:
        agents.extend(COMPONENT_AGENT_MAP["backend"])
    if plan.frontend_rendering_mode is not None:
        agents.extend(COMPONENT_AGENT_MAP["frontend"])
    has_storage = any(
        value is not None for value in (plan.primary_database, plan.auxiliary_store)
    )
    if has_storage:
        agents.extend(COMPONENT_AGENT_MAP["storage"])
    return tuple(dict.fromkeys(agents))


def implement_stack(
    request: ImplementStackRequest, *, index_path: Path | None = None
) -> ImplementStackResult:
    """Validate the exact local instance, then plan and apply bounded writes.

    Resolution happens before any planning or write; all writes anchor at
    the resolved root and a sibling instance is never substituted.
    Central registration is never required: coordination registration is
    attempted best-effort only after the local transaction commits.
    """
    instance = resolve_local_instance(request.project_root)
    root = instance.directory
    config = instance.metadata
    if config.skill_binding_completed:
        raise ValueError(
            "Cannot implement_stack after skill binding has completed; "
            "the project is closed for phase-one rebuilds."
        )
    config_path = root / ".harpia" / "project.yml"
    global_config = load_global_config()
    harness = global_config.harness.name
    selected_ids = select_stack_agents(request.plan)
    resource = resource_root()
    loader = AgentLoader(resource)
    registry_ids = {entry.id for entry in loader.registry.agents}
    if not set(selected_ids) <= registry_ids:
        raise ValueError("Stack agent mapping refers to an unregistered agent")
    plans = tuple(
        resolve_agent_plan(
            agent_id,
            resource_root=resource,
            project_policy=config.policy,
            project_root=root,
            approved_stack_plan=request.plan,
        )
        for agent_id in selected_ids
    )
    all_skill_ids: list[str] = []
    files: list[ProjectFile] = []
    preserved: set[Path] = set()
    project_models = tuple(
        declaration.model
        for declaration in config.agents
        if declaration.agent == harness
    )
    installation_models = tuple(global_config.harness.model_preferences)[:2]
    agent_materialization = plan_stack_agent_materialization(
        root,
        harness,
        plans,
        project_models=project_models,
        installation_models=installation_models,
    )
    files.extend(agent_materialization.files)
    preserved.update(agent_materialization.preserved)
    for plan in plans:
        for skill_id in plan.skill_plan.skill_ids:
            if skill_id not in all_skill_ids:
                all_skill_ids.append(skill_id)
        materialized = plan_skill_materialization(root, harness, plan.skill_plan)
        existing_targets = {item.path for item in files}
        files.extend(
            item for item in materialized.files if item.path not in existing_targets
        )
        preserved.update(materialized.preserved)
    inventory = [
        AgentSkillInventory(
            agent_id=plan.agent.metadata.id,
            required_skill_ids=list(plan.skill_plan.skill_ids),
        )
        for plan in plans
    ]
    merged_inventory = list(config.agent_inventory)
    inventory_indices = {
        item.agent_id: index for index, item in enumerate(merged_inventory)
    }
    for item in inventory:
        if item.agent_id in inventory_indices:
            merged_inventory[inventory_indices[item.agent_id]] = item
        else:
            inventory_indices[item.agent_id] = len(merged_inventory)
            merged_inventory.append(item)
    if config.agent_inventory != merged_inventory:
        updated = config.model_copy(update={"agent_inventory": merged_inventory})
        files.append(
            ProjectFile(
                config_path,
                yaml.safe_dump(updated.model_dump(mode="json"), sort_keys=False),
                replace_existing=True,
            )
        )
    transaction = write_project_files(ProjectWritePlan(root, tuple(files)))
    coordination: CoordinationState | None = None
    coordination_diagnostic: RegistrationDiagnostic | None = None
    try:
        registration = register_or_reconcile_local_instance(
            index_path or coordination_index_path(), instance
        )
        coordination, coordination_diagnostic = coordination_outcome(registration)
    except Exception:
        coordination = "pending"
        coordination_diagnostic = None
    return ImplementStackResult(
        agent_ids=selected_ids,
        skill_ids=tuple(all_skill_ids),
        created_files=transaction.created_files,
        preserved_files=tuple(sorted(preserved, key=str)),
        transaction=transaction,
        family_id=instance.family_id,
        instance_id=instance.instance_id,
        resolved_root=root,
        coordination=coordination,
        coordination_diagnostic=coordination_diagnostic,
    )
