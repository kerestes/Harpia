import tomllib
from pathlib import Path

import pytest
import yaml

from harpia.agents.materialization import (
    OPTIONAL_GATE_AGENT_IDS,
    plan_adopter_materialization,
    plan_canonical_agent_materialization,
    plan_context_reviewer_materialization,
    plan_reviewer_materialization,
)


def _frontmatter(content: str) -> dict[str, object]:
    return yaml.safe_load(content.split("---", 2)[1])


def test_reviewer_contracts_are_equivalent_but_textually_distinct() -> None:
    resources = [
        Path("libraries/agents/reviewer.md").read_text(encoding="utf-8"),
        Path("libraries/agents/reviewer-2.md").read_text(encoding="utf-8"),
    ]
    required_any = (
        ("active `.harpia/tasks/current.md`", "`.harpia/tasks/current.md`"),
        ("acceptance criteria",),
        ("relevant context", "applicable context"),
        ("read-only",),
        ("objective findings", "objective evidence"),
        (
            "Critical, High, Medium, Low, or Informational",
            "Critical, High, Medium, Low, or Informational.",
        ),
    )
    assert all(
        all(
            any(marker in resource for marker in alternatives)
            for alternatives in required_any
        )
        for resource in resources
    )
    assert resources[0] != resources[1]


def test_reviewer_materialization_uses_native_formats_without_models(
    tmp_path: Path,
) -> None:
    for harness, suffix in (
        ("OpenCode", ".md"),
        ("Codex", ".toml"),
        ("Claude Code", ".md"),
    ):
        plan = plan_reviewer_materialization(tmp_path, harness, ("first", "second"))
        assert len(plan.files) == 2
        assert plan.files[0].path.name == f"reviewer{suffix}"
        assert plan.files[1].path.name == f"reviewer-2{suffix}"
        if harness == "Codex":
            first = tomllib.loads(plan.files[0].content)
            second = tomllib.loads(plan.files[1].content)
            assert "model" not in first
            assert "model" not in second
            assert "developer_instructions" in first
            assert "instructions" not in first
        else:
            first = _frontmatter(plan.files[0].content)
            second = _frontmatter(plan.files[1].content)
            assert "model" not in first
            assert "model" not in second
            if harness == "OpenCode":
                assert first["mode"] == "subagent"
                assert "description" in first
            else:
                assert first["name"] == "reviewer"
                assert "description" in first


def test_project_models_take_precedence_over_installation_models(
    tmp_path: Path,
) -> None:
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment

    plan = plan_reviewer_materialization(
        tmp_path, "OpenCode", ("project",), ("installation",)
    )
    assert all("model" not in _frontmatter(item.content) for item in plan.files)
    assert resolve_reviewer_model_assignment(
        ("project",), ("installation",)
    ).models == ("project", "project")


def test_one_model_is_distributed_to_both_reviewers(tmp_path: Path) -> None:
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment

    plan = plan_reviewer_materialization(tmp_path, "Claude Code", ("one",))
    assert all("model" not in _frontmatter(item.content) for item in plan.files)
    assert resolve_reviewer_model_assignment(("one",)).models == ("one", "one")


def test_opaque_model_identifiers_remain_strings_in_live_resolution(
    tmp_path: Path,
) -> None:
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment

    for harness in ("OpenCode", "Claude Code"):
        for value in ("true", "null", "[foo]", "{foo: bar}"):
            root = tmp_path / harness.replace(" ", "-") / value.replace(" ", "-")
            root.mkdir(parents=True)
            plan = plan_reviewer_materialization(root, harness, (value,))
            assert all("model" not in _frontmatter(item.content) for item in plan.files)
            assert resolve_reviewer_model_assignment((value,)).models == (value, value)


def test_model_is_omitted_from_every_native_format_when_sources_are_empty(
    tmp_path: Path,
) -> None:
    for harness in ("OpenCode", "Codex", "Claude Code"):
        root = tmp_path / harness.replace(" ", "-")
        root.mkdir()
        plan = plan_reviewer_materialization(root, harness)
        for item in plan.files:
            document = (
                tomllib.loads(item.content)
                if harness == "Codex"
                else _frontmatter(item.content)
            )
            assert "model" not in document


def test_existing_reviewer_files_and_symlinks_are_preserved(tmp_path: Path) -> None:
    agents = tmp_path / ".opencode" / "agents"
    agents.mkdir(parents=True)
    existing = agents / "reviewer.md"
    existing.write_text("existing", encoding="utf-8")
    target = tmp_path / "target.md"
    target.write_text("target", encoding="utf-8")
    link = agents / "reviewer-2.md"
    link.symlink_to(target)

    plan = plan_reviewer_materialization(tmp_path, "OpenCode", ("model",))

    assert plan.files == ()
    assert existing.read_text(encoding="utf-8") == "existing"
    assert link.is_symlink()
    assert set(plan.preserved) == {existing, link}


def test_adopter_is_materialized_with_discovery_skill_in_all_native_formats(
    tmp_path: Path,
) -> None:
    for harness, suffix in (
        ("OpenCode", ".md"),
        ("Codex", ".toml"),
        ("Claude Code", ".md"),
    ):
        plan = plan_adopter_materialization(tmp_path, harness)
        agent = next(
            item for item in plan.files if item.path.name == f"adopter{suffix}"
        )
        skill = next(item for item in plan.files if item.path.name == "SKILL.md")
        assert skill.path.parts[-2:] == ("project-discovery", "SKILL.md")
        assert "context-reviewer" in agent.content
        assert "check_stack_compatibility" in agent.content
        assert "not implemented" not in agent.content.lower()
        if harness == "Codex":
            native = tomllib.loads(agent.content)
            assert native["name"] == "adopter"
            assert "read-only" in native["developer_instructions"]
        else:
            metadata = _frontmatter(agent.content)
            assert metadata.get("name", "adopter") == "adopter"
            if harness == "OpenCode":
                assert metadata["mode"] == "subagent"


