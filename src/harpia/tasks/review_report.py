"""Deterministic Markdown participant reports for review findings.

A participant report is the only file Harpia writes for a declared reviewer
or gate submission.  It carries YAML front matter (server-derived identity
plus level-ordered summaries with compact System One metadata) followed by
the complete detailed body.  This module owns rendering, front-matter
parsing, canonical hashing, and safe path derivation only; it never analyzes
findings and never decides dispositions beyond the closed System One triage
projection defined by the approved task decisions.
"""

from __future__ import annotations

import hashlib
import json
import re
import stat
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

FindingLevel = str

LEVELS: tuple[str, ...] = ("Critical", "High", "Medium", "Low", "Informational")
_LEVEL_RANK: dict[str, int] = {
    level: len(LEVELS) - index for index, level in enumerate(LEVELS)
}

_SYSTEM_ONE_STATUSES: frozenset[str] = frozenset(
    {"no_suspicion_detected", "alert_detected", "human_review_required"}
)
_INFORMATIONAL_DIAGNOSTICS: frozenset[str] = frozenset(
    {"context_budget_exceeded", "finding_budget_exceeded"}
)
_DISPOSITION_BY_STATUS: dict[str, str] = {
    "no_suspicion_detected": "consistent",
    "alert_detected": "flagged",
    "human_review_required": "human_review_required",
}
_TRIAGE_BY_ALERT: dict[str, str] = {
    "OVERENGINEERING_CANDIDATE": "possibly_excessive",
    "DEFENSIVE_ONLY_CANDIDATE": "possibly_excessive",
    "SOLUTION_SCOPE_EXPANSION": "possibly_excessive",
    "EVIDENCE_INCONSISTENCY": "needs_attention",
    "SCOPE_CLAIM_INCONSISTENCY": "needs_attention",
    "REACHABILITY_CONFLICT": "needs_attention",
    "CRITERION_MISMATCH": "needs_attention",
}
_TRIAGE_TAGS: frozenset[str] = frozenset({"possibly_excessive", "needs_attention"})

_SAFE_COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_SHA256_SHAPE = re.compile(r"[0-9a-f]{64}\Z")


class ReportValidationError(ValueError):
    """A stored report or derived report path cannot be trusted."""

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


def level_rank(level: str) -> int:
    """Return descending severity rank (Critical highest)."""

    return _LEVEL_RANK.get(level, 0)


def derive_triage(alert_types: Sequence[str]) -> tuple[str, ...]:
    """Derive triage tags only from alert types, in first-appearance order."""

    tags: list[str] = []
    for alert_type in alert_types:
        tag = _TRIAGE_BY_ALERT.get(alert_type)
        if tag is not None and tag not in tags:
            tags.append(tag)
    return tuple(tags)


@dataclass(frozen=True)
class SystemOneReviewSummary:
    """Compact System One projection stored in report front matter."""

    status: str
    disposition: str
    triage: tuple[str, ...]
    alerts: tuple[str, ...]
    diagnostics: tuple[str, ...]

    def as_mapping(self) -> dict[str, object]:
        return {
            "status": self.status,
            "disposition": self.disposition,
            "triage": list(self.triage),
            "alerts": list(self.alerts),
            "diagnostics": list(self.diagnostics),
        }


def compact_system_one_review(
    status: str,
    alert_types: Sequence[str],
    diagnostics: Sequence[str],
) -> SystemOneReviewSummary:
    """Map a raw System One outcome to its closed compact projection."""

    disposition = _DISPOSITION_BY_STATUS.get(status, "human_review_required")
    effective_status = (
        status if status in _SYSTEM_ONE_STATUSES else "human_review_required"
    )
    return SystemOneReviewSummary(
        status=effective_status,
        disposition=disposition,
        triage=derive_triage(alert_types),
        alerts=tuple(alert_types),
        diagnostics=tuple(diagnostics),
    )


@dataclass(frozen=True)
class ParticipantFindingData:
    """One normalized participant finding from the submitted payload."""

    finding_id: str
    level: str
    summary: str
    cause: str
    impact: str
    evidence: str
    references: tuple[str, ...]
    violated_criterion: str
    detail: str
    potential_solution: str
    position: int
    extra_fields: tuple[tuple[str, str], ...] = ()

    def canonical_mapping(self) -> dict[str, object]:
        return {
            "id": self.finding_id,
            "level": self.level,
            "summary": self.summary,
            "cause": self.cause,
            "impact": self.impact,
            "evidence": self.evidence,
            "references": list(self.references),
            "violated_criterion": self.violated_criterion,
            "detail": self.detail,
            "potential_solution": self.potential_solution,
            "position": self.position,
            "extra": dict(self.extra_fields),
        }


