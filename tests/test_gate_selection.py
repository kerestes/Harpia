from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from harpia.config.global_config import GlobalConfig
from harpia.decider.ollaya_client import ChoiceDecision, MultiChoiceDecision
from harpia.decider.service import DecisionService
from harpia.engine.requests import SelectGatesRequest
from harpia.engine.use_cases.select_gates import select_gates

HEADER = """---
signature_version: 2
task_id: TASK-1
kind: standard
status: active
date: '2026-12-03'
module: engine
objective: Improve task selection
scope_summary: Add optional gates
keywords: [gates]
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task body must not be sent
"""


class FakeClient:
    def __init__(self) -> None:
        self.questions = None
        self.state = None

    def decide_many(self, *, questions, state, options):
        self.questions, self.state = questions, state
        return MultiChoiceDecision(
            "model",
            {
                "qa-engineer": ChoiceDecision("model", {"yes": 0.8}, choice="yes"),
                "mcp-specialist": ChoiceDecision(
                    "model", {"unclear": 0.8}, choice="unclear"
                ),
            },
        )


def test_selects_available_registered_gates_and_requires_confirmation_on_unclear(
    tmp_path: Path,
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = FakeClient()
    result = select_gates(
        SelectGatesRequest(
            ("qa-engineer", "mcp-specialist", "reviewer", "unknown"), tmp_path
        ),
        instance=SimpleNamespace(
            directory=tmp_path
        ),  # trusted boundary is independently tested
        service=DecisionService(client),
    )
    assert result.status == "selected"
    assert result.suggested_gates == ("qa-engineer", "mcp-specialist")
    assert result.unclear_gates == ("mcp-specialist",)
    assert result.operator_confirmation_required
    assert set(client.questions) == {"qa-engineer", "mcp-specialist"}
    assert client.state == HEADER.split("# Task body")[0].strip() + "\n"


def test_unusable_header_stops_before_decision(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text("no header", encoding="utf-8")
    client = FakeClient()
    try:
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
            instance=SimpleNamespace(directory=tmp_path),
            service=DecisionService(client),
        )
    except ValueError:
        pass
    else:
        raise AssertionError("invalid task header must fail closed")
    assert client.questions is None


def test_header_delimiters_are_complete_lines(tmp_path: Path) -> None:
    from harpia.tasks.gate_selection import load_current_task_header

    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    content = HEADER.replace(
        "objective: Improve task selection",
        'objective: "Improve task --- selection"',
    )
    (tmp_path / ".harpia/tasks/current.md").write_text(content, encoding="utf-8")

    header = load_current_task_header(tmp_path)

    assert "Improve task --- selection" in header


@pytest.mark.parametrize(
    "replacement",
    [
        ("status: active", "status: unknown"),
        ("objective: Improve task selection", "objective: '   '"),
        (
            "keywords: [gates]",
            "keywords: [" + ", ".join(
                f"extra{index}" for index in range(1, 16)
            ) + "]",
        ),
        ("kind: standard", "kind: corrective"),
    ],
)
def test_signer_invalid_headers_stop_before_decision(
    tmp_path: Path, replacement: tuple[str, str]
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    content = HEADER.replace(*replacement)
    (tmp_path / ".harpia/tasks/current.md").write_text(content, encoding="utf-8")
    client = FakeClient()

    with pytest.raises(ValueError):
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
            instance=SimpleNamespace(directory=tmp_path),
            service=DecisionService(client),
        )

    assert client.questions is None


class AnswerClient:
    def __init__(self, answers: dict[str, str]) -> None:
        self.answers = answers
        self.called = False

    def decide_many(self, *, questions, state, options):
        self.called = True
        return MultiChoiceDecision(
            "model",
            {
                gate_id: ChoiceDecision(
                    "model", {answer: 1.0}, choice=answer
                )
                for gate_id, answer in self.answers.items()
            },
        )


@pytest.mark.parametrize(
    ("answers", "suggested"),
    [
        (
            {"qa-engineer": "yes", "mcp-specialist": "yes"},
            ("qa-engineer", "mcp-specialist"),
        ),
        ({"qa-engineer": "no", "mcp-specialist": "no"}, ()),
        ({"qa-engineer": "yes", "mcp-specialist": "no"}, ("qa-engineer",)),
    ],
)
def test_definite_answers_select_only_yes_without_confirmation(
    tmp_path: Path, answers: dict[str, str], suggested: tuple[str, ...]
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = AnswerClient(answers)

    result = select_gates(
        SelectGatesRequest(tuple(answers), tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        service=DecisionService(client),
    )

    assert result.status == "selected"
    assert result.answers == answers
    assert result.suggested_gates == suggested
    assert result.unclear_gates == ()
    assert result.operator_confirmation_required is False


def test_unresolved_local_instance_stops_before_decision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.select_gates as module
    from harpia.config.project_origin import LocalInstanceNotFoundError

    client = FakeClient()
    monkeypatch.setattr(
        module,
        "resolve_local_instance",
        lambda _: (_ for _ in ()).throw(
            LocalInstanceNotFoundError("no local instance")
        ),
    )

    with pytest.raises(LocalInstanceNotFoundError, match="no local instance"):
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
            service=DecisionService(client),
        )

    assert client.questions is None


@pytest.mark.parametrize(
    "failure",
    [
        OSError("offline"),
        ValueError("malformed response"),
        httpx.HTTPStatusError(
            "server error",
            request=httpx.Request("POST", "http://ollaya.test/api/decide"),
            response=httpx.Response(
                503,
                request=httpx.Request("POST", "http://ollaya.test/api/decide"),
            ),
        ),
    ],
)
def test_decider_failures_return_pending(tmp_path: Path, failure: Exception) -> None:
    class FailingClient:
        def decide_many(self, *, questions, state, options):
            raise failure

    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    result = select_gates(
        SelectGatesRequest(("qa-engineer",), tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        service=DecisionService(FailingClient()),
    )

    assert result.status == "pending"
    assert result.suggested_gates == ()


@pytest.mark.parametrize("available", [("unknown",), ("reviewer", "unknown")])
def test_nonempty_wholly_ineligible_gate_ids_are_pending(
    tmp_path: Path, available: tuple[str, ...]
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = FakeClient()

    result = select_gates(
        SelectGatesRequest(available, tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        service=DecisionService(client),
    )

    assert result.status == "pending"
    assert client.questions is None


def test_empty_available_gates_remain_selected_empty(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    result = select_gates(
        SelectGatesRequest((), tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        service=DecisionService(FakeClient()),
    )
    assert result.status == "selected"
    assert result.suggested_gates == ()


def test_decider_configuration_failure_returns_pending(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.select_gates as module

    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: (_ for _ in ()).throw(ValueError("bad config")),
    )
    result = select_gates(
        SelectGatesRequest(("qa-engineer",), tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
    )
    assert result.status == "pending"
    assert result.suggested_gates == ()


def test_missing_provider_returns_pending_without_selected_gates(
    tmp_path: Path,
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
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
        harness={"name": "OpenCode", "model_preferences": []},
    )

    result = select_gates(
        SelectGatesRequest(("qa-engineer",), tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        global_config=config,
    )

    assert result.status == "pending"
    assert result.suggested_gates == ()
    assert result.answers == {}


def test_oversized_header_stops_before_decision(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    content = HEADER.replace("Improve task selection", "x" * 5000)
    (tmp_path / ".harpia/tasks/current.md").write_text(content, encoding="utf-8")
    client = FakeClient()

    with pytest.raises(ValueError):
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
            instance=SimpleNamespace(directory=tmp_path),
            service=DecisionService(client),
        )

    assert client.questions is None


class CapturingClient:
    """Fake decision client that answers yes to every captured question."""

    def __init__(self) -> None:
        self.questions = None
        self.state = None
        self.options = None

    def decide_many(self, *, questions, state, options):
        self.questions, self.state, self.options = questions, state, options
        return MultiChoiceDecision(
            "model",
            {
                gate_id: ChoiceDecision("model", {"yes": 1.0}, choice="yes")
                for gate_id in questions
            },
        )


EXPECTED_HEADER = HEADER.split("# Task body")[0].strip() + "\n"

EXPECTED_QUESTIONS = {
    "qa-engineer": (
        "For the current task, should the optional qa-engineer review gate be "
        "launched? This gate assesses acceptance criteria, regression risk, "
        "repeated-operation idempotency, failure handling and recovery, and "
        "deterministic behavioral test coverage. Documentation-only or purely "
        "internal changes with no observable behavior, repeatability, or "
        "recovery concern do not by themselves require this gate. Judge only "
        "the relevance of this role's specialized review to the task objective "
        "and scope."
    ),
    "security-reviewer": (
        "For the current task, should the optional security-reviewer review "
        "gate be launched? This gate examines authorization and privilege "
        "boundaries, path validation, secret handling and data exposure, "
        "subprocess construction and execution, network boundaries, unsafe "
        "filesystem effects, injection and parsing risks, and failure behavior "
        "that can leave dangerous partial state. Ordinary logic with no "
        "security-sensitive surface does not by itself require this gate. "
        "Judge only the relevance of this role's specialized review to the "
        "task objective and scope."
    ),
    "mcp-specialist": (
        "For the current task, should the optional mcp-specialist review gate "
        "be launched? This gate assesses MCP request and response schemas, "
        "adapter translation into shared typed requests, output serialization, "
        "transport behavior, protocol error boundaries, and malformed-input "
        "handling. A change with no MCP surface does not by itself require "
        "this gate. Judge only the relevance of this role's specialized review "
        "to the task objective and scope."
    ),
    "database-reviewer": (
        "For the current task, should the optional database-reviewer review "
        "gate be launched? This gate assesses schema correctness, migrations "
        "and rollback, data integrity, transaction boundaries, concurrency, "
        "query safety, indexes, isolation, persistence failure handling, and "
        "their tests. Architecture, data-model design, or a YAML configuration "
        "schema change alone is not a database change and does not by itself "
        "require this gate. Judge only the relevance of this role's specialized "
        "review to the task objective and scope."
    ),
    "design-reviewer": (
        "For the current task, should the optional design-reviewer review gate "
        "be launched? This gate assesses visual evidence for hierarchy, "
        "clarity, accessibility, keyboard and assistive-technology behavior, "
        "responsive behavior, and content and interaction states. Architecture "
        "or data-model design alone is not visual design and does not by "
        "itself require this gate. Judge only the relevance of this role's "
        "specialized review to the task objective and scope."
    ),
}


def _gate_project(tmp_path: Path) -> Path:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    return tmp_path


def _select(tmp_path: Path, client: CapturingClient, gates: tuple[str, ...]):
    return select_gates(
        SelectGatesRequest(gates, tmp_path),
        instance=SimpleNamespace(directory=tmp_path),
        service=DecisionService(client),
    )


def test_select_gates_sends_enriched_questions_and_header_only_without_objectives(
    tmp_path: Path,
) -> None:
    _gate_project(tmp_path)
    client = CapturingClient()
    gates = tuple(EXPECTED_QUESTIONS)

    result = _select(tmp_path, client, gates)

    assert result.status == "selected"
    assert result.suggested_gates == gates
    assert client.questions == EXPECTED_QUESTIONS
    assert client.state == EXPECTED_HEADER


def test_select_gates_appends_bounded_objectives_excerpt_after_header(
    tmp_path: Path,
) -> None:
    _gate_project(tmp_path)
    objectives = (
        "# Objectives\n\nShip the selector safely.\n"
        "Risk areas: auth boundaries and data loss. OBJECTIVES_SENTINEL\n"
    )
    context = tmp_path / ".harpia/context"
    context.mkdir(parents=True)
    (context / "objectives.md").write_text(objectives, encoding="utf-8")
    client = CapturingClient()

    result = _select(tmp_path, client, ("qa-engineer",))

    assert result.status == "selected"
    assert client.state == EXPECTED_HEADER + objectives
    assert "OBJECTIVES_SENTINEL" in client.state
    assert "Task body must not be sent" not in client.state
    assert client.questions is not None
    assert "Task body must not be sent" not in " ".join(client.questions.values())


def test_select_gates_objectives_excerpt_is_capped_at_4096_characters(
    tmp_path: Path,
) -> None:
    _gate_project(tmp_path)
    objectives = "x" * 4096 + "SENTINEL_BEYOND_CAP" + "y" * 100
    context = tmp_path / ".harpia/context"
    context.mkdir(parents=True)
    (context / "objectives.md").write_text(objectives, encoding="utf-8")
    client = CapturingClient()

    result = _select(tmp_path, client, ("qa-engineer",))

    assert result.status == "selected"
    assert client.state == EXPECTED_HEADER + objectives[:4096]
    assert len(client.state) == len(EXPECTED_HEADER) + 4096
    assert "SENTINEL_BEYOND_CAP" not in client.state


@pytest.mark.parametrize(
    "kind",
    [
        "symlink",
        "invalid_utf8",
        "directory",
        "self_loop",
        "mutual_loop",
        "empty",
    ],
)
def test_select_gates_falls_back_to_header_only_for_unusable_objectives(
    tmp_path: Path, kind: str
) -> None:
    _gate_project(tmp_path)
    context = tmp_path / ".harpia/context"
    context.mkdir(parents=True)
    objectives_path = context / "objectives.md"
    if kind == "symlink":
        outside = tmp_path / "outside-objectives.md"
        outside.write_text("OUTSIDE_SENTINEL", encoding="utf-8")
        objectives_path.symlink_to(outside)
    elif kind == "self_loop":
        objectives_path.symlink_to(objectives_path)
    elif kind == "mutual_loop":
        loop_b = context / "objectives-loop-b.md"
        objectives_path.symlink_to(loop_b)
        loop_b.symlink_to(objectives_path)
    elif kind == "empty":
        objectives_path.write_text("", encoding="utf-8")
    elif kind == "invalid_utf8":
        objectives_path.write_bytes(b"\xff\xfe not utf-8")
    else:
        objectives_path.mkdir()
    client = CapturingClient()

    result = _select(tmp_path, client, ("qa-engineer",))

    assert result.status == "selected"
    assert result.suggested_gates == ("qa-engineer",)
    assert client.state == EXPECTED_HEADER
    assert "OUTSIDE_SENTINEL" not in client.state


def test_select_gates_separates_objectives_from_header_without_trailing_newline(
    tmp_path: Path,
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    header_without_newline = HEADER.split("# Task body")[0].rstrip("\n")
    assert not header_without_newline.endswith("\n")
    (tmp_path / ".harpia/tasks/current.md").write_text(
        header_without_newline, encoding="utf-8"
    )
    objectives = "# Objectives\n\nShip the selector safely.\n"
    context = tmp_path / ".harpia/context"
    context.mkdir(parents=True)
    (context / "objectives.md").write_text(objectives, encoding="utf-8")
    client = CapturingClient()

    result = _select(tmp_path, client, ("qa-engineer",))

    assert result.status == "selected"
    assert client.state == header_without_newline + "\n" + objectives
    assert "---\n# Objectives" in client.state
    assert "---# Objectives" not in client.state
