"""Worktree creation MCP tool, schema, and translator."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal, cast

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.engine import dispatcher
from harpia.engine.requests import CreateWorktreeRequest
from harpia.engine.use_cases.create_worktree import WorktreeError

from .contracts import CreateWorktreeInput

_WORKTREE_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "target_path": {"type": "string"},
        "branch_name": {"type": "string"},
        "preparation": {"type": "string"},
        "family_id": {"type": "string"},
        "instance_id": {"type": "string"},
        "derived_from_instance_id": {"type": "string"},
        "harness": {"type": "string"},
        "coordination": {"type": "string"},
        "coordination_diagnostic": {"type": "string"},
    },
    "required": ["target_path", "branch_name"],
    "additionalProperties": False,
}


def to_create_worktree_request(
    arguments: CreateWorktreeInput,
) -> CreateWorktreeRequest:
    """Translate the caller-confirmed MCP target to the shared request."""
    if (
        not isinstance(arguments.source_directory, str)
        or not arguments.source_directory.strip()
    ):
        raise ValueError("source_directory must not be blank")
    if not isinstance(arguments.branch_name, str) or not arguments.branch_name:
        raise ValueError("branch_name must not be blank")
    if arguments.branch_mode not in {"new", "existing"}:
        raise ValueError("branch_mode must be new or existing")
    if not isinstance(arguments.target_path, str) or not arguments.target_path.strip():
        raise ValueError("target_path must not be blank")
    preparation = getattr(arguments, "preparation", "none")
    if preparation not in {"none", "recreate", "copy"}:
        raise ValueError("preparation must be none, recreate, or copy")
    try:
        source = Path(arguments.source_directory).expanduser()
        target = Path(arguments.target_path)
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("worktree path is invalid") from None
    if not target.is_absolute():
        raise ValueError("target_path must be absolute")
    return CreateWorktreeRequest(
        source_path=source,
        branch_name=arguments.branch_name,
        branch_mode=arguments.branch_mode,
        target_path=target,
        preparation=cast(Any, preparation),
    )


def create_worktree_payload(result: object) -> dict[str, object]:
    """Present the compact worktree receipt defined for MCP callers."""
    from harpia.engine.use_cases.create_worktree import WorktreeResult

    if not isinstance(result, WorktreeResult):
        raise ValueError("unexpected worktree result")
    payload: dict[str, object] = {
        "target_path": str(result.target_path),
        "branch_name": result.branch_name,
    }
    if result.preparation != "none":
        payload["preparation"] = result.preparation
        payload["family_id"] = result.family_id
        payload["instance_id"] = result.instance_id
        payload["derived_from_instance_id"] = result.derived_from_instance_id
        payload["harness"] = result.harness
        payload["coordination"] = result.coordination
        if result.coordination_diagnostic is not None:
            payload["coordination_diagnostic"] = result.coordination_diagnostic
    return payload


def create_worktree(
    source_directory: str,
    branch_name: str,
    branch_mode: Literal["new", "existing"],
    target_path: str,
    preparation: Literal["none", "recreate", "copy"] = "none",
) -> dict[str, object]:
    """Create a Git worktree at the caller-confirmed explicit target path."""
    try:
        request = to_create_worktree_request(
            CreateWorktreeInput(
                source_directory,
                branch_name,
                branch_mode,
                target_path,
                preparation,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid create_worktree arguments") from None
    try:
        return create_worktree_payload(dispatcher.dispatch(request))
    except WorktreeError as exc:
        raise ToolError(str(exc)) from None
    except ValueError:
        raise ToolError("Unable to create the requested worktree") from None
    except Exception:
        raise ToolError("Worktree creation is temporarily unavailable") from None


def register_worktree(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_WORKTREE_OUTPUT_SCHEMA)(create_worktree)