def sort_for_report(
    findings: Sequence[ParticipantFindingData],
) -> tuple[ParticipantFindingData, ...]:
    """Order entries by level descending, tie-broken by original position."""

    return tuple(
        sorted(findings, key=lambda item: (-level_rank(item.level), item.position))
    )


def sort_summaries_for_report(
    findings: Sequence[ParsedFindingSummary],
) -> tuple[ParsedFindingSummary, ...]:
    """Order parsed summaries by level descending, tie-broken by position."""

    return tuple(
        sorted(findings, key=lambda item: (-level_rank(item.level), item.position))
    )


def canonical_submission_sha256(
    *,
    family_id: str,
    instance_id: str,
    task_id: str,
    participant_id: str,
    findings: Sequence[ParticipantFindingData],
) -> str:
    """Hash the canonical normalized submission bound to resolved identity."""

    ordered = sorted(findings, key=lambda item: item.position)
    payload: dict[str, object] = {
        "family_id": family_id,
        "instance_id": instance_id,
        "task_id": task_id,
        "participant_id": participant_id,
        "findings": [finding.canonical_mapping() for finding in ordered],
    }
    canonical = json.dumps(
        payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _safe_component(value: object, *, field: str) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or len(value) > 128
        or ".." in value
        or value.endswith(".")
        or _SAFE_COMPONENT.fullmatch(value) is None
    ):
        raise ReportValidationError(
            f"Invalid report path component: field '{field}' is invalid",
            field=field,
        )
    return value


def findings_directory(root: Path, task_id: str) -> Path:
    """Derive the per-task findings directory under the resolved root."""

    safe_task = _safe_component(task_id, field="task_id")
    return root / ".harpia" / "tasks" / "findings" / safe_task


def report_path(root: Path, task_id: str, participant_id: str) -> Path:
    """Derive the single report path for one declared participant."""

    safe_participant = _safe_component(participant_id, field="participant_id")
    return findings_directory(root, task_id) / f"{safe_participant}.md"


def validate_findings_chain(root: Path, task_id: str) -> Path:
    """Refuse symlinked or non-directory components above the report file."""

    directory = findings_directory(root, task_id)
    current = root
    for part in (".harpia", "tasks", "findings", directory.name):
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return directory
        except OSError as exc:
            raise ReportValidationError(
                "Report directory chain is unsafe"
            ) from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise ReportValidationError("Report directory chain is unsafe")
    return directory


def existing_report_exists(path: Path) -> bool:
    """Return whether a regular report file is present; refuse unsafe targets."""

    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise ReportValidationError("Report target is unsafe") from exc
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
        raise ReportValidationError("Report target is unsafe")
    return True


@dataclass(frozen=True)
class ReportEntry:
    """One finding plus its full System One evidence for the report body."""

    finding: ParticipantFindingData
    system_one_review: SystemOneReviewSummary
    alert_details: tuple[dict[str, str], ...] = ()
    dimensions: tuple[tuple[str, dict[str, object]], ...] = ()
    model: str | None = None
    latency_ms: float | None = None
    token_usage: dict[str, int] | None = None
    timings: dict[str, int | float] | None = None


@dataclass(frozen=True)
class ParsedFindingSummary:
    """Front-matter summary entry parsed from a stored report."""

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
class ParsedReport:
    """Front matter of one stored participant report."""

    participant_id: str
    task_id: str
    family_id: str
    instance_id: str
    submission_sha256: str
    findings: tuple[ParsedFindingSummary, ...]

    def aggregate_status(self) -> str:
        statuses = [entry.system_one_review.status for entry in self.findings]
        if "alert_detected" in statuses:
            return "alert_detected"
        if "human_review_required" in statuses:
            return "human_review_required"
        return "no_suspicion_detected"


_STRUCTURAL_START = re.compile(r"^(\s*)([#\-*+>`~=]|\d+[.)][ \t])")


def _single_line(value: object) -> str:
    """Collapse all whitespace so a value fits on one rendered line."""

    return " ".join(str(value).split())


