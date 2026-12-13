"""MCP contract coverage for explicit stack implementation."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server


@pytest.mark.asyncio
async def test_implement_stack_translates_and_returns_structured_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object) -> object:
        seen.append(request)
        return SimpleNamespace(
            agent_ids=("reviewer",),
            skill_ids=("react",),
            created_files=(),
            preserved_files=(),
            family_id="fam_0123456789abcdef0123456789abcdef",
            instance_id="inst_0123456789abcdef0123456789abcdef",
            resolved_root=Path("/tmp/project"),
            coordination="registered",
            coordination_diagnostic=None,
        )

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "implement_stack",
            {
                "directory": "/tmp/project",
                "frontend_rendering_mode": "hybrid",
                "frontend_technology": "react",
            },
        )
    request = seen[0]
    assert request.project_root == Path("/tmp/project")
    assert request.plan.frontend_rendering_mode == "hybrid"
    assert result.data == {
        "agents": ["reviewer"],
        "skills": ["react"],
        "created_files": [],
        "preserved_files": [],
        "family_id": "fam_0123456789abcdef0123456789abcdef",
        "instance_id": "inst_0123456789abcdef0123456789abcdef",
        "resolved_root": "/tmp/project",
        "coordination": "registered",
        "coordination_diagnostic": None,
    }


@pytest.mark.asyncio
async def test_implement_stack_rejects_bad_explicit_ids_and_sanitizes_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid implement_stack arguments"):
            await client.call_tool(
                "implement_stack", {"directory": "/tmp/p", "framework": "Spring Boot"}
            )
    monkeypatch.setattr(
        server.dispatcher,
        "dispatch",
        lambda _: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Stack implementation is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "implement_stack", {"directory": "/tmp/p", "backend_language": "python"}
            )
    assert "secret" not in str(error.value)


def test_engine_dispatcher_has_an_explicit_implement_stack_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.engine import dispatcher
    from harpia.engine.requests import ImplementStackRequest
    from harpia.skills import ApprovedStackPlan

    request = ImplementStackRequest(
        Path("/project"), ApprovedStackPlan(backend_language="python")
    )
    sentinel = object()
    seen: list[object] = []

    def run(received: object) -> object:
        seen.append(received)
        return sentinel

    monkeypatch.setattr(dispatcher, "implement_stack", run)
    assert dispatcher.dispatch(request) is sentinel
    assert seen == [request]


def _write_instance(
    root: Path,
    *,
    family_id: str = "fam_0123456789abcdef0123456789abcdef",
    instance_id: str = "inst_0123456789abcdef0123456789abcdef",
    derived: str = "null",
) -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {family_id}
  family_name: Example
  instance_id: {instance_id}
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: {derived}
project:
  name: Example
stack: {{id: null, catalog_version: null}}
harnesses: [OpenCode]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )


def _fake_global_config(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    import harpia.engine.use_cases.implement_stack as module

    calls: list[object] = []

    def load() -> object:
        calls.append(True)
        return SimpleNamespace(
            harness=SimpleNamespace(name="OpenCode", model_preferences=[])
        )

    monkeypatch.setattr(module, "load_global_config", load)
    return calls


def test_implement_stack_anchors_writes_at_resolved_root_from_subdirectory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _fake_global_config(monkeypatch)
    master = tmp_path / "master"
    _write_instance(master, instance_id="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    derived = tmp_path / "derived"
    _write_instance(
        derived,
        instance_id="inst_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        derived="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    )
    deep = derived / "src" / "deep"
    deep.mkdir(parents=True)
    index = tmp_path / "coordination" / "index.yml"

    result = implement_stack(
        ImplementStackRequest(deep, ApprovedStackPlan(backend_language="python")),
        index_path=index,
    )

    assert result.resolved_root == derived.resolve()
    assert result.family_id == "fam_0123456789abcdef0123456789abcdef"
    assert result.instance_id == "inst_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    assert result.coordination == "registered"
    assert (derived / ".opencode/agents").is_dir()
    assert not (master / ".opencode").exists()
    assert all(
        path.is_relative_to(derived.resolve()) for path in result.created_files
    )


def test_implement_stack_invalid_nearest_marker_fails_before_planning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.project_origin import LocalInstanceInvalidError
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    calls = _fake_global_config(monkeypatch)
    master = tmp_path / "master"
    _write_instance(master, instance_id="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    nested = master / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )

    with pytest.raises(LocalInstanceInvalidError):
        implement_stack(
            ImplementStackRequest(
                nested, ApprovedStackPlan(backend_language="python")
            ),
            index_path=tmp_path / "index.yml",
        )

    assert calls == []
    assert not (master / ".opencode").exists()
    assert not (nested / ".opencode").exists()


def test_implement_stack_coordination_failure_never_rolls_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _fake_global_config(monkeypatch)
    root = tmp_path / "project"
    _write_instance(root)
    index = tmp_path / "index.yml"
    index.write_bytes(b"\xff\xfe corrupt")

    result = implement_stack(
        ImplementStackRequest(root, ApprovedStackPlan(backend_language="python")),
        index_path=index,
    )

    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    assert (root / ".opencode/agents/reviewer.md").is_file()
    assert index.read_bytes() == b"\xff\xfe corrupt"


@pytest.mark.asyncio
async def test_implement_stack_schema_has_no_primary_database_model() -> None:
    tool = await server.mcp.get_tool("implement_stack")
    assert "primary_database_model" not in tool.parameters["properties"]


@pytest.mark.asyncio
async def test_implement_stack_schema_publishes_closed_rendering_mode_enum() -> None:
    tool = await server.mcp.get_tool("implement_stack")
    prop = tool.parameters["properties"]["frontend_rendering_mode"]

    assert prop == {
        "anyOf": [
            {
                "enum": ["server-rendered", "client-rendered", "hybrid"],
                "type": "string",
            },
            {"type": "null"},
        ],
        "default": None,
    }


@pytest.mark.asyncio
async def test_implement_stack_invalid_rendering_mode_rejected_pre_dispatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []
    monkeypatch.setattr(
        server.dispatcher, "dispatch", lambda request: seen.append(request)
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": "/tmp/project",
                    "frontend_technology": "react",
                    "frontend_rendering_mode": "ssr-SECRET_MODE",
                },
            )
    assert str(error.value) == "Invalid implement_stack arguments"
    assert "ssr-SECRET_MODE" not in str(error.value)
    assert seen == []


def test_implement_stack_translator_rejects_invalid_rendering_mode_directly() -> None:
    from typing import cast

    from harpia.adapters.mcp.contracts import ImplementStackInput
    from harpia.adapters.mcp.translator import to_implement_stack_request
    from harpia.skills.models import RenderingMode

    with pytest.raises(ValueError, match="frontend_rendering_mode is invalid"):
        to_implement_stack_request(
            ImplementStackInput(
                "/tmp/project",
                frontend_rendering_mode=cast(RenderingMode, "ssr-SECRET_MODE"),
            )
        )
