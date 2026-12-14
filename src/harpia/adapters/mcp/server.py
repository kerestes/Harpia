"""FastMCP server entrypoint for Harpia.

MCP tools translate structured tool arguments into the same typed requests used
by the other adapters. Protocol output stays on stdout and diagnostics stay on
stderr.
"""

from __future__ import annotations

from harpia.logging import log_process_start

from .findings import register_findings
from .implement_stack import register_implement_stack
from .runtime import mcp
from .skills import register_skills
from .status_catalog import register_status_catalog
from .task_authoring import register_task_authoring
from .task_finalization import register_task_finalization
from .worktree import register_worktree

__all__ = ["main", "mcp"]

register_status_catalog(mcp)
register_implement_stack(mcp)
register_worktree(mcp)
register_task_authoring(mcp)
register_findings(mcp)
register_task_finalization(mcp)
register_skills(mcp)


def main() -> None:
    """Run the MCP server using stdio transport."""

    from harpia.logging import configure_logging

    logger = configure_logging()
    log_process_start(logger, "MCP server")
    mcp.run(transport="stdio")
