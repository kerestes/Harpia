"""Prepare a Harpia checkout for contributor development."""

from __future__ import annotations

import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, get_args

import yaml

from harpia.agents.materialization import (
    DEVELOPER_PROFILE_AGENTS,
    DeveloperProfileMaterialization,
    _read_native_regular_bytes,
    plan_developer_profile_materialization,
    require_inventory_profile,
)
from harpia.agents.reviewer_models import (
    ReviewerModelResolution,
    resolve_reviewer_model_assignment,
)
from harpia.config.coordination_index import (
    CoordinationIndexLoadResult,
    CoordinationInstance,
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    families_by_display_name,
    find_family_and_instance_by_instance_id,
    load_coordination_index,
    newest_instance_id,
    register_or_reconcile_local_instance,
)
from harpia.config.global_config import (
    GlobalConfigError,
    load_global_config,
)
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import (
    AgentModelDeclaration,
    AgentSkillInventory,
    LibraryVersions,
    ProjectConfig,
    ProjectIdentity,
    ProjectInfo,
    ProjectPolicy,
    StackSelection,
    _validate_project_config,
    create_project_identity,
)
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.engine.requests import DevSetupInteraction, DevSetupRequest
from harpia.engine.use_cases.harness_selection import (
    HarnessSelectionError,
    configure_undecided_system_one,
    select_registered_harness,
)
from harpia.scaffolding.writer import (
    ProjectBinaryFile,
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)

CoordinationDiagnostic = RegistrationDiagnostic | Literal["locator_healed"]


@dataclass(frozen=True)
class DevSetupResult:
    """Summary of one contributor setup operation."""

    project: ProjectConfig
    address: str
    coordination: CoordinationState
    coordination_diagnostic: CoordinationDiagnostic | None
    agent_ids: tuple[str, ...]
    skill_ids: tuple[str, ...]
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...] = ()
    locator_healed: bool = False
    previous_derived_from_instance_id: str | None = None
    new_derived_from_instance_id: str | None = None
    backup_path: Path | None = None
    discarded_fields: tuple[str, ...] = ()
    retired_inventory: tuple[str, ...] = ()
    retired_skills: tuple[str, ...] = ()
    possible_orphans: tuple[str, ...] = ()
    reviewer_assignment: ReviewerModelResolution | None = None


@dataclass(frozen=True)
class DevSetupPreview:
    classification: str
    identity_decision: str
    coordination: str
    created_targets: tuple[str, ...]
    changed_targets: tuple[str, ...]
    repair: bool
    refresh: bool
    backup_path: str | None = None
    discarded_fields: tuple[str, ...] = ()
    diagnostic: str | None = None
    retired_inventory: tuple[str, ...] = ()
    retired_skills: tuple[str, ...] = ()
    possible_orphans: tuple[str, ...] = ()
    replacement_action: str = "none"
    limitation: str = (
        "CLI startup may write a managed log. Snapshot checks are not atomic "
        "compare-and-swap; rollback is not durable crash recovery."
    )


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


@dataclass(frozen=True)
class MetadataSnapshot:
    classification: str
    raw: bytes | None = None
    config: ProjectConfig | None = None
    identity: ProjectIdentity | None = None
    identity_data: dict[str, object] | None = None
    discarded: tuple[str, ...] = ()
    diagnostic: str | None = None
    inventory_ids: tuple[str, ...] = ()
    skill_ids: tuple[str, ...] = ()


class _UniqueLoader(yaml.SafeLoader):
    pass


def _unique_mapping(
    loader: _UniqueLoader, node: yaml.MappingNode
) -> dict[object, object]:
    result: dict[object, object] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ValueError("Duplicate metadata key")
        result[key] = loader.construct_object(value_node)
    return result


_UniqueLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping
)


def _current_schema_version() -> object:
    versions = get_args(ProjectConfig.model_fields["schema_version"].annotation)
    return versions[0] if len(versions) == 1 else None


