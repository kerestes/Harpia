"""Archive the signed current task and its findings bundle under ``past/``.

This module is the narrow move owner for ``promote_task``.  It reads only
``.harpia/tasks/current.md`` and ``.harpia/tasks/findings/<task_id>/`` under
the exact resolved instance and writes only
``.harpia/tasks/past/<header-date>-<task_id>.md`` and
``.harpia/tasks/past/findings/<task_id>/``.  It never validates participants:
the findings bundle is archived exactly as present (files are copied as
bytes and report bodies are never parsed), and the participant echo on the
receipt is derived only from archived bundle filenames.  There is no
interaction with the central coordination index.

Move order is deliberate: write and verify the archived task exclusively,
then copy and verify the findings bundle file-by-file exclusively, then
remove the sources last (the findings bundle first, the current task last)
so that any retry still finds the signed source task present.  All
validation and destination classification happens before the first write;
failures after that point report the surviving paths and are resumable by
re-calling with the same arguments.
"""

from __future__ import annotations

import hashlib
import os
import re
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, cast

import yaml
from pydantic import ValidationError

from harpia.tasks.gate_selection import TaskHeader
from harpia.tasks.signing import (
    TaskSignature,
    TaskStatus,
    finalize_task,
    serialize_header,
    validate_task_header_metadata,
)

PromotionOutcome = Literal["created", "identical"]

_SAFE_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_DATE_SHAPE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
_PROMOTION_STATUSES = {"promoted", "deprecated"}
_INVALID_HEADER_MESSAGE = "Signed current task header is invalid"


class PromotionError(ValueError):
    """A sanitized refusal or resumable partial failure of promotion."""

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
class PromotionReceipt:
    """Verified archive outcome returned by the move owner."""

    outcome: PromotionOutcome
    task_id: str
    archived_task_path: Path
    findings_bundle_path: Path | None
    header_sha256: str
    archived_task_sha256: str
    status: str
    archive_date: str
    participants: tuple[str, ...]


@dataclass(frozen=True)
class _BundleFile:
    name: str
    data: bytes


def _invalid(message: str) -> PromotionError:
    return PromotionError(message)


def _validate_safe_task_id(value: object, message: str) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or value != value.strip()
        or len(value) > 128
        or ".." in value
        or value.endswith(".")
        or _SAFE_COMPONENT.fullmatch(value) is None
    ):
        raise _invalid(message)
    return value


def _validate_finalization(
    status: object,
    result_summary: object,
    verification_summary: object,
    replacement_task: object,
) -> None:
    if not isinstance(status, str) or status not in _PROMOTION_STATUSES:
        raise _invalid("Promotion status must be promoted or deprecated")
    for value in (result_summary, verification_summary):
        if not isinstance(value, str) or not " ".join(value.split()):
            raise _invalid("Declared finalization is invalid")
    if replacement_task is not None and not isinstance(replacement_task, str):
        raise _invalid("Declared finalization is invalid")
    if status == "deprecated" and (
        not isinstance(replacement_task, str)
        or not " ".join(replacement_task.split())
    ):
        raise _invalid("Deprecated promotion requires replacement_task")


def _byte_lines(raw: bytes) -> list[bytes]:
    lines: list[bytes] = []
    start = 0
    while start < len(raw):
        index = raw.find(b"\n", start)
        if index == -1:
            lines.append(raw[start:])
            break
        lines.append(raw[start : index + 1])
        start = index + 1
    return lines


