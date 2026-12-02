"""Focused tests for deterministic task-signature metadata."""

from __future__ import annotations

import pytest
import yaml

from harpia.tasks.signing import (
    TaskDraft,
    finalize_task,
    serialize_header,
    sign_task,
)


def draft(**overrides: object) -> TaskDraft:
    values: dict[str, object] = {
        "task_id": "TASK-001",
        "kind": "standard",
        "objective": "  Build the signing contract. ",
        "scope_summary": " engine and MCP ",
        "module": "engine",
    }
    values.update(overrides)
    return TaskDraft(**values)  # type: ignore[arg-type]


def test_signing_normalizes_metadata_and_serializes_compact_header() -> None:
    result = sign_task(draft(keywords=["MCP", " mcp ", "Engine"]))

    assert result.task_id == "TASK-001"
    assert result.kind == "standard"
    assert result.status == "active"
    assert result.signature_version == 2
    assert result.objective == "Build the signing contract."
    assert result.scope_summary == "engine and MCP"
    assert result.keywords == ("engine", "mcp")
    assert result.result_summary is None
    assert result.verification_summary is None
    assert "corrective_loop_subject" not in result.metadata()
    header = yaml.safe_load(serialize_header(result).split("---", 2)[1])
    assert header["task_id"] == "TASK-001"
    assert header["signature_version"] == 2
    assert "corrective_loop_subject" not in header


def test_signing_is_repeatable_except_for_date() -> None:
    assert sign_task(draft()).metadata() == sign_task(draft()).metadata()


@pytest.mark.parametrize("kind", ["bad", "", 1])
def test_invalid_kind_is_rejected(kind: object) -> None:
    with pytest.raises(ValueError, match="kind"):
        sign_task(draft(kind=kind))


def test_lineage_rules_are_explicit() -> None:
    with pytest.raises(ValueError, match="origin_task"):
        sign_task(draft(kind="corrective", accepted_findings=["F-1"]))
    with pytest.raises(ValueError, match="accepted_findings"):
        sign_task(draft(kind="corrective", origin_task="OLD"))
    with pytest.raises(ValueError, match="corrective"):
        sign_task(
            draft(kind="continuation", origin_task="OLD", accepted_findings=["F-1"])
        )


def test_finalize_preserves_identity_and_updates_completion_metadata() -> None:
    signed = sign_task(draft())
    finalized = finalize_task(
        signed,
        result_summary="Implemented.",
        verification_summary="Focused tests passed.",
        status="promoted",
        replacement_task="TASK-002",
    )

    assert finalized.task_id == signed.task_id
    assert finalized.origin_task == signed.origin_task
    assert finalized.status == "promoted"
    assert finalized.result_summary == "Implemented."
    assert finalized.verification_summary == "Focused tests passed."
    assert finalized.replacement_task == "TASK-002"


def test_keyword_fallback_is_compact_and_deterministic() -> None:
    result = sign_task(
        draft(keywords=None, objective="Build API", scope_summary="MCP adapter")
    )
    assert result.keywords == ("adapter", "api", "build", "mcp")


def test_explicit_keywords_are_bounded_and_length_validated() -> None:
    with pytest.raises(ValueError, match="at most 15 keywords"):
        sign_task(draft(keywords=[f"keyword-{index}" for index in range(16)]))
    with pytest.raises(ValueError, match="64 characters"):
        sign_task(draft(keywords=["x" * 65]))


def test_fallback_keywords_are_deterministically_limited_to_fifteen() -> None:
    result = sign_task(
        draft(
            keywords=None,
            objective=" ".join(f"word{index}" for index in range(20)),
            scope_summary="scope",
        )
    )

    expected = tuple(sorted({*(f"word{index}" for index in range(20)), "scope"})[:15])
    assert result.keywords == expected


def test_serialized_header_rejects_more_than_4096_utf8_bytes() -> None:
    result = sign_task(draft(keywords=["stable"], objective="é" * 3000))

    with pytest.raises(ValueError, match="4096 UTF-8 bytes"):
        serialize_header(result)


def test_serialized_header_accepts_the_4096_byte_boundary() -> None:
    for length in range(1, 4096):
        result = sign_task(draft(keywords=["stable"], objective="x" * length))
        if len(serialize_header(result).encode("utf-8")) == 4096:
            return
    pytest.fail("no exact 4096-byte serialized header boundary found")
