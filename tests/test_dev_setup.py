from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.config.project_config import load_project_config
from harpia.config.project_registry import load_registry

GLOBAL_CONFIG = SimpleNamespace(
    harness=SimpleNamespace(name="OpenCode", model_preferences=[])
)


def _checkout(root: Path) -> Path:
    root.mkdir()
    (root / ".git").mkdir()
    (root / "pyproject.toml").write_text(
        'name = "harpia-framework"\n', encoding="utf-8"
    )
    (root / "src" / "harpia").mkdir(parents=True)
    (root / "libraries" / "agents").mkdir(parents=True)
    (root / "libraries" / "skills").mkdir(parents=True)
    (root / "libraries/agents/registry.yml").write_text(
        "schema_version: 1\n", encoding="utf-8"
    )
    (root / "libraries/skills/registry.yml").write_text(
        "schema_version: 1\n", encoding="utf-8"
    )
    return root


def test_dev_setup_rejects_non_harpia_checkout_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "not-harpia"
    target.mkdir()
    monkeypatch.chdir(target)

    result = CliRunner().invoke(app, ["dev", "setup"], catch_exceptions=False)

    assert result.exit_code != 0
    assert not (target / ".harpia").exists()


def test_dev_setup_creates_curated_metadata_and_native_profile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    monkeypatch.chdir(target)
    import importlib

    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.setattr(module, "managed_installation_path", lambda: managed)

    result = CliRunner().invoke(app, ["dev", "setup"])

    assert result.exit_code == 0, result.stdout
    config = load_project_config(target / ".harpia/project.yml")
    assert config.project.name == "harpia"
    assert config.project.invocation_address == str(target.resolve())
    assert config.harnesses == ["OpenCode"]
    assert config.policy is not None
    assert {item.agent_id for item in config.agent_inventory} == {
        "architect", "concept-tester", "backend-developer",
        "reviewer", "reviewer-2", "context-reviewer",
        "qa-engineer", "security-reviewer", "mcp-specialist",
        "database-reviewer", "design-reviewer",
    }
    assert (target / ".opencode/agents/architect.md").is_file()
    assert "mode: primary" in (target / ".opencode/agents/architect.md").read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/concept-tester.md"
    ).read_text()
    for gate_id in (
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    ):
        assert "mode: subagent" in (
            target / f".opencode/agents/{gate_id}.md"
        ).read_text()
    assert not (target / ".opencode/agents/planner.md").exists()
    assert not (target / ".harpia/context/current_state.md").exists()
    registry = load_registry(managed / "runtime/projects.yml")
    assert len(registry.projects) == 1
    assert registry.projects[0].policy == config.policy
    assert config.policy.git.worktree == "approve"
    assert "adopter" not in config.agent_inventory
    assert "planner" not in config.agent_inventory


def test_dev_setup_architect_permission_restrictions_survive_broad_scopes() -> None:
    from harpia.config.project_config import ProjectPolicy
    from harpia.permissions import PermissionBoundary, build_effective_permission_plan

    plan = build_effective_permission_plan(
        "architect",
        project_policy=ProjectPolicy.free_with_git_restrictions(),
        invocation_scope=PermissionBoundary(
            capabilities={"filesystem.read", "git", "coordinate"},
            read_paths=(".",),
        ),
    )
    assert plan.permission_for("git.inspection") == "allow"
    assert plan.can_execute("coordinate")
    expected = {
        "git.local_mutations": "allow",
        "git.remote_writes": "deny",
        "git.destructive": "deny",
        "git.worktree": "requires_confirmation",
    }
    for operation, state in expected.items():
        assert plan.permission_for(operation) == state
        if state == "deny":
            assert not plan.can_execute(operation, confirmed=True)
        elif state == "requires_confirmation":
            assert not plan.can_execute(operation)
            assert plan.can_execute(operation, confirmed=True)
        else:
            assert plan.can_execute(operation)


def test_dev_setup_missing_core_does_not_create_local_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    monkeypatch.chdir(target)
    import importlib

    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.setattr(
        module, "managed_installation_path", lambda: tmp_path / "missing"
    )

    result = CliRunner().invoke(app, ["dev", "setup"])

    assert result.exit_code != 0
    assert not (target / ".harpia/project.yml").exists()


def test_dev_setup_generated_policy_permits_architect_delegation_and_secrets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    monkeypatch.chdir(target)
    import importlib

    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.setattr(module, "managed_installation_path", lambda: managed)

    result = CliRunner().invoke(app, ["dev", "setup"])

    assert result.exit_code == 0, result.stdout
    config = load_project_config(target / ".harpia/project.yml")
    assert config.policy is not None
    assert config.policy.subagent_spawning == "allow"
    assert config.policy.secrets == "allow"
    from harpia.permissions import build_effective_permission_plan

    plan = build_effective_permission_plan("architect", project_policy=config.policy)
    assert plan.permission_for("subagent.spawn") == "allow"
    assert plan.permission_for("secrets") == "allow"
