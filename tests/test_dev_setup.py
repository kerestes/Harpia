from __future__ import annotations

import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.config.coordination_index import (
    CoordinationFamily,
    CoordinationIndex,
    CoordinationInstance,
    load_coordination_index,
)
from harpia.config.project_config import load_project_config

GLOBAL_CONFIG = SimpleNamespace(
    harness=SimpleNamespace(name="OpenCode", model_preferences=[])
)

CREATED_AT = "2026-01-01T12:00:00Z"
CREATED_AT_2 = "2026-01-02T12:00:00Z"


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


def _index_path_for(target: Path) -> Path:
    return target.parent / "coordination-index.yml"


def _seed_index(index_path: Path, families: list[CoordinationFamily]) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index = CoordinationIndex(schema_version=2, families=families)
    index_path.write_text(
        yaml.safe_dump(index.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )


def test_dev_setup_rejects_non_harpia_checkout_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "not-harpia"
    target.mkdir()
    import importlib

    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: _index_path_for(target)
    )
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

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code == 0, result.stdout
    config = load_project_config(target / ".harpia/project.yml")
    assert config.project.name == "harpia"
    assert config.schema_version == 2
    assert config.identity.family_name == "harpia"
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert config.identity.family_id.startswith("fam_")
    assert config.identity.instance_id.startswith("inst_")
    assert not hasattr(config.project, "invocation_address")
    assert config.harnesses == ["OpenCode"]
    assert config.policy is not None
    assert {item.agent_id for item in config.agent_inventory} == {
        "architect", "feasibility-tester", "solution-explorer", "screen-explorer",
        "backend-developer",
        "reviewer", "reviewer-2", "context-reviewer",
        "http-api-reviewer", "mcp-protocol-reviewer", "dba-reviewer",
        "screen-design-reviewer", "system-design-reviewer",
        "qa-regression-reviewer", "auth-and-secrets-reviewer", "cli-reviewer",
        "performance-reviewer", "concurrency-reviewer",
        "observability-reviewer", "filesystem-reviewer", "security-reviewer",
    }
    assert (target / ".opencode/agents/architect.md").is_file()
    assert "mode: primary" in (target / ".opencode/agents/architect.md").read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/feasibility-tester.md"
    ).read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/solution-explorer.md"
    ).read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/screen-explorer.md"
    ).read_text()
    for gate_id in (
        "http-api-reviewer", "mcp-protocol-reviewer", "dba-reviewer",
        "screen-design-reviewer", "system-design-reviewer",
        "qa-regression-reviewer", "auth-and-secrets-reviewer", "cli-reviewer",
        "performance-reviewer", "concurrency-reviewer",
        "observability-reviewer", "filesystem-reviewer", "security-reviewer",
    ):
        assert "mode: subagent" in (
            target / f".opencode/agents/{gate_id}.md"
        ).read_text()
    assert not (target / ".opencode/agents/planner.md").exists()
    assert not (target / ".harpia/context/current_state.md").exists()
    assert "Registered" in result.stdout  # type: ignore[attr-defined]
    loaded = load_coordination_index(_index_path_for(target))
    assert loaded.state == "ok"
    assert len(loaded.index.families) == 1
    family = loaded.index.families[0]
    assert family.family_id == config.identity.family_id
    assert family.family_name == "harpia"
    assert not hasattr(family, "master_instance_id")
    assert family.instances[0].locator == str(target.resolve())
    assert family.instances[0].derived_from_instance_id is None
    assert family.instances[0].created_at == config.identity.created_at
    assert config.policy is not None and config.policy.git.worktree == "approve"
    assert not (managed / "runtime/projects.yml").exists()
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


def test_dev_setup_missing_managed_core_still_succeeds_without_legacy_registry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    missing_managed = tmp_path / "missing"

    result = _invoke_dev_setup(target, missing_managed, monkeypatch)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    loaded = load_coordination_index(_index_path_for(target))
    assert loaded.state == "ok"
    assert not missing_managed.exists()


def test_dev_setup_generated_policy_permits_architect_delegation_and_secrets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()

    result = _invoke_dev_setup(target, managed, monkeypatch)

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
    target: Path,
    managed: Path,
    monkeypatch: pytest.MonkeyPatch,
    index_path: Path | None = None,
) -> object:
    import importlib

    # ``managed`` is retained as an isolated root that must stay untouched by
    # the legacy registry; the coordination index is the live seam now.
    _ = managed
    resolved_index = index_path or _index_path_for(target)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: resolved_index
    )
    monkeypatch.chdir(target)
    return CliRunner().invoke(app, ["dev", "setup"])


