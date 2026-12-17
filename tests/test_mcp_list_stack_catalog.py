"""Focused tests for MCP stack-catalog discovery."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.catalog.loader import load_catalog
from harpia.engine import dispatcher
from harpia.engine.requests import ListStackCatalogRequest
from harpia.engine.use_cases.list_stack_catalog import (
    CatalogEntry,
    ListStackCatalogResult,
)
from harpia.engine.use_cases.list_stack_catalog import (
    list_stack_catalog as list_stack_catalog_use_case,
)

ROOT = Path(__file__).parents[1]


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
                "framework": (CatalogEntry("spring-boot", "Spring Boot"),),
                "storage": (CatalogEntry("redis", "Redis"),),
                "frontend_technology": (CatalogEntry("react", "React"),),
            }
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool("list_stack_catalog", {})

    assert seen[0].__class__.__name__ == "ListStackCatalogRequest"
    assert json.loads(result.content[0].text) == {
        "categories": {
            "language": [{"id": "python", "label": "Python"}],
            "framework": [{"id": "spring-boot", "label": "Spring Boot"}],
            "storage": [{"id": "redis", "label": "Redis"}],
            "frontend_technology": [{"id": "react", "label": "React"}],
        }
    }


@pytest.mark.asyncio
async def test_check_schema_publishes_category_enum() -> None:
    tool = await server.mcp.get_tool("check_stack_compatibility")
    assert tool.parameters["properties"]["category"]["enum"] == [
        "language",
        "framework",
        "storage",
        "frontend_technology",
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
        "storage",
        "frontend_technology",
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


def test_list_stack_catalog_engine_on_real_catalog_keys_and_ids() -> None:
    result = list_stack_catalog_use_case(
        ListStackCatalogRequest(), catalog=load_catalog(ROOT)
    )

    assert list(result.categories) == [
        "language",
        "framework",
        "storage",
        "frontend_technology",
    ]
    assert list(result.categories)[-1] == "frontend_technology"
    assert {
        category: [entry.id for entry in entries]
        for category, entries in result.categories.items()
    } == {
        "language": [
            "java",
            "kotlin",
            "csharp",
            "python",
            "javascript",
            "typescript",
            "php",
            "go",
            "rust",
        ],
        "framework": [
            "spring-boot",
            "ktor",
            "aspnet-core-mvc",
            "django",
            "fastapi",
            "axum",
            "express",
            "symfony",
            "laravel",
        ],
        "storage": ["postgresql", "sqlite", "mongodb", "mysql", "redis"],
        "frontend_technology": ["vanilla-web", "react", "nextjs", "angular", "vue"],
    }
    labels = {
        category: {entry.id: entry.label for entry in entries}
        for category, entries in result.categories.items()
    }
    assert labels["language"]["kotlin"] == "Kotlin"
    assert labels["language"]["typescript"] == "TypeScript"
    assert labels["framework"]["ktor"] == "Ktor"
    assert labels["framework"]["spring-boot"] == "Spring Boot"
    assert labels["frontend_technology"]["angular"] == "Angular"
    assert labels["language"]["go"] == "Go"
    assert labels["language"]["rust"] == "Rust"
    assert labels["framework"]["axum"] == "Axum"
    assert labels["framework"]["fastapi"] == "FastAPI"
    assert labels["frontend_technology"]["vue"] == "Vue"
