from __future__ import annotations

from pathlib import Path

import pytest

from harpia.config.global_config import GlobalConfig
from harpia.decider.ollaya_client import ChoiceDecision, MultiChoiceDecision
from harpia.decider.service import DecisionService
from harpia.engine.requests import ResumeFindingsRequest, ReviewFinding
from harpia.engine.use_cases.resume_findings import (
    ResumeFindingsError,
    resume_findings,
)
from harpia.engine.use_cases.review_findings import review_findings

TASK = """---
signature_version: 2
task_id: TASK-1
kind: standard
status: active
date: '2026-12-05'
module: review
objective: Analyze review findings
scope_summary: Only the read-only review adapter
keywords: [review]
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task body

## Acceptance criteria

- [ ] Preserve finding identity.
"""


class FakeClient:
    def __init__(self, choices: list[str] | None = None) -> None:
        self.calls: list[dict[str, object]] = []
        self.choices = choices or [
            "aligned",
            "within",
            "reachable",
            "proportionate",
            "aligned",
        ]

    def decide_many(self, **kwargs: object) -> MultiChoiceDecision:
        self.calls.append(kwargs)
        options = kwargs["options"]
        assert isinstance(options, dict)
        answers = {}
        for (key, option_set), choice in zip(
            options.items(), self.choices, strict=True
        ):
            assert choice in {option["id"] for option in option_set}
            answers[key] = ChoiceDecision(
                "test", {choice: 0.9, "unclear": 0.1}, choice=choice
            )
        return MultiChoiceDecision("test", answers)


def _write_instance(root: Path) -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        """schema_version: 2
identity:
  family_id: fam_0123456789abcdef0123456789abcdef
  family_name: Example
  instance_id: inst_0123456789abcdef0123456789abcdef
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: null
project:
  name: Example
stack: {id: null, catalog_version: null}
harnesses: [Codex]
libraries: {agents_version: null, skills_version: null}
""",
        encoding="utf-8",
    )


def _setup(root: Path) -> None:
    task_path = root / ".harpia/tasks/current.md"
    task_path.parent.mkdir(parents=True, exist_ok=True)
    _write_instance(root)
    task_path.write_text(TASK, encoding="utf-8")


def _finding(identifier: str, level: str, position: int = 0) -> ReviewFinding:
    detail = f"Detail for {identifier}."
    return ReviewFinding(
        finding_id=identifier,
        source="reviewer.md:10",
        content=detail,
        references=("reviewer.md:10",),
        fields=(
            ("level", level),
            ("summary", f"Summary for {identifier}."),
            ("cause", f"Cause for {identifier}."),
            ("impact", f"Impact for {identifier}."),
            ("evidence", f"Evidence for {identifier}."),
            ("violated_criterion", "Preserve finding identity."),
            ("detail", detail),
            ("potential_solution", f"Correction for {identifier}."),
        ),
        position=position,
    )


def _submit(root: Path, participant: str, *findings: ReviewFinding, choices=None):
    from harpia.engine.requests import ReviewFindingsRequest

    client = FakeClient(choices)
    result = review_findings(
        ReviewFindingsRequest(root, tuple(findings), participant_id=participant),
        service=DecisionService(client),
    )
    return result, client


def test_resume_empty_when_no_reports_present(tmp_path: Path) -> None:
    _setup(tmp_path)
    result = resume_findings(ResumeFindingsRequest(tmp_path))
    assert result.task_id == "TASK-1"
    assert result.family_id == "fam_0123456789abcdef0123456789abcdef"
    assert result.instance_id == "inst_0123456789abcdef0123456789abcdef"
    assert result.participants == ()


