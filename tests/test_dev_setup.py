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
    decider=SimpleNamespace(provider="ollaya"),
    harness=SimpleNamespace(
        detected=["OpenCode"],
        compatible=["OpenCode"],
        registered=["OpenCode"],
        model_preferences=["synthetic-model"],
    ),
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

    result = CliRunner().invoke(
        app, ["dev", "setup"], catch_exceptions=False, input="\n" * 20
    )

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
    assert {item.generation_profile for item in config.agent_inventory} == {"developer"}
    assert {item.agent_id for item in config.agent_inventory} == {
        "architect", "vibe-coder", "feasibility-tester", "solution-explorer",
        "backend-developer",
        "reviewer", "reviewer-2", "context-reviewer",
        "system-design-reviewer", "security-reviewer",
        "mcp-protocol-reviewer", "cli-reviewer", "filesystem-reviewer",
        "qa-regression-reviewer",
    }
    assert (target / ".opencode/agents/architect.md").is_file()
    from harpia.agents.materialization import plan_inventory_agent

    backend = next(
        entry for entry in config.agent_inventory
        if entry.agent_id == "backend-developer"
    )
    rendered, plan = plan_inventory_agent(target, "OpenCode", config, backend, ())
    assert plan.permissions.can_write("src/example.py")
    assert rendered.path.read_bytes() == rendered.content.encode()
    assert (target / ".opencode/agents/vibe-coder.md").is_file()
    assert "mode: primary" in (target / ".opencode/agents/architect.md").read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/feasibility-tester.md"
    ).read_text()
    assert "mode: primary" in (
        target / ".opencode/agents/solution-explorer.md"
    ).read_text()
    for gate_id in (
        "mcp-protocol-reviewer", "system-design-reviewer", "qa-regression-reviewer",
        "cli-reviewer", "filesystem-reviewer", "security-reviewer",
    ):
        assert (
            "mode: subagent" in (target / f".opencode/agents/{gate_id}.md").read_text()
        )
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


def test_dev_setup_retry_preserves_bound_developer_profile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.bind_skills as binding
    import harpia.engine.use_cases.materialize_agent as additive
    from harpia.engine.requests import BindSkillsRequest, MaterializeAgentRequest

    root = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    managed.mkdir()
    setup = _invoke_dev_setup(root, managed, monkeypatch)
    assert setup.exit_code == 0, setup.output
    monkeypatch.setattr(binding, "load_global_config", lambda: GLOBAL_CONFIG)
    monkeypatch.setattr(additive, "load_global_config", lambda: GLOBAL_CONFIG)
    marker = root / ".harpia/project.yml"
    agent = root / ".opencode/agents/backend-developer.md"
    before_rules = yaml.safe_load(agent.read_text().split("---", 2)[1])["permissions"]

    binding.bind_skills(BindSkillsRequest(
        root, "backend-developer", ("fastmcp-development",),
    ))

    profile = next(
        entry.generation_profile
        for entry in load_project_config(marker).agent_inventory
        if entry.agent_id == "backend-developer"
    )
    assert profile == "developer"
    assert yaml.safe_load(agent.read_text().split("---", 2)[1])["permissions"] == (
        before_rules
    )
    agent_bytes, marker_bytes = agent.read_bytes(), marker.read_bytes()
    assert b"fastmcp-development" in agent_bytes
    assert additive.materialize_agent(
        MaterializeAgentRequest(root, "backend-developer")
    ).created_files == ()

    retry = _invoke_dev_setup(root, managed, monkeypatch)

    assert retry.exit_code == 0, retry.output
    assert agent.read_bytes() == agent_bytes
    assert marker.read_bytes() == marker_bytes


