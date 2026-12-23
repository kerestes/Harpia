"""Focused behavior for structured implementation triage."""

import pytest

from harpia.decider.contracts import (
    ChoiceDecision,
    DecisionFailure,
    DecisionFailureCategory,
    MultiChoiceDecision,
)
from harpia.decider.service import DecisionService
from harpia.engine.requests import ImplementationTriageRequest
from harpia.engine.use_cases.implementation_triage import implementation_triage
from harpia.tasks.plan_objectives import extract_plan_objectives


def test_extracts_only_explicit_compact_objectives():
    body = """# Task
## Plan objectives
- OBJ-001: Add a read-only operation.
- OBJ-002: Preserve task identity.
## Acceptance criteria
- Ignore this.
"""
    assert extract_plan_objectives(body) == (
        ("OBJ-001", "Add a read-only operation."),
        ("OBJ-002", "Preserve task identity."),
    )


@pytest.mark.parametrize("body", [
    "## Plan objectives\n- OBJ-001: First\n- OBJ-001: Second\n",
    "## Plan objectives\n- OBJ-one: Bad ID\n",
])
def test_rejects_malformed_or_duplicate_objectives(body):
    with pytest.raises(ValueError):
        extract_plan_objectives(body)


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "project"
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
""")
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
""")

    return root, task


def test_triage_uses_exact_instance_and_reports_unverified_results(project):
    root, task = project

    class Fake:
        def decide_many(self, *, questions, options, state):
            assert "Added the read-only operation" in state
            return MultiChoiceDecision(
                model="fake", answers={
                    key: ChoiceDecision(
                        model="fake",
                        probabilities={},
                        choice="reported_coverage",
                    )
                    for key in questions
                }, prompt_tokens=42, output_tokens=7, client_latency_ms=12.0,
            )

    before = task.read_bytes()
    result = implementation_triage(
        ImplementationTriageRequest(root, "Added the read-only operation."),
        service=DecisionService(Fake()),
    )
    assert result.status == "assessed"
    assert result.task_id == "EXAMPLE-001"
    assert result.instance_id == "inst_0123456789abcdef0123456789abcdef"
    assert result.objectives[0].choice == "reported_coverage"
    assert result.prompt_tokens == 42
    assert task.read_bytes() == before


def test_provider_choice_descriptions_explain_distinct_report_states(project):
    root, _ = project
    captured = []

    class Fake:
        def decide_many(self, *, questions, options, state):
            captured.extend(options)
            return MultiChoiceDecision("fake", {
                key: ChoiceDecision("fake", {}, choice="insufficient_mention")
                for key in questions
            })

    implementation_triage(
        ImplementationTriageRequest(root, "A factual report."),
        service=DecisionService(Fake()),
    )
    descriptions = {option["id"]: option["description"] for option in captured}
    assert "concrete" in descriptions["reported_coverage"]
    assert "partial" in descriptions["partial_or_unclear"]
    assert "insufficient" in descriptions["insufficient_mention"]
    assert "not confirmed" in descriptions["insufficient_mention"]
    assert "explicitly" in descriptions["explicitly_unfinished"]
    assert "unfinished" in descriptions["explicitly_unfinished"]


@pytest.mark.parametrize("report", ["Everything is complete.", "OBJ-001: complete"])
def test_provider_receives_guardrails_for_generic_and_id_only_claims(project, report):
    root, _ = project
    calls = []

    class Fake:
        def decide_many(self, *, questions, options, state):
            calls.append((questions, options, state))
            return MultiChoiceDecision("fake", {
                "OBJ-001": ChoiceDecision("fake", {}, choice="insufficient_mention")
            })

    result = implementation_triage(
        ImplementationTriageRequest(root, report), service=DecisionService(Fake())
    )
    questions, options, state = calls[0]
    question = questions["OBJ-001"]
    assert (
        "Generic completion claims, IDs or status labels alone "
        "do not establish coverage" in question
    )
    assert "reported_coverage requires concrete relevant work reported" in question
    assert {option["id"] for option in options} == {
        "reported_coverage",
        "partial_or_unclear",
        "insufficient_mention",
        "explicitly_unfinished",
    }
    assert state == report
    assert result.status == "assessed"
    assert result.objectives[0].choice == "insufficient_mention"
    assert "unverified report" in result.limitation


