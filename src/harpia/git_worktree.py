"""Structured Git command boundary for local worktree operations."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


class GitWorktreeCommandError(ValueError):
    """A Git worktree command failed without exposing raw process output."""


def run_git(repository: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """Run Git with argv and a fixed repository working directory."""
    repository_environment = {
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_CEILING_DIRECTORIES",
        "GIT_DISCOVERY_ACROSS_FILESYSTEM",
        "GIT_NAMESPACE",
        "GIT_PREFIX",
    }
    environment = os.environ.copy()
    for name in repository_environment:
        environment.pop(name, None)
    try:
        result = subprocess.run(
            [
                "git",
                "-c",
                "core.hooksPath=/dev/null",
                "-C",
                str(repository),
                *arguments,
            ],
            capture_output=True,
            text=True,
            check=False,
            stdin=subprocess.DEVNULL,
            env=environment,
        )
    except (OSError, ValueError) as exc:
        raise GitWorktreeCommandError("Git could not be started") from exc
    return result


def git_output(repository: Path, *arguments: str) -> str:
    result = run_git(repository, *arguments)
    if result.returncode:
        raise GitWorktreeCommandError("Git repository inspection failed")
    return result.stdout.strip()
