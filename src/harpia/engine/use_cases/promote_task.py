"""Archive the exact local instance's signed current task and findings.

The declared finalization fields (``status``, ``result_summary``,
``verification_summary``, ``replacement_task``) record the operator
disposition relayed by the caller; they are never authenticated identity.
This use case validates no participants and never approves, corrects, or
creates a new task: it mechanically archives the current task and whatever
findings bundle is present under ``past/`` through the promotion move owner
in ``harpia.tasks.promotion``, and removes the sources only after verified
copies exist.  It does not read, write, or require the central coordination
index.  The optional ``task_id`` is a validated lookup key for recovering
the receipt after a completed promotion, never a caller-chosen path.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from harpia.config.project_origin import resolve_local_instance
from harpia.engine.requests import PromoteTaskRequest
from harpia.tasks.promotion import PromotionError, archive_current_task

PromoteTaskOutcome = Literal["created", "identical"]


class PromoteTaskError(ValueError):
    """A sanitized refusal or resumable partial failure of promotion.

    ``surviving_paths`` names the paths that remain after a partial move,
    ``conflicting_paths`` names destinations rejected as divergent, and
    ``resumable`` marks failures that converge by re-calling with the same
    arguments instead of moving or deleting anything by hand.
    """

    def __init__(
        self,
        message: str,
        *,
        surviving_paths: tuple[Path, ...] = (),
        conflicting_paths: tuple[Path, ...] = (),
        resumable: bool = False,
    ) -> None:
        super().__init__(message)
        self.surviving_paths = tuple(surviving_paths)
        self.conflicting_paths = tuple(conflicting_paths)
        self.resumable = resumable


@dataclass(frozen=True)
class PromoteTaskResult:
    """Receipt for one mechanical promotion of the signed current task."""

    outcome: PromoteTaskOutcome
    task_id: str
    family_id: str
    instance_id: str
    resolved_root: Path
    archived_task_path: Path
    findings_bundle_path: Path | None
    header_sha256: str
    archived_task_sha256: str
    status: str
    archive_date: str
    participants: tuple[str, ...]


def promote_task(request: PromoteTaskRequest) -> PromoteTaskResult:
    """Archive the exact instance's signed task under ``past/``.

    Resolution is bound to the exact local instance before any read or
    write.  Pre-write validation failures (invalid finalization, invalid
    signed header, unsafe or divergent destinations, unresolved instance)
    change nothing.  After a completed promotion, a repeat call supplying
    the validated ``task_id`` lookup key returns the existing receipt from
    the archived header with zero writes.
    """

    if not isinstance(request.directory, Path):
        raise PromoteTaskError("Promotion directory is invalid")
    instance = resolve_local_instance(request.directory)
    try:
        receipt = archive_current_task(
            instance.directory,
            status=request.status,
            result_summary=request.result_summary,
            verification_summary=request.verification_summary,
            replacement_task=request.replacement_task,
            lookup_task_id=request.task_id,
        )
    except PromotionError as exc:
        raise PromoteTaskError(
            str(exc),
            surviving_paths=exc.surviving_paths,
            conflicting_paths=exc.conflicting_paths,
            resumable=exc.resumable,
        ) from exc
    return PromoteTaskResult(
        outcome=receipt.outcome,
        task_id=receipt.task_id,
        family_id=instance.family_id,
        instance_id=instance.instance_id,
        resolved_root=instance.directory,
        archived_task_path=receipt.archived_task_path,
        findings_bundle_path=receipt.findings_bundle_path,
        header_sha256=receipt.header_sha256,
        archived_task_sha256=receipt.archived_task_sha256,
        status=receipt.status,
        archive_date=receipt.archive_date,
        participants=receipt.participants,
    )


# Explicit alias keeps the dispatcher terminology readable for callers.
promote_task_use_case = promote_task
