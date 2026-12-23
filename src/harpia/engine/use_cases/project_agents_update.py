"""Inspect and apply independently approved updates to inventoried agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, get_args

from harpia.agents.materialization import (
    _native_agent_relative_path,
    current_installation_models,
    plan_agent_skill_materialization,
    plan_inventory_agent,
    require_inventory_profile,
)
from harpia.agents.reviewer_models import REVIEWER_AGENT_IDS
from harpia.config.global_config import HarnessName
from harpia.config.project_config import AgentSkillInventory
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    resolve_local_instance,
)
from harpia.engine.use_cases.harness_selection import selected_project_harness
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWriteInterrupted,
    ProjectWritePlan,
    read_regular_file_bytes,
    write_project_files,
)
from harpia.skills.materialization import verify_existing_skill_artifacts

AgentState = Literal[
    "equal", "different/indeterminate", "missing", "unsafe/unverifiable"
]
_SUPPORTED_HARNESSES = get_args(HarnessName)


class ProjectAgentsUpdateError(ValueError):
    """The exact project's inventory cannot be used for updates."""


@dataclass(frozen=True)
class AgentUpdateItem:
    agent_id: str
    target: Path
    state: AgentState
    blocked: str | None = None
    current: bytes | None = field(default=None, repr=False)
    proposed: str | None = field(default=None, repr=False)

    @property
    def eligible(self) -> bool:
        return self.blocked is None and self.state in {
            "different/indeterminate", "missing"
        }


@dataclass(frozen=True)
class AgentUpdatePlan:
    directory: Path
    root: Path
    harness: str
    items: tuple[AgentUpdateItem, ...]
    metadata_bytes: bytes = field(repr=False)


@dataclass(frozen=True)
class AgentApplyOutcome:
    path: Path
    failure: str | None = None
    recovery_paths: tuple[Path, ...] = ()
    interrupted: bool = False


def _current_target(root: Path, target: Path) -> bytes | None:
    try:
        return read_regular_file_bytes(target, root=root)
    except FileNotFoundError:
        return None


def _inspect_agent(
    instance: LocalInstance, harness: str, entry: AgentSkillInventory
) -> AgentUpdateItem:
    root = instance.directory
    agent_id = entry.agent_id
    target = root / _native_agent_relative_path(harness, agent_id)
    try:
        current = _current_target(root, target)
        if current is not None:
            current.decode("utf-8")
    except (OSError, UnicodeError):
        return AgentUpdateItem(
            agent_id, target, "unsafe/unverifiable",
            "Target is not a safely readable regular UTF-8 file.",
        )
    try:
        models = (
            current_installation_models()
            if agent_id in REVIEWER_AGENT_IDS and not instance.metadata.agents
            else ()
        )
        native, resolved = plan_inventory_agent(
            root, harness, instance.metadata, entry, models
        )
        if root / native.path != target:
            raise ValueError("Renderer returned an unexpected agent target.")
    except (OSError, ValueError) as exc:
        return AgentUpdateItem(agent_id, target, "unsafe/unverifiable", str(exc))
    state: AgentState = (
        "missing" if current is None
        else "equal" if current == native.content.encode("utf-8")
        else "different/indeterminate"
    )
    blocked = None
    try:
        if tuple(entry.required_skill_ids) != resolved.skill_plan.skill_ids:
            raise ValueError(
                "Current required skills differ from the recorded inventory; "
                "this command cannot change skills or bindings."
            )
        skills = plan_agent_skill_materialization(root, harness, resolved)
        verify_existing_skill_artifacts(root, skills, require_all=True)
    except (OSError, ValueError) as exc:
        blocked = str(exc)
    return AgentUpdateItem(agent_id, target, state, blocked, current, native.content)


