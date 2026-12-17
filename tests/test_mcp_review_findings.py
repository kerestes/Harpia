from __future__ import annotations

import json

import pytest
from fastmcp import Client

import harpia.adapters.mcp.runtime as mcp_runtime
import harpia.adapters.mcp.server as server
from harpia.adapters.mcp.findings_schemas import _REVIEW_FINDINGS_OUTPUT_SCHEMA
from harpia.engine import dispatcher
from harpia.engine.use_cases.review_findings import (
    FindingReviewResult,
    ReviewFindingsResult,
)


async def test_mcp_review_findings_has_closed_serialized_shape(monkeypatch) -> None:
    def dispatch(request, **kwargs):
        del kwargs
        return ReviewFindingsResult(
            "no_suspicion_detected",
            (
                FindingReviewResult(
                    "F-1",
                    "no_suspicion_detected",
                    (),
                    {},
                    (),
                    "claim",
                    ("ref",),
                    False,
                    False,
                ),
            ),
            True,
            False,
            False,
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "harpia_review_findings",
            {
                "directory": "/tmp/project",
                "findings": [{"id": "F-1", "content": "claim", "references": ["ref"]}],
            },
        )
    payload = json.loads(result.content[0].text)
    item = payload["finding_results"][0]
    assert item["finding_id"] == "F-1"
    assert "timings" in item
    assert item["token_usage"] is None
    assert payload["automatic_correction"] is False
    json.dumps(payload)


def _schema_branches(schema) -> dict[str, dict]:
    branches = {}
    for branch in schema.get("anyOf", []):
        mode = branch.get("properties", {}).get("mode", {})
        value = mode.get("const") or (
            mode.get("enum", [None])[0] if mode.get("enum") else None
        )
        if value is not None:
            branches[value] = branch
    return branches


def test_review_output_schema_requires_and_types_all_serialized_fields() -> None:
    schema = _REVIEW_FINDINGS_OUTPUT_SCHEMA
    branches = _schema_branches(schema)
    assert set(branches) == {"advisory", "participant"}
    item = branches["advisory"]["properties"]["finding_results"]["items"]
    assert "timings" in item["required"]
    probabilities = item["properties"]["dimensions"]["properties"][
        "evidence_relation"
    ]["properties"]["probabilities"]
    assert probabilities["additionalProperties"] == {"type": "number"}


def test_empty_findings_have_an_explicit_vacuous_result(tmp_path) -> None:
    from harpia.adapters.mcp.contracts import ReviewFindingsInput
    from harpia.adapters.mcp.findings_translator import to_review_findings_request
    from harpia.engine.use_cases.review_findings import review_findings
    task_path = tmp_path / ".harpia/tasks/current.md"
    task_path.parent.mkdir(parents=True)
    task_path.write_text(
        "---\ntask_id: T\nobjective: test\nscope_summary: review\n---\n"
        "## Acceptance criteria\n- Keep review read-only.\n",
        encoding="utf-8",
    )
    request = to_review_findings_request(ReviewFindingsInput(str(tmp_path), []))

    result = review_findings(request, context=None, service=None)

    assert result.findings == ()
    assert result.status == "no_suspicion_detected"


def test_flexible_translator_isolates_malformed_core_aliases() -> None:
    from harpia.adapters.mcp.contracts import ReviewFindingsInput
    from harpia.adapters.mcp.findings_translator import to_review_findings_request

    request = to_review_findings_request(
        ReviewFindingsInput(
            "/tmp/project",
            ["not-object", {"id": "F-1"}, {"content": "later claim"}],
        )
    )
    assert [finding.position for finding in request.findings] == [0, 1, 2]
    assert all(
        finding.validation_diagnostics == ("finding_malformed",)
        for finding in request.findings[:2]
    )
    assert request.findings[2].finding_id is None
    conflict = to_review_findings_request(
        ReviewFindingsInput(
            "/tmp/project",
            [{"id": "F-1", "finding_id": "F-2", "content": "claim"}],
        )
    )
    assert conflict.findings[0].validation_diagnostics == ("finding_malformed",)


