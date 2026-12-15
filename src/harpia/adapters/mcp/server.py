"""FastMCP server entrypoint for Harpia.

MCP tools translate structured tool arguments into the same typed requests used
by the other adapters. Protocol output stays on stdout and diagnostics stay on
stderr.
"""

from __future__ import annotations

import logging
import os
import re
from collections.abc import Mapping
from typing import Any, Literal

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as FastMCPValidationError
from fastmcp.server.middleware import Middleware, MiddlewareContext
from pydantic import StrictBool, StrictInt

from harpia import __version__
from harpia.config.global_config import GlobalConfigError
from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.decider import runtime
from harpia.decider.factory import DecisionUnavailableError
from harpia.decider.service import DecisionService
from harpia.engine import dispatcher
from harpia.engine.requests import (
    COMPATIBILITY_CATEGORIES,
    CompatibilityCategory,
    ListStackCatalogRequest,
)
from harpia.engine.use_cases.create_worktree import WorktreeError
from harpia.engine.use_cases.implement_stack import MissingEffectiveRecipientError
from harpia.engine.use_cases.promote_task import PromoteTaskError
from harpia.engine.use_cases.resolve_reviewer_models import (
    ReviewerModelResolutionError,
)
from harpia.engine.use_cases.resume_findings import ResumeFindingsError
from harpia.engine.use_cases.review_findings import ParticipantSubmissionError
from harpia.engine.use_cases.search_past_tasks import SearchPastTasksError
from harpia.engine.use_cases.sign_task import SignTaskError
from harpia.logging import log_process_start
from harpia.skills.planning import StackDependencyError

from .contracts import (
    BindSkillsInput,
    CheckStackCompatibilityInput,
    CreateWorktreeInput,
    DecideStackInput,
    ImplementStackInput,
    ListSkillsInput,
    LoadSkillInput,
    PromoteTaskInput,
    ResolveReviewerModelsInput,
    ResumeFindingsInput,
    ReviewFindingsInput,
    SearchPastTasksInput,
    SearchSkillsInput,
    SelectGatesInput,
    SignTaskInput,
)
from .translator import (
    ParticipantFindingValidationError,
    bind_skills_payload,
    compatibility_result_payload,
    create_worktree_payload,
    gate_selection_payload,
    implement_stack_payload,
    list_skills_payload,
    list_stack_catalog_payload,
    load_skill_payload,
    promote_task_payload,
    resolve_reviewer_models_payload,
    result_payload,
    resume_findings_payload,
    review_findings_payload,
    search_past_tasks_payload,
    search_skills_payload,
    task_signature_payload,
    to_bind_skills_request,
    to_check_stack_compatibility_request,
    to_create_worktree_request,
    to_implement_stack_request,
    to_list_skills_request,
    to_load_skill_request,
    to_promote_task_request,
    to_request,
    to_resolve_reviewer_models_request,
    to_resume_findings_request,
    to_review_findings_request,
    to_search_past_tasks_request,
    to_search_skills_request,
    to_select_gates_request,
    to_sign_task_request,
)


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
                category_concern = False
                if isinstance(arguments, Mapping):
                    category = arguments.get("category")
                    category_concern = (
                        not isinstance(category, str)
                        or category not in COMPATIBILITY_CATEGORIES
                    )
                if category_concern:
                    raise ToolError(
                        "Invalid check_stack_compatibility arguments: category must be "
                        "one of language, framework, storage, "
                        "frontend_technology"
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

_SEARCH_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                },
                "required": ["id", "name", "description"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["skills"],
    "additionalProperties": False,
}

_LOAD_SKILL_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "name": {"type": "string"},
        "description": {"type": "string"},
        "classification": {"type": "string"},
        "activations": {"type": "array", "items": {"type": "string"}},
        "body": {"type": "string"},
    },
    "required": ["id", "name", "description", "classification", "activations", "body"],
    "additionalProperties": False,
}

_LIST_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "classification": {
                        "type": "string",
                        "enum": ["identity", "definition", "contextual"],
                    },
                    "activations": {"type": "array", "items": {"type": "string"}},
                    "compatible_roles": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "applicability": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "entity": {"type": "string"},
                                "category": {"type": "string"},
                                "data_category": {"type": "string"},
                            },
                            "additionalProperties": False,
                        },
                    },
                    "dependencies": {"type": "array", "items": {"type": "string"}},
                    "conflicts": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "id",
                    "name",
                    "description",
                    "classification",
                    "activations",
                    "compatible_roles",
                    "applicability",
                    "dependencies",
                    "conflicts",
                ],
                "additionalProperties": False,
            },
        }
    },
    "required": ["skills"],
    "additionalProperties": False,
}

