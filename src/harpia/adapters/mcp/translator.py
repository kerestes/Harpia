"""Translation and presentation helpers for the MCP adapter."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, cast

from harpia.engine.requests import (
    COMPATIBILITY_CATEGORIES,
    BindSkillsRequest,
    CheckStackCompatibilityRequest,
    CreateWorktreeRequest,
    DecideStackRequest,
    ImplementStackRequest,
    ListSkillsRequest,
    LoadSkillRequest,
    PromoteTaskRequest,
    ResolveReviewerModelsRequest,
    ResumeFindingsRequest,
    ReviewFinding,
    ReviewFindingsRequest,
    SearchPastTasksRequest,
    SearchSkillsRequest,
    SelectGatesRequest,
    SignTaskRequest,
)
from harpia.engine.use_cases.bind_skills import BindSkillsResult
from harpia.engine.use_cases.check_stack_compatibility import (
    CheckStackCompatibilityResult,
)
from harpia.engine.use_cases.decide_stack import DecideStackResult
from harpia.engine.use_cases.implement_stack import ImplementStackResult
from harpia.engine.use_cases.list_skills import ListSkillsResult
from harpia.engine.use_cases.list_stack_catalog import ListStackCatalogResult
from harpia.skills.models import RENDERING_MODES, ApprovedStackPlan, RenderingMode
from harpia.tasks.review_report import LEVELS

from .contracts import (
    BindSkillsInput,
    CheckStackCompatibilityInput,
    CreateWorktreeInput,
    DecideStackInput,
    ImplementStackInput,
    ListSkillsInput,
    LoadSkillInput,
    PromoteTaskInput,
    ResolveReviewerModelsInput,
    ResumeFindingsInput,
    ReviewFindingsInput,
    SearchPastTasksInput,
    SearchSkillsInput,
    SelectGatesInput,
    SignTaskInput,
)


def to_request(arguments: DecideStackInput) -> DecideStackRequest:
    """Translate MCP arguments into the shared engine request."""

    if not isinstance(arguments.description, str) or not arguments.description.strip():
        raise ValueError("description must not be blank")
    return DecideStackRequest(description=arguments.description)


def to_check_stack_compatibility_request(
    arguments: CheckStackCompatibilityInput,
) -> CheckStackCompatibilityRequest:
    """Translate MCP support lookup arguments into the shared request."""

    if (
        not isinstance(arguments.category, str)
        or arguments.category not in COMPATIBILITY_CATEGORIES
    ):
        raise ValueError("category is invalid")
    if not isinstance(arguments.name, str) or not arguments.name.strip():
        raise ValueError("name must not be blank")
    return CheckStackCompatibilityRequest(
        category=arguments.category,
        name=arguments.name,
    )


def _jsonable(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: _jsonable(getattr(value, field.name)) for field in fields(value)
        }
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    return value


def result_payload(result: DecideStackResult) -> dict[str, Any]:
    """Present the typed engine result as protocol-safe structured data."""

    return {
        "backend_languages": _jsonable(result.backend_languages),
        "backend_frameworks": _jsonable(result.backend_frameworks),
        "frontend_modes": _jsonable(result.frontend_modes),
        "frontend_technologies": _jsonable(result.frontend_technologies),
        "primary_databases": _jsonable(result.primary_databases),
        "auxiliary_stores": _jsonable(result.auxiliary_stores),
        "evidence": _jsonable(result.evidence),
        "missing_information": list(result.missing_information),
        "next_questions": list(result.next_questions),
    }


def compatibility_result_payload(
    result: CheckStackCompatibilityResult,
) -> dict[str, Any]:
    """Present a support lookup result as protocol-safe structured data."""

    return {
        "category": result.category,
        "name": result.name,
        "supported": result.supported,
        "canonical_id": result.canonical_id,
        "reason": result.reason,
        "available_ids": list(getattr(result, "available_ids", ())),
    }


def to_implement_stack_request(arguments: ImplementStackInput) -> ImplementStackRequest:
    """Translate explicit MCP selections to the shared typed request."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    raw_rendering_mode = arguments.frontend_rendering_mode
    if raw_rendering_mode is not None and raw_rendering_mode not in RENDERING_MODES:
        raise ValueError("frontend_rendering_mode is invalid")
    rendering_mode: RenderingMode | None = raw_rendering_mode
    plan = ApprovedStackPlan(
        backend_language=arguments.backend_language,
        runtime=arguments.runtime,
        framework=arguments.framework,
        frontend_rendering_mode=rendering_mode,
        frontend_technology=arguments.frontend_technology,
        primary_database=arguments.primary_database,
        auxiliary_store=arguments.auxiliary_store,
    )
    return ImplementStackRequest(project_root=directory, plan=plan)


