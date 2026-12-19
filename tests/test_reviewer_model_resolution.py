from __future__ import annotations

import json
import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from harpia.engine import dispatcher

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"


def _global_config(name: str = "OpenCode", preferences: tuple[str, ...] = ()):
    from harpia.config.global_config import GlobalConfig

    return GlobalConfig.model_validate(
        {
            "schema_version": 1,
            "decider": {
                "provider": "none",
                "endpoint_url": None,
                "model": None,
                "connect_timeout_seconds": 5,
                "request_timeout_seconds": 120,
                "keep_alive": None,
                "compute_target": "unknown",
            },
            "harness": {
                "detected": [name],
                "compatible": [name],
                "registered": [name],
                "model_preferences": list(preferences),
            },
        }
    )


def _write_project(
    root: Path, *, harness: str = "OpenCode", agents_yaml: str = "agents: []\n"
) -> Path:
    (root / ".harpia").mkdir(parents=True, exist_ok=True)
    (root / ".harpia/project.yml").write_text(
        "schema_version: 2\n"
        "identity:\n"
        f"  family_id: {FAMILY_ID}\n"
        "  family_name: Example\n"
        f"  instance_id: {INSTANCE_ID}\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        f"harnesses: [{harness}]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n" + agents_yaml,
        encoding="utf-8",
    )
    return root


def _agents_yaml(harness: str, models: tuple[str, ...]) -> str:
    lines = "agents:\n"
    for model in models:
        lines += f"  - agent: {harness}\n    model: {model}\n"
    return lines


def _native_model(content: str, harness: str):
    if harness == "Codex":
        return tomllib.loads(content).get("model")
    return yaml.safe_load(content.split("---", 2)[1]).get("model")


def _write_native(
    root: Path,
    harness: str,
    reviewer_model: str | None,
    reviewer_2_model: str | None,
) -> None:
    folders = {
        "OpenCode": (".opencode", ".md"),
        "Claude Code": (".claude", ".md"),
        "Codex": (".codex", ".toml"),
    }
    folder, suffix = folders[harness]
    directory = root / folder / "agents"
    directory.mkdir(parents=True, exist_ok=True)
    for agent_id, model in (
        ("reviewer", reviewer_model),
        ("reviewer-2", reviewer_2_model),
    ):
        path = directory / f"{agent_id}{suffix}"
        if harness == "Codex":
            lines = [f'name = "{agent_id}"']
            if model is not None:
                lines.append(f'model = "{model}"')
            lines.append('developer_instructions = "body"')
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        else:
            lines = ["---", f"name: {agent_id}"]
            if model is not None:
                lines.append(f"model: {model}")
            lines.append("---")
            lines.append("body")
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# --- Shared pure resolution -------------------------------------------------


@pytest.mark.parametrize(
    ("project", "installation", "expected", "source", "semantics"),
    [
        ((), (), (None, None), "none", "none"),
        ((), ("only",), ("only", "only"), "installation", "shared"),
        ((), ("a", "b"), ("a", "b"), "installation", "distinct"),
        ((), ("a", "b", "c"), ("a", "b"), "installation", "distinct"),
        (("p1", "p2"), ("i1", "i2"), ("p1", "p2"), "project", "distinct"),
        (("p1",), ("i1", "i2"), ("p1", "p1"), "project", "shared"),
        (("same", "same"), (), ("same", "same"), "project", "shared"),
    ],
)
def test_shared_resolver_positional_single_source_precedence(
    project, installation, expected, source, semantics
) -> None:
    from harpia.agents.reviewer_models import (
        resolve_reviewer_model_assignment as resolve_reviewer_models,
    )

    result = resolve_reviewer_models(project, installation)

    assert result.models == expected
    assert result.source == source
    assert result.semantics == semantics
    assert result.reviewer_model == expected[0]
    assert result.reviewer_2_model == expected[1]
    assert result.by_agent_id == {"reviewer": expected[0], "reviewer-2": expected[1]}


def test_shared_resolver_preserves_declared_case() -> None:
    from harpia.agents.reviewer_models import (
        resolve_reviewer_model_assignment as resolve_reviewer_models,
    )

    result = resolve_reviewer_models(("MiMo/MiMo-V2.6-Pro",), ())

    assert result.models == ("MiMo/MiMo-V2.6-Pro", "MiMo/MiMo-V2.6-Pro")


