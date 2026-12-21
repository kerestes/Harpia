"""Validated generic Git worktree creation use case."""

from __future__ import annotations

import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

from harpia.agents.materialization import (
    ReviewerMaterialization,
    plan_adopter_materialization,
    plan_context_reviewer_materialization,
    plan_planner_materialization,
    plan_reviewer_materialization,
    plan_stack_agent_materialization,
)
from harpia.agents.planning import resolve_agent_plan
from harpia.config.coordination_index import (
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    register_or_reconcile_local_instance,
)
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import (
    AgentSkillInventory,
    ProjectConfig,
    ProjectPolicy,
    create_project_identity,
)
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.git_worktree import GitWorktreeCommandError, git_output, run_git
from harpia.scaffolding.writer import (
    ProjectBinaryFile,
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    read_regular_file_bytes,
    write_project_files,
)
from harpia.skills.materialization import plan_skill_materialization

from ..requests import CreateWorktreeRequest

PreparationMode = Literal["none", "recreate", "copy"]
_PREPARATION_MODES: tuple[str, ...] = ("none", "recreate", "copy")
_SUPPORTED_HARNESSES = frozenset({"OpenCode", "Codex", "Claude Code"})
_REVIEWER_AGENT_IDS = frozenset({"reviewer", "reviewer-2"})
_NATIVE_HARNESS_ROOTS: dict[str, tuple[Path, ...]] = {
    "OpenCode": (Path(".opencode"),),
    "Codex": (Path(".codex"), Path(".agents")),
    "Claude Code": (Path(".claude"),),
}


class WorktreeError(ValueError):
    """A worktree request could not be safely completed."""


@dataclass(frozen=True)
class WorktreeResult:
    """The created worktree location and its local branch."""

    source_root: Path
    target_path: Path
    branch_name: str
    preparation: PreparationMode = "none"
    family_id: str | None = None
    instance_id: str | None = None
    derived_from_instance_id: str | None = None
    harness: str | None = None
    coordination: CoordinationState | None = None
    coordination_diagnostic: RegistrationDiagnostic | None = None
    created_files: tuple[Path, ...] = ()
    preserved_files: tuple[Path, ...] = ()
    skipped_files: tuple[Path, ...] = ()


@dataclass(frozen=True)
class _PreparationPlan:
    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]
    rendered_inventory: tuple[AgentSkillInventory, ...]


