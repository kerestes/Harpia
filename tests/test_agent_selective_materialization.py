from pathlib import Path

import pytest
import yaml

from harpia.agents.loader import load_agent_registry
from harpia.agents.materialization import (
    CANONICAL_PRIMARY_AGENT_IDS,
    DEVELOPER_PROFILE_AGENTS,
    plan_adopter_materialization,
    plan_developer_profile_materialization,
)
from harpia.config.project_config import ProjectPolicy
from harpia.engine.use_cases.implement_stack import select_stack_agents
from harpia.permissions import build_effective_permission_plan


def test_stack_selection_uses_base_and_stack_derived_agents() -> None:
    assert select_stack_agents(("backend-developer",)) == (
        "architect",
        "vibe-coder",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
        "feasibility-tester",
        "solution-explorer",
        "system-design-reviewer",
        "security-reviewer",
        "backend-developer",
    )


def test_canonical_primary_agents_match_selective_base() -> None:
    assert CANONICAL_PRIMARY_AGENT_IDS == (
        "architect",
        "vibe-coder",
        "feasibility-tester",
        "solution-explorer",
    )


def test_developer_profile_is_the_approved_harpia_pack() -> None:
    assert DEVELOPER_PROFILE_AGENTS == (
        "architect",
        "vibe-coder",
        "backend-developer",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
        "feasibility-tester",
        "solution-explorer",
        "system-design-reviewer",
        "security-reviewer",
        "mcp-protocol-reviewer",
        "cli-reviewer",
        "filesystem-reviewer",
        "qa-regression-reviewer",
    )


def test_stack_categories_add_only_their_required_gate_agents() -> None:
    base = select_stack_agents(("backend-developer",))
    storage = select_stack_agents(("backend-developer",), ("storage",))
    frontend = select_stack_agents(("backend-developer",), ("frontend_technology",))
    combined = select_stack_agents(
        ("backend-developer",), ("storage", "frontend_technology")
    )
    assert "dba-reviewer" not in base
    assert "screen-explorer" not in base
    assert storage[-1] == "dba-reviewer"
    assert frontend[-2:] == ("screen-explorer", "screen-design-reviewer")
    assert combined[-3:] == (
        "dba-reviewer",
        "screen-explorer",
        "screen-design-reviewer",
    )


def test_vibe_coder_is_registered_and_has_bounded_permissions() -> None:
    registry = load_agent_registry(Path(__file__).parents[1])
    entry = registry.by_id("vibe-coder")
    assert entry.exposure == "user-facing"
    assert entry.permission_profile == "express_implementation"
    plan = build_effective_permission_plan("express_implementation")
    assert plan.permission_for("filesystem.write") == "allow"
    assert plan.permission_for("mcp") == "allow"
    assert plan.permission_for("git.remote_writes") == "deny"
    assert plan.permission_for("git.destructive") == "deny"
    assert plan.permission_for("network") == "deny"
    assert plan.denied_operations >= {
        "harness_mcp_startup",
        "direct_agent_installation_access",
        "git.remote_writes",
        "git.destructive",
        "git.worktree",
        "network",
    }


def test_vibe_coder_receives_task_component_scope_in_developer_pack(
    tmp_path: Path,
) -> None:
    materialization = plan_developer_profile_materialization(
        tmp_path, "OpenCode", ProjectPolicy.free_with_git_restrictions()
    )
    plan = next(
        item for item in materialization.plans if item.agent.metadata.id == "vibe-coder"
    )

    assert plan.permissions.write_paths == (".",)
    assert plan.permissions.can_write("src/example.py")
    assert plan.permissions.permission_for("network") == "deny"


def test_vibe_coder_receives_task_component_scope_in_stack_materialization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    from types import SimpleNamespace

    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    module = importlib.import_module("harpia.engine.use_cases.implement_stack")
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(model_preferences=[])
        ),
    )
    project = tmp_path / "project"
    project.mkdir()
    _project(project)
    captured = {}
    original = module.plan_stack_agent_materialization

    def capture(*args, **kwargs):
        captured["plans"] = args[2]
        return original(*args, **kwargs)

    monkeypatch.setattr(module, "plan_stack_agent_materialization", capture)
    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    vibe = next(
        plan
        for plan in captured["plans"]
        if plan.agent.metadata.id == "vibe-coder"
    )
    assert vibe.permissions.write_paths == (".",)
    assert vibe.permissions.can_write("src/example.py")


@pytest.mark.parametrize("agent_id", ["planner", "adopter"])
def test_primary_onboarding_artifacts_are_discoverable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_id: str
) -> None:
    from types import SimpleNamespace

    import harpia.engine.use_cases.list_agents as listing
    from harpia.engine.requests import ListAgentsRequest
    from harpia.engine.use_cases.list_agents import list_agents

    _project(tmp_path)
    planned = (
        plan_adopter_materialization(tmp_path, "OpenCode", primary=True)
        if agent_id == "adopter"
        else None
    )
    if planned is None:
        from harpia.agents.materialization import plan_planner_materialization

        planned = plan_planner_materialization(
            tmp_path,
            "OpenCode",
            ProjectPolicy.free_with_git_restrictions(),
            primary=True,
        )
    for item in planned.files:
        item.path.parent.mkdir(parents=True, exist_ok=True)
        item.path.write_text(item.content, encoding="utf-8")
    config_path = tmp_path / ".harpia/project.yml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["agent_inventory"] = [
        {
            "agent_id": agent_id,
            "required_skill_ids": ["project-discovery"],
            "generation_profile": "onboarding",
        }
    ]
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(
        listing,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(model_preferences=[])
        ),
    )

    result = list_agents(ListAgentsRequest(tmp_path))

    item = next(agent for agent in result.agents if agent.id == agent_id)
    assert item.materialized is True
    assert item.materialized_harness == "OpenCode"


