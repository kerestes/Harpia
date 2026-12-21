"""MCP exposure of implementation report triage."""

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

import harpia.adapters.mcp.implementation_triage as adapter
import harpia.adapters.mcp.runtime as runtime
from harpia.adapters.mcp.server import mcp
from harpia.decider.contracts import (
    ChoiceDecision,
    DecisionFailure,
    DecisionFailureCategory,
    MultiChoiceDecision,
)
from harpia.decider.service import DecisionService
from harpia.engine.use_cases.implementation_triage import (
    ImplementationTriageResult,
    ObjectiveAssessment,
)


@pytest.mark.asyncio
async def test_triage_tool_is_exposed_with_required_inputs():
    async with Client(mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
    tool = tools["implementation_triage"]
    assert set(tool.input_schema["required"]) == {"directory", "report"}
    assert tool.output_schema["additionalProperties"] is False


@pytest.mark.asyncio
async def test_triage_serializes_advisory_result(monkeypatch, tmp_path):
    seen = []

    def fake_dispatch(request):
        seen.append(request)
        return ImplementationTriageResult(
            "TASK-001", "fam_example", "inst_example", tmp_path,
            "assessed", None,
            (ObjectiveAssessment("OBJ-001", "Add a handler.", "partial_or_unclear"),),
            model="fake", prompt_tokens=3, output_tokens=2,
        )

    monkeypatch.setattr(adapter, "_dispatch_decision", fake_dispatch)
    async with Client(mcp) as client:
        result = await client.call_tool(
            "implementation_triage",
            {"directory": str(tmp_path), "report": "Added one handler."},
        )
    payload = result.structured_content
    assert payload["instance_id"] == "inst_example"
    assert payload["objectives"][0]["choice"] == "partial_or_unclear"
    assert payload["prompt_tokens"] == 3
    assert "unverified report" in payload["limitation"]
    assert seen[0].report == "Added one handler."


@pytest.fixture
def instance(tmp_path):
    root = tmp_path / "instance"
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_text("""schema_version: 2
identity:
  family_id: fam_0123456789abcdef0123456789abcdef
  family_name: Example
  instance_id: inst_0123456789abcdef0123456789abcdef
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: null
project: {name: Example}
stack: {id: null, catalog_version: null}
harnesses: [Codex]
libraries: {agents_version: null, skills_version: null}
""", encoding="utf-8")
    task = marker.parent / "tasks" / "current.md"
    task.parent.mkdir()
    task.write_text("""---
signature_version: 2
task_id: EXAMPLE-001
kind: standard
status: active
date: '2026-01-01'
module: example
objective: Example objective
scope_summary: Example scope
keywords: [example]
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
## Plan objectives
- OBJ-001: Add a read-only operation.
- OBJ-002: Preserve task identity.
""", encoding="utf-8")
    nested = root / "src"
    nested.mkdir()
    return root, task, nested


@pytest.mark.asyncio
@pytest.mark.parametrize("scenario", ["success", "incomplete", "malformed"])
async def test_mcp_through_engine_with_fake_provider(monkeypatch, instance, scenario):
    root, task, nested = instance
    before = {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file()
    }
    calls = []

    class Fake:
        def decide_many(self, *, questions, options, state):
            calls.append((questions, options, state))
            if scenario == "malformed":
                raise DecisionFailure(
                    DecisionFailureCategory.MALFORMED_RESPONSE,
                    "private provider detail",
                )
            answers = {
                key: ChoiceDecision("fake-model", {}, choice=choice)
                for key, choice in (
                    ("OBJ-001", "reported_coverage"),
                    ("OBJ-002", "explicitly_unfinished"),
                )
            }
            if scenario == "incomplete":
                answers.pop("OBJ-002")
            return MultiChoiceDecision(
                "fake-model", answers, prompt_tokens=17, output_tokens=4,
                client_latency_ms=5.0,
            )

    monkeypatch.setattr(runtime, "_decision_service", lambda: DecisionService(Fake()))
    report = "Added a read-only operation; preserving task identity remains unfinished."
    async with Client(mcp) as client:
        response = await client.call_tool(
            "implementation_triage", {"directory": str(nested), "report": report}
        )

    payload = response.structured_content
    assert payload["family_id"] == "fam_0123456789abcdef0123456789abcdef"
    assert payload["instance_id"] == "inst_0123456789abcdef0123456789abcdef"
    assert payload["resolved_root"] == str(root)
    assert payload["task_id"] == "EXAMPLE-001"
    assert [item["description"] for item in payload["objectives"]] == [
        "Add a read-only operation.", "Preserve task identity."
    ]
    assert len(calls) == 1
    assert set(calls[0][0]) == {"OBJ-001", "OBJ-002"}
    assert calls[0][2] == report
    if scenario == "malformed":
        assert payload["status"] == "unavailable"
        assert payload["diagnostic"] == "malformed_response"
        assert payload["model"] is None
        assert "private provider detail" not in str(payload)
        assert all(item["choice"] is None for item in payload["objectives"])
    elif scenario == "incomplete":
        assert payload["status"] == "unavailable"
        assert payload["diagnostic"] == "incomplete_response"
        assert all(item["choice"] is None for item in payload["objectives"])
    else:
        assert payload["status"] == "assessed"
        assert [item["choice"] for item in payload["objectives"]] == [
            "reported_coverage", "explicitly_unfinished"
        ]
    if scenario != "malformed":
        assert payload["model"] == "fake-model"
        assert (
            payload["prompt_tokens"],
            payload["output_tokens"],
            payload["client_latency_ms"],
        ) == (17, 4, 5.0)
    assert "unverified report" in payload["limitation"]
    after = {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file()
    }
    assert after == before


@pytest.mark.asyncio
@pytest.mark.parametrize(("directory", "report"), [
    ("", "PRIVATE_REPORT"), ("relative", "PRIVATE_REPORT"),
    ("/tmp/example", " "), ("/tmp/\x00invalid", "PRIVATE_REPORT"),
])
async def test_mcp_invalid_arguments_are_sanitized(directory, report):
    async with Client(mcp) as client:
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "implementation_triage", {"directory": directory, "report": report}
            )
    assert str(error.value) == "Invalid implementation_triage arguments"
    assert "PRIVATE_REPORT" not in str(error.value)