def _branch_slug(branch_name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", branch_name.replace("\\", "/"))
    slug = slug.strip("._-")
    if not slug:
        raise WorktreeError("Branch name does not produce a safe destination name")
    return slug


def _existing_path(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def _absolute_under(root: Path, path: Path) -> Path:
    candidate = path if path.is_absolute() else root / path
    return Path(os.path.normpath(candidate))


def _relative_under(root: Path, path: Path) -> Path:
    candidate = _absolute_under(root, path)
    root_normalized = Path(os.path.normpath(root))
    return candidate.relative_to(root_normalized)


def _worktree_branches(source_root: Path) -> set[str]:
    listing = git_output(source_root, "worktree", "list", "--porcelain")
    return {
        line.removeprefix("branch refs/heads/")
        for line in listing.splitlines()
        if line.startswith("branch refs/heads/")
    }


def _validate_branch(source_root: Path, request: CreateWorktreeRequest) -> None:
    checked = run_git(source_root, "check-ref-format", "--branch", request.branch_name)
    if checked.returncode:
        raise WorktreeError("Branch name is invalid")
    branch_ref = f"refs/heads/{request.branch_name}"
    branches = run_git(source_root, "show-ref", "--verify", "--quiet", branch_ref)
    if branches.returncode not in (0, 1):
        raise WorktreeError("Local branch state could not be verified")
    branch_exists = branches.returncode == 0
    if request.branch_mode == "new" and branch_exists:
        raise WorktreeError("Branch already exists; choose existing local branch mode")
    if request.branch_mode == "existing" and not branch_exists:
        raise WorktreeError("Existing local branch was not found")
    if (
        request.branch_mode == "existing"
        and request.branch_name in _worktree_branches(source_root)
    ):
        raise WorktreeError("Branch is already checked out in another worktree")


def _target_path(request: CreateWorktreeRequest, source_root: Path) -> Path:
    if request.target_path is None:
        slug = _branch_slug(request.branch_name)
        target = source_root.parent / f"{source_root.name}-worktree-{slug}"
    else:
        try:
            target = request.target_path.expanduser()
        except (OSError, RuntimeError, TypeError, ValueError):
            raise WorktreeError("Destination path is invalid") from None
        if not target.is_absolute():
            try:
                target = Path.cwd() / target
            except (OSError, RuntimeError, ValueError):
                raise WorktreeError("Destination path is invalid") from None
    if target.is_symlink():
        raise WorktreeError("Destination already exists")
    try:
        target = target.resolve(strict=False)
    except (OSError, RuntimeError, ValueError):
        raise WorktreeError("Destination path is invalid") from None
    if target == source_root or source_root in target.parents:
        raise WorktreeError("Destination must not be inside the source worktree")
    if _existing_path(target):
        raise WorktreeError("Destination already exists")
    if not target.parent.is_dir():
        raise WorktreeError("Destination parent directory does not exist")
    return target


def _source_root(source_path: Path) -> Path:
    try:
        source = source_path.expanduser().resolve(strict=True)
    except (OSError, RuntimeError, TypeError, ValueError):
        raise WorktreeError("Source path is invalid") from None
    if not source.is_dir():
        raise WorktreeError("Source path is not a directory")
    try:
        root_output = git_output(source, "rev-parse", "--show-toplevel")
        root = Path(root_output).resolve(strict=True)
    except (OSError, RuntimeError, ValueError, GitWorktreeCommandError):
        raise WorktreeError("Source is not a valid Git worktree") from None
    return root


def _verify_created(source_root: Path, target: Path, branch_name: str) -> None:
    root = Path(git_output(target, "rev-parse", "--show-toplevel")).resolve(strict=True)
    branch = git_output(target, "branch", "--show-current")
    if root != target or branch != branch_name:
        raise GitWorktreeCommandError("Created worktree verification did not match")
    worktrees = git_output(source_root, "worktree", "list", "--porcelain")
    paths = {
        Path(line.removeprefix("worktree ")).resolve(strict=False)
        for line in worktrees.splitlines()
        if line.startswith("worktree ")
    }
    if target not in paths:
        raise GitWorktreeCommandError(
            "Created worktree is absent from Git worktree list"
        )


def _plan_for_root(
    root: Path, source_config: ProjectConfig, harness: str
) -> _PreparationPlan:
    """Plan native files for ``root`` from the source inventory (reuse only).

    The same planning entry points serve both modes: ``recreate`` plans
    against the destination and uses the rendered contents, while ``copy``
    plans against the source root and only borrows the recognized paths.
    Existing targets at ``root`` are preserved by the planners, never
    overwritten (no replace targets are ever supplied here).
    """

    resolved_root = root.expanduser().resolve()
    policy = source_config.policy
    project_models = tuple(
        declaration.model
        for declaration in source_config.agents
        if declaration.agent == harness
    )
    inventory_ids = [entry.agent_id for entry in source_config.agent_inventory]
    requested_reviewers = {
        agent_id for agent_id in inventory_ids if agent_id in _REVIEWER_AGENT_IDS
    }

    files_by_path: dict[Path, ProjectFile] = {}
    preserved_by_path: dict[Path, None] = {}

    def add_plan(
        planned_files: tuple[ProjectFile, ...],
        planned_preserved: tuple[Path, ...],
    ) -> None:
        for planned in planned_files:
            absolute = _absolute_under(resolved_root, planned.path)
            if absolute in files_by_path or absolute in preserved_by_path:
                continue
            files_by_path[absolute] = ProjectFile(
                absolute, planned.content, replace_existing=False
            )
        for preserved in planned_preserved:
            absolute = _absolute_under(resolved_root, preserved)
            if absolute not in files_by_path and absolute not in preserved_by_path:
                preserved_by_path[absolute] = None

    def rendered_skills(agent_id: str) -> list[str]:
        resolved = resolve_agent_plan(
            agent_id,
            harness=harness,
            project_policy=policy,
            project_root=resolved_root,
        )
        return list(resolved.skill_plan.skill_ids)

    rendered_inventory: list[AgentSkillInventory] = []
    reviewer_plan: ReviewerMaterialization | None = None

    for entry in source_config.agent_inventory:
        agent_id = entry.agent_id
        if agent_id == "planner":
            planner_policy = (
                policy
                if policy is not None
                else ProjectPolicy.free_with_git_restrictions()
            )
            planner_plan = plan_planner_materialization(
                resolved_root, harness, planner_policy
            )
            add_plan(planner_plan.files, planner_plan.preserved)
            rendered_inventory.append(
                AgentSkillInventory(
                    agent_id="planner",
                    required_skill_ids=["project-discovery"],
                )
            )
        elif agent_id == "adopter":
            adopter_plan = plan_adopter_materialization(
                resolved_root,
                harness,
                primary=True,
                project_policy=policy,
            )
            add_plan(adopter_plan.files, adopter_plan.preserved)
            rendered_inventory.append(
                AgentSkillInventory(
                    agent_id=agent_id, required_skill_ids=rendered_skills(agent_id)
                )
            )
        elif agent_id == "context-reviewer":
            context_plan = plan_context_reviewer_materialization(
                resolved_root,
                harness,
                project_policy=policy,
            )
            add_plan(context_plan.files, context_plan.preserved)
            rendered_inventory.append(
                AgentSkillInventory(
                    agent_id=agent_id, required_skill_ids=rendered_skills(agent_id)
                )
            )
        elif agent_id in _REVIEWER_AGENT_IDS:
            if reviewer_plan is None:
                reviewer_plan = plan_reviewer_materialization(
                    resolved_root,
                    harness,
                    project_models,
                    project_policy=policy,
                )
            reviewer_files = tuple(
                planned
                for planned in reviewer_plan.files
                if planned.path.stem in requested_reviewers
                or _absolute_under(resolved_root, planned.path).stem
                in requested_reviewers
            )
            reviewer_preserved = tuple(
                preserved
                for preserved in reviewer_plan.preserved
                if preserved.stem in requested_reviewers
            )
            add_plan(reviewer_files, reviewer_preserved)
            rendered_inventory.append(
                AgentSkillInventory(
                    agent_id=agent_id, required_skill_ids=rendered_skills(agent_id)
                )
            )
        else:
            resolved = resolve_agent_plan(
                agent_id,
                harness=harness,
                project_policy=policy,
                project_root=resolved_root,
            )
            stack_plan = plan_stack_agent_materialization(
                resolved_root,
                harness,
                (resolved,),
                project_models=project_models,
            )
            add_plan(stack_plan.files, stack_plan.preserved)
            skill_plan = plan_skill_materialization(
                resolved_root, harness, resolved.skill_plan
            )
            add_plan(skill_plan.files, skill_plan.preserved)
            rendered_inventory.append(
                AgentSkillInventory(
                    agent_id=agent_id,
                    required_skill_ids=list(resolved.skill_plan.skill_ids),
                )
            )

    return _PreparationPlan(
        tuple(files_by_path.values()),
        tuple(preserved_by_path),
        tuple(rendered_inventory),
    )


def _copy_plan(
    source_instance: LocalInstance,
    target: Path,
    source_config: ProjectConfig,
    harness: str,
) -> tuple[tuple[ProjectFile, ...], tuple[Path, ...], tuple[Path, ...]]:
    """Build copy-mode files from recognized source paths only."""

    source_root = source_instance.directory
    planned = _plan_for_root(source_root, source_config, harness)
    expected: dict[Path, None] = {}
    for planned_file in planned.files:
        relative = _relative_under(source_root, planned_file.path)
        expected.setdefault(relative, None)
    for preserved_path in planned.preserved:
        relative = _relative_under(source_root, preserved_path)
        expected.setdefault(relative, None)

    copied: list[ProjectFile] = []
    preserved_files: list[Path] = []
    skipped_files: list[Path] = []
    for relative in expected:
        if relative == Path(".harpia") / "project.yml" or (
            relative.parts and relative.parts[0] == ".harpia"
        ):
            continue
        source_path = _absolute_under(source_root, relative)
        destination_path = _absolute_under(target, relative)
        if source_path.is_symlink():
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: recognized source artifact is a symlink: "
                f"{source_path}. The Git worktree and branch survive; "
                "remove or replace the unsafe source entry and retry "
                "in a new worktree."
            )
        if not source_path.exists():
            skipped_files.append(destination_path)
            continue
        try:
            mode = source_path.lstat().st_mode
        except OSError as exc:
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: recognized source artifact is unavailable: "
                f"{source_path}. The Git worktree and branch survive."
            ) from exc
        if not stat.S_ISREG(mode):
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: recognized source artifact is not a regular "
                f"file: {source_path}. The Git worktree and branch survive; "
                "remove or replace the unsafe source entry and retry "
                "in a new worktree."
            )
        parent = source_root
        for part in relative.parts[:-1]:
            parent = parent / part
            if parent.is_symlink():
                raise WorktreeError(
                    "Harpia preparation failed for the surviving worktree at "
                    f"{target}: recognized source artifact traverses a "
                    f"symlinked parent: {parent}. The Git worktree and "
                    "branch survive; remove or replace the unsafe source "
                    "entry and retry in a new worktree."
                )
        try:
            content = source_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: recognized source artifact is not readable "
                f"UTF-8 text: {source_path}. The Git worktree and branch "
                "survive."
            ) from exc
        if _existing_path(destination_path):
            preserved_files.append(destination_path)
            continue
        copied.append(
            ProjectFile(destination_path, content, replace_existing=False)
        )
    return tuple(copied), tuple(preserved_files), tuple(skipped_files)