def implement_stack_payload(result: ImplementStackResult) -> dict[str, Any]:
    """Return a JSON-safe summary without exposing internal objects."""
    resolved_root = getattr(result, "resolved_root", None)
    return {
        "agents": list(result.agent_ids),
        "skills": list(result.skill_ids),
        "created_files": [str(path) for path in result.created_files],
        "preserved_files": [str(path) for path in result.preserved_files],
        "family_id": getattr(result, "family_id", None),
        "instance_id": getattr(result, "instance_id", None),
        "resolved_root": str(resolved_root) if resolved_root is not None else None,
        "coordination": getattr(result, "coordination", None),
        "coordination_diagnostic": getattr(result, "coordination_diagnostic", None),
    }


def to_sign_task_request(arguments: SignTaskInput) -> SignTaskRequest:
    """Translate MCP task metadata into the shared controlled-creation request."""
    from harpia.engine.requests import SignTaskRequest
    from harpia.tasks.signing import TaskDraft

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.overwrite, bool):
        raise ValueError("overwrite must be a boolean")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return SignTaskRequest(
        directory=directory,
        draft=TaskDraft(
            task_id=arguments.task_id,
            kind=arguments.kind,  # type: ignore[arg-type]
            objective=arguments.objective,
            scope_summary=arguments.scope_summary,
            module=arguments.module,
            origin_task=arguments.origin_task,
            accepted_findings=arguments.accepted_findings,
            keywords=arguments.keywords,
            source_path=arguments.source_path,
        ),
        overwrite=arguments.overwrite,
    )


def task_signature_payload(result: object) -> dict[str, Any]:
    """Present the controlled task-creation receipt."""
    from harpia.engine.use_cases.sign_task import SignTaskResult

    if not isinstance(result, SignTaskResult):
        raise ValueError("unexpected task-signature result")
    return {
        "task_id": result.task_id,
        "header": result.header,
        "path": str(result.path),
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "outcome": result.outcome,
        "header_sha256": result.header_sha256,
        "coordination": result.coordination,
        "coordination_diagnostic": result.coordination_diagnostic,
        "previous_task_id": result.previous_task_id,
        "previous_header_sha256": result.previous_header_sha256,
        "archived_path": (
            str(result.archived_path) if result.archived_path is not None else None
        ),
    }