@pytest.mark.parametrize(("response", "diagnostic"), [
    (MultiChoiceDecision(model="fake", answers={}), "incomplete_response"),
    (MultiChoiceDecision(model="fake", answers={
        "OBJ-001": ChoiceDecision(model="fake", probabilities={}, choice="invented")
    }), "malformed_response"),
])
def test_invalid_model_results_are_not_assessments(project, response, diagnostic):
    root, _ = project

    class Fake:
        def decide_many(self, **kwargs):
            return response

    result = implementation_triage(
        ImplementationTriageRequest(root, "Implemented something."),
        service=DecisionService(Fake()),
    )
    assert result.status == "unavailable"
    assert result.diagnostic == diagnostic
    assert result.objectives[0].choice is None


def test_missing_objectives_do_not_call_provider(project):
    root, task = project
    task.write_text(task.read_text().split("## Plan objectives")[0])

    class Fake:
        def decide_many(self, **kwargs):
            pytest.fail("provider must not be called")

    result = implementation_triage(
        ImplementationTriageRequest(root, "A factual report."),
        service=DecisionService(Fake()),
    )
    assert result.status == "not_evaluable"
    assert result.diagnostic == "missing_objectives"


@pytest.mark.parametrize("category", [
    DecisionFailureCategory.STATE_TRUNCATED,
    DecisionFailureCategory.TRANSPORT,
    DecisionFailureCategory.MALFORMED_RESPONSE,
])
def test_provider_failures_are_distinct_and_never_coverage(project, category):
    root, _ = project

    class Fake:
        def decide_many(self, **kwargs):
            raise DecisionFailure(category, "sensitive details")

    result = implementation_triage(
        ImplementationTriageRequest(root, "A factual report."),
        service=DecisionService(Fake()),
    )
    assert result.status == "unavailable"
    assert result.diagnostic == category.value
    assert result.objectives[0].choice is None


def test_empty_report_rejected_before_provider(project):
    root, _ = project
    with pytest.raises(ValueError):
        implementation_triage(ImplementationTriageRequest(root, "   "))


def test_no_provider_returns_unknown_without_a_success_claim(project, monkeypatch):
    root, _ = project
    import harpia.engine.use_cases.implementation_triage as triage
    from harpia.config.global_config import GlobalConfig

    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "none", "endpoint_url": None, "model": None,
            "connect_timeout_seconds": 5, "request_timeout_seconds": 120,
            "keep_alive": None, "compute_target": "unknown",
        },
        harness={
            "detected": ["OpenCode"],
            "compatible": ["OpenCode"],
            "registered": ["OpenCode"],
            "model_preferences": [],
        },
    )
    monkeypatch.setattr(triage, "load_global_config", lambda: config)
    result = implementation_triage(
        ImplementationTriageRequest(root, "Added a handler.")
    )
    assert result.status == "unavailable"
    assert result.diagnostic == "decider_unavailable"
    assert result.objectives[0].choice is None


def test_invalid_task_header_never_calls_provider(project):
    root, task = project
    task.write_text("invalid\n## Plan objectives\n- OBJ-001: Example")

    class Fake:
        def decide_many(self, **kwargs):
            pytest.fail("provider must not be called")

    with pytest.raises(ValueError):
        implementation_triage(
            ImplementationTriageRequest(root, "A factual report."),
            service=DecisionService(Fake()),
        )


def test_symlinked_task_directory_does_not_redirect_task_read(project):
    root, task = project
    tasks = task.parent
    moved = tasks.with_name("redirected")
    tasks.rename(moved)
    tasks.symlink_to(moved, target_is_directory=True)

    class Fake:
        def decide_many(self, **kwargs):
            pytest.fail("provider must not be called")

    with pytest.raises(ValueError):
        implementation_triage(
            ImplementationTriageRequest(root, "A factual report."),
            service=DecisionService(Fake()),
        )


def test_nested_directory_resolves_to_owning_instance(project):
    root, _ = project
    nested = root / "src"
    nested.mkdir()

    class Fake:
        def decide_many(self, *, questions, options, state):
            return MultiChoiceDecision("fake", {
                key: ChoiceDecision("fake", {}, choice="insufficient_mention")
                for key in questions
            })

    result = implementation_triage(
        ImplementationTriageRequest(nested, "Some unrelated work."),
        service=DecisionService(Fake()),
    )
    assert result.resolved_root == root
    assert result.objectives[0].choice == "insufficient_mention"


def test_untyped_model_answer_is_rejected(project):
    from types import SimpleNamespace

    root, _ = project

    class Fake:
        def decide_many(self, **kwargs):
            return SimpleNamespace(
                model="fake",
                answers={"OBJ-001": SimpleNamespace(choice="reported_coverage")},
            )

    result = implementation_triage(
        ImplementationTriageRequest(root, "A generic report."),
        service=DecisionService(Fake()),
    )
    assert result.status == "unavailable"
    assert result.diagnostic == "malformed_response"
