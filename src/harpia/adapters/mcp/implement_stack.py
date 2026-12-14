"""Stack implementation MCP tool and translator."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import ImplementStackRequest
from harpia.engine.use_cases.implement_stack import ImplementStackResult
from harpia.skills.models import ApprovedStackPlan

from .contracts import ImplementStackInput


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


def implement_stack(
    directory: str,
    backend_language: str | None = None,
    runtime: str | None = None,
    framework: str | None = None,
    frontend_rendering_mode: str | None = None,
    frontend_technology: str | None = None,
    primary_database_model: str | None = None,
    primary_database: str | None = None,
    auxiliary_store: str | None = None,
) -> dict[str, Any]:
    """Instance-bound: materialize agents/skills for the exact local instance.

    The directory resolves to its exact local Harpia instance and invalid
    identity is rejected before any write; all writes anchor at the
    resolved root and a sibling instance is never substituted. Central
    registration is never required; coordination is best-effort and
    reported on the receipt.
    """
    try:
        request = to_implement_stack_request(
            ImplementStackInput(
                directory,
                backend_language,
                runtime,
                framework,
                frontend_rendering_mode,
                frontend_technology,
                primary_database_model,
                primary_database,
                auxiliary_store,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid implement_stack arguments") from None
    try:
        return implement_stack_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to implement the supplied stack") from None
    except Exception:
        raise ToolError("Stack implementation is temporarily unavailable") from None


def register_implement_stack(mcp: FastMCP) -> None:
    mcp.tool()(implement_stack)
