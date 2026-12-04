"""MCP contract coverage for explicit stack implementation."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server


@pytest.mark.asyncio
async def test_implement_stack_translates_and_returns_structured_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return SimpleNamespace(
            agent_ids=("reviewer",),
            skill_ids=("react",),
            created_files=(),
            preserved_files=(),
        )

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "implement_stack",
            {
                "directory": "/tmp/project",
                "frontend_rendering_mode": "hybrid",
                "frontend_technology": "react",
            },
        )
    request = seen[0]
    assert request.project_root == Path("/tmp/project")
    assert request.plan.frontend_rendering_mode == "hybrid"
    assert result.data == {
        "agents": ["reviewer"],
        "skills": ["react"],
        "created_files": [],
        "preserved_files": [],
    }


@pytest.mark.asyncio
async def test_implement_stack_rejects_bad_explicit_ids_and_sanitizes_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid implement_stack arguments"):
            await client.call_tool(
                "implement_stack", {"directory": "/tmp/p", "framework": "Spring Boot"}
            )
    monkeypatch.setattr(
        server.dispatcher,
        "dispatch",
        lambda _: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Stack implementation is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "implement_stack", {"directory": "/tmp/p", "backend_language": "python"}
            )
    assert "secret" not in str(error.value)


def test_engine_dispatcher_has_an_explicit_implement_stack_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.engine import dispatcher
    from harpia.engine.requests import ImplementStackRequest
    from harpia.skills import ApprovedStackPlan

    request = ImplementStackRequest(
        Path("/project"), ApprovedStackPlan(backend_language="python")
    )
    sentinel = object()
    seen: list[object] = []

    def run(received: object) -> object:
        seen.append(received)
        return sentinel

    monkeypatch.setattr(dispatcher, "implement_stack", run)
    assert dispatcher.dispatch(request) is sentinel
    assert seen == [request]