_BIND_SKILLS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "agent_id": {"type": "string"},
        "skill_ids": {"type": "array", "items": {"type": "string"}},
        "created_files": {"type": "array", "items": {"type": "string"}},
        "preserved_files": {"type": "array", "items": {"type": "string"}},
        "restart_harness": {"type": "boolean"},
        "next_agent": {"type": "string", "enum": ["architect"]},
        "handoff": {"type": "string"},
        "family_id": {"type": ["string", "null"]},
        "instance_id": {"type": ["string", "null"]},
        "resolved_root": {"type": ["string", "null"]},
    },
    "required": [
        "agent_id",
        "skill_ids",
        "created_files",
        "preserved_files",
        "restart_harness",
        "next_agent",
        "handoff",
        "family_id",
        "instance_id",
        "resolved_root",
    ],
    "additionalProperties": False,
}


_PROPOSAL_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "label": {"type": "string"},
        "score": {"type": ["number", "null"]},
    },
    "required": ["id", "label", "score"],
    "additionalProperties": False,
}
_DECISION_PROPERTIES: dict[str, Any] = {
    "model": {"type": "string"},
    "probabilities": {"type": "object", "additionalProperties": {"type": "number"}},
    "duration": {"type": ["number", "null"]},
    "confidence": {"type": ["number", "null"]},
    "legend": {"type": ["object", "null"], "additionalProperties": {"type": "string"}},
    "total_duration": {"type": ["number", "null"]},
    "eval_duration": {"type": ["number", "null"]},
    "prompt_tokens": {"type": ["integer", "null"]},
    "output_tokens": {"type": ["integer", "null"]},
}
_DECISION_SCHEMA: dict[str, Any] = {
    "oneOf": [
        {
            "type": "object",
            "properties": {**_DECISION_PROPERTIES, field: {"type": kind}},
            "required": [*_DECISION_PROPERTIES, field],
            "additionalProperties": False,
        }
        for field, kind in (
            ("choice", "string"),
            ("score", "number"),
            ("noul", "number"),
        )
    ]
}
_STACK_DECISION_PROPERTIES: dict[str, Any] = {
    **{
        name: {"type": "array", "items": _PROPOSAL_SCHEMA}
        for name in (
            "backend_languages",
            "backend_frameworks",
            "frontend_technologies",
            "storage_technologies",
        )
    },
    "evidence": {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "question_id": {"type": "string"},
                "decision": _DECISION_SCHEMA,
                "candidate_id": {"type": ["string", "null"]},
            },
            "required": ["question_id", "decision", "candidate_id"],
            "additionalProperties": False,
        },
    },
    **{
        name: {"type": "array", "items": {"type": "string"}}
        for name in ("missing_information", "next_questions")
    },
}
_STACK_DECISION_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": _STACK_DECISION_PROPERTIES,
    "required": list(_STACK_DECISION_PROPERTIES),
    "additionalProperties": False,
}
_STACK_IMPLEMENT_PROPERTIES: dict[str, Any] = {
    **{
        name: {"type": "array", "items": {"type": "string"}}
        for name in ("agents", "skills", "created_files", "preserved_files")
    },
    **{
        name: {"type": ["string", "null"]}
        for name in (
            "family_id",
            "instance_id",
            "resolved_root",
            "coordination",
            "coordination_diagnostic",
        )
    },
}
_STACK_IMPLEMENT_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": _STACK_IMPLEMENT_PROPERTIES,
    "required": list(_STACK_IMPLEMENT_PROPERTIES),
    "additionalProperties": False,
}

_LIST_STACK_CATALOG_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "categories": {
            "type": "object",
            "properties": {
                category: {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "label": {"type": "string"},
                        },
                        "required": ["id", "label"],
                        "additionalProperties": False,
                    },
                }
                for category in (
                    "language",
                    "framework",
                    "storage",
                    "frontend_technology",
                )
            },
            "required": [
                "language",
                "framework",
                "storage",
                "frontend_technology",
            ],
            "additionalProperties": False,
        }
    },
    "required": ["categories"],
    "additionalProperties": False,
}

