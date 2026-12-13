"""Focused regression tests for the MCP support lookup adapter."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server


@pytest.mark.asyncio
async def test_check_stack_compatibility_translates_one_lookup_and_presents_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return SimpleNamespace(
            category="language",
            name="node.js",
            supported=True,
            canonical_id="javascript",
            reason=None,
        )

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "check_stack_compatibility",
            {"category": "language", "name": "node.js"},
        )

    request = seen[0]
    assert request.category == "language"
    assert request.name == "node.js"
    assert vars(result.data) == {
        "category": "language",
        "name": "node.js",
        "supported": True,
        "canonical_id": "javascript",
        "reason": None,
        "available_ids": [],
    }


@pytest.mark.asyncio
async def test_check_stack_compatibility_rejects_invalid_arguments(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(server.dispatcher, "dispatch", lambda _: None)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Invalid check_stack_compatibility arguments"
        ):
            await client.call_tool(
                "check_stack_compatibility",
                {"category": "frontend", "name": "react"},
            )


@pytest.mark.asyncio
async def test_check_stack_compatibility_rejects_malformed_schema_without_echoing_value(
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "check_stack_compatibility",
                {"category": "language", "name": 12345},
            )
    message = str(error.value)
    assert message.startswith("Invalid check_stack_compatibility arguments")
    assert "category must be one of" not in message
    assert "12345" not in message


@pytest.mark.asyncio
async def test_check_missing_name_is_generic_no_category_attribution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []
    monkeypatch.setattr(
        server.dispatcher, "dispatch", lambda request: seen.append(request)
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "check_stack_compatibility", {"category": "language"}
            )
    assert str(error.value) == "Invalid check_stack_compatibility arguments"
    assert "category must be one of" not in str(error.value)
    assert seen == []


@pytest.mark.asyncio
async def test_check_extra_arg_is_generic_no_category_attribution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []
    monkeypatch.setattr(
        server.dispatcher, "dispatch", lambda request: seen.append(request)
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "check_stack_compatibility",
                {
                    "category": "language",
                    "name": "python",
                    "bogus": "EXTRA_SECRET_123",
                },
            )
    assert str(error.value) == "Invalid check_stack_compatibility arguments"
    assert "category must be one of" not in str(error.value)
    assert "EXTRA_SECRET_123" not in str(error.value)
    assert seen == []


@pytest.mark.asyncio
async def test_check_stack_compatibility_sanitizes_dispatch_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object) -> object:
        raise RuntimeError("secret")

    monkeypatch.setattr(server.dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Compatibility lookup is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "check_stack_compatibility",
                {"category": "language", "name": "python"},
            )
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
async def test_invalid_category_diagnostic_is_safe_and_lists_allowed_values() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception,
            match="language, framework, database, "
            "auxiliary_store, frontend_technology",
        ) as error:
            await client.call_tool(
                "check_stack_compatibility",
                {"category": "<secret-invalid-category>", "name": "x"},
            )
    assert "<secret-invalid-category>" not in str(error.value)


@pytest.mark.asyncio
async def test_check_stack_compatibility_publishes_closed_output_schema() -> None:
    tool = await server.mcp.get_tool("check_stack_compatibility")
    schema = tool.output_schema

    assert schema["type"] == "object"
    assert schema["required"] == [
        "category",
        "name",
        "supported",
        "canonical_id",
        "reason",
        "available_ids",
    ]
    assert schema["additionalProperties"] is False
    properties = schema["properties"]
    assert properties["category"] == {
        "type": "string",
        "enum": [
            "language",
            "framework",
            "database",
            "auxiliary_store",
            "frontend_technology",
        ],
    }
    assert properties["name"] == {"type": "string"}
    assert properties["supported"] == {"type": "boolean"}
    assert properties["canonical_id"] == {"type": ["string", "null"]}
    assert properties["reason"] == {"type": ["string", "null"]}
    assert properties["available_ids"] == {
        "type": "array",
        "items": {"type": "string"},
    }