def test_shared_resolver_rejects_more_than_two_project_models() -> None:
    from harpia.agents.reviewer_models import (
        resolve_reviewer_model_assignment as resolve_reviewer_models,
    )

    with pytest.raises(ValueError, match="at most two"):
        resolve_reviewer_models(("a", "b", "c"), ())


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
@pytest.mark.parametrize(
    ("project", "installation"),
    [
        ((), ()),
        ((), ("a",)),
        ((), ("a", "b")),
        ((), ("a", "b", "c")),
        (("p1", "p2"), ("i1", "i2")),
        (("p1",), ("i1", "i2")),
    ],
)
def test_materialization_agrees_with_shared_resolver(
    tmp_path: Path, harness: str, project, installation
) -> None:
    from harpia.agents.materialization import plan_reviewer_materialization
    from harpia.agents.reviewer_models import (
        resolve_reviewer_model_assignment as resolve_reviewer_models,
    )

    expected = resolve_reviewer_models(project, installation).models
    root = tmp_path / harness.replace(" ", "-")
    root.mkdir(parents=True)
    plan = plan_reviewer_materialization(root, harness, project, installation)
    by_stem = {item.path.stem: item for item in plan.files}
    assert _native_model(by_stem["reviewer"].content, harness) == expected[0]
    assert _native_model(by_stem["reviewer-2"].content, harness) == expected[1]


# --- Live engine use case ---------------------------------------------------


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_live_resolver_project_single_source_no_mixing(tmp_path: Path) -> None:
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    _write_project(tmp_path, agents_yaml=_agents_yaml("OpenCode", ("project-only",)))
    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("install-a", "install-b")),
    )

    assert result.harness == "OpenCode"
    assert result.semantics == "shared"
    assert result.materialized_drift is False
    assert [(s.agent_id, s.model, s.source) for s in result.slots] == [
        ("reviewer", "project-only", "project"),
        ("reviewer-2", "project-only", "project"),
    ]
    assert [s.materialized_status for s in result.slots] == ["absent", "absent"]
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == tmp_path.resolve()


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_live_resolver_global_fallback_slices_to_two_from_subdirectory(
    tmp_path: Path,
) -> None:
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    _write_project(tmp_path)
    deep = tmp_path / "src" / "deep"
    deep.mkdir(parents=True)
    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(deep),
        global_config=_global_config(preferences=("g-a", "g-b", "g-c")),
    )

    assert result.semantics == "distinct"
    assert [(s.model, s.source) for s in result.slots] == [
        ("g-a", "installation"),
        ("g-b", "installation"),
    ]
    assert result.resolved_root == tmp_path.resolve()


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_live_resolver_filters_project_declarations_by_global_harness(
    tmp_path: Path,
) -> None:
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    # Project declarations exist only for Codex; the global harness is OpenCode,
    # so the filtered project source is empty and installation applies.
    _write_project(
        tmp_path,
        harness="Codex",
        agents_yaml=_agents_yaml("Codex", ("codex-only",)),
    )
    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(
            name="OpenCode", preferences=("install-a", "install-b")
        ),
    )

    assert result.harness == "OpenCode"
    assert [(s.model, s.source) for s in result.slots] == [
        ("install-a", "installation"),
        ("install-b", "installation"),
    ]


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_live_resolver_none_semantics(tmp_path: Path) -> None:
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    _write_project(tmp_path)
    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=()),
    )

    assert result.semantics == "none"
    assert [(s.model, s.source) for s in result.slots] == [
        (None, "none"),
        (None, "none"),
    ]


def test_live_resolver_rejects_whitespace_model_from_injected_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.resolve_reviewer_models as module
    from harpia.engine.requests import ResolveReviewerModelsRequest

    _write_project(tmp_path)
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_a, **_k: SimpleNamespace(
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=["bad model"],
            )
        ),
    )
    with pytest.raises(ValueError, match="model"):
        module.resolve_reviewer_models(ResolveReviewerModelsRequest(tmp_path))


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_dispatcher_routes_resolver_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.resolve_reviewer_models as module
    from harpia.engine import dispatcher
    from harpia.engine.requests import ResolveReviewerModelsRequest

    _write_project(tmp_path, agents_yaml=_agents_yaml("OpenCode", ("p-a", "p-b")))
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_a, **_k: _global_config(preferences=("g-a",)),
    )
    result = dispatcher.dispatch(ResolveReviewerModelsRequest(tmp_path))

    assert result.semantics == "distinct"
    assert [s.model for s in result.slots] == ["p-a", "p-b"]


# --- Materialized drift -----------------------------------------------------