def test_resume_returns_present_participants_level_ordered_from_front_matter_only(
    tmp_path: Path,
) -> None:
    _setup(tmp_path)
    low = _finding("F-low", "Low", position=0)
    crit = _finding("F-crit", "Critical", position=1)
    submitted, _ = _submit(tmp_path, "reviewer", low, crit)
    _submit(
        tmp_path,
        "qa-regression-reviewer",
        _finding("F-med", "Medium", position=0),
        choices=["inconsistent", "within", "reachable", "proportionate", "aligned"],
    )
    # Corrupt every body: resume must succeed from front matter alone and
    # therefore must not parse the bodies.
    for report in (tmp_path / ".harpia/tasks/findings/TASK-1").glob("*.md"):
        text = report.read_text(encoding="utf-8")
        closing = text.index("\n---\n", 4) + 5
        report.write_text(
            text[:closing] + "BODY-THAT-MUST-NOT-BE-PARSED\n", encoding="utf-8"
        )

    result = resume_findings(ResumeFindingsRequest(tmp_path))

    assert [item.participant_id for item in result.participants] == [
        "qa-regression-reviewer",
        "reviewer",
    ]
    reviewer = result.participants[1]
    assert reviewer.report_path == submitted.report_path
    assert reviewer.submission_sha256 == submitted.submission_sha256
    assert [entry.finding_id for entry in reviewer.findings] == ["F-crit", "F-low"]
    top = reviewer.findings[0]
    assert top.level == "Critical"
    assert top.position == 1
    assert top.summary == "Summary for F-crit."
    assert top.cause == "Cause for F-crit."
    assert top.impact == "Impact for F-crit."
    assert top.potential_solution == "Correction for F-crit."
    assert top.references == ("reviewer.md:10",)
    assert top.system_one_review.status == "no_suspicion_detected"
    assert top.system_one_review.disposition == "consistent"
    assert top.system_one_review.triage == ()
    qa = result.participants[0]
    assert qa.findings[0].system_one_review.disposition == "flagged"
    assert qa.findings[0].system_one_review.triage == ("needs_attention",)
    # No missing-participant claim is exposed.
    assert not hasattr(result, "missing_participants")
    assert not hasattr(result, "expected_participants")


def test_resume_resolves_subdirectory_and_is_write_free(tmp_path: Path) -> None:
    _setup(tmp_path)
    _submit(tmp_path, "reviewer", _finding("F-1", "High", position=0))
    before = {
        path: path.read_bytes()
        for path in (tmp_path / ".harpia/tasks/findings/TASK-1").glob("*.md")
    }
    deep = tmp_path / "src" / "deep"
    deep.mkdir(parents=True)
    result = resume_findings(ResumeFindingsRequest(deep))
    assert len(result.participants) == 1
    after = {
        path: path.read_bytes()
        for path in (tmp_path / ".harpia/tasks/findings/TASK-1").glob("*.md")
    }
    assert after == before


def test_resume_invalid_marker_and_symlinked_report_fail_closed(tmp_path: Path) -> None:
    _setup(tmp_path)
    nested = tmp_path / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia/project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    with pytest.raises((ResumeFindingsError, ValueError)):
        resume_findings(ResumeFindingsRequest(nested))

    findings_dir = tmp_path / ".harpia/tasks/findings/TASK-1"
    findings_dir.mkdir(parents=True)
    outside = tmp_path / "outside.md"
    outside.write_text("---\nparticipant_id: reviewer\n---\nbody\n", encoding="utf-8")
    (findings_dir / "reviewer.md").symlink_to(outside)
    with pytest.raises(ResumeFindingsError):
        resume_findings(ResumeFindingsRequest(tmp_path))


def test_resume_malformed_front_matter_fails_closed(tmp_path: Path) -> None:
    _setup(tmp_path)
    findings_dir = tmp_path / ".harpia/tasks/findings/TASK-1"
    findings_dir.mkdir(parents=True)
    (findings_dir / "reviewer.md").write_text(
        "---\nparticipant_id: reviewer\n---\nbody\n", encoding="utf-8"
    )
    with pytest.raises(ResumeFindingsError):
        resume_findings(ResumeFindingsRequest(tmp_path))