def _escaped_continuation(line: str) -> str:
    """Escape a leading Markdown structural marker in a continuation line."""

    match = _STRUCTURAL_START.match(line)
    if match is None:
        return line
    index = len(match.group(1))
    return line[:index] + "\\" + line[index:]


def _field_lines(label: str, value: object) -> list[str]:
    """Render one field bullet with continuation lines indented under it.

    Continuation lines are indented by the bullet content offset and any
    leading structural marker is escaped, so participant text can neither
    detach from its field nor create headings/list structure outside the
    intended report hierarchy.
    """

    parts = str(value).splitlines() or [""]
    rendered = [f"- {label}: {parts[0]}"]
    for continuation in parts[1:]:
        if continuation:
            rendered.append("  " + _escaped_continuation(continuation))
        else:
            rendered.append("")
    return rendered


def _nested_lines(text: object, *, indent: str) -> list[str]:
    """Render a nested bullet whose continuation lines stay under it."""

    parts = str(text).splitlines() or [""]
    rendered = [f"{indent}- {parts[0]}"]
    for continuation in parts[1:]:
        if continuation:
            rendered.append(f"{indent}  " + _escaped_continuation(continuation))
        else:
            rendered.append("")
    return rendered


def _readable_mapping(values: Mapping[str, object] | None) -> str:
    if not values:
        return "none"
    return "; ".join(f"{key}: {values[key]}" for key in sorted(values))


def render_report(
    *,
    participant_id: str,
    task_id: str,
    family_id: str,
    instance_id: str,
    submission_sha256: str,
    entries: Sequence[ReportEntry],
) -> str:
    """Render front matter plus the complete detailed body deterministically."""

    front: dict[str, object] = {
        "participant_id": participant_id,
        "task_id": task_id,
        "family_id": family_id,
        "instance_id": instance_id,
        "submission_sha256": submission_sha256,
        "findings": [
            {
                "id": entry.finding.finding_id,
                "level": entry.finding.level,
                "position": entry.finding.position,
                "summary": entry.finding.summary,
                "cause": entry.finding.cause,
                "impact": entry.finding.impact,
                "potential_solution": entry.finding.potential_solution,
                "references": list(entry.finding.references),
                "system_one_review": entry.system_one_review.as_mapping(),
            }
            for entry in entries
        ],
    }
    header = yaml.safe_dump(
        front,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
        width=1_000_000,
    )
    lines: list[str] = [
        "# Participant review findings",
        "",
        f"- Participant (declared): {participant_id}",
        f"- Task: {task_id}",
        f"- Family: {family_id}",
        f"- Instance: {instance_id}",
        f"- Submission SHA-256: {submission_sha256}",
        "",
    ]
    for entry in entries:
        finding = entry.finding
        lines.extend(
            [
                f"## Finding {finding.level} — {_single_line(finding.finding_id)}",
                "",
                f"- Level: {finding.level}",
                f"- Position: {finding.position}",
            ]
        )
        lines.extend(_field_lines("Summary", finding.summary))
        lines.extend(_field_lines("Cause", finding.cause))
        lines.extend(_field_lines("Impact", finding.impact))
        lines.extend(_field_lines("Evidence", finding.evidence))
        lines.append("- References:")
        for reference in finding.references:
            lines.extend(_nested_lines(reference, indent="  "))
        lines.extend(_field_lines("Violated criterion", finding.violated_criterion))
        lines.extend(_field_lines("Detail", finding.detail))
        lines.extend(_field_lines("Potential solution", finding.potential_solution))
        for key, value in finding.extra_fields:
            lines.extend(_field_lines(_single_line(key), value))
        review = entry.system_one_review
        lines.extend(
            [
                "",
                "### System One evidence",
                "",
                f"- Status: {review.status}",
                f"- Disposition: {review.disposition}",
                "- Triage: "
                + (", ".join(review.triage) if review.triage else "none"),
                "- Alerts:",
            ]
        )
        if entry.alert_details:
            for alert in entry.alert_details:
                alert_text = (
                    f"{alert.get('type', '')} ({alert.get('dimension', '')}): "
                    f"{alert.get('requested_check', '')}"
                )
                lines.extend(_nested_lines(alert_text, indent="  "))
        else:
            lines.append("  - none")
        lines.append(
            "- Diagnostics: "
            + (", ".join(review.diagnostics) if review.diagnostics else "none")
        )
        model_text = (
            _single_line(entry.model) if entry.model is not None else "none"
        )
        lines.append(f"- Model: {model_text}")
        lines.append(
            "- Latency ms: "
            + (str(entry.latency_ms) if entry.latency_ms is not None else "none")
        )
        lines.append(f"- Token usage: {_readable_mapping(entry.token_usage)}")
        lines.append(f"- Timings: {_readable_mapping(entry.timings)}")
        lines.append("- Dimensions:")
        if entry.dimensions:
            for name, dimension in entry.dimensions:
                raw_probabilities = dimension.get("probabilities")
                probabilities: dict[str, object] = (
                    dict(raw_probabilities)
                    if isinstance(raw_probabilities, dict)
                    else {}
                )
                probability_text = ", ".join(
                    f"{key}={probabilities[key]}" for key in sorted(probabilities)
                )
                dominant = dimension.get("dominant_probability", "")
                lines.append(
                    f"  - {name}: choice={dimension.get('choice', '')}; "
                    f"dominant_probability={dominant}; "
                    f"margin={dimension.get('margin', '')}; "
                    f"probabilities: {probability_text or 'none'}"
                )
        else:
            lines.append("  - none")
        lines.append("")
    return "---\n" + header + "---\n" + "\n".join(lines)