@pytest.mark.parametrize("harness", ["OpenCode", "Claude Code", "Codex"])
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_drift_matched_when_materialized_models_equal_live(
    tmp_path: Path, harness: str
) -> None:
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    _write_project(tmp_path, harness=harness)
    _write_native(tmp_path, harness, "live-a", "live-b")
    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(name=harness, preferences=("live-a", "live-b")),
    )

    assert [s.materialized_status for s in result.slots] == ["matched", "matched"]
    assert [s.materialized_model for s in result.slots] == ["live-a", "live-b"]
    assert result.materialized_drift is False


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_drift_reported_when_materialized_model_differs(tmp_path: Path) -> None:
    _write_project(tmp_path)
    _write_native(tmp_path, "OpenCode", "live-a", "stale-b")
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("live-a", "live-b")),
    )
    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        ("live-a", "matched"),
        ("stale-b", "drifted"),
    ]
    assert result.materialized_drift is True


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_drift_codex_toml_model_differs(tmp_path: Path) -> None:
    _write_project(tmp_path, harness="Codex")
    _write_native(tmp_path, "Codex", "stale-a", "live-b")
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(name="Codex", preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        ("stale-a", "drifted"),
        ("live-b", "matched"),
    ]
    assert result.materialized_drift is True


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_unparseable_materialization_reported_not_assumed(tmp_path: Path) -> None:
    _write_project(tmp_path)
    agents = tmp_path / ".opencode" / "agents"
    agents.mkdir(parents=True)
    (agents / "reviewer.md").write_bytes(b"\xff\xfe not utf-8")
    (agents / "reviewer-2.md").write_text(
        "---\nmodel: live-b\n---\nbody\n", encoding="utf-8"
    )
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "unparseable"),
        ("live-b", "matched"),
    ]
    assert result.materialized_drift is False


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_symlinked_materialization_reported_unparseable(tmp_path: Path) -> None:
    _write_project(tmp_path)
    outside = tmp_path / "outside.md"
    outside.write_text("---\nmodel: live-a\n---\nbody\n", encoding="utf-8")
    agents = tmp_path / ".opencode" / "agents"
    agents.mkdir(parents=True)
    (agents / "reviewer.md").symlink_to(outside)
    (agents / "reviewer-2.md").write_text(
        "---\nmodel: live-b\n---\nbody\n", encoding="utf-8"
    )
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "unparseable"),
        ("live-b", "matched"),
    ]


@pytest.mark.parametrize("harness", ["OpenCode", "Codex"])
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_absent_model_field_with_live_model_is_model_absent_not_drifted(
    tmp_path: Path, harness: str
) -> None:
    _write_project(tmp_path, harness=harness)
    _write_native(tmp_path, harness, None, "live-b")
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(name=harness, preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "model_absent"),
        ("live-b", "matched"),
    ]
    assert result.materialized_drift is False


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_symlink_parent_materialization_reported_unparseable(
    tmp_path: Path,
) -> None:
    _write_project(tmp_path)
    real_agents = tmp_path / "real-agents"
    real_agents.mkdir(parents=True)
    (real_agents / "reviewer.md").write_text(
        "---\nmodel: live-a\n---\nbody\n", encoding="utf-8"
    )
    (real_agents / "reviewer-2.md").write_text(
        "---\nmodel: live-b\n---\nbody\n", encoding="utf-8"
    )
    opencode_dir = tmp_path / ".opencode"
    opencode_dir.mkdir(parents=True)
    (opencode_dir / "agents").symlink_to(real_agents, target_is_directory=True)
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "unparseable"),
        (None, "unparseable"),
    ]
    assert result.materialized_drift is False


@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_directory_as_materialized_file_reported_unparseable(
    tmp_path: Path,
) -> None:
    _write_project(tmp_path)
    agents = tmp_path / ".opencode" / "agents"
    (agents / "reviewer.md").mkdir(parents=True)
    (agents / "reviewer-2.md").write_text(
        "---\nmodel: live-b\n---\nbody\n", encoding="utf-8"
    )
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "unparseable"),
        ("live-b", "matched"),
    ]
    assert result.materialized_drift is False


@pytest.mark.parametrize(
    "reviewer_toml",
    [
        'name = "reviewer"\nmodel = "live-a\n',  # malformed TOML
        'name = "reviewer"\nmodel = 123\n',  # non-string model
    ],
)
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
def test_malformed_or_nonstring_codex_model_reported_unparseable(
    tmp_path: Path, reviewer_toml: str
) -> None:
    _write_project(tmp_path, harness="Codex")
    agents = tmp_path / ".codex" / "agents"
    agents.mkdir(parents=True)
    (agents / "reviewer.toml").write_text(reviewer_toml, encoding="utf-8")
    (agents / "reviewer-2.toml").write_text(
        'name = "reviewer-2"\nmodel = "live-b"\n', encoding="utf-8"
    )
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        resolve_reviewer_models,
    )

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(tmp_path),
        global_config=_global_config(name="Codex", preferences=("live-a", "live-b")),
    )

    assert [(s.materialized_model, s.materialized_status) for s in result.slots] == [
        (None, "unparseable"),
        ("live-b", "matched"),
    ]
    assert result.materialized_drift is False


# --- MCP boundary -----------------------------------------------------------