async def test_mcp_review_findings_serializes_nullable_position_and_populated_result(
    monkeypatch,
) -> None:
    from harpia.engine.use_cases.review_findings import (
        DimensionReview,
        FindingAlert,
    )

    def dispatch(request, **kwargs):
        del kwargs
        return ReviewFindingsResult(
            "alert_detected",
            (
                FindingReviewResult(
                    None,
                    "alert_detected",
                    (
                        FindingAlert(
                            "SCOPE_CLAIM_INCONSISTENCY",
                            "scope_relation",
                            "Scope is outside.",
                        ),
                    ),
                    {
                        "scope_relation": DimensionReview(
                            "outside", {"outside": 0.9, "within": 0.1}, 0.9, 0.8
                        )
                    },
                    (),
                    "claim",
                    ("ref",),
                    False,
                    False,
                    "test-model",
                    12.5,
                    {"input": 10, "output": 4},
                    {"total_duration": 100, "eval_duration": 50},
                    7,
                ),
            ),
            True,
            False,
            False,
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "harpia_review_findings",
            {"directory": "/tmp/project", "findings": [{"content": "claim"}]},
        )
    payload = json.loads(result.content[0].text)
    item = payload["finding_results"][0]
    assert item["finding_id"] is None
    assert item["position"] == 7
    assert item["dimensions"]["scope_relation"]["margin"] == 0.8
    assert item["alerts"][0]["type"] == "SCOPE_CLAIM_INCONSISTENCY"
    assert item["token_usage"] == {"input": 10, "output": 4}
    assert item["timings"] == {"total_duration": 100, "eval_duration": 50}


def _participant_payload():
    return {
        "id": "F-1",
        "level": "High",
        "summary": "Summary.",
        "cause": "Cause.",
        "impact": "Impact.",
        "evidence": "Evidence ref.",
        "references": ["ref:1"],
        "violated_criterion": "Preserve identity.",
        "detail": "Detailed account.",
        "potential_solution": "Correction.",
    }


async def test_mcp_participant_submission_returns_compact_receipt(monkeypatch) -> None:
    from pathlib import Path

    def dispatch(request, **kwargs):
        del kwargs
        assert request.participant_id == "reviewer"
        finding = request.findings[0]
        assert finding.finding_id == "F-1"
        assert dict(finding.fields)["level"] == "High"
        assert dict(finding.fields)["detail"] == "Detailed account."
        assert finding.content == "Detailed account."
        return ReviewFindingsResult(
            "no_suspicion_detected",
            (),
            True,
            False,
            False,
            participant_id="reviewer",
            task_id="TASK-1",
            family_id="fam_0123456789abcdef0123456789abcdef",
            instance_id="inst_0123456789abcdef0123456789abcdef",
            resolved_root=Path("/tmp/project"),
            report_path=Path("/tmp/project/.harpia/tasks/findings/TASK-1/reviewer.md"),
            submission_sha256="c" * 64,
            outcome="created",
            finding_count=1,
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "harpia_review_findings",
            {
                "directory": "/tmp/project",
                "participant_id": "reviewer",
                "findings": [_participant_payload()],
            },
        )
    payload = json.loads(result.content[0].text)
    assert payload["mode"] == "participant"
    assert payload["participant_id"] == "reviewer"
    assert payload["task_id"] == "TASK-1"
    assert payload["outcome"] == "created"
    assert payload["finding_count"] == 1
    assert payload["submission_sha256"] == "c" * 64
    assert payload["report_path"].endswith("/reviewer.md")
    assert "finding_results" not in payload
    json.dumps(payload)


async def test_mcp_participant_strict_error_names_position_and_field_only(
    monkeypatch,
) -> None:
    called = []

    def dispatch(request, **kwargs):  # pragma: no cover - must not be reached
        called.append(request)
        raise AssertionError("dispatch must not run for invalid participant input")

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    bad = _participant_payload()
    bad["id"] = "F-2"
    bad.pop("cause")
    bad["detail"] = "SECRET-DETAIL-MARKER"
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as excinfo:
            await client.call_tool(
                "harpia_review_findings",
                {
                    "directory": "/tmp/project",
                    "participant_id": "reviewer",
                    "findings": [_participant_payload(), bad],
                },
            )
    message = str(excinfo.value)
    assert "position 1" in message
    assert "cause" in message
    assert "SECRET-DETAIL-MARKER" not in message
    assert called == []


