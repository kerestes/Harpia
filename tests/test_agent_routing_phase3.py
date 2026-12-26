"""Focused explicit stack-agent selection checks."""

import shutil
import tomllib
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from harpia.agents.planning import resolve_agent_plan
from harpia.engine.requests import ImplementStackRequest
from harpia.engine.use_cases.implement_stack import select_stack_agents
from harpia.skills import ApprovedStackPlan
from harpia.skills.contextual import BoundSkillSelection
from harpia.skills.loader import SkillLoader

ROOT = Path(__file__).parents[1]


def setup_project(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    resource: Path,
    harness: str = "OpenCode",
) -> Path:
    import harpia.engine.use_cases.implement_stack as module

    marker = tmp_path / ".harpia" / "project.yml"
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
    monkeypatch.setattr(module, "resource_root", lambda: resource)
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=[],
            )
        ),
    )
    return marker


def test_stack_agents_are_explicit_and_keep_canonical_base() -> None:
    selected = select_stack_agents(("backend-developer", "database-specialist"))
    assert "backend-developer" in selected
    assert "database-specialist" in selected
    assert "frontend-developer" not in selected
    assert "architect" in selected
    assert "dba-reviewer" not in selected
    assert "dba-reviewer" in select_stack_agents(
        ("backend-developer", "database-specialist"), ("storage",)
    )


@pytest.mark.parametrize("agent", ["unknown-agent", "planner", "reviewer"])
def test_stack_agents_reject_ineligible_ids(agent: str) -> None:
    with pytest.raises(ValueError):
        select_stack_agents((agent,))


def test_routing_does_not_change_permissions_or_explicit_binding() -> None:
    baseline = resolve_agent_plan("database-specialist", resource_root=ROOT)
    routed = resolve_agent_plan(
        "database-specialist",
        resource_root=ROOT,
        approved_stack_skill_ids=("mongodb",),
    )
    assert baseline.permissions == routed.permissions
    bound = resolve_agent_plan(
        "database-specialist",
        resource_root=ROOT,
        bound_selection=BoundSkillSelection(
            role="database-specialist", skill_ids=["javascript"]
        ),
    )
    assert "javascript" in bound.skill_plan.skill_ids


def test_all_automatic_skills_declare_recipients() -> None:
    from harpia.agents.loader import AgentLoader

    known = {agent.id for agent in AgentLoader(ROOT).registry.agents}
    for skill in SkillLoader(ROOT).registry.skills:
        if skill.applies_to:
            assert skill.stack_recipients, skill.id
            assert set(skill.stack_recipients) <= known


@pytest.mark.parametrize(
    "language,framework",
    [("python", "django"), ("php", "symfony"), ("php", "laravel")],
)
def test_server_frameworks_route_to_backend_not_frontend(
    language: str, framework: str
) -> None:
    from harpia.skills import resolve_approved_stack_plan

    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=(language, framework)), resource_root=ROOT
    )
    skill = next(skill for skill in resolved.skills if skill.entry.id == framework)
    assert "backend-developer" in skill.entry.stack_recipients
    assert "frontend-developer" not in skill.entry.stack_recipients
    explicitly_bound = resolve_agent_plan(
        "frontend-developer",
        resource_root=ROOT,
        bound_selection=BoundSkillSelection(
            role="frontend-developer", skill_ids=[framework]
        ),
    )
    assert framework in explicitly_bound.skill_plan.skill_ids


