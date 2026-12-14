from __future__ import annotations

import json
from pathlib import Path

from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.adapters.mcp.findings_schemas import _RESUME_FINDINGS_OUTPUT_SCHEMA
from harpia.engine import dispatcher
from harpia.engine.use_cases.resume_findings import (
    ResumeFindingsResult,
    ResumeFindingSummary,
    ResumeParticipant,
)
from harpia.tasks.review_report import SystemOneReviewSummary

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


async def test_mcp_resume_findings_has_closed_serialized_shape(monkeypatch) -> None:
    def dispatch(request, **kwargs):
        del kwargs
        return ResumeFindingsResult(
            task_id="TASK-1",
            family_id="fam_0123456789abcdef0123456789abcdef",
            instance_id="inst_0123456789abcdef0123456789abcdef",
            resolved_root=Path("/tmp/project"),
            participants=(
                ResumeParticipant(
                    participant_id="reviewer",
                    report_path=Path("/tmp/project/.harpia/tasks/findings/TASK-1/reviewer.md"),
                    submission_sha256="a" * 64,
                    findings=(
                        ResumeFindingSummary(
                            finding_id="F-1",
                            level="High",
                            position=0,
                            summary="Summary.",
                            cause="Cause.",
                            impact="Impact.",
                            potential_solution="Correction.",
                            references=("ref:1",),
                            system_one_review=SystemOneReviewSummary(
                                status="alert_detected",
                                disposition="flagged",
                                triage=("needs_attention",),
                                alerts=("EVIDENCE_INCONSISTENCY",),
                                diagnostics=(),
                            ),
                        ),
                    ),
                ),
            ),
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        names = {tool.name for tool in await client.list_tools()}
        assert "resume_findings" in names
        result = await client.call_tool(
            "resume_findings", {"directory": "/tmp/project"}
        )
    payload = json.loads(result.content[0].text)
    assert payload["task_id"] == "TASK-1"
    assert payload["participants"][0]["participant_id"] == "reviewer"
    assert payload["participants"][0]["findings"][0]["system_one_review"] == {
        "status": "alert_detected",
        "disposition": "flagged",
        "triage": ["needs_attention"],
        "alerts": ["EVIDENCE_INCONSISTENCY"],
        "diagnostics": [],
    }
    assert payload["participants"][0]["report_path"].endswith("/reviewer.md")
    assert "missing_participants" not in payload
    assert "expected_participants" not in payload
    json.dumps(payload)


def test_resume_output_schema_is_closed() -> None:
    schema = _RESUME_FINDINGS_OUTPUT_SCHEMA
    assert schema["additionalProperties"] is False
    participant = schema["properties"]["participants"]["items"]
    assert participant["additionalProperties"] is False
    review = participant["properties"]["findings"]["items"]["properties"][
        "system_one_review"
    ]
    assert set(review["required"]) == {
        "status",
        "disposition",
        "triage",
        "alerts",
        "diagnostics",
    }
    assert review["additionalProperties"] is False


async def test_mcp_resume_end_to_end_on_temporary_instance(
    tmp_path: Path,
) -> None:
    task_path = tmp_path / ".harpia/tasks/current.md"
    task_path.parent.mkdir(parents=True)
    _write_instance(tmp_path)
    task_path.write_text(TASK, encoding="utf-8")
    findings_dir = tmp_path / ".harpia/tasks/findings/TASK-1"
    findings_dir.mkdir(parents=True)
    (findings_dir / "reviewer.md").write_text(
        "---\n"
        "participant_id: reviewer\n"
        "task_id: TASK-1\n"
        "family_id: fam_0123456789abcdef0123456789abcdef\n"
        "instance_id: inst_0123456789abcdef0123456789abcdef\n"
        f"submission_sha256: {'b' * 64}\n"
        "findings:\n"
        "- id: F-1\n"
        "  level: Low\n"
        "  position: 0\n"
        "  summary: Summary.\n"
        "  cause: Cause.\n"
        "  impact: Impact.\n"
        "  potential_solution: Correction.\n"
        "  references: ['ref:1']\n"
        "  system_one_review:\n"
        "    status: no_suspicion_detected\n"
        "    disposition: consistent\n"
        "    triage: []\n"
        "    alerts: []\n"
        "    diagnostics: []\n"
        "---\n"
        "body that must not be parsed: [broken\n",
        encoding="utf-8",
    )
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "resume_findings", {"directory": str(tmp_path)}
        )
    payload = json.loads(result.content[0].text)
    assert payload["participants"][0]["findings"][0]["id"] == "F-1"
    assert payload["participants"][0]["findings"][0]["level"] == "Low"
