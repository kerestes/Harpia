"""MCP adapter tests for explicit-target worktree creation."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher
from harpia.engine.use_cases.create_worktree import WorktreeError, WorktreeResult


@pytest.mark.asyncio
async def test_mcp_requires_explicit_target_and_dispatches_shared_request(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    seen: list[object] = []
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda request: (
            seen.append(request)
            or WorktreeResult(
                Path(request.source_path),
                Path(request.target_path),
                request.branch_name,
            )
        ),
    )
    target = tmp_path / "selected-target"

    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "create_worktree",
            {
                "source_directory": str(tmp_path),
                "branch_name": "feature/topic",
                "branch_mode": "new",
                "target_path": str(target),
            },
        )

    assert seen[0].target_path == target
    assert seen[0].interaction is None
    assert seen[0].preparation == "none"
    # The wire payload stays the two-field receipt in generic mode; the
    # client-model ``data`` additionally materializes optional schema
    # fields as None, so assert on structured content.
    assert result.structured_content == {
        "target_path": str(target),
        "branch_name": "feature/topic",
    }


@pytest.mark.asyncio
async def test_mcp_tool_rejects_missing_explicit_target() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(ToolError):
            await client.call_tool(
                "create_worktree",
                {
                    "source_directory": "/tmp",
                    "branch_name": "feature",
                    "branch_mode": "new",
                },
            )


@pytest.mark.asyncio
async def test_mcp_reports_surviving_worktree_recovery_information(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = "/tmp/surviving-target"
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda _: (_ for _ in ()).throw(
            WorktreeError(
                f"Git created a worktree at {target}, but verification failed; "
                "inspect it with `git worktree list` and recover it manually."
            )
        ),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(ToolError, match="created a worktree") as error:
            await client.call_tool(
                "create_worktree",
                {
                    "source_directory": "/tmp/source",
                    "branch_name": "feature",
                    "branch_mode": "new",
                    "target_path": target,
                },
            )
    assert target in str(error.value)
    assert "recover it manually" in str(error.value)
