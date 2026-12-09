"""Disposable-repository tests for the shared Git worktree use case."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import CreateWorktreeRequest
from harpia.engine.use_cases.create_worktree import WorktreeError, WorktreeResult


def git(path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    root = tmp_path / "plain-repository"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.invalid")
    (root / "README.md").write_text("temporary test repository\n", encoding="utf-8")
    git(root, "add", "README.md")
    git(root, "commit", "-qm", "initial")
    return root


def test_create_new_branch_uses_confirmed_default_sibling_target(
    repository: Path,
) -> None:
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="feature/topic!",
        branch_mode="new",
        interaction=_ConfirmTarget(
            repository.parent / "plain-repository-worktree-feature-topic"
        ),
    )

    result = dispatch(request)

    assert isinstance(result, WorktreeResult)
    assert result.target_path == (
        repository.parent / "plain-repository-worktree-feature-topic"
    )
    assert result.branch_name == "feature/topic!"
    assert git(result.target_path, "branch", "--show-current") == "feature/topic!"
    assert (result.target_path / "README.md").is_file()


class _ConfirmTarget:
    def __init__(self, expected: Path, answer: bool = True) -> None:
        self.expected = expected
        self.answer = answer
        self.seen: list[Path] = []

    def confirm_target(self, target: Path) -> bool:
        self.seen.append(target)
        assert target == self.expected
        return self.answer


def test_rejected_confirmation_has_no_worktree_side_effect(repository: Path) -> None:
    target = repository.parent / "explicit-target"
    interaction = _ConfirmTarget(target, answer=False)
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="new-branch",
        branch_mode="new",
        target_path=target,
        interaction=interaction,
    )

    with pytest.raises(WorktreeError, match="confirmation"):
        dispatch(request)

    assert not target.exists()
    assert git(repository, "worktree", "list", "--porcelain").count("worktree ") == 1
    assert git(repository, "branch", "--list", "new-branch") == ""
    assert interaction.seen == [target]


def test_existing_local_branch_mode_does_not_create_branch(repository: Path) -> None:
    git(repository, "branch", "local-feature")
    target = repository.parent / "existing-branch-worktree"
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="local-feature",
        branch_mode="existing",
        target_path=target,
    )

    result = dispatch(request)

    assert result.target_path == target
    assert git(target, "branch", "--show-current") == "local-feature"
    assert "refs/heads/local-feature" in git(repository, "show-ref", "--heads")


def test_rejects_destination_nested_in_source_without_creation(
    repository: Path,
) -> None:
    target = repository / "nested" / "worktree"
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="nested-branch",
        branch_mode="new",
        target_path=target,
    )

    with pytest.raises(WorktreeError, match="inside"):
        dispatch(request)

    assert not target.exists()
    assert not (repository / "nested").exists()


def test_rejects_existing_branch_checked_out_in_another_worktree(
    repository: Path,
) -> None:
    occupied = repository.parent / "occupied"
    git(repository, "worktree", "add", "-qb", "occupied-branch", str(occupied))
    target = repository.parent / "second-use"
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="occupied-branch",
        branch_mode="existing",
        target_path=target,
    )

    with pytest.raises(WorktreeError, match="checked out"):
        dispatch(request)

    assert not target.exists()


def test_normalized_branch_collision_rejects_existing_sibling_target(
    repository: Path,
) -> None:
    target = repository.parent / "plain-repository-worktree-feature-topic"
    first = CreateWorktreeRequest(
        source_path=repository,
        branch_name="feature/topic",
        branch_mode="new",
        interaction=_ConfirmTarget(target),
    )
    assert dispatch(first).target_path == target

    second = CreateWorktreeRequest(
        source_path=repository,
        branch_name="feature-topic",
        branch_mode="new",
        interaction=_ConfirmTarget(target),
    )
    with pytest.raises(WorktreeError, match="Destination already exists"):
        dispatch(second)

    assert git(repository, "worktree", "list", "--porcelain").count("worktree ") == 2


def test_mcp_style_explicit_target_is_required_for_noninteractive_request(
    repository: Path,
) -> None:
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="explicit",
        branch_mode="new",
        target_path=repository.parent / "explicit-worktree",
    )

    result = dispatch(request)

    assert result.target_path == request.target_path


def test_existing_mode_does_not_infer_remote_tracking(repository: Path) -> None:
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="origin/not-local",
        branch_mode="existing",
        target_path=repository.parent / "remote-tracking-worktree",
    )

    with pytest.raises(WorktreeError, match="Existing local branch was not found"):
        dispatch(request)

    assert not request.target_path.exists()
    assert "refs/remotes/origin/not-local" not in git(repository, "show-ref", "--heads")


def test_invalid_source_is_rejected(repository: Path, tmp_path: Path) -> None:
    request = CreateWorktreeRequest(
        source_path=tmp_path,
        branch_name="new-branch",
        branch_mode="new",
        target_path=tmp_path / "target",
    )

    with pytest.raises(WorktreeError, match="valid Git worktree"):
        dispatch(request)

    assert not request.target_path.exists()


def test_post_creation_verification_failure_reports_surviving_worktree(
    repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.create_worktree as use_case

    target = repository.parent / "surviving-worktree"
    monkeypatch.setattr(
        use_case,
        "_verify_created",
        lambda *_: (_ for _ in ()).throw(use_case.GitWorktreeCommandError("injected")),
    )
    request = CreateWorktreeRequest(
        source_path=repository,
        branch_name="survives",
        branch_mode="new",
        target_path=target,
    )

    with pytest.raises(WorktreeError, match="created a worktree") as error:
        dispatch(request)

    assert str(target) in str(error.value)
    assert "recover it manually" in str(error.value)
    assert target.is_dir()
    assert git(target, "branch", "--show-current") == "survives"


def test_git_commands_ignore_inherited_repository_selection(
    repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = tmp_path / "other-repository"
    other.mkdir()
    git(other, "init", "-q")
    git(other, "config", "user.name", "Other User")
    git(other, "config", "user.email", "other@example.invalid")
    (other / "other.txt").write_text("other\n", encoding="utf-8")
    git(other, "add", "other.txt")
    git(other, "commit", "-qm", "other")
    target = tmp_path / "selected-source-worktree-feature"
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))

    result = dispatch(
        CreateWorktreeRequest(
            source_path=repository,
            branch_name="feature",
            branch_mode="new",
            target_path=target,
        )
    )

    assert result.source_root == repository
    monkeypatch.delenv("GIT_DIR")
    monkeypatch.delenv("GIT_WORK_TREE")
    assert (
        git(repository, "branch", "--list", "--format=%(refname:short)", "feature")
        == "feature"
    )
    assert git(other, "branch", "--list", "feature") == ""


def test_worktree_creation_does_not_run_repository_checkout_hook(
    repository: Path, tmp_path: Path
) -> None:
    marker = tmp_path / "hook-ran"
    hook = repository / ".git" / "hooks" / "post-checkout"
    hook.write_text(
        f"#!/bin/sh\nprintf ran > {marker}\n",
        encoding="utf-8",
    )
    hook.chmod(0o755)
    target = tmp_path / "hook-worktree"

    dispatch(
        CreateWorktreeRequest(
            source_path=repository,
            branch_name="hook-test",
            branch_mode="new",
            target_path=target,
        )
    )

    assert not marker.exists()


def test_git_subprocess_does_not_inherit_stdin_or_repository_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import subprocess

    import harpia.git_worktree as git_worktree

    captured: dict[str, object] = {}

    def fake_run(
        command: list[str], **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        captured["command"] = command
        captured.update(kwargs)
        return subprocess.CompletedProcess(command, 0, "ok\n", "")

    monkeypatch.setenv("GIT_DIR", str(tmp_path / "redirected"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path / "redirected-tree"))
    monkeypatch.setattr(git_worktree.subprocess, "run", fake_run)

    git_worktree.run_git(tmp_path, "status", "--short")

    assert captured["stdin"] is subprocess.DEVNULL
    assert "GIT_DIR" not in captured["env"]
    assert "GIT_WORK_TREE" not in captured["env"]
    assert "core.hooksPath=/dev/null" in captured["command"]
