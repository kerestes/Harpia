"""FastMCP runtime instance and validation-error middleware for Harpia."""

from __future__ import annotations

import logging
import os
from collections.abc import Mapping
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as FastMCPValidationError
from fastmcp.server.middleware import Middleware, MiddlewareContext

from harpia.decider import runtime as decider_runtime
from harpia.decider.factory import DecisionUnavailableError
from harpia.decider.service import DecisionService
from harpia.engine import dispatcher
from harpia.engine.requests import COMPATIBILITY_CATEGORIES


def _log_tool_event(level: int, state: str, name: str) -> None:
    try:
        logging.getLogger("harpia").log(
            level, "MCP tool %s %s pid=%s", name, state, os.getpid()
        )
    except Exception:
        return


class _ValidationErrorBoundary(Middleware):
    """Keep framework validation diagnostics out of the MCP contract."""

    async def on_call_tool(self, context: MiddlewareContext, call_next: Any) -> Any:
        name = getattr(getattr(context, "message", None), "name", "")
        if name not in {
            "harpia_status",
            "list_agents",
            "materialize_agent",
            "create_worktree",
            "decide_stack",
            "implement_stack",
            "check_stack_compatibility",
            "list_stack_catalog",
            "sign_task",
            "select_gates",
            "resolve_reviewer_models",
            "harpia_review_findings",
            "resume_findings",
            "promote_task",
            "search_past_tasks",
            "search_skills",
            "load_skill",
            "list_skills",
            "bind_skills",
            "implementation_triage",
        }:
            name = "MCP tool"
        _log_tool_event(logging.INFO, "started", name)
        try:
            result = await call_next(context)
        except FastMCPValidationError:
            _log_tool_event(logging.WARNING, "failed", name)
            if name == "check_stack_compatibility":
                arguments = getattr(
                    getattr(context, "message", None), "arguments", None
                )
                if isinstance(arguments, Mapping) and (
                    not isinstance(arguments.get("category"), str)
                    or arguments.get("category") not in COMPATIBILITY_CATEGORIES
                ):
                    raise ToolError(
                        "Invalid check_stack_compatibility arguments: category must be "
                        "one of language, framework, storage, frontend_technology"
                    ) from None
                raise ToolError("Invalid check_stack_compatibility arguments") from None
            if name == "MCP tool":
                raise ToolError("Invalid MCP tool arguments") from None
            raise ToolError(f"Invalid {name} arguments") from None
        except Exception:
            _log_tool_event(logging.WARNING, "failed", name)
            raise
        _log_tool_event(logging.INFO, "completed", name)
        return result


mcp = FastMCP("Harpia", middleware=[_ValidationErrorBoundary()])


def _decision_service() -> DecisionService | None:
    """Resolve the MCP process cache without changing generic dispatch."""

    try:
        return decider_runtime.get_decision_service()
    except DecisionUnavailableError:
        return None
    except Exception:
        return None


def _dispatch_decision(request: object) -> Any:
    return dispatcher.dispatch(request, service=_decision_service())
