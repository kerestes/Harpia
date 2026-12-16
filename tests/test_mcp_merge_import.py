"""MCP composition remains importable against the current engine contracts."""

import subprocess
import sys


def test_mcp_server_imports_with_current_engine_contracts() -> None:
    result = subprocess.run(
        [sys.executable, "-c", "import harpia.adapters.mcp.server"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