def test_skill_drift_blocks_additive_materialization_and_discovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    import harpia.engine.use_cases.list_agents as listing
    import harpia.engine.use_cases.materialize_agent as materializer
    from harpia.engine.requests import ListAgentsRequest, MaterializeAgentRequest
    from harpia.engine.use_cases.list_agents import list_agents
    from harpia.engine.use_cases.materialize_agent import materialize_agent

    _project(tmp_path)
    config = SimpleNamespace(
        harness=SimpleNamespace(model_preferences=[])
    )
    monkeypatch.setattr(materializer, "load_global_config", lambda: config)
    monkeypatch.setattr(listing, "load_global_config", lambda: config)
    request = MaterializeAgentRequest(tmp_path, "vibe-coder")
    materialize_agent(request)
    skill = tmp_path / ".opencode/skills/project-governance/SKILL.md"
    skill.write_text("operator-owned drift", encoding="utf-8")

    with pytest.raises(ValueError, match="Skill artifact"):
        materialize_agent(request)

    discovered = list_agents(ListAgentsRequest(tmp_path))
    vibe = next(item for item in discovered.agents if item.id == "vibe-coder")
    assert vibe.materialized is False


def test_additive_vibe_coder_uses_bounded_task_component_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    import harpia.agents.materialization as recipes
    import harpia.engine.use_cases.materialize_agent as materializer
    from harpia.engine.requests import MaterializeAgentRequest
    from harpia.engine.use_cases.materialize_agent import materialize_agent

    _project(tmp_path)
    monkeypatch.setattr(
        materializer,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(model_preferences=[])
        ),
    )
    captured: list[object] = []
    original = recipes.resolve_agent_plan

    def capture(*args, **kwargs):
        resolved = original(*args, **kwargs)
        if args[0] == "vibe-coder":
            captured.append(resolved)
        return resolved

    monkeypatch.setattr(recipes, "resolve_agent_plan", capture)

    materialize_agent(MaterializeAgentRequest(tmp_path, "vibe-coder"))

    assert len(captured) == 1
    plan = captured[0]
    assert plan.permissions.write_paths == (".",)
    assert plan.permissions.can_write("src/example.py")
    assert plan.permissions.permission_for("network") == "deny"


def _project(root: Path, harness: str = "OpenCode") -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir()
    marker.write_text(
        "schema_version: 2\nidentity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project: {name: Example}\nstack: {id: null, catalog_version: null}\n"
        f"harnesses: [{harness}]\n"
        "libraries: {agents_version: null, skills_version: null}\n",
        encoding="utf-8",
    )


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_additive_materialization_is_repeatable_and_discoverable(
    tmp_path: Path, monkeypatch, harness: str
) -> None:
    from types import SimpleNamespace

    import harpia.engine.use_cases.list_agents as listing
    import harpia.engine.use_cases.materialize_agent as materializer
    from harpia.engine.requests import ListAgentsRequest, MaterializeAgentRequest
    from harpia.engine.use_cases.list_agents import list_agents
    from harpia.engine.use_cases.materialize_agent import materialize_agent

    _project(tmp_path, harness)
    config = SimpleNamespace(
        harness=SimpleNamespace(model_preferences=[])
    )
    monkeypatch.setattr(materializer, "load_global_config", lambda: config)
    monkeypatch.setattr(listing, "load_global_config", lambda: config)
    request = MaterializeAgentRequest(tmp_path, "vibe-coder")
    first = materialize_agent(request)
    assert first.materialized
    assert first.created_files
    directory, suffix = {
        "OpenCode": (".opencode", ".md"),
        "Codex": (".codex", ".toml"),
        "Claude Code": (".claude", ".md"),
    }[harness]
    assert (tmp_path / directory / "agents" / f"vibe-coder{suffix}").is_file()
    second = materialize_agent(request)
    assert second.created_files == ()
    assert second.preserved_files
    target = tmp_path / directory / "agents" / f"vibe-coder{suffix}"
    discovered = list_agents(ListAgentsRequest(tmp_path))
    vibe = next(item for item in discovered.agents if item.id == "vibe-coder")
    assert vibe.materialized is True
    assert vibe.materialized_harness == harness
    target.write_text("operator-owned content", encoding="utf-8")
    with pytest.raises(ValueError, match="target conflict"):
        materialize_agent(request)
    assert target.read_text(encoding="utf-8") == "operator-owned content"
    discovered = list_agents(ListAgentsRequest(tmp_path))
    vibe = next(item for item in discovered.agents if item.id == "vibe-coder")
    assert vibe.materialized is False
    assert vibe.materialized_harness is None

    inventory = yaml.safe_load(
        (tmp_path / ".harpia/project.yml").read_text(encoding="utf-8")
    )["agent_inventory"]
    assert [item["agent_id"] for item in inventory] == ["vibe-coder"]