@pytest.mark.parametrize(
    "language,framework",
    [("python", "django"), ("php", "symfony"), ("php", "laravel")],
)
def test_server_framework_distribution_for_selected_agents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, language: str, framework: str
) -> None:
    import harpia.engine.use_cases.implement_stack as implementation

    marker = setup_project(tmp_path, monkeypatch, ROOT)
    implementation.implement_stack(
        ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=(language, framework)),
            ("backend-developer", "frontend-developer"),
        ),
        index_path=tmp_path / "index",
    )
    inventory = {
        entry["agent_id"]: entry["required_skill_ids"]
        for entry in yaml.safe_load(marker.read_text())["agent_inventory"]
    }
    assert framework in inventory["backend-developer"]
    assert framework not in inventory["frontend-developer"]


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_init_reviewers_use_stack_renderer(tmp_path: Path, harness: str) -> None:
    from harpia.agents.materialization import (
        plan_reviewer_materialization,
        plan_stack_agent_materialization,
    )

    initial = plan_reviewer_materialization(tmp_path, harness)
    plans = tuple(
        resolve_agent_plan(
            agent_id, resource_root=ROOT, project_root=tmp_path, harness=harness
        )
        for agent_id in ("reviewer", "reviewer-2")
    )
    stack = plan_stack_agent_materialization(tmp_path, harness, plans)
    assert {f.path.name: f.content for f in initial.files} == {
        f.path.name: f.content for f in stack.files
    }


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
@pytest.mark.parametrize("agent_id", ["context-reviewer", "adopter"])
def test_init_support_agents_use_stack_renderer(
    tmp_path: Path, harness: str, agent_id: str
) -> None:
    from harpia.agents.materialization import (
        _stack_agent_file,
        plan_adopter_materialization,
        plan_context_reviewer_materialization,
    )

    primary = agent_id == "adopter"
    initial = (
        plan_adopter_materialization(tmp_path, harness, primary=True)
        if primary
        else plan_context_reviewer_materialization(tmp_path, harness)
    )
    plan = resolve_agent_plan(
        agent_id, resource_root=ROOT, project_root=tmp_path, harness=harness
    )
    expected = _stack_agent_file(plan, harness, primary=primary)
    native = next(f for f in initial.files if f.path.name == expected.path.name)
    assert native.content == expected.content


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_init_planner_uses_stack_renderer(tmp_path: Path, harness: str) -> None:
    from harpia.agents.materialization import (
        _stack_agent_file,
        plan_planner_materialization,
    )
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions()
    initial = plan_planner_materialization(tmp_path, harness, policy)
    plan = resolve_agent_plan(
        "planner",
        resource_root=ROOT,
        project_root=tmp_path,
        harness=harness,
        project_policy=policy,
    )
    expected = _stack_agent_file(plan, harness, primary=True)
    native = next(f for f in initial.files if f.path.name == expected.path.name)
    assert native.content == expected.content


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_actual_init_stack_and_binding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str
) -> None:
    import importlib

    from test_init import GLOBAL, Interaction

    import harpia.engine.use_cases.bind_skills as binding
    import harpia.engine.use_cases.implement_stack as implementation
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import (
        BindSkillsRequest,
        InitializeProjectRequest,
        ResolveReviewerModelsRequest,
    )
    from harpia.engine.use_cases.resolve_reviewer_models import resolve_reviewer_models

    initialization = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    root = tmp_path / "project"
    root.mkdir()
    global_path = tmp_path / "global.yml"
    global_path.write_text(GLOBAL.replace("[OpenCode]", f"[{harness}]"))
    config = load_global_config(global_path)
    monkeypatch.setattr(
        initialization, "coordination_index_path", lambda: tmp_path / "index"
    )
    monkeypatch.setattr(implementation, "load_global_config", lambda: config)
    monkeypatch.setattr(binding, "load_global_config", lambda: config)
    initialization.initialize_project(
        InitializeProjectRequest(
            project_root=root, global_config_path=global_path, interaction=Interaction()
        )
    )
    request = ImplementStackRequest(
        root,
        ApprovedStackPlan(technology_ids=("javascript",)),
        ("backend-developer",),
    )
    implementation.implement_stack(request, index_path=tmp_path / "index")
    directory, suffix = {
        "OpenCode": (".opencode", ".md"),
        "Codex": (".codex", ".toml"),
        "Claude Code": (".claude", ".md"),
    }[harness]
    agents = root / directory / "agents"
    target = agents / f"backend-developer{suffix}"
    before = target.read_bytes()
    implementation.implement_stack(request, index_path=tmp_path / "index")
    assert target.read_bytes() == before
    reviewer = (agents / f"reviewer{suffix}").read_text()
    reviewer2 = (agents / f"reviewer-2{suffix}").read_bytes()
    reviewer_before = (agents / f"reviewer{suffix}").read_bytes()
    for content in (reviewer, reviewer2.decode()):
        metadata = (
            tomllib.loads(content)
            if harness == "Codex"
            else yaml.safe_load(content.split("---", 2)[1])
        )
        assert "model" not in metadata
    live = resolve_reviewer_models(
        ResolveReviewerModelsRequest(root), global_config=config
    )
    assert tuple(slot.model for slot in live.slots) == ("agent:model", "agent:model")
    assert all(slot.source == "project" for slot in live.slots)
    assert not live.materialized_drift
    assert "direct_agent_installation_access" in target.read_text()
    result = binding.bind_skills(
        BindSkillsRequest(root, "backend-developer", ("fastmcp-development",))
    )
    assert result.agent_id == "backend-developer"
    assert "fastmcp-development" in target.read_text()
    assert "direct_agent_installation_access" in target.read_text()
    assert (agents / f"reviewer{suffix}").read_bytes() == reviewer_before
    assert (agents / f"reviewer-2{suffix}").read_bytes() == reviewer2
    inventory = yaml.safe_load((root / ".harpia" / "project.yml").read_text())
    required = next(
        x["required_skill_ids"]
        for x in inventory["agent_inventory"]
        if x["agent_id"] == "backend-developer"
    )
    assert required.index("javascript") < required.index("fastmcp-development")


