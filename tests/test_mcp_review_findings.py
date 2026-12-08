from __future__ import annotations

import json

from fastmcp import Client

import harpia.adapters.mcp.server as server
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

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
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


def test_review_output_schema_requires_and_types_all_serialized_fields() -> None:
    import harpia.adapters.mcp.server as server

    schema = server._REVIEW_FINDINGS_OUTPUT_SCHEMA
    item = schema["properties"]["finding_results"]["items"]
    assert "timings" in item["required"]
    probabilities = item["properties"]["dimensions"]["properties"][
        "evidence_relation"
    ]["properties"]["probabilities"]
    assert probabilities["additionalProperties"] == {"type": "number"}


def test_empty_findings_have_an_explicit_vacuous_result(tmp_path) -> None:
    from harpia.adapters.mcp.contracts import ReviewFindingsInput
    from harpia.adapters.mcp.translator import to_review_findings_request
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
    from harpia.adapters.mcp.translator import to_review_findings_request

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

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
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