def classify_checkout_metadata(root: Path) -> MetadataSnapshot:
    """Inspect checkout metadata without following symlinks or mutating state."""
    parent = root / ".harpia"
    path = parent / "project.yml"
    try:
        try:
            parent_mode = parent.lstat().st_mode
        except FileNotFoundError:
            return MetadataSnapshot("absent")
        if not stat.S_ISDIR(parent_mode):
            return MetadataSnapshot(
                "unsafe", diagnostic="Metadata directory is unsafe."
            )
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return MetadataSnapshot("absent")
        if not stat.S_ISREG(mode):
            return MetadataSnapshot(
                "unsafe", diagnostic="Metadata is not a regular file."
            )
        parent_fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fd = os.open(
                path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd
            )
            try:
                opened = os.fstat(fd)
                if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(
                    opened, path.lstat()
                ):
                    raise OSError("Metadata changed while opening")
                with os.fdopen(fd, "rb") as stream:
                    fd = -1
                    raw = stream.read()
            finally:
                if fd != -1:
                    os.close(fd)
        finally:
            os.close(parent_fd)
    except OSError:
        return MetadataSnapshot("unsafe", diagnostic="Cannot safely read metadata.")
    try:
        data = yaml.load(raw, Loader=_UniqueLoader)
        if not isinstance(data, dict):
            raise ValueError("Metadata is not a mapping")
        try:
            config = _validate_project_config(raw, path)
        except (ValueError, RecursionError):
            config = None
        identity_data = data.get("identity")
        if not isinstance(identity_data, dict) or not all(
            isinstance(key, str) for key in identity_data
        ):
            raise ValueError("Identity cannot be extracted")
        identity = ProjectIdentity.model_validate(identity_data)
        if config is not None:
            return MetadataSnapshot(
                "valid",
                raw=raw,
                config=config,
                identity=config.identity,
                identity_data=identity_data,
            )
        version = data.get("schema_version")
        current_version = _current_schema_version()
        if type(version) is not int or type(current_version) is not int:
            raise ValueError("Schema version cannot be ordered")
        if version > current_version:
            raise ValueError("Metadata schema is newer than this implementation")
        discarded = tuple(sorted(str(key) for key in data if key != "identity"))
        inventory = data.get("agent_inventory")
        ids = (
            tuple(
                dict.fromkeys(
                    item["agent_id"]
                    for item in inventory
                    if isinstance(item, dict)
                    and isinstance(item.get("agent_id"), str)
                    and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", item["agent_id"])
                )
            )
            if isinstance(inventory, list)
            else ()
        )
        skills = (
            tuple(
                dict.fromkeys(
                    skill
                    for item in inventory
                    if isinstance(item, dict)
                    and isinstance(item.get("required_skill_ids"), list)
                    for skill in item["required_skill_ids"]
                    if isinstance(skill, str)
                    and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill)
                )
            )
            if isinstance(inventory, list)
            else ()
        )
        return MetadataSnapshot(
            "repairable",
            raw=raw,
            identity=identity,
            identity_data=identity_data,
            discarded=discarded,
            inventory_ids=ids,
            skill_ids=skills,
        )
    except (
        ValueError,
        TypeError,
        yaml.YAMLError,
        RecursionError,
        OverflowError,
    ) as exc:
        return MetadataSnapshot(
            "invalid",
            raw=raw,
            diagnostic=(
                f"Invalid Harpia project metadata; cannot repair safely: {exc}. "
                "Restore valid metadata with its original identity."
            ),
        )


def _project_config(
    existing: ProjectConfig | None,
    identity: ProjectIdentity,
    harness: str,
    policy: ProjectPolicy,
    inventory: list[AgentSkillInventory],
    agents: list[AgentModelDeclaration],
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
        agents=agents,
        agent_inventory=inventory,
        skill_bindings=existing.skill_bindings if existing else [],
        skill_binding_completed=existing.skill_binding_completed if existing else False,
    )


