"""Closed output contracts for stack decisions and materialization."""

from typing import Any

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
            "backend_languages", "backend_frameworks", "frontend_technologies",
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
            "family_id", "instance_id", "resolved_root", "coordination",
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
