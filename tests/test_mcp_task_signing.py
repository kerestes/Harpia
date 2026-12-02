"""Focused tests for the thin MCP task-signing adapter."""

from __future__ import annotations

import pytest
import yaml
from fastmcp import Client

import harpia.adapters.mcp.server as server


@pytest.mark.asyncio
async def test_sign_task_returns_only_id_and_serialized_header() -> None:
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "sign_task",
            {
                "task_id": "TASK-1",
                "kind": "standard",
                "objective": "Build it",
                "scope_summary": "engine",
                "module": "engine",
            },
        )
    assert result.data["task_id"] == "TASK-1"
    assert result.data["header"].startswith("---\n")
    assert set(result.data) == {"task_id", "header"}
    header = yaml.safe_load(result.data["header"].split("---", 2)[1])
    assert header["signature_version"] == 2
    assert "corrective_loop_subject" not in header


@pytest.mark.asyncio
async def test_sign_task_sanitizes_invalid_input_and_dispatch_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid sign_task arguments"):
            await client.call_tool(
                "sign_task",
                {
                    "task_id": "", "kind": "standard", "objective": "x",
                    "scope_summary": "x", "module": "x",
                },
            )

    def fail(_: object) -> object:
        raise RuntimeError("secret")

    monkeypatch.setattr(server.dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Task signing is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "sign_task",
                {
                    "task_id": "T", "kind": "standard", "objective": "x",
                    "scope_summary": "x", "module": "x",
                },
            )
    assert "secret" not in str(error.value)
