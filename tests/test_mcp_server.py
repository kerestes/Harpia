import pytest
from fastmcp import Client

from harpia import __version__
from harpia.adapters.mcp.server import get_status, mcp


def test_status_tool_reports_scaffold_state() -> None:
    assert get_status() == {
        "name": "harpia",
        "version": __version__,
        "status": "scaffold",
    }


@pytest.mark.asyncio
async def test_mcp_status_tool_is_callable_over_in_memory_transport() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool("harpia_status", {})

    assert result.data == {
        "name": "harpia",
        "version": __version__,
        "status": "scaffold",
    }
