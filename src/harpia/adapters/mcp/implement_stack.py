"""Stack implementation MCP tool and translator."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import ImplementStackRequest
from harpia.engine.use_cases.implement_stack import (
    ImplementStackResult,
    MissingEffectiveRecipientError,
)
from harpia.skills.models import ApprovedStackPlan
from harpia.skills.planning import StackDependencyError

from .contracts import ImplementStackInput
from .stack_schemas import _STACK_IMPLEMENT_OUTPUT_SCHEMA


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
    if (
        not isinstance(arguments.technology_ids, list)
        or not isinstance(arguments.component_agent_ids, list)
        or any(not isinstance(value, str) for value in arguments.component_agent_ids)
    ):
        raise ValueError("selections must be arrays of strings")
    plan = ApprovedStackPlan(technology_ids=tuple(arguments.technology_ids))
    return ImplementStackRequest(directory, plan, tuple(arguments.component_agent_ids))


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
    technology_ids: list[str],
    component_agent_ids: list[str],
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
                technology_ids,
                component_agent_ids,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid implement_stack arguments") from None
    try:
        return implement_stack_payload(dispatcher.dispatch(request))
    except StackDependencyError as exc:
        identifiers = (exc.identifier, *exc.alternatives)
        if (
            exc.kind in ("framework", "runtime")
            and exc.identifier in request.plan.technology_ids
            and len(exc.alternatives) > 0
            and all(
                isinstance(item, str)
                and re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", item)
                for item in identifiers
            )
        ):
            raise ToolError(
                f"Unable to implement the supplied stack: selected {exc.kind} "
                f"{exc.identifier} requires a selected language; "
                f"available alternatives: {', '.join(exc.alternatives)}"
            ) from None
        raise ToolError("Unable to implement the supplied stack") from None
    except MissingEffectiveRecipientError as exc:
        if (
            isinstance(exc.skill_id, str)
            and len(exc.skill_id) <= 64
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", exc.skill_id)
        ):
            raise ToolError(
                f"Skill {exc.skill_id} has no selected stack recipient"
            ) from None
        raise ToolError("Unable to implement the supplied stack") from None
    except ValueError:
        raise ToolError("Unable to implement the supplied stack") from None
    except Exception:
        raise ToolError("Stack implementation is temporarily unavailable") from None


def register_implement_stack(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_STACK_IMPLEMENT_OUTPUT_SCHEMA)(implement_stack)
