"""Prepare a Harpia checkout for contributor development."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.agents.materialization import (
    DEVELOPER_PROFILE_AGENTS,
    DeveloperProfileMaterialization,
    plan_developer_profile_materialization,
)
from harpia.config.coordination_index import (
    CoordinationIndexLoadResult,
    CoordinationInstance,
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    derived_from_instance_id,
    families_by_display_name,
    find_family_and_instance_by_instance_id,
    load_coordination_index,
    register_or_reconcile_local_instance,
)
from harpia.config.global_config import GlobalConfigError, load_global_config
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import (
    AgentSkillInventory,
    LibraryVersions,
    ProjectConfig,
    ProjectIdentity,
    ProjectInfo,
    ProjectPolicy,
    StackSelection,
    create_project_identity,
    load_project_config,
)
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.engine.requests import DevSetupInteraction, DevSetupRequest
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)


@dataclass(frozen=True)
class DevSetupResult:
    """Summary of one contributor setup operation."""

    project: ProjectConfig
    address: str
    coordination: CoordinationState
    coordination_diagnostic: RegistrationDiagnostic | None
    agent_ids: tuple[str, ...]
    skill_ids: tuple[str, ...]
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...] = ()


DeveloperSetupResult = DevSetupResult


class DeveloperSetupError(ValueError):
    """Raised when contributor setup cannot safely be completed."""


DevSetupError = DeveloperSetupError


def _is_harpia_checkout(root: Path) -> bool:
    """Require both repository and canonical Harpia resource markers."""
    git_marker = root / ".git"
    return (
        (git_marker.is_dir() or git_marker.is_file())
        and (root / "pyproject.toml").is_file()
        and (root / "src" / "harpia").is_dir()
        and (root / "libraries" / "agents" / "registry.yml").is_file()
        and (root / "libraries" / "skills" / "registry.yml").is_file()
    )


def _existing_identity(config_path: Path) -> ProjectConfig | None:
    """Return a valid existing v2 config, treating recognized v1 as absent.

    Returns ``None`` when no file exists or when the file is a recognized
    schema-version-1 mapping (replaced wholesale by generated v2 metadata).
    Any other unreadable, non-mapping, unrecognized-version, or symlinked
    metadata fails closed without overwriting.
    """

    if config_path.is_symlink():
        raise DeveloperSetupError(
            f"Existing Harpia project metadata is a symlink: {config_path}"
        )
    if not config_path.exists():
        return None
    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise DeveloperSetupError(
            f"Existing Harpia project metadata is invalid: {config_path}"
        ) from exc
    if not isinstance(raw, dict):
        raise DeveloperSetupError(
            f"Existing Harpia project metadata is invalid: {config_path}"
        )
    schema_version = raw.get("schema_version")
    if type(schema_version) is int and schema_version == 1:
        return None
    if type(schema_version) is not int or schema_version != 2:
        raise DeveloperSetupError(
            f"Existing Harpia project metadata is invalid: {config_path}"
        )
    try:
        return load_project_config(config_path)
    except ValueError as exc:
        raise DeveloperSetupError(
            f"Existing Harpia project metadata is invalid: {config_path}"
        ) from exc


def _project_config(
    existing: ProjectConfig | None,
    identity: ProjectIdentity,
    harness: str,
    policy: ProjectPolicy,
    inventory: list[AgentSkillInventory],
) -> ProjectConfig:
    return ProjectConfig(
        schema_version=2,
        identity=identity,
        project=ProjectInfo(
            name="harpia",
            description=(existing.project.description if existing else ""),
        ),
        stack=existing.stack if existing else StackSelection(),
        harnesses=[harness],
        libraries=existing.libraries if existing else LibraryVersions(),
        policy=policy,
        agents=[],
        agent_inventory=inventory,
    )


def _still_presents_same_instance(
    entry: CoordinationInstance, instance_id: str, root: Path
) -> bool:
    try:
        resolved = resolve_local_instance(Path(entry.locator))
    except (
        LocalInstanceNotFoundError,
        LocalInstanceInvalidError,
        OSError,
        RuntimeError,
    ):
        return False
    return (
        resolved.directory != root
        and resolved.identity.instance_id == instance_id
    )


def _decide_identity(
    root: Path,
    existing: ProjectConfig | None,
    loaded: CoordinationIndexLoadResult,
) -> ProjectIdentity:
    """Decide the checkout identity before any project-file writes."""

    if existing is not None:
        identity = existing.identity
        if loaded.state == "unavailable":
            return identity
        found = find_family_and_instance_by_instance_id(
            loaded.index, identity.instance_id
        )
        if found is not None:
            family, entry = found
            if family.family_id != identity.family_id:
                raise DeveloperSetupError(
                    "Existing Harpia instance is indexed under a different "
                    f"family: {root}"
                )
            if entry.instance_role != identity.instance_role:
                raise DeveloperSetupError(
                    "Existing Harpia instance is indexed with a different "
                    f"role: {root}"
                )
            if entry.locator != str(root) and _still_presents_same_instance(
                entry, identity.instance_id, root
            ):
                raise DeveloperSetupError(
                    "Existing Harpia instance is a duplicate copy of the "
                    f"instance indexed at {entry.locator}: {root}"
                )
            return identity
        if identity.instance_role == "master":
            for family in loaded.index.families:
                if (
                    family.family_id == identity.family_id
                    and family.master_instance_id is not None
                    and family.master_instance_id != identity.instance_id
                ):
                    raise DeveloperSetupError(
                        "Existing Harpia instance claims master for a family "
                        f"that already has a different master: {root}"
                    )
        return identity

    if loaded.state == "unavailable":
        return create_project_identity("harpia")
    matches = families_by_display_name(loaded.index, "harpia")
    if len(matches) > 1:
        raise DeveloperSetupError(
            "Multiple project families named 'harpia' are known "
            f"({len(matches)} matching families); refusing to pick one "
            "silently. Nothing was written. Repair the coordination index "
            "so only one family is named 'harpia', then rerun dev setup."
        )
    if len(matches) == 1:
        family = matches[0]
        if family.master_instance_id is None and not family.instances:
            raise DeveloperSetupError(
                "Known Harpia family has no known instance to derive from "
                "(1 matching family). Nothing was written. Repair the "
                "coordination index (remove the empty family), then rerun "
                "dev setup."
            )
        return create_project_identity(
            "harpia",
            family_id=family.family_id,
            instance_role="worktree",
            derived_from_instance_id=derived_from_instance_id(family),
        )
    return create_project_identity("harpia")


def _changed_targets(
    candidates: DeveloperProfileMaterialization, preserved: tuple[Path, ...]
) -> tuple[Path, ...]:
    preserved_set = set(preserved)
    changed: list[Path] = []
    for item in candidates.files:
        if item.path not in preserved_set:
            continue
        if item.path.is_symlink():
            raise DeveloperSetupError(
                f"Exact Harpia target is a symlink and cannot be replaced: {item.path}"
            )
        try:
            current = item.path.read_text(encoding="utf-8")
        except OSError as exc:
            raise DeveloperSetupError(
                f"Cannot inspect existing Harpia target: {item.path}"
            ) from exc
        if current != item.content:
            changed.append(item.path)
    return tuple(changed)


def _notify_degradations(
    interaction: DevSetupInteraction | None, degradations: tuple[str, ...]
) -> None:
    if interaction is None:
        return
    for degradation in degradations:
        interaction.inform(
            "Best-effort agent filesystem boundary: "
            f"{degradation}. The selected harness does not enforce this "
            "per-agent path restriction natively."
        )


def dev_setup(request: DevSetupRequest) -> DevSetupResult:
    """Validate, materialize, and register one Harpia contributor checkout."""
    root = request.project_root.expanduser().resolve()
    if not root.is_dir():
        raise DeveloperSetupError(f"Project target is not a directory: {root}")
    if not _is_harpia_checkout(root):
        raise DeveloperSetupError(
            "Developer setup must be run from a Harpia checkout containing the "
            "repository and canonical library markers."
        )

    try:
        global_config = load_global_config(request.global_config_path)
    except GlobalConfigError as exc:
        raise DeveloperSetupError(str(exc)) from exc

    policy = ProjectPolicy.free_with_git_restrictions()
    config_path = root / ".harpia" / "project.yml"
    index_path = coordination_index_path()
    existing = _existing_identity(config_path)
    loaded = load_coordination_index(index_path)
    identity = _decide_identity(root, existing, loaded)
    installation_models = tuple(global_config.harness.model_preferences)[:2]
    try:
        materialization = plan_developer_profile_materialization(
            root,
            global_config.harness.name,
            policy,
            installation_models=installation_models,
        )
        inventory = [
            AgentSkillInventory(
                agent_id=plan.agent.metadata.id,
                required_skill_ids=list(plan.skill_plan.skill_ids),
            )
            for plan in materialization.plans
        ]
        config = _project_config(
            existing, identity, global_config.harness.name, policy, inventory
        )
    except DeveloperSetupError:
        raise
    except (OSError, ValueError) as exc:
        raise DeveloperSetupError(f"Developer setup planning failed: {exc}") from exc
    address = str(root)
    config_content = yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False)
    files: list[ProjectFile] = []
    if not config_path.exists() or config_path.read_bytes() != config_content.encode():
        files.append(
            ProjectFile(
                config_path, config_content, replace_existing=config_path.exists()
            )
        )

    # First plan only observes collisions. Exact generated targets are idempotent;
    # changed Harpia targets require an explicit operator decision.
    try:
        candidates = plan_developer_profile_materialization(
            root,
            global_config.harness.name,
            policy,
            replace_targets=materialization.preserved,
            installation_models=installation_models,
        )
        replacements = _changed_targets(candidates, materialization.preserved)
    except DeveloperSetupError:
        raise
    except (OSError, ValueError) as exc:
        raise DeveloperSetupError(f"Developer setup planning failed: {exc}") from exc
    if replacements:
        interaction = request.interaction
        if interaction is None or not interaction.confirm_replacement(
            "Harpia developer agent/skill", replacements
        ):
            raise DeveloperSetupError(
                "Harpia developer agent/skill replacement was not confirmed."
            )

    try:
        final_materialization = plan_developer_profile_materialization(
            root,
            global_config.harness.name,
            policy,
            replace_targets=replacements,
            installation_models=installation_models,
        )
    except (OSError, ValueError) as exc:
        raise DeveloperSetupError(f"Developer setup planning failed: {exc}") from exc
    files.extend(final_materialization.files)
    _notify_degradations(request.interaction, final_materialization.degradations)

    try:
        transaction = write_project_files(ProjectWritePlan(root, tuple(files)))
    except ProjectWriteError as exc:
        raise DeveloperSetupError(str(exc)) from exc

    # Best-effort central coordination: the local transaction has committed,
    # so no registration outcome may roll back the generated project files.
    registration = register_or_reconcile_local_instance(
        index_path, LocalInstance(root, config)
    )
    coordination, coordination_diagnostic = coordination_outcome(registration)

    preserved = tuple(
        dict.fromkeys((*materialization.preserved, *final_materialization.preserved))
    )
    skill_ids = tuple(
        dict.fromkeys(
            skill_id
            for plan in materialization.plans
            for skill_id in plan.skill_plan.skill_ids
        )
    )
    return DevSetupResult(
        project=config,
        address=address,
        coordination=coordination,
        coordination_diagnostic=coordination_diagnostic,
        agent_ids=DEVELOPER_PROFILE_AGENTS,
        skill_ids=skill_ids,
        created_files=transaction.created_files,
        preserved_files=preserved,
    )


developer_setup = dev_setup


__all__ = [
    "DEVELOPER_PROFILE_AGENTS",
    "DevSetupError",
    "DevSetupRequest",
    "DevSetupResult",
    "DeveloperSetupError",
    "DeveloperSetupResult",
    "dev_setup",
    "developer_setup",
]
