"""Exact-instance project skill binding and second-phase materialization."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    initial_additive_profile,
    plan_agent_skill_materialization,
    plan_bound_agent_materialization,
    require_inventory_profile,
    resolve_profile_agent,
)
from harpia.config.global_config import load_global_config
from harpia.config.project_config import AgentSkillBinding, AgentSkillInventory
from harpia.config.project_origin import resolve_local_instance
from harpia.config.resources import resource_root
from harpia.engine.requests import BindSkillsRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)
from harpia.skills.contextual import BoundSkillSelection
from harpia.skills.loader import SkillLoader
from harpia.skills.materialization import (
    SkillMaterializationError,
    verify_existing_skill_artifacts,
)


class BindingRollbackIncompleteError(RuntimeError):
    """Report only instance-relative paths left for manual recovery."""

    def __init__(self, recovery_paths: tuple[str, ...]) -> None:
        self.recovery_paths = recovery_paths
        super().__init__("Skill binding rollback incomplete")


class InvalidBindingSelectionError(ValueError):
    """The explicitly selected skills are invalid."""


class DivergentBindingError(ValueError):
    """An agent already has a different binding."""


class BindingSkillArtifactError(ValueError):
    """Existing skill artifacts cannot safely be reused."""


@dataclass(frozen=True)
class BindSkillsResult:
    agent_id: str
    skill_ids: tuple[str, ...]
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...]
    restart_harness: bool
    next_agent: str
    handoff: str
    transaction: ProjectWriteTransaction | None = None
    family_id: str | None = None
    instance_id: str | None = None
    resolved_root: Path | None = None


def _replace_config_if_unchanged(
    root: Path,
    path: Path,
    expected: bytes,
    replacement: bytes,
    materialized_files: tuple[ProjectFile, ...],
) -> ProjectWriteTransaction:
    """Atomically apply native files and config as one recoverable transaction."""
    plan = ProjectWritePlan(
        root,
        (
            *materialized_files,
            ProjectFile(
                path,
                replacement.decode("utf-8"),
                replace_existing=True,
                expected_bytes=expected,
            ),
        ),
    )
    try:
        return write_project_files(plan)
    except ProjectWriteError as exc:
        if exc.recovery_paths:
            relative_paths = []
            for recovery_path in exc.recovery_paths:
                try:
                    relative = recovery_path.relative_to(root)
                    if ".." in relative.parts:
                        raise ValueError("unsafe recovery path")
                    relative_paths.append(relative.as_posix())
                except ValueError:
                    # Preserve the signal without leaking an external path.
                    continue
            raise BindingRollbackIncompleteError(tuple(relative_paths)) from None
        raise ValueError(f"Project config conflict: write failed for {path}") from exc


def _agent_target(root: Path, harness: str, agent_id: str) -> Path:
    suffix = ".toml" if harness == "Codex" else ".md"
    directory = {
        "OpenCode": ".opencode",
        "Codex": ".codex",
        "Claude Code": ".claude",
    }.get(harness)
    if directory is None:
        raise ValueError(f"Unsupported selected harness: {harness}")
    return root / directory / "agents" / f"{agent_id}{suffix}"


def _canonical_ids(skill_ids: tuple[str, ...]) -> tuple[str, ...]:
    if not skill_ids:
        raise InvalidBindingSelectionError("At least one skill must be selected")
    if any(
        not isinstance(skill_id, str) or not skill_id.strip() for skill_id in skill_ids
    ):
        raise InvalidBindingSelectionError("skill IDs must be non-blank strings")
    normalized = tuple(skill_id.strip() for skill_id in skill_ids)
    if len(normalized) != len(set(normalized)):
        raise InvalidBindingSelectionError("skill IDs must not contain duplicates")
    return tuple(sorted(normalized))


def bind_skills(request: BindSkillsRequest) -> BindSkillsResult:
    """Validate, persist, and materialize one confirmed project binding.

    Local-instance resolution is deliberately the first operation.  The
    project config and all registry validation therefore belong to that exact
    root, and no sibling instance can supply state for the write.
    """
    instance = resolve_local_instance(request.directory, no_follow_metadata=True)
    root = instance.directory
    config = instance.metadata
    config_path = root / ".harpia" / "project.yml"
    expected_config = instance.metadata_bytes
    if expected_config is None:
        raise ValueError(
            "Project config conflict: semantic metadata snapshot is unavailable."
        )
    selected_ids = _canonical_ids(request.skill_ids)
    resource = resource_root()
    agent = AgentLoader(resource).load(request.agent_id)
    registry = SkillLoader(resource).registry
    for skill_id in selected_ids:
        try:
            entry = registry.by_id(skill_id)
        except KeyError as exc:
            raise InvalidBindingSelectionError(f"Unknown skill ID: {skill_id}") from exc
        if entry.classification == "identity":
            raise InvalidBindingSelectionError(
                f"Identity skill cannot be project-bound: {skill_id}"
            )

    existing = next(
        (
            binding
            for binding in config.skill_bindings
            if binding.agent_id == agent.metadata.id
        ),
        None,
    )
    if existing is not None and tuple(existing.skill_ids) != selected_ids:
        raise DivergentBindingError(
            "A divergent skill binding already exists for this agent; "
            "reconfiguration is not supported."
        )
    if config.skill_binding_completed and existing is not None:
        return BindSkillsResult(
            agent_id=agent.metadata.id,
            skill_ids=selected_ids,
            created_files=(),
            preserved_files=(),
            restart_harness=True,
            next_agent="architect",
            handoff="Restart the harness and choose architect.",
            family_id=instance.family_id,
            instance_id=instance.instance_id,
            resolved_root=root,
        )

    existing_inventory = next(
        (item for item in config.agent_inventory if item.agent_id == agent.metadata.id),
        None,
    )
    role_ids = set(agent.metadata.skills)
    existing_bound_ids = set(existing.skill_ids) if existing is not None else set()
    approved_stack_skill_ids = (
        tuple(
            skill_id
            for skill_id in existing_inventory.required_skill_ids
            if skill_id not in role_ids and skill_id not in existing_bound_ids
        )
        if existing_inventory is not None
        else ()
    )
    bound_selection = BoundSkillSelection(
        role=agent.metadata.role,
        skill_ids=list(selected_ids),
    )
    global_config = load_global_config()
    harness = selected_project_harness(config.harnesses)
    project_models = tuple(
        declaration.model
        for declaration in config.agents
        if declaration.agent == harness
    )
    installation_models = tuple(global_config.harness.model_preferences)[:2]
    # Resolve once with the installation-wide harness used for materialization.
    profile = (
        require_inventory_profile(existing_inventory)
        if existing_inventory is not None
        else initial_additive_profile(agent.metadata.id)
    )
    resolved = resolve_profile_agent(
        agent.metadata.id,
        profile,
        resources=resource,
        project_policy=config.policy,
        root=root,
        harness=harness,
        bound_selection=bound_selection,
        approved_stack_skill_ids=approved_stack_skill_ids,
    )
    skill_materialization = plan_agent_skill_materialization(root, harness, resolved)
    try:
        verify_existing_skill_artifacts(root, skill_materialization)
    except SkillMaterializationError as exc:
        raise BindingSkillArtifactError("Skill artifact conflict") from exc
    replacement = _agent_target(root, harness, agent.metadata.id)
    materialization = plan_bound_agent_materialization(
        root,
        harness,
        agent.metadata.id,
        selected_ids,
        approved_stack_skill_ids=approved_stack_skill_ids,
        project_models=project_models,
        installation_models=installation_models,
        project_policy=config.policy,
        replace_targets=(replacement,),
        generation_profile=profile,
    )

    bindings = [
        binding
        for binding in config.skill_bindings
        if binding.agent_id != agent.metadata.id
    ]
    bindings.append(
        AgentSkillBinding(agent_id=agent.metadata.id, skill_ids=list(selected_ids))
    )
    bindings.sort(key=lambda binding: binding.agent_id)
    inventory = list(config.agent_inventory)
    inventory_item = AgentSkillInventory(
        agent_id=agent.metadata.id,
        required_skill_ids=list(resolved.skill_plan.skill_ids),
        generation_profile=profile,
    )
    inventory_indices = {item.agent_id: index for index, item in enumerate(inventory)}
    if agent.metadata.id in inventory_indices:
        inventory[inventory_indices[agent.metadata.id]] = inventory_item
    else:
        inventory.append(inventory_item)
    updated = config.model_copy(
        update={
            "skill_bindings": bindings,
            "agent_inventory": inventory,
            "skill_binding_completed": True,
        }
    )
    config_content = yaml.safe_dump(updated.model_dump(mode="json"), sort_keys=False)
    files: list[ProjectFile] = []
    preserved = set(materialization.preserved)
    files.extend(materialization.files)
    transaction = _replace_config_if_unchanged(
        root,
        config_path,
        expected_config,
        config_content.encode("utf-8"),
        tuple(files),
    )
    return BindSkillsResult(
        agent_id=agent.metadata.id,
        skill_ids=selected_ids,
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


__all__ = ["BindSkillsResult", "bind_skills"]
