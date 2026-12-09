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
    assert config.schema_version == 2
    assert config.identity.family_name == "harpia"
    assert config.identity.instance_role == "master"
    assert config.identity.derived_from_instance_id is None
    assert config.identity.family_id.startswith("fam_")
    assert config.identity.instance_id.startswith("inst_")
    assert not hasattr(config.project, "invocation_address")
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


def _invoke_dev_setup(
    target: Path, managed: Path, monkeypatch: pytest.MonkeyPatch
) -> object:
    import importlib

    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.setattr(module, "managed_installation_path", lambda: managed)
    monkeypatch.chdir(target)
    return CliRunner().invoke(app, ["dev", "setup"])


def _v2_document(
    *,
    family_id: str = "fam_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    instance_id: str = "inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    description: str = "keep me",
) -> str:
    return (
        "schema_version: 2\n"
        "identity:\n"
        f"  family_id: {family_id}\n"
        "  family_name: harpia\n"
        f"  instance_id: {instance_id}\n"
        "  instance_role: master\n"
        "  derived_from_instance_id: null\n"
        "project:\n"
        "  name: harpia\n"
        f"  description: {description}\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        "harnesses: []\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n"
    )


def test_dev_setup_preserves_existing_v2_identity_exactly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(_v2_document(), encoding="utf-8")

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.family_id == "fam_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    assert config.identity.instance_id == "inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    assert config.identity.family_name == "harpia"
    assert config.identity.instance_role == "master"
    assert config.identity.derived_from_instance_id is None
    assert config.project.description == "keep me"


def test_dev_setup_rerun_preserves_generated_identity_and_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()

    first = _invoke_dev_setup(target, managed, monkeypatch)
    assert first.exit_code == 0, first.stdout  # type: ignore[attr-defined]
    config_path = target / ".harpia/project.yml"
    first_bytes = config_path.read_bytes()
    first_config = load_project_config(config_path)

    second = _invoke_dev_setup(target, managed, monkeypatch)

    assert second.exit_code == 0, second.stdout  # type: ignore[attr-defined]
    assert config_path.read_bytes() == first_bytes
    assert load_project_config(config_path).identity == first_config.identity


def test_dev_setup_replaces_recognized_v1_with_fresh_v2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(
        "schema_version: 1\n"
        "project:\n"
        "  name: harpia\n"
        "  description: legacy description\n"
        f"  invocation_address: {target.resolve()}\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        "harnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.schema_version == 2
    assert config.identity.family_name == "harpia"
    assert config.identity.instance_role == "master"
    assert config.identity.derived_from_instance_id is None
    assert config.identity.family_id.startswith("fam_")
    assert config.identity.instance_id.startswith("inst_")
    assert config.project.description == ""


@pytest.mark.parametrize(
    "content",
    [
        "schema_version: [unclosed\n",
        "- just\n- a\n- list\n",
        "schema_version: 99\nproject:\n  name: harpia\n",
        "project:\n  name: harpia\n",
    ],
)
def test_dev_setup_rejects_unusable_existing_metadata_without_overwriting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(content, encoding="utf-8")
    before = config_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before
    assert not config_path.is_symlink()


@pytest.mark.parametrize(
    "content",
    [
        # Only integer 1 triggers replacement; 1.0 must fail closed.
        "schema_version: 1.0\nproject:\n  name: harpia\n",
        # Paired with the loader: non-integer 2 forms never load or preserve.
        "schema_version: 2.0\nproject:\n  name: harpia\n",
        "schema_version: true\nproject:\n  name: harpia\n",
        'schema_version: "2"\nproject:\n  name: harpia\n',
    ],
)
def test_dev_setup_rejects_non_int_schema_version_without_overwriting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(content, encoding="utf-8")
    before = config_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before


def test_dev_setup_rejects_symlinked_project_yml_without_writing_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    outside = tmp_path / "outside-project.yml"
    outside.write_text(
        "schema_version: 1\n"
        "project:\n"
        "  name: harpia\n"
        f"  invocation_address: {target.resolve()}\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        "harnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n",
        encoding="utf-8",
    )
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.symlink_to(outside)
    before = outside.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.is_symlink()
    assert outside.read_bytes() == before