def _v2_document(
    *,
    family_id: str = "fam_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    instance_id: str = "inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    description: str = "keep me",
    created_at: str = CREATED_AT,
    derived: str = "null",
) -> str:
    return (
        "schema_version: 2\n"
        "identity:\n"
        f"  family_id: {family_id}\n"
        "  family_name: harpia\n"
        f"  instance_id: {instance_id}\n"
        f'  created_at: "{created_at}"\n'
        f"  derived_from_instance_id: {derived}\n"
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
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert config.identity.created_at == CREATED_AT
    assert config.project.description == "keep me"
    loaded = load_coordination_index(_index_path_for(target))
    assert loaded.state == "ok"
    assert loaded.index.families[0].family_id == config.identity.family_id
    assert not hasattr(loaded.index.families[0], "master_instance_id")
    assert loaded.index.families[0].instances[0].instance_id == (
        config.identity.instance_id
    )
    assert not (managed / "runtime/projects.yml").exists()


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
    loaded = load_coordination_index(_index_path_for(target))
    assert loaded.state == "ok"
    assert len(loaded.index.families) == 1
    assert len(loaded.index.families[0].instances) == 1
    assert loaded.index.families[0].instances[0].instance_id == (
        first_config.identity.instance_id
    )


def test_dev_setup_rejects_schema_v1_without_overwriting(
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
    before = config_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert "invalid" in result.output.lower()  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before
    assert not (target / ".opencode/agents/architect.md").exists()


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
        # Non-integer schema versions never load under the current model.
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


def _legacy_v1_document(target: Path) -> str:
    return (
        "schema_version: 1\n"
        "project:\n"
        "  name: harpia\n"
        "  description: legacy description\n"
        f"  invocation_address: {target.resolve()}\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        "harnesses: [OpenCode]\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n"
    )


def test_dev_setup_second_checkout_registers_derived_instance(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    first_checkout = _checkout(tmp_path / "first")
    second_checkout = _checkout(tmp_path / "second")

    first = _invoke_dev_setup(first_checkout, managed, monkeypatch, index_path)
    assert first.exit_code == 0, first.stdout  # type: ignore[attr-defined]
    first_config = load_project_config(first_checkout / ".harpia/project.yml")

    second = _invoke_dev_setup(second_checkout, managed, monkeypatch, index_path)
    assert second.exit_code == 0, second.stdout  # type: ignore[attr-defined]
    second_config = load_project_config(second_checkout / ".harpia/project.yml")

    assert second_config.project.name == "harpia"
    assert second_config.identity.family_name == "harpia"
    assert second_config.identity.family_id == first_config.identity.family_id
    assert second_config.identity.instance_id != first_config.identity.instance_id
    assert not hasattr(second_config.identity, "instance_role")
    assert (
        second_config.identity.derived_from_instance_id
        == first_config.identity.instance_id
    )
    loaded = load_coordination_index(index_path)
    assert loaded.state == "ok"
    assert len(loaded.index.families) == 1
    family = loaded.index.families[0]
    assert not hasattr(family, "master_instance_id")
    assert {entry.instance_id for entry in family.instances} == {
        first_config.identity.instance_id,
        second_config.identity.instance_id,
    }
    second_entry = next(
        entry
        for entry in family.instances
        if entry.instance_id == second_config.identity.instance_id
    )
    assert (
        second_entry.derived_from_instance_id
        == first_config.identity.instance_id
    )
    assert not (managed / "runtime/projects.yml").exists()


def test_dev_setup_schema_v1_fails_closed_even_when_family_known(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    first_checkout = _checkout(tmp_path / "first")
    second_checkout = _checkout(tmp_path / "second")
    first = _invoke_dev_setup(first_checkout, managed, monkeypatch, index_path)
    assert first.exit_code == 0, first.stdout  # type: ignore[attr-defined]
    before_index = index_path.read_bytes()

    config_path = second_checkout / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(_legacy_v1_document(second_checkout), encoding="utf-8")
    before_config = config_path.read_bytes()

    second = _invoke_dev_setup(second_checkout, managed, monkeypatch, index_path)

    assert second.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before_config
    assert index_path.read_bytes() == before_index
    assert not (second_checkout / ".opencode/agents/architect.md").exists()


def test_dev_setup_multiple_harpia_families_fails_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "a").resolve()),
                    )
                ],
            ),
            CoordinationFamily(
                family_id="fam_" + "b" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "b" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "b").resolve()),
                    )
                ],
            ),
        ],
    )
    before = index_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert "multiple" in result.output.lower()  # type: ignore[attr-defined]
    assert "2" in result.output  # type: ignore[attr-defined]
    assert "nothing was written" in result.output.lower()  # type: ignore[attr-defined]
    assert "rerun" in result.output.lower()  # type: ignore[attr-defined]
    assert not (target / ".harpia/project.yml").exists()
    assert index_path.read_bytes() == before


