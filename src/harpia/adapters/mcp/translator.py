"""Translation and presentation helpers for the MCP adapter."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, cast

from harpia.engine.requests import (
    CheckStackCompatibilityRequest,
    DecideStackRequest,
    ImplementStackRequest,
    LoadSkillRequest,
    SearchSkillsRequest,
    SelectGatesRequest,
    SignTaskRequest,
    TechnologySupportCategory,
)
from harpia.engine.use_cases.check_stack_compatibility import (
    CheckStackCompatibilityResult,
)
from harpia.engine.use_cases.decide_stack import DecideStackResult
from harpia.engine.use_cases.implement_stack import ImplementStackResult
from harpia.skills.models import ApprovedStackPlan

from .contracts import (
    CheckStackCompatibilityInput,
    DecideStackInput,
    ImplementStackInput,
    LoadSkillInput,
    SearchSkillsInput,
    SelectGatesInput,
    SignTaskInput,
)


def to_request(arguments: DecideStackInput) -> DecideStackRequest:
    """Translate MCP arguments into the shared engine request."""

    if not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not arguments.description.strip():
        raise ValueError("description must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    return DecideStackRequest(
        project_directory=directory,
        project_description=arguments.description,
    )


def to_check_stack_compatibility_request(
    arguments: CheckStackCompatibilityInput,
) -> CheckStackCompatibilityRequest:
    """Translate MCP support lookup arguments into the shared request."""

    if not isinstance(arguments.category, str) or arguments.category not in {
        "language",
        "framework",
        "database",
        "auxiliary_store",
    }:
        raise ValueError("category is invalid")
    if not isinstance(arguments.name, str) or not arguments.name.strip():
        raise ValueError("name must not be blank")
    return CheckStackCompatibilityRequest(
        category=cast(TechnologySupportCategory, arguments.category),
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
        "origin": {"directory": str(result.origin.directory)},
        "backend_languages": _jsonable(result.backend_languages),
        "backend_frameworks": _jsonable(result.backend_frameworks),
        "frontend_modes": _jsonable(result.frontend_modes),
        "frontend_technologies": _jsonable(result.frontend_technologies),
        "data_models": _jsonable(result.data_models),
        "primary_databases": _jsonable(result.primary_databases),
        "auxiliary_stores": _jsonable(result.auxiliary_stores),
        "evidence": _jsonable(result.evidence),
        "missing_information": list(result.missing_information),
        "assumptions": list(result.assumptions),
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
    }


def to_implement_stack_request(arguments: ImplementStackInput) -> ImplementStackRequest:
    """Translate explicit MCP selections to the shared typed request."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    plan = ApprovedStackPlan(
        backend_language=arguments.backend_language,
        runtime=arguments.runtime,
        framework=arguments.framework,
        frontend_rendering_mode=arguments.frontend_rendering_mode,
        frontend_technology=arguments.frontend_technology,
        primary_database_model=arguments.primary_database_model,
        primary_database=arguments.primary_database,
        auxiliary_store=arguments.auxiliary_store,
    )
    return ImplementStackRequest(project_root=directory, plan=plan)


def implement_stack_payload(result: ImplementStackResult) -> dict[str, Any]:
    """Return a JSON-safe summary without exposing internal objects."""
    return {
        "agents": list(result.agent_ids),
        "skills": list(result.skill_ids),
        "created_files": [str(path) for path in result.created_files],
        "preserved_files": [str(path) for path in result.preserved_files],
    }


def to_sign_task_request(arguments: SignTaskInput) -> SignTaskRequest:
    """Translate MCP task metadata into the shared signing request."""
    from harpia.engine.requests import SignTaskRequest
    from harpia.tasks.signing import TaskDraft

    return SignTaskRequest(
        TaskDraft(
            task_id=arguments.task_id,
            kind=arguments.kind,  # type: ignore[arg-type]
            objective=arguments.objective,
            scope_summary=arguments.scope_summary,
            module=arguments.module,
            origin_task=arguments.origin_task,
            accepted_findings=arguments.accepted_findings,
            keywords=arguments.keywords,
            source_path=arguments.source_path,
        )
    )


def task_signature_payload(result: object) -> dict[str, Any]:
    """Present only the approved compact task-signing result."""
    from harpia.tasks.signing import TaskSignature, serialize_header

    if not isinstance(result, TaskSignature):
        raise ValueError("unexpected task-signature result")
    return {"task_id": result.task_id, "header": serialize_header(result)}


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