def _copy_native_harness(
    source: Path, target: Path, harness: str
) -> tuple[tuple[ProjectBinaryFile, ...], tuple[Path, ...]]:
    """Copy absent parent native roots through the bounded writer."""
    copied: list[ProjectBinaryFile] = []
    preserved: list[Path] = []
    for relative_root in _NATIVE_HARNESS_ROOTS[harness]:
        destination_root = target / relative_root
        if _existing_path(destination_root):
            preserved.append(destination_root)
            continue
        source_root = source / relative_root
        if not _existing_path(source_root):
            continue
        if source_root.is_symlink() or not source_root.is_dir():
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: native harness root is not a directory: {source_root}. "
                "The Git worktree and branch survive."
            )
        for path in sorted(source_root.rglob("*")):
            relative = path.relative_to(source)
            if path.is_symlink():
                raise WorktreeError(
                    "Harpia preparation failed for the surviving worktree at "
                    f"{target}: native harness content is a symlink: {path}. "
                    "The Git worktree and branch survive."
                )
            if path.is_dir():
                continue
            try:
                if not stat.S_ISREG(path.lstat().st_mode):
                    raise OSError("native harness content is not a regular file")
                content = path.read_bytes()
            except (OSError, UnicodeDecodeError) as exc:
                raise WorktreeError(
                    "Harpia preparation failed for the surviving worktree at "
                    f"{target}: native harness content is unavailable: {path}. "
                    "The Git worktree and branch survive."
                ) from exc
            copied.append(
                ProjectBinaryFile(_absolute_under(target, relative), content)
            )
    return tuple(copied), tuple(preserved)