def to_select_gates_request(arguments: SelectGatesInput) -> SelectGatesRequest:
    """Translate MCP gate-selection inputs into the shared engine request."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.available_gate_ids, list) or any(
        not isinstance(item, str) for item in arguments.available_gate_ids
    ):
        raise ValueError("available_gate_ids must be strings")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return SelectGatesRequest(tuple(arguments.available_gate_ids), directory)


def gate_selection_payload(result: object) -> dict[str, Any]:
    """Expose only the declared structured gate-selection result."""
    from harpia.engine.use_cases.select_gates import GateSelectionResult

    if not isinstance(result, GateSelectionResult):
        raise ValueError("unexpected gate-selection result")
    return {
        "status": result.status,
        "answers": dict(result.answers),
        "suggested_gates": list(result.suggested_gates),
        "unclear_gates": list(result.unclear_gates),
        "operator_confirmation_required": result.operator_confirmation_required,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
    }


def to_search_skills_request(arguments: SearchSkillsInput) -> SearchSkillsRequest:
    """Translate optional MCP keywords to a shared skill-search request."""
    keywords = arguments.keywords
    if keywords is None:
        return SearchSkillsRequest()
    if not isinstance(keywords, list) or any(
        not isinstance(keyword, str) for keyword in keywords
    ):
        raise ValueError("keywords must be strings")
    return SearchSkillsRequest(tuple(keywords))


def to_load_skill_request(arguments: LoadSkillInput) -> LoadSkillRequest:
    """Translate a canonical MCP skill ID to a shared loading request."""
    if not isinstance(arguments.skill_id, str) or not arguments.skill_id.strip():
        raise ValueError("skill_id must not be blank")
    return LoadSkillRequest(arguments.skill_id)


def to_list_skills_request(arguments: ListSkillsInput) -> ListSkillsRequest:
    if not isinstance(arguments, ListSkillsInput):
        raise ValueError("invalid list_skills arguments")
    return ListSkillsRequest()


def to_bind_skills_request(arguments: BindSkillsInput) -> BindSkillsRequest:
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.agent_id, str) or not arguments.agent_id.strip():
        raise ValueError("agent_id must not be blank")
    if not isinstance(arguments.skill_ids, list) or any(
        not isinstance(skill_id, str) for skill_id in arguments.skill_ids
    ):
        raise ValueError("skill_ids must be strings")
    if not arguments.skill_ids:
        raise ValueError("skill_ids must not be empty")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return BindSkillsRequest(directory, arguments.agent_id, tuple(arguments.skill_ids))


def list_skills_payload(result: object) -> dict[str, Any]:
    if not isinstance(result, ListSkillsResult):
        raise ValueError("unexpected skill-list result")
    return {
        "skills": [
            {
                "id": item.id,
                "name": item.name,
                "description": item.description,
                "classification": item.classification,
                "activations": list(item.activations),
                "compatible_roles": list(item.compatible_roles),
                "applicability": [dict(selector) for selector in item.applicability],
                "dependencies": list(item.dependencies),
                "conflicts": list(item.conflicts),
            }
            for item in result.skills
        ]
    }


def bind_skills_payload(result: object) -> dict[str, Any]:
    if not isinstance(result, BindSkillsResult):
        raise ValueError("unexpected skill-binding result")
    return {
        "agent_id": result.agent_id,
        "skill_ids": list(result.skill_ids),
        "created_files": [str(path) for path in result.created_files],
        "preserved_files": [str(path) for path in result.preserved_files],
        "restart_harness": result.restart_harness,
        "next_agent": result.next_agent,
        "handoff": result.handoff,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root) if result.resolved_root else None,
    }


def search_skills_payload(result: object) -> dict[str, Any]:
    """Present metadata-only results for contextual skill discovery."""
    from harpia.engine.use_cases.contextual_skills import SearchSkillsResult

    if not isinstance(result, SearchSkillsResult):
        raise ValueError("unexpected skill-search result")
    return {
        "skills": [
            {
                "id": item.id,
                "name": item.name,
                "description": item.description,
            }
            for item in result.skills
        ]
    }


def load_skill_payload(result: object) -> dict[str, Any]:
    """Present selected contextual skill metadata and full body."""
    from harpia.engine.use_cases.contextual_skills import LoadSkillResult

    if not isinstance(result, LoadSkillResult):
        raise ValueError("unexpected skill-loading result")
    return {
        "id": result.id,
        "name": result.name,
        "description": result.description,
        "classification": result.classification,
        "activations": list(result.activations),
        "body": result.body,
    }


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


def to_resolve_reviewer_models_request(
    arguments: ResolveReviewerModelsInput,
) -> ResolveReviewerModelsRequest:
    """Translate live reviewer-model resolution arguments."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return ResolveReviewerModelsRequest(directory)


def resolve_reviewer_models_payload(result: object) -> dict[str, Any]:
    """Present the live reviewer assignment with materialized evidence."""
    from harpia.engine.use_cases.resolve_reviewer_models import (
        ResolveReviewerModelsResult,
    )

    if not isinstance(result, ResolveReviewerModelsResult):
        raise ValueError("unexpected reviewer-model resolution result")
    return {
        "harness": result.harness,
        "semantics": result.semantics,
        "materialized_drift": result.materialized_drift,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "slots": [
            {
                "agent_id": slot.agent_id,
                "model": slot.model,
                "source": slot.source,
                "materialized_model": slot.materialized_model,
                "materialized_status": slot.materialized_status,
            }
            for slot in result.slots
        ],
    }


def to_resume_findings_request(
    arguments: ResumeFindingsInput,
) -> ResumeFindingsRequest:
    """Translate resume arguments into the shared engine request."""

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return ResumeFindingsRequest(directory)


