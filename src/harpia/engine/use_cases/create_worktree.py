"""Validated generic Git worktree creation use case."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from harpia.git_worktree import GitWorktreeCommandError, git_output, run_git

from ..requests import CreateWorktreeRequest


class WorktreeError(ValueError):
    """A worktree request could not be safely completed."""


@dataclass(frozen=True)
class WorktreeResult:
    """The created worktree location and its local branch."""

    source_root: Path
    target_path: Path
    branch_name: str


def _branch_slug(branch_name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", branch_name.replace("\\", "/"))
    slug = slug.strip("._-")
    if not slug:
        raise WorktreeError("Branch name does not produce a safe destination name")
    return slug


def _existing_path(path: Path) -> bool:
    return path.exists() or path.is_symlink()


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


def create_worktree(request: CreateWorktreeRequest) -> WorktreeResult:
    """Validate, confirm, then create and verify one local Git worktree."""
    if request.branch_mode not in ("new", "existing"):
        raise WorktreeError("Branch mode must be new or existing")
    if not isinstance(request.branch_name, str) or not request.branch_name:
        raise WorktreeError("Branch name must not be blank")
    source_root = _source_root(request.source_path)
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
    return WorktreeResult(source_root, target, request.branch_name)
