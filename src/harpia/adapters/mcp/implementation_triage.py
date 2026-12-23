"""MCP adapter for advisory implementation report triage."""

from dataclasses import asdict
from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine.requests import ImplementationTriageRequest

from .runtime import _dispatch_decision

_OBJECTIVE_SCHEMA = {
    "type": "object",
    "properties": {
        "objective_id": {"type": "string"},
        "description": {"type": "string"},
        "choice": {"type": ["string", "null"], "enum": [
            "reported_coverage", "partial_or_unclear", "insufficient_mention",
            "explicitly_unfinished", None,
        ]},
    },
    "required": ["objective_id", "description", "choice"],
    "additionalProperties": False,
}
_PROPERTIES = {
    "task_id": {"type": "string"},
    "family_id": {"type": "string"},
    "instance_id": {"type": "string"},
    "resolved_root": {"type": "string"},
    "status": {"type": "string", "enum": ["assessed", "unavailable", "not_evaluable"]},
    "diagnostic": {"type": ["string", "null"]},
    "objectives": {"type": "array", "items": _OBJECTIVE_SCHEMA},
    "model": {"type": ["string", "null"]},
    "prompt_tokens": {"type": ["integer", "null"]},
    "output_tokens": {"type": ["integer", "null"]},
    "client_latency_ms": {"type": ["number", "null"]},
    "total_duration": {"type": ["number", "null"]},
    "eval_duration": {"type": ["number", "null"]},
    "limitation": {"type": "string"},
}
_IMPLEMENTATION_TRIAGE_OUTPUT_SCHEMA = {
    "type": "object", "properties": _PROPERTIES,
    "required": list(_PROPERTIES), "additionalProperties": False,
}


def implementation_triage(directory: str, report: str) -> dict[str, Any]:
    """Compare current task objectives with an unverified implementer report.

    This read-only instance-bound assessment is advisory, never proof of code,
    tests, reviews, or task completion. Report content is sent to the configured
    System One provider.
    """
    try:
        if not isinstance(directory, str) or not directory.strip() or "\0" in directory:
            raise ValueError()
        if not isinstance(report, str) or not report.strip():
            raise ValueError()
        path = Path(directory).expanduser()
        if not path.is_absolute():
            raise ValueError()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ToolError("Invalid implementation_triage arguments") from None
    try:
        result = _dispatch_decision(ImplementationTriageRequest(path, report))
    except ValueError:
        raise ToolError(
            "Unable to assess implementation report for the supplied directory"
        ) from None
    except Exception:
        raise ToolError(
            "Implementation report triage is temporarily unavailable"
        ) from None
    try:
        payload = asdict(result)
        payload["resolved_root"] = str(payload["resolved_root"])
        payload["objectives"] = list(payload["objectives"])
        return payload
    except Exception:
        raise ToolError(
            "Implementation report triage is temporarily unavailable"
        ) from None


def register_implementation_triage(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_IMPLEMENTATION_TRIAGE_OUTPUT_SCHEMA)(implementation_triage)
