"""Additive, instance-bound materialization of one registered agent."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    _read_native_regular_bytes,
    initial_additive_profile,
    plan_agent_skill_materialization,
    plan_inventory_agent,
)
from harpia.config.global_config import load_global_config
from harpia.config.project_config import AgentSkillInventory
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import MaterializeAgentRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)
from harpia.skills.materialization import verify_existing_skill_artifacts


@dataclass(frozen=True)
class MaterializeAgentResult:
    agent_id: str
    materialized: bool
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...]
    restart_harness: bool
    next_agent: str
    handoff: str
    transaction: ProjectWriteTransaction | None = None
    family_id: str | None = None
    instance_id: str | None = None
    resolved_root: Path | None = None


def materialize_agent(request: MaterializeAgentRequest) -> MaterializeAgentResult:
    """Materialize one additive agent without replacing existing artifacts."""
    if not isinstance(request, MaterializeAgentRequest):
        raise ValueError("materialize_agent requires a typed request")
    instance = resolve_local_instance(request.directory, no_follow_metadata=True)
    root = instance.directory
    config = instance.metadata
    resource = resource_root()
    loader = AgentLoader(resource)
    agent = loader.load(request.agent_id)
    global_config = load_global_config()
    harness = selected_project_harness(config.harnesses)
    existing_inventory = next(
        (item for item in config.agent_inventory if item.agent_id == agent.metadata.id),
        None,
    )
    entry = existing_inventory or AgentSkillInventory(
        agent_id=agent.metadata.id,
        generation_profile=initial_additive_profile(agent.metadata.id),
    )
    planned_agent, resolved = plan_inventory_agent(
        root, harness, config, entry, tuple(global_config.harness.model_preferences),
        resources=resource,
    )
    target = root / planned_agent.path
    files: list[ProjectFile] = []
    preserved: set[Path] = set()
    if target.exists() or target.is_symlink():
        current = _read_native_regular_bytes(root, target)
        if current != planned_agent.content.encode("utf-8"):
            raise ValueError(
                "Agent target conflict: existing definition is not Harpia-owned"
            )
        preserved.add(target)
    else:
        files.append(planned_agent)
    skills = plan_agent_skill_materialization(root, harness, resolved)
    verify_existing_skill_artifacts(root, skills)
    files.extend(skills.files)
    preserved.update(skills.preserved)
    expected_inventory = AgentSkillInventory(
        agent_id=agent.metadata.id,
        required_skill_ids=list(resolved.skill_plan.skill_ids),
        generation_profile=entry.generation_profile,
    )
    if existing_inventory is not None and existing_inventory != expected_inventory:
        raise ValueError(
            "Agent inventory conflict: existing required skills differ from the "
            "registered agent plan"
        )
    inventory = list(config.agent_inventory)
    if existing_inventory is None:
        inventory.append(expected_inventory)
        inventory.sort(key=lambda item: item.agent_id)
    config_path = root / ".harpia" / "project.yml"
    if existing_inventory is None:
        updated = config.model_copy(update={"agent_inventory": inventory})
        files.append(
            ProjectFile(
                config_path,
                yaml.safe_dump(updated.model_dump(mode="json"), sort_keys=False),
                replace_existing=True,
                expected_bytes=instance.metadata_bytes,
            )
        )
    transaction = (
        write_project_files(ProjectWritePlan(root, tuple(files))) if files else None
    )
    verify_existing_skill_artifacts(root, skills, require_all=True)
    return MaterializeAgentResult(
        agent_id=agent.metadata.id,
        materialized=True,
        created_files=transaction.created_files if transaction else (),
        preserved_files=tuple(sorted(preserved, key=str)),
        restart_harness=True,
        next_agent="architect",
        handoff="Restart the harness and choose architect.",
        transaction=transaction,
        family_id=instance.family_id,
        instance_id=instance.instance_id,
        resolved_root=root,
    )


__all__ = ["MaterializeAgentResult", "materialize_agent"]