def test_dev_setup_retry_keeps_unbound_gate_in_same_harness_inventory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.engine.use_cases.materialize_agent as additive
    from harpia.engine.requests import MaterializeAgentRequest

    root = _checkout(tmp_path / "harpia")
    managed = tmp_path / "managed"
    setup = _invoke_dev_setup(root, managed, monkeypatch)
    assert setup.exit_code == 0, setup.output
    monkeypatch.setattr(additive, "load_global_config", lambda: GLOBAL_CONFIG)
    gate_id = "http-api-reviewer"
    additive.materialize_agent(MaterializeAgentRequest(root, gate_id))
    marker = root / ".harpia/project.yml"
    before = load_project_config(marker)
    gate_entry = next(
        item for item in before.agent_inventory if item.agent_id == gate_id
    )
    assert gate_entry.generation_profile == "standard"
    assert gate_entry.required_skill_ids
    assert not before.skill_bindings
    gate = root / ".opencode/agents" / f"{gate_id}.md"
    gate_bytes = gate.read_bytes()

    retry = _invoke_dev_setup(root, managed, monkeypatch)

    assert retry.exit_code == 0, retry.output
    assert gate.read_bytes() == gate_bytes
    assert gate_entry in load_project_config(marker).agent_inventory


@pytest.mark.parametrize("target_state", ["missing", "changed", "unchanged"])
def test_dev_setup_retry_does_not_infer_existing_generation_profile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target_state: str
) -> None:
    root = _checkout(tmp_path / "harpia")
    setup = _invoke_dev_setup(root, tmp_path / "managed", monkeypatch)
    assert setup.exit_code == 0, setup.output
    marker = root / ".harpia/project.yml"
    data = yaml.safe_load(marker.read_bytes())
    entry = next(
        item for item in data["agent_inventory"] if item["agent_id"] == "architect"
    )
    del entry["generation_profile"]
    marker.write_text(yaml.safe_dump(data, sort_keys=False))
    agent = root / ".opencode/agents/architect.md"
    if target_state == "missing":
        agent.unlink()
    elif target_state == "changed":
        agent.write_text("Local notes for the architect.\n")
    index = _index_path_for(root)

    def project_bytes() -> dict[Path, bytes]:
        return {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}

    before = project_bytes()
    index_bytes = index.read_bytes()
    retry = CliRunner().invoke(app, ["dev", "setup", "--refresh"], input="\n" * 20)

    if target_state == "unchanged":
        assert retry.exit_code == 0, retry.output
        assert project_bytes() == before
        preserved = next(
            item for item in load_project_config(marker).agent_inventory
            if item.agent_id == "architect"
        )
        assert preserved.generation_profile is None
        assert preserved.required_skill_ids == entry["required_skill_ids"]
    else:
        assert retry.exit_code == 1, retry.output
        assert "architect" in retry.output
        assert "generation_profile" in retry.output
        assert ".harpia/project.yml" in retry.output
        assert project_bytes() == before
        assert index.read_bytes() == index_bytes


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
    monkeypatch.setattr(module, "coordination_index_path", lambda: resolved_index)
    monkeypatch.chdir(target)
    return CliRunner().invoke(app, ["dev", "setup"], input="\n" * 20)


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


@pytest.mark.parametrize(
    "flags", [[], ["--repair"], ["--refresh"], ["--repair", "--refresh"]]
)
def test_check_previews_modes_without_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, flags: list[str]
) -> None:
    import importlib
    import json

    target = _checkout(tmp_path / "harpia")
    index = tmp_path / "index.yml"
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    before = sorted(str(p.relative_to(target)) for p in target.rglob("*"))
    result = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--json", *flags], input="\n" * 20
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert report["classification"] == "absent"
    assert report["identity_decision"] != "preserved"
    assert report["coordination"] == "conditional"
    assert sorted(str(p.relative_to(target)) for p in target.rglob("*")) == before
    assert not index.exists()


def test_json_without_check_is_rejected_without_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = _checkout(tmp_path / "harpia")
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--json"], input="\n" * 20)
    assert result.exit_code == 2
    assert "requires --check" in result.output
    assert not (target / ".harpia").exists()