def test_adopter_can_be_primary_for_adoption_initialization(tmp_path: Path) -> None:
    plan = plan_adopter_materialization(tmp_path, "OpenCode", primary=True)
    agent = next(item for item in plan.files if item.path.name == "adopter.md")
    assert _frontmatter(agent.content)["mode"] == "primary"


def test_common_stack_agents_are_materialized_with_user_facing_modes(
    tmp_path: Path,
) -> None:
    plans = plan_canonical_agent_materialization(tmp_path, "OpenCode")

    by_id = {
        item.path.stem: item
        for plan in plans
        for item in plan.files
        if "/agents/" in item.path.as_posix()
    }
    assert _frontmatter(by_id["architect"].content)["mode"] == "primary"
    assert _frontmatter(by_id["vibe-coder"].content)["mode"] == "primary"
    assert _frontmatter(by_id["feasibility-tester"].content)["mode"] == "primary"
    assert _frontmatter(by_id["solution-explorer"].content)["mode"] == "primary"
    assert _frontmatter(by_id["system-design-reviewer"].content)["mode"] == "subagent"
    assert _frontmatter(by_id["security-reviewer"].content)["mode"] == "subagent"
    assert "dba-reviewer" not in by_id


def test_context_reviewer_materializes_all_role_skills(tmp_path: Path) -> None:
    for harness, suffix in (
        ("OpenCode", ".md"),
        ("Codex", ".toml"),
        ("Claude Code", ".md"),
    ):
        plan = plan_context_reviewer_materialization(tmp_path, harness)
        agent = next(
            item for item in plan.files if item.path.name == f"context-reviewer{suffix}"
        )
        skills = {
            item.path.parts[-2] for item in plan.files if item.path.name == "SKILL.md"
        }
        assert skills == {
            "project-governance",
            "context-review",
            "context-maintenance",
        }
        assert "Bootstrap mode" in agent.content


def test_codex_agent_description_is_escaped_in_toml(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace

    from harpia.agents.loader import AgentLoader

    original_load = AgentLoader.load
    expected = 'Description with "quotes" and \\ slash\rcarriage\x01\x7f\nnext line'

    def load_with_special_description(self, agent_id: str):
        agent = original_load(self, agent_id)
        return replace(
            agent,
            metadata=agent.metadata.model_copy(update={"description": expected}),
        )

    monkeypatch.setattr(AgentLoader, "load", load_with_special_description)
    plan = plan_adopter_materialization(tmp_path, "Codex")
    agent_file = next(item for item in plan.files if item.path.name == "adopter.toml")

    assert tomllib.loads(agent_file.content)["description"] == expected


def test_codex_agent_instructions_round_trip_control_characters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace

    from harpia.agents.loader import AgentLoader

    original_load = AgentLoader.load
    expected = 'Body "quoted" \\ slash\r\n\t\b\f\x01\x7f end'

    def load_with_special_body(self, agent_id: str):
        agent = original_load(self, agent_id)
        return replace(agent, body=expected)

    monkeypatch.setattr(AgentLoader, "load", load_with_special_body)
    first = plan_adopter_materialization(tmp_path, "Codex")
    second = plan_adopter_materialization(tmp_path, "Codex")
    agent_file = next(item for item in first.files if item.path.name == "adopter.toml")
    repeated = next(item for item in second.files if item.path.name == "adopter.toml")
    parsed = tomllib.loads(agent_file.content)

    assert agent_file.content == repeated.content
    assert parsed["name"] == "adopter"
    assert parsed["developer_instructions"].startswith(expected + "\n\n")


def test_opencode_agents_receive_native_path_permissions(tmp_path: Path) -> None:
    adopter_plan = plan_adopter_materialization(tmp_path, "OpenCode")
    adopter = next(
        item for item in adopter_plan.files if item.path.name == "adopter.md"
    )
    adopter_rules = _frontmatter(adopter.content)["permissions"]
    assert {"action": "edit", "resource": "*", "effect": "deny"} not in adopter_rules
    assert {"action": "read", "resource": "*", "effect": "allow"} not in adopter_rules
    assert {"action": "edit", "resource": "*", "effect": "allow"} not in adopter_rules
    assert not any(rule["action"].startswith("harpia_") for rule in adopter_rules)

    reviewer_plan = plan_context_reviewer_materialization(tmp_path, "OpenCode")
    reviewer = next(
        item for item in reviewer_plan.files if item.path.name == "context-reviewer.md"
    )
    reviewer_rules = _frontmatter(reviewer.content)["permissions"]
    assert {"action": "edit", "resource": "*", "effect": "deny"} not in reviewer_rules
    assert {
        "action": "edit",
        "resource": ".harpia/context/**",
        "effect": "allow",
    } in reviewer_rules


@pytest.mark.parametrize(
    ("harness", "suffix"),
    (("Codex", ".toml"), ("Claude Code", ".md")),
)
def test_unsupported_harnesses_disclose_best_effort_scopes(
    tmp_path: Path,
    harness: str,
    suffix: str,
) -> None:
    adopter_plan = plan_adopter_materialization(tmp_path, harness)
    agent = next(
        item for item in adopter_plan.files if item.path.name == f"adopter{suffix}"
    )
    assert any("best-effort" in item.lower() for item in agent.content.splitlines())
    assert any("restriction" in item for item in adopter_plan.degradations)
    assert "permissions:" not in agent.content


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_implement_stack_materializes_only_centrally_selected_harness(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str
) -> None:
    import importlib
    from types import SimpleNamespace

    import yaml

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
            harness=SimpleNamespace(
                detected=[harness],
                compatible=[harness],
                registered=[harness],
                model_preferences=[],
            )
        ),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    (project / ".harpia/project.yml").write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        f"stack:\n  id: null\n  catalog_version: null\nharnesses: [{harness}]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    plan = ApprovedStackPlan(technology_ids=("react",))
    result = implement_stack(
        ImplementStackRequest(project, plan, ("frontend-developer",))
    )

    assert "frontend-developer" in result.agent_ids
    assert "backend-developer" not in result.agent_ids
    assert {
        "architect",
        "vibe-coder",
        "feasibility-tester",
        "security-reviewer",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
        "solution-explorer",
        "system-design-reviewer",
        "screen-explorer",
        "screen-design-reviewer",
    } <= set(result.agent_ids)
    selected_folder = {
        "OpenCode": ".opencode",
        "Codex": ".codex",
        "Claude Code": ".claude",
    }[harness]
    unselected_folders = {".opencode", ".codex", ".claude"} - {selected_folder}
    assert (project / selected_folder).is_dir()
    for folder in unselected_folders:
        assert not (project / folder).exists()
    stored = yaml.safe_load((project / ".harpia/project.yml").read_text())
    from harpia.config.project_config import load_project_config

    validated = load_project_config(project / ".harpia/project.yml")
    assert {item.agent_id for item in validated.agent_inventory} == set(
        result.agent_ids
    )
    assert {item["agent_id"] for item in stored["agent_inventory"]} == set(
        result.agent_ids
    )
    for agent_id, inventory_item in (
        (item["agent_id"], item) for item in stored["agent_inventory"]
    ):
        suffix, folder = {
            "OpenCode": (".md", ".opencode"),
            "Codex": (".toml", ".codex"),
            "Claude Code": (".md", ".claude"),
        }[harness]
        artifact = project / folder / "agents" / f"{agent_id}{suffix}"
        content = artifact.read_text(encoding="utf-8")
        if harness == "OpenCode":
            if agent_id in {
                "architect",
                "feasibility-tester",
                "solution-explorer",
                "screen-explorer",
            }:
                assert "mode: primary" in content
            elif agent_id in set(OPTIONAL_GATE_AGENT_IDS):
                assert "mode: subagent" in content
        else:
            assert "mode:" not in content
        for required_skill in inventory_item["required_skill_ids"]:
            assert required_skill in content, (harness, agent_id, required_skill)
    suffix = {"OpenCode": ".md", "Codex": ".toml", "Claude Code": ".md"}[harness]
    frontend_agent = (
        project / selected_folder / "agents" / f"frontend-developer{suffix}"
    )
    assert frontend_agent.is_file()
    assert "react" in frontend_agent.read_text(encoding="utf-8")
    skill_folder = ".agents" if harness == "Codex" else selected_folder
    assert (project / skill_folder / "skills/react/SKILL.md").is_file()
    if harness != "Codex":
        assert not (project / ".agents").exists()
    assert not (project / "src").exists()
    assert not (project / "package.json").exists()
    assert not (project / "pyproject.toml").exists()