@pytest.mark.parametrize(
    "harness,folder,suffix",
    [
        ("OpenCode", ".opencode", ".md"),
        ("Codex", ".codex", ".toml"),
        ("Claude Code", ".claude", ".md"),
    ],
)
def test_pristine_stack_agent_updates_when_plan_changes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    harness: str,
    folder: str,
    suffix: str,
) -> None:
    import harpia.engine.use_cases.implement_stack as implementation

    marker = setup_project(tmp_path, monkeypatch, ROOT, harness=harness)
    monkeypatch.setattr(
        implementation,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(
                detected=[harness],
                compatible=[harness],
                registered=[harness],
                model_preferences=[],
            )
        ),
    )

    def request(technology: str) -> ImplementStackRequest:
        return ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=(technology,)),
            ("backend-developer",),
        )

    implementation.implement_stack(request("python"), index_path=tmp_path / "index")
    target = tmp_path / folder / "agents" / f"backend-developer{suffix}"
    first = target.read_bytes()
    implementation.implement_stack(request("javascript"), index_path=tmp_path / "index")
    assert target.read_bytes() != first
    content = target.read_text()
    assert "- `javascript`" in content
    assert "- `python`" not in content
    inventory = yaml.safe_load(marker.read_text())["agent_inventory"]
    agent = next(x for x in inventory if x["agent_id"] == "backend-developer")
    assert "javascript" in agent["required_skill_ids"]
    assert "python" not in agent["required_skill_ids"]


@pytest.mark.parametrize(
    "harness,folder,suffix",
    [
        ("OpenCode", ".opencode", ".md"),
        ("Codex", ".codex", ".toml"),
        ("Claude Code", ".claude", ".md"),
    ],
)
def test_modified_stack_agent_blocks_changed_plan_without_writes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    harness: str,
    folder: str,
    suffix: str,
) -> None:
    import harpia.engine.use_cases.implement_stack as implementation

    marker = setup_project(tmp_path, monkeypatch, ROOT, harness=harness)
    monkeypatch.setattr(
        implementation,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(
                detected=[harness],
                compatible=[harness],
                registered=[harness],
                model_preferences=[],
            )
        ),
    )

    def request(technology: str) -> ImplementStackRequest:
        return ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=(technology,)),
            ("backend-developer",),
        )

    implementation.implement_stack(request("python"), index_path=tmp_path / "index")
    target = tmp_path / folder / "agents" / f"backend-developer{suffix}"
    target.write_bytes(target.read_bytes() + b"\nuser edit\n")
    before_marker = marker.read_bytes()
    before_target = target.read_bytes()
    before_paths = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}
    with pytest.raises(ValueError, match="conflict"):
        implementation.implement_stack(
            request("javascript"), index_path=tmp_path / "index"
        )
    assert marker.read_bytes() == before_marker
    assert target.read_bytes() == before_target
    assert {path.relative_to(tmp_path) for path in tmp_path.rglob("*")} == before_paths