def _prepare_destination(
    *,
    preparation: PreparationMode,
    source_instance: LocalInstance,
    harness: str,
    target: Path,
    automatic_inheritance: bool = False,
) -> tuple[ProjectConfig, tuple[Path, ...], tuple[Path, ...], tuple[Path, ...]]:
    """Write the derived identity plus mode files in one bounded transaction.

    Returns the destination config and the created/preserved/skipped paths.
    Failures raise :class:`WorktreeError` naming the surviving worktree;
    the Git worktree and branch always survive.
    """

    conflicting = target / ".harpia" / "project.yml"
    if _existing_path(conflicting) and not automatic_inheritance:
        raise WorktreeError(
            "Harpia preparation failed for the surviving worktree at "
            f"{target}: destination already contains {conflicting}. "
            "No preparation files were written and the existing file "
            "was preserved. The Git worktree and branch survive; "
            "inspect it with `git worktree list` and recover it manually."
        )

    source_config = source_instance.metadata
    mode_files: tuple[ProjectFile | ProjectBinaryFile, ...]
    preserved_files: tuple[Path, ...]
    skipped_files: tuple[Path, ...]
    try:
        if automatic_inheritance:
            mode_files, preserved_files = _copy_native_harness(
                source_instance.directory, target, harness
            )
            skipped_files = ()
            destination_inventory = [
                entry.model_copy(deep=True) for entry in source_config.agent_inventory
            ]
        elif preparation == "recreate":
            planned = _plan_for_root(target, source_config, harness)
            mode_files = planned.files
            preserved_files = planned.preserved
            skipped_files = ()
            destination_inventory = [
                entry.model_copy(deep=True) for entry in planned.rendered_inventory
            ]
        else:
            mode_files, preserved_files, skipped_files = _copy_plan(
                source_instance, target, source_config, harness
            )
            destination_inventory = [
                entry.model_copy(deep=True)
                for entry in source_config.agent_inventory
            ]
    except WorktreeError:
        raise
    except (OSError, RuntimeError, ValueError) as exc:
        raise WorktreeError(
            "Harpia preparation failed for the surviving worktree at "
            f"{target}: {exc}. The Git worktree and branch survive; "
            "no preparation files were written."
        ) from exc

    new_identity = create_project_identity(
        family_name=source_config.identity.family_name,
        family_id=source_config.identity.family_id,
        derived_from_instance_id=source_config.identity.instance_id,
    )
    destination_config = source_config.model_copy(
        update={
            "identity": new_identity,
            "agent_inventory": destination_inventory,
        }
    )
    config_content = yaml.safe_dump(
        destination_config.model_dump(mode="json"), sort_keys=False
    )
    config_replace = _existing_path(conflicting)
    expected_config: bytes | None = None
    if config_replace:
        try:
            expected_config = read_regular_file_bytes(conflicting, root=target)
            expected_config.decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise WorktreeError(
                "Harpia preparation failed for the surviving worktree at "
                f"{target}: destination project metadata is unavailable. "
                "The Git worktree and branch survive."
            ) from exc
    files = (
        ProjectFile(
            conflicting,
            config_content,
            replace_existing=config_replace,
            expected_bytes=expected_config,
        ),
        *mode_files,
    )
    try:
        transaction = write_project_files(ProjectWritePlan(target, files))
    except ProjectWriteError as exc:
        raise WorktreeError(
            "Harpia preparation failed for the surviving worktree at "
            f"{target}: {exc} The Git worktree and branch survive; "
            "preparation artifacts were rolled back by the writer where "
            "possible. Recover any listed recovery paths manually."
        ) from exc
    return (
        destination_config,
        transaction.created_files,
        preserved_files,
        skipped_files,
    )