def test_text_and_json_check_agree_without_minting_identity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)

    def no_mint(*args, **kwargs):  # type: ignore[no-untyped-def]
        raise AssertionError("preview minted an identity")

    monkeypatch.setattr(module, "create_project_identity", no_mint)
    monkeypatch.chdir(target)
    text = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--refresh"], input="\n" * 20
    )
    data = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--refresh", "--json"], input="\n" * 20
    )
    assert text.exit_code == data.exit_code == 0
    heading, *rows = text.output.splitlines()
    assert heading == "Developer setup"
    text_fields = {
        key: json.loads(value)
        for line in rows
        for key, value in [line.split(": ", 1)]
    }
    assert text_fields == json.loads(data.output)


def test_repair_preserves_identity_and_exact_original_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    original = (
        _v2_document().replace("schema_version: 2", "schema_version: 1")
        + "retired_field: kept in backup\n"
    ).encode("utf-16")
    config_path.write_bytes(original)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)

    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)

    assert result.exit_code == 0, result.output
    assert (config_path.parent / "project.yml.bak").read_bytes() == original
    assert load_project_config(config_path).identity.instance_id == "inst_" + "a" * 32
    assert "retired_field" in result.output
    repaired = config_path.read_bytes()
    retry = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert retry.exit_code == 0, retry.output
    assert config_path.read_bytes() == repaired
    assert (config_path.parent / "project.yml.bak").read_bytes() == original


@pytest.mark.parametrize("version", ["3", "true", '"2"'])
def test_repair_refuses_newer_or_unorderable_schema_without_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, version: str
) -> None:
    import importlib
    import json

    target, config_path = _preserved_checkout(tmp_path)
    original = (
        _v2_document()
        .replace("schema_version: 2", f"schema_version: {version}")
        .encode()
    )
    config_path.write_bytes(original)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    preview = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--repair", "--json"], input="\n" * 20
    )
    assert preview.exit_code == 0, preview.output
    assert json.loads(preview.output)["classification"] == "invalid"
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert config_path.read_bytes() == original
    assert not config_path.with_name("project.yml.bak").exists()
    assert not (tmp_path / "index.yml").exists()


def test_repair_rejects_graph_cycle_before_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    original = _v2_document(derived="inst_" + "b" * 32) + "retired: true\n"
    config_path.write_text(original)
    index = tmp_path / "index.yml"
    _seed_index(
        index,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(target),
                    ),
                    CoordinationInstance(
                        instance_id="inst_" + "b" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id="inst_" + "a" * 32,
                        locator=str(tmp_path / "other"),
                    ),
                ],
            )
        ],
    )
    before_index = index.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert config_path.read_text() == original
    assert index.read_bytes() == before_index
    assert not config_path.with_name("project.yml.bak").exists()


def test_check_reports_graph_refusal_without_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    target, config_path = _preserved_checkout(tmp_path)
    original = _v2_document() + "retired: true\n"
    config_path.write_text(original)
    index = tmp_path / "index.yml"
    _seed_index(
        index,
        [
            CoordinationFamily(
                family_id="fam_" + "b" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(target),
                    ),
                ],
            )
        ],
    )
    before_index = index.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--repair", "--json"], input="\n" * 20
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert report["classification"] == "repairable"
    assert report["identity_decision"] == "refused"
    assert "family" in report["diagnostic"].lower()
    assert config_path.read_text() == original
    assert index.read_bytes() == before_index
    assert not config_path.with_name("project.yml.bak").exists()


def test_refresh_discloses_and_replaces_only_changed_generated_targets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    first = CliRunner().invoke(app, ["dev", "setup"], input="\n" * 20)
    assert first.exit_code == 0, first.output
    agent = target / ".opencode/agents/architect.md"
    expected = agent.read_bytes()
    agent.write_text("changed")
    unrelated = target / ".opencode/agents/unrelated.md"
    unrelated.write_text("keep")
    preview = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--refresh", "--json"]
    )
    assert preview.exit_code == 0, preview.output
    assert str(agent) in json.loads(preview.output)["changed_targets"]
    result = CliRunner().invoke(app, ["dev", "setup", "--refresh"], input="\n" * 20)
    assert result.exit_code == 0, result.output
    assert f"Refreshing generated target: {agent}" in result.output
    assert agent.read_bytes() == expected
    assert unrelated.read_text() == "keep"


