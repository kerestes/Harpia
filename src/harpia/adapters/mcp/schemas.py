"""Closed MCP tool output schemas for the Harpia server."""

from __future__ import annotations

from typing import Any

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
                    "database",
                    "auxiliary_store",
                )
            },
            "required": [
                "language",
                "framework",
                "database",
                "auxiliary_store",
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
            "enum": ["language", "framework", "database", "auxiliary_store"],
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