_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": [
                "language",
                "framework",
                "storage",
                "frontend_technology",
            ],
        },
        "name": {"type": "string"},
        "supported": {"type": "boolean"},
        "canonical_id": {"type": ["string", "null"]},
        "reason": {"type": ["string", "null"]},
        "available_ids": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "category",
        "name",
        "supported",
        "canonical_id",
        "reason",
        "available_ids",
    ],
    "additionalProperties": False,
}


_REVIEW_FINDINGS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "mode": {"type": "string", "enum": ["advisory", "participant"]},
        "status": {"type": "string"},
        "participant_id": {"type": ["string", "null"]},
        "task_id": {"type": ["string", "null"]},
        "family_id": {"type": ["string", "null"]},
        "instance_id": {"type": ["string", "null"]},
        "resolved_root": {"type": ["string", "null"]},
        "report_path": {"type": ["string", "null"]},
        "submission_sha256": {"type": ["string", "null"]},
        "outcome": {"type": ["string", "null"]},
        "finding_count": {"type": ["integer", "null"]},
        "finding_results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": ["string", "null"]},
                    "position": {"type": "integer"},
                    "original_content": {"type": "string"},
                    "content_references": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "status": {"type": "string"},
                    "alerts": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "type": {"type": "string"},
                                "dimension": {"type": "string"},
                                "requested_check": {"type": "string"},
                            },
                            "required": ["type", "dimension", "requested_check"],
                            "additionalProperties": False,
                        },
                    },
                    "dimensions": {
                        "type": "object",
                        "properties": {
                            name: {
                                "type": "object",
                                "properties": {
                                    "choice": {"type": "string"},
                                    "probabilities": {
                                        "type": "object",
                                        "additionalProperties": {"type": "number"},
                                    },
                                    "dominant_probability": {"type": "number"},
                                    "margin": {"type": "number"},
                                },
                                "required": [
                                    "choice",
                                    "probabilities",
                                    "dominant_probability",
                                    "margin",
                                ],
                                "additionalProperties": False,
                            }
                            for name in (
                                "evidence_relation",
                                "scope_relation",
                                "reachability",
                                "solution_proportionality",
                                "criterion_relation",
                            )
                        },
                        "additionalProperties": False,
                    },
                    "diagnostics": {"type": "array", "items": {"type": "string"}},
                    "automatic_correction": {"type": "boolean"},
                    "automatic_promotion": {"type": "boolean"},
                    "model": {"type": ["string", "null"]},
                    "latency_ms": {"type": ["number", "null"]},
                    "timings": {
                        "type": ["object", "null"],
                        "properties": {
                            "total_duration": {"type": "number"},
                            "eval_duration": {"type": "number"},
                        },
                        "additionalProperties": False,
                    },
                    "token_usage": {
                        "type": ["object", "null"],
                        "properties": {
                            "input": {"type": "integer"},
                            "output": {"type": "integer"},
                        },
                        "additionalProperties": False,
                    },
                },
                "required": [
                    "finding_id",
                    "position",
                    "original_content",
                    "content_references",
                    "status",
                    "alerts",
                    "dimensions",
                    "diagnostics",
                    "automatic_correction",
                    "automatic_promotion",
                    "model",
                    "latency_ms",
                    "token_usage",
                    "timings",
                ],
                "additionalProperties": False,
            },
        },
        "original_findings_preserved": {"type": "boolean"},
        "automatic_correction": {"type": "boolean"},
        "automatic_promotion": {"type": "boolean"},
    },
    "required": [
        "mode",
        "status",
        "automatic_correction",
        "automatic_promotion",
    ],
    "additionalProperties": False,
}