def test_implement_stack_rejects_unavailable_global_config_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    config = project / ".harpia/project.yml"
    config.write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: []\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    before = config.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.implement_stack")
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )

    def unavailable():
        raise ValueError("global config unavailable")

    monkeypatch.setattr(module, "load_global_config", unavailable, raising=False)
    with pytest.raises(ValueError, match="global config unavailable"):
        implement_stack(
            ImplementStackRequest(
                project,
                ApprovedStackPlan(technology_ids=("python",)),
                ("backend-developer",),
            )
        )

    assert config.read_bytes() == before
    assert not (project / ".opencode").exists()
    assert not (project / ".codex").exists()
    assert not (project / ".claude").exists()


def test_implement_stack_is_idempotent_and_rejects_modified_agent_file(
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
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=[],
            )
        ),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    (project / ".harpia/project.yml").write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    request = ImplementStackRequest(
        project, ApprovedStackPlan(technology_ids=("react",)), ("frontend-developer",)
    )
    implement_stack(request)
    second = implement_stack(request)
    assert second.created_files == ()
    custom = project / ".opencode/agents/reviewer.md"
    assert custom in second.preserved_files
    custom.write_text("user content", encoding="utf-8")
    before = (project / ".harpia/project.yml").read_bytes()
    with pytest.raises(ValueError, match="conflict"):
        implement_stack(request)
    assert custom.read_text(encoding="utf-8") == "user content"
    assert (project / ".harpia/project.yml").read_bytes() == before


def test_implement_stack_writer_failure_rolls_back_and_rejects_symlink_escape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    from types import SimpleNamespace

    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.scaffolding.writer import ProjectWriteError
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
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=[],
            )
        ),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    config = project / ".harpia/project.yml"
    config.write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    before = config.read_bytes()
    writer = importlib.import_module("harpia.scaffolding.writer")
    original = writer._write_file

    def fail(transaction, path: Path, content: str) -> None:
        if path.name == "frontend-developer.md":
            raise OSError("injected write failure")
        original(transaction, path, content)

    monkeypatch.setattr(writer, "_write_file", fail)
    request = ImplementStackRequest(
        project, ApprovedStackPlan(technology_ids=("react",)), ("frontend-developer",)
    )
    with pytest.raises(ProjectWriteError):
        implement_stack(request)
    assert config.read_bytes() == before
    assert not (project / ".claude").exists()

    outside = tmp_path / "outside"
    outside.mkdir()
    (project / ".opencode").symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(writer, "_write_file", original)
    with pytest.raises(ProjectWriteError, match="symlink"):
        implement_stack(request)
    assert list(outside.iterdir()) == []


