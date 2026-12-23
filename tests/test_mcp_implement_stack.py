"""MCP contract coverage for explicit stack implementation."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher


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

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "implement_stack",
            {
                "directory": "/tmp/project",
                "technology_ids": ["react"],
                "component_agent_ids": ["frontend-developer"],
            },
        )
    request = seen[0]
    assert request.project_root == Path("/tmp/project")
    assert request.plan.technology_ids == ("react",)
    assert request.component_agent_ids == ("frontend-developer",)
    assert result.structured_content == {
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
                "implement_stack",
                {
                    "directory": "/tmp/p",
                    "technology_ids": ["Spring Boot"],
                    "component_agent_ids": [],
                },
            )
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda _: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Stack implementation is temporarily unavailable"
        ) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": "/tmp/p",
                    "technology_ids": ["python"],
                    "component_agent_ids": ["backend-developer"],
                },
            )
    assert "secret" not in str(error.value)


def test_engine_dispatcher_has_an_explicit_implement_stack_route(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.engine import dispatcher
    from harpia.engine.requests import ImplementStackRequest
    from harpia.skills import ApprovedStackPlan

    request = ImplementStackRequest(
        Path("/project"),
        ApprovedStackPlan(technology_ids=("python",)),
        ("backend-developer",),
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
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=[],
            )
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
        ImplementStackRequest(
            deep, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
        ),
        index_path=index,
    )

    assert result.resolved_root == derived.resolve()
    assert result.family_id == "fam_0123456789abcdef0123456789abcdef"
    assert result.instance_id == "inst_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    assert result.coordination == "registered"
    assert (derived / ".opencode/agents").is_dir()
    assert not (master / ".opencode").exists()
    assert all(path.is_relative_to(derived.resolve()) for path in result.created_files)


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
                nested,
                ApprovedStackPlan(technology_ids=("python",)),
                ("backend-developer",),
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
        ImplementStackRequest(
            root, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
        ),
        index_path=index,
    )

    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    assert (root / ".opencode/agents/reviewer.md").is_file()
    assert index.read_bytes() == b"\xff\xfe corrupt"


def test_implement_stack_rejects_drifted_preserved_skill_before_inventory_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _fake_global_config(monkeypatch)
    root = tmp_path / "project"
    _write_instance(root)
    request = ImplementStackRequest(
        root, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
    )
    implement_stack(request, index_path=tmp_path / "index.yml")
    marker = root / ".harpia/project.yml"
    from harpia.config.project_config import load_project_config

    assert {
        entry.generation_profile
        for entry in load_project_config(marker).agent_inventory
    } == {"standard"}
    before = marker.read_bytes()
    skill = root / ".opencode/skills/project-governance/SKILL.md"
    skill.write_text("operator-owned drift", encoding="utf-8")

    with pytest.raises(ValueError, match="Skill artifact"):
        implement_stack(request, index_path=tmp_path / "second-index.yml")

    assert marker.read_bytes() == before
    assert skill.read_text(encoding="utf-8") == "operator-owned drift"


def test_implement_stack_rejects_symlinked_preserved_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _fake_global_config(monkeypatch)
    root = tmp_path / "project"
    _write_instance(root)
    request = ImplementStackRequest(
        root, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
    )
    implement_stack(request, index_path=tmp_path / "index.yml")
    marker = root / ".harpia/project.yml"
    before = marker.read_bytes()
    skill = root / ".opencode/skills/project-governance/SKILL.md"
    outside = tmp_path / "operator-owned-skill.md"
    outside.write_text("operator-owned", encoding="utf-8")
    skill.unlink()
    skill.symlink_to(outside)

    with pytest.raises(ValueError, match="Skill artifact"):
        implement_stack(request, index_path=tmp_path / "second-index.yml")

    assert marker.read_bytes() == before
    assert skill.is_symlink()
    assert outside.read_text(encoding="utf-8") == "operator-owned"


def test_implement_stack_materializes_missing_skill_as_new_bounded_target(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _fake_global_config(monkeypatch)
    root = tmp_path / "project"
    _write_instance(root)
    request = ImplementStackRequest(
        root, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
    )
    implement_stack(request, index_path=tmp_path / "index.yml")
    skill = root / ".opencode/skills/project-governance/SKILL.md"
    expected = skill.read_bytes()
    skill.unlink()

    second = implement_stack(request, index_path=tmp_path / "second-index.yml")

    assert skill.is_file()
    assert skill.read_bytes() == expected
    assert second.created_files
    assert (root / ".harpia/project.yml").is_file()


@pytest.mark.asyncio
async def test_implement_stack_schema_has_no_primary_database_model() -> None:
    tool = await server.mcp.get_tool("implement_stack")
    assert "primary_database_model" not in tool.parameters["properties"]


@pytest.mark.asyncio
async def test_implement_stack_schema_publishes_flexible_arrays() -> None:
    tool = await server.mcp.get_tool("implement_stack")
    assert set(tool.parameters["properties"]) == {
        "directory",
        "technology_ids",
        "component_agent_ids",
    }
    for name in ("technology_ids", "component_agent_ids"):
        assert tool.parameters["properties"][name]["items"] == {"type": "string"}


@pytest.mark.asyncio
async def test_implement_stack_invalid_rendering_mode_rejected_pre_dispatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []
    monkeypatch.setattr(dispatcher, "dispatch", lambda request: seen.append(request))
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": "/tmp/project",
                    "technology_ids": ["react"],
                    "component_agent_ids": ["frontend-developer"],
                    "frontend_rendering_mode": "ssr-SECRET_MODE",
                },
            )
    assert str(error.value) == "Invalid implement_stack arguments"
    assert "ssr-SECRET_MODE" not in str(error.value)
    assert seen == []


def test_implement_stack_translator_rejects_invalid_technology_directly() -> None:
    from harpia.adapters.mcp.contracts import ImplementStackInput
    from harpia.adapters.mcp.implement_stack import to_implement_stack_request

    with pytest.raises(ValueError):
        to_implement_stack_request(
            ImplementStackInput(
                "/tmp/project",
                technology_ids=["ssr-SECRET_MODE"],
                component_agent_ids=[],
            )
        )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "technology,synthetic,expected",
    [
        ("spring-boot", False, ("java",)),
        ("spring-boot", True, ("java", "example-language")),
        ("nodejs", True, ("javascript", "example-language")),
    ],
)
async def test_dependency_alternatives_cross_real_mcp_without_writes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    technology: str,
    synthetic: bool,
    expected: tuple[str, ...],
) -> None:
    import shutil

    import yaml

    import harpia.engine.use_cases.implement_stack as module

    resources = tmp_path / "resources"
    source = Path(__file__).parents[1]
    shutil.copytree(source / "libraries", resources / "libraries")
    shutil.copytree(source / "catalog", resources / "catalog")
    if synthetic:
        catalog = resources / "catalog/stacks/technologies.yml"
        data = yaml.safe_load(catalog.read_text())
        data["entities"].append(
            {"id": "example-language", "category": "language", "label": "Example"}
        )
        data["relations"].append(
            {
                "type": "implemented_under",
                "source": technology,
                "target": "example-language",
            }
            if technology == "spring-boot"
            else {"type": "runs_on", "source": "example-language", "target": technology}
        )
        catalog.write_text(yaml.safe_dump(data, sort_keys=False))
    project = tmp_path / "project"
    _write_instance(project)
    marker = project / ".harpia/project.yml"
    before = marker.read_bytes()
    index = tmp_path / "index"
    index.write_bytes(b"unchanged")
    _fake_global_config(monkeypatch)
    monkeypatch.setattr(module, "resource_root", lambda: resources)
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": str(project),
                    "technology_ids": [technology],
                    "component_agent_ids": [],
                },
            )
    message = str(error.value)
    assert technology in message
    assert all(item in message for item in expected)
    assert str(tmp_path) not in message
    assert marker.read_bytes() == before
    assert index.read_bytes() == b"unchanged"
    assert sorted(str(p.relative_to(project)) for p in project.rglob("*")) == [
        ".harpia",
        ".harpia/project.yml",
    ]


@pytest.mark.asyncio
async def test_mcp_unselected_recipient_is_clear_and_write_free(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    project = tmp_path / "project"
    _write_instance(project)
    marker = project / ".harpia/project.yml"
    before = marker.read_bytes()
    index = tmp_path / "index"
    index.write_bytes(b"untouched")
    _fake_global_config(monkeypatch)
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="react.*recipient"):
            await client.call_tool(
                "implement_stack",
                {
                    "directory": str(project),
                    "technology_ids": ["react"],
                    "component_agent_ids": [],
                },
            )
    assert marker.read_bytes() == before
    assert index.read_bytes() == b"untouched"
    assert not (project / ".opencode").exists()


@pytest.mark.asyncio
async def test_mcp_does_not_expose_unsafe_dependency_ids(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.skills.planning import StackDependencyError

    def fail(_: object) -> None:
        raise StackDependencyError("framework", "spring-boot", ("secret/path",))

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": "/tmp/project",
                    "technology_ids": ["spring-boot"],
                    "component_agent_ids": [],
                },
            )
    assert str(error.value) == "Unable to implement the supplied stack"
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
@pytest.mark.parametrize("alternative", ["secret\ninjected", "secret path", "SECRET"])
async def test_mcp_rejects_malformed_typed_dependency_diagnostics(
    monkeypatch: pytest.MonkeyPatch, alternative: str
) -> None:
    from harpia.skills.planning import StackDependencyError

    def fail(_: object) -> None:
        raise StackDependencyError("framework", "spring-boot", (alternative,))

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": "/tmp/project",
                    "technology_ids": ["spring-boot"],
                    "component_agent_ids": [],
                },
            )
    assert str(error.value) == "Unable to implement the supplied stack"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "long_framework,many_languages,long_language",
    [(False, True, False), (False, False, True), (True, False, False)],
)
async def test_mcp_exposes_all_large_graph_alternatives_without_writes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    long_framework: bool,
    many_languages: bool,
    long_language: bool,
) -> None:
    import shutil

    import yaml

    import harpia.engine.use_cases.implement_stack as module
    from harpia.skills import ApprovedStackPlan

    resources = tmp_path / "resources"
    source = Path(__file__).parents[1]
    shutil.copytree(source / "libraries", resources / "libraries")
    shutil.copytree(source / "catalog", resources / "catalog")
    catalog = resources / "catalog/stacks/technologies.yml"
    data = yaml.safe_load(catalog.read_text())
    framework = "framework-" + "x" * 70 if long_framework else "sample-framework"
    languages = [f"sample-language-{i}" for i in range(35 if many_languages else 2)]
    if long_language:
        languages.append("language-" + "y" * 70)
    ApprovedStackPlan(technology_ids=(framework, *languages))
    data["entities"].append(
        {"id": framework, "category": "framework", "label": "Sample framework"}
    )
    for language in languages:
        data["entities"].append(
            {"id": language, "category": "language", "label": "Sample language"}
        )
        data["relations"].append(
            {"type": "implemented_under", "source": framework, "target": language}
        )
    catalog.write_text(yaml.safe_dump(data, sort_keys=False))
    project = tmp_path / "project"
    _write_instance(project)
    marker = project / ".harpia/project.yml"
    before = marker.read_bytes()
    index = tmp_path / "index"
    index.write_bytes(b"unchanged")
    _fake_global_config(monkeypatch)
    monkeypatch.setattr(module, "resource_root", lambda: resources)
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "implement_stack",
                {
                    "directory": str(project),
                    "technology_ids": [framework],
                    "component_agent_ids": [],
                },
            )
    message = str(error.value)
    assert f"selected framework {framework} requires" in message
    assert message.split("available alternatives: ", 1)[1].split(", ") == languages
    assert str(tmp_path) not in message
    assert marker.read_bytes() == before
    assert index.read_bytes() == b"unchanged"
    assert sorted(str(p.relative_to(project)) for p in project.rglob("*")) == [
        ".harpia",
        ".harpia/project.yml",
    ]