def test_dev_setup_corrupt_index_proceeds_locally_and_preserves_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    index_path.write_text("schema_version: 2\nfamilies: [broken\n", encoding="utf-8")
    before = index_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert "unavailable" in result.stdout  # type: ignore[attr-defined]
    assert "index_corrupt" in result.stdout  # type: ignore[attr-defined]
    assert "could not be read" in result.stdout  # type: ignore[attr-defined]
    assert "valid" in result.stdout  # type: ignore[attr-defined]
    assert "Next step" in result.stdout  # type: ignore[attr-defined]
    assert "Registered" not in result.stdout  # type: ignore[attr-defined]
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert index_path.read_bytes() == before


def test_dev_setup_corrupt_index_preserves_existing_v2_identity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    index_path.write_text("schema_version: 99\nfamilies: []\n", encoding="utf-8")
    before = index_path.read_bytes()
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(_v2_document(), encoding="utf-8")

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.instance_id == "inst_" + "a" * 32
    assert config.identity.family_id == "fam_" + "a" * 32
    assert config.project.description == "keep me"
    assert index_path.read_bytes() == before


def _preserved_checkout(
    tmp_path: Path,
) -> tuple[Path, Path]:
    target = _checkout(tmp_path / "harpia")
    config_path = target / ".harpia/project.yml"
    config_path.parent.mkdir()
    config_path.write_text(_v2_document(), encoding="utf-8")
    return target, config_path


def test_dev_setup_preserved_v2_family_mismatch_fails_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target, config_path = _preserved_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "b" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(target.resolve()),
                    )
                ],
            )
        ],
    )
    before_config = config_path.read_bytes()
    before_index = index_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before_config
    assert not (target / ".opencode/agents/architect.md").exists()
    assert index_path.read_bytes() == before_index


def test_dev_setup_preserved_root_joins_family_with_existing_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target, config_path = _preserved_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "b" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "other").resolve()),
                    )
                ],
            )
        ],
    )

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.instance_id == "inst_" + "a" * 32
    assert config.identity.derived_from_instance_id is None
    loaded = load_coordination_index(index_path)
    assert loaded.state == "ok"
    family = loaded.index.families[0]
    assert not hasattr(family, "master_instance_id")
    assert {entry.instance_id for entry in family.instances} == {
        "inst_" + "a" * 32,
        "inst_" + "b" * 32,
    }


def test_dev_setup_preserved_edge_divergence_heals_and_surfaces_diagnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target, config_path = _preserved_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id="inst_" + "b" * 32,
                        locator=str(target.resolve()),
                    )
                ],
            )
        ],
    )

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert "edge_updated" in result.stdout  # type: ignore[attr-defined]
    assert "Coordination healing" in result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.instance_id == "inst_" + "a" * 32
    assert config.identity.derived_from_instance_id is None
    loaded = load_coordination_index(index_path)
    assert loaded.state == "ok"
    entry = loaded.index.families[0].instances[0]
    assert entry.derived_from_instance_id is None
    assert entry.locator == str(target.resolve())


def test_dev_setup_combined_locator_and_edge_healing_surfaces_both_signals(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target, config_path = _preserved_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    elsewhere = tmp_path / "elsewhere"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id="inst_" + "b" * 32,
                        locator=str(elsewhere.resolve()),
                    )
                ],
            )
        ],
    )

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    # Both heal signals are presented, with the parent before->after.
    assert "locator_healed" in result.stdout  # type: ignore[attr-defined]
    assert "edge_updated" in result.stdout  # type: ignore[attr-defined]
    assert "previous location" in result.stdout  # type: ignore[attr-defined]
    assert "different parent instance" in result.stdout  # type: ignore[attr-defined]
    assert ("inst_" + "b" * 32 + " -> none") in result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.instance_id == "inst_" + "a" * 32
    assert config.identity.derived_from_instance_id is None
    loaded = load_coordination_index(index_path)
    assert loaded.state == "ok"
    entry = loaded.index.families[0].instances[0]
    assert entry.locator == str(target.resolve())
    assert entry.derived_from_instance_id is None