def resume_findings_payload(result: object) -> dict[str, Any]:
    """Present only front-matter summaries for participants present."""

    from harpia.engine.use_cases.resume_findings import ResumeFindingsResult

    if not isinstance(result, ResumeFindingsResult):
        raise ValueError("unexpected resume-findings result")
    return {
        "task_id": result.task_id,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "participants": [
            {
                "participant_id": participant.participant_id,
                "report_path": str(participant.report_path),
                "submission_sha256": participant.submission_sha256,
                "findings": [
                    {
                        "id": finding.finding_id,
                        "level": finding.level,
                        "position": finding.position,
                        "summary": finding.summary,
                        "cause": finding.cause,
                        "impact": finding.impact,
                        "potential_solution": finding.potential_solution,
                        "references": list(finding.references),
                        "system_one_review": {
                            "status": finding.system_one_review.status,
                            "disposition": finding.system_one_review.disposition,
                            "triage": list(finding.system_one_review.triage),
                            "alerts": list(finding.system_one_review.alerts),
                            "diagnostics": list(finding.system_one_review.diagnostics),
                        },
                    }
                    for finding in participant.findings
                ],
            }
            for participant in result.participants
        ],
    }


def to_search_past_tasks_request(
    arguments: SearchPastTasksInput,
) -> SearchPastTasksRequest:
    """Translate past-task search arguments, rejecting invalid input early.

    Keywords are required, normalized by strip+casefold with
    order-preserving dedupe.  ``limit`` must be a true int in 1..50 and
    ``offset`` a true int >= 0; booleans are not accepted as integers.
    """

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.question, str) or not arguments.question.strip():
        raise ValueError("question must not be blank")
    keywords = arguments.keywords
    if (
        keywords is None
        or isinstance(keywords, (str, bytes))
        or not isinstance(keywords, (list, tuple))
        or not keywords
    ):
        raise ValueError("keywords must not be empty")
    normalized: list[str] = []
    seen: set[str] = set()
    for keyword in keywords:
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("keywords must not contain blank values")
        folded = keyword.strip().casefold()
        if folded not in seen:
            seen.add(folded)
            normalized.append(folded)
    if not normalized:
        raise ValueError("keywords must not be empty")
    limit = arguments.limit
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit must be an integer in 1..50")
    offset = arguments.offset
    if type(offset) is not int or offset < 0:
        raise ValueError("offset must be a non-negative integer")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return SearchPastTasksRequest(
        directory=directory,
        question=arguments.question,
        keywords=tuple(normalized),
        limit=limit,
        offset=offset,
    )


def search_past_tasks_payload(result: object) -> dict[str, Any]:
    """Present a bounded, tier-ordered page of past-task search results."""

    from harpia.engine.use_cases.search_past_tasks import SearchPastTasksResult

    if not isinstance(result, SearchPastTasksResult):
        raise ValueError("unexpected past-task search result")
    return {
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "scope_applied": result.scope_applied,
        "diagnostics": list(result.diagnostics),
        "keyword_match_counts": dict(result.keyword_match_counts),
        "scanned_count": result.scanned_count,
        "skipped_count": result.skipped_count,
        "matched_count": result.matched_count,
        "evaluated_count": result.evaluated_count,
        "relevant_count": result.relevant_count,
        "returned_count": result.returned_count,
        "truncated_evaluated": result.truncated_evaluated,
        "has_more": result.has_more,
        "next_offset": result.next_offset,
        "results": [
            {
                "rank": item.rank,
                "task_id": item.task_id,
                "date": item.date,
                "status": item.status,
                "module": item.module,
                "objective": item.objective,
                "scope_summary": item.scope_summary,
                "keywords": list(item.keywords),
                "result_summary": item.result_summary,
                "verification_summary": item.verification_summary,
                "family_id": item.family_id,
                "instance_id": item.instance_id,
                "archive_path": str(item.archive_path),
                "match_tier": item.match_tier,
                "matched_keywords": list(item.matched_keywords),
                "total_occurrences": item.total_occurrences,
                "rank_mode": item.rank_mode,
                "relevance_choice": item.relevance_choice,
                "relevance_probability": item.relevance_probability,
            }
            for item in result.results
        ],
    }


