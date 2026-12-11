from __future__ import annotations

from pathlib import Path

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


FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"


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
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = FakeClient()
    result = select_gates(
        SelectGatesRequest(
            ("qa-engineer", "mcp-specialist", "reviewer", "unknown"), tmp_path
        ),
        service=DecisionService(client),
    )
    assert result.status == "selected"
    assert result.suggested_gates == ("qa-engineer", "mcp-specialist")
    assert result.unclear_gates == ("mcp-specialist",)
    assert result.operator_confirmation_required
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == tmp_path.resolve()
    assert set(client.questions) == {"qa-engineer", "mcp-specialist"}
    assert client.state == HEADER.split("# Task body")[0].strip() + "\n"


def test_unusable_header_stops_before_decision(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text("no header", encoding="utf-8")
    client = FakeClient()
    try:
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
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
    _write_instance(tmp_path)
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
    _write_instance(tmp_path)
    content = HEADER.replace(*replacement)
    (tmp_path / ".harpia/tasks/current.md").write_text(content, encoding="utf-8")
    client = FakeClient()

    with pytest.raises(ValueError):
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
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
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = AnswerClient(answers)

    result = select_gates(
        SelectGatesRequest(tuple(answers), tmp_path),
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
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    result = select_gates(
        SelectGatesRequest(("qa-engineer",), tmp_path),
        service=DecisionService(FailingClient()),
    )

    assert result.status == "pending"
    assert result.suggested_gates == ()


@pytest.mark.parametrize("available", [("unknown",), ("reviewer", "unknown")])
def test_nonempty_wholly_ineligible_gate_ids_are_pending(
    tmp_path: Path, available: tuple[str, ...]
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    client = FakeClient()

    result = select_gates(
        SelectGatesRequest(available, tmp_path),
        service=DecisionService(client),
    )

    assert result.status == "pending"
    assert client.questions is None


def test_empty_available_gates_remain_selected_empty(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    result = select_gates(
        SelectGatesRequest((), tmp_path),
        service=DecisionService(FakeClient()),
    )
    assert result.status == "selected"
    assert result.suggested_gates == ()


def test_decider_configuration_failure_returns_pending(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.select_gates as module

    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: (_ for _ in ()).throw(ValueError("bad config")),
    )
    result = select_gates(
        SelectGatesRequest(("qa-engineer",), tmp_path),
    )
    assert result.status == "pending"
    assert result.suggested_gates == ()


def test_missing_provider_returns_pending_without_selected_gates(
    tmp_path: Path,
) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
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
        global_config=config,
    )

    assert result.status == "pending"
    assert result.suggested_gates == ()
    assert result.answers == {}


def test_oversized_header_stops_before_decision(tmp_path: Path) -> None:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    content = HEADER.replace("Improve task selection", "x" * 5000)
    (tmp_path / ".harpia/tasks/current.md").write_text(content, encoding="utf-8")
    client = FakeClient()

    with pytest.raises(ValueError):
        select_gates(
            SelectGatesRequest(("qa-engineer",), tmp_path),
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
        "For the current task, should the optional QA acceptance and "
        "regression review gate (qa-engineer) be launched? This gate "
        "assesses acceptance criteria, regression risk in observable "
        "behavior, repeated-operation idempotency, failure handling and "
        "recovery, and deterministic behavioral test coverage. "
        "Documentation-only or purely internal changes with no observable "
        "behavior, repeatability, or recovery concern do not by themselves "
        "require this gate. Judge only the relevance of this role's "
        "specialized review to the task objective and scope."
    ),
    "security-reviewer": (
        "For the current task, should the optional security threat and "
        "unsafe side effect review gate (security-reviewer) be launched? "
        "This gate examines authorization and privilege boundaries, path "
        "validation, secret handling and data exposure, subprocess "
        "construction and execution, network boundaries, unsafe filesystem "
        "effects, injection and parsing risks, and failure behavior that "
        "can leave dangerous partial state. Ordinary logic with no "
        "security-sensitive surface does not by itself require this gate. "
        "Judge only the relevance of this role's specialized review to the "
        "task objective and scope."
    ),
    "mcp-specialist": (
        "For the current task, should the optional MCP protocol review gate "
        "(mcp-specialist) be launched? This gate assesses the MCP protocol: "
        "request and response schemas, adapter translation into shared typed "
        "requests, output serialization, protocol transport behavior such as "
        "stdio framing, protocol error boundaries, and malformed-input "
        "handling. A change with no MCP protocol surface does not by itself "
        "require this gate, and MCP protocol scope is not limited to any "
        "single transport. Judge only the relevance of this role's "
        "specialized review to the task objective and scope."
    ),
    "database-reviewer": (
        "For the current task, should the optional database integrity and "
        "persistence review gate (database-reviewer) be launched? This gate "
        "assesses schema correctness, migrations and rollback, data "
        "integrity, transaction boundaries, concurrency, query safety, "
        "indexes, isolation, persistence failure handling, and their tests. "
        "Architecture, data-model design, or a YAML configuration schema "
        "change alone is not a database change and does not by itself "
        "require this gate. Judge only the relevance of this role's "
        "specialized review to the task objective and scope."
    ),
    "design-reviewer": (
        "For the current task, should the optional visual/screen design "
        "review gate (design-reviewer) be launched? This gate assesses "
        "visual/screen design evidence for hierarchy, clarity, "
        "accessibility, keyboard and assistive-technology behavior, "
        "responsive behavior, and content and interaction states. It "
        "requires rendered visual or screen evidence: non-visual MCP, "
        "documentation, architecture, or data-model work, and changes with "
        "no rendered screen, visual artifact, or user-interface "
        "presentation, do not by themselves require this gate. Judge only "
        "the relevance of this role's specialized review to the task "
        "objective and scope."
    ),
}


def _gate_project(tmp_path: Path) -> Path:
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    (tmp_path / ".harpia/tasks/current.md").write_text(HEADER, encoding="utf-8")
    return tmp_path


def _select(tmp_path: Path, client: CapturingClient, gates: tuple[str, ...]):
    return select_gates(
        SelectGatesRequest(gates, tmp_path),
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
    _write_instance(tmp_path)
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


def test_select_gates_resolves_subdirectory_to_owning_instance(
    tmp_path: Path,
) -> None:
    _gate_project(tmp_path)
    deep = tmp_path / "src" / "deep"
    deep.mkdir(parents=True)
    client = CapturingClient()

    result = select_gates(
        SelectGatesRequest(("qa-engineer",), deep),
        service=DecisionService(client),
    )

    assert result.status == "selected"
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == tmp_path.resolve()
    assert client.questions == {
        "qa-engineer": EXPECTED_QUESTIONS["qa-engineer"]
    }


def test_select_gates_invalid_nearest_marker_fails_before_registry_and_decider(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.select_gates as module
    from harpia.config.project_origin import LocalInstanceInvalidError

    _gate_project(tmp_path)
    nested = tmp_path / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    registry_calls: list[object] = []
    monkeypatch.setattr(
        module,
        "load_agent_registry",
        lambda *_args, **_kwargs: registry_calls.append(True),
    )
    client = FakeClient()

    with pytest.raises(LocalInstanceInvalidError):
        select_gates(
            SelectGatesRequest(("qa-engineer",), nested),
            service=DecisionService(client),
        )

    assert registry_calls == []
    assert client.questions is None


def test_select_gates_pending_result_still_discloses_identity(
    tmp_path: Path,
) -> None:
    _gate_project(tmp_path)
    client = FakeClient()

    result = select_gates(
        SelectGatesRequest(("unknown",), tmp_path),
        service=DecisionService(client),
    )

    assert result.status == "pending"
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == tmp_path.resolve()
    assert client.questions is None


REPRESENTATIVE_SCOPES = (
    (
        "non-visual MCP documentation",
        "Document the stdio MCP tools",
        "Non-visual MCP documentation with no rendered screen",
    ),
    (
        "visual UI",
        "Revise the settings screen layout",
        "Rendered settings screen and responsive visual states",
    ),
    (
        "database migration",
        "Migrate the orders table schema",
        "Database migration with rollback and integrity constraints",
    ),
    (
        "security sensitive",
        "Harden secret handling in the upload path",
        "Security-sensitive secret handling and authorization boundaries",
    ),
    (
        "QA regression",
        "Fix repeated-operation recovery regression",
        "QA regression coverage for repeated operations and recovery",
    ),
)


@pytest.mark.parametrize(
    ("label", "objective", "scope_summary"), REPRESENTATIVE_SCOPES
)
def test_representative_scopes_send_exact_descriptive_gate_questions(
    tmp_path: Path, label: str, objective: str, scope_summary: str
) -> None:
    # The fake decision service captures the exact question payloads; the
    # questions are scope-invariant per gate while the signed header state
    # carries the representative objective/scope for the decider to judge.
    del label
    (tmp_path / ".harpia/tasks").mkdir(parents=True)
    _write_instance(tmp_path)
    header = HEADER.replace(
        "objective: Improve task selection", f"objective: {objective}"
    ).replace(
        "scope_summary: Add optional gates", f"scope_summary: {scope_summary}"
    )
    (tmp_path / ".harpia/tasks/current.md").write_text(header, encoding="utf-8")
    client = CapturingClient()
    gates = tuple(EXPECTED_QUESTIONS)

    result = _select(tmp_path, client, gates)

    assert result.status == "selected"
    assert client.questions == EXPECTED_QUESTIONS
    assert objective in (client.state or "")
    assert scope_summary in (client.state or "")
    assert "Task body must not be sent" not in (client.state or "")
    # Taxonomy labels: visual gate is visual/screen, MCP gate is protocol.
    assert "visual/screen design" in client.questions["design-reviewer"]
    assert "rendered" in client.questions["design-reviewer"]
    assert "MCP protocol" in client.questions["mcp-specialist"]
    assert "HTTP" not in client.questions["mcp-specialist"]
