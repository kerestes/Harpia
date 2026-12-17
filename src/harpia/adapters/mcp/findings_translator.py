"""Findings translation and validation for the MCP adapter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from harpia.engine.requests import ReviewFinding, ReviewFindingsRequest
from harpia.tasks.review_report import LEVELS

from .contracts import ReviewFindingsInput


def _finding_alias(
    raw: dict[str, object], names: tuple[str, ...], label: str
) -> object:
    present = [(name, raw[name]) for name in names if name in raw]
    if not present:
        return None
    first = present[0][1]
    if any(value != first for _, value in present[1:]):
        raise ValueError(f"finding {label} aliases conflict")
    return first


def _reference_values(value: object, label: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        return (value,)
    if isinstance(value, (list, tuple)) and all(
        isinstance(item, str) for item in value
    ):
        return tuple(value)
    raise ValueError(f"finding {label} are invalid")


def _field_value(value: object) -> str:
    if isinstance(value, str):
        return value
    try:
        return json.dumps(
            value, ensure_ascii=False, separators=(",", ":"), sort_keys=True
        )
    except (TypeError, ValueError):
        raise ValueError("finding fields are not JSON-compatible") from None


def _safe_finding_id(raw: object, names: tuple[str, ...]) -> str | None:
    if not isinstance(raw, dict):
        return None
    for name in names:
        value = raw.get(name)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _malformed_finding(raw: object, position: int) -> ReviewFinding:
    """Create a sanitized per-position finding that cannot reach the model."""
    identifier_names = ("finding_id", "id", "identifier", "findingId")
    return ReviewFinding(
        finding_id=_safe_finding_id(raw, identifier_names),
        source="",
        content="",
        position=position,
        validation_diagnostics=("finding_malformed",),
    )


class ParticipantFindingValidationError(ValueError):
    """Sanitized participant rejection naming only position and field."""

    def __init__(
        self,
        message: str,
        *,
        position: int | None = None,
        field: str | None = None,
    ) -> None:
        super().__init__(message)
        self.position = position
        self.field = field


def _participant_error(
    position: int, field: str
) -> ParticipantFindingValidationError:
    return ParticipantFindingValidationError(
        f"Invalid participant finding at position {position}: "
        f"field '{field}' is invalid",
        position=position,
        field=field,
    )


def _participant_text(
    raw: dict[str, object], position: int, field: str
) -> str:
    value = raw.get(field)
    if not isinstance(value, str) or not value.strip():
        raise _participant_error(position, field)
    return value.strip()


def _participant_references(
    raw: dict[str, object], position: int
) -> tuple[str, ...]:
    value = raw.get("references")
    if isinstance(value, str):
        values: tuple[object, ...] = (value,)
    elif isinstance(value, (list, tuple)):
        values = tuple(value)
    else:
        raise _participant_error(position, "references")
    if not values or any(
        not isinstance(item, str) or not item.strip() for item in values
    ):
        raise _participant_error(position, "references")
    return tuple(
        dict.fromkeys(item.strip() for item in values if isinstance(item, str))
    )


def _translate_participant_findings(
    findings: list[object],
) -> tuple[ReviewFinding, ...]:
    """Strictly translate one complete participant batch, or reject it all."""

    if not findings:
        raise ParticipantFindingValidationError(
            "Invalid participant submission: field 'findings' must not be empty",
            field="findings",
        )
    consumed = {
        "id",
        "finding_id",
        "level",
        "summary",
        "cause",
        "impact",
        "evidence",
        "references",
        "violated_criterion",
        "detail",
        "potential_solution",
    }
    seen_ids: set[str] = set()
    translated: list[ReviewFinding] = []
    for position, raw in enumerate(findings):
        if not isinstance(raw, dict):
            raise _participant_error(position, "record")
        if any(not isinstance(key, str) for key in raw):
            raise _participant_error(position, "record")
        id_values = [raw[name] for name in ("id", "finding_id") if name in raw]
        if (
            not id_values
            or any(value != id_values[0] for value in id_values[1:])
            or not isinstance(id_values[0], str)
            or not id_values[0].strip()
        ):
            raise _participant_error(position, "id")
        finding_id = id_values[0].strip()
        if finding_id in seen_ids:
            raise _participant_error(position, "id")
        seen_ids.add(finding_id)
        level_raw = raw.get("level")
        level = level_raw.strip() if isinstance(level_raw, str) else ""
        if level not in LEVELS:
            raise _participant_error(position, "level")
        summary = _participant_text(raw, position, "summary")
        cause = _participant_text(raw, position, "cause")
        impact = _participant_text(raw, position, "impact")
        evidence = _participant_text(raw, position, "evidence")
        references = _participant_references(raw, position)
        violated = _participant_text(raw, position, "violated_criterion")
        detail = _participant_text(raw, position, "detail")
        solution = _participant_text(raw, position, "potential_solution")
        fields: list[tuple[str, str]] = [
            ("level", level),
            ("summary", summary),
            ("cause", cause),
            ("impact", impact),
            ("evidence", evidence),
            ("violated_criterion", violated),
            ("detail", detail),
            ("potential_solution", solution),
        ]
        for key, value in raw.items():
            if key in consumed:
                continue
            if len(key) > 64:
                raise _participant_error(position, "record")
            try:
                fields.append((key, _field_value(value)))
            except ValueError:
                raise _participant_error(position, key) from None
        translated.append(
            ReviewFinding(
                finding_id=finding_id,
                source=references[0],
                content=detail,
                references=references,
                fields=tuple(fields),
                position=position,
            )
        )
    return tuple(translated)


def to_review_findings_request(arguments: ReviewFindingsInput) -> ReviewFindingsRequest:
    """Translate findings; participant mode is strict and all-or-nothing."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.findings, list):
        raise ValueError("findings must be an array")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    if arguments.participant_id is not None:
        if (
            not isinstance(arguments.participant_id, str)
            or not arguments.participant_id.strip()
        ):
            raise ParticipantFindingValidationError(
                "Invalid participant submission: field 'participant_id' is invalid",
                field="participant_id",
            )
        return ReviewFindingsRequest(
            directory,
            _translate_participant_findings(arguments.findings),
            participant_id=arguments.participant_id.strip(),
        )

    identifier_names = ("finding_id", "id", "identifier", "findingId")
    content_names = ("content", "finding", "claim", "description", "message")
    reference_names = ("references", "content_references", "refs")
    consumed = set(identifier_names + content_names + reference_names + ("source",))
    translated: list[ReviewFinding] = []
    for position, raw in enumerate(arguments.findings):
        try:
            if not isinstance(raw, dict):
                raise ValueError("finding records must be objects")
            if any(not isinstance(key, str) for key in raw):
                raise ValueError("finding field names are invalid")
            identifier = _finding_alias(raw, identifier_names, "ID")
            content = _finding_alias(raw, content_names, "content")
            if identifier is not None and (
                not isinstance(identifier, str) or not identifier.strip()
            ):
                raise ValueError("finding ID is invalid")
            if not isinstance(content, str) or not content.strip():
                raise ValueError("finding content is invalid")
            source = raw.get("source", "")
            if source is not None and not isinstance(source, str):
                source_value = ""
            else:
                source_value = source or ""

            references: list[str] = []
            for name in reference_names:
                for reference in _reference_values(raw.get(name), name):
                    if reference not in references:
                        references.append(reference)
            if not references and source_value.strip():
                references.append(source_value)

            fields: list[tuple[str, str]] = []
            for key, value in raw.items():
                if key in consumed:
                    continue
                fields.append((key, _field_value(value)))
            if "source" in raw and not isinstance(raw["source"], (str, type(None))):
                fields.append(("source", _field_value(raw["source"])))
            translated.append(
                ReviewFinding(
                    finding_id=(
                        identifier.strip() if isinstance(identifier, str) else None
                    ),
                    source=source_value,
                    content=content,
                    references=tuple(references),
                    fields=tuple(fields),
                    position=position,
                )
            )
        except (TypeError, ValueError):
            translated.append(_malformed_finding(raw, position))
    return ReviewFindingsRequest(directory, tuple(translated))