@pytest.mark.parametrize(
    "harness,folder,suffix",
    [
        ("OpenCode", ".opencode", ".md"),
        ("Codex", ".codex", ".toml"),
        ("Claude Code", ".claude", ".md"),
    ],
)
def test_existing_modified_native_agent_fails_before_writes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    harness: str,
    folder: str,
    suffix: str,
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    marker = setup_project(tmp_path, monkeypatch, ROOT, harness=harness)
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(
                detected=[harness],
                compatible=[harness],
                registered=[harness],
                model_preferences=[],
            )
        ),
    )
    target = tmp_path / folder / "agents" / f"backend-developer{suffix}"
    target.parent.mkdir(parents=True)
    target.write_text("unowned agent\n")
    before = marker.read_bytes()
    with pytest.raises(ValueError, match="conflict"):
        module.implement_stack(
            ImplementStackRequest(
                tmp_path,
                ApprovedStackPlan(technology_ids=("javascript",)),
                ("backend-developer",),
            ),
            index_path=tmp_path / "index.yml",
        )
    assert marker.read_bytes() == before
    assert target.read_text() == "unowned agent\n"
    assert not (tmp_path / "index.yml").exists()


@pytest.mark.parametrize(
    "harness,folder,suffix",
    [
        ("OpenCode", ".opencode", ".md"),
        ("Codex", ".codex", ".toml"),
        ("Claude Code", ".claude", ".md"),
    ],
)
def test_equivalent_stack_definition_is_preserved(
    tmp_path: Path, harness: str, folder: str, suffix: str
) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    plan = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        project_root=tmp_path,
        approved_stack_skill_ids=("javascript",),
    )
    first = plan_stack_agent_materialization(tmp_path, harness, (plan,))
    write_project_files(ProjectWritePlan(tmp_path, first.files))
    target = tmp_path / folder / "agents" / f"backend-developer{suffix}"
    before = target.read_bytes()
    retry = plan_stack_agent_materialization(
        tmp_path, harness, (plan,), verify_existing=True
    )
    assert retry.files == ()
    assert retry.preserved == (target,)
    assert target.read_bytes() == before


def test_symlink_native_definition_fails_closed(tmp_path: Path) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization

    target = tmp_path / ".opencode" / "agents" / "backend-developer.md"
    target.parent.mkdir(parents=True)
    outside = tmp_path / "unowned"
    outside.write_text("unchanged")
    target.symlink_to(outside)
    plan = resolve_agent_plan("backend-developer", resource_root=ROOT)
    with pytest.raises(ValueError, match="conflict"):
        plan_stack_agent_materialization(
            tmp_path, "OpenCode", (plan,), verify_existing=True
        )
    assert outside.read_text() == "unchanged"


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_init_reviewer_matches_stack_plan(tmp_path: Path, harness: str) -> None:
    from harpia.agents.materialization import (
        plan_reviewer_materialization,
        plan_stack_agent_materialization,
    )
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    initial = plan_reviewer_materialization(tmp_path, harness)
    write_project_files(ProjectWritePlan(tmp_path, initial.files))
    plan = resolve_agent_plan(
        "reviewer", resource_root=ROOT, project_root=tmp_path, harness=harness
    )
    planned = plan_stack_agent_materialization(
        tmp_path, harness, (plan,), verify_existing=True
    )
    assert not planned.files
    assert len(planned.preserved) == 1