def test_doctor_reports_checkout_repairability_without_relaxing_project_loading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    from harpia.config.project_config import ProjectConfigError

    target, config_path = _preserved_checkout(tmp_path)
    config_path.write_text(_v2_document() + "retired: true\n")
    monkeypatch.chdir(target)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    result = CliRunner().invoke(
        app, ["doctor", "--directory", str(target), "--json"], input="\n" * 20
    )
    report = json.loads(result.output)
    assert report["project"]["state"] == "invalid"
    assert report["developer_setup"]["classification"] == "repairable"
    with pytest.raises(ProjectConfigError):
        load_project_config(config_path)


def test_repair_keeps_backup_if_metadata_rollback_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    import harpia.scaffolding.writer as writer

    target, config_path = _preserved_checkout(tmp_path)
    original = (_v2_document() + "retired: true\n").encode()
    config_path.write_bytes(original)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    original_write = writer._write_file

    def fail_native(transaction, path, *args, **kwargs):  # type: ignore[no-untyped-def]
        if ".opencode" in path.parts:
            raise OSError("injected native failure")
        return original_write(transaction, path, *args, **kwargs)

    def fail_restore(*args, **kwargs):  # type: ignore[no-untyped-def]
        raise OSError("injected restore failure")

    monkeypatch.setattr(writer, "_write_file", fail_native)
    monkeypatch.setattr(writer, "_restore_file", fail_restore)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    backup = config_path.with_name("project.yml.bak")
    assert backup.read_bytes() == original
    assert str(backup) in result.output
    assert not (tmp_path / "index.yml").exists()


def test_repair_does_not_overwrite_existing_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    original = _v2_document() + "retired: true\n"
    config_path.write_text(original)
    backup = config_path.with_name("project.yml.bak")
    backup.write_bytes(b"earlier backup")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert config_path.read_text() == original
    assert backup.read_bytes() == b"earlier backup"
    assert not (tmp_path / "index.yml").exists()


def test_repair_rejects_changed_metadata_snapshot_and_rolls_back_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    config_path.write_text(_v2_document() + "retired: true\n")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    write = module.write_project_files
    newer = b"concurrent change"

    def change_then_write(plan):  # type: ignore[no-untyped-def]
        config_path.write_bytes(newer)
        return write(plan)

    monkeypatch.setattr(module, "write_project_files", change_then_write)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert config_path.read_bytes() == newer
    assert not config_path.with_name("project.yml.bak").exists()
    assert not (tmp_path / "index.yml").exists()


def test_preview_rejects_nonregular_native_target_without_blocking_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import os

    target = _checkout(tmp_path / "harpia")
    native = target / ".opencode/agents/architect.md"
    native.parent.mkdir(parents=True)
    os.mkfifo(native)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    original = Path.read_bytes

    def reject_fifo_read(path):  # type: ignore[no-untyped-def]
        assert path != native, "attempted blocking FIFO read"
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", reject_fifo_read)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--check"], input="\n" * 20)
    assert result.exit_code == 1, result.exception
    assert "Developer setup failed" in result.output
    assert not (tmp_path / "index.yml").exists()


def test_repair_rejects_duplicate_with_invalid_metadata_at_indexed_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    original = _checkout(tmp_path / "original")
    copy = _checkout(tmp_path / "copy")
    raw = (_v2_document() + "retired: true\n").encode()
    for root in (original, copy):
        (root / ".harpia").mkdir()
        (root / ".harpia/project.yml").write_bytes(raw)
    index = tmp_path / "index.yml"
    _seed_index(
        index,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(original),
                    ),
                ],
            )
        ],
    )
    before_index = index.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(copy)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert "duplicate" in result.output.lower()
    assert (copy / ".harpia/project.yml").read_bytes() == raw
    assert not (copy / ".harpia/project.yml.bak").exists()
    assert index.read_bytes() == before_index