def _invalid(message: str) -> ReportValidationError:
    return ReportValidationError(message)


def _require_string(value: object, *, field: str) -> str:
    if (
        not isinstance(value, str)
        or not value.strip()
        or value != value.strip()
    ):
        raise _invalid(f"Stored report front matter field '{field}' is invalid")
    return value


def _require_string_list(value: object, *, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) for item in value
    ):
        raise _invalid(f"Stored report front matter field '{field}' is invalid")
    return tuple(value)


def _parse_system_one_review(value: object) -> SystemOneReviewSummary:
    if not isinstance(value, dict) or set(value) != {
        "status",
        "disposition",
        "triage",
        "alerts",
        "diagnostics",
    }:
        raise _invalid("Stored report system_one_review is invalid")
    status = value["status"]
    if not isinstance(status, str) or status not in _SYSTEM_ONE_STATUSES:
        raise _invalid("Stored report system_one_review status is invalid")
    disposition = value["disposition"]
    if disposition != _DISPOSITION_BY_STATUS[status]:
        raise _invalid("Stored report system_one_review disposition is invalid")
    triage = _require_string_list(value["triage"], field="system_one_review.triage")
    if any(tag not in _TRIAGE_TAGS for tag in triage) or (
        len(set(triage)) != len(triage)
    ):
        raise _invalid("Stored report system_one_review triage is invalid")
    alerts = _require_string_list(value["alerts"], field="system_one_review.alerts")
    # Closed mapped alert vocabulary only, without duplicates: generated
    # reports carry at most one alert per mapped dimension.
    if any(alert not in _TRIAGE_BY_ALERT for alert in alerts) or (
        len(set(alerts)) != len(alerts)
    ):
        raise _invalid("Stored report system_one_review alerts are invalid")
    diagnostics = _require_string_list(
        value["diagnostics"], field="system_one_review.diagnostics"
    )
    if any(
        not diagnostic.strip() or diagnostic != diagnostic.strip()
        for diagnostic in diagnostics
    ):
        raise _invalid("Stored report system_one_review diagnostics are invalid")
    if derive_triage(alerts) != triage:
        raise _invalid("Stored report system_one_review triage is invalid")
    # Status/alert/diagnostic coherence of generated reports: a confident
    # result has no diagnostics, an alert result has alerts, and a
    # no-suspicion result has neither. Human-review results may carry
    # alerts from confident dimensions alongside diagnostics (or neither,
    # when the result is merely ambiguous).
    if status == "no_suspicion_detected" and (alerts or diagnostics):
        raise _invalid("Stored report system_one_review status is incoherent")
    if status == "alert_detected" and not alerts:
        raise _invalid("Stored report system_one_review status is incoherent")
    if status == "alert_detected" and any(
        diagnostic not in _INFORMATIONAL_DIAGNOSTICS for diagnostic in diagnostics
    ):
        raise _invalid("Stored report system_one_review diagnostics are incoherent")
    return SystemOneReviewSummary(status, str(disposition), triage, alerts, diagnostics)