def test_component_agent_selection_is_deterministic_and_domain_scoped() -> None:
    from harpia.engine.use_cases.implement_stack import select_stack_agents

    base = {
        "architect",
        "vibe-coder",
        "feasibility-tester",
        "solution-explorer",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
        "system-design-reviewer",
        "security-reviewer",
    }
    backend = set(select_stack_agents(("backend-developer",)))
    assert "backend-developer" in backend
    assert "frontend-developer" not in backend
    assert base <= backend
    assert "database-specialist" not in backend
    frontend = set(select_stack_agents(("frontend-developer",)))
    assert base <= frontend
    assert "frontend-developer" in frontend
    assert "backend-developer" not in frontend
    combined = set(
        select_stack_agents(
            ("backend-developer", "frontend-developer", "database-specialist"),
            ("storage", "frontend_technology"),
        )
    )
    assert {
        "backend-developer",
        "frontend-developer",
        "screen-design-reviewer",
        "database-specialist",
        "dba-reviewer",
    } <= combined


def test_dev_profile_opencode_rules_follow_effective_shell_and_git_permissions(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import plan_developer_profile_materialization
    from harpia.config.project_config import ProjectPolicy

    materialization = plan_developer_profile_materialization(
        tmp_path, "OpenCode", ProjectPolicy.free_with_git_restrictions()
    )
    plans = {plan.agent.metadata.id: plan for plan in materialization.plans}

    backend_file = next(
        item
        for item in materialization.files
        if item.path == tmp_path / ".opencode/agents/backend-developer.md"
    )
    backend_frontmatter = _frontmatter(backend_file.content)
    backend_shell_rules = [
        rule for rule in backend_frontmatter["permissions"] if rule["action"] == "shell"
    ]
    backend_edit_rules = [
        rule for rule in backend_frontmatter["permissions"] if rule["action"] == "edit"
    ]
    backend_plan = plans["backend-developer"].permissions
    assert backend_plan.permission_for("shell") == "allow"
    assert backend_plan.permission_for("filesystem.write") == "allow"
    assert backend_plan.write_paths == (".",)
    assert backend_plan.can_write("src/harpia/example.py")
    assert {
        "action": "shell",
        "resource": "*",
        "effect": "allow",
    } not in backend_shell_rules
    assert {
        "action": "edit",
        "resource": "*",
        "effect": "allow",
    } not in backend_edit_rules
    assert backend_edit_rules[-1]["effect"] == "deny"
    assert "- `shell`: allow" in backend_file.content
    assert "- `filesystem.write`: allow" in backend_file.content

    architect_file = next(
        item
        for item in materialization.files
        if item.path == tmp_path / ".opencode/agents/architect.md"
    )
    architect_frontmatter = _frontmatter(architect_file.content)
    architect_shell_rules = [
        rule
        for rule in architect_frontmatter["permissions"]
        if rule["action"] == "shell"
    ]
    assert {
        "action": "shell",
        "resource": "*",
        "effect": "allow",
    } not in architect_shell_rules
    assert {
        "action": "shell",
        "resource": "git status*",
        "effect": "allow",
    } not in architect_shell_rules
    assert {
        "action": "shell",
        "resource": "git diff*",
        "effect": "allow",
    } not in architect_shell_rules
    architect_plan = plans["architect"].permissions
    assert architect_plan.permission_for("git.inspection") == "allow"
    assert architect_plan.permission_for("coordinate") == "allow"
    expected = {
        "git.local_mutations": "allow",
        "git.remote_writes": "deny",
        "git.destructive": "deny",
        "git.worktree": "requires_confirmation",
    }
    for operation, state in expected.items():
        assert architect_plan.permission_for(operation) == state
        assert f"- `{operation}`: {state}" in architect_file.content

    for resource in ("git push*", "git reset --hard*", "git worktree*"):
        expected_effect = "ask" if resource == "git worktree*" else "deny"
        assert {
            "action": "shell",
            "resource": resource,
            "effect": expected_effect,
        } in architect_shell_rules
        assert {
            "action": "shell",
            "resource": resource,
            "effect": "allow",
        } not in architect_shell_rules
    assert {
        "action": "shell",
        "resource": "git add*",
        "effect": "allow",
    } not in architect_shell_rules


def test_dev_profile_shell_capable_agents_do_not_allow_denied_git_operations(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import plan_developer_profile_materialization
    from harpia.config.project_config import ProjectPolicy

    materialization = plan_developer_profile_materialization(
        tmp_path, "OpenCode", ProjectPolicy.free_with_git_restrictions()
    )
    backend_file = next(
        item
        for item in materialization.files
        if item.path == tmp_path / ".opencode/agents/backend-developer.md"
    )
    rules = _frontmatter(backend_file.content)["permissions"]
    shell_rules = [rule for rule in rules if rule["action"] == "shell"]

    for resource in ("git push*", "git reset --hard*", "git worktree*"):
        expected_effect = "ask" if resource == "git worktree*" else "deny"
        assert {
            "action": "shell",
            "resource": resource,
            "effect": expected_effect,
        } in shell_rules
        assert {
            "action": "shell",
            "resource": resource,
            "effect": "allow",
        } not in shell_rules


def test_dev_profile_claude_preloads_exact_resolved_skill_ids(tmp_path: Path) -> None:
    from harpia.agents.materialization import plan_developer_profile_materialization
    from harpia.config.project_config import ProjectPolicy

    materialization = plan_developer_profile_materialization(
        tmp_path, "Claude Code", ProjectPolicy.free_with_git_restrictions()
    )

    for plan in materialization.plans:
        agent_file = next(
            item
            for item in materialization.files
            if item.path == tmp_path / ".claude/agents" / f"{plan.agent.metadata.id}.md"
        )
        frontmatter = _frontmatter(agent_file.content)
        assert frontmatter["skills"] == list(plan.skill_plan.skill_ids)


def test_stack_opencode_permissions_share_effective_plan(tmp_path: Path) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.agents.planning import resolve_agent_plan
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny", "shell": "approve"}
    )
    resolved = resolve_agent_plan(
        "architect",
        project_policy=policy,
        project_root=tmp_path,
        harness="OpenCode",
    )
    materialized = plan_stack_agent_materialization(tmp_path, "OpenCode", (resolved,))
    agent = materialized.files[0]
    metadata = _frontmatter(agent.content)
    rules = metadata["permissions"]
    assert {
        "action": "edit",
        "resource": ".harpia/tasks/**",
        "effect": "allow",
    } in rules
    assert {"action": "shell", "resource": "*", "effect": "ask"} not in rules
    assert "harness_mcp_startup`: deny" in agent.content


def test_opencode_filesystem_approval_projects_as_ask_across_agents(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import plan_developer_profile_materialization
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "approve"}
    )
    support = plan_adopter_materialization(tmp_path, "OpenCode", project_policy=policy)
    support_rules = _frontmatter(
        next(item for item in support.files if item.path.name == "adopter.md").content
    )["permissions"]
    assert {"action": "read", "resource": "*", "effect": "ask"} not in support_rules
    assert {"action": "edit", "resource": "*", "effect": "ask"} not in support_rules

    reviewers = plan_reviewer_materialization(
        tmp_path, "OpenCode", replace_targets=(), project_policy=policy
    )
    reviewer_file = next(
        item for item in reviewers.files if item.path.name == "reviewer.md"
    )
    reviewer_rules = _frontmatter(reviewer_file.content)["permissions"]
    assert {"action": "read", "resource": "*", "effect": "ask"} not in reviewer_rules

    developers = plan_developer_profile_materialization(tmp_path, "OpenCode", policy)
    developer_rules = _frontmatter(
        next(
            item
            for item in developers.files
            if item.path.name == "backend-developer.md"
        ).content
    )["permissions"]
    assert {"action": "edit", "resource": "*", "effect": "ask"} not in developer_rules