def test_repair_refuses_unverifiable_indexed_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    original = _checkout(tmp_path / "original")
    copy = _checkout(tmp_path / "copy")
    for root, content in (
        (original, b"unreadable metadata"),
        (copy, (_v2_document() + "retired: true\n").encode()),
    ):
        (root / ".harpia").mkdir()
        (root / ".harpia/project.yml").write_bytes(content)
    index = tmp_path / "index.yml"
    _seed_index(
        index,
        [
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="harpia",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator=str(original),
                    ),
                ],
            )
        ],
    )
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index)
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(copy)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 1
    assert not (copy / ".harpia/project.yml.bak").exists()


def test_preview_reports_retired_inventory_and_preserves_orphan_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    target, config_path = _preserved_checkout(tmp_path)
    config_path.write_text(
        _v2_document()
        + (
            "agent_inventory:\n"
            "  - agent_id: retired-agent\n"
            "    required_skill_ids: []\n"
        )
    )
    orphan = target / ".opencode/agents/retired-agent.md"
    orphan.parent.mkdir(parents=True)
    orphan.write_text("keep this file")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--repair", "--json"], input="\n" * 20
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert "retired-agent" in report["retired_inventory"]
    assert str(orphan) in report["possible_orphans"]
    assert orphan.read_text() == "keep this file"


def test_preview_reports_retired_skill_inventory_and_preserves_orphan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    target, config_path = _preserved_checkout(tmp_path)
    config_path.write_text(
        _v2_document()
        + (
            "agent_inventory:\n"
            "  - agent_id: backend-developer\n"
            "    required_skill_ids: [retired-skill]\n"
        )
    )
    orphan = target / ".opencode/skills/retired-skill/SKILL.md"
    orphan.parent.mkdir(parents=True)
    orphan.write_text("keep this file")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--repair", "--json"], input="\n" * 20
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert "retired-skill" in report["retired_skills"]
    assert str(orphan) in report["possible_orphans"]
    assert orphan.read_text() == "keep this file"


def test_setup_preserves_accepted_identity_fields_without_normalizing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    original = _v2_document().replace("family_name: harpia", 'family_name: " harpia "')
    config_path.write_text(original)
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup", "--repair"], input="\n" * 20)
    assert result.exit_code == 0, result.output
    before = yaml.safe_load(original)["identity"]
    after = yaml.safe_load(config_path.read_bytes())["identity"]
    assert before == after


def test_classification_compares_against_simulated_newer_implementation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target, config_path = _preserved_checkout(tmp_path)
    config_path.write_text(_v2_document() + "retired: true\n")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "_current_schema_version", lambda: 3)
    assert module.classify_checkout_metadata(target).classification == "repairable"
    config_path.write_text(
        _v2_document().replace("schema_version: 2", "schema_version: 4")
    )
    assert module.classify_checkout_metadata(target).classification == "invalid"


def test_refresh_updates_native_skill_package_reference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib
    import json

    from harpia.config.resources import resource_root

    source = resource_root()
    resources = tmp_path / "resources"
    shutil.copytree(source / "libraries", resources / "libraries")
    # This scenario exercises reference refresh, not discovery of unrelated
    # skills. Keep every agent binding and its registry relationship closure;
    # the complete-resource profile and refresh paths are covered separately.
    agents = yaml.safe_load(
        (resources / "libraries/agents/registry.yml").read_text()
    )["agents"]
    registry_path = resources / "libraries/skills/registry.yml"
    registry = yaml.safe_load(registry_path.read_text())
    entries = {entry["id"]: entry for entry in registry["skills"]}
    selected = {skill for agent in agents for skill in agent["skills"]}
    pending = list(selected)
    while pending:
        entry = entries[pending.pop()]
        related_skills = (
            *entry.get("references", ()),
            *entry.get("dependencies", ()),
            *entry.get("conflicts", ()),
        )
        for related in related_skills:
            if related not in selected:
                selected.add(related)
                pending.append(related)
    registry["skills"] = [
        entry for entry in registry["skills"] if entry["id"] in selected
    ]
    registry_path.write_text(yaml.safe_dump(registry, sort_keys=False))
    reference = resources / "libraries/skills/backend-development/references/example.md"
    reference.parent.mkdir(parents=True)
    reference.write_text("version one")
    monkeypatch.setenv("HARPIA_DATA_DIR", str(resources))
    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    first = CliRunner().invoke(app, ["dev", "setup"], input="\n" * 20)
    assert first.exit_code == 0, first.output
    native = target / ".opencode/skills/backend-development/references/example.md"
    assert native.read_text() == "version one"
    reference.write_text("version two")
    preview = CliRunner().invoke(
        app, ["dev", "setup", "--check", "--refresh", "--json"]
    )
    assert preview.exit_code == 0, preview.output
    assert str(native) in json.loads(preview.output)["changed_targets"]
    result = CliRunner().invoke(app, ["dev", "setup", "--refresh"], input="\n" * 20)
    assert result.exit_code == 0, result.output
    assert native.read_text() == "version two"


