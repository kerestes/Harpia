"""MCP skill discovery and binding contracts."""

import json
from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import BindSkillsRequest, ListSkillsRequest
from harpia.engine.use_cases.bind_skills import (
    BindingRollbackIncompleteError,
    BindingSkillArtifactError,
    BindSkillsResult,
    DivergentBindingError,
    InvalidBindingSelectionError,
)
from harpia.engine.use_cases.list_skills import ListSkillsResult
from harpia.skills.composition import SkillCompositionError

from .contracts import BindSkillsInput, ListSkillsInput

_LIST_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "classification": {
                        "type": "string",
                        "enum": ["identity", "definition", "contextual"],
                    },
                    "activations": {"type": "array", "items": {"type": "string"}},
                    "compatible_roles": {"type": "array", "items": {"type": "string"}},
                    "applicability": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "entity": {"type": "string"},
                                "category": {"type": "string"},
                                "data_category": {"type": "string"},
                            },
                            "additionalProperties": False,
                        },
                    },
                    "dependencies": {"type": "array", "items": {"type": "string"}},
                    "conflicts": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "id", "name", "description", "classification", "activations",
                    "compatible_roles", "applicability", "dependencies", "conflicts",
                ],
                "additionalProperties": False,
            },
        }
    },
    "required": ["skills"],
    "additionalProperties": False,
}

_BIND_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "skill_ids": {"type": "array", "items": {"type": "string"}},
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
        "agent_id", "skill_ids", "created_files", "preserved_files",
        "restart_harness", "next_agent", "handoff", "family_id", "instance_id",
        "resolved_root",
    ],
    "additionalProperties": False,
}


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


def list_skills() -> dict[str, Any]:
    """List canonical skill metadata without loading bodies."""
    try:
        request = to_list_skills_request(ListSkillsInput())
    except (TypeError, ValueError):
        raise ToolError("Invalid list_skills arguments") from None
    try:
        return list_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to list skills") from None
    except Exception:
        raise ToolError("Skill listing is temporarily unavailable") from None


def bind_skills(directory: str, agent_id: str, skill_ids: list[str]) -> dict[str, Any]:
    """Bind confirmed project skills and materialize the second phase."""
    try:
        request = to_bind_skills_request(
            BindSkillsInput(directory, agent_id, skill_ids)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid bind_skills arguments") from None
    try:
        return bind_skills_payload(dispatcher.dispatch(request))
    except BindingRollbackIncompleteError as exc:
        paths = json.dumps(exc.recovery_paths, ensure_ascii=True)
        raise ToolError(
            f"Skill binding rollback incomplete; recovery paths: {paths}"
        ) from None
    except InvalidBindingSelectionError:
        raise ToolError(
            "Invalid skill selection; choose distinct, registered non-identity skills."
        ) from None
    except DivergentBindingError:
        raise ToolError(
            "Agent is already bound to different skills; "
            "reconfiguration is unsupported."
        ) from None
    except BindingSkillArtifactError:
        raise ToolError(
            "Existing skill artifact conflict; inspect the project skill files."
        ) from None
    except SkillCompositionError:
        raise ToolError(
            "Unable to compose skills; check dependencies, conflicts, and resources."
        ) from None
    except ValueError:
        # Agent artifact conflicts share ValueError with unrelated failures and
        # cannot safely be distinguished at this boundary without parsing text.
        raise ToolError("Unable to bind skills") from None
    except Exception:
        raise ToolError("Skill binding is temporarily unavailable") from None


def register_skill_binding(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_LIST_SKILLS_OUTPUT_SCHEMA)(list_skills)
    mcp.tool(output_schema=_BIND_SKILLS_OUTPUT_SCHEMA)(bind_skills)
