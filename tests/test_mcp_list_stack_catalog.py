"""Focused tests for MCP stack-catalog discovery."""

from __future__ import annotations

import json

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher
from harpia.engine.use_cases.list_stack_catalog import (
    CatalogEntry,
    ListStackCatalogResult,
)


@pytest.mark.asyncio
async def test_list_stack_catalog_is_argument_free_and_json_safe(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return ListStackCatalogResult(
            categories={
                "language": (CatalogEntry("python", "Python"),),
                "framework": (CatalogEntry("no-framework", "No framework"),),
                "database": (),
                "auxiliary_store": (CatalogEntry("redis", "Redis"),),
            }
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool("list_stack_catalog", {})

    assert seen[0].__class__.__name__ == "ListStackCatalogRequest"
    assert json.loads(result.content[0].text) == {
        "categories": {
            "language": [{"id": "python", "label": "Python"}],
            "framework": [{"id": "no-framework", "label": "No framework"}],
            "database": [],
            "auxiliary_store": [{"id": "redis", "label": "Redis"}],
        }
    }


@pytest.mark.asyncio
async def test_check_schema_publishes_category_enum() -> None:
    tool = await server.mcp.get_tool("check_stack_compatibility")
    assert tool.parameters["properties"]["category"]["enum"] == [
        "language",
        "framework",
        "database",
        "auxiliary_store",
    ]


@pytest.mark.asyncio
async def test_list_stack_catalog_publishes_closed_output_schema() -> None:
    tool = await server.mcp.get_tool("list_stack_catalog")
    schema = tool.output_schema

    assert schema["type"] == "object"
    assert schema["required"] == ["categories"]
    assert schema["additionalProperties"] is False
    categories = schema["properties"]["categories"]
    assert categories["type"] == "object"
    assert categories["required"] == [
        "language",
        "framework",
        "database",
        "auxiliary_store",
    ]
    assert categories["additionalProperties"] is False
    for category in categories["required"]:
        entry = categories["properties"][category]
        assert entry["type"] == "array"
        assert entry["items"] == {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "label": {"type": "string"},
            },
            "required": ["id", "label"],
            "additionalProperties": False,
        }
