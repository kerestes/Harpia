import tomllib
from pathlib import Path

import pytest
import yaml

from harpia.agents.materialization import (
    plan_adopter_materialization,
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


def test_reviewer_materialization_uses_native_formats_and_model_order(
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
            assert first["model"] == "first"
            assert second["model"] == "second"
            assert "developer_instructions" in first
            assert "instructions" not in first
        else:
            first = _frontmatter(plan.files[0].content)
            second = _frontmatter(plan.files[1].content)
            assert first["model"] == "first"
            assert second["model"] == "second"
            if harness == "OpenCode":
                assert first["mode"] == "subagent"
                assert "description" in first
            else:
                assert first["name"] == "reviewer"
                assert "description" in first


def test_project_models_take_precedence_over_installation_models(
    tmp_path: Path,
) -> None:
    plan = plan_reviewer_materialization(
        tmp_path, "OpenCode", ("project",), ("installation",)
    )
    assert all(_frontmatter(item.content)["model"] == "project" for item in plan.files)


def test_one_model_is_distributed_to_both_reviewers(tmp_path: Path) -> None:
    plan = plan_reviewer_materialization(tmp_path, "Claude Code", ("one",))
    assert all(_frontmatter(item.content)["model"] == "one" for item in plan.files)


def test_yaml_model_identifiers_remain_strings_in_native_frontmatter(
    tmp_path: Path,
) -> None:
    for harness in ("OpenCode", "Claude Code"):
        for value in ("true", "null", "[foo]", "{foo: bar}"):
            root = tmp_path / harness.replace(" ", "-") / value.replace(" ", "-")
            root.mkdir(parents=True)
            plan = plan_reviewer_materialization(root, harness, (value,))
            assert all(
                _frontmatter(item.content)["model"] == value for item in plan.files
            )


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


def test_opencode_agents_receive_native_path_permissions(tmp_path: Path) -> None:
    adopter_plan = plan_adopter_materialization(tmp_path, "OpenCode")
    adopter = next(
        item for item in adopter_plan.files if item.path.name == "adopter.md"
    )
    adopter_rules = _frontmatter(adopter.content)["permissions"]
    assert {"action": "edit", "resource": "*", "effect": "deny"} in adopter_rules
    assert {
        "action": "read",
        "resource": "**/.env*",
        "effect": "deny",
    } in adopter_rules
    assert {
        "action": "read",
        "resource": "**/secrets.*",
        "effect": "deny",
    } in adopter_rules
    assert {
        "action": "read",
        "resource": ".harpia/project.yml",
        "effect": "deny",
    } in adopter_rules
    assert not any(rule["action"].startswith("harpia_") for rule in adopter_rules)

    reviewer_plan = plan_context_reviewer_materialization(tmp_path, "OpenCode")
    reviewer = next(
        item for item in reviewer_plan.files if item.path.name == "context-reviewer.md"
    )
    reviewer_rules = _frontmatter(reviewer.content)["permissions"]
    assert {"action": "edit", "resource": "*", "effect": "deny"} in reviewer_rules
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
    assert any("path" in item.lower() for item in adopter_plan.degradations)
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
        "load_global_config",
        lambda: SimpleNamespace(harness=SimpleNamespace(name=harness)),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    (project / ".harpia/project.yml").write_text(
        "schema_version: 1\nproject:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    plan = ApprovedStackPlan(
        frontend_rendering_mode="hybrid", frontend_technology="react"
    )
    result = implement_stack(ImplementStackRequest(project, plan))

    assert "frontend-developer" in result.agent_ids
    assert "design-reviewer" in result.agent_ids
    assert "backend-developer" not in result.agent_ids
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
        "schema_version: 1\nproject:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: []\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    before = config.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.implement_stack")

    def unavailable():
        raise ValueError("global config unavailable")

    monkeypatch.setattr(module, "load_global_config", unavailable, raising=False)
    with pytest.raises(ValueError, match="global config unavailable"):
        implement_stack(
            ImplementStackRequest(project, ApprovedStackPlan(backend_language="python"))
        )

    assert config.read_bytes() == before
    assert not (project / ".opencode").exists()
    assert not (project / ".codex").exists()
    assert not (project / ".claude").exists()


def test_implement_stack_is_idempotent_and_preserves_existing_agent_file(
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
        "load_global_config",
        lambda: SimpleNamespace(harness=SimpleNamespace(name="OpenCode")),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    (project / ".harpia/project.yml").write_text(
        "schema_version: 1\nproject:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: []\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    custom = project / ".opencode/agents/reviewer.md"
    custom.parent.mkdir(parents=True)
    custom.write_text("user content", encoding="utf-8")
    request = ImplementStackRequest(
        project, ApprovedStackPlan(frontend_rendering_mode="client-rendered")
    )
    first = implement_stack(request)
    second = implement_stack(request)
    assert custom.read_text(encoding="utf-8") == "user content"
    assert custom in first.preserved_files
    assert custom in second.preserved_files
    assert second.created_files == ()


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
        "load_global_config",
        lambda: SimpleNamespace(harness=SimpleNamespace(name="OpenCode")),
    )
    project = tmp_path / "project"
    (project / ".harpia").mkdir(parents=True)
    config = project / ".harpia/project.yml"
    config.write_text(
        "schema_version: 1\nproject:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: []\n"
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
        project, ApprovedStackPlan(frontend_rendering_mode="client-rendered")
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
    from harpia.skills import ApprovedStackPlan

    base = {"reviewer", "reviewer-2", "security-reviewer", "context-reviewer"}
    backend = set(select_stack_agents(ApprovedStackPlan(backend_language="python")))
    assert "backend-developer" in backend
    assert "frontend-developer" not in backend
    assert "design-reviewer" not in backend
    assert "database-specialist" not in backend
    frontend = set(
        select_stack_agents(
            ApprovedStackPlan(frontend_rendering_mode="client-rendered")
        )
    )
    assert base <= frontend
    assert "frontend-developer" in frontend and "design-reviewer" in frontend
    assert "backend-developer" not in frontend
    combined = set(
        select_stack_agents(
            ApprovedStackPlan(
                backend_language="python",
                frontend_rendering_mode="client-rendered",
                primary_database_model="relational_sql",
                primary_database="postgresql",
            )
        )
    )
    assert {
        "backend-developer",
        "frontend-developer",
        "design-reviewer",
        "database-specialist",
        "database-reviewer",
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
        rule
        for rule in backend_frontmatter["permissions"]
        if rule["action"] == "shell"
    ]
    backend_edit_rules = [
        rule
        for rule in backend_frontmatter["permissions"]
        if rule["action"] == "edit"
    ]
    backend_plan = plans["backend-developer"].permissions
    assert backend_plan.permission_for("shell") == "allow"
    assert backend_plan.permission_for("filesystem.write") == "allow"
    assert backend_plan.write_paths == (".",)
    assert backend_plan.can_write("src/harpia/example.py")
    assert backend_shell_rules[0] == {
        "action": "shell", "resource": "*", "effect": "allow"
    }
    assert {"action": "edit", "resource": "*", "effect": "allow"} in backend_edit_rules
    assert backend_edit_rules[-1] == {
        "action": "edit", "resource": "*", "effect": "allow"
    }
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
    assert architect_shell_rules[0] == {
        "action": "shell", "resource": "*", "effect": "deny"
    }
    assert {
        "action": "shell", "resource": "git status*", "effect": "allow"
    } in architect_shell_rules
    assert {
        "action": "shell", "resource": "git diff*", "effect": "allow"
    } in architect_shell_rules
    architect_plan = plans["architect"].permissions
    assert architect_plan.permission_for("git.inspection") == "allow"
    assert architect_plan.permission_for("coordinate") == "allow"
    for operation in (
        "git.local_mutations",
        "git.remote_writes",
        "git.destructive",
        "git.worktree",
    ):
        assert architect_plan.permission_for(operation) == "deny"
        assert f"- `{operation}`: deny" in architect_file.content

    for resource in ("git add*", "git push*", "git reset --hard*", "git worktree*"):
        assert {
            "action": "shell", "resource": resource, "effect": "deny"
        } in architect_shell_rules
        assert {
            "action": "shell", "resource": resource, "effect": "allow"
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
        assert {
            "action": "shell", "resource": resource, "effect": "deny"
        } in shell_rules
        assert {
            "action": "shell", "resource": resource, "effect": "allow"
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