@pytest.mark.asyncio
async def test_mcp_unresolved_instance_is_sanitized(tmp_path):
    async with Client(mcp) as client:
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "implementation_triage",
                {"directory": str(tmp_path), "report": "PRIVATE_REPORT"},
            )
    assert str(error.value) == (
        "Unable to assess implementation report for the supplied directory"
    )
    assert str(tmp_path) not in str(error.value)
    assert "PRIVATE_REPORT" not in str(error.value)


@pytest.mark.asyncio
@pytest.mark.parametrize("condition", ["missing", "invalid"])
async def test_mcp_invalid_task_is_sanitized(instance, monkeypatch, condition):
    root, task, _ = instance
    if condition == "missing":
        task.unlink()
    else:
        task.write_text("invalid PRIVATE_TASK_CONTENT")
    class Fake:
        def decide_many(self, **kwargs):
            pytest.fail("invalid task must not reach provider")

    monkeypatch.setattr(runtime, "_decision_service", lambda: DecisionService(Fake()))
    async with Client(mcp) as client:
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "implementation_triage",
                {"directory": str(root), "report": "PRIVATE_REPORT"},
            )
    assert str(error.value) == (
        "Unable to assess implementation report for the supplied directory"
    )
    assert "PRIVATE_" not in str(error.value)


@pytest.mark.asyncio
@pytest.mark.parametrize(("failure", "message"), [
    (
        ValueError("private task detail"),
        "Unable to assess implementation report for the supplied directory",
    ),
    (
        RuntimeError("private exception detail"),
        "Implementation report triage is temporarily unavailable",
    ),
])
async def test_mcp_task_and_unexpected_failures_are_distinct(
    monkeypatch, tmp_path, failure, message
):
    def fail(request):
        raise failure

    monkeypatch.setattr(adapter, "_dispatch_decision", fail)
    async with Client(mcp) as client:
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "implementation_triage",
                {"directory": str(tmp_path), "report": "PRIVATE_REPORT"},
            )
    assert str(error.value) == message
    assert "private" not in str(error.value).lower()


@pytest.mark.asyncio
async def test_mcp_tool_lifecycle_and_schema_validation_are_attributed(
    monkeypatch, tmp_path
):
    import logging

    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path)
    monkeypatch.setattr(
        adapter, "_dispatch_decision",
        lambda request: ImplementationTriageResult(
            "TASK-001", "fam_example", "inst_example", tmp_path, "unavailable",
            "decider_unavailable", (ObjectiveAssessment("OBJ-001", "Example", None),),
        ),
    )
    async with Client(mcp) as client:
        result = await client.call_tool(
            "implementation_triage",
            {"directory": str(tmp_path), "report": "PRIVATE_REPORT"},
        )
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "implementation_triage",
                {"directory": str(tmp_path), "report": ["PRIVATE_REPORT"]},
            )
        with pytest.raises(ToolError) as input_error:
            await client.call_tool(
                "implementation_triage", {"directory": str(tmp_path), "report": " "}
            )
    assert result.structured_content["status"] == "unavailable"
    assert str(error.value) == "Invalid implementation_triage arguments"
    assert str(input_error.value) == "Invalid implementation_triage arguments"
    assert "PRIVATE_REPORT" not in str(error.value)
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    assert text.count("implementation_triage started pid=") == 3
    assert "implementation_triage completed pid=" in text
    assert text.count("implementation_triage failed pid=") == 2
    assert "PRIVATE_REPORT" not in text
