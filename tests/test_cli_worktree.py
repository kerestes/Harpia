"""CLI confirmation tests for worktree creation."""

from __future__ import annotations

import subprocess
from pathlib import Path

from typer.testing import CliRunner

from harpia.adapters.cli.app import app


def git(path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), *args], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def repository(path: Path) -> Path:
    path.mkdir()
    git(path, "init", "-q")
    git(path, "config", "user.name", "Test User")
    git(path, "config", "user.email", "test@example.invalid")
    (path / "file").write_text("content", encoding="utf-8")
    git(path, "add", "file")
    git(path, "commit", "-qm", "initial")
    return path


def test_cli_shows_exact_target_and_prompts_before_creation(tmp_path: Path) -> None:
    source = repository(tmp_path / "source")
    target = tmp_path / "source-worktree-feature-topic"

    result = CliRunner().invoke(
        app,
        [
            "worktree",
            "--source",
            str(source),
            "--branch",
            "feature/topic",
            "--mode",
            "new",
        ],
        input="y\n",
    )

    assert result.exit_code == 0, result.stdout
    assert str(target) in result.stdout
    assert "Created worktree" in result.stdout
    assert git(target, "branch", "--show-current") == "feature/topic"


def test_cli_declined_confirmation_does_not_create_worktree(tmp_path: Path) -> None:
    source = repository(tmp_path / "source")
    target = tmp_path / "source-worktree-feature"

    result = CliRunner().invoke(
        app,
        ["worktree", "--source", str(source), "--branch", "feature", "--mode", "new"],
        input="n\n",
    )

    assert result.exit_code != 0
    assert str(target) in result.stdout
    assert not target.exists()


def test_cli_honors_custom_target_only_after_confirmation(tmp_path: Path) -> None:
    source = repository(tmp_path / "source")
    target = tmp_path / "operator-selected"

    result = CliRunner().invoke(
        app,
        [
            "worktree",
            "--source",
            str(source),
            "--branch",
            "custom-target",
            "--mode",
            "new",
            "--path",
            str(target),
        ],
        input="y\n",
    )

    assert result.exit_code == 0, result.stdout
    assert f"Worktree target: {target}" in result.stdout
    assert target.is_dir()


def test_cli_normalizes_git_inspection_failure(
    tmp_path: Path, monkeypatch
) -> None:
    from harpia.engine.use_cases import create_worktree as use_case
    from harpia.git_worktree import GitWorktreeCommandError

    source = repository(tmp_path / "source")
    git(source, "branch", "feature")

    def fail_branch_check(_source: Path) -> set[str]:
        raise GitWorktreeCommandError("injected inspection failure")

    monkeypatch.setattr(use_case, "_worktree_branches", fail_branch_check)
    result = CliRunner().invoke(
        app,
        [
            "worktree",
            "--source",
            str(source),
            "--branch",
            "feature",
            "--mode",
            "existing",
        ],
        input="y\n",
    )

    assert result.exit_code == 1
    assert "Worktree creation failed:" in result.output
    assert "Traceback" not in result.output
    assert not (tmp_path / "source-worktree-feature").exists()


def test_cli_normalizes_invalid_source_path_without_traceback(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        app,
        [
            "worktree",
            "--source",
            str(tmp_path / "missing-source"),
            "--branch",
            "feature",
            "--mode",
            "new",
            "--path",
            str(tmp_path / "target"),
        ],
    )

    assert result.exit_code == 1
    assert "Worktree creation failed:" in result.output
    assert "Traceback" not in result.output
    assert not (tmp_path / "target").exists()