def parse_report_front_matter(path: Path) -> ParsedReport:
    """Read only the YAML front matter of a stored report; never parse its body."""

    try:
        mode = path.lstat().st_mode
    except OSError as exc:
        raise _invalid("Stored participant report is unavailable") from exc
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
        raise _invalid("Stored participant report is unsafe")
    # Read only front-matter bytes until the closing delimiter and decode
    # only those collected bytes, so an invalid-UTF-8 body cannot block
    # resume (its bytes are never decoded).
    collected: list[bytes] = []
    try:
        with path.open("rb") as stream:
            first = stream.readline()
            if first.removeprefix(b"\xef\xbb\xbf").rstrip(b"\r\n") != b"---":
                raise _invalid("Stored participant report front matter is invalid")
            closed = False
            for line in stream:
                if line.rstrip(b"\r\n") == b"---":
                    closed = True
                    break
                collected.append(line)
            if not closed:
                raise _invalid("Stored participant report front matter is invalid")
    except ReportValidationError:
        raise
    except (OSError, UnicodeError, ValueError) as exc:
        raise _invalid("Stored participant report front matter is invalid") from exc
    try:
        front_matter_text = b"".join(collected).decode("utf-8")
    except UnicodeError as exc:
        raise _invalid("Stored participant report front matter is invalid") from exc
    try:
        metadata: Any = yaml.safe_load(front_matter_text)
    except (yaml.YAMLError, ValueError, RecursionError) as exc:
        raise _invalid("Stored participant report front matter is invalid") from exc
    if not isinstance(metadata, dict) or set(metadata) != {
        "participant_id",
        "task_id",
        "family_id",
        "instance_id",
        "submission_sha256",
        "findings",
    }:
        raise _invalid("Stored participant report front matter is invalid")
    submission_sha = _require_string(
        metadata["submission_sha256"], field="submission_sha256"
    )
    if _SHA256_SHAPE.fullmatch(submission_sha) is None:
        raise _invalid("Stored participant report submission hash is invalid")
    raw_findings = metadata["findings"]
    if not isinstance(raw_findings, list) or not raw_findings:
        raise _invalid("Stored participant report findings are invalid")
    parsed: list[ParsedFindingSummary] = []
    seen_ids: set[str] = set()
    seen_positions: set[int] = set()
    for raw in raw_findings:
        if not isinstance(raw, dict) or set(raw) != {
            "id",
            "level",
            "position",
            "summary",
            "cause",
            "impact",
            "potential_solution",
            "references",
            "system_one_review",
        }:
            raise _invalid("Stored participant report finding is invalid")
        finding_id = _require_string(raw["id"], field="id")
        if finding_id in seen_ids:
            raise _invalid("Stored participant report finding ids are duplicated")
        seen_ids.add(finding_id)
        level = raw["level"]
        if not isinstance(level, str) or level not in LEVELS:
            raise _invalid("Stored participant report finding level is invalid")
        position = raw["position"]
        if not isinstance(position, int) or isinstance(position, bool) or position < 0:
            raise _invalid("Stored participant report finding position is invalid")
        if position in seen_positions:
            raise _invalid("Stored participant report finding positions are duplicated")
        seen_positions.add(position)
        references = _require_string_list(raw["references"], field="references")
        if (
            not references
            or any(
                not reference.strip() or reference != reference.strip()
                for reference in references
            )
            or len(set(references)) != len(references)
        ):
            raise _invalid("Stored participant report finding references are invalid")
        parsed.append(
            ParsedFindingSummary(
                finding_id=finding_id,
                level=level,
                position=position,
                summary=_require_string(raw["summary"], field="summary"),
                cause=_require_string(raw["cause"], field="cause"),
                impact=_require_string(raw["impact"], field="impact"),
                potential_solution=_require_string(
                    raw["potential_solution"], field="potential_solution"
                ),
                references=references,
                system_one_review=_parse_system_one_review(raw["system_one_review"]),
            )
        )
    return ParsedReport(
        participant_id=_require_string(
            metadata["participant_id"], field="participant_id"
        ),
        task_id=_require_string(metadata["task_id"], field="task_id"),
        family_id=_require_string(metadata["family_id"], field="family_id"),
        instance_id=_require_string(metadata["instance_id"], field="instance_id"),
        submission_sha256=submission_sha,
        findings=tuple(parsed),
    )