async def test_mcp_participant_duplicate_id_and_invalid_level_are_sanitized() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as dup_exc:
            await client.call_tool(
                "harpia_review_findings",
                {
                    "directory": "/tmp/project",
                    "participant_id": "reviewer",
                    "findings": [_participant_payload(), _participant_payload()],
                },
            )
        bad_level = _participant_payload()
        bad_level["level"] = "Urgent"
        with pytest.raises(Exception) as level_exc:
            await client.call_tool(
                "harpia_review_findings",
                {
                    "directory": "/tmp/project",
                    "participant_id": "reviewer",
                    "findings": [bad_level],
                },
            )
    assert "position 1" in str(dup_exc.value) and "id" in str(dup_exc.value)
    assert "position 0" in str(level_exc.value) and "level" in str(level_exc.value)


async def test_mcp_advisory_payload_now_declares_mode(monkeypatch) -> None:
    def dispatch(request, **kwargs):
        del kwargs
        assert request.participant_id is None
        return ReviewFindingsResult("no_suspicion_detected", (), True, False, False)

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "harpia_review_findings",
            {"directory": "/tmp/project", "findings": []},
        )
    payload = json.loads(result.content[0].text)
    assert payload["mode"] == "advisory"
    assert payload["finding_results"] == []


def test_review_output_schema_serves_both_modes_closed() -> None:
    schema = _REVIEW_FINDINGS_OUTPUT_SCHEMA
    assert schema["additionalProperties"] is False
    assert "participant_id" in schema["properties"]
    assert "report_path" in schema["properties"]
    assert "mode" in schema["properties"]
    branches = _schema_branches(schema)
    # Each mode branch is closed and rejects the other mode's payload fields.
    for branch in branches.values():
        assert branch["additionalProperties"] is False
    assert "finding_results" not in branches["participant"]["properties"]
    assert "participant_id" not in branches["advisory"]["properties"]
    assert branches["participant"]["properties"]["task_id"] == {"type": "string"}
    assert branches["participant"]["properties"]["finding_count"] == {
        "type": "integer"
    }


def _advisory_payload() -> dict:
    return {
        "mode": "advisory",
        "status": "no_suspicion_detected",
        "finding_results": [],
        "original_findings_preserved": True,
        "automatic_correction": False,
        "automatic_promotion": False,
    }


def _participant_receipt_payload() -> dict:
    return {
        "mode": "participant",
        "status": "no_suspicion_detected",
        "participant_id": "reviewer",
        "task_id": "TASK-1",
        "family_id": "fam_0123456789abcdef0123456789abcdef",
        "instance_id": "inst_0123456789abcdef0123456789abcdef",
        "resolved_root": "/tmp/project",
        "report_path": "/tmp/project/.harpia/tasks/findings/TASK-1/reviewer.md",
        "submission_sha256": "c" * 64,
        "outcome": "created",
        "finding_count": 1,
        "automatic_correction": False,
        "automatic_promotion": False,
    }


def test_review_output_schema_accepts_valid_advisory_and_participant_shapes() -> None:
    import jsonschema

    jsonschema.validate(_advisory_payload(), _REVIEW_FINDINGS_OUTPUT_SCHEMA)
    jsonschema.validate(
        _participant_receipt_payload(), _REVIEW_FINDINGS_OUTPUT_SCHEMA
    )