def test_refresh_refuses_new_target_not_disclosed_by_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: GLOBAL_CONFIG)
    monkeypatch.chdir(target)
    first = CliRunner().invoke(app, ["dev", "setup"], input="\n" * 20)
    assert first.exit_code == 0, first.output
    target_file = target / ".opencode/agents/architect.md"
    inspect_targets = module._changed_targets

    def remove_after_preview(*args, **kwargs):  # type: ignore[no-untyped-def]
        result = inspect_targets(*args, **kwargs)
        target_file.unlink()
        return result

    monkeypatch.setattr(module, "_changed_targets", remove_after_preview)
    result = CliRunner().invoke(app, ["dev", "setup", "--refresh"], input="\n" * 20)
    assert result.exit_code == 1
    assert "plan changed" in result.output.lower()
    assert not target_file.exists()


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
    assert second_entry.derived_from_instance_id == first_config.identity.instance_id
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
        decider=SimpleNamespace(provider="ollaya"),
        harness=SimpleNamespace(
            detected=["OpenCode"],
            compatible=["OpenCode"],
            registered=["OpenCode"],
            model_preferences=list(preferences),
        ),
    )


@pytest.mark.parametrize(
    ("preferences", "expected"),
    [
        (("synthetic-a", "synthetic-b"), ("synthetic-a", "synthetic-b")),
        (("synthetic-a", "synthetic-b", "synthetic-c"), ("synthetic-a", "synthetic-b")),
        (("synthetic-a",), ("synthetic-a", "synthetic-a")),
        ((), ("project-local", "project-local")),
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

    input_data = "project-local\n\n" if not preferences else "\n\n"
    result = CliRunner().invoke(app, ["dev", "setup"], input=input_data)

    assert result.exit_code == 0, result.stdout
    agents = target / ".opencode/agents"
    reviewer = _frontmatter((agents / "reviewer.md").read_text(encoding="utf-8"))
    reviewer_2 = _frontmatter((agents / "reviewer-2.md").read_text(encoding="utf-8"))
    assert "model" not in reviewer
    assert "model" not in reviewer_2
    assert f"reviewer: {expected[0]} " in result.output
    assert f"reviewer-2: {expected[1]} " in result.output
    assert "model" not in _frontmatter((agents / "architect.md").read_text())


class _DevSetupInteraction:
    def __init__(self, confirm: bool) -> None:
        self.confirm = confirm
        self.calls: list[tuple[str, tuple[Path, ...]]] = []

    def choose_harness(self, harnesses: tuple[str, ...]) -> str:
        return harnesses[0]

    def confirm_system_one(self, message: str) -> bool:
        del message
        return False

    def choose_agents(self, harness: str, configured_models: list[str]):
        from harpia.config.project_config import AgentModelDeclaration

        return [
            AgentModelDeclaration(agent=harness, model=model)
            for model in configured_models[:2]
        ]

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        self.calls.append((kind, paths))
        return self.confirm

    def inform(self, message: str) -> None:
        del message


def test_dev_setup_model_change_preserves_reviewers_and_custom_file_needs_consent(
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
    module.dev_setup(DevSetupRequest(target, interaction=declined))  # type: ignore[arg-type]
    assert not declined.calls
    assert reviewer_path.read_bytes() == before
    assert reviewer_2_path.read_bytes() == before_2

    reviewer_path.write_text("custom reviewer\n")
    with pytest.raises(DeveloperSetupError):
        module.dev_setup(DevSetupRequest(target, interaction=declined))  # type: ignore[arg-type]
    assert declined.calls
    assert reviewer_path.read_text() == "custom reviewer\n"
    assert reviewer_2_path.read_bytes() == before_2

    confirmed = _DevSetupInteraction(True)
    module.dev_setup(DevSetupRequest(target, interaction=confirmed))  # type: ignore[arg-type]
    assert confirmed.calls
    assert reviewer_path.read_bytes() == before
    assert reviewer_2_path.read_bytes() == before_2

    confirmed_bytes = reviewer_path.read_bytes()
    confirmed_bytes_2 = reviewer_2_path.read_bytes()
    repeat = _DevSetupInteraction(False)
    module.dev_setup(DevSetupRequest(target, interaction=repeat))  # type: ignore[arg-type]
    assert repeat.calls == []
    assert reviewer_path.read_bytes() == confirmed_bytes
    assert reviewer_2_path.read_bytes() == confirmed_bytes_2


def test_dev_setup_result_reports_reviewer_assignment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import DevSetupRequest

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "load_global_config", lambda *_: _global_config(("synthetic-a",))
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    interaction = _DevSetupInteraction(False)
    result = module.dev_setup(
        DevSetupRequest(target, interaction=interaction)  # type: ignore[arg-type]
    )
    assignment = result.reviewer_assignment
    # The assignment resolves from the persisted project model through the
    # shared resolver's single-source precedence: one model, shared.
    assert assignment is not None
    assert assignment.models == ("synthetic-a", "synthetic-a")
    assert assignment.source == "project"
    assert assignment.semantics == "shared"


def test_dev_setup_reports_none_assignment_without_models(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import DevSetupRequest

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: _global_config(()))
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    result = module.dev_setup(DevSetupRequest(target))
    assignment = result.reviewer_assignment
    assert assignment is not None
    assert assignment.models == (None, None)
    assert assignment.source == "none"
    assert assignment.semantics == "none"


def test_reviewer_assignment_output_distinguishes_configuration_from_native_files(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.dev_setup import (
        _echo_reviewer_assignment,
    )
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment

    assignment = resolve_reviewer_model_assignment(
        project_models=("synthetic-a",), installation_models=()
    )
    _echo_reviewer_assignment(assignment)
    output = capsys.readouterr().out
    assert "Configured reviewer model assignment" in output
    assert "Preserved native reviewer files may contain different models." in output


def test_dev_setup_echoes_resolved_reviewer_assignment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "load_global_config", lambda *_: _global_config(("synthetic-a",))
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="\n\n")
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    # The success report states the resolved assignment and semantics.
    assert "reviewer: synthetic-a (source: installation)" in output
    assert "reviewer-2: synthetic-a (source: installation)" in output
    assert "Semantics: shared" in output


def test_dev_setup_fresh_setup_prompts_reviewer_pair_and_summarizes_assignment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: _global_config(()))
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="model-a\n\n")
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    # Both slots are explicit and the shared-versus-ordered behavior is explained.
    assert "First reviewer model:" in output
    assert "One model is shared by both reviewers" in output
    assert "two are assigned in order" in output
    assert "Second reviewer model:" in output
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: model-a (source: project)" in output
    assert "Semantics: shared" in output


def test_dev_setup_fresh_setup_accepts_second_distinct_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: _global_config(()))
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(
        app, ["dev", "setup"], input="model-a\nmodel-b\n"
    )
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    assert "Second reviewer model:" in output
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: model-a (source: project)" in output
    assert "reviewer-2: model-b (source: project)" in output
    assert "Semantics: distinct" in output


