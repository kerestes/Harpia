"""Read-only, bounded sources for finding review."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import yaml


class ReviewContextError(ValueError):
    """The target project's current task context cannot be trusted."""


@dataclass(frozen=True)
class ReviewTaskContext:
    """The task facts allowed into a finding-review decision."""

    task_id: str
    objective: str
    scope_summary: str
    acceptance_criteria: tuple[str, ...]
    body: str
    included_scope: tuple[str, ...] = ()
    excluded_scope: tuple[str, ...] = ()

    def compact(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "objective": self.objective,
            "scope_summary": self.scope_summary,
            "acceptance_criteria": list(self.acceptance_criteria),
            "included_scope": list(self.included_scope),
            "excluded_scope": list(self.excluded_scope),
        }

    def expanded(self, limit: int | None = None) -> dict[str, Any]:
        """Return complete structured context for caller-side budget checks."""
        if limit is not None and len(self.body) > limit:
            raise ReviewContextError("current task context is too long")
        return {**self.compact(), "task_body": self.body}


def load_review_task_context(repository: Path) -> ReviewTaskContext:
    """Read only ``.harpia/tasks/current.md``; never discover sibling reports."""
    try:
        root = repository.expanduser()
        if root.is_symlink() or not root.is_dir():
            raise ReviewContextError("review directory is not a regular directory")
        root = root.resolve()
        path = root / ".harpia" / "tasks" / "current.md"
        resolved = path.resolve()
        resolved.relative_to(root)
        if (
            any(
                component.is_symlink()
                for component in (root / ".harpia", root / ".harpia" / "tasks", path)
            )
            or not path.is_file()
        ):
            raise ReviewContextError("current task is not a regular local file")
        text = path.read_text(encoding="utf-8")
    except ReviewContextError:
        raise
    except (OSError, UnicodeError, RuntimeError, ValueError) as exc:
        raise ReviewContextError("current task context is unavailable") from exc

    metadata, body = _front_matter(text)
    objective = metadata.get("objective")
    scope = metadata.get("scope_summary")
    task_id = metadata.get("task_id")
    if not all(
        isinstance(value, str) and value.strip()
        for value in (task_id, objective, scope)
    ):
        raise ReviewContextError("current task objective and scope are required")
    criteria = _acceptance_criteria(body)
    if not criteria:
        raise ReviewContextError("current task acceptance criteria are required")
    included, excluded = _scope_aggregates(body)
    return ReviewTaskContext(
        cast(str, task_id),
        cast(str, objective).strip(),
        cast(str, scope).strip(),
        criteria,
        body,
        included,
        excluded,
    )


def _front_matter(text: str) -> tuple[dict[str, Any], str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        raise ReviewContextError("current task header is missing")
    closing = next(
        (
            index
            for index, line in enumerate(lines[1:], 1)
            if line.rstrip("\r\n") == "---"
        ),
        None,
    )
    if closing is None:
        raise ReviewContextError("current task header is incomplete")
    try:
        metadata = yaml.safe_load("".join(lines[1:closing]))
    except yaml.YAMLError as exc:
        raise ReviewContextError("current task header is invalid") from exc
    if not isinstance(metadata, dict):
        raise ReviewContextError("current task header is invalid")
    return metadata, "".join(lines[closing + 1 :])


def _acceptance_criteria(body: str) -> tuple[str, ...]:
    match = re.search(
        r"(?ims)^##\s+acceptance criteria[ 	]*\n(?P<section>.*?)(?=^##\s+|\Z)",
        body,
    )
    if match is None:
        return ()
    criteria: list[str] = []
    for line in match.group("section").splitlines():
        value = re.sub(r"^\s*[-*]\s+(?:\[[ xX]\]\s*)?", "", line).strip()
        if value:
            criteria.append(value)
    return tuple(criteria)


def _scope_aggregates(body: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Extract only bullet summaries from optional included/excluded sections."""
    headings = list(
        re.finditer(r"(?im)^(?P<marks>#{2,3})[ \t]+(?P<title>[^\r\n]+)", body)
    )
    aggregates: dict[str, list[str]] = {"included": [], "excluded": []}
    for index, heading in enumerate(headings):
        title = heading.group("title").strip().casefold()
        key = (
            "included"
            if title in {"included", "included scope"}
            else "excluded"
            if title in {"excluded", "excluded scope"}
            else None
        )
        if key is None:
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        section = body[heading.end() : end]
        for line in section.splitlines():
            value = re.sub(r"^\s*[-*]\s+(?:\[[ xX]\]\s*)?", "", line).strip()
            if value:
                aggregates[key].append(value)
    return tuple(aggregates["included"]), tuple(aggregates["excluded"])
