"""MCP boundary tests for explicit contextual skill discovery and loading."""

from __future__ import annotations

import json

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher
from harpia.engine.use_cases.contextual_skills import (
    LoadSkillResult,
    SearchSkillsResult,
    SkillSearchItem,
)


@pytest.mark.asyncio
async def test_search_skills_translates_optional_keywords_and_returns_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return SearchSkillsResult(
            (
                SkillSearchItem(
                    "python-skill",
                    "python-skill",
                    "Python workflow guidance.",
                ),
            )
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool("search_skills", {})

    assert seen[0].keywords == ()
    assert json.loads(result.content[0].text) == {
        "skills": [
            {
                "id": "python-skill",
                "name": "python-skill",
                "description": "Python workflow guidance.",
            }
        ]
    }


@pytest.mark.asyncio
async def test_load_skill_returns_metadata_and_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return LoadSkillResult(
            "python-skill",
            "python-skill",
            "Python workflow guidance.",
            "contextual",
            ("task",),
            "# Full skill\n",
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool("load_skill", {"skill_id": "python-skill"})

    assert seen[0].skill_id == "python-skill"
    payload = json.loads(result.content[0].text)
    assert payload["id"] == "python-skill"
    assert payload["body"] == "# Full skill\n"


@pytest.mark.asyncio
async def test_load_skill_sanitizes_dispatch_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object) -> object:
        raise ValueError("/private/path/secret")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("load_skill", {"skill_id": "unknown"})
    assert str(error.value) == "Unable to load contextual skill"
    assert "/private/path" not in str(error.value)


@pytest.mark.asyncio
async def test_search_skills_rejects_malformed_keyword_values_safely() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("search_skills", {"keywords": ["python", 42]})
    assert str(error.value) == "Invalid search_skills arguments"
    assert "42" not in str(error.value)


@pytest.mark.asyncio
async def test_load_skill_rejects_malformed_id_safely() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("load_skill", {"skill_id": ""})
    assert str(error.value) == "Invalid load_skill arguments"


@pytest.mark.asyncio
async def test_contextual_skill_tools_publish_closed_output_schemas() -> None:
    async with Client(server.mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}

    search_schema = tools["search_skills"].output_schema
    assert search_schema is not None
    assert search_schema["type"] == "object"
    assert search_schema["additionalProperties"] is False
    assert set(search_schema["properties"]) == {"skills"}
    assert search_schema["required"] == ["skills"]
    search_items = search_schema["properties"]["skills"]["items"]
    assert search_items["additionalProperties"] is False
    assert set(search_items["properties"]) == {"id", "name", "description"}
    assert search_items["required"] == ["id", "name", "description"]

    load_schema = tools["load_skill"].output_schema
    assert load_schema is not None
    assert load_schema["type"] == "object"
    assert load_schema["additionalProperties"] is False
    load_fields = {
        "id", "name", "description", "classification", "activations", "body"
    }
    assert set(load_schema["properties"]) == load_fields
    assert set(load_schema["required"]) == load_fields


@pytest.mark.asyncio
async def test_skill_requests_route_through_dispatcher_to_use_cases(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.engine import dispatcher
    from harpia.engine.requests import LoadSkillRequest, SearchSkillsRequest

    received: list[object] = []

    def search_use_case(request: SearchSkillsRequest) -> SearchSkillsResult:
        received.append(request)
        return SearchSkillsResult(
            (SkillSearchItem("one", "one", "One description."),)
        )

    def load_use_case(request: LoadSkillRequest) -> LoadSkillResult:
        received.append(request)
        return LoadSkillResult(
            "one", "one", "One description.", "contextual", ("task",), "# One\n"
        )

    monkeypatch.setattr(dispatcher, "search_skills", search_use_case)
    monkeypatch.setattr(dispatcher, "load_skill", load_use_case)

    async with Client(server.mcp) as client:
        search = await client.call_tool("search_skills", {"keywords": ["one"]})
        loaded = await client.call_tool("load_skill", {"skill_id": "one"})

    assert received == [SearchSkillsRequest(("one",)), LoadSkillRequest("one")]
    assert json.loads(search.content[0].text) == {
        "skills": [{"id": "one", "name": "one", "description": "One description."}]
    }
    loaded_payload = json.loads(loaded.content[0].text)
    assert loaded_payload == {
        "id": "one",
        "name": "one",
        "description": "One description.",
        "classification": "contextual",
        "activations": ["task"],
        "body": "# One\n",
    }