def to_promote_task_request(arguments: PromoteTaskInput) -> PromoteTaskRequest:
    """Translate declared finalization into the shared promote request.

    No path or task id is accepted from the caller except the optional
    validated ``task_id`` lookup key, which is used only to recover the
    receipt after the source task has been archived.
    """

    from harpia.tasks.signing import TaskStatus

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.status, str) or arguments.status not in {
        "promoted",
        "deprecated",
    }:
        raise ValueError("status is invalid")
    if not isinstance(arguments.result_summary, str):
        raise ValueError("result_summary is invalid")
    if not isinstance(arguments.verification_summary, str):
        raise ValueError("verification_summary is invalid")
    if arguments.replacement_task is not None and not isinstance(
        arguments.replacement_task, str
    ):
        raise ValueError("replacement_task is invalid")
    task_id: str | None = None
    if arguments.task_id is not None:
        if not isinstance(arguments.task_id, str) or not arguments.task_id.strip():
            raise ValueError("task_id is invalid")
        task_id = arguments.task_id.strip()
        if (
            len(task_id) > 128
            or ".." in task_id
            or task_id.endswith(".")
            or any(character.isspace() for character in task_id)
            or "/" in task_id
            or "\\" in task_id
        ):
            raise ValueError("task_id is invalid")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return PromoteTaskRequest(
        directory=directory,
        status=cast(TaskStatus, arguments.status),
        result_summary=arguments.result_summary,
        verification_summary=arguments.verification_summary,
        replacement_task=arguments.replacement_task,
        task_id=task_id,
    )


def promote_task_payload(result: object) -> dict[str, Any]:
    """Present the compact promote_task receipt."""
    from harpia.engine.use_cases.promote_task import PromoteTaskResult

    if not isinstance(result, PromoteTaskResult):
        raise ValueError("unexpected promote-task result")
    return {
        "outcome": result.outcome,
        "task_id": result.task_id,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "archived_task_path": str(result.archived_task_path),
        "findings_bundle_path": (
            str(result.findings_bundle_path)
            if result.findings_bundle_path is not None
            else None
        ),
        "header_sha256": result.header_sha256,
        "archived_task_sha256": result.archived_task_sha256,
        "status": result.status,
        "archive_date": result.archive_date,
        "participants": list(result.participants),
    }


def list_stack_catalog_payload(result: ListStackCatalogResult) -> dict[str, Any]:
    """Present only canonical catalog IDs and labels."""
    return {
        "categories": {
            category: [{"id": entry.id, "label": entry.label} for entry in entries]
            for category, entries in result.categories.items()
        }
    }


def to_create_worktree_request(
    arguments: CreateWorktreeInput,
) -> CreateWorktreeRequest:
    """Translate the caller-confirmed MCP target to the shared request."""
    if (
        not isinstance(arguments.source_directory, str)
        or not arguments.source_directory.strip()
    ):
        raise ValueError("source_directory must not be blank")
    if not isinstance(arguments.branch_name, str) or not arguments.branch_name:
        raise ValueError("branch_name must not be blank")
    if arguments.branch_mode not in {"new", "existing"}:
        raise ValueError("branch_mode must be new or existing")
    if not isinstance(arguments.target_path, str) or not arguments.target_path.strip():
        raise ValueError("target_path must not be blank")
    preparation = getattr(arguments, "preparation", "none")
    if preparation not in {"none", "recreate", "copy"}:
        raise ValueError("preparation must be none, recreate, or copy")
    try:
        source = Path(arguments.source_directory).expanduser()
        target = Path(arguments.target_path)
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("worktree path is invalid") from None
    if not target.is_absolute():
        raise ValueError("target_path must be absolute")
    return CreateWorktreeRequest(
        source_path=source,
        branch_name=arguments.branch_name,
        branch_mode=arguments.branch_mode,
        target_path=target,
        preparation=cast(Any, preparation),
    )


def create_worktree_payload(result: object) -> dict[str, object]:
    """Present the compact worktree receipt defined for MCP callers."""
    from harpia.engine.use_cases.create_worktree import WorktreeResult

    if not isinstance(result, WorktreeResult):
        raise ValueError("unexpected worktree result")
    payload: dict[str, object] = {
        "target_path": str(result.target_path),
        "branch_name": result.branch_name,
    }
    if result.preparation != "none":
        payload["preparation"] = result.preparation
        payload["family_id"] = result.family_id
        payload["instance_id"] = result.instance_id
        payload["derived_from_instance_id"] = result.derived_from_instance_id
        payload["harness"] = result.harness
        payload["coordination"] = result.coordination
        if result.coordination_diagnostic is not None:
            payload["coordination_diagnostic"] = result.coordination_diagnostic
    return payload