def create_worktree(request: CreateWorktreeRequest) -> WorktreeResult:
    """Validate, confirm, then create and verify one local Git worktree."""
    if request.branch_mode not in ("new", "existing"):
        raise WorktreeError("Branch mode must be new or existing")
    if not isinstance(request.branch_name, str) or not request.branch_name:
        raise WorktreeError("Branch name must not be blank")
    preparation = request.preparation
    if preparation not in _PREPARATION_MODES:
        raise WorktreeError("Preparation must be none, recreate, or copy")
    source_root = _source_root(request.source_path)

    source_instance: LocalInstance | None = None
    harness: str | None = None
    automatic_inheritance = False
    if preparation != "none":
        try:
            resolved_source = resolve_local_instance(source_root)
        except (LocalInstanceInvalidError, LocalInstanceNotFoundError) as exc:
            raise WorktreeError(
                "Source is not a valid Harpia instance for worktree "
                f"preparation: {source_root}"
            ) from exc
        source_harnesses = resolved_source.metadata.harnesses
        if len(source_harnesses) != 1:
            raise WorktreeError(
                "Source Harpia instance must declare exactly one harness "
                "for worktree preparation"
            )
        if source_harnesses[0] not in _SUPPORTED_HARNESSES:
            raise WorktreeError(
                "Source Harpia instance harness is unsupported for "
                f"worktree preparation: {source_harnesses[0]}"
            )
        source_instance = resolved_source
        harness = source_harnesses[0]
    else:
        # A generic Git source remains generic.  Only a valid local Harpia
        # marker with one supported persisted harness opts into inheritance.
        try:
            resolved_source = resolve_local_instance(source_root)
        except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
            resolved_source = None
        if resolved_source is not None and resolved_source.directory == source_root:
            source_harnesses = resolved_source.metadata.harnesses
            if len(source_harnesses) != 1:
                raise WorktreeError(
                    "Source Harpia instance must declare exactly one harness "
                    "for automatic worktree inheritance"
                )
            if source_harnesses[0] not in _SUPPORTED_HARNESSES:
                raise WorktreeError(
                    "Source Harpia instance harness is unsupported for "
                    f"automatic worktree inheritance: {source_harnesses[0]}"
                )
            source_instance = resolved_source
            harness = source_harnesses[0]
            automatic_inheritance = True

    target = _target_path(request, source_root)
    try:
        _validate_branch(source_root, request)
    except GitWorktreeCommandError:
        raise WorktreeError("Git repository inspection failed") from None
    if request.interaction is not None:
        if not request.interaction.confirm_target(target):
            raise WorktreeError(
                "Worktree creation cancelled because confirmation was declined"
            )
    elif request.target_path is None:
        raise WorktreeError(
            "An explicit target or confirmation interaction is required"
        )

    try:
        if request.branch_mode == "new":
            created = run_git(
                source_root, "worktree", "add", "-b", request.branch_name, str(target)
            )
        else:
            created = run_git(
                source_root, "worktree", "add", str(target), request.branch_name
            )
    except Exception:
        if _existing_path(target):
            raise WorktreeError(
                f"A path exists at {target} after the Git command failed; "
                "inspect it with `git worktree list` and recover it manually."
            ) from None
        raise WorktreeError("Git could not create the requested worktree") from None
    if created.returncode:
        if _existing_path(target):
            raise WorktreeError(
                f"A path exists at {target} after Git reported failure; "
                "inspect it with `git worktree list` and recover it manually."
            )
        raise WorktreeError("Git could not create the requested worktree")
    try:
        _verify_created(source_root, target, request.branch_name)
    except Exception:
        raise WorktreeError(
            f"Git created a worktree at {target}, but verification failed; "
            "inspect it with `git worktree list` and recover it manually."
        ) from None

    if source_instance is None or harness is None:
        return WorktreeResult(source_root, target, request.branch_name)

    effective_preparation: PreparationMode = (
        "copy" if automatic_inheritance else preparation
    )
    destination_config, created_files, preserved_files, skipped_files = (
        _prepare_destination(
            preparation=effective_preparation,
            source_instance=source_instance,
            harness=harness,
            target=target,
            automatic_inheritance=automatic_inheritance,
        )
    )

    # Best-effort central coordination: the local preparation transaction
    # has committed, so no registration outcome may roll it back.
    coordination: CoordinationState | None = None
    coordination_diagnostic: RegistrationDiagnostic | None = None
    try:
        registration = register_or_reconcile_local_instance(
            coordination_index_path(), LocalInstance(target, destination_config)
        )
        coordination, coordination_diagnostic = coordination_outcome(registration)
    except Exception:
        coordination = "pending"
        coordination_diagnostic = None

    identity = destination_config.identity
    return WorktreeResult(
        source_root,
        target,
        request.branch_name,
        preparation=effective_preparation,
        family_id=identity.family_id,
        instance_id=identity.instance_id,
        derived_from_instance_id=identity.derived_from_instance_id,
        harness=harness,
        coordination=coordination,
        coordination_diagnostic=coordination_diagnostic,
        created_files=created_files,
        preserved_files=preserved_files,
        skipped_files=skipped_files,
    )
