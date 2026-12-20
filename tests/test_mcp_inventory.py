"""Identity inventory for the MCP tool registration surface.

Hardcodes only the minimal contract surface: the ordered tool names and
the mapping of explicit-schema tools to their schema constant attribute
names on their owning modules. Served ``output_schema`` values
are compared to those constants by identity of value, never to copied
schema literals.
"""

from __future__ import annotations

from types import ModuleType

import pytest
from fastmcp import Client

import harpia.adapters.mcp.agents as agents
import harpia.adapters.mcp.findings_schemas as findings_schemas
import harpia.adapters.mcp.implementation_triage as implementation_triage
import harpia.adapters.mcp.server as server
import harpia.adapters.mcp.skill_binding as skill_binding
import harpia.adapters.mcp.skills as skills
import harpia.adapters.mcp.stack_schemas as stack_schemas
import harpia.adapters.mcp.status_catalog as status_catalog
import harpia.adapters.mcp.task_finalization as task_finalization
import harpia.adapters.mcp.worktree as worktree

EXPECTED_TOOL_NAMES: tuple[str, ...] = (
    "harpia_status",
    "decide_stack",
    "list_stack_catalog",
    "check_stack_compatibility",
    "list_agents",
    "materialize_agent",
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
    "list_skills",
    "bind_skills",
    "implementation_triage",
)

EXPLICIT_SCHEMA_TOOLS: dict[str, tuple[ModuleType, str]] = {
    "list_agents": (agents, "_LIST_AGENTS_OUTPUT_SCHEMA"),
    "materialize_agent": (agents, "_MATERIALIZE_AGENT_OUTPUT_SCHEMA"),
    "decide_stack": (stack_schemas, "_STACK_DECISION_OUTPUT_SCHEMA"),
    "implement_stack": (stack_schemas, "_STACK_IMPLEMENT_OUTPUT_SCHEMA"),
    "list_stack_catalog": (status_catalog, "_LIST_STACK_CATALOG_OUTPUT_SCHEMA"),
    "check_stack_compatibility": (
        status_catalog,
        "_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA",
    ),
    "create_worktree": (worktree, "_WORKTREE_OUTPUT_SCHEMA"),
    "harpia_review_findings": (
        findings_schemas,
        "_REVIEW_FINDINGS_OUTPUT_SCHEMA",
    ),
    "resolve_reviewer_models": (
        findings_schemas,
        "_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA",
    ),
    "resume_findings": (findings_schemas, "_RESUME_FINDINGS_OUTPUT_SCHEMA"),
    "promote_task": (task_finalization, "_PROMOTE_TASK_OUTPUT_SCHEMA"),
    "search_past_tasks": (
        task_finalization,
        "_SEARCH_PAST_TASKS_OUTPUT_SCHEMA",
    ),
    "search_skills": (skills, "_SEARCH_SKILLS_OUTPUT_SCHEMA"),
    "load_skill": (skills, "_LOAD_SKILL_OUTPUT_SCHEMA"),
    "list_skills": (skill_binding, "_LIST_SKILLS_OUTPUT_SCHEMA"),
    "bind_skills": (skill_binding, "_BIND_SKILLS_OUTPUT_SCHEMA"),
    "implementation_triage": (
        implementation_triage,
        "_IMPLEMENTATION_TRIAGE_OUTPUT_SCHEMA",
    ),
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

    for tool_name, (module, attribute_name) in EXPLICIT_SCHEMA_TOOLS.items():
        served_schema = tools[tool_name].output_schema
        assert served_schema is not None
        assert served_schema == getattr(module, attribute_name)