def inspect_project_agents(directory: Path) -> AgentUpdatePlan:
    """Resolve the nearest exact instance and build a fresh, read-only plan."""
    directory = directory.absolute()
    try:
        instance = resolve_local_instance(directory, no_follow_metadata=True)
    except LocalInstanceInvalidError as exc:
        raise ProjectAgentsUpdateError(
            f"{exc}. Verify the nearest project.yml, canonical agent/skill IDs "
            "and supported generation_profile values. No migration is performed."
        ) from exc
    harness = selected_project_harness(instance.metadata.harnesses)
    if harness not in _SUPPORTED_HARNESSES:
        raise ProjectAgentsUpdateError(
            f"Unsupported project harness: {harness}. Verify the harness in "
            f".harpia/project.yml; supported values: {', '.join(_SUPPORTED_HARNESSES)}."
        )
    inventory = sorted(
        instance.metadata.agent_inventory, key=lambda entry: entry.agent_id
    )
    for entry in inventory:
        try:
            require_inventory_profile(entry)
        except ValueError as exc:
            raise ProjectAgentsUpdateError(
                f"{instance.directory / '.harpia/project.yml'}: {exc}. "
                "A recorded supported profile is required; no migration is performed."
            ) from exc
    assert instance.metadata_bytes is not None
    return AgentUpdatePlan(
        directory, instance.directory, harness,
        tuple(_inspect_agent(instance, harness, entry) for entry in inventory),
        instance.metadata_bytes,
    )


def _revalidate_instance(plan: AgentUpdatePlan) -> LocalInstance:
    try:
        instance = resolve_local_instance(plan.directory, no_follow_metadata=True)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ProjectAgentsUpdateError(
            "Nearest project metadata became unreadable or invalid; rerun --check."
        ) from exc
    if (
        instance.directory != plan.root
        or instance.metadata_bytes != plan.metadata_bytes
    ):
        raise ProjectAgentsUpdateError(
            "Nearest project metadata changed; rerun --check."
        )
    return instance


def apply_approved_agent(plan: AgentUpdatePlan, agent_id: str) -> AgentApplyOutcome:
    """Apply one item after affirmative consent; revalidate before any write."""
    item = next(
        (candidate for candidate in plan.items if candidate.agent_id == agent_id), None
    )
    if item is None or not item.eligible or item.proposed is None:
        raise ProjectAgentsUpdateError(f"No eligible planned update for {agent_id}.")
    try:
        instance = _revalidate_instance(plan)
        entry = next(item for item in instance.metadata.agent_inventory
                     if item.agent_id == agent_id)
        refreshed = _inspect_agent(instance, plan.harness, entry)
        if refreshed.state == "unsafe/unverifiable":
            raise ProjectAgentsUpdateError(
                f"Target or installed package became unverifiable: {refreshed.blocked}"
            )
        if refreshed.current != item.current:
            raise ProjectAgentsUpdateError("Target bytes changed; rerun --check.")
        if refreshed.blocked:
            raise ProjectAgentsUpdateError(
                f"Required skills no longer verify: {refreshed.blocked}"
            )
        if refreshed.proposed != item.proposed:
            raise ProjectAgentsUpdateError("Proposed rendering changed; rerun --check.")
        _revalidate_instance(plan)
        if _current_target(plan.root, item.target) != item.current:
            raise ProjectAgentsUpdateError("Target bytes changed; rerun --check.")
        write_project_files(
            ProjectWritePlan(plan.root, (ProjectFile(
                item.target, item.proposed,
                replace_existing=item.current is not None, expected_bytes=item.current,
            ),)),
            rollback_on_interrupt=True,
        )
    except KeyboardInterrupt as exc:
        recovery_paths = (
            exc.recovery_paths if isinstance(exc, ProjectWriteInterrupted) else ()
        )
        return AgentApplyOutcome(
            item.target,
            "Current result is uncertain; inspect the target and its directory, "
            "then rerun --check.",
            recovery_paths,
            interrupted=True,
        )
    except ProjectWriteError as exc:
        return AgentApplyOutcome(item.target, str(exc), exc.recovery_paths)
    except (OSError, ValueError) as exc:
        return AgentApplyOutcome(item.target, str(exc))
    return AgentApplyOutcome(item.target)
