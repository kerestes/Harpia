"""Contextual skills MCP tools, schemas, and translators."""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import LoadSkillRequest, SearchSkillsRequest

from .contracts import LoadSkillInput, SearchSkillsInput

_SEARCH_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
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
                },
                "required": ["id", "name", "description"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["skills"],
    "additionalProperties": False,
}

_LOAD_SKILL_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "name": {"type": "string"},
        "description": {"type": "string"},
        "classification": {"type": "string"},
        "activations": {"type": "array", "items": {"type": "string"}},
        "body": {"type": "string"},
    },
    "required": ["id", "name", "description", "classification", "activations", "body"],
    "additionalProperties": False,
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


def search_skills(keywords: list[str] | None = None) -> dict[str, Any]:
    """Search contextual skill descriptions and return metadata only."""
    try:
        request = to_search_skills_request(SearchSkillsInput(keywords))
    except (TypeError, ValueError):
        raise ToolError("Invalid search_skills arguments") from None
    try:
        return search_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to search contextual skills") from None
    except Exception:
        raise ToolError("Contextual skill search is temporarily unavailable") from None


def load_skill(skill_id: str) -> dict[str, Any]:
    """Load metadata and full content for one contextual skill ID."""
    try:
        request = to_load_skill_request(LoadSkillInput(skill_id))
    except (TypeError, ValueError):
        raise ToolError("Invalid load_skill arguments") from None
    try:
        return load_skill_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to load contextual skill") from None
    except Exception:
        raise ToolError("Contextual skill loading is temporarily unavailable") from None


def register_skills(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_SEARCH_SKILLS_OUTPUT_SCHEMA)(search_skills)
    mcp.tool(output_schema=_LOAD_SKILL_OUTPUT_SCHEMA)(load_skill)
