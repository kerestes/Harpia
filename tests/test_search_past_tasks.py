"""Focused tests for instance-bound past-task search."""

from __future__ import annotations

import json
import math
import os
import re
from dataclasses import fields
from pathlib import Path
from typing import Any

import pytest

import harpia.engine.use_cases.search_past_tasks as search_module
from harpia.config.global_config import GlobalConfig
from harpia.decider.ollaya_client import ChoiceDecision, MultiChoiceDecision
from harpia.decider.service import DecisionService
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import SearchPastTasksRequest
from harpia.engine.use_cases.search_past_tasks import (
    SearchPastTasksError,
    search_past_tasks,
)

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"


def _provider_none_config() -> GlobalConfig:
    return GlobalConfig(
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


def _header(
    *,
    task_id: str,
    date: str = "2026-01-01",
    keywords: list[str],
    objective: str = "Plain archive",
    scope_summary: str = "Plain scope",
    module: str = "search",
    status: str = "promoted",
    result_summary: str | None = "Archived search work.",
    verification_summary: str | None = "Focused tests passed.",
) -> str:
    def value(raw: str | None) -> str:
        return "null" if raw is None else json.dumps(raw)

    return (
        "---\n"
        "signature_version: 2\n"
        f"task_id: {json.dumps(task_id)}\n"
        "kind: standard\n"
        f"status: {json.dumps(status)}\n"
        f"date: {json.dumps(date)}\n"
        f"module: {json.dumps(module)}\n"
        f"objective: {json.dumps(objective)}\n"
        f"scope_summary: {json.dumps(scope_summary)}\n"
        f"keywords: {json.dumps(list(keywords))}\n"
        "origin_task: null\n"
        "replacement_task: null\n"
        "accepted_findings: []\n"
        f"result_summary: {value(result_summary)}\n"
        f"verification_summary: {value(verification_summary)}\n"
        "source_path: null\n"
        "---\n"
    )


def _archive(root: Path, filename: str, text: str) -> Path:
    past = root / ".harpia" / "tasks" / "past"
    past.mkdir(parents=True, exist_ok=True)
    path = past / filename
    path.write_text(text, encoding="utf-8")
    return path


def _valid_archive(
    root: Path,
    *,
    task_id: str,
    date: str = "2026-01-01",
    keywords: list[str],
    objective: str = "Plain archive",
    scope_summary: str = "Plain scope",
    body: str = "alpha\n",
    filename: str | None = None,
) -> Path:
    name = filename or f"{date}-{task_id}.md"
    return _archive(
        root,
        name,
        _header(
            task_id=task_id,
            date=date,
            keywords=keywords,
            objective=objective,
            scope_summary=scope_summary,
        )
        + body,
    )


def _tree(root: Path) -> dict[str, tuple[Any, ...]]:
    snapshot: dict[str, tuple[Any, ...]] = {}
    for path in sorted(root.rglob("*")):
        relative = str(path.relative_to(root))
        if path.is_symlink():
            snapshot[relative] = ("link", str(path.readlink()))
        elif path.is_dir():
            snapshot[relative] = ("dir",)
        elif path.is_file():
            try:
                data: bytes = path.read_bytes()
            except OSError:
                data = b"<unreadable>"
            snapshot[relative] = ("file", data)
    return snapshot


class MappingClient:
    """Fake decider client that answers from a task-id mapping."""

    def __init__(
        self,
        decisions: dict[str, tuple[str, float]] | None = None,
        *,
        default: tuple[str, float] = ("irrelevant", 0.05),
    ) -> None:
        self.decisions = decisions or {}
        self.default = default
        self.calls: list[dict[str, Any]] = []

    def decide_many(self, *, questions, options, state) -> MultiChoiceDecision:
        self.calls.append(
            {"questions": dict(questions), "options": options, "state": state}
        )
        answers: dict[str, ChoiceDecision] = {}
        for key, prompt in questions.items():
            match = re.search(r'"task_id":\s*"([^"]+)"', prompt)
            task_id = match.group(1) if match else ""
            choice, probability = self.decisions.get(task_id, self.default)
            answers[key] = ChoiceDecision(
                "test-model",
                {
                    "relevant": probability,
                    "unclear": 0.05,
                    "irrelevant": 0.05,
                },
                choice=choice,
            )
        return MultiChoiceDecision("test-model", answers)


class StubClient:
    def __init__(self, responder) -> None:
        self.responder = responder
        self.calls: list[dict[str, Any]] = []

    def decide_many(self, *, questions, options, state):
        self.calls.append(
            {"questions": dict(questions), "options": options, "state": state}
        )
        return self.responder(questions)


def _search(
    root: Path,
    *,
    service: DecisionService | None = None,
    global_config: GlobalConfig | None = None,
    **overrides: Any,
) -> Any:
    values: dict[str, Any] = {
        "directory": root,
        "question": "Which prior work handled alpha retrieval?",
        "keywords": ("alpha",),
        "limit": 10,
        "offset": 0,
    }
    values.update(overrides)
    request = SearchPastTasksRequest(**values)
    if global_config is not None:
        return search_past_tasks(request, service=service, global_config=global_config)
    return search_past_tasks(request, service=service)


def test_request_signature_is_pinned() -> None:
    assert [field.name for field in fields(SearchPastTasksRequest)] == [
        "directory",
        "question",
        "keywords",
        "limit",
        "offset",
    ]
    root = Path("/tmp/project")
    request = SearchPastTasksRequest(root, "Question?", ("alpha",))
    assert request.limit == 10
    assert request.offset == 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("question", ""),
        ("question", "   "),
        ("question", None),
        ("question", 123),
        ("keywords", None),
        ("keywords", ()),
        ("keywords", []),
        ("keywords", ""),
        ("keywords", "alpha"),
        ("keywords", ("alpha", "  ")),
        ("keywords", ("alpha", 123)),
        ("keywords", ("",)),
        ("limit", 0),
        ("limit", 51),
        ("limit", -1),
        ("limit", 1.5),
        ("limit", 10.0),
        ("limit", "10"),
        ("limit", True),
        ("limit", None),
        ("offset", -1),
        ("offset", 0.5),
        ("offset", "0"),
        ("offset", False),
        ("offset", None),
    ],
)
def test_invalid_inputs_rejected_before_scan_or_decider(
    tmp_path: Path, field: str, value: Any
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(root, task_id="TASK-OK", keywords=["alpha"])
    client = MappingClient(default=("relevant", 0.9))
    before = _tree(root)

    with pytest.raises(SearchPastTasksError):
        _search(
            root,
            service=DecisionService(client),
            **{field: value},
        )

    assert client.calls == []
    assert _tree(root) == before


def test_validation_precedes_instance_resolution(tmp_path: Path) -> None:
    client = MappingClient(default=("relevant", 0.9))
    with pytest.raises(SearchPastTasksError):
        _search(
            tmp_path / "missing-instance",
            service=DecisionService(client),
            question="   ",
        )
    assert client.calls == []


def test_fallback_tiers_counts_and_deterministic_order(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    archive_a = _valid_archive(
        root,
        task_id="TASK-A",
        date="2026-01-10",
        keywords=["alpha", "search"],
        objective="Alpha retrieval task",
        scope_summary="Pure Python retrieval",
        body="alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-B",
        date="2026-01-12",
        keywords=["beta"],
        objective="Alpha header search",
        scope_summary="Header alpha mention",
        body="alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-C",
        date="2026-01-13",
        keywords=["beta"],
        objective="Unrelated retrieval",
        scope_summary="Body only mention",
        body="alpha alpha alpha alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-D",
        date="2026-01-14",
        keywords=["beta"],
        objective="No match",
        scope_summary="Nothing here",
        body="nothing relevant\n",
    )
    sentinel = root / ".harpia" / "coordinate-sentinel.txt"
    sentinel.write_text("sentinel\n", encoding="utf-8")
    before = _tree(root)

    result = _search(root, global_config=_provider_none_config())

    assert [item.task_id for item in result.results] == ["TASK-A", "TASK-B", "TASK-C"]
    assert [item.match_tier for item in result.results] == [
        "header_keywords",
        "header",
        "body",
    ]
    assert [item.total_occurrences for item in result.results] == [4, 3, 5]
    assert [item.rank for item in result.results] == [1, 2, 3]
    assert result.keyword_match_counts == {"alpha": 3}
    assert result.scanned_count == 4
    assert result.skipped_count == 0
    assert result.matched_count == 3
    assert result.evaluated_count == 3
    assert result.relevant_count == 0
    assert result.returned_count == 3
    assert result.truncated_evaluated is False
    assert result.has_more is False
    assert result.next_offset is None
    assert result.diagnostics == ("decider_unavailable",)
    assert result.scope_applied == "instance"
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == root.resolve()
    top = result.results[0]
    assert top.archive_path == archive_a.resolve()
    assert top.date == "2026-01-10"
    assert top.status == "promoted"
    assert top.module == "search"
    assert top.objective == "Alpha retrieval task"
    assert top.scope_summary == "Pure Python retrieval"
    assert top.keywords == ("alpha", "search")
    assert top.result_summary == "Archived search work."
    assert top.verification_summary == "Focused tests passed."
    assert top.family_id == FAMILY_ID
    assert top.instance_id == INSTANCE_ID
    assert top.matched_keywords == ("alpha",)
    assert top.rank_mode == "keyword"
    assert top.relevance_choice is None
    assert top.relevance_probability is None
    assert _tree(root) == before


def test_keyword_normalization_counts_and_evaluation_order(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(
        root,
        task_id="TASK-P",
        keywords=["gamma"],
        objective="alpha beta",
        scope_summary="Both terms",
        body="none\n",
    )
    _valid_archive(
        root,
        task_id="TASK-Q",
        keywords=["gamma"],
        objective="alpha alpha alpha",
        scope_summary="alpha alpha alpha alpha alpha",
        body="alpha alpha alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-Z",
        date="2026-02-01",
        keywords=["gamma"],
        body="ALPHA\n",
    )
    _valid_archive(
        root,
        task_id="TASK-A",
        date="2026-01-01",
        keywords=["gamma"],
        body="alpha\n",
    )

    result = _search(
        root,
        global_config=_provider_none_config(),
        keywords=(" Alpha ", "beta", "alpha", " Beta "),
    )

    assert result.keyword_match_counts == {"alpha": 4, "beta": 1}
    # Distinct matched keywords beat total occurrences; date desc beats task_id.
    assert [item.task_id for item in result.results] == [
        "TASK-P",
        "TASK-Q",
        "TASK-Z",
        "TASK-A",
    ]
    by_id = {item.task_id: item for item in result.results}
    assert by_id["TASK-P"].matched_keywords == ("alpha", "beta")
    assert by_id["TASK-P"].total_occurrences == 2
    assert by_id["TASK-Q"].matched_keywords == ("alpha",)
    assert by_id["TASK-Q"].total_occurrences == 12


def test_strict_v2_skips_are_counted_and_nested_files_never_scanned(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(root, task_id="TASK-OK", keywords=["alpha"])
    legacy = _header(task_id="TASK-LEGACY", keywords=["alpha"]).replace(
        "signature_version: 2", "signature_version: 1"
    )
    _archive(root, "2026-01-01-TASK-LEGACY.md", legacy + "alpha\n")
    bom_source = _valid_archive(
        root, task_id="TASK-BOM", keywords=["alpha"], filename="bom.md"
    )
    bom_source.write_bytes(b"\xef\xbb\xbf" + bom_source.read_bytes())
    _archive(root, "malformed.md", "alpha without a header\n")
    _archive(
        root,
        "2026-01-01-TASK-NONCANON.md",
        _header(task_id="TASK-NONCANON", keywords=["search", "alpha"]) + "alpha\n",
    )
    outside = tmp_path / "outside.md"
    outside.write_text(
        _header(task_id="TASK-OUTSIDE", keywords=["alpha"]) + "alpha\n",
        encoding="utf-8",
    )
    past = root / ".harpia" / "tasks" / "past"
    (past / "link.md").symlink_to(outside)
    (past / "folder.md").mkdir()
    unreadable: Path | None = None
    if os.geteuid() != 0:
        unreadable = _valid_archive(
            root,
            task_id="TASK-UNREADABLE",
            keywords=["alpha"],
            filename="unreadable.md",
        )
        unreadable.chmod(0o000)
    _archive(root, "notes.txt", "alpha\n")
    nested = past / "nested"
    nested.mkdir()
    (nested / "nested.md").write_text(
        _header(task_id="TASK-NESTED", keywords=["alpha"]) + "alpha\n",
        encoding="utf-8",
    )
    findings = past / "findings" / "TASK-OK"
    findings.mkdir(parents=True)
    (findings / "reviewer.md").write_text(
        _header(task_id="TASK-FINDING", keywords=["alpha"]) + "alpha\n",
        encoding="utf-8",
    )
    before = _tree(root)

    try:
        result = _search(root, global_config=_provider_none_config())
        after = _tree(root)
    finally:
        if unreadable is not None:
            unreadable.chmod(0o644)

    assert after == before
    assert [item.task_id for item in result.results] == ["TASK-OK"]
    assert result.keyword_match_counts == {"alpha": 1}
    assert result.matched_count == 1
    if unreadable is not None:
        assert result.scanned_count == 8
        assert result.skipped_count == 7
    else:  # pragma: no cover - root can read mode-000 files
        assert result.scanned_count == 7
        assert result.skipped_count == 6


def test_absent_past_and_no_match_return_explicit_empty_pages(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    client = MappingClient(default=("relevant", 0.9))

    absent = _search(root, service=DecisionService(client))
    assert absent.results == ()
    assert absent.diagnostics == ()
    assert absent.keyword_match_counts == {"alpha": 0}
    assert absent.scanned_count == 0
    assert absent.skipped_count == 0
    assert absent.matched_count == 0
    assert absent.evaluated_count == 0
    assert absent.relevant_count == 0
    assert absent.returned_count == 0
    assert absent.truncated_evaluated is False
    assert absent.has_more is False
    assert absent.next_offset is None
    assert client.calls == []

    _valid_archive(
        root,
        task_id="TASK-OTHER",
        keywords=["beta"],
        objective="Plain archive",
        body="nothing matching\n",
    )
    client.calls.clear()
    no_match = _search(
        root,
        service=DecisionService(client),
        keywords=("alpha", "missing"),
    )
    assert no_match.results == ()
    assert no_match.keyword_match_counts == {"alpha": 0, "missing": 0}
    assert no_match.scanned_count == 1
    assert no_match.skipped_count == 0
    assert no_match.matched_count == 0
    assert client.calls == []


@pytest.mark.parametrize("kind", ["past_symlink", "past_file", "tasks_symlink"])
def test_unsafe_past_chain_fails_closed(tmp_path: Path, kind: str) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    tasks = root / ".harpia" / "tasks"
    past = tasks / "past"
    client = MappingClient(default=("relevant", 0.9))
    if kind == "past_symlink":
        outside = tmp_path / "outside-past"
        outside.mkdir()
        (outside / "2026-01-01-TASK-OUTSIDE.md").write_text(
            _header(task_id="TASK-OUTSIDE", keywords=["alpha"]) + "alpha\n",
            encoding="utf-8",
        )
        past.parent.mkdir(parents=True, exist_ok=True)
        past.symlink_to(outside, target_is_directory=True)
    elif kind == "past_file":
        past.parent.mkdir(parents=True, exist_ok=True)
        past.write_text("not a directory\n", encoding="utf-8")
    else:
        past.mkdir(parents=True)
        (past / "2026-01-01-TASK-OK.md").write_text(
            _header(task_id="TASK-OK", keywords=["alpha"]) + "alpha\n",
            encoding="utf-8",
        )
        aside = tmp_path / "aside-tasks"
        tasks.rename(aside)
        tasks.symlink_to(aside, target_is_directory=True)
    before = _tree(root)

    with pytest.raises(SearchPastTasksError) as error:
        _search(root, service=DecisionService(client))

    assert "Past-task archive directory is unsafe" in str(error.value)
    assert str(tmp_path) not in str(error.value)
    assert client.calls == []
    assert _tree(root) == before


def test_search_resolves_subdirectory_to_exact_instance(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(root, task_id="TASK-OK", keywords=["alpha"])
    deep = root / "src" / "deep"
    deep.mkdir(parents=True)

    result = _search(deep, global_config=_provider_none_config())

    assert result.resolved_root == root.resolve()
    assert result.family_id == FAMILY_ID
    assert result.results[0].task_id == "TASK-OK"
    assert result.results[0].archive_path.parent == (
        root / ".harpia" / "tasks" / "past"
    ).resolve()


def test_decider_filters_and_orders_tier_then_probability(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(
        root,
        task_id="TASK-HK1",
        date="2026-02-01",
        keywords=["alpha"],
        objective="Alpha priority",
        body="alpha alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-HK2",
        date="2026-01-01",
        keywords=["alpha"],
        objective="Archive retrieval",
        body="alpha alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-HK3",
        date="2026-03-01",
        keywords=["alpha"],
        objective="Archive retrieval",
        body="alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-H1",
        date="2026-04-01",
        keywords=["beta"],
        objective="alpha alpha alpha alpha",
        scope_summary="alpha alpha",
        body="alpha alpha alpha alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-H2",
        date="2026-01-02",
        keywords=["beta"],
        objective="alpha mention",
        body="nothing\n",
    )
    _valid_archive(
        root,
        task_id="TASK-B1",
        date="2026-05-01",
        keywords=["beta"],
        objective="Plain archive",
        body="BODY-SENTINEL-SECRET " + ("alpha " * 20) + "\n",
    )
    client = MappingClient(
        {
            "TASK-HK1": ("relevant", 0.60),
            "TASK-HK2": ("relevant", 0.90),
            "TASK-HK3": ("unclear", 0.80),
            "TASK-H1": ("relevant", 0.99),
            "TASK-H2": ("irrelevant", 0.01),
            "TASK-B1": ("relevant", 0.99),
        }
    )
    service = DecisionService(client)

    first = _search(
        root,
        service=service,
        question="  Which prior work handled alpha retrieval?  ",
        limit=2,
        offset=0,
    )

    assert [item.task_id for item in first.results] == ["TASK-HK2", "TASK-HK1"]
    assert [item.rank for item in first.results] == [1, 2]
    assert [item.relevance_probability for item in first.results] == [0.90, 0.60]
    assert all(item.relevance_choice == "relevant" for item in first.results)
    assert all(item.rank_mode == "decider" for item in first.results)
    assert first.relevant_count == 4
    assert first.evaluated_count == 6
    assert first.matched_count == 6
    assert first.returned_count == 2
    assert first.has_more is True
    assert first.next_offset == 2
    assert first.diagnostics == ()
    # One lot of six, in deterministic evaluation order, state is stripped,
    # options are the pinned relevance choices, and no body text is sent.
    assert [len(call["questions"]) for call in client.calls] == [6]
    prompts = list(client.calls[0]["questions"].values())
    prompt_task_ids = [
        re.search(r'"task_id":\s*"([^"]+)"', prompt).group(1)  # type: ignore[union-attr]
        for prompt in prompts
    ]
    assert prompt_task_ids == [
        "TASK-HK1",
        "TASK-HK2",
        "TASK-HK3",
        "TASK-H1",
        "TASK-H2",
        "TASK-B1",
    ]
    assert client.calls[0]["state"] == "Which prior work handled alpha retrieval?"
    assert [option["id"] for option in client.calls[0]["options"]] == [
        "relevant",
        "unclear",
        "irrelevant",
    ]
    assert all("BODY-SENTINEL-SECRET" not in prompt for prompt in prompts)
    assert "BODY-SENTINEL-SECRET" not in client.calls[0]["state"]
    assert "BODY-SENTINEL-SECRET" not in repr(first)

    client.calls.clear()
    second = _search(root, service=service, limit=2, offset=2)
    assert [item.task_id for item in second.results] == ["TASK-H1", "TASK-B1"]
    assert [item.rank for item in second.results] == [3, 4]
    assert second.has_more is False
    assert second.next_offset is None
    assert {item.task_id for item in first.results}.isdisjoint(
        item.task_id for item in second.results
    )
    assert {item.task_id for item in first.results} | {
        item.task_id for item in second.results
    } == {"TASK-HK1", "TASK-HK2", "TASK-H1", "TASK-B1"}


def test_decider_lots_of_twenty_in_evaluation_order(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    task_ids = [f"TASK-{index:02d}" for index in range(25)]
    for task_id in task_ids:
        _valid_archive(
            root,
            task_id=task_id,
            keywords=["beta"],
            objective="Plain archive",
            body="alpha\n",
        )
    client = MappingClient(
        {task_id: ("relevant", 0.5) for task_id in task_ids}
    )

    result = _search(
        root,
        service=DecisionService(client),
        question="  Which archive handled alpha?  ",
        limit=25,
    )

    assert [len(call["questions"]) for call in client.calls] == [20, 5]
    prompted: list[str] = []
    for call in client.calls:
        assert call["state"] == "Which archive handled alpha?"
        assert [option["id"] for option in call["options"]] == [
            "relevant",
            "unclear",
            "irrelevant",
        ]
        for prompt in call["questions"].values():
            match = re.search(r'"task_id":\s*"([^"]+)"', prompt)
            assert match is not None
            prompted.append(match.group(1))
    assert prompted == task_ids
    assert [item.task_id for item in result.results] == task_ids
    assert result.relevant_count == 25
    assert result.returned_count == 25


def test_evaluated_window_is_capped_at_two_hundred(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    for index in range(205):
        _valid_archive(
            root,
            task_id=f"TASK-{index:03d}",
            keywords=["beta"],
            objective="Plain archive",
            body="alpha\n",
        )
    client = MappingClient(default=("relevant", 0.9))
    service = DecisionService(client)

    result = _search(root, service=service, limit=50, offset=0)

    assert result.matched_count == 205
    assert result.evaluated_count == 200
    assert result.relevant_count == 200
    assert result.returned_count == 50
    assert result.truncated_evaluated is True
    assert result.has_more is True
    assert result.next_offset == 50
    assert sum(len(call["questions"]) for call in client.calls) == 200
    assert [len(call["questions"]) for call in client.calls] == [20] * 10

    client.calls.clear()
    beyond = _search(root, service=service, limit=10, offset=200)
    assert beyond.results == ()
    assert beyond.evaluated_count == 200
    assert beyond.truncated_evaluated is True
    assert beyond.has_more is False
    assert beyond.next_offset is None


def _answers(questions: dict[str, str]) -> dict[str, ChoiceDecision]:
    return {
        key: ChoiceDecision(
            "test-model",
            {"relevant": 0.9, "unclear": 0.05, "irrelevant": 0.05},
            choice="relevant",
        )
        for key in questions
    }


def _failing_response(questions: dict[str, str]) -> Any:
    del questions
    raise RuntimeError("decider-secret")


def _missing_key_response(questions: dict[str, str]) -> Any:
    answers = _answers(questions)
    answers.pop(next(iter(answers)))
    return MultiChoiceDecision("test-model", answers)


def _extra_key_response(questions: dict[str, str]) -> Any:
    answers = _answers(questions)
    answers["extra"] = ChoiceDecision(
        "test-model", {"relevant": 0.9}, choice="relevant"
    )
    return MultiChoiceDecision("test-model", answers)


def _invalid_choice_response(questions: dict[str, str]) -> Any:
    answers = _answers(questions)
    key = next(iter(answers))
    answers[key] = ChoiceDecision(
        "test-model", {"relevant": 0.9}, choice="maybe"
    )
    return MultiChoiceDecision("test-model", answers)


def _missing_relevant_probability_response(questions: dict[str, str]) -> Any:
    answers = {
        key: ChoiceDecision("test-model", {"unclear": 1.0}, choice="unclear")
        for key in questions
    }
    return MultiChoiceDecision("test-model", answers)


def _nonfinite_probability_response(questions: dict[str, str]) -> Any:
    answers = {
        key: ChoiceDecision("test-model", {"relevant": math.inf}, choice="relevant")
        for key in questions
    }
    return MultiChoiceDecision("test-model", answers)


def _bool_probability_response(questions: dict[str, str]) -> Any:
    answers = {
        key: ChoiceDecision("test-model", {"relevant": True}, choice="relevant")  # type: ignore[dict-item]
        for key in questions
    }
    return MultiChoiceDecision("test-model", answers)


def _none_response(questions: dict[str, str]) -> Any:
    del questions
    return None


@pytest.mark.parametrize(
    "responder",
    [
        _failing_response,
        _missing_key_response,
        _extra_key_response,
        _invalid_choice_response,
        _missing_relevant_probability_response,
        _nonfinite_probability_response,
        _bool_probability_response,
        _none_response,
    ],
)
def test_decider_failures_degrade_whole_window_to_keyword_order(
    tmp_path: Path, responder: Any
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(
        root,
        task_id="TASK-A",
        date="2026-01-01",
        keywords=["alpha"],
        objective="Plain archive",
        body="alpha\n",
    )
    _valid_archive(
        root,
        task_id="TASK-B",
        date="2026-02-01",
        keywords=["beta"],
        objective="Plain archive",
        body="alpha alpha\n",
    )
    client = StubClient(responder)

    result = _search(root, service=DecisionService(client))

    assert [item.task_id for item in result.results] == ["TASK-A", "TASK-B"]
    assert result.diagnostics == ("decider_unavailable",)
    assert result.relevant_count == 0
    assert result.evaluated_count == 2
    assert all(item.rank_mode == "keyword" for item in result.results)
    assert all(item.relevance_choice is None for item in result.results)
    assert all(item.relevance_probability is None for item in result.results)
    assert "decider-secret" not in repr(result)


def test_service_creation_failure_falls_back_without_live_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(root, task_id="TASK-A", keywords=["alpha"])

    def fail_load() -> Any:
        raise RuntimeError("config-secret")

    monkeypatch.setattr(search_module, "load_global_config", fail_load)
    result = _search(root)

    assert [item.task_id for item in result.results] == ["TASK-A"]
    assert result.diagnostics == ("decider_unavailable",)
    assert result.results[0].rank_mode == "keyword"
    assert "config-secret" not in repr(result)


def test_dispatch_routes_search_with_decision_service(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _valid_archive(root, task_id="TASK-A", keywords=["alpha"])
    client = MappingClient({"TASK-A": ("relevant", 0.75)})

    result = dispatch(
        SearchPastTasksRequest(root, "Which work used alpha?", ("alpha",)),
        service=DecisionService(client),
    )

    assert result.results[0].task_id == "TASK-A"
    assert result.results[0].rank_mode == "decider"
    assert result.results[0].relevance_probability == 0.75


def test_architect_guidance_is_conditional_and_outside_cycle(tmp_path: Path) -> None:
    del tmp_path
    document = (
        Path(__file__).resolve().parent.parent / "libraries/agents/architect.md"
    ).read_text(encoding="utf-8")
    normalized = " ".join(document.split())
    heading_at = document.index("## Past-task search")
    cycle_at = normalized.index("15. For correction")
    assert "search_past_tasks" in normalized
    assert "deliberate" in normalized.lower()
    assert "non-routine" in normalized.lower()
    assert "concrete question" in normalized.lower()
    assert "never automatic per cycle" in normalized.lower()
    assert "Prefer `search_past_tasks` over manually searching `past/`" in normalized
    assert "keywords are required" in normalized.lower()
    assert "specific standalone question" in normalized.lower()
    assert "never \"related to the current task\"" in normalized.lower()
    assert "never name an expected file" in normalized.lower()
    assert "keyword_match_counts" in normalized
    assert "fewer" in normalized.lower() and "distinctive" in normalized.lower()
    assert "bounded default pages" in normalized.lower()
    assert "read returned paths on demand" in normalized.lower()
    assert "empty result is not proof" in normalized.lower()
    # The section follows the numbered canonical cycle rather than joining it.
    assert heading_at > document.index("15. For correction")
    assert cycle_at is not None
