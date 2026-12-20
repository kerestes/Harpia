"""FastMCP server composition root."""

from __future__ import annotations

from harpia.logging import log_process_start

from .agents import register_agents
from .findings import register_findings
from .implement_stack import register_implement_stack
from .implementation_triage import register_implementation_triage
from .runtime import mcp
from .skill_binding import register_skill_binding
from .skills import register_skills
from .status_catalog import register_status_catalog
from .task_authoring import register_task_authoring
from .task_finalization import register_task_finalization
from .worktree import register_worktree

__all__ = ["main", "mcp"]

register_status_catalog(mcp)
register_agents(mcp)
register_implement_stack(mcp)
register_worktree(mcp)
register_task_authoring(mcp)
register_findings(mcp)
register_task_finalization(mcp)
register_skills(mcp)
register_skill_binding(mcp)
register_implementation_triage(mcp)


def main() -> None:
    """Run the MCP server using stdio transport."""
    from harpia.logging import configure_logging

    logger = configure_logging()
    log_process_start(logger, "MCP server")
    mcp.run(transport="stdio")