def test_opencode_permissive_defaults_keep_grep_and_unknown_git_open(
    tmp_path: Path,
) -> None:
    plan = plan_adopter_materialization(tmp_path, "OpenCode")
    rules = _frontmatter(
        next(item for item in plan.files if item.path.name == "adopter.md").content
    )["permissions"]
    assert not any(rule["action"] == "grep" for rule in rules)
    assert {
        "action": "shell",
        "resource": "git *",
        "effect": "allow",
    } not in rules
    assert {
        "action": "external_directory",
        "resource": "*",
        "effect": "ask",
    } not in rules


def test_opencode_external_directory_denies_with_systemic_filesystem_denial(
    tmp_path: Path,
) -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny"}
    )
    plan = plan_adopter_materialization(tmp_path, "OpenCode", project_policy=policy)
    rules = _frontmatter(
        next(item for item in plan.files if item.path.name == "adopter.md").content
    )["permissions"]
    assert {
        "action": "external_directory",
        "resource": "*",
        "effect": "deny",
    } in rules


def test_architect_opencode_external_directory_is_ask_without_broad_edit_access(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.agents.planning import resolve_agent_plan

    plan = resolve_agent_plan(
        "architect",
        harness="OpenCode",
        project_root=tmp_path,
    )
    materialized = plan_stack_agent_materialization(tmp_path, "OpenCode", (plan,))
    rules = _frontmatter(materialized.files[0].content)["permissions"]

    assert {
        "action": "external_directory",
        "resource": "*",
        "effect": "ask",
    } in rules
    assert {
        "action": "edit",
        "resource": "*",
        "effect": "allow",
    } not in rules


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_architect_external_directory_floor_is_disclosed_for_each_harness(
    tmp_path: Path, harness: str
) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.agents.planning import resolve_agent_plan

    plan = resolve_agent_plan(
        "architect",
        harness=harness,
        project_root=tmp_path,
    )
    materialized = plan_stack_agent_materialization(tmp_path, harness, (plan,))

    assert "- `external_directory`: ask" in materialized.files[0].content


def test_architect_opencode_external_directory_deny_policy_stays_ask(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.agents.planning import resolve_agent_plan
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem_outside_write": "deny"}
    )
    plan = resolve_agent_plan(
        "architect",
        harness="OpenCode",
        project_root=tmp_path,
        project_policy=policy,
    )
    materialized = plan_stack_agent_materialization(tmp_path, "OpenCode", (plan,))
    rules = _frontmatter(materialized.files[0].content)["permissions"]

    assert {
        "action": "external_directory",
        "resource": "*",
        "effect": "ask",
    } in rules


def test_opencode_renders_secret_and_system_read_denials(
    tmp_path: Path,
) -> None:
    installed = tmp_path / "installed-harpia"
    plan = plan_adopter_materialization(
        tmp_path, "OpenCode", installed_harpia_root=installed
    )
    rules = _frontmatter(
        next(item for item in plan.files if item.path.name == "adopter.md").content
    )["permissions"]

    assert {
        "action": "read",
        "resource": "**/.env*",
        "effect": "deny",
    } in rules
    assert {
        "action": "read",
        "resource": f"{installed}/**",
        "effect": "deny",
    } in rules
    assert {
        "action": "read",
        "resource": "/etc/**",
        "effect": "deny",
    } in rules
    assert {
        "action": "edit",
        "resource": f"{installed}/**",
        "effect": "deny",
    } in rules
    assert {"action": "read", "resource": "*", "effect": "allow"} not in rules


@pytest.mark.parametrize("harness", ["Codex", "Claude Code"])
def test_best_effort_disclosure_and_degradation_are_consistent(
    tmp_path: Path, harness: str
) -> None:
    import tomllib

    from harpia.agents.materialization import (
        plan_developer_profile_materialization,
        plan_stack_agent_materialization,
    )
    from harpia.agents.planning import resolve_agent_plan
    from harpia.config.project_config import ProjectPolicy

    label = "Codex" if harness == "Codex" else "Claude Code"
    disclosure = (
        "## Best-effort filesystem boundary\n\n"
        f"This {label} agent definition cannot enforce per-agent file path "
        "permissions. Follow the path boundaries above as instructions, but do "
        f"not claim that {label} enforces them natively.\n"
    )
    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"secrets": "allow"}
    )

    support = plan_adopter_materialization(tmp_path, harness)
    reviewer = plan_reviewer_materialization(tmp_path, harness)
    resolved = resolve_agent_plan("architect", project_root=tmp_path, harness=harness)
    stack = plan_stack_agent_materialization(tmp_path, harness, (resolved,))
    developer = plan_developer_profile_materialization(tmp_path, harness, policy)

    support_agent = next(
        item for item in support.files if item.path.name.startswith("adopter.")
    )
    reviewer_agent = next(
        item for item in reviewer.files if item.path.name.startswith("reviewer.")
    )
    stack_agent = stack.files[0]
    developer_agent = next(
        item for item in developer.files if item.path.name.startswith("architect.")
    )
    contents = []
    for item in (support_agent, reviewer_agent, stack_agent, developer_agent):
        contents.append(
            tomllib.loads(item.content)["developer_instructions"]
            if harness == "Codex"
            else item.content
        )
    assert all(disclosure in content for content in contents)
    assert support.degradations
    assert reviewer.degradations == support.degradations
    assert stack.degradations == resolved.permissions.degradations
    assert set(support.degradations).issubset(set(developer.degradations))