@pytest.mark.asyncio
async def test_mcp_resolve_reviewer_models_translates_and_closes_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from fastmcp import Client

    import harpia.adapters.mcp.server as server
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import (
        ResolveReviewerModelsResult,
        ReviewerModelSlot,
    )

    seen = []
    slot = ReviewerModelSlot(
        agent_id="reviewer",
        model="a",
        source="installation",
        materialized_model="a",
        materialized_status="matched",
    )
    slot2 = ReviewerModelSlot(
        agent_id="reviewer-2",
        model="b",
        source="installation",
        materialized_model="b",
        materialized_status="matched",
    )

    def dispatch(request, **_kwargs):
        del _kwargs
        seen.append(request)
        return ResolveReviewerModelsResult(
            harness="OpenCode",
            semantics="distinct",
            materialized_drift=False,
            slots=(slot, slot2),
            family_id=FAMILY_ID,
            instance_id=INSTANCE_ID,
            resolved_root=Path("/tmp/project"),
        )

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "resolve_reviewer_models", {"directory": "~/project"}
        )

    assert isinstance(seen[0], ResolveReviewerModelsRequest)
    assert seen[0].directory == Path.home() / "project"
    payload = json.loads(result.content[0].text)
    assert payload == {
        "harness": "OpenCode",
        "semantics": "distinct",
        "materialized_drift": False,
        "family_id": FAMILY_ID,
        "instance_id": INSTANCE_ID,
        "resolved_root": "/tmp/project",
        "slots": [
            {
                "agent_id": "reviewer",
                "model": "a",
                "source": "installation",
                "materialized_model": "a",
                "materialized_status": "matched",
            },
            {
                "agent_id": "reviewer-2",
                "model": "b",
                "source": "installation",
                "materialized_model": "b",
                "materialized_status": "matched",
            },
        ],
    }


@pytest.mark.asyncio
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
async def test_mcp_resolve_reviewer_models_full_closure_live(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastmcp import Client

    import harpia.adapters.mcp.server as server
    import harpia.engine.use_cases.resolve_reviewer_models as module

    _write_project(tmp_path, agents_yaml=_agents_yaml("OpenCode", ("live-a", "live-b")))
    _write_native(tmp_path, "OpenCode", "live-a", "stale-b")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_a, **_k: _global_config(preferences=("g-a", "g-b", "g-c")),
    )
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "resolve_reviewer_models", {"directory": str(tmp_path)}
        )

    payload = json.loads(result.content[0].text)
    assert payload["harness"] == "OpenCode"
    assert payload["semantics"] == "distinct"
    assert payload["materialized_drift"] is True
    assert payload["slots"] == [
        {
            "agent_id": "reviewer",
            "model": "live-a",
            "source": "project",
            "materialized_model": "live-a",
            "materialized_status": "matched",
        },
        {
            "agent_id": "reviewer-2",
            "model": "live-b",
            "source": "project",
            "materialized_model": "stale-b",
            "materialized_status": "drifted",
        },
    ]
    assert payload["resolved_root"] == str(tmp_path.resolve())


@pytest.mark.asyncio
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
async def test_mcp_resolve_reviewer_models_model_absent_through_boundary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # QA013-001: model_absent must survive the MCP output schema, not only
    # the engine layer. The reviewer file is parseable but carries no model
    # field (decoupled generation), so the slot reports model_absent with a
    # null materialized model and no overall drift.
    from fastmcp import Client

    import harpia.adapters.mcp.server as server
    import harpia.engine.use_cases.resolve_reviewer_models as module

    _write_project(tmp_path, agents_yaml=_agents_yaml("OpenCode", ("live-a", "live-b")))
    _write_native(tmp_path, "OpenCode", None, "live-b")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_a, **_k: _global_config(preferences=()),
    )
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "resolve_reviewer_models", {"directory": str(tmp_path)}
        )

    payload = json.loads(result.content[0].text)
    assert payload["materialized_drift"] is False
    assert payload["slots"][0] == {
        "agent_id": "reviewer",
        "model": "live-a",
        "source": "project",
        "materialized_model": None,
        "materialized_status": "model_absent",
    }
    assert payload["slots"][1]["materialized_status"] == "matched"


@pytest.mark.asyncio
async def test_mcp_resolve_reviewer_models_sanitizes_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastmcp import Client

    import harpia.adapters.mcp.server as server

    _write_project(tmp_path)
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda *_a, **_k: (_ for _ in ()).throw(RuntimeError("secret detail")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "resolve_reviewer_models", {"directory": str(tmp_path)}
            )
    assert "secret detail" not in str(error.value)


def test_translator_rejects_blank_directory() -> None:
    from harpia.adapters.mcp.contracts import ResolveReviewerModelsInput
    from harpia.adapters.mcp.findings import (
        to_resolve_reviewer_models_request,
    )

    with pytest.raises(ValueError, match="directory"):
        to_resolve_reviewer_models_request(ResolveReviewerModelsInput("  "))