def test_review_output_schema_rejects_incomplete_and_hybrid_payloads() -> None:
    import jsonschema

    schema = _REVIEW_FINDINGS_OUTPUT_SCHEMA

    incomplete_advisory = _advisory_payload()
    del incomplete_advisory["finding_results"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(incomplete_advisory, schema)

    incomplete_advisory_preserved = _advisory_payload()
    del incomplete_advisory_preserved["original_findings_preserved"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(incomplete_advisory_preserved, schema)

    hybrid_advisory = _advisory_payload()
    hybrid_advisory["participant_id"] = "reviewer"
    hybrid_advisory["report_path"] = "/tmp/reviewer.md"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(hybrid_advisory, schema)

    incomplete_participant = _participant_receipt_payload()
    del incomplete_participant["report_path"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(incomplete_participant, schema)

    null_participant = _participant_receipt_payload()
    null_participant["task_id"] = None
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(null_participant, schema)

    hybrid_participant = _participant_receipt_payload()
    hybrid_participant["finding_results"] = []
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(hybrid_participant, schema)


class _CompositionFakeClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def decide_many(self, **kwargs: object):
        from harpia.decider.ollaya_client import ChoiceDecision, MultiChoiceDecision

        self.calls.append(kwargs)
        choices = ["aligned", "within", "reachable", "proportionate", "aligned"]
        options = kwargs["options"]
        assert isinstance(options, dict)
        answers = {}
        for (key, option_set), choice in zip(
            options.items(), choices, strict=True
        ):
            assert choice in {option["id"] for option in option_set}
            answers[key] = ChoiceDecision(
                "test", {choice: 0.9, "unclear": 0.1}, choice=choice
            )
        return MultiChoiceDecision("test", answers)


async def test_mcp_participant_submission_then_resume_on_temporary_instance(
    tmp_path, monkeypatch
) -> None:
    from pathlib import Path

    from harpia.decider.service import DecisionService

    task_path = tmp_path / ".harpia/tasks/current.md"
    task_path.parent.mkdir(parents=True)
    marker = tmp_path / ".harpia" / "project.yml"
    marker.write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n"
        "  name: Example\n"
        "stack: {id: null, catalog_version: null}\n"
        "harnesses: [Codex]\n"
        "libraries: {agents_version: null, skills_version: null}\n",
        encoding="utf-8",
    )
    task_path.write_text(
        "---\n"
        "signature_version: 2\n"
        "task_id: TASK-1\n"
        "kind: standard\n"
        "status: active\n"
        "date: '2026-12-05'\n"
        "module: review\n"
        "objective: Analyze review findings\n"
        "scope_summary: Only the read-only review adapter\n"
        "keywords: [review]\n"
        "origin_task: null\n"
        "replacement_task: null\n"
        "accepted_findings: []\n"
        "result_summary: null\n"
        "verification_summary: null\n"
        "source_path: null\n"
        "---\n"
        "# Task body\n\n## Acceptance criteria\n\n- [ ] Preserve identity.\n",
        encoding="utf-8",
    )
    client = _CompositionFakeClient()
    service = DecisionService(client)
    # Only the decider seam is faked; client, translator, dispatcher, engine,
    # and the bounded writer all run for real on the temporary instance.
    monkeypatch.setattr(mcp_runtime, "_decision_service", lambda: service)
    async with Client(server.mcp) as mcp_client:
        submitted = await mcp_client.call_tool(
            "harpia_review_findings",
            {
                "directory": str(tmp_path),
                "participant_id": "reviewer",
                "findings": [_participant_payload()],
            },
        )
        submitted_payload = json.loads(submitted.content[0].text)
        assert submitted_payload["mode"] == "participant"
        assert submitted_payload["outcome"] == "created"
        report_path = Path(submitted_payload["report_path"])
        assert report_path.is_file()
        assert len(client.calls) == 1

        resumed = await mcp_client.call_tool(
            "resume_findings", {"directory": str(tmp_path)}
        )
    resumed_payload = json.loads(resumed.content[0].text)
    assert resumed_payload["task_id"] == "TASK-1"
    participant = resumed_payload["participants"][0]
    assert participant["participant_id"] == "reviewer"
    assert participant["findings"][0]["id"] == "F-1"
    assert participant["findings"][0]["level"] == "High"
    assert participant["findings"][0]["system_one_review"]["status"] == (
        "no_suspicion_detected"
    )