@pytest.mark.parametrize(
    ("local_state", "destructive_state", "expected"),
    (
        ("deny", "allow", "deny"),
        ("approve", "allow", "ask"),
        ("allow", "deny", "deny"),
        ("allow", "allow", "allow"),
    ),
)
def test_opencode_overlapping_git_patterns_use_restrictive_effective_state(
    tmp_path: Path, local_state: str, destructive_state: str, expected: str
) -> None:
    from fnmatch import fnmatchcase

    from harpia.config.project_config import GitPolicy, ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={
            "git": GitPolicy(
                local_mutations=local_state,
                destructive=destructive_state,
            )
        }
    )
    materialization = plan_adopter_materialization(
        tmp_path, "OpenCode", project_policy=policy
    )
    rules = _frontmatter(
        next(
            item for item in materialization.files if item.path.name == "adopter.md"
        ).content
    )["permissions"]

    def last_git_effect(command: str) -> str:
        matching = [
            rule
            for rule in rules
            if rule["action"] == "shell" and fnmatchcase(command, rule["resource"])
        ]
        return matching[-1]["effect"] if matching else "allow"

    for command in (
        "git restore file.txt",
        "git reset --hard HEAD",
        "git checkout -- file.txt",
        "git branch --delete old-branch",
    ):
        assert last_git_effect(command) == expected, command
    assert last_git_effect("git bisect start") == "allow"


def test_planner_policy_defaults_omitted_secret_semantics_to_allow() -> None:
    from types import SimpleNamespace

    from harpia.agents.materialization import project_planner_policy

    policy = project_planner_policy(
        SimpleNamespace(filesystem="allow", shell="allow", network="allow")
    )

    assert policy.secrets == "allow"


def _native_model(content: str, harness: str):  # type: ignore[no-untyped-def]
    if harness == "Codex":
        return tomllib.loads(content).get("model")
    return _frontmatter(content).get("model")


def _files_by_stem(files) -> dict[str, object]:  # type: ignore[no-untyped-def]
    return {
        item.path.stem: item for item in files if "/agents/" in item.path.as_posix()
    }


