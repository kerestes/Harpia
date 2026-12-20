"""MCP agent discovery and additive materialization tools."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import ListAgentsRequest, MaterializeAgentRequest
from harpia.engine.use_cases.list_agents import ListAgentsResult
from harpia.engine.use_cases.materialize_agent import MaterializeAgentResult

from .contracts import ListAgentsInput, MaterializeAgentInput

_LIST_AGENTS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "agents": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "description": {"type": "string"},
                    "exposure": {"type": "string"},
                    "role": {"type": "string"},
                    "permission_profile": {"type": "string"},
                    "skills": {"type": "array", "items": {"type": "string"}},
                    "materialized": {"type": "boolean"},
                    "materialized_harness": {"type": ["string", "null"]},
                },
                "required": [
                    "id", "description", "exposure", "role", "permission_profile",
                    "skills", "materialized", "materialized_harness",
                ],
                "additionalProperties": False,
            },
        },
        "resolved_root": {"type": ["string", "null"]},
        "instance_id": {"type": ["string", "null"]},
    },
    "required": ["agents", "resolved_root", "instance_id"],
    "additionalProperties": False,
}

_MATERIALIZE_AGENT_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "materialized": {"type": "boolean"},
        "created_files": {"type": "array", "items": {"type": "string"}},
        "preserved_files": {"type": "array", "items": {"type": "string"}},
        "restart_harness": {"type": "boolean"},
        "next_agent": {"type": "string", "enum": ["architect"]},
        "handoff": {"type": "string"},
        "family_id": {"type": ["string", "null"]},
        "instance_id": {"type": ["string", "null"]},
        "resolved_root": {"type": ["string", "null"]},
    },
    "required": [
        "agent_id", "materialized", "created_files", "preserved_files",
        "restart_harness", "next_agent", "handoff", "family_id", "instance_id",
        "resolved_root",
    ],
    "additionalProperties": False,
}


def _directory(value: str) -> Path:
    try:
        path = Path(value).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not path.is_absolute():
        raise ValueError("directory must be absolute")
    return path


def to_list_agents_request(arguments: ListAgentsInput) -> ListAgentsRequest:
    if not isinstance(arguments, ListAgentsInput):
        raise ValueError("invalid list_agents arguments")
    return ListAgentsRequest(
        _directory(arguments.directory) if arguments.directory is not None else None
    )


def to_materialize_agent_request(
    arguments: MaterializeAgentInput,
) -> MaterializeAgentRequest:
    if not isinstance(arguments.agent_id, str) or not arguments.agent_id.strip():
        raise ValueError("agent_id must not be blank")
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    return MaterializeAgentRequest(_directory(arguments.directory), arguments.agent_id)


def list_agents_payload(result: object) -> dict[str, Any]:
    if not isinstance(result, ListAgentsResult):
        raise ValueError("unexpected agent-list result")
    return {
        "agents": [
            {
                "id": item.id,
                "description": item.description,
                "exposure": item.exposure,
                "role": item.role,
                "permission_profile": item.permission_profile,
                "skills": list(item.skills),
                "materialized": item.materialized,
                "materialized_harness": item.materialized_harness,
            }
            for item in result.agents
        ],
        "resolved_root": str(result.resolved_root) if result.resolved_root else None,
        "instance_id": result.instance_id,
    }


def materialize_agent_payload(result: object) -> dict[str, Any]:
    if not isinstance(result, MaterializeAgentResult):
        raise ValueError("unexpected agent-materialization result")
    return {
        "agent_id": result.agent_id,
        "materialized": result.materialized,
        "created_files": [str(path) for path in result.created_files],
        "preserved_files": [str(path) for path in result.preserved_files],
        "restart_harness": result.restart_harness,
        "next_agent": result.next_agent,
        "handoff": result.handoff,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root) if result.resolved_root else None,
    }


def list_agents(directory: str | None = None) -> dict[str, Any]:
    """List registered agents and optional exact-instance materialization state."""
    try:
        request = to_list_agents_request(ListAgentsInput(directory))
        return list_agents_payload(dispatcher.dispatch(request))
    except (TypeError, ValueError):
        raise ToolError("Invalid list_agents arguments") from None
    except Exception:
        raise ToolError("Agent listing is temporarily unavailable") from None


def materialize_agent(directory: str, agent_id: str) -> dict[str, Any]:
    """Add one confirmed registered agent without replacing existing artifacts."""
    try:
        request = to_materialize_agent_request(
            MaterializeAgentInput(directory, agent_id)
        )
        return materialize_agent_payload(dispatcher.dispatch(request))
    except (TypeError, ValueError):
        raise ToolError("Unable to materialize agent") from None
    except Exception:
        raise ToolError("Agent materialization is temporarily unavailable") from None


def register_agents(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_LIST_AGENTS_OUTPUT_SCHEMA)(list_agents)
    mcp.tool(output_schema=_MATERIALIZE_AGENT_OUTPUT_SCHEMA)(materialize_agent)


__all__ = [
    "_LIST_AGENTS_OUTPUT_SCHEMA",
    "_MATERIALIZE_AGENT_OUTPUT_SCHEMA",
    "list_agents",
    "materialize_agent",
    "register_agents",
]
