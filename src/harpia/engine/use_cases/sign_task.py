"""Controlled creation of the exact local instance's current task."""

from __future__ import annotations

import hashlib
import re
import stat
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Literal

import yaml

from harpia.config.coordination_index import (
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    register_or_reconcile_local_instance,
)
from harpia.config.paths import coordination_index_path
from harpia.config.project_origin import LocalInstance, resolve_local_instance
from harpia.engine.requests import FinalizeTaskRequest, SignTaskRequest
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)
from harpia.tasks.signing import TaskSignature, serialize_header
from harpia.tasks.signing import finalize_task as apply_finalization
from harpia.tasks.signing import sign_task as sign_metadata

SignTaskOutcome = Literal["created", "identical", "replaced_empty", "overwritten"]

_CONFLICT_MESSAGE = (
    "Current task already exists with written content; "
    "refusing to overwrite without confirmed overwrite consent"
)
_UNSAFE_TARGET_MESSAGE = "Current task target is not a safe writable regular file"
_ARCHIVE_COLLISION_MESSAGE = (
    "Predecessor archive path already exists; refusing to overwrite the current task"
)
_WRITE_FAILURE_MESSAGE = "Current task could not be written safely"

_SAFE_ARCHIVE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_DATE_SHAPE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")


class SignTaskError(ValueError):
    """A sanitized refusal of controlled task creation."""


@dataclass(frozen=True)
class SignTaskResult:
    """Receipt for one controlled ``current.md`` creation."""

    task_id: str
    header: str
    path: Path
    family_id: str
    instance_id: str
    resolved_root: Path
    outcome: SignTaskOutcome
    header_sha256: str
    coordination: CoordinationState | None = None
    coordination_diagnostic: RegistrationDiagnostic | None = None
    previous_task_id: str | None = None
    previous_header_sha256: str | None = None
    archived_path: Path | None = None
    signature: TaskSignature | None = None


def _coordinate(
    instance: LocalInstance, index_path: Path | None
) -> tuple[CoordinationState, RegistrationDiagnostic | None]:
    """Best-effort identity coordination; never rolls back local success."""

    try:
        registration = register_or_reconcile_local_instance(
            index_path or coordination_index_path(), instance
        )
        return coordination_outcome(registration)
    except Exception:
        return "pending", None


def _check_directory_chain(root: Path, relative_parts: tuple[str, ...]) -> None:
    """Refuse symlinked or non-directory components above the target."""

    current = root
    for part in relative_parts:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return
        except OSError as exc:
            raise SignTaskError(_UNSAFE_TARGET_MESSAGE) from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise SignTaskError(_UNSAFE_TARGET_MESSAGE)


def _read_existing(target: Path) -> tuple[bytes, str]:
    """Read a regular UTF-8 target or refuse without exposing its content."""

    try:
        mode = target.lstat().st_mode
    except OSError as exc:
        raise SignTaskError(_UNSAFE_TARGET_MESSAGE) from exc
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
        raise SignTaskError(_UNSAFE_TARGET_MESSAGE)
    try:
        raw = target.read_bytes()
    except OSError as exc:
        raise SignTaskError(_UNSAFE_TARGET_MESSAGE) from exc
    try:
        return raw, raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SignTaskError(_UNSAFE_TARGET_MESSAGE) from exc


def _front_matter(text: str) -> dict[str, object] | None:
    # A leading BOM is stripped for identity parsing only; the predecessor
    # bytes archived by the caller stay verbatim.
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        return None
    closing = next(
        (
            index
            for index, line in enumerate(lines[1:], 1)
            if line.rstrip("\r\n") == "---"
        ),
        None,
    )
    if closing is None:
        return None
    try:
        metadata = yaml.safe_load("".join(lines[1:closing]))
    except (yaml.YAMLError, ValueError, RecursionError):
        return None
    return metadata if isinstance(metadata, dict) else None


def _archive_identity(
    metadata: dict[str, object] | None, raw: bytes, fallback_date: str
) -> tuple[str, str, str]:
    """Return (receipt previous id, archive date, archive id token)."""

    digest = hashlib.sha256(raw).hexdigest()
    unknown = f"unknown-{digest[:12]}"
    parsed_id: str | None = None
    archive_date = fallback_date
    if metadata is not None:
        raw_id = metadata.get("task_id")
        if isinstance(raw_id, str) and raw_id.strip():
            parsed_id = raw_id.strip()
        raw_date = metadata.get("date")
        calendar_date: date | None = None
        if isinstance(raw_date, datetime):
            calendar_date = raw_date.date()
        elif isinstance(raw_date, date):
            calendar_date = raw_date
        elif isinstance(raw_date, str) and _DATE_SHAPE.fullmatch(raw_date):
            try:
                parsed_date = date.fromisoformat(raw_date)
            except ValueError:
                parsed_date = None
            if parsed_date is not None and parsed_date.isoformat() == raw_date:
                calendar_date = parsed_date
        if calendar_date is not None:
            archive_date = calendar_date.isoformat()
    archive_token = unknown
    if (
        parsed_id is not None
        and len(parsed_id) <= 128
        and ".." not in parsed_id
        and not parsed_id.endswith(".")
        and _SAFE_ARCHIVE_ID.fullmatch(parsed_id)
    ):
        archive_token = parsed_id
    # The receipt reports the bounded archive-safe token: a safe parsed id
    # is unchanged, while unsafe or overlong ids fall back to ``unknown-*``
    # exactly like the archive filename token.
    return archive_token, archive_date, archive_token


