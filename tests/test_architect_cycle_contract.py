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
    assert CANONICAL_PRIMARY_AGENT_IDS == ("architect", "concept-tester")
    assert set(OPTIONAL_GATE_AGENT_IDS) == {
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    }

    plans = plan_canonical_agent_materialization(tmp_path, "OpenCode")
    agent_ids = {
        item.path.stem
        for plan in plans
        for item in plan.files
        if "/agents/" in item.path.as_posix()
    }
    assert set(CANONICAL_PRIMARY_AGENT_IDS) | set(OPTIONAL_GATE_AGENT_IDS) <= agent_ids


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
