"""Read-only resume of stored participant finding reports."""

from __future__ import annotations

import stat
from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.config.project_origin import resolve_local_instance
from harpia.engine.requests import ResumeFindingsRequest
from harpia.tasks.gate_selection import TaskHeaderError, load_current_task_header
from harpia.tasks.review_report import (
    ParsedFindingSummary,
    ReportValidationError,
    SystemOneReviewSummary,
    parse_report_front_matter,
    sort_summaries_for_report,
    validate_findings_chain,
)


class ResumeFindingsError(ValueError):
    """Stored participant reports cannot be resumed safely."""


@dataclass(frozen=True)
class ResumeFindingSummary:
    finding_id: str
    level: str
    position: int
    summary: str
    cause: str
    impact: str
    potential_solution: str
    references: tuple[str, ...]
    system_one_review: SystemOneReviewSummary


@dataclass(frozen=True)
class ResumeParticipant:
    participant_id: str
    report_path: Path
    submission_sha256: str
    findings: tuple[ResumeFindingSummary, ...]


@dataclass(frozen=True)
class ResumeFindingsResult:
    task_id: str
    family_id: str
    instance_id: str
    resolved_root: Path
    participants: tuple[ResumeParticipant, ...]


def _signed_task_id(root: Path) -> str:
    try:
        header = load_current_task_header(root)
    except TaskHeaderError as exc:
        raise ResumeFindingsError(
            "Resume requires a valid signed current task for the exact local instance"
        ) from exc
    lines = header.splitlines()
    # load_current_task_header guarantees complete delimiters and a dict header.
    closing = next(
        (index for index, line in enumerate(lines[1:], 1) if line == "---"),
        None,
    )
    if closing is None:
        raise ResumeFindingsError(
            "Resume requires a valid signed current task for the exact local instance"
        )
    try:
        metadata = yaml.safe_load("\n".join(lines[1:closing]))
    except (yaml.YAMLError, ValueError, RecursionError) as exc:
        raise ResumeFindingsError(
            "Resume requires a valid signed current task for the exact local instance"
        ) from exc
    task_id = metadata.get("task_id") if isinstance(metadata, dict) else None
    if not isinstance(task_id, str) or not task_id.strip():
        raise ResumeFindingsError(
            "Resume requires a valid signed current task for the exact local instance"
        )
    return task_id


def _summary(entry: ParsedFindingSummary) -> ResumeFindingSummary:
    return ResumeFindingSummary(
        finding_id=entry.finding_id,
        level=entry.level,
        position=entry.position,
        summary=entry.summary,
        cause=entry.cause,
        impact=entry.impact,
        potential_solution=entry.potential_solution,
        references=entry.references,
        system_one_review=entry.system_one_review,
    )


def resume_findings(request: ResumeFindingsRequest) -> ResumeFindingsResult:
    """Return front-matter summaries for participants actually present.

    Resolution is bound to the exact local instance and its signed current
    task.  Only report front matter is read; bodies are never parsed, and no
    expected or missing participant is ever claimed.  This operation writes
    nothing.
    """

    instance = resolve_local_instance(request.project_directory)
    root = instance.directory
    task_id = _signed_task_id(root)
    try:
        directory = validate_findings_chain(root, task_id)
    except ReportValidationError as exc:
        raise ResumeFindingsError("Stored participant reports are unsafe") from exc
    try:
        directory.lstat()
    except FileNotFoundError:
        return ResumeFindingsResult(
            task_id, instance.family_id, instance.instance_id, root, ()
        )
    except OSError as exc:
        raise ResumeFindingsError("Stored participant reports are unsafe") from exc
    participants: list[ResumeParticipant] = []
    try:
        entries = sorted(directory.iterdir(), key=lambda path: path.name)
    except OSError as exc:
        raise ResumeFindingsError("Stored participant reports are unavailable") from exc
    for entry in entries:
        if entry.suffix != ".md":
            continue
        try:
            mode = entry.lstat().st_mode
        except OSError as exc:
            raise ResumeFindingsError("Stored participant reports are unsafe") from exc
        if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
            raise ResumeFindingsError("Stored participant reports are unsafe")
        try:
            parsed = parse_report_front_matter(entry)
        except ReportValidationError as exc:
            raise ResumeFindingsError(
                "Stored participant report front matter is invalid"
            ) from exc
        if (
            parsed.participant_id != entry.stem
            or parsed.task_id != task_id
            or parsed.family_id != instance.family_id
            or parsed.instance_id != instance.instance_id
        ):
            raise ResumeFindingsError("Stored participant report identity is invalid")
        participants.append(
            ResumeParticipant(
                participant_id=parsed.participant_id,
                report_path=entry.resolve(),
                submission_sha256=parsed.submission_sha256,
                findings=tuple(
                    _summary(item)
                    for item in sort_summaries_for_report(parsed.findings)
                ),
            )
        )
    participants.sort(key=lambda item: item.participant_id)
    return ResumeFindingsResult(
        task_id, instance.family_id, instance.instance_id, root, tuple(participants)
    )
