"""Task promotion and past-task search MCP tools, schemas, and translators."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import StrictInt

from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.engine import dispatcher
from harpia.engine.requests import PromoteTaskRequest, SearchPastTasksRequest
from harpia.engine.use_cases.promote_task import PromoteTaskError
from harpia.engine.use_cases.search_past_tasks import SearchPastTasksError

from .contracts import PromoteTaskInput, SearchPastTasksInput
from .runtime import _dispatch_decision

_PROMOTE_TASK_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "outcome": {"type": "string", "enum": ["created", "identical"]},
        "task_id": {"type": "string"},
        "family_id": {"type": "string"},
        "instance_id": {"type": "string"},
        "resolved_root": {"type": "string"},
        "archived_task_path": {"type": "string"},
        "findings_bundle_path": {"type": ["string", "null"]},
        "header_sha256": {"type": "string"},
        "archived_task_sha256": {"type": "string"},
        "status": {"type": "string", "enum": ["promoted", "deprecated"]},
        "archive_date": {"type": "string"},
        "participants": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "outcome",
        "task_id",
        "family_id",
        "instance_id",
        "resolved_root",
        "archived_task_path",
        "findings_bundle_path",
        "header_sha256",
        "archived_task_sha256",
        "status",
        "archive_date",
        "participants",
    ],
    "additionalProperties": False,
}

_SEARCH_PAST_TASKS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "family_id": {"type": "string"},
        "instance_id": {"type": "string"},
        "resolved_root": {"type": "string"},
        "scope_applied": {"type": "string", "enum": ["instance"]},
        "diagnostics": {"type": "array", "items": {"type": "string"}},
        "keyword_match_counts": {
            "type": "object",
            "additionalProperties": {"type": "integer"},
        },
        "scanned_count": {"type": "integer"},
        "skipped_count": {"type": "integer"},
        "matched_count": {"type": "integer"},
        "evaluated_count": {"type": "integer"},
        "relevant_count": {"type": "integer"},
        "returned_count": {"type": "integer"},
        "truncated_evaluated": {"type": "boolean"},
        "has_more": {"type": "boolean"},
        "next_offset": {"type": ["integer", "null"]},
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "rank": {"type": "integer"},
                    "task_id": {"type": "string"},
                    "date": {"type": "string"},
                    "status": {"type": "string"},
                    "module": {"type": "string"},
                    "objective": {"type": "string"},
                    "scope_summary": {"type": "string"},
                    "keywords": {"type": "array", "items": {"type": "string"}},
                    "result_summary": {"type": ["string", "null"]},
                    "verification_summary": {"type": ["string", "null"]},
                    "family_id": {"type": "string"},
                    "instance_id": {"type": "string"},
                    "archive_path": {"type": "string"},
                    "match_tier": {
                        "type": "string",
                        "enum": ["header_keywords", "header", "body"],
                    },
                    "matched_keywords": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "total_occurrences": {"type": "integer"},
                    "rank_mode": {
                        "type": "string",
                        "enum": ["decider", "keyword"],
                    },
                    "relevance_choice": {"type": ["string", "null"]},
                    "relevance_probability": {"type": ["number", "null"]},
                },
                "required": [
                    "rank",
                    "task_id",
                    "date",
                    "status",
                    "module",
                    "objective",
                    "scope_summary",
                    "keywords",
                    "result_summary",
                    "verification_summary",
                    "family_id",
                    "instance_id",
                    "archive_path",
                    "match_tier",
                    "matched_keywords",
                    "total_occurrences",
                    "rank_mode",
                    "relevance_choice",
                    "relevance_probability",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "family_id",
        "instance_id",
        "resolved_root",
        "scope_applied",
        "diagnostics",
        "keyword_match_counts",
        "scanned_count",
        "skipped_count",
        "matched_count",
        "evaluated_count",
        "relevant_count",
        "returned_count",
        "truncated_evaluated",
        "has_more",
        "next_offset",
        "results",
    ],
    "additionalProperties": False,
}


def to_promote_task_request(arguments: PromoteTaskInput) -> PromoteTaskRequest:
    """Translate declared finalization into the shared promote request.

    No path or task id is accepted from the caller except the optional
    validated ``task_id`` lookup key, which is used only to recover the
    receipt after the source task has been archived.
    """

    from harpia.tasks.signing import TaskStatus

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.status, str) or arguments.status not in {
        "promoted",
        "deprecated",
    }:
        raise ValueError("status is invalid")
    if not isinstance(arguments.result_summary, str):
        raise ValueError("result_summary is invalid")
    if not isinstance(arguments.verification_summary, str):
        raise ValueError("verification_summary is invalid")
    if arguments.replacement_task is not None and not isinstance(
        arguments.replacement_task, str
    ):
        raise ValueError("replacement_task is invalid")
    task_id: str | None = None
    if arguments.task_id is not None:
        if not isinstance(arguments.task_id, str) or not arguments.task_id.strip():
            raise ValueError("task_id is invalid")
        task_id = arguments.task_id.strip()
        if (
            len(task_id) > 128
            or ".." in task_id
            or task_id.endswith(".")
            or any(character.isspace() for character in task_id)
            or "/" in task_id
            or "\\" in task_id
        ):
            raise ValueError("task_id is invalid")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return PromoteTaskRequest(
        directory=directory,
        status=cast(TaskStatus, arguments.status),
        result_summary=arguments.result_summary,
        verification_summary=arguments.verification_summary,
        replacement_task=arguments.replacement_task,
        task_id=task_id,
    )


def promote_task_payload(result: object) -> dict[str, Any]:
    """Present the compact promote_task receipt."""
    from harpia.engine.use_cases.promote_task import PromoteTaskResult

    if not isinstance(result, PromoteTaskResult):
        raise ValueError("unexpected promote-task result")
    return {
        "outcome": result.outcome,
        "task_id": result.task_id,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "archived_task_path": str(result.archived_task_path),
        "findings_bundle_path": (
            str(result.findings_bundle_path)
            if result.findings_bundle_path is not None
            else None
        ),
        "header_sha256": result.header_sha256,
        "archived_task_sha256": result.archived_task_sha256,
        "status": result.status,
        "archive_date": result.archive_date,
        "participants": list(result.participants),
    }


def to_search_past_tasks_request(
    arguments: SearchPastTasksInput,
) -> SearchPastTasksRequest:
    """Translate past-task search arguments, rejecting invalid input early.

    Keywords are required, normalized by strip+casefold with
    order-preserving dedupe.  ``limit`` must be a true int in 1..50 and
    ``offset`` a true int >= 0; booleans are not accepted as integers.
    """

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    if not isinstance(arguments.question, str) or not arguments.question.strip():
        raise ValueError("question must not be blank")
    keywords = arguments.keywords
    if (
        keywords is None
        or isinstance(keywords, (str, bytes))
        or not isinstance(keywords, (list, tuple))
        or not keywords
    ):
        raise ValueError("keywords must not be empty")
    normalized: list[str] = []
    seen: set[str] = set()
    for keyword in keywords:
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("keywords must not contain blank values")
        folded = keyword.strip().casefold()
        if folded not in seen:
            seen.add(folded)
            normalized.append(folded)
    if not normalized:
        raise ValueError("keywords must not be empty")
    limit = arguments.limit
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit must be an integer in 1..50")
    offset = arguments.offset
    if type(offset) is not int or offset < 0:
        raise ValueError("offset must be a non-negative integer")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return SearchPastTasksRequest(
        directory=directory,
        question=arguments.question,
        keywords=tuple(normalized),
        limit=limit,
        offset=offset,
    )


def search_past_tasks_payload(result: object) -> dict[str, Any]:
    """Present a bounded, tier-ordered page of past-task search results."""

    from harpia.engine.use_cases.search_past_tasks import SearchPastTasksResult

    if not isinstance(result, SearchPastTasksResult):
        raise ValueError("unexpected past-task search result")
    return {
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "scope_applied": result.scope_applied,
        "diagnostics": list(result.diagnostics),
        "keyword_match_counts": dict(result.keyword_match_counts),
        "scanned_count": result.scanned_count,
        "skipped_count": result.skipped_count,
        "matched_count": result.matched_count,
        "evaluated_count": result.evaluated_count,
        "relevant_count": result.relevant_count,
        "returned_count": result.returned_count,
        "truncated_evaluated": result.truncated_evaluated,
        "has_more": result.has_more,
        "next_offset": result.next_offset,
        "results": [
            {
                "rank": item.rank,
                "task_id": item.task_id,
                "date": item.date,
                "status": item.status,
                "module": item.module,
                "objective": item.objective,
                "scope_summary": item.scope_summary,
                "keywords": list(item.keywords),
                "result_summary": item.result_summary,
                "verification_summary": item.verification_summary,
                "family_id": item.family_id,
                "instance_id": item.instance_id,
                "archive_path": str(item.archive_path),
                "match_tier": item.match_tier,
                "matched_keywords": list(item.matched_keywords),
                "total_occurrences": item.total_occurrences,
                "rank_mode": item.rank_mode,
                "relevance_choice": item.relevance_choice,
                "relevance_probability": item.relevance_probability,
            }
            for item in result.results
        ],
    }


def promote_task(
    directory: str,
    status: str,
    result_summary: str,
    verification_summary: str,
    replacement_task: str | None = None,
    task_id: str | None = None,
) -> dict[str, Any]:
    """Instance-bound: archive the signed current task and findings bundle.

    Resolves ``directory`` to its exact local Harpia instance and archives
    ``.harpia/tasks/current.md`` (finalized header plus verbatim body) and
    any findings bundle present under ``past/``, removing the sources only
    after verified copies exist.  The tool validates no participants and
    never approves a task: any participant echo on the receipt is
    informational only, derived from bundle filenames actually present, and
    a missing or empty bundle never blocks promotion.  ``status`` must be
    ``promoted`` or ``deprecated`` (deprecated requires
    ``replacement_task``) and records declared operator disposition relayed
    by the caller; it is not authenticated identity.  The optional
    ``task_id`` is a validated lookup key used only to recover the receipt
    after the source task has been archived; it is never a path.  No central
    coordination index is read, written, or required.
    """
    try:
        request = to_promote_task_request(
            PromoteTaskInput(
                directory,
                status,
                result_summary,
                verification_summary,
                replacement_task,
                task_id,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid promote_task arguments") from None
    try:
        return promote_task_payload(dispatcher.dispatch(request))
    except PromoteTaskError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError("Unable to promote task for the supplied directory") from None
    except ValueError:
        raise ToolError("Invalid promote_task arguments") from None
    except Exception:
        raise ToolError("Task promotion is temporarily unavailable") from None


def search_past_tasks(
    directory: str,
    question: str,
    keywords: list[str],
    limit: StrictInt = 10,
    offset: StrictInt = 0,
) -> dict[str, Any]:
    """Instance-bound, read-only: search the exact instance's past tasks.

    The directory resolves to its exact local Harpia instance; only the
    direct strict version-2 ``.md`` children of that instance's
    ``.harpia/tasks/past/`` are searched (no family or sibling expansion
    and no coordination-index read).  ``keywords`` are required and
    ``question`` must be a specific standalone question about prior work.
    Candidates are ranked in bounded decider lots against header metadata
    only (never body text); when no provider is available or the decider
    fails, the result degrades to deterministic keyword order labeled
    ``decider_unavailable`` instead of a tool error.  One bounded page is
    returned (``limit`` 1..50 with ``offset`` pagination).
    """
    try:
        request = to_search_past_tasks_request(
            SearchPastTasksInput(directory, question, keywords, limit, offset)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid search_past_tasks arguments") from None
    try:
        result = _dispatch_decision(request)
    except SearchPastTasksError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to search past tasks for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError("Invalid search_past_tasks arguments") from None
    except Exception:
        raise ToolError("Past-task search is temporarily unavailable") from None
    try:
        return search_past_tasks_payload(result)
    except Exception:
        raise ToolError("Unable to present past-task search results") from None


def register_task_finalization(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_PROMOTE_TASK_OUTPUT_SCHEMA)(promote_task)
    mcp.tool(output_schema=_SEARCH_PAST_TASKS_OUTPUT_SCHEMA)(search_past_tasks)
