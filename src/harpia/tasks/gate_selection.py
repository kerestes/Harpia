"""Read and validate the signed metadata header for optional gate decisions."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from harpia.tasks.signing import TaskStatus, validate_task_header_metadata


class TaskHeader(BaseModel):
    model_config = ConfigDict(extra="forbid")

    signature_version: Literal[2]
    task_id: str
    kind: Literal["standard", "corrective", "continuation", "governance"]
    status: TaskStatus
    date: str
    module: str
    objective: str
    scope_summary: str
    keywords: list[str]
    origin_task: str | None
    replacement_task: str | None
    accepted_findings: list[str]
    result_summary: str | None
    verification_summary: str | None
    source_path: str | None


class TaskHeaderError(ValueError):
    """The current task has no usable version-2 signed metadata header."""


def load_current_task_header(repository: Path) -> str:
    """Return the validated YAML front matter, without sending task body text."""
    path = repository / ".harpia" / "tasks" / "current.md"
    try:
        repository_root = repository.resolve()
        resolved_path = path.resolve()
        resolved_path.relative_to(repository_root)
        if path.is_symlink() or not path.is_file():
            raise TaskHeaderError("current task file is not a regular local file")
        content = path.read_text(encoding="utf-8")
        lines = content.splitlines(keepends=True)
        if not lines or lines[0].rstrip("\r\n") != "---":
            raise TaskHeaderError("current task header is missing")
        closing = next(
            (index for index, line in enumerate(lines[1:], start=1)
             if line.rstrip("\r\n") == "---"),
            None,
        )
        if closing is None:
            raise TaskHeaderError(
                "current task header is missing its closing delimiter"
            )
        raw = "".join(lines[1:closing])
        header = "".join(lines[: closing + 1])
        metadata = yaml.safe_load(raw)
        TaskHeader.model_validate(metadata)
        validate_task_header_metadata(metadata, header)
    except TaskHeaderError:
        raise
    except (OSError, UnicodeError, yaml.YAMLError, ValidationError, ValueError) as exc:
        raise TaskHeaderError("current task header is unusable") from exc
    return header