def _still_presents_same_instance(
    entry: CoordinationInstance, instance_id: str, root: Path, *, repair: bool
) -> bool:
    try:
        resolved = resolve_local_instance(Path(entry.locator))
    except (
        LocalInstanceNotFoundError,
        LocalInstanceInvalidError,
        OSError,
        RuntimeError,
    ):
        location = Path(entry.locator)
        for directory in (location, *location.parents):
            marker = directory / ".harpia" / "project.yml"
            if marker.exists() or marker.is_symlink():
                if directory == root:
                    return False
                snapshot = classify_checkout_metadata(directory)
                if repair and snapshot.identity is None:
                    raise DeveloperSetupError(
                        "Cannot verify the indexed checkout's identity; "
                        "resolve the potential duplicate before repair."
                    ) from None
                return (
                    snapshot.identity is not None
                    and snapshot.identity.instance_id == instance_id
                )
        return False
    return resolved.directory != root and resolved.identity.instance_id == instance_id


def _decide_identity(
    root: Path,
    existing: ProjectIdentity | None,
    loaded: CoordinationIndexLoadResult,
    *,
    repair: bool = False,
) -> ProjectIdentity:
    """Decide the checkout identity before any project-file writes."""

    if existing is not None:
        identity = existing
        if loaded.state == "unavailable":
            return identity
        parents = {
            entry.instance_id: entry.derived_from_instance_id
            for family in loaded.index.families
            for entry in family.instances
        }
        parents[identity.instance_id] = identity.derived_from_instance_id
        seen: set[str] = set()
        node: str | None = identity.instance_id
        while node is not None and node in parents:
            if node in seen:
                raise DeveloperSetupError(
                    "The proposed identity creates a derivation cycle."
                )
            seen.add(node)
            node = parents[node]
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
            if entry.locator != str(root) and _still_presents_same_instance(
                entry, identity.instance_id, root, repair=repair
            ):
                raise DeveloperSetupError(
                    "Existing Harpia instance is a duplicate copy of the "
                    f"instance indexed at {entry.locator}: {root}"
                )
            return identity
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
        if not family.instances:
            raise DeveloperSetupError(
                "Known Harpia family has no known instance to derive from "
                "(1 matching family). Nothing was written. Repair the "
                "coordination index (remove the empty family), then rerun "
                "dev setup."
            )
        return create_project_identity(
            "harpia",
            family_id=family.family_id,
            derived_from_instance_id=newest_instance_id(family),
        )
    return create_project_identity("harpia")


def _changed_targets(
    root: Path, candidates: DeveloperProfileMaterialization, preserved: tuple[Path, ...]
) -> dict[Path, bytes]:
    preserved_set = set(preserved)
    changed: dict[Path, bytes] = {}
    for item in candidates.files:
        if item.path not in preserved_set:
            continue
        if item.path.is_symlink():
            raise DeveloperSetupError(
                f"Exact Harpia target is a symlink and cannot be replaced: {item.path}"
            )
        try:
            current = _read_native_regular_bytes(root, item.path)
        except (OSError, ValueError) as exc:
            raise DeveloperSetupError(
                f"Cannot inspect existing Harpia target: {item.path}"
            ) from exc
        expected = item.content.encode()
        if current != expected:
            changed[item.path] = current
    return changed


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


