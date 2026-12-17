"""Task signing and gate-selection MCP tools and translators."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import StrictBool

from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.decider.factory import DecisionUnavailableError
from harpia.engine import dispatcher
from harpia.engine.requests import SelectGatesRequest, SignTaskRequest
from harpia.engine.use_cases.sign_task import SignTaskError

from .contracts import SelectGatesInput, SignTaskInput
from .runtime import _dispatch_decision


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


def sign_task(
    directory: str,
    task_id: str,
    kind: str,
    objective: str,
    scope_summary: str,
    module: str,
    origin_task: str | None = None,
    accepted_findings: list[str] | None = None,
    keywords: list[str] | None = None,
    source_path: str | None = None,
    overwrite: StrictBool = False,
) -> dict[str, Any]:
    """Instance-bound: create the exact instance's current task header.

    Resolves ``directory`` to its exact local Harpia instance and creates
    ``.harpia/tasks/current.md`` containing only the serialized signed
    header through the bounded writer; it never accepts a task body. An
    absent file is created, a file with at most 5 lines is replaced as
    empty, and byte-identical content returns an identical receipt. With
    more than 5 written lines it refuses unless ``overwrite`` is true, in
    which case the predecessor is archived verbatim first.
    ``overwrite`` records declared operator consent relayed by the caller;
    it is not authenticated caller identity. Coordination registration is
    best-effort and reported on the receipt.
    """
    try:
        request = to_sign_task_request(
            SignTaskInput(
                directory,
                task_id,
                kind,
                objective,
                scope_summary,
                module,
                origin_task,
                accepted_findings,
                keywords,
                source_path,
                overwrite,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid sign_task arguments") from None
    try:
        result = dispatcher.dispatch(request)
        return task_signature_payload(result)
    except SignTaskError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError("Unable to sign task for the supplied directory") from None
    except ValueError:
        raise ToolError("Invalid sign_task arguments") from None
    except Exception:
        raise ToolError("Task signing is temporarily unavailable") from None


def select_gates(available_gate_ids: list[str], directory: str) -> dict[str, Any]:
    """Instance-bound: select optional gates for the exact local instance.

    The directory resolves solely to its local Harpia instance (central
    registration is not required); supplied IDs are validated against the
    canonical gate registry and the resolved family/instance/root are
    disclosed in the result.
    """
    try:
        request = to_select_gates_request(
            SelectGatesInput(available_gate_ids, directory)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid select_gates arguments") from None
    try:
        result = _dispatch_decision(request)
        return gate_selection_payload(result)
    except DecisionUnavailableError:
        raise ToolError(
            "Function unavailable: no System One provider is configured."
        ) from None
    except ValueError:
        raise ToolError("Unable to select gates for the supplied instance") from None
    except Exception:
        raise ToolError("Gate selection is temporarily unavailable") from None


def register_task_authoring(mcp: FastMCP) -> None:
    mcp.tool()(sign_task)
    mcp.tool()(select_gates)