def review_findings_payload(result: object) -> dict[str, Any]:
    """Present advisory results or a compact participant receipt."""
    from harpia.engine.use_cases.review_findings import ReviewFindingsResult

    if not isinstance(result, ReviewFindingsResult):
        raise ValueError("unexpected finding-review result")
    if result.participant_id is not None:
        return {
            "mode": "participant",
            "status": result.status,
            "participant_id": result.participant_id,
            "task_id": result.task_id,
            "family_id": result.family_id,
            "instance_id": result.instance_id,
            "resolved_root": (
                str(result.resolved_root) if result.resolved_root is not None else None
            ),
            "report_path": (
                str(result.report_path) if result.report_path is not None else None
            ),
            "submission_sha256": result.submission_sha256,
            "outcome": result.outcome,
            "finding_count": (
                result.finding_count
                if result.finding_count is not None
                else len(result.findings)
            ),
            "automatic_correction": False,
            "automatic_promotion": False,
        }
    return {
        "mode": "advisory",
        "status": result.status,
        "finding_results": [
            {
                "finding_id": item.finding_id,
                "position": item.position,
                "original_content": item.original_content,
                "content_references": list(item.content_references),
                "status": item.status,
                "alerts": [
                    {
                        "type": alert.type,
                        "dimension": alert.dimension,
                        "requested_check": alert.requested_check,
                    }
                    for alert in item.alerts
                ],
                "dimensions": {
                    name: {
                        "choice": dimension.choice,
                        "probabilities": dict(dimension.probabilities),
                        "dominant_probability": dimension.dominant_probability,
                        "margin": dimension.margin,
                    }
                    for name, dimension in item.dimensions.items()
                },
                "diagnostics": list(item.diagnostics),
                "automatic_correction": False,
                "automatic_promotion": False,
                "model": item.model,
                "latency_ms": item.latency_ms,
                "token_usage": item.token_usage,
                "timings": item.timings,
            }
            for item in result.findings
        ],
        "original_findings_preserved": result.original_findings_preserved,
        "automatic_correction": False,
        "automatic_promotion": False,
    }
