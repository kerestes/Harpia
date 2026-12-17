from __future__ import annotations

from pathlib import Path

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher
from harpia.engine.use_cases.select_gates import GateSelectionResult


@pytest.mark.asyncio
async def test_mcp_select_gates_translates_and_returns_declared_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = []

    def dispatch(request, **kwargs):
        del kwargs
        seen.append(request)
        return GateSelectionResult(
            "selected",
            {"qa-regression-reviewer": "yes"},
            ("qa-regression-reviewer",),
            (),
            False,
            "fam_0123456789abcdef0123456789abcdef",
            "inst_0123456789abcdef0123456789abcdef",
            Path("/tmp/project"),
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "select_gates",
            {
                "available_gate_ids": ["qa-regression-reviewer"],
                "directory": "~/project",
            },
        )
    assert seen[0].available_gate_ids == ("qa-regression-reviewer",)
    assert result.data == {
        "status": "selected",
        "answers": {"qa-regression-reviewer": "yes"},
        "suggested_gates": ["qa-regression-reviewer"],
        "unclear_gates": [],
        "operator_confirmation_required": False,
        "family_id": "fam_0123456789abcdef0123456789abcdef",
        "instance_id": "inst_0123456789abcdef0123456789abcdef",
        "resolved_root": "/tmp/project",
    }


@pytest.mark.asyncio
async def test_mcp_gate_selection_sanitizes_dispatch_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda _, **kwargs: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Gate selection is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "select_gates",
                {
                    "available_gate_ids": ["qa-regression-reviewer"],
                    "directory": "/tmp/repo",
                },
            )
    assert "secret" not in str(error.value)