REVIEWER_MODEL_CASES = (
    ((), (), (None, None)),
    ((), ("model-a",), ("model-a", "model-a")),
    ((), ("model-a", "model-b"), ("model-a", "model-b")),
    ((), ("model-a", "model-b", "model-c")[:2], ("model-a", "model-b")),
    (
        ("project-a", "project-b"),
        ("install-a", "install-b"),
        ("project-a", "project-b"),
    ),
    (("project-a",), ("install-a", "install-b"), ("project-a", "project-a")),
)


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_developer_profile_materialization_assigns_only_reviewer_models(
    tmp_path: Path, harness: str
) -> None:
    from harpia.agents.materialization import plan_developer_profile_materialization
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions()
    suffix = ".toml" if harness == "Codex" else ".md"
    for index, (project, installation, expected) in enumerate(REVIEWER_MODEL_CASES):
        root = tmp_path / harness.replace(" ", "-") / str(index)
        root.mkdir(parents=True)
        plan = plan_developer_profile_materialization(
            root,
            harness,
            policy,
            project_models=project,
            installation_models=installation,
        )
        by_stem = _files_by_stem(plan.files)
        assert by_stem["reviewer"].path.name == f"reviewer{suffix}"  # type: ignore[attr-defined]
        assert _native_model(by_stem["reviewer"].content, harness) is None  # type: ignore[attr-defined]
        assert _native_model(by_stem["reviewer-2"].content, harness) is None  # type: ignore[attr-defined]
        from harpia.agents.reviewer_models import resolve_reviewer_model_assignment
        assert (
            resolve_reviewer_model_assignment(project, installation).models == expected
        )
        for agent_id, item in by_stem.items():
            if agent_id not in {"reviewer", "reviewer-2"}:
                assert _native_model(item.content, harness) is None, (harness, agent_id)  # type: ignore[attr-defined]


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_stack_materialization_assigns_only_reviewer_models(
    tmp_path: Path, harness: str
) -> None:
    from harpia.agents.materialization import plan_stack_agent_materialization
    from harpia.agents.planning import resolve_agent_plan

    root = tmp_path / harness.replace(" ", "-")
    root.mkdir(parents=True)
    plans = tuple(
        resolve_agent_plan(agent_id, harness=harness, project_root=root)
        for agent_id in ("reviewer", "reviewer-2", "architect")
    )
    for project, installation, expected in REVIEWER_MODEL_CASES:
        plan = plan_stack_agent_materialization(
            root,
            harness,
            plans,
            project_models=project,
            installation_models=installation,
        )
        by_stem = _files_by_stem(plan.files)
        assert _native_model(by_stem["reviewer"].content, harness) is None  # type: ignore[attr-defined]
        assert _native_model(by_stem["reviewer-2"].content, harness) is None  # type: ignore[attr-defined]
        from harpia.agents.reviewer_models import resolve_reviewer_model_assignment
        assert (
            resolve_reviewer_model_assignment(project, installation).models == expected
        )
        assert _native_model(by_stem["architect"].content, harness) is None


def test_reviewer_model_assignment_rejects_more_than_two_project_models(
    tmp_path: Path,
) -> None:
    from harpia.agents.materialization import (
        plan_developer_profile_materialization,
        plan_stack_agent_materialization,
    )
    from harpia.agents.planning import resolve_agent_plan
    from harpia.config.project_config import ProjectPolicy

    with pytest.raises(ValueError, match="at most two"):
        plan_reviewer_materialization(tmp_path, "OpenCode", ("a", "b", "c"))
    with pytest.raises(ValueError, match="at most two"):
        plan_developer_profile_materialization(
            tmp_path,
            "OpenCode",
            ProjectPolicy.free_with_git_restrictions(),
            project_models=("a", "b", "c"),
        )
    resolved = resolve_agent_plan("reviewer", harness="OpenCode", project_root=tmp_path)
    with pytest.raises(ValueError, match="at most two"):
        plan_stack_agent_materialization(
            tmp_path, "OpenCode", (resolved,), project_models=("a", "b", "c")
        )


def test_reviewer_model_assignment_slices_installation_models_to_two(
    tmp_path: Path,
) -> None:
    # The single shared resolver slices installation preferences to at most
    # two (only reached when the project declares none), so materialization,
    # dev setup, and implement_stack all agree without per-caller slicing.
    from harpia.agents.materialization import (
        plan_developer_profile_materialization,
    )
    from harpia.config.project_config import ProjectPolicy

    plan = plan_developer_profile_materialization(
        tmp_path,
        "OpenCode",
        ProjectPolicy.free_with_git_restrictions(),
        installation_models=("a", "b", "c"),
    )
    by_stem = _files_by_stem(plan.files)
    assert _native_model(by_stem["reviewer"].content, "OpenCode") is None
    assert _native_model(by_stem["reviewer-2"].content, "OpenCode") is None
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment
    assert resolve_reviewer_model_assignment((), ("a", "b", "c")).models == ("a", "b")


def _write_stack_project(
    project: Path, agents_yaml: str = "agents: []\n", harness: str = "OpenCode"
) -> None:
    (project / ".harpia").mkdir(parents=True)
    (project / ".harpia/project.yml").write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        f"harnesses: [{harness}]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n" + agents_yaml,
        encoding="utf-8",
    )


def _native_file_model(path: Path, harness: str):  # type: ignore[no-untyped-def]
    return _native_model(path.read_text(encoding="utf-8"), harness)


def _assert_live_models(
    project: Path,
    installation: tuple[str, ...],
    expected: tuple[str | None, str | None],
) -> None:
    from types import SimpleNamespace

    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import resolve_reviewer_models

    result = resolve_reviewer_models(
        ResolveReviewerModelsRequest(project),
        global_config=SimpleNamespace(  # type: ignore[arg-type]
            harness=SimpleNamespace(model_preferences=installation)
        ),
    )
    assert tuple(slot.model for slot in result.slots) == expected


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_implement_stack_slices_third_installation_reviewer_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str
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
            harness=SimpleNamespace(
                name=harness,
                model_preferences=["install-a", "install-b", "install-c"],
            )
        ),
    )
    project = tmp_path / harness.replace(" ", "-")
    project.mkdir()
    _write_stack_project(project, harness=harness)

    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    folder = {"OpenCode": ".opencode", "Codex": ".codex", "Claude Code": ".claude"}[
        harness
    ]
    suffix = ".toml" if harness == "Codex" else ".md"
    agents_dir = project / folder / "agents"
    assert _native_file_model(agents_dir / f"reviewer{suffix}", harness) is None
    assert (
        _native_file_model(agents_dir / f"reviewer-2{suffix}", harness) is None
    )
    assert _native_file_model(agents_dir / f"architect{suffix}", harness) is None
    _assert_live_models(project, ("install-a", "install-b", "install-c"),
                        ("install-a", "install-b"))