def _review_findings_mode_branch(
    mode: str, fields: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    """Build one closed, mode-discriminated branch of the union schema."""

    properties: dict[str, Any] = {"mode": {"const": mode}}
    properties.update(fields)
    return {
        "type": "object",
        "properties": properties,
        "required": ["mode", *fields],
        "additionalProperties": False,
    }


# Mode-specific enforcement on top of the shared top-level properties:
# the advisory branch requires its full payload fields and the participant
# branch requires its non-null receipt fields, so incomplete or hybrid
# payloads validate under neither branch.
_REVIEW_FINDINGS_OUTPUT_SCHEMA["anyOf"] = [
    _review_findings_mode_branch(
        "advisory",
        {
            "status": {"type": "string"},
            "finding_results": _REVIEW_FINDINGS_OUTPUT_SCHEMA["properties"][
                "finding_results"
            ],
            "original_findings_preserved": {"type": "boolean"},
            "automatic_correction": {"type": "boolean"},
            "automatic_promotion": {"type": "boolean"},
        },
    ),
    _review_findings_mode_branch(
        "participant",
        {
            "status": {"type": "string"},
            "participant_id": {"type": "string"},
            "task_id": {"type": "string"},
            "family_id": {"type": "string"},
            "instance_id": {"type": "string"},
            "resolved_root": {"type": "string"},
            "report_path": {"type": "string"},
            "submission_sha256": {"type": "string"},
            "outcome": {"type": "string"},
            "finding_count": {"type": "integer"},
            "automatic_correction": {"type": "boolean"},
            "automatic_promotion": {"type": "boolean"},
        },
    ),
]


_RESUME_FINDINGS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "task_id": {"type": "string"},
        "family_id": {"type": "string"},
        "instance_id": {"type": "string"},
        "resolved_root": {"type": "string"},
        "participants": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "participant_id": {"type": "string"},
                    "report_path": {"type": "string"},
                    "submission_sha256": {"type": "string"},
                    "findings": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "level": {"type": "string"},
                                "position": {"type": "integer"},
                                "summary": {"type": "string"},
                                "cause": {"type": "string"},
                                "impact": {"type": "string"},
                                "potential_solution": {"type": "string"},
                                "references": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                },
                                "system_one_review": {
                                    "type": "object",
                                    "properties": {
                                        "status": {"type": "string"},
                                        "disposition": {"type": "string"},
                                        "triage": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                        "alerts": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                        "diagnostics": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                    },
                                    "required": [
                                        "status",
                                        "disposition",
                                        "triage",
                                        "alerts",
                                        "diagnostics",
                                    ],
                                    "additionalProperties": False,
                                },
                            },
                            "required": [
                                "id",
                                "level",
                                "position",
                                "summary",
                                "cause",
                                "impact",
                                "potential_solution",
                                "references",
                                "system_one_review",
                            ],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": [
                    "participant_id",
                    "report_path",
                    "submission_sha256",
                    "findings",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "task_id",
        "family_id",
        "instance_id",
        "resolved_root",
        "participants",
    ],
    "additionalProperties": False,
}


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