def test_dev_setup_preserved_v2_duplicate_copy_fails_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    original = _checkout(tmp_path / "original")

    first = _invoke_dev_setup(original, managed, monkeypatch, index_path)
    assert first.exit_code == 0, first.stdout  # type: ignore[attr-defined]

    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    config_path = copy_root / ".harpia/project.yml"
    before_config = config_path.read_bytes()
    before_index = index_path.read_bytes()
    architect = copy_root / ".opencode/agents/architect.md"
    before_architect = architect.read_bytes() if architect.exists() else None

    result = _invoke_dev_setup(copy_root, managed, monkeypatch, index_path)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    assert config_path.read_bytes() == before_config
    if before_architect is not None:
        assert architect.read_bytes() == before_architect
    assert index_path.read_bytes() == before_index


def test_dev_setup_empty_family_fails_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[],
            )
        ],
    )
    before = index_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code != 0  # type: ignore[attr-defined]
    output = result.output.lower()  # type: ignore[attr-defined]
    assert "no known instance" in output
    assert "nothing was written" in output
    assert "1" in result.output  # type: ignore[attr-defined]
    assert "rerun" in output
    assert not (target / ".harpia/project.yml").exists()
    assert not (target / ".opencode/agents/architect.md").exists()
    assert index_path.read_bytes() == before


def test_dev_setup_subdir_locator_inside_current_root_heals(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target, config_path = _preserved_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    subdir = target / "sub" / "deep"
    subdir.mkdir(parents=True)
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(subdir.resolve()),
                    )
                ],
            )
        ],
    )

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert "locator_healed" in result.stdout  # type: ignore[attr-defined]
    assert "Coordination healing" in result.stdout  # type: ignore[attr-defined]
    config = load_project_config(config_path)
    assert config.identity.instance_id == "inst_" + "a" * 32
    assert config.identity.family_id == "fam_" + "a" * 32
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert config.identity.created_at == CREATED_AT
    assert config.project.description == "keep me"
    loaded = load_coordination_index(index_path)
    assert loaded.state == "ok"
    assert loaded.index.families[0].instances[0].locator == str(target.resolve())


def test_dev_setup_leaves_pre_seeded_legacy_registry_byte_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    legacy = managed / "runtime" / "projects.yml"
    legacy.parent.mkdir(parents=True)
    seeded = b"projects:\n  - name: legacy-seed\n    address: /somewhere/legacy\n"
    legacy.write_bytes(seeded)

    result = _invoke_dev_setup(target, managed, monkeypatch)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert legacy.read_bytes() == seeded


def test_dev_setup_derives_from_newest_known_instance(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    smallest = "inst_" + "1" * 32
    larger = "inst_" + "9" * 32
    _seed_index(
        index_path,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id=larger,
                        created_at=CREATED_AT_2,
                        derived_from_instance_id=smallest,
                        locator=str((tmp_path / "larger").resolve()),
                    ),
                    CoordinationInstance(
                        instance_id=smallest,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "smaller").resolve()),
                    ),
                ],
            )
        ],
    )

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.family_id == "fam_" + "a" * 32
    assert not hasattr(config.identity, "instance_role")
    # Parent is the newest known instance (largest created_at), not the
    # smallest instance_id.
    assert config.identity.derived_from_instance_id == larger
    assert config.identity.instance_id not in {smallest, larger}


def test_dev_setup_write_failure_reports_pending_without_rollback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    index_path.write_text("schema_version: 2\nfamilies: []\n", encoding="utf-8")
    original_replace = Path.replace

    def failing_replace(self: Path, target_path: Path) -> Path:
        if self.parent == index_path.parent and self.name.startswith("."):
            raise OSError("injected coordination replace failure")
        return original_replace(self, target_path)

    monkeypatch.setattr(Path, "replace", failing_replace)

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert "pending" in result.stdout  # type: ignore[attr-defined]
    assert "index_write_failed" in result.stdout  # type: ignore[attr-defined]
    assert "could not be written" in result.stdout  # type: ignore[attr-defined]
    assert "valid" in result.stdout  # type: ignore[attr-defined]
    assert "Next step" in result.stdout  # type: ignore[attr-defined]
    assert "Registered" not in result.stdout  # type: ignore[attr-defined]
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert (target / ".opencode/agents/architect.md").is_file()
    assert index_path.read_text(encoding="utf-8") == (
        "schema_version: 2\nfamilies: []\n"
    )