def test_implement_stack_project_snapshot_models_take_precedence(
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
            harness=SimpleNamespace(
                name="OpenCode", model_preferences=["install-a", "install-b"]
            )
        ),
    )
    project = tmp_path / "project"
    project.mkdir()
    _write_stack_project(
        project,
        agents_yaml=(
            "agents:\n"
            "  - agent: OpenCode\n"
            "    model: project-a\n"
            "  - agent: OpenCode\n"
            "    model: project-b\n"
        ),
    )

    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    agents_dir = project / ".opencode" / "agents"
    assert _native_file_model(agents_dir / "reviewer.md", "OpenCode") is None
    assert _native_file_model(agents_dir / "reviewer-2.md", "OpenCode") is None
    assert _native_file_model(agents_dir / "architect.md", "OpenCode") is None
    _assert_live_models(project, ("install-a", "install-b"), ("project-a", "project-b"))


@pytest.mark.parametrize(
    ("installation_preferences", "expected"),
    [
        (("install-a", "install-b"), ("install-a", "install-b")),
        ((), (None, None)),
    ],
)
def test_implement_stack_uses_persisted_project_harness_over_global_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    installation_preferences: tuple[str, ...],
    expected: tuple[str | None, str | None],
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
            harness=SimpleNamespace(
                name="OpenCode", model_preferences=list(installation_preferences)
            )
        ),
    )
    project = tmp_path / "project"
    project.mkdir()
    _write_stack_project(
        project,
        agents_yaml=(
            "agents:\n"
            "  - agent: Codex\n"
            "    model: codex-project-a\n"
            "  - agent: Codex\n"
            "    model: codex-project-b\n"
        ),
        harness="Codex",
    )

    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    agents_dir = project / ".codex" / "agents"
    reviewer = agents_dir / "reviewer.toml"
    reviewer_2 = agents_dir / "reviewer-2.toml"
    assert _native_file_model(reviewer, "Codex") is None
    assert _native_file_model(reviewer_2, "Codex") is None
    _assert_live_models(project, installation_preferences,
                        ("codex-project-a", "codex-project-b"))
    assert not (project / ".opencode").exists()


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_implement_stack_project_snapshot_models_take_precedence_for_each_harness(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str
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
            harness=SimpleNamespace(
                name=harness, model_preferences=["install-a", "install-b"]
            )
        ),
    )
    project = tmp_path / harness.replace(" ", "-")
    project.mkdir()
    _write_stack_project(
        project,
        agents_yaml=(
            "agents:\n"
            f"  - agent: {harness}\n    model: project-a\n"
            f"  - agent: {harness}\n    model: project-b\n"
        ),
        harness=harness,
    )

    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    folder = {"OpenCode": ".opencode", "Codex": ".codex", "Claude Code": ".claude"}[
        harness
    ]
    suffix = ".toml" if harness == "Codex" else ".md"
    agents_dir = project / folder / "agents"
    reviewer = agents_dir / f"reviewer{suffix}"
    reviewer_2 = agents_dir / f"reviewer-2{suffix}"
    assert _native_file_model(reviewer, harness) is None
    assert _native_file_model(reviewer_2, harness) is None
    assert _native_file_model(agents_dir / f"architect{suffix}", harness) is None
    _assert_live_models(project, ("install-a", "install-b"), ("project-a", "project-b"))
    if harness == "Claude Code":
        assert (
            "model" not in _frontmatter(reviewer.read_text(encoding="utf-8"))
        )
        assert (
            "model" not in _frontmatter(reviewer_2.read_text(encoding="utf-8"))
        )


@pytest.mark.parametrize(
    ("snapshot_harness", "global_harness", "installation_preferences", "expected"),
    [
        (
            "Claude Code",
            "OpenCode",
            ("install-a", "install-b"),
            ("install-a", "install-b"),
        ),
        ("Claude Code", "OpenCode", (), (None, None)),
        (
            "OpenCode",
            "Claude Code",
            ("install-a", "install-b"),
            ("install-a", "install-b"),
        ),
        (
            "Codex",
            "Claude Code",
            ("install-a", "install-b"),
            ("install-a", "install-b"),
        ),
        (
            "Claude Code",
            "Codex",
            ("install-a", "install-b"),
            ("install-a", "install-b"),
        ),
    ],
)
def test_implement_stack_uses_project_harness_for_snapshot_models_including_claude(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    snapshot_harness: str,
    global_harness: str,
    installation_preferences: tuple[str, ...],
    expected: tuple[str | None, str | None],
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
            harness=SimpleNamespace(
                name=global_harness,
                model_preferences=list(installation_preferences),
            )
        ),
    )
    slug = {"OpenCode": "opencode", "Codex": "codex", "Claude Code": "claude"}[
        snapshot_harness
    ]
    snapshot_models = (f"{slug}-project-a", f"{slug}-project-b")
    project = tmp_path / "project"
    project.mkdir()
    _write_stack_project(
        project,
        agents_yaml=(
            "agents:\n"
            f"  - agent: {snapshot_harness}\n    model: {snapshot_models[0]}\n"
            f"  - agent: {snapshot_harness}\n    model: {snapshot_models[1]}\n"
        ),
        harness=snapshot_harness,
    )

    implement_stack(
        ImplementStackRequest(
            project,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    folders = {"OpenCode": ".opencode", "Codex": ".codex", "Claude Code": ".claude"}
    folder = folders[snapshot_harness]
    suffix = ".toml" if snapshot_harness == "Codex" else ".md"
    agents_dir = project / folder / "agents"
    reviewer = agents_dir / f"reviewer{suffix}"
    reviewer_2 = agents_dir / f"reviewer-2{suffix}"
    assert _native_file_model(reviewer, snapshot_harness) is None
    assert _native_file_model(reviewer_2, snapshot_harness) is None
    _assert_live_models(project, installation_preferences, snapshot_models)
    for other in set(folders) - {snapshot_harness}:
        assert not (project / folders[other]).exists()