def _parse_signed_header(raw: bytes) -> tuple[bytes, bytes, TaskSignature]:
    """Parse the strict version-2 signed header, returning header/body bytes.

    This uses the same definition as participant submission and
    ``resume_findings`` (the ``TaskHeader`` model plus
    ``validate_task_header_metadata``), but only the header bytes are
    decoded; the body is carried verbatim as bytes.
    """

    lines = _byte_lines(raw)
    if not lines or lines[0].rstrip(b"\r\n") != b"---":
        raise _invalid(_INVALID_HEADER_MESSAGE)
    closing = next(
        (
            index
            for index, line in enumerate(lines[1:], 1)
            if line.rstrip(b"\r\n") == b"---"
        ),
        None,
    )
    if closing is None:
        raise _invalid(_INVALID_HEADER_MESSAGE)
    header_bytes = b"".join(lines[: closing + 1])
    body = raw[len(header_bytes) :]
    try:
        header_text = header_bytes.decode("utf-8")
        yaml_text = b"".join(lines[1:closing]).decode("utf-8")
        metadata: object = yaml.safe_load(yaml_text)
        validated = TaskHeader.model_validate(metadata)
        validate_task_header_metadata(metadata, header_text)
    except (
        UnicodeError,
        yaml.YAMLError,
        ValidationError,
        ValueError,
        TypeError,
        RecursionError,
    ) as exc:
        raise _invalid(_INVALID_HEADER_MESSAGE) from exc
    if _DATE_SHAPE.fullmatch(validated.date) is None:
        raise _invalid(_INVALID_HEADER_MESSAGE)
    signature = TaskSignature(
        signature_version=validated.signature_version,
        task_id=validated.task_id,
        kind=validated.kind,
        status=validated.status,
        date=validated.date,
        module=validated.module,
        objective=validated.objective,
        scope_summary=validated.scope_summary,
        keywords=tuple(validated.keywords),
        origin_task=validated.origin_task,
        replacement_task=validated.replacement_task,
        accepted_findings=tuple(validated.accepted_findings),
        result_summary=validated.result_summary,
        verification_summary=validated.verification_summary,
        source_path=validated.source_path,
    )
    return header_bytes, body, signature


def _kind(path: Path) -> Literal["absent", "regular", "directory", "unsafe"]:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return "absent"
    except OSError as exc:
        raise _invalid(f"Promotion path is unsafe: {path}") from exc
    if stat.S_ISLNK(mode):
        return "unsafe"
    if stat.S_ISREG(mode):
        return "regular"
    if stat.S_ISDIR(mode):
        return "directory"
    return "unsafe"


def _check_chain(root: Path, parts: tuple[str, ...]) -> None:
    """Refuse symlinked or non-directory components above a target."""

    current = root
    for part in parts:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return
        except OSError as exc:
            raise _invalid(f"Promotion path chain is unsafe: {current}") from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise _invalid(f"Promotion path chain is unsafe: {current}")


def _ensure_chain(root: Path, parts: tuple[str, ...]) -> Path:
    """Create missing chain directories stepwise, refusing unsafe components."""

    current = root
    for part in parts:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            try:
                os.mkdir(current)
            except FileExistsError:
                mode = current.lstat().st_mode
                if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
                    raise _invalid(
                        f"Promotion path chain is unsafe: {current}"
                    ) from None
                continue
            continue
        except OSError as exc:
            raise _invalid(f"Promotion path chain is unsafe: {current}") from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise _invalid(f"Promotion path chain is unsafe: {current}")
    return current


