"""Committed real-output chain: sign -> submit -> resume -> promote -> search.

Every producer runs for real through the MCP surface on a temporary
instance; only the decider client is faked. The task header consumed by
the later stages is the actual ``sign_task`` output (with the documented
architect body appended before submission), never a hand-written fixture.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from fastmcp import Client

import harpia.adapters.mcp.runtime as mcp_runtime
import harpia.adapters.mcp.server as server
import harpia.engine.use_cases.sign_task as sign_use_case
from harpia.decider.contracts import ChoiceDecision, MultiChoiceDecision
from harpia.decider.service import DecisionService

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"
TASK_ID = "MIGRATION-CHAIN-1"


def _write_instance(root: Path) -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {FAMILY_ID}
  family_name: Example
  instance_id: {INSTANCE_ID}
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: null
project:
  name: Example
stack: {{id: null, catalog_version: null}}
harnesses: [Codex]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )


@pytest.fixture
def isolated_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    index = tmp_path / "coordination" / "index.yml"
    monkeypatch.setattr(sign_use_case, "coordination_index_path", lambda: index)
    return index


class _ChainDecider:
    """Fake decider client answering review dimensions and search relevance."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def decide_many(
        self, *, questions: Any, options: Any, state: str
    ) -> MultiChoiceDecision:
        self.calls.append(
            {"questions": dict(questions), "options": options, "state": state}
        )
        if isinstance(options, Mapping):
            option_sets = list(options.values())
        else:
            option_sets = [options]
        option_ids = {
            str(option.get("id"))
            for option_set in option_sets
            for option in option_set
        }
        if "relevant" in option_ids:
            answers = {
                key: ChoiceDecision(
                    "test-model",
                    {"relevant": 0.9, "unclear": 0.05, "irrelevant": 0.05},
                    choice="relevant",
                )
                for key in questions
            }
            return MultiChoiceDecision("test-model", answers)
        choices = ["aligned", "within", "reachable", "proportionate", "aligned"]
        items = list(options.items())
        answers = {}
        for (key, option_set), choice in zip(items, choices, strict=True):
            assert choice in {option["id"] for option in option_set}
            answers[key] = ChoiceDecision(
                "test", {choice: 0.9, "unclear": 0.1}, choice=choice
            )
        return MultiChoiceDecision("test", answers)


def _payload(result: Any) -> dict[str, Any]:
    return json.loads(result.content[0].text)


@pytest.mark.asyncio
async def test_sign_submit_resume_promote_search_chain_on_temporary_instance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    isolated_index: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    decider = _ChainDecider()
    service = DecisionService(decider)
    # Only the decider seam is faked; the MCP client, translators,
    # dispatcher, engine use cases, and bounded writers all run for real.
    monkeypatch.setattr(mcp_runtime, "_decision_service", lambda: service)

    async with Client(server.mcp) as client:
        signed = _payload(
            await client.call_tool(
                "sign_task",
                {
                    "directory": str(root),
                    "task_id": TASK_ID,
                    "kind": "standard",
                    "objective": "Verify the migrationchain seam end to end",
                    "scope_summary": "sign submit resume promote search",
                    "module": "migration-review",
                    "keywords": ["migrationchain"],
                },
            )
        )
        assert signed["outcome"] == "created"
        assert signed["task_id"] == TASK_ID
        current = root / ".harpia/tasks/current.md"
        signed_bytes = current.read_bytes()
        assert signed["header_sha256"] == hashlib.sha256(signed_bytes).hexdigest()
        assert b"Acceptance criteria" not in signed_bytes

        # Documented precondition: the architect appends the task body to
        # the real signed header before any participant submission.
        with current.open("a", encoding="utf-8") as handle:
            handle.write(
                "\n# Task body\n\nUnique body marker migrationchainbody.\n"
                "\n## Acceptance criteria\n\n- [ ] Real chain holds.\n"
            )
        assert current.read_bytes().startswith(signed_bytes)

        submitted = _payload(
            await client.call_tool(
                "harpia_review_findings",
                {
                    "directory": str(root),
                    "participant_id": "reviewer",
                    "findings": [
                        {
                            "id": "CHAIN-1",
                            "level": "Medium",
                            "summary": "Chain seam finding.",
                            "cause": "Synthetic cause for the chain test.",
                            "impact": "Synthetic impact of a broken seam.",
                            "evidence": "test_migration_chain temporary instance",
                            "references": ["tests/test_migration_chain.py:1"],
                            "violated_criterion": "Real chain holds.",
                            "detail": "Detailed account of the chain finding.",
                            "potential_solution": "Keep the committed chain.",
                        }
                    ],
                },
            )
        )
        assert submitted["mode"] == "participant"
        assert submitted["outcome"] == "created"
        assert submitted["task_id"] == TASK_ID
        assert submitted["family_id"] == FAMILY_ID
        assert submitted["instance_id"] == INSTANCE_ID
        report_path = Path(submitted["report_path"])
        assert report_path.is_file()
        report_bytes = report_path.read_bytes()

        resumed = _payload(
            await client.call_tool(
                "resume_findings", {"directory": str(root)}
            )
        )
        assert resumed["task_id"] == TASK_ID
        assert len(resumed["participants"]) == 1
        participant = resumed["participants"][0]
        assert participant["participant_id"] == "reviewer"
        assert participant["submission_sha256"] == submitted["submission_sha256"]
        assert participant["findings"][0]["id"] == "CHAIN-1"

        promoted = _payload(
            await client.call_tool(
                "promote_task",
                {
                    "directory": str(root),
                    "status": "promoted",
                    "result_summary": "Chain archived by the committed test.",
                    "verification_summary": "Focused chain test passed.",
                },
            )
        )
        assert promoted["outcome"] == "created"
        assert promoted["task_id"] == TASK_ID
        assert promoted["participants"] == ["reviewer"]
        assert not current.exists()
        archived_path = Path(promoted["archived_task_path"])
        archived_bytes = archived_path.read_bytes()
        assert b"status: promoted" in archived_bytes
        assert b"migrationchainbody" in archived_bytes
        bundle_report = (
            root
            / ".harpia/tasks/past/findings"
            / TASK_ID
            / "reviewer.md"
        )
        assert bundle_report.read_bytes() == report_bytes
        assert not (
            root / ".harpia/tasks/findings" / TASK_ID
        ).exists()

        searched = _payload(
            await client.call_tool(
                "search_past_tasks",
                {
                    "directory": str(root),
                    "question": (
                        "Which prior task verified the migrationchain seam?"
                    ),
                    "keywords": ["migrationchain"],
                },
            )
        )

    assert searched["skipped_count"] == 0
    assert [hit["task_id"] for hit in searched["results"]] == [TASK_ID]
    assert searched["results"][0]["archive_path"] == str(archived_path)
    assert searched["results"][0]["rank_mode"] == "decider"
    assert searched["results"][0]["relevance_choice"] == "relevant"
    assert decider.calls
