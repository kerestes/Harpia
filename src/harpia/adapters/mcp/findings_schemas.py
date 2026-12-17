"""Findings MCP output schemas."""

from __future__ import annotations

from typing import Any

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
