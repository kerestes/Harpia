"""Translation and presentation helpers for the MCP adapter."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, cast

from harpia.engine.requests import (
    CheckStackCompatibilityRequest,
    DecideStackRequest,
    SignTaskRequest,
    TechnologySupportCategory,
)
from harpia.engine.use_cases.check_stack_compatibility import (
    CheckStackCompatibilityResult,
)
from harpia.engine.use_cases.decide_stack import DecideStackResult

from .contracts import CheckStackCompatibilityInput, DecideStackInput, SignTaskInput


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
