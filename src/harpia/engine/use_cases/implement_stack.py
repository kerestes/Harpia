"""Resolve an approved stack and materialize its canonical agents and skills."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    STACK_BASE_AGENT_IDS,
    plan_stack_agent_materialization,
    require_inventory_profile,
    resolve_profile_agent,
)
from harpia.catalog.loader import load_catalog
from harpia.config.coordination_index import (
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    register_or_reconcile_local_instance,
)
from harpia.config.global_config import load_global_config
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import AgentGenerationProfile, AgentSkillInventory
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import ImplementStackRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)
from harpia.skills import (
    plan_skill_materialization,
    resolve_approved_stack_plan,
)
from harpia.skills.loader import SkillLoader
from harpia.skills.materialization import verify_existing_skill_artifacts

ALWAYS_SELECTED_AGENTS = STACK_BASE_AGENT_IDS
COMPONENT_AGENT_IDS = frozenset(
    {
        "backend-developer",
        "frontend-developer",
        "database-specialist",
        "design-specialist",
    }
)


class MissingEffectiveRecipientError(ValueError):
    """A selected automatic skill has no selected recipient."""

    def __init__(self, skill_id: str):
        self.skill_id = skill_id
        super().__init__(f"Skill {skill_id} has no selected stack recipient")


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


def select_stack_agents(
    component_agent_ids: tuple[str, ...],
    technology_categories: tuple[str, ...] = (),
) -> tuple[str, ...]:
    """Keep the approved base and append explicit and stack-derived agents."""
    if not isinstance(component_agent_ids, tuple) or any(
        not isinstance(item, str) or item not in COMPONENT_AGENT_IDS
        for item in component_agent_ids
    ):
        raise ValueError("Invalid component agent selection")
    derived: list[str] = []
    if "storage" in technology_categories:
        derived.append("dba-reviewer")
    if "frontend_technology" in technology_categories:
        derived.extend(("screen-explorer", "screen-design-reviewer"))
    return tuple(
        dict.fromkeys((*ALWAYS_SELECTED_AGENTS, *component_agent_ids, *derived))
    )


def implement_stack(
    request: ImplementStackRequest, *, index_path: Path | None = None
) -> ImplementStackResult:
    """Validate the exact local instance, then plan and apply bounded writes.

    Resolution happens before any planning or write; all writes anchor at
    the resolved root and a sibling instance is never substituted.
    Central registration is never required: coordination registration is
    attempted best-effort only after the local transaction commits.
    """
    instance = resolve_local_instance(request.project_root, no_follow_metadata=True)
    root = instance.directory
    config = instance.metadata
    if config.skill_binding_completed:
        raise ValueError(
            "Cannot implement_stack after skill binding has completed; "
            "the project is closed for phase-one rebuilds."
        )
    config_path = root / ".harpia" / "project.yml"
    global_config = load_global_config()
    harness = selected_project_harness(config.harnesses)
    resource = resource_root()
    resolved_stack = resolve_approved_stack_plan(request.plan, resource_root=resource)
    catalog = load_catalog(resource)
    selected_categories = tuple(
        entity.category
        for entity in catalog.technologies.entities
        if entity.id in request.plan.technology_ids
    )
    selected_ids = select_stack_agents(request.component_agent_ids, selected_categories)
    loader = AgentLoader(resource)
    registry_ids = {entry.id for entry in loader.registry.agents}
    if not set(selected_ids) <= registry_ids:
        raise ValueError("Stack agent mapping refers to an unregistered agent")
    for entry in SkillLoader(resource).registry.skills:
        if not set(entry.stack_recipients) <= registry_ids:
            raise ValueError(f"Unknown stack recipient for skill: {entry.id}")
    for skill in resolved_stack.skills:
        if not skill.entry.stack_recipients:
            raise ValueError(f"Missing stack recipients for skill: {skill.entry.id}")
        if not set(skill.entry.stack_recipients).intersection(selected_ids):
            raise MissingEffectiveRecipientError(skill.entry.id)
    existing = {item.agent_id: item for item in config.agent_inventory}
    profiles: dict[str, AgentGenerationProfile] = {
        agent_id: require_inventory_profile(existing[agent_id])
        if agent_id in existing else "standard"
        for agent_id in selected_ids
    }
    plans = tuple(
        resolve_profile_agent(
            agent_id,
            profiles[agent_id],
            resources=resource,
            project_policy=config.policy,
            root=root,
            harness=harness,
            approved_stack_skill_ids=tuple(
                skill.entry.id
                for skill in resolved_stack.skills
                if agent_id in skill.entry.stack_recipients
            ),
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
    baseline_plans = {}
    for item in config.agent_inventory:
        if item.agent_id not in selected_ids:
            continue
        agent = loader.load(item.agent_id)
        role_ids = set(agent.metadata.skills)
        approved = tuple(
            skill_id for skill_id in item.required_skill_ids if skill_id not in role_ids
        )
        baseline = resolve_profile_agent(
            item.agent_id,
            profiles[item.agent_id],
            resources=resource,
            project_policy=config.policy,
            root=root,
            harness=harness,
            approved_stack_skill_ids=approved,
        )
        if tuple(item.required_skill_ids) != baseline.skill_plan.skill_ids:
            raise ValueError(f"Agent inventory conflict: {item.agent_id}")
        baseline_plans[item.agent_id] = baseline
    agent_materialization = plan_stack_agent_materialization(
        root,
        harness,
        plans,
        project_models=project_models,
        installation_models=installation_models,
        verify_existing=True,
        baseline_plans=baseline_plans,
        profiles=profiles,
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
        verify_existing_skill_artifacts(root, materialized)
    inventory = [
        AgentSkillInventory(
            agent_id=plan.agent.metadata.id,
            required_skill_ids=list(plan.skill_plan.skill_ids),
            generation_profile=profiles[plan.agent.metadata.id],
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
                expected_bytes=instance.metadata_bytes,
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