def _read_regular(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise _invalid(f"Promotion path is unavailable: {path}") from exc


def _file_state(
    path: Path, expected: bytes
) -> Literal["absent", "identical", "divergent", "unsafe"]:
    kind = _kind(path)
    if kind == "absent":
        return "absent"
    if kind != "regular":
        return "unsafe"
    return "identical" if _read_regular(path) == expected else "divergent"


def _participants_from_names(names: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    participants = {
        name[:-3] for name in names if name.endswith(".md") and len(name) > 3
    }
    return tuple(sorted(participants))


def _inventory_source_bundle(directory: Path) -> tuple[_BundleFile, ...]:
    try:
        entries = sorted(directory.iterdir(), key=lambda path: path.name)
    except OSError as exc:
        raise _invalid(f"Promotion findings bundle is unsafe: {directory}") from exc
    files: list[_BundleFile] = []
    for entry in entries:
        try:
            mode = entry.lstat().st_mode
        except OSError as exc:
            raise _invalid(
                f"Promotion findings bundle entry is unsafe: {entry}"
            ) from exc
        if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
            raise _invalid(f"Promotion findings bundle entry is unsafe: {entry}")
        files.append(_BundleFile(entry.name, _read_regular(entry)))
    return tuple(files)


def _bundle_participants(directory: Path) -> tuple[str, ...]:
    try:
        entries = sorted(directory.iterdir(), key=lambda path: path.name)
    except OSError as exc:
        raise _invalid(f"Promotion findings bundle is unsafe: {directory}") from exc
    names: list[str] = []
    for entry in entries:
        try:
            mode = entry.lstat().st_mode
        except OSError:
            continue
        if stat.S_ISREG(mode) and not stat.S_ISLNK(mode):
            names.append(entry.name)
    return _participants_from_names(names)


def _write_file_exclusively(path: Path, data: bytes) -> None:
    """Create ``path`` with ``data`` without ever replacing an existing file.

    Bytes are written to an exclusive temporary file in the destination
    directory and hard-linked into place, so a failed write never leaves a
    partial destination file behind.
    """

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    try:
        os.link(temporary, path)
    except FileExistsError as exc:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise PromotionError(
            f"Promotion destination already exists: {path}",
            conflicting_paths=(path,),
        ) from exc
    except OSError:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    try:
        temporary.unlink(missing_ok=True)
    except OSError:
        pass


def _verify_file(path: Path, expected: bytes) -> None:
    if path.read_bytes() != expected:
        raise OSError(f"Promotion verification failed: {path}")


def _remove_regular_file(path: Path) -> None:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
        raise OSError(f"Promotion source changed during removal: {path}")
    path.unlink()


def _remove_directory(path: Path) -> None:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return
    if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
        raise OSError(f"Promotion source changed during removal: {path}")
    path.rmdir()


def _collect_surviving(paths: list[Path]) -> tuple[Path, ...]:
    surviving: list[Path] = []
    for path in paths:
        try:
            path.lstat()
        except FileNotFoundError:
            continue
        except OSError:
            if path not in surviving:
                surviving.append(path)
            continue
        resolved = path.resolve()
        if resolved not in surviving:
            surviving.append(resolved)
    return tuple(surviving)


def _lookup_receipt(root: Path, lookup_task_id: str) -> PromotionReceipt:
    """Recover an existing receipt from ``past/`` with zero writes."""

    tasks_dir = root / ".harpia" / "tasks"
    past_dir = tasks_dir / "past"
    _check_chain(root, (".harpia", "tasks", "past"))
    if _kind(past_dir) == "absent":
        raise _invalid("Archived task was not found for the supplied task_id")
    if _kind(past_dir) != "directory":
        raise _invalid(f"Promotion path is unsafe: {past_dir}")
    suffix = f"-{lookup_task_id}.md"
    candidates: list[tuple[str, Path]] = []
    try:
        entries = sorted(past_dir.iterdir(), key=lambda path: path.name)
    except OSError as exc:
        raise _invalid(f"Promotion path is unsafe: {past_dir}") from exc
    for entry in entries:
        if not entry.name.endswith(suffix):
            continue
        date_part = entry.name[:10]
        if (
            len(entry.name) <= 11
            or entry.name[10] != "-"
            or _DATE_SHAPE.fullmatch(date_part) is None
        ):
            continue
        candidates.append((date_part, entry))
    if not candidates:
        raise _invalid("Archived task was not found for the supplied task_id")
    if len(candidates) > 1:
        raise _invalid("Archived task lookup is ambiguous for the supplied task_id")
    archive_date, archived_path = candidates[0]
    if _kind(archived_path) != "regular":
        raise _invalid(f"Promotion path is unsafe: {archived_path}")
    raw = _read_regular(archived_path)
    header_bytes, _body, signature = _parse_signed_header(raw)
    if signature.task_id != lookup_task_id or signature.date != archive_date:
        raise _invalid("Archived task header does not match the supplied task_id")
    if signature.status not in _PROMOTION_STATUSES:
        raise _invalid("Archived task header is not a finalized promotion")
    dest_bundle = past_dir / "findings" / lookup_task_id
    _check_chain(root, (".harpia", "tasks", "past", "findings"))
    bundle_kind = _kind(dest_bundle)
    if bundle_kind == "unsafe" or bundle_kind == "regular":
        raise _invalid(f"Promotion path is unsafe: {dest_bundle}")
    participants: tuple[str, ...] = ()
    findings_path: Path | None = None
    if bundle_kind == "directory":
        participants = _bundle_participants(dest_bundle)
        findings_path = dest_bundle.resolve()
    return PromotionReceipt(
        outcome="identical",
        task_id=lookup_task_id,
        archived_task_path=archived_path.resolve(),
        findings_bundle_path=findings_path,
        header_sha256=hashlib.sha256(header_bytes).hexdigest(),
        archived_task_sha256=hashlib.sha256(raw).hexdigest(),
        status=signature.status,
        archive_date=signature.date,
        participants=participants,
    )


def archive_current_task(
    root: Path,
    *,
    status: object,
    result_summary: object,
    verification_summary: object,
    replacement_task: object = None,
    lookup_task_id: object = None,
) -> PromotionReceipt:
    """Archive the signed current task (or recover its receipt) at ``root``."""

    lookup_id: str | None = None
    if lookup_task_id is not None:
        lookup_id = _validate_safe_task_id(
            lookup_task_id, "Promotion task_id lookup is invalid"
        )
    _validate_finalization(
        status, result_summary, verification_summary, replacement_task
    )

    tasks_dir = root / ".harpia" / "tasks"
    _check_chain(root, (".harpia", "tasks"))
    current = tasks_dir / "current.md"
    current_kind = _kind(current)
    if current_kind == "absent":
        if lookup_id is None:
            raise _invalid(
                "Promotion requires a signed current task or a task_id lookup"
            )
        return _lookup_receipt(root, lookup_id)
    if current_kind != "regular":
        raise _invalid(f"Promotion source is unsafe: {current}")
    raw = _read_regular(current)
    _header_bytes, body, signature = _parse_signed_header(raw)
    task_id = _validate_safe_task_id(signature.task_id, _INVALID_HEADER_MESSAGE)
    if lookup_id is not None and lookup_id != task_id:
        raise _invalid("Promotion task_id does not match the signed current task")
    try:
        finalized = finalize_task(
            signature,
            result_summary=cast(str, result_summary),
            verification_summary=cast(str, verification_summary),
            status=cast(TaskStatus, status),
            replacement_task=cast(str | None, replacement_task),
        )
    except (ValueError, TypeError) as exc:
        raise _invalid("Declared finalization is invalid") from exc
    try:
        finalized_header = serialize_header(finalized).encode("utf-8")
    except ValueError as exc:
        raise _invalid("Declared finalization is invalid") from exc
    archived_bytes = finalized_header + body
    header_sha256 = hashlib.sha256(finalized_header).hexdigest()
    archived_task_sha256 = hashlib.sha256(archived_bytes).hexdigest()
    archive_date = signature.date

    source_bundle = tasks_dir / "findings" / task_id
    _check_chain(root, (".harpia", "tasks", "findings"))
    bundle_kind = _kind(source_bundle)
    if bundle_kind in ("unsafe", "regular"):
        raise _invalid(f"Promotion findings bundle is unsafe: {source_bundle}")
    source_present = bundle_kind == "directory"
    source_files = _inventory_source_bundle(source_bundle) if source_present else ()

    past_dir = tasks_dir / "past"
    dest_task = past_dir / f"{archive_date}-{task_id}.md"
    dest_bundle = past_dir / "findings" / task_id
    _check_chain(root, (".harpia", "tasks", "past", "findings"))
    dest_task_state = _file_state(dest_task, archived_bytes)
    if dest_task_state == "unsafe":
        raise _invalid(f"Promotion destination is unsafe: {dest_task}")
    if dest_task_state == "divergent":
        raise PromotionError(
            "Promotion destination already exists with different content: "
            f"{dest_task}. Nothing was moved.",
            conflicting_paths=(dest_task,),
        )
    dest_bundle_kind = _kind(dest_bundle)
    if dest_bundle_kind in ("unsafe", "regular"):
        raise _invalid(f"Promotion destination is unsafe: {dest_bundle}")
    if source_present and dest_bundle_kind == "directory":
        for bundle_file in source_files:
            dest_file = dest_bundle / bundle_file.name
            state = _file_state(dest_file, bundle_file.data)
            if state == "unsafe":
                raise _invalid(f"Promotion destination is unsafe: {dest_file}")
            if state == "divergent":
                raise PromotionError(
                    "Promotion destination already exists with different "
                    f"content: {dest_file}. Nothing was moved.",
                    conflicting_paths=(dest_file,),
                )
    already_copied_bundle = False
    if not source_present and dest_bundle_kind == "directory":
        # A prior attempt verified this bundle and removed its source; only
        # an identical archived task proves that provenance. Anything else
        # is a foreign destination and must not be adopted silently.
        if dest_task_state != "identical":
            raise PromotionError(
                "Promotion destination already exists with different "
                f"content: {dest_bundle}. Nothing was moved.",
                conflicting_paths=(dest_bundle,),
            )
        already_copied_bundle = True

    if source_present:
        participants = _participants_from_names(tuple(f.name for f in source_files))
    elif already_copied_bundle:
        participants = _bundle_participants(dest_bundle)
    else:
        participants = ()
    findings_path: Path | None = (
        dest_bundle.resolve() if (source_present or already_copied_bundle) else None
    )
    outcome: PromotionOutcome = (
        "identical" if dest_task_state == "identical" else "created"
    )

    surviving_candidates: list[Path] = [dest_task, dest_bundle]
    surviving_candidates.extend(dest_bundle / f.name for f in source_files)
    surviving_candidates.extend([current, source_bundle])
    surviving_candidates.extend(source_bundle / f.name for f in source_files)

    try:
        if dest_task_state == "absent":
            _ensure_chain(root, (".harpia", "tasks", "past"))
            _write_file_exclusively(dest_task, archived_bytes)
        _verify_file(dest_task, archived_bytes)
        if source_present:
            _ensure_chain(root, (".harpia", "tasks", "past", "findings", task_id))
            for bundle_file in source_files:
                dest_file = dest_bundle / bundle_file.name
                state = _file_state(dest_file, bundle_file.data)
                if state == "divergent" or state == "unsafe":
                    raise PromotionError(
                        "Promotion destination already exists with different "
                        f"content: {dest_file}",
                        conflicting_paths=(dest_file,),
                    )
                if state == "absent":
                    _write_file_exclusively(dest_file, bundle_file.data)
                _verify_file(dest_file, bundle_file.data)
        if source_present:
            for bundle_file in source_files:
                _remove_regular_file(source_bundle / bundle_file.name)
            _remove_directory(source_bundle)
        _remove_regular_file(current)
    except PromotionError as exc:
        surviving = _collect_surviving(surviving_candidates)
        if exc.surviving_paths:
            raise
        raise PromotionError(
            str(exc),
            surviving_paths=surviving,
            conflicting_paths=exc.conflicting_paths,
            resumable=exc.resumable,
        ) from exc
    except OSError as exc:
        surviving = _collect_surviving(surviving_candidates)
        paths_text = ", ".join(str(path) for path in surviving)
        raise PromotionError(
            "Promotion partially completed and is resumable by re-calling "
            f"promote_task. Surviving paths: {paths_text}",
            surviving_paths=surviving,
            resumable=True,
        ) from exc

    return PromotionReceipt(
        outcome=outcome,
        task_id=task_id,
        archived_task_path=dest_task.resolve(),
        findings_bundle_path=findings_path,
        header_sha256=header_sha256,
        archived_task_sha256=archived_task_sha256,
        status=finalized.status,
        archive_date=archive_date,
        participants=participants,
    )