def test_dev_setup_one_configured_model_warns_when_second_model_declined(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "load_global_config", lambda *_: _global_config(("synthetic-a",))
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="\n\n")
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    # An empty local selection uses the global preference for both reviewers.
    assert "Second reviewer model:" in output
    assert "shared by both reviewers" in output
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: synthetic-a (source: installation)" in output
    assert "Semantics: shared" in output


def test_dev_setup_one_configured_model_accepts_second_distinct_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "load_global_config", lambda *_: _global_config(("synthetic-a",))
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="synthetic-a\nmodel-b\n")
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    assert "Second reviewer model:" in output
    assert "share the single model" not in output
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: synthetic-a (source: project)" in output
    assert "reviewer-2: model-b (source: project)" in output
    assert "Semantics: distinct" in output


def test_dev_setup_two_configured_models_keep_the_suggestion_flow(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_: _global_config(("synthetic-a", "synthetic-b")),
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="\n\n")
    assert result.exit_code == 0, result.stdout
    output = result.stdout
    # Empty local choices retain the ordered global fallback.
    assert "Global suggestions" in output
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: synthetic-a (source: installation)" in output
    assert "reviewer-2: synthetic-b (source: installation)" in output
    assert "Semantics: distinct" in output


def test_dev_setup_declined_suggestion_falls_back_to_single_prompt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda *_: _global_config(("synthetic-a", "synthetic-b")),
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    result = CliRunner().invoke(app, ["dev", "setup"], input="model-c\n\n")
    assert result.exit_code == 0, result.stdout
    # One explicit local choice overrides global suggestions and is shared.
    agents = target / ".opencode/agents"
    assert "model" not in _frontmatter((agents / "reviewer.md").read_text())
    assert "model" not in _frontmatter((agents / "reviewer-2.md").read_text())
    assert "reviewer: model-c (source: project)" in result.stdout
    assert "Semantics: shared" in result.stdout


