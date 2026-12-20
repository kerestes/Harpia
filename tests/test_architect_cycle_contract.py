from pathlib import Path

from harpia.agents.materialization import (
    CANONICAL_PRIMARY_AGENT_IDS,
    OPTIONAL_GATE_AGENT_IDS,
    plan_canonical_agent_materialization,
)
from harpia.engine.use_cases.review_findings import ReviewFindingsResult


def test_canonical_cycle_exposes_primary_agents_and_all_optional_gates(
    tmp_path: Path,
) -> None:
    assert CANONICAL_PRIMARY_AGENT_IDS == (
        "architect",
        "vibe-coder",
        "feasibility-tester",
        "solution-explorer",
    )
    assert set(OPTIONAL_GATE_AGENT_IDS) == {
        "http-api-reviewer",
        "mcp-protocol-reviewer",
        "dba-reviewer",
        "screen-design-reviewer",
        "system-design-reviewer",
        "qa-regression-reviewer",
        "auth-and-secrets-reviewer",
        "cli-reviewer",
        "performance-reviewer",
        "concurrency-reviewer",
        "observability-reviewer",
        "filesystem-reviewer",
        "security-reviewer",
    }
    assert len(OPTIONAL_GATE_AGENT_IDS) == 13

    plans = plan_canonical_agent_materialization(tmp_path, "OpenCode")
    agent_ids = {
        item.path.stem
        for plan in plans
        for item in plan.files
        if "/agents/" in item.path.as_posix()
    }
    assert set(CANONICAL_PRIMARY_AGENT_IDS) <= agent_ids
    assert "screen-explorer" not in agent_ids


def test_architect_task_creation_contract_never_writes_current_md() -> None:
    root = Path(__file__).parents[1]
    architect = " ".join(
        (root / "libraries/agents/architect.md").read_text(encoding="utf-8").split()
    )
    skill = " ".join(
        (
            root / "libraries/skills/task-authoring/SKILL.md"
        )
        .read_text(encoding="utf-8")
        .split()
    )
    template = " ".join(
        (root / ".harpia/tasks/current.template.md")
        .read_text(encoding="utf-8")
        .split()
    )
    shipped_template = " ".join(
        (root / "templates/project/.harpia/tasks/current.template.md")
        .read_text(encoding="utf-8")
        .split()
    )

    for document in (architect, skill, template, shipped_template):
        assert "never creates or writes" in document or (
            "never create" in document or "never writes" in document
        ), document[:200]
        assert "sign_task" in document
        assert "overwrite" in document
        assert "append" in document.lower()
        assert "without editing the header" in document or (
            "never edit" in document and "header" in document
        )
        # No shipped instruction may tell the architect to write the
        # returned header into a file it creates itself.
        assert "Use its returned header as the first task content" not in document
        assert "Use the returned serialized header as the first task content" not in (
            document
        )
        assert "does not authorize or write the task" not in document
        assert "does not \n authorize the task, write a file" not in document

    assert "at most 5 lines" in architect
    assert "operator-bypass" in architect
    assert "declared" in architect and "consent" in architect
    assert "byte-identical" in architect
    assert "task_id" in architect and "objective" in architect
    assert "explicit yes" in architect or "explicit operator consent" in architect
    assert "only the serialized signed header" in skill
    assert "bounded writer" in skill
    assert "archived verbatim" in skill
    assert "at most 5 lines" in shipped_template
    assert "byte-identical" in shipped_template
    assert "operator-bypass" in shipped_template
    assert "bounded writer" in shipped_template
    assert "only the serialized signed header" in shipped_template
    # Byte-identity is determined authoritatively by the tool, not by the
    # architect's pre-call classification.
    for document in (architect, skill, template, shipped_template):
        assert "authoritatively by the tool" in document
    assert "classification/consent flow" in architect


def test_planner_decide_stack_is_project_independent() -> None:
    root = Path(__file__).parents[1]
    planner = " ".join(
        (root / "libraries/agents/planner.md").read_text(encoding="utf-8").split()
    )

    assert "`decide_stack` is project-independent" in planner
    assert "MUST NOT include a `directory` field" in planner
    assert (
        "`implement_stack` calls MUST include the trusted project's `directory` "
        "field" in planner
    )
    assert "`decide_stack` and `implement_stack` calls MUST include" not in planner
    assert "Call `decide_stack` with the brief and `directory`" not in planner


def test_planner_and_adopter_bind_handoff_is_two_phase() -> None:
    root = Path(__file__).parents[1]
    for identifier in ("planner", "adopter"):
        contract = " ".join(
            (root / f"libraries/agents/{identifier}.md")
            .read_text(encoding="utf-8")
            .split()
        )
        assert "`list_skills`" in contract
        assert "`bind_skills`" in contract
        assert "explicit user confirmation" in contract
        assert "restart the harness and choose `architect`" in contract
        assert "explicit context-bootstrap prompt" in contract


def test_mcp_interface_doc_matches_implemented_tools() -> None:
    root = Path(__file__).parents[1]
    doc = " ".join(
        (root / "docs/mcp-interface.md").read_text(encoding="utf-8").split()
    )

    # Stale contract claims must not reappear in the MCP interface doc.
    assert "for a registered project" not in doc
    assert "does not write task files" not in doc
    # decide_stack remains project-independent and catalog-backed.
    assert "`decide_stack`" in doc
    assert "project-independent" in doc
    assert "catalog-backed" in doc
    # sign_task creates only the signed header in the resolved instance.
    assert "`sign_task`" in doc
    assert "creates only the signed header" in doc
    assert "`list_skills`" in doc
    assert "`bind_skills`" in doc
    assert "harness restart" in doc
    assert "selection of `architect`" in doc
    assert "body-free" in doc


def test_finding_analysis_result_cannot_authorize_correction_or_promotion() -> None:
    result = ReviewFindingsResult(
        status="human_review_required",
        findings=(),
        original_findings_preserved=True,
        automatic_correction=False,
        automatic_promotion=False,
    )

    assert result.original_findings_preserved
    assert result.automatic_correction is False
    assert result.automatic_promotion is False