def _path_exists(path: Path) -> bool:
    try:
        path.lstat()
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise SignTaskError(_UNSAFE_TARGET_MESSAGE) from exc
    return True


def sign_task(
    request: SignTaskRequest, *, index_path: Path | None = None
) -> SignTaskResult:
    """Create ``current.md`` holding only the serialized signed header.

    The existing-file state machine is applied at the resolved instance:

    - absent: create through the bounded writer;
    - regular UTF-8 file with at most 5 lines: replace as empty;
    - byte-identical to the generated header: identical receipt, no rewrite;
    - more than 5 lines and not identical: refuse with zero writes unless
      ``overwrite`` (declared consent) is set, in which case the predecessor
      is archived verbatim in the same bounded-writer transaction;
    - non-regular, symlinked, unreadable, or non-UTF-8: refuse always.

    The tool never accepts a task body.
    """

    if not isinstance(request.overwrite, bool):
        raise SignTaskError("overwrite must be a boolean")
    instance = resolve_local_instance(request.directory)
    root = instance.directory
    signature = sign_metadata(request.draft)
    header_text = serialize_header(signature)
    generated = header_text.encode("utf-8")
    header_sha256 = hashlib.sha256(generated).hexdigest()

    tasks_dir = root / ".harpia" / "tasks"
    target = tasks_dir / "current.md"
    _check_directory_chain(root, (".harpia", "tasks"))

    outcome: SignTaskOutcome
    files: tuple[ProjectFile, ...]
    previous_task_id: str | None = None
    previous_header_sha256: str | None = None
    archived_path: Path | None = None

    if not _path_exists(target):
        outcome = "created"
        files = (ProjectFile(target, header_text, replace_existing=False),)
    else:
        raw, text = _read_existing(target)
        if raw == generated:
            outcome = "identical"
            files = ()
        elif len(text.splitlines()) <= 5:
            outcome = "replaced_empty"
            files = (ProjectFile(target, header_text, replace_existing=True),)
        elif not request.overwrite:
            raise SignTaskError(_CONFLICT_MESSAGE)
        else:
            outcome = "overwritten"
            previous_header_sha256 = hashlib.sha256(raw).hexdigest()
            previous_task_id, archive_date, archive_token = _archive_identity(
                _front_matter(text), raw, signature.date
            )
            archived_path = (
                tasks_dir / "past" / f"{archive_date}-{archive_token}.md"
            )
            _check_directory_chain(root, (".harpia", "tasks", "past"))
            if _path_exists(archived_path):
                raise SignTaskError(_ARCHIVE_COLLISION_MESSAGE)
            files = (
                ProjectFile(archived_path, text, replace_existing=False),
                ProjectFile(target, header_text, replace_existing=True),
            )

    if files:
        try:
            write_project_files(ProjectWritePlan(root, files))
        except ProjectWriteError as exc:
            raise SignTaskError(_WRITE_FAILURE_MESSAGE) from exc

    coordination, coordination_diagnostic = _coordinate(instance, index_path)
    return SignTaskResult(
        task_id=signature.task_id,
        header=header_text,
        path=target.resolve(),
        family_id=instance.family_id,
        instance_id=instance.instance_id,
        resolved_root=root,
        outcome=outcome,
        header_sha256=header_sha256,
        coordination=coordination,
        coordination_diagnostic=coordination_diagnostic,
        previous_task_id=previous_task_id,
        previous_header_sha256=previous_header_sha256,
        archived_path=archived_path.resolve() if archived_path is not None else None,
        signature=signature,
    )


def finalize_task(request: FinalizeTaskRequest) -> TaskSignature:
    """Finalize a signed task without changing its identity."""
    return apply_finalization(
        request.signature,
        result_summary=request.result_summary,
        verification_summary=request.verification_summary,
        status=request.status,
        replacement_task=request.replacement_task,
    )


# Explicit aliases keep the dispatcher terminology readable for callers.
sign_task_use_case = sign_task
finalize_task_use_case = finalize_task