@pytest.mark.parametrize("input_data", ["", "model-a\n"])
def test_dev_setup_closed_stdin_fails_explicitly_without_hanging(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    input_data: str,
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(module, "load_global_config", lambda *_: _global_config(()))
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )
    monkeypatch.chdir(target)
    # Closed stdin at any reviewer-pair prompt (the first model or the new
    # second-model question) fails explicitly without project writes; the
    # card-003 automation contract remains pending.
    result = CliRunner().invoke(app, ["dev", "setup"], input=input_data)
    assert result.exit_code != 0
    assert not (target / ".harpia").exists()


def test_dev_setup_undecided_without_interaction_fails_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import DevSetupRequest
    from harpia.engine.use_cases.dev_setup import DeveloperSetupError, dev_setup

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.setattr(module, "load_global_config", lambda *_: _global_config(()))
    config = _global_config(())
    config.decider.provider = "undecided"
    monkeypatch.setattr(module, "load_global_config", lambda *_: config)

    with pytest.raises(
        DeveloperSetupError, match="Interactive System One configuration"
    ):
        dev_setup(DevSetupRequest(target, interaction=None))
    assert not (target / ".harpia").exists()


def test_dev_setup_check_json_multiple_harnesses_is_non_interactive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    config = _global_config(())
    config.harness.detected = ["OpenCode", "Codex"]
    config.harness.compatible = ["OpenCode", "Codex"]
    config.harness.registered = ["OpenCode", "Codex"]
    monkeypatch.setattr(module, "load_global_config", lambda *_: config)
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    monkeypatch.chdir(target)

    result = CliRunner().invoke(app, ["dev", "setup", "--check", "--json"])

    assert result.exit_code == 1
    assert "interactive harness selection" in result.output
    assert "Select the registered project harness" not in result.output
    assert not (target / ".harpia").exists()


def test_dev_setup_with_no_registered_harness_fails_before_project_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import importlib

    from harpia.engine.requests import DevSetupRequest
    from harpia.engine.use_cases.dev_setup import DeveloperSetupError, dev_setup

    target = _checkout(tmp_path / "harpia")
    module = importlib.import_module("harpia.engine.use_cases.dev_setup")
    config = _global_config(())
    config.harness.registered = []
    monkeypatch.setattr(module, "load_global_config", lambda *_: config)
    monkeypatch.setattr(
        module, "coordination_index_path", lambda: tmp_path / "index.yml"
    )
    with pytest.raises(DeveloperSetupError, match="No registered harness"):
        dev_setup(DevSetupRequest(target, interaction=None))
    assert not (target / ".harpia").exists()
