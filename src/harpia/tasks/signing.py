"""Pure deterministic task-signature metadata and lifecycle operations."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import date
from typing import Literal, cast

import yaml

TaskKind = Literal["standard", "corrective", "continuation", "governance"]
TaskStatus = Literal[
    "active",
    "under-review",
    "decision-pending",
    "incomplete",
    "promoted",
    "deprecated",
]

_KINDS = {"standard", "corrective", "continuation", "governance"}
_MAX_KEYWORDS = 15
_MAX_KEYWORD_LENGTH = 64
_MAX_HEADER_BYTES = 4096

_STATUSES = {
    "active",
    "under-review",
    "decision-pending",
    "incomplete",
    "promoted",
    "deprecated",
}


def _text(value: object, name: str, *, required: bool = True) -> str | None:
    if value is None and not required:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")
    normalized = " ".join(value.split())
    if required and not normalized:
        raise ValueError(f"{name} must not be blank")
    return normalized or None


def _items(
    values: object,
    name: str,
    *,
    max_count: int | None = None,
    max_length: int | None = None,
) -> tuple[str, ...]:
    if values is None:
        return ()
    if isinstance(values, str) or not isinstance(values, (list, tuple, set, frozenset)):
        raise ValueError(f"{name} must be a sequence of strings")
    normalized_values = []
    for value in values:
        item = _text(value, name)
        if item is not None:
            if max_length is not None and len(item) > max_length:
                raise ValueError(
                    f"{name} values must be at most {max_length} characters"
                )
            normalized_values.append(item.lower())
    normalized = set(normalized_values)
    if max_count is not None and len(normalized) > max_count:
        raise ValueError(f"{name} must contain at most {max_count} keywords")
    return tuple(sorted(normalized))


@dataclass(frozen=True)
class TaskDraft:
    """Caller-supplied task facts; kind and task ID are never inferred."""

    task_id: str
    kind: TaskKind
    objective: str
    scope_summary: str
    module: str
    origin_task: str | None = None
    accepted_findings: tuple[str, ...] | list[str] | None = None
    keywords: tuple[str, ...] | list[str] | None = None
    source_path: str | None = None


@dataclass(frozen=True)
class TaskSignature:
    """Normalized task metadata, suitable for a compact task header."""

    signature_version: int
    task_id: str
    kind: TaskKind
    status: TaskStatus
    date: str
    module: str
    objective: str
    scope_summary: str
    keywords: tuple[str, ...]
    origin_task: str | None = None
    replacement_task: str | None = None
    accepted_findings: tuple[str, ...] = ()
    result_summary: str | None = None
    verification_summary: str | None = None
    source_path: str | None = None

    def metadata(self) -> dict[str, object]:
        """Return normalized values without the generated serialization wrapper."""
        return {
            "signature_version": self.signature_version,
            "task_id": self.task_id,
            "kind": self.kind,
            "status": self.status,
            "date": self.date,
            "module": self.module,
            "objective": self.objective,
            "scope_summary": self.scope_summary,
            "keywords": list(self.keywords),
            "origin_task": self.origin_task,
            "replacement_task": self.replacement_task,
            "accepted_findings": list(self.accepted_findings),
            "result_summary": self.result_summary,
            "verification_summary": self.verification_summary,
            "source_path": self.source_path,
        }


@dataclass(frozen=True)
class TaskFinalization:
    """Completion values applied to an existing signed task."""

    result_summary: str
    verification_summary: str
    status: TaskStatus
    replacement_task: str | None = None


def _fallback_keywords(objective: str, scope: str) -> tuple[str, ...]:
    words = re.findall(r"[A-Za-z0-9]+", f"{objective} {scope}".lower())
    return tuple(sorted(set(words))[:_MAX_KEYWORDS])


def sign_task(draft: TaskDraft) -> TaskSignature:
    """Validate and normalize a draft without reading or writing task files."""
    task_id = _text(draft.task_id, "task_id")
    kind = draft.kind
    if not isinstance(kind, str) or kind not in _KINDS:
        raise ValueError("kind is invalid")
    objective = _text(draft.objective, "objective")
    scope = _text(draft.scope_summary, "scope_summary")
    module = _text(draft.module, "module")
    assert task_id is not None
    assert objective is not None
    assert scope is not None
    assert module is not None
    origin = _text(draft.origin_task, "origin_task", required=False)
    findings = _items(draft.accepted_findings, "accepted_findings")
    if kind == "standard" and origin is not None:
        raise ValueError("standard tasks must not have origin_task")
    if kind == "corrective" and (origin is None or not findings):
        raise ValueError("corrective tasks require origin_task and accepted_findings")
    if kind == "continuation" and origin is None:
        raise ValueError("continuation tasks require origin_task")
    if kind == "continuation" and findings:
        raise ValueError("continuation tasks must not have corrective findings")
    if kind == "governance" and findings:
        raise ValueError("governance tasks must not have corrective findings")
    keywords = _items(
        draft.keywords,
        "keywords",
        max_count=_MAX_KEYWORDS,
        max_length=_MAX_KEYWORD_LENGTH,
    ) or _fallback_keywords(
        objective, scope
    )
    source = _text(draft.source_path, "source_path", required=False)
    return TaskSignature(
        signature_version=2,
        task_id=task_id,
        kind=kind,
        status="active",
        date=date.today().isoformat(),
        module=module,
        objective=objective,
        scope_summary=scope,
        keywords=keywords,
        origin_task=origin,
        accepted_findings=findings,
        source_path=source,
    )


def finalize_task(
    signature: TaskSignature,
    *,
    result_summary: str,
    verification_summary: str,
    status: TaskStatus,
    replacement_task: str | None = None,
) -> TaskSignature:
    """Apply completion metadata while preserving signed identity and lineage."""
    if status not in _STATUSES:
        raise ValueError("status is invalid")
    result = _text(result_summary, "result_summary")
    verification = _text(verification_summary, "verification_summary")
    replacement = _text(replacement_task, "replacement_task", required=False)
    if status == "deprecated" and replacement is None:
        raise ValueError("deprecated tasks require replacement_task")
    return replace(
        signature,
        result_summary=result,
        verification_summary=verification,
        status=status,
        replacement_task=replacement,
    )


def serialize_header(signature: TaskSignature) -> str:
    """Serialize only the compact normalized metadata as YAML front matter."""
    document = yaml.safe_dump(signature.metadata(), sort_keys=False).rstrip()
    header = "---\n" + document + "\n---\n"
    if len(header.encode("utf-8")) > _MAX_HEADER_BYTES:
        raise ValueError("serialized YAML front matter exceeds 4096 UTF-8 bytes")
    return header


# Descriptive aliases for callers that prefer the contract terminology.
TaskSignatureDraft = TaskDraft
TaskSignatureMetadata = TaskSignature


def validate_task_header_metadata(metadata: object, header: str) -> None:
    """Validate parsed version-2 header values against the signing contract."""
    from collections.abc import Mapping

    if not isinstance(metadata, Mapping):
        raise ValueError("task metadata must be a mapping")
    if len(header.encode("utf-8")) > _MAX_HEADER_BYTES:
        raise ValueError("serialized YAML front matter exceeds 4096 UTF-8 bytes")
    if metadata.get("signature_version") != 2:
        raise ValueError("signature_version is invalid")
    status = metadata.get("status")
    if not isinstance(status, str) or status not in _STATUSES:
        raise ValueError("status is invalid")
    date_value = metadata.get("date")
    if not isinstance(date_value, str):
        raise ValueError("date is invalid")
    try:
        task_date = date.fromisoformat(date_value)
    except ValueError as exc:
        raise ValueError("date is invalid") from exc
    if task_date.isoformat() != date_value:
        raise ValueError("date is not normalized")

    signed = sign_task(
        TaskDraft(
            task_id=cast(str, metadata.get("task_id")),
            kind=cast(TaskKind, metadata.get("kind")),
            objective=cast(str, metadata.get("objective")),
            scope_summary=cast(str, metadata.get("scope_summary")),
            module=cast(str, metadata.get("module")),
            origin_task=metadata.get("origin_task"),
            accepted_findings=metadata.get("accepted_findings"),
            keywords=metadata.get("keywords"),
            source_path=metadata.get("source_path"),
        )
    )
    canonical = signed.metadata()
    for name in (
        "task_id", "kind", "module", "objective", "scope_summary", "keywords",
        "origin_task", "accepted_findings", "source_path",
    ):
        if canonical[name] != metadata.get(name):
            raise ValueError(f"{name} is not normalized")
    for name in ("replacement_task", "result_summary", "verification_summary"):
        if _text(metadata.get(name), name, required=False) != metadata.get(name):
            raise ValueError(f"{name} is not normalized")
    result_summary = metadata.get("result_summary")
    verification_summary = metadata.get("verification_summary")
    if bool(result_summary) != bool(verification_summary):
        raise ValueError("completion summaries must be supplied together")
    if status == "deprecated" and not metadata.get("replacement_task"):
        raise ValueError("deprecated tasks require replacement_task")
