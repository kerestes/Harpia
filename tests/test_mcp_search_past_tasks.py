"""Focused tests for the MCP search_past_tasks adapter."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from fastmcp import Client

import harpia.adapters.mcp.runtime as mcp_runtime
import harpia.adapters.mcp.server as server
import harpia.engine.use_cases.search_past_tasks as search_module
from harpia.adapters.mcp.contracts import SearchPastTasksInput
from harpia.adapters.mcp.task_finalization import (
    _SEARCH_PAST_TASKS_OUTPUT_SCHEMA,
    to_search_past_tasks_request,
)
from harpia.config.global_config import GlobalConfig
from harpia.decider.ollaya_client import ChoiceDecision, MultiChoiceDecision
from harpia.decider.service import DecisionService
from harpia.engine import dispatcher
from harpia.engine.use_cases.search_past_tasks import (
    SearchPastTasksHit,
    SearchPastTasksResult,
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
        harness={"name": "OpenCode", "model_preferences": []},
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


def _archive(
    root: Path,
    *,
    task_id: str,
    keywords: list[str],
    objective: str = "Plain archive",
    body: str = "alpha\n",
    date: str = "2026-01-01",
) -> Path:
    past = root / ".harpia" / "tasks" / "past"
    past.mkdir(parents=True, exist_ok=True)
    path = past / f"{date}-{task_id}.md"
    path.write_text(
        "---\n"
        "signature_version: 2\n"
        f"task_id: {json.dumps(task_id)}\n"
        "kind: standard\n"
        "status: promoted\n"
        f"date: {json.dumps(date)}\n"
        "module: search\n"
        f"objective: {json.dumps(objective)}\n"
        "scope_summary: Plain scope\n"
        f"keywords: {json.dumps(keywords)}\n"
        "origin_task: null\n"
        "replacement_task: null\n"
        "accepted_findings: []\n"
        "result_summary: Archived search work.\n"
        "verification_summary: Focused tests passed.\n"
        "source_path: null\n"
        "---\n" + body,
        encoding="utf-8",
    )
    return path


class MappingClient:
    def __init__(self, decisions: dict[str, tuple[str, float]]) -> None:
        self.decisions = decisions
        self.calls: list[dict[str, Any]] = []

    def decide_many(self, *, questions, options, state) -> MultiChoiceDecision:
        self.calls.append(
            {"questions": dict(questions), "options": options, "state": state}
        )
        answers: dict[str, ChoiceDecision] = {}
        for key, prompt in questions.items():
            match = re.search(r'"task_id":\s*"([^"]+)"', prompt)
            task_id = match.group(1) if match else ""
            choice, probability = self.decisions.get(
                task_id, ("irrelevant", 0.05)
            )
            answers[key] = ChoiceDecision(
                "test-model",
                {"relevant": probability, "unclear": 0.05, "irrelevant": 0.05},
                choice=choice,
            )
        return MultiChoiceDecision("test-model", answers)


def _stub_result() -> SearchPastTasksResult:
    return SearchPastTasksResult(
        family_id=FAMILY_ID,
        instance_id=INSTANCE_ID,
        resolved_root=Path("/tmp/project"),
        scope_applied="instance",
        diagnostics=(),
        keyword_match_counts={"alpha": 1, "beta": 0},
        scanned_count=2,
        skipped_count=1,
        matched_count=1,
        evaluated_count=1,
        relevant_count=1,
        returned_count=1,
        truncated_evaluated=False,
        has_more=False,
        next_offset=None,
        results=(
            SearchPastTasksHit(
                rank=1,
                task_id="TASK-1",
                date="2026-01-01",
                status="promoted",
                module="search",
                objective="Plain archive",
                scope_summary="Plain scope",
                keywords=("alpha",),
                result_summary="Archived search work.",
                verification_summary="Focused tests passed.",
                family_id=FAMILY_ID,
                instance_id=INSTANCE_ID,
                archive_path=Path("/tmp/project/.harpia/tasks/past/2026-01-01-TASK-1.md"),
                match_tier="header_keywords",
                matched_keywords=("alpha",),
                total_occurrences=2,
                rank_mode="decider",
                relevance_choice="relevant",
                relevance_probability=0.9,
            ),
        ),
    )


def _args(root: Path, **overrides: Any) -> dict[str, Any]:
    values: dict[str, Any] = {
        "directory": str(root),
        "question": "Which prior work handled alpha retrieval?",
        "keywords": ["alpha"],
    }
    values.update(overrides)
    return values


def _payload(result: Any) -> dict[str, Any]:
    return json.loads(result.content[0].text)


def test_translator_normalizes_keywords_and_applies_defaults() -> None:
    request = to_search_past_tasks_request(
        SearchPastTasksInput(
            directory="/tmp/project",
            question="  Which work used alpha?  ",
            keywords=[" Alpha ", "alpha", "BETA", " beta "],
        )
    )
    assert request.directory == Path("/tmp/project")
    assert request.question == "  Which work used alpha?  "
    assert request.keywords == ("alpha", "beta")
    assert request.limit == 10
    assert request.offset == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"directory": ""},
        {"directory": "   "},
        {"directory": None},
        {"directory": 123},
        {"question": ""},
        {"question": "   "},
        {"question": None},
        {"question": 123},
        {"keywords": None},
        {"keywords": []},
        {"keywords": "alpha"},
        {"keywords": ["alpha", " "]},
        {"keywords": ["alpha", 123]},
        {"keywords": [""]},
        {"limit": 0},
        {"limit": 51},
        {"limit": -1},
        {"limit": 1.5},
        {"limit": 10.0},
        {"limit": "10"},
        {"limit": True},
        {"limit": None},
        {"offset": -1},
        {"offset": 0.5},
        {"offset": "0"},
        {"offset": False},
        {"offset": None},
    ],
)
def test_translator_rejects_invalid_arguments_sanitized(
    overrides: dict[str, Any],
) -> None:
    values: dict[str, Any] = {
        "directory": "/tmp/project-sentinel",
        "question": "Which work used SECRETKEYWORD?",
        "keywords": ["alpha"],
        "limit": 10,
        "offset": 0,
    }
    values.update(overrides)
    with pytest.raises(ValueError) as error:
        to_search_past_tasks_request(SearchPastTasksInput(**values))
    assert "SECRETKEYWORD" not in str(error.value)
    assert "/tmp/project-sentinel" not in str(error.value)


@pytest.mark.asyncio
async def test_mcp_search_past_tasks_translates_and_has_closed_schema(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[Any] = []
    seen_kwargs: list[dict[str, Any]] = []

    def dispatch(request: Any, **kwargs: Any) -> Any:
        seen.append(request)
        seen_kwargs.append(kwargs)
        return _stub_result()

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        result = await client.call_tool(
            "search_past_tasks",
            _args(
                Path("/tmp/project"),
                keywords=[" Alpha ", "alpha", "Beta"],
                limit=5,
                offset=2,
            ),
        )

    tool = tools["search_past_tasks"]
    assert "Instance-bound" in (tool.description or "")
    assert set(tool.input_schema["properties"]) == {
        "directory",
        "question",
        "keywords",
        "limit",
        "offset",
    }
    schema = tool.output_schema
    assert schema["additionalProperties"] is False
    assert set(schema["properties"]) == {
        "family_id",
        "instance_id",
        "resolved_root",
        "scope_applied",
        "diagnostics",
        "keyword_match_counts",
        "scanned_count",
        "skipped_count",
        "matched_count",
        "evaluated_count",
        "relevant_count",
        "returned_count",
        "truncated_evaluated",
        "has_more",
        "next_offset",
        "results",
    }
    item_schema = schema["properties"]["results"]["items"]
    assert item_schema["additionalProperties"] is False
    assert set(item_schema["properties"]) == {
        "rank",
        "task_id",
        "date",
        "status",
        "module",
        "objective",
        "scope_summary",
        "keywords",
        "result_summary",
        "verification_summary",
        "family_id",
        "instance_id",
        "archive_path",
        "match_tier",
        "matched_keywords",
        "total_occurrences",
        "rank_mode",
        "relevance_choice",
        "relevance_probability",
    }
    assert set(item_schema["required"]) == set(item_schema["properties"])

    request = seen[0]
    assert request.directory == Path("/tmp/project")
    assert request.question == "Which prior work handled alpha retrieval?"
    assert request.keywords == ("alpha", "beta")
    assert request.limit == 5
    assert request.offset == 2
    assert "service" in seen_kwargs[0]

    payload = _payload(result)
    assert payload["family_id"] == FAMILY_ID
    assert payload["instance_id"] == INSTANCE_ID
    assert payload["resolved_root"] == "/tmp/project"
    assert payload["scope_applied"] == "instance"
    assert payload["diagnostics"] == []
    assert payload["keyword_match_counts"] == {"alpha": 1, "beta": 0}
    assert payload["scanned_count"] == 2
    assert payload["next_offset"] is None
    assert payload["results"][0]["task_id"] == "TASK-1"
    assert payload["results"][0]["archive_path"].endswith("2026-01-01-TASK-1.md")
    assert payload["results"][0]["rank_mode"] == "decider"
    assert payload["results"][0]["relevance_probability"] == 0.9
    json.dumps(payload)


def test_search_past_tasks_output_schema_is_closed() -> None:
    schema = _SEARCH_PAST_TASKS_OUTPUT_SCHEMA
    assert schema["additionalProperties"] is False
    result_item = schema["properties"]["results"]["items"]
    assert result_item["additionalProperties"] is False
    assert result_item["properties"]["match_tier"]["enum"] == [
        "header_keywords",
        "header",
        "body",
    ]
    assert result_item["properties"]["rank_mode"]["enum"] == ["decider", "keyword"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "overrides",
    [
        {"question": "   "},
        {"keywords": []},
        {"keywords": ["alpha", " "]},
        {"keywords": "alpha"},
        {"limit": 0},
        {"limit": 51},
        {"limit": True},
        {"offset": -1},
        {"offset": False},
    ],
)
async def test_mcp_search_rejects_invalid_before_dispatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, overrides: dict[str, Any]
) -> None:
    seen: list[Any] = []

    def dispatch(request: Any, **kwargs: Any) -> Any:
        del kwargs
        seen.append(request)
        return _stub_result()

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid search_past_tasks arguments"):
            await client.call_tool(
                "search_past_tasks", _args(tmp_path / "sentinel-dir", **overrides)
            )
    assert seen == []


@pytest.mark.asyncio
async def test_mcp_search_rejects_missing_and_extra_arguments(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[Any] = []

    def dispatch(request: Any, **kwargs: Any) -> Any:
        del kwargs
        seen.append(request)
        return _stub_result()

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid search_past_tasks arguments"):
            await client.call_tool(
                "search_past_tasks",
                {"directory": str(tmp_path), "question": "Question?"},
            )
        with pytest.raises(
            Exception, match="Invalid search_past_tasks arguments"
        ) as error:
            await client.call_tool(
                "search_past_tasks", _args(tmp_path, unexpected="sentinel-extra")
            )
    assert str(tmp_path) not in str(error.value)
    assert "sentinel-extra" not in str(error.value)
    assert seen == []


@pytest.mark.asyncio
async def test_mcp_search_end_to_end_decider_on_temporary_instance(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _archive(root, task_id="TASK-HK", keywords=["alpha"], body="alpha\n")
    _archive(
        root,
        task_id="TASK-BODY",
        keywords=["beta"],
        objective="Plain archive",
        body="BODY-SENTINEL alpha\n",
    )
    _archive(
        root,
        task_id="TASK-LOW",
        keywords=["beta"],
        objective="Plain archive",
        body="alpha\n",
    )
    client = MappingClient(
        {
            "TASK-HK": ("relevant", 0.7),
            "TASK-BODY": ("relevant", 0.99),
            "TASK-LOW": ("irrelevant", 0.01),
        }
    )
    monkeypatch.setattr(
        mcp_runtime, "_decision_service", lambda: DecisionService(client)
    )
    before = {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }

    async with Client(server.mcp) as mcp_client:
        result = await mcp_client.call_tool(
            "search_past_tasks", _args(root, keywords=["alpha"], limit=10)
        )

    payload = _payload(result)
    assert [item["task_id"] for item in payload["results"]] == ["TASK-HK", "TASK-BODY"]
    assert payload["diagnostics"] == []
    assert payload["relevant_count"] == 2
    assert payload["matched_count"] == 3
    assert payload["results"][0]["match_tier"] == "header_keywords"
    assert payload["results"][1]["match_tier"] == "body"
    assert payload["results"][1]["relevance_probability"] == 0.99
    assert "BODY-SENTINEL" not in json.dumps(payload)
    assert client.calls
    assert all(
        "BODY-SENTINEL" not in prompt
        for call in client.calls
        for prompt in call["questions"].values()
    )
    after = {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }
    assert after == before


@pytest.mark.asyncio
async def test_mcp_search_provider_unavailable_degrades_to_keyword_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _archive(root, task_id="TASK-A", keywords=["alpha"], body="alpha\n")
    _archive(
        root,
        task_id="TASK-B",
        keywords=["beta"],
        objective="Plain archive",
        body="alpha alpha\n",
    )
    monkeypatch.setattr(mcp_runtime, "_decision_service", lambda: None)
    monkeypatch.setattr(
        search_module,
        "load_global_config",
        lambda: _provider_none_config(),
    )

    async with Client(server.mcp) as client:
        result = await client.call_tool("search_past_tasks", _args(root))

    payload = _payload(result)
    assert payload["diagnostics"] == ["decider_unavailable"]
    assert payload["relevant_count"] == 0
    assert [item["task_id"] for item in payload["results"]] == ["TASK-A", "TASK-B"]
    assert all(item["rank_mode"] == "keyword" for item in payload["results"])
    assert all(item["relevance_choice"] is None for item in payload["results"])
    assert all(item["relevance_probability"] is None for item in payload["results"])


@pytest.mark.asyncio
async def test_mcp_search_sanitizes_unresolved_and_unsafe_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        mcp_runtime, "_decision_service", lambda: DecisionService(MappingClient({}))
    )
    bare = tmp_path / "bare"
    bare.mkdir()
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Unable to search past tasks for the supplied directory"
        ) as bare_error:
            await client.call_tool("search_past_tasks", _args(bare))
    assert str(tmp_path) not in str(bare_error.value)

    root = tmp_path / "project"
    _write_instance(root)
    outside = tmp_path / "outside-past"
    outside.mkdir()
    past = root / ".harpia" / "tasks" / "past"
    past.parent.mkdir(parents=True, exist_ok=True)
    past.symlink_to(outside, target_is_directory=True)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Past-task archive directory is unsafe"
        ) as unsafe_error:
            await client.call_tool("search_past_tasks", _args(root))
    assert str(tmp_path) not in str(unsafe_error.value)


@pytest.mark.asyncio
async def test_mcp_search_sanitizes_dispatch_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _archive(root, task_id="TASK-A", keywords=["alpha"])
    monkeypatch.setattr(
        mcp_runtime, "_decision_service", lambda: DecisionService(MappingClient({}))
    )

    def fail(_request: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("secret-token-value")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Past-task search is temporarily unavailable"
        ) as error:
            await client.call_tool("search_past_tasks", _args(root))
    assert "secret-token-value" not in str(error.value)