def test_resume_symlinked_findings_directory_fails_closed(tmp_path: Path) -> None:
    _setup(tmp_path)
    _submit(tmp_path, "reviewer", _finding("F-1", "Low", position=0))
    tasks_dir = tmp_path / ".harpia/tasks"
    real_findings = tasks_dir / "findings"
    aside = tmp_path / "aside-findings"
    real_findings.rename(aside)
    real_findings.symlink_to(aside, target_is_directory=True)
    with pytest.raises(ResumeFindingsError):
        resume_findings(ResumeFindingsRequest(tmp_path))


def _mutate_front_matter(report: Path, mutate) -> None:
    import yaml

    text = report.read_text(encoding="utf-8")
    closing = text.index("\n---\n", 4)
    front = yaml.safe_load(text[4:closing])
    body = text[closing + 5 :]
    mutate(front)
    dumped = yaml.safe_dump(front, sort_keys=False, allow_unicode=True)
    report.write_text("---\n" + dumped + "---\n" + body, encoding="utf-8")


def test_resume_rejects_noncanonical_front_matter(tmp_path: Path) -> None:
    _setup(tmp_path)
    _submit(
        tmp_path,
        "reviewer",
        _finding("F-1", "Critical", position=0),
        _finding("F-2", "Low", position=1),
    )
    report = tmp_path / ".harpia/tasks/findings/TASK-1/reviewer.md"
    original = report.read_bytes()

    def invented_alert(front) -> None:
        review = front["findings"][0]["system_one_review"]
        review["status"] = "alert_detected"
        review["disposition"] = "flagged"
        review["alerts"] = ["INVENTED_ALERT"]
        review["triage"] = []
        review["diagnostics"] = []

    def alert_under_consistent(front) -> None:
        review = front["findings"][0]["system_one_review"]
        review["alerts"] = ["EVIDENCE_INCONSISTENCY"]
        review["triage"] = ["needs_attention"]

    def alert_status_without_alerts(front) -> None:
        review = front["findings"][0]["system_one_review"]
        review["status"] = "alert_detected"
        review["disposition"] = "flagged"

    def diagnostics_under_alert(front) -> None:
        review = front["findings"][0]["system_one_review"]
        review["status"] = "alert_detected"
        review["disposition"] = "flagged"
        review["alerts"] = ["EVIDENCE_INCONSISTENCY"]
        review["triage"] = ["needs_attention"]
        review["diagnostics"] = ["some_diagnostic"]

    def duplicate_positions(front) -> None:
        front["findings"][1]["position"] = front["findings"][0]["position"]

    def duplicate_references(front) -> None:
        front["findings"][0]["references"] = ["ref:1", "ref:1"]

    def padded_summary(front) -> None:
        front["findings"][0]["summary"] = "  Summary for F-1.  "

    def blank_diagnostic(front) -> None:
        review = front["findings"][0]["system_one_review"]
        review["status"] = "human_review_required"
        review["disposition"] = "human_review_required"
        review["diagnostics"] = ["  "]

    cases = [
        invented_alert,
        alert_under_consistent,
        alert_status_without_alerts,
        diagnostics_under_alert,
        duplicate_positions,
        duplicate_references,
        padded_summary,
        blank_diagnostic,
    ]
    for mutate in cases:
        report.write_bytes(original)
        _mutate_front_matter(report, mutate)
        with pytest.raises(ResumeFindingsError):
            resume_findings(ResumeFindingsRequest(tmp_path))

    # The untouched generated report still resumes.
    report.write_bytes(original)
    result = resume_findings(ResumeFindingsRequest(tmp_path))
    assert [item.participant_id for item in result.participants] == ["reviewer"]


def test_resume_reads_only_front_matter_with_invalid_utf8_body(
    tmp_path: Path,
) -> None:
    _setup(tmp_path)
    _submit(tmp_path, "reviewer", _finding("F-1", "High", position=0))
    report = tmp_path / ".harpia/tasks/findings/TASK-1/reviewer.md"
    data = report.read_bytes()
    closing = data.index(b"\n---\n", 4) + 5
    report.write_bytes(data[:closing] + b"\xff\xfe invalid utf-8 body \x80\n")

    result = resume_findings(ResumeFindingsRequest(tmp_path))

    assert len(result.participants) == 1
    assert result.participants[0].findings[0].finding_id == "F-1"


