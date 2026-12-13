"""Identity inventory for the MCP tool registration surface.

Hardcodes only the minimal contract surface: the ordered tool names and
the mapping of explicit-schema tools to their schema constant attribute
names on ``harpia.adapters.mcp.server``. Served ``output_schema`` values
are compared to those constants by identity of value, never to copied
schema literals.
"""

from __future__ import annotations

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server

EXPECTED_TOOL_NAMES: tuple[str, ...] = (
    "harpia_status",
    "decide_stack",
    "list_stack_catalog",
    "check_stack_compatibility",
    "implement_stack",
    "create_worktree",
    "sign_task",
    "select_gates",
    "harpia_review_findings",
    "resolve_reviewer_models",
    "resume_findings",
    "promote_task",
    "search_past_tasks",
    "search_skills",
    "load_skill",
)

EXPLICIT_SCHEMA_TOOLS: dict[str, str] = {
    "list_stack_catalog": "_LIST_STACK_CATALOG_OUTPUT_SCHEMA",
    "check_stack_compatibility": "_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA",
    "create_worktree": "_WORKTREE_OUTPUT_SCHEMA",
    "harpia_review_findings": "_REVIEW_FINDINGS_OUTPUT_SCHEMA",
    "resolve_reviewer_models": "_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA",
    "resume_findings": "_RESUME_FINDINGS_OUTPUT_SCHEMA",
    "promote_task": "_PROMOTE_TASK_OUTPUT_SCHEMA",
    "search_past_tasks": "_SEARCH_PAST_TASKS_OUTPUT_SCHEMA",
    "search_skills": "_SEARCH_SKILLS_OUTPUT_SCHEMA",
    "load_skill": "_LOAD_SKILL_OUTPUT_SCHEMA",
}


@pytest.mark.asyncio
async def test_mcp_tool_inventory_matches_ordered_names() -> None:
    async with Client(server.mcp) as client:
        names = tuple(tool.name for tool in await client.list_tools())

    assert names == EXPECTED_TOOL_NAMES


@pytest.mark.asyncio
async def test_mcp_explicit_output_schemas_match_server_constants() -> None:
    async with Client(server.mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}

    for tool_name, attribute_name in EXPLICIT_SCHEMA_TOOLS.items():
        served_schema = tools[tool_name].output_schema
        assert served_schema is not None
        assert served_schema == getattr(server, attribute_name)