def dev_setup(request: DevSetupRequest) -> DevSetupResult | DevSetupPreview:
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
    try:
        selection = select_registered_harness(
            global_config,
            request.interaction,
            non_interactive=request.check and request.interaction is None,
        )
        if not request.check:
            if (
                global_config.decider.provider == "undecided"
                and request.interaction is None
            ):
                raise DeveloperSetupError(
                    "Interactive System One configuration is required before "
                    "developer setup can write project files."
                )
            if request.interaction is not None:
                configure_undecided_system_one(
                    global_config, request.global_config_path, request.interaction
                )
    except HarnessSelectionError as exc:
        raise DeveloperSetupError(str(exc)) from exc
    harness = selection.harness

    config_path = root / ".harpia" / "project.yml"
    index_path = coordination_index_path()
    snapshot = classify_checkout_metadata(root)
    existing = snapshot.config
    policy = (
        existing.policy if existing is not None and existing.policy is not None
        else ProjectPolicy.free_with_git_restrictions()
    )
    if request.check and snapshot.classification in {"invalid", "unsafe"}:
        return DevSetupPreview(
            classification=snapshot.classification,
            identity_decision="refused",
            coordination="conditional",
            created_targets=(),
            changed_targets=(),
            repair=request.repair,
            refresh=request.refresh,
            diagnostic=snapshot.diagnostic,
        )
    if snapshot.classification == "unsafe":
        raise DeveloperSetupError(snapshot.diagnostic or "Unsafe project metadata.")
    if snapshot.classification == "invalid":
        raise DeveloperSetupError(snapshot.diagnostic or "Invalid project metadata.")
    if snapshot.classification == "repairable" and not (
        request.repair or request.check
    ):
        raise DeveloperSetupError(
            "Existing Harpia project metadata is invalid; inspect it with "
            "harpia dev setup --check and use --repair if appropriate."
        )
    loaded = load_coordination_index(index_path)
    try:
        if request.check and snapshot.identity is None:
            if loaded.state != "unavailable":
                matches = families_by_display_name(loaded.index, "harpia")
                if len(matches) > 1:
                    raise DeveloperSetupError(
                        "Multiple project families named 'harpia'."
                    )
                if matches and not matches[0].instances:
                    raise DeveloperSetupError(
                        "Known Harpia family has no known instance."
                    )
            decision = "new or derived identity at apply time"
            identity = None
        else:
            identity = _decide_identity(
                root,
                snapshot.identity,
                loaded,
                repair=snapshot.classification == "repairable",
            )
            decision = (
                "preserved" if snapshot.identity is not None else "new or derived"
            )
    except DeveloperSetupError as exc:
        if not request.check:
            raise
        return DevSetupPreview(
            classification=snapshot.classification,
            identity_decision="refused",
            coordination="conditional",
            created_targets=(),
            changed_targets=(),
            repair=request.repair,
            refresh=request.refresh,
            diagnostic=str(exc),
        )
    installation_models = tuple(global_config.harness.model_preferences)[:2]
    existing_models = [
        declaration.model
        for declaration in (snapshot.config.agents if snapshot.config else ())
        if declaration.agent == harness
    ]
    if request.interaction is not None and not request.check:
        suggestions = existing_models or list(installation_models)
        choose_agents = getattr(request.interaction, "choose_agents", None)
        choose_with_fallback = getattr(
            request.interaction, "choose_agents_with_fallback", None
        )
        if not callable(choose_agents):
            raise DeveloperSetupError(
                "Interactive developer setup requires project-local model selection."
            )
        try:
            selected_agents = (
                choose_with_fallback(harness, suggestions, list(installation_models))
                if callable(choose_with_fallback)
                else choose_agents(harness, suggestions)
            )
        except (EOFError, StopIteration) as exc:
            raise DeveloperSetupError(
                "Project-local model selection was cancelled."
            ) from exc
        except ValueError as exc:
            raise DeveloperSetupError(
                "Invalid project-local model; enter a non-empty identifier "
                "without whitespace."
            ) from exc
    elif existing_models:
        selected_agents = [
            AgentModelDeclaration(agent=harness, model=model)
            for model in existing_models[:2]
        ]
    else:
        selected_agents = [
            AgentModelDeclaration(agent=harness, model=model)
            for model in installation_models[:2]
        ]
    if not 0 <= len(selected_agents) <= 2:
        raise DeveloperSetupError(
            "Developer setup allows zero, one, or two project-local models."
        )
    from harpia.agents.loader import load_agent_registry
    from harpia.config.resources import resource_root
    from harpia.skills.loader import load_skill_registry

    canonical_ids = {entry.id for entry in load_agent_registry(resource_root()).agents}
    retired_inventory = tuple(
        i for i in snapshot.inventory_ids if i not in canonical_ids
    )
    canonical_skills = {
        entry.id for entry in load_skill_registry(resource_root()).skills
    }
    retired_skills = tuple(i for i in snapshot.skill_ids if i not in canonical_skills)
    agent_roots = {
        "OpenCode": (".opencode/agents", ".md"),
        "Codex": (".codex/agents", ".toml"),
        "Claude Code": (".claude/agents", ".md"),
    }
    native_dir, suffix = agent_roots[harness]
    possible_orphans = tuple(
        str(path)
        for name in retired_inventory
        if (path := root / native_dir / (name + suffix)).is_file()
        and not path.is_symlink()
    )
    skill_roots = {
        "OpenCode": ".opencode/skills",
        "Codex": ".agents/skills",
        "Claude Code": ".claude/skills",
    }
    possible_orphans += tuple(
        str(path)
        for name in retired_skills
        if (path := root / skill_roots[harness] / name / "SKILL.md").is_file()
        and not path.is_symlink()
    )
    try:
        project_models = tuple(declaration.model for declaration in selected_agents)
        # Report the configured assignment, not the contents of preserved files.
        reviewer_assignment = resolve_reviewer_model_assignment(
            project_models=project_models,
            installation_models=installation_models,
        )
        prior = {
            entry.agent_id: entry
            for entry in (existing.agent_inventory if existing else ())
        }
        unprofiled_targets = {
            root / native_dir / (entry.agent_id + suffix)
            for entry in prior.values()
            if entry.generation_profile is None
        }
        materialization = plan_developer_profile_materialization(
            root,
            harness,
            policy,
            project_models=project_models,
            installation_models=installation_models,
            existing_config=existing,
        )
        # The planner already verifies unprofiled targets for preservation only.
        # Compare the other generated targets before asking for replacement consent.
        candidates = plan_developer_profile_materialization(
            root,
            harness,
            policy,
            replace_targets=tuple(
                path for path in materialization.preserved
                if path not in unprofiled_targets
            ),
            project_models=project_models,
            installation_models=installation_models,
            existing_config=existing,
        )
        replacement_snapshots = _changed_targets(
            root, candidates, materialization.preserved
        )
        replacements = tuple(replacement_snapshots)
        written = {item.path for item in materialization.files} | set(replacements)
        inventory: list[AgentSkillInventory] = []
        for plan in materialization.plans:
            agent_id = plan.agent.metadata.id
            entry = prior.get(agent_id)
            target = root / native_dir / (agent_id + suffix)
            if entry is not None and target not in written:
                inventory.append(entry)
                continue
            inventory.append(
                AgentSkillInventory(
                    agent_id=agent_id,
                    required_skill_ids=list(plan.skill_plan.skill_ids),
                    generation_profile=(
                        require_inventory_profile(entry)
                        if entry is not None
                        else "developer"
                    ),
                )
            )
        if existing is not None:
            bound_agents = {item.agent_id for item in existing.skill_bindings}
            same_harness = existing.harnesses == [harness]
            # Keep the existing binding-related carryover on harness changes.
            inventory.extend(
                entry
                for entry in prior.values()
                if entry.agent_id not in DEVELOPER_PROFILE_AGENTS
                and (same_harness or entry.agent_id in bound_agents)
            )
        config = (
            _project_config(
                existing, identity, harness, policy, inventory, selected_agents
            )
            if identity is not None else None
        )
    except DeveloperSetupError:
        raise
    except (OSError, ValueError) as exc:
        raise DeveloperSetupError(f"Developer setup planning failed: {exc}") from exc
    address = str(root)
    if config is not None:
        serialized = config.model_dump(mode="json")
        if snapshot.identity_data is not None:
            serialized["identity"] = snapshot.identity_data
        config_content = yaml.safe_dump(serialized, sort_keys=False)
    else:
        config_content = ""
    files: list[ProjectFile | ProjectBinaryFile] = []
    if snapshot.raw is None or snapshot.raw != config_content.encode():
        files.append(ProjectFile(
            config_path, config_content,
            replace_existing=snapshot.raw is not None, expected_bytes=snapshot.raw,
        ))
    if request.check:
        backup_candidate = config_path.with_name("project.yml.bak")
        diagnostic = None
        if snapshot.classification == "repairable":
            if not request.repair:
                diagnostic = "Repair requires --repair."
            elif backup_candidate.exists() or backup_candidate.is_symlink():
                diagnostic = "Backup already exists; repair would be refused."
        return DevSetupPreview(
            classification=snapshot.classification,
            identity_decision=decision,
            coordination="conditional",
            created_targets=tuple(str(p.path) for p in materialization.files)
            + ((str(config_path),) if snapshot.raw is None else ()),
            changed_targets=tuple(str(p) for p in replacements)
            + ((str(config_path),) if snapshot.raw is not None and files else ()),
            repair=request.repair,
            refresh=request.refresh,
            backup_path=(
                str(config_path.with_name("project.yml.bak"))
                if snapshot.classification == "repairable" and request.repair
                else None
            ),
            discarded_fields=snapshot.discarded,
            retired_inventory=retired_inventory,
            retired_skills=retired_skills,
            possible_orphans=possible_orphans,
            replacement_action=(
                "none"
                if not replacements
                else "preauthorized"
                if request.refresh
                else "confirmation_required"
            ),
            diagnostic=diagnostic,
        )
    if replacements:
        interaction = request.interaction
        if not request.refresh and (
            interaction is None
            or not interaction.confirm_replacement(
                "Harpia developer agent/skill", replacements
            )
        ):
            raise DeveloperSetupError(
                "Harpia developer agent/skill replacement was not confirmed."
            )
        if request.refresh and interaction is not None:
            for path in replacements:
                interaction.inform(f"Refreshing generated target: {path}")

    try:
        final_materialization = plan_developer_profile_materialization(
            root,
            harness,
            policy,
            replace_targets=replacements,
            project_models=project_models,
            installation_models=installation_models,
            existing_config=existing,
        )
    except (OSError, ValueError) as exc:
        raise DeveloperSetupError(f"Developer setup planning failed: {exc}") from exc
    authorized_targets = {item.path for item in materialization.files} | set(
        replacements
    )
    final_targets = {item.path for item in final_materialization.files}
    if final_targets != authorized_targets or any(
        item.path in replacement_snapshots and not item.replace_existing
        for item in final_materialization.files
    ):
        raise DeveloperSetupError(
            "Developer setup plan changed after inspection; rerun before writing."
        )
    files.extend(
        ProjectFile(
            item.path,
            item.content,
            item.replace_existing,
            replacement_snapshots.get(item.path),
        )
        for item in final_materialization.files
    )
    backup_path = None
    if snapshot.classification == "repairable":
        assert snapshot.raw is not None
        backup_path = config_path.with_name("project.yml.bak")
        if backup_path.exists() or backup_path.is_symlink():
            raise DeveloperSetupError(f"Backup already exists: {backup_path}")
        files.insert(
            0,
            ProjectBinaryFile(
                backup_path, snapshot.raw, retain_on_rollback_failure=True
            ),
        )
    _notify_degradations(request.interaction, final_materialization.degradations)

    try:
        transaction = write_project_files(ProjectWritePlan(root, tuple(files)))
    except ProjectWriteError as exc:
        raise DeveloperSetupError(str(exc)) from exc

    # Best-effort central coordination: the local transaction has committed,
    # so no registration outcome may roll back the generated project files.
    assert config is not None
    registration = register_or_reconcile_local_instance(
        index_path, LocalInstance(root, config)
    )
    coordination, mapped_diagnostic = coordination_outcome(registration)
    coordination_diagnostic: CoordinationDiagnostic | None = mapped_diagnostic
    locator_healed = registration.outcome == "locator_healed"
    if locator_healed and coordination_diagnostic is None:
        coordination_diagnostic = "locator_healed"

    preserved = tuple(
        path
        for path in dict.fromkeys(
            (*materialization.preserved, *final_materialization.preserved)
        )
        if path not in replacements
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
        locator_healed=locator_healed,
        previous_derived_from_instance_id=(
            registration.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=registration.new_derived_from_instance_id,
        backup_path=backup_path,
        discarded_fields=snapshot.discarded,
        retired_inventory=retired_inventory,
        retired_skills=retired_skills,
        possible_orphans=possible_orphans,
        reviewer_assignment=reviewer_assignment,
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