def test_routes_selected_skills_without_selecting_frontend(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    marker = setup_project(tmp_path, monkeypatch, ROOT)
    result = module.implement_stack(
        ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=("javascript", "nodejs", "mongodb")),
            ("backend-developer", "database-specialist"),
        ),
        index_path=tmp_path / "index.yml",
    )
    inventory = {
        item["agent_id"]: item["required_skill_ids"]
        for item in yaml.safe_load(marker.read_text())["agent_inventory"]
    }
    assert "frontend-developer" not in result.agent_ids
    assert "javascript" in inventory["backend-developer"]
    assert "mongodb" in inventory["database-specialist"]
    assert "javascript" not in inventory["database-specialist"]
    assert "javascript" not in inventory["dba-reviewer"]
    for agent_id, skill_ids in inventory.items():
        native = (tmp_path / ".opencode" / "agents" / f"{agent_id}.md").read_text()
        required = native.split("## Required skills\n\n", 1)[1].split("\n\n", 1)[0]
        assert required.splitlines() == [f"- `{skill_id}`" for skill_id in skill_ids]


@pytest.mark.parametrize("recipients", [[], ["unregistered-agent"]])
def test_invalid_recipients_fail_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, recipients: list[str]
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    resources = tmp_path / "resources"
    shutil.copytree(ROOT / "libraries", resources / "libraries")
    shutil.copytree(ROOT / "catalog", resources / "catalog")
    registry = resources / "libraries" / "skills" / "registry.yml"
    data = yaml.safe_load(registry.read_text())
    javascript = next(s for s in data["skills"] if s["id"] == "javascript")
    javascript["stack_recipients"] = recipients
    registry.write_text(yaml.safe_dump(data, sort_keys=False))
    project = tmp_path / "project"
    project.mkdir()
    marker = setup_project(project, monkeypatch, resources)
    before = marker.read_bytes()
    with pytest.raises(ValueError, match="recipient"):
        module.implement_stack(
            ImplementStackRequest(
                project,
                ApprovedStackPlan(technology_ids=("javascript",)),
                ("backend-developer",),
            ),
            index_path=tmp_path / "index.yml",
        )
    assert marker.read_bytes() == before
    assert sorted(str(p.relative_to(project)) for p in project.rglob("*")) == [
        ".harpia",
        ".harpia/project.yml",
    ]
    assert not (tmp_path / "index.yml").exists()


def test_unselected_automatic_recipient_rejected_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    marker = setup_project(tmp_path, monkeypatch, ROOT)
    before = marker.read_bytes()
    index = tmp_path / "index.yml"
    index.write_bytes(b"existing index")
    with pytest.raises(ValueError, match="react.*recipient"):
        module.implement_stack(
            ImplementStackRequest(
                tmp_path, ApprovedStackPlan(technology_ids=("react",)), ()
            ),
            index_path=index,
        )
    assert marker.read_bytes() == before
    assert index.read_bytes() == b"existing index"
    assert not (tmp_path / ".opencode").exists()


def test_selected_recipient_receives_automatic_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    marker = setup_project(tmp_path, monkeypatch, ROOT)
    result = module.implement_stack(
        ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=("react",)),
            ("frontend-developer",),
        ),
        index_path=tmp_path / "index",
    )
    inventory = {
        item["agent_id"]: item["required_skill_ids"]
        for item in yaml.safe_load(marker.read_text())["agent_inventory"]
    }
    assert "react" in inventory["frontend-developer"]
    assert "backend-developer" not in result.agent_ids


def test_multiple_selected_and_base_recipients_receive_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.implement_stack as module

    marker = setup_project(tmp_path, monkeypatch, ROOT)
    module.implement_stack(
        ImplementStackRequest(
            tmp_path,
            ApprovedStackPlan(technology_ids=("postgresql",)),
            ("backend-developer", "database-specialist"),
        ),
        index_path=tmp_path / "index",
    )
    inventory = {
        item["agent_id"]: item["required_skill_ids"]
        for item in yaml.safe_load(marker.read_text())["agent_inventory"]
    }
    for agent_id in ("backend-developer", "database-specialist", "dba-reviewer"):
        assert "postgresql" in inventory[agent_id]