def test_resume_provider_none_config_is_irrelevant_to_read_path(tmp_path: Path) -> None:
    # Resume never consults a decider; a provider:none global config must not
    # affect it. This guards against accidental service construction.
    _setup(tmp_path)
    _submit(tmp_path, "reviewer", _finding("F-1", "Low", position=0))
    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "none",
            "endpoint_url": None,
            "model": None,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 120,
            "keep_alive": None,
            "compute_target": "unknown",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    assert config.decider.provider == "none"
    result = resume_findings(ResumeFindingsRequest(tmp_path))
    assert len(result.participants) == 1


def test_legacy_participant_report_still_resumes_after_palette_migration(
    tmp_path: Path,
) -> None:
    # Task 013: reports persisted under superseded gate IDs (written before
    # the specific-13 palette) must keep resuming, while new submissions
    # validate only canonical IDs. The fixture is produced by submitting
    # under the new ID and then rewriting the stored identity to the legacy
    # filename/front matter a pre-migration report carries; resume reads
    # front matter only and never consults the registry.
    _setup(tmp_path)
    submitted, _ = _submit(
        tmp_path,
        "qa-regression-reviewer",
        _finding("F-legacy", "Medium", position=0),
        choices=["inconsistent", "within", "reachable", "proportionate", "aligned"],
    )
    findings_dir = tmp_path / ".harpia/tasks/findings/TASK-1"
    legacy = findings_dir / "qa-engineer.md"
    text = submitted.report_path.read_text(encoding="utf-8")
    legacy.write_text(
        text.replace("qa-regression-reviewer", "qa-engineer"), encoding="utf-8"
    )
    submitted.report_path.unlink()

    result = resume_findings(ResumeFindingsRequest(tmp_path))

    assert [item.participant_id for item in result.participants] == ["qa-engineer"]
    assert result.participants[0].report_path == legacy.resolve()
    assert [
        entry.finding_id for entry in result.participants[0].findings
    ] == ["F-legacy"]


def test_all_superseded_gate_participant_reports_resume(tmp_path: Path) -> None:
    # QA013-002: legacy tolerance must hold for every retired gate ID, not
    # only qa-engineer. One stored report is rewritten under each retired
    # filename/front-matter identity; resume reads front matter only.
    _setup(tmp_path)
    submitted, _ = _submit(
        tmp_path,
        "qa-regression-reviewer",
        _finding("F-legacy-all", "Medium", position=0),
        choices=["inconsistent", "within", "reachable", "proportionate", "aligned"],
    )
    findings_dir = tmp_path / ".harpia/tasks/findings/TASK-1"
    text = submitted.report_path.read_text(encoding="utf-8")
    legacy_ids = (
        "qa-engineer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
        "concept-tester",
    )
    for legacy_id in legacy_ids:
        (findings_dir / f"{legacy_id}.md").write_text(
            text.replace("qa-regression-reviewer", legacy_id), encoding="utf-8"
        )
    submitted.report_path.unlink()

    result = resume_findings(ResumeFindingsRequest(tmp_path))

    assert {item.participant_id for item in result.participants} == set(legacy_ids)
    assert all(
        [entry.finding_id for entry in item.findings] == ["F-legacy-all"]
        for item in result.participants
    )


@pytest.mark.parametrize(
    "superseded_id",
    [
        "qa-engineer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
        "concept-tester",
    ],
)
def test_new_submission_with_superseded_gate_id_is_rejected(
    tmp_path: Path, superseded_id: str
) -> None:
    from harpia.engine.use_cases.review_findings import ParticipantSubmissionError

    _setup(tmp_path)
    with pytest.raises(ParticipantSubmissionError):
        _submit(tmp_path, superseded_id, _finding("F-new", "Low", position=0))