def test_dev_setup_unsupported_schema_reports_unavailable_and_preserves_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "coordination-index.yml"
    index_path.write_text("schema_version: 3\nfamilies: []\n", encoding="utf-8")
    before = index_path.read_bytes()

    result = _invoke_dev_setup(target, managed, monkeypatch, index_path)

    assert result.exit_code == 0, result.stdout  # type: ignore[attr-defined]
    assert "unavailable" in result.stdout  # type: ignore[attr-defined]
    assert "unsupported_schema_version" in result.stdout  # type: ignore[attr-defined]
    assert "unsupported schema version" in result.stdout  # type: ignore[attr-defined]
    assert index_path.read_bytes() == before
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
def _frontmatter(content: str) -> dict:
    import yaml

    return yaml.safe_load(content.split("---", 2)[1])


def _global_config(preferences):  # type: ignore[no-untyped-def]
    return SimpleNamespace(
        harness=SimpleNamespace(name="OpenCode", model_preferences=list(preferences))
    )


@pytest.mark.parametrize(
    ("preferences", "expected"),
    [
        (("synthetic-a", "synthetic-b"), ("synthetic-a", "synthetic-b")),
        (("synthetic-a", "synthetic-b", "synthetic-c"), ("synthetic-a", "synthetic-b")),
        (("synthetic-a",), ("synthetic-a", "synthetic-a")),
        ((), (None, None)),
    ],
)
def test_dev_setup_emits_reviewer_models_from_global_preferences(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    preferences: tuple[str, ...],
    expected: tuple[str | None, str | None],
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    monkeypatch.chdir(target)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "load_global_config", lambda *_: _global_config(preferences)
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )

    result = CliRunner().invoke(app, ["dev", "setup"])

    assert result.exit_code == 0, result.stdout
    agents = target / ".opencode/agents"
    reviewer = _frontmatter((agents / "reviewer.md").read_text(encoding="utf-8"))
    reviewer_2 = _frontmatter((agents / "reviewer-2.md").read_text(encoding="utf-8"))
    assert reviewer.get("model") == expected[0]
    assert reviewer_2.get("model") == expected[1]
    assert "model" not in _frontmatter((agents / "architect.md").read_text())


class _DevSetupInteraction:
    def __init__(self, confirm: bool) -> None:
        self.confirm = confirm
        self.calls: list[tuple[str, tuple[Path, ...]]] = []

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        self.calls.append((kind, paths))
        return self.confirm

    def inform(self, message: str) -> None:
        del message


def test_dev_setup_preserves_model_less_reviewers_until_confirmation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import DevSetupRequest
    from harpia.engine.use_cases.dev_setup import DeveloperSetupError

    target = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )

    def run(preferences, confirm: bool):  # type: ignore[no-untyped-def]
        monkeypatch.setattr(
            module, "load_global_config", lambda *_: _global_config(preferences)
        )
        interaction = _DevSetupInteraction(confirm)
        module.dev_setup(
            DevSetupRequest(target, interaction=interaction)  # type: ignore[arg-type]
        )
        return interaction

    run((), False)
    reviewer_path = target / ".opencode/agents/reviewer.md"
    reviewer_2_path = target / ".opencode/agents/reviewer-2.md"
    before = reviewer_path.read_bytes()
    before_2 = reviewer_2_path.read_bytes()
    assert "model" not in _frontmatter(before.decode())

    declined = _DevSetupInteraction(False)
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_: _global_config(("synthetic-a", "synthetic-b")),
    )
    with pytest.raises(DeveloperSetupError):
        module.dev_setup(DevSetupRequest(target, interaction=declined))  # type: ignore[arg-type]
    assert declined.calls
    assert reviewer_path.read_bytes() == before
    assert reviewer_2_path.read_bytes() == before_2

    confirmed = _DevSetupInteraction(True)
    module.dev_setup(DevSetupRequest(target, interaction=confirmed))  # type: ignore[arg-type]
    assert confirmed.calls
    assert _frontmatter(reviewer_path.read_text())["model"] == "synthetic-a"
    assert _frontmatter(reviewer_2_path.read_text())["model"] == "synthetic-b"

    confirmed_bytes = reviewer_path.read_bytes()
    confirmed_bytes_2 = reviewer_2_path.read_bytes()
    repeat = _DevSetupInteraction(False)
    module.dev_setup(DevSetupRequest(target, interaction=repeat))  # type: ignore[arg-type]
    assert repeat.calls == []
    assert reviewer_path.read_bytes() == confirmed_bytes
    assert reviewer_2_path.read_bytes() == confirmed_bytes_2