_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "harness": {
            "type": "string",
            "enum": ["OpenCode", "Claude Code", "Codex"],
        },
        "semantics": {"type": "string", "enum": ["distinct", "shared", "none"]},
        "materialized_drift": {"type": "boolean"},
        "family_id": {"type": "string"},
        "instance_id": {"type": "string"},
        "resolved_root": {"type": "string"},
        "slots": {
            "type": "array",
            "minItems": 2,
            "maxItems": 2,
            "items": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "string",
                        "enum": ["reviewer", "reviewer-2"],
                    },
                    "model": {"type": ["string", "null"]},
                    "source": {
                        "type": "string",
                        "enum": ["project", "installation", "none"],
                    },
                    "materialized_model": {"type": ["string", "null"]},
                    "materialized_status": {
                        "type": "string",
                        "enum": [
                            "matched",
                            "drifted",
                            "model_absent",
                            "absent",
                            "unparseable",
                        ],
                    },
                },
                "required": [
                    "agent_id",
                    "model",
                    "source",
                    "materialized_model",
                    "materialized_status",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": [
        "harness",
        "semantics",
        "materialized_drift",
        "family_id",
        "instance_id",
        "resolved_root",
        "slots",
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


def get_status() -> dict[str, str]:
    """Return the scaffold status without protocol-specific formatting."""

    return {"name": "harpia", "version": __version__, "status": "scaffold"}


def _decision_service() -> DecisionService | None:
    """Resolve the MCP process cache without changing generic dispatch."""

    try:
        return runtime.get_decision_service()
    except DecisionUnavailableError:
        return None
    except Exception:
        return None


def _dispatch_decision(request: object) -> Any:
    return dispatcher.dispatch(request, service=_decision_service())


@mcp.tool()
def harpia_status() -> dict[str, str]:
    """Return the installed Harpia version and scaffold status."""

    return get_status()


@mcp.tool(output_schema=_STACK_DECISION_OUTPUT_SCHEMA)
def decide_stack(description: str) -> dict[str, Any]:
    """Project-independent: propose technologies from a description only.

    No project directory, local Harpia instance, or central registration is
    required or consulted; the catalog and global decider configuration are
    the only inputs.
    """

    try:
        request = to_request(DecideStackInput(description))
    except (TypeError, ValueError):
        raise ToolError("Invalid decide_stack arguments") from None

    try:
        try:
            result = _dispatch_decision(request)
        except DecisionUnavailableError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except GlobalConfigError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except ValueError:
            raise ToolError(
                "Unable to decide stack for the supplied description"
            ) from None
        except Exception:
            raise ToolError("Stack decision is temporarily unavailable") from None
        return result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the stack decision") from None


@mcp.tool(output_schema=_LIST_STACK_CATALOG_OUTPUT_SCHEMA)
def list_stack_catalog() -> dict[str, Any]:
    """List canonical IDs and labels in the compatibility catalog."""
    try:
        return list_stack_catalog_payload(
            dispatcher.dispatch(ListStackCatalogRequest())
        )
    except ValueError:
        raise ToolError("Unable to list the stack catalog") from None
    except Exception:
        raise ToolError("Stack catalog is temporarily unavailable") from None


@mcp.tool(output_schema=_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA)
def check_stack_compatibility(
    category: CompatibilityCategory, name: str
) -> dict[str, Any]:
    """Check one catalog technology without project or stack-combination context."""

    try:
        request = to_check_stack_compatibility_request(
            CheckStackCompatibilityInput(category, name)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid check_stack_compatibility arguments") from None

    try:
        try:
            result = dispatcher.dispatch(request)
        except ValueError:
            raise ToolError("Unable to check technology support") from None
        except Exception:
            raise ToolError("Compatibility lookup is temporarily unavailable") from None
        return compatibility_result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the technology support result") from None


@mcp.tool(output_schema=_STACK_IMPLEMENT_OUTPUT_SCHEMA)
def implement_stack(
    directory: str,
    technology_ids: list[str],
    component_agent_ids: list[str],
) -> dict[str, Any]:
    """Instance-bound: materialize agents/skills for the exact local instance.

    The directory resolves to its exact local Harpia instance and invalid
    identity is rejected before any write; all writes anchor at the
    resolved root and a sibling instance is never substituted. Central
    registration is never required; coordination is best-effort and
    reported on the receipt.
    """
    try:
        request = to_implement_stack_request(
            ImplementStackInput(
                directory,
                technology_ids,
                component_agent_ids,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid implement_stack arguments") from None
    try:
        return implement_stack_payload(dispatcher.dispatch(request))
    except StackDependencyError as exc:
        identifiers = (exc.identifier, *exc.alternatives)
        if (
            exc.kind in ("framework", "runtime")
            and exc.identifier in request.plan.technology_ids
            and len(exc.alternatives) > 0
            and all(
                isinstance(item, str)
                and re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", item)
                for item in identifiers
            )
        ):
            raise ToolError(
                f"Unable to implement the supplied stack: selected {exc.kind} "
                f"{exc.identifier} requires a selected language; "
                f"available alternatives: {', '.join(exc.alternatives)}"
            ) from None
        raise ToolError("Unable to implement the supplied stack") from None
    except MissingEffectiveRecipientError as exc:
        if (
            isinstance(exc.skill_id, str)
            and len(exc.skill_id) <= 64
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", exc.skill_id)
        ):
            raise ToolError(
                f"Skill {exc.skill_id} has no selected stack recipient"
            ) from None
        raise ToolError("Unable to implement the supplied stack") from None
    except ValueError:
        raise ToolError("Unable to implement the supplied stack") from None
    except Exception:
        raise ToolError("Stack implementation is temporarily unavailable") from None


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


@mcp.tool(output_schema=_WORKTREE_OUTPUT_SCHEMA)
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


def main() -> None:
    """Run the MCP server using stdio transport."""

    from harpia.logging import configure_logging

    logger = configure_logging()
    log_process_start(logger, "MCP server")
    mcp.run(transport="stdio")


@mcp.tool()
def sign_task(
    directory: str,
    task_id: str,
    kind: str,
    objective: str,
    scope_summary: str,
    module: str,
    origin_task: str | None = None,
    accepted_findings: list[str] | None = None,
    keywords: list[str] | None = None,
    source_path: str | None = None,
    overwrite: StrictBool = False,
) -> dict[str, Any]:
    """Instance-bound: create the exact instance's current task header.

    Resolves ``directory`` to its exact local Harpia instance and creates
    ``.harpia/tasks/current.md`` containing only the serialized signed
    header through the bounded writer; it never accepts a task body. An
    absent file is created, a file with at most 5 lines is replaced as
    empty, and byte-identical content returns an identical receipt. With
    more than 5 written lines it refuses unless ``overwrite`` is true, in
    which case the predecessor is archived verbatim first.
    ``overwrite`` records declared operator consent relayed by the caller;
    it is not authenticated caller identity. Coordination registration is
    best-effort and reported on the receipt.
    """
    try:
        request = to_sign_task_request(
            SignTaskInput(
                directory,
                task_id,
                kind,
                objective,
                scope_summary,
                module,
                origin_task,
                accepted_findings,
                keywords,
                source_path,
                overwrite,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid sign_task arguments") from None
    try:
        result = dispatcher.dispatch(request)
        return task_signature_payload(result)
    except SignTaskError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError("Unable to sign task for the supplied directory") from None
    except ValueError:
        raise ToolError("Invalid sign_task arguments") from None
    except Exception:
        raise ToolError("Task signing is temporarily unavailable") from None


@mcp.tool()
def select_gates(available_gate_ids: list[str], directory: str) -> dict[str, Any]:
    """Instance-bound: select optional gates for the exact local instance.

    The directory resolves solely to its local Harpia instance (central
    registration is not required); supplied IDs are validated against the
    canonical gate registry and the resolved family/instance/root are
    disclosed in the result.
    """
    try:
        request = to_select_gates_request(
            SelectGatesInput(available_gate_ids, directory)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid select_gates arguments") from None
    try:
        result = _dispatch_decision(request)
        return gate_selection_payload(result)
    except DecisionUnavailableError:
        raise ToolError(
            "Function unavailable: no System One provider is configured."
        ) from None
    except ValueError:
        raise ToolError("Unable to select gates for the supplied instance") from None
    except Exception:
        raise ToolError("Gate selection is temporarily unavailable") from None


@mcp.tool(output_schema=_REVIEW_FINDINGS_OUTPUT_SCHEMA)
def harpia_review_findings(
    directory: str,
    findings: list[object],
    participant_id: str | None = None,
) -> dict[str, Any]:
    """Instance-bound finding analysis; participant mode persists one report.

    Advisory mode (no ``participant_id``) analyzes findings against the
    exact local instance's signed task, writes nothing, and returns the full
    structured result. Participant mode requires one complete batch with
    mandatory fields (``id``, ``level``, ``summary``, ``cause``, ``impact``,
    ``evidence``, ``references``, ``violated_criterion``, ``detail``, and
    ``potential_solution`` per finding); validation is all-or-nothing and
    errors name only position and field. Harpia then analyzes the batch,
    persists exactly that declared participant's detailed report under the
    resolved instance's ``.harpia/tasks/findings/<task_id>/``, and returns a
    compact receipt. ``participant_id`` is declared and validated against
    the canonical registry; it is not authentication. No caller-supplied
    path or task id is accepted.
    """
    try:
        request = to_review_findings_request(
            ReviewFindingsInput(directory, findings, participant_id)
        )
    except ParticipantFindingValidationError as exc:
        raise ToolError(str(exc)) from None
    except (TypeError, ValueError):
        raise ToolError("Invalid harpia_review_findings arguments") from None
    try:
        return review_findings_payload(_dispatch_decision(request))
    except ParticipantSubmissionError as exc:
        raise ToolError(str(exc)) from None
    except DecisionUnavailableError:
        raise ToolError(
            "Function unavailable: no System One provider is configured."
        ) from None
    except ValueError:
        raise ToolError("Unable to review the supplied findings") from None
    except Exception:
        raise ToolError("Finding review is temporarily unavailable") from None


@mcp.tool(output_schema=_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA)
def resolve_reviewer_models(directory: str) -> dict[str, Any]:
    """Instance-bound, read-only: resolve reviewer models live at call time.

    The directory resolves to its exact local Harpia instance. Project
    model declarations filtered by the installation-wide global harness
    name win as a single source (1st model to ``reviewer``, 2nd to
    ``reviewer-2``); installation ``harness.model_preferences`` sliced to at
    most two apply only when the project declares none. One resolved model
    is shared by both reviewers; no source yields explicit ``none``
    semantics in both slots. Each slot also reports its native materialized
    file as matched, drifted, model_absent, absent, or unparseable against
    the live resolution; a parseable model-less file is decoupled evidence,
    not drift. Materialized fields are generated evidence only. This tool
    writes nothing and launches no reviewer.
    """
    try:
        request = to_resolve_reviewer_models_request(
            ResolveReviewerModelsInput(directory)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid resolve_reviewer_models arguments") from None
    try:
        return resolve_reviewer_models_payload(dispatcher.dispatch(request))
    except ReviewerModelResolutionError:
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except Exception:
        raise ToolError(
            "Reviewer model resolution is temporarily unavailable"
        ) from None


@mcp.tool(output_schema=_RESUME_FINDINGS_OUTPUT_SCHEMA)
def resume_findings(directory: str) -> dict[str, Any]:
    """Instance-bound, read-only: resume stored participant report summaries.

    The directory resolves to its exact local Harpia instance and signed
    current task. Only the YAML front matter of participant reports actually
    present under ``.harpia/tasks/findings/<task_id>/`` is read; bodies are
    never parsed and no expected or missing participant is claimed. Returns
    each present participant's report path and findings ordered by level
    descending with compact System One review metadata.
    """
    try:
        request = to_resume_findings_request(ResumeFindingsInput(directory))
    except (TypeError, ValueError):
        raise ToolError("Invalid resume_findings arguments") from None
    try:
        return resume_findings_payload(dispatcher.dispatch(request))
    except ResumeFindingsError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to resume findings for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError(
            "Unable to resume findings for the supplied directory"
        ) from None
    except Exception:
        raise ToolError("Resume findings is temporarily unavailable") from None


@mcp.tool(output_schema=_PROMOTE_TASK_OUTPUT_SCHEMA)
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


@mcp.tool(output_schema=_SEARCH_PAST_TASKS_OUTPUT_SCHEMA)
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


@mcp.tool(output_schema=_SEARCH_SKILLS_OUTPUT_SCHEMA)
def search_skills(keywords: list[str] | None = None) -> dict[str, Any]:
    """Search contextual skill descriptions and return metadata only."""
    try:
        request = to_search_skills_request(SearchSkillsInput(keywords))
    except (TypeError, ValueError):
        raise ToolError("Invalid search_skills arguments") from None
    try:
        return search_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to search contextual skills") from None
    except Exception:
        raise ToolError("Contextual skill search is temporarily unavailable") from None


@mcp.tool(output_schema=_LOAD_SKILL_OUTPUT_SCHEMA)
def load_skill(skill_id: str) -> dict[str, Any]:
    """Load metadata and full content for one contextual skill ID."""
    try:
        request = to_load_skill_request(LoadSkillInput(skill_id))
    except (TypeError, ValueError):
        raise ToolError("Invalid load_skill arguments") from None
    try:
        return load_skill_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to load contextual skill") from None
    except Exception:
        raise ToolError("Contextual skill loading is temporarily unavailable") from None


@mcp.tool(output_schema=_LIST_SKILLS_OUTPUT_SCHEMA)
def list_skills() -> dict[str, Any]:
    """List all canonical skill metadata without loading skill bodies."""
    try:
        request = to_list_skills_request(ListSkillsInput())
    except (TypeError, ValueError):
        raise ToolError("Invalid list_skills arguments") from None
    try:
        return list_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to list skills") from None
    except Exception:
        raise ToolError("Skill listing is temporarily unavailable") from None


@mcp.tool(output_schema=_BIND_SKILLS_OUTPUT_SCHEMA)
def bind_skills(directory: str, agent_id: str, skill_ids: list[str]) -> dict[str, Any]:
    """Bind confirmed project skills and materialize the second phase."""
    try:
        request = to_bind_skills_request(
            BindSkillsInput(directory, agent_id, skill_ids)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid bind_skills arguments") from None
    try:
        return bind_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to bind skills") from None
    except Exception:
        raise ToolError("Skill binding is temporarily unavailable") from None
