"""Harpia-prepared worktree derivation tests (synthetic, isolated)."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import yaml
from fastmcp import Client
from typer.testing import CliRunner

import harpia.adapters.mcp.server as server
import harpia.engine.use_cases.create_worktree as worktree_module
from harpia.adapters.cli.app import app
from harpia.adapters.mcp.contracts import CreateWorktreeInput
from harpia.adapters.mcp.worktree import (
    create_worktree_payload,
    to_create_worktree_request,
)
from harpia.config.project_config import ProjectPolicy, load_project_config
from harpia.config.project_origin import resolve_local_instance
from harpia.engine import dispatcher
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import CreateWorktreeRequest
from harpia.engine.use_cases.create_worktree import WorktreeError, WorktreeResult

FAMILY_ID = "fam_" + "a" * 32
SOURCE_INSTANCE_ID = "inst_" + "a" * 32
SOURCE_CREATED_AT = "2026-01-01T00:00:00Z"

DEFAULT_INVENTORY: tuple[tuple[str, list[str]], ...] = (
    ("planner", ["project-discovery"]),
    ("reviewer", ["project-governance", "review-contract"]),
    ("reviewer-2", ["project-governance", "review-contract"]),
    (
        "context-reviewer",
        ["project-governance", "context-review", "context-maintenance"],
    ),
    ("architect", ["project-governance"]),
)


def _git(path: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


@pytest.fixture
def coordination_index(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local" / "share"))
    index_path = home / ".local" / "share" / "harpia" / "coordination-index.yml"
    monkeypatch.setattr(
        worktree_module, "coordination_index_path", lambda: index_path, raising=False
    )
    return index_path


def _source_document(
    *,
    harnesses: list[str] | None = None,
    inventory: tuple[tuple[str, list[str]], ...] = DEFAULT_INVENTORY,
    agents: list[dict[str, str]] | None = None,
) -> dict[str, object]:
    return {
        "schema_version": 2,
        "identity": {
            "family_id": FAMILY_ID,
            "family_name": "demo",
            "instance_id": SOURCE_INSTANCE_ID,
            "created_at": SOURCE_CREATED_AT,
            "derived_from_instance_id": None,
        },
        "project": {"name": "demo", "description": ""},
        "stack": {"id": None, "catalog_version": None},
        "harnesses": harnesses if harnesses is not None else ["OpenCode"],
        "libraries": {"agents_version": None, "skills_version": None},
        "policy": ProjectPolicy.free_with_git_restrictions().model_dump(
            mode="json"
        ),
        "agents": agents if agents is not None else [],
        "agent_inventory": [
            {
                "agent_id": agent_id,
                "required_skill_ids": list(skills),
                "generation_profile": (
                    "onboarding" if agent_id in {"planner", "adopter"} else "standard"
                ),
            }
            for agent_id, skills in inventory
        ],
    }


def _write_instance(
    root: Path,
    *,
    harnesses: list[str] | None = None,
    inventory: tuple[tuple[str, list[str]], ...] = DEFAULT_INVENTORY,
    agents: list[dict[str, str]] | None = None,
) -> Path:
    config_path = root / ".harpia" / "project.yml"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(
        yaml.safe_dump(
            _source_document(
                harnesses=harnesses, inventory=inventory, agents=agents
            ),
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return config_path


def _plain_repository(root: Path) -> Path:
    root.mkdir(parents=True)
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "user.email", "test@example.invalid")
    (root / "README.md").write_text("temporary test repository\n", encoding="utf-8")
    _git(root, "add", "README.md")
    _git(root, "commit", "-qm", "initial")
    return root


def _source_repository(
    tmp_path: Path,
    *,
    harnesses: list[str] | None = None,
    inventory: tuple[tuple[str, list[str]], ...] = DEFAULT_INVENTORY,
    agents: list[dict[str, str]] | None = None,
    tracked_project_yml: bool = False,
    tracked_native: dict[str, str] | None = None,
) -> Path:
    root = tmp_path / "source"
    root.mkdir(parents=True)
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "user.email", "test@example.invalid")
    (root / "README.md").write_text("temporary test repository\n", encoding="utf-8")
    _git(root, "add", "README.md")
    for relative, content in (tracked_native or {}).items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        _git(root, "add", relative)
    _git(root, "commit", "-qm", "initial")
    config_path = _write_instance(
        root, harnesses=harnesses, inventory=inventory, agents=agents
    )
    if tracked_project_yml:
        _git(root, "add", ".harpia/project.yml")
        _git(root, "commit", "-qm", "track source metadata")
    assert config_path.is_file()
    return root


def _request(
    source: Path,
    target: Path,
    branch: str = "feature/prepared",
    preparation: str = "none",
) -> CreateWorktreeRequest:
    return CreateWorktreeRequest(
        source_path=source,
        branch_name=branch,
        branch_mode="new",
        target_path=target,
        # The Literal contract is exercised through the adapters; engine
        # tests pass plain strings.
        preparation=preparation,  # type: ignore[arg-type]
    )


def test_none_default_on_plain_repo_writes_no_identity(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _plain_repository(tmp_path / "source")
    target = tmp_path / "prepared-target"

    result = dispatch(
        CreateWorktreeRequest(
            source_path=source,
            branch_name="feature",
            branch_mode="new",
            target_path=target,
        )
    )

    assert isinstance(result, WorktreeResult)
    assert result.preparation == "none"
    assert result.family_id is None
    assert result.instance_id is None
    assert result.derived_from_instance_id is None
    assert result.harness is None
    assert result.coordination is None
    assert result.created_files == ()
    assert result.preserved_files == ()
    assert result.skipped_files == ()
    assert not (target / ".harpia" / "project.yml").exists()
    assert (target / "README.md").is_file()


def test_default_worktree_inherits_parent_harness_and_derives_identity(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    native = source / ".opencode" / "agents" / "custom.md"
    native.parent.mkdir(parents=True)
    native.write_text("custom parent harness\n", encoding="utf-8")
    context = source / ".harpia" / "context" / "do-not-copy.md"
    context.parent.mkdir(parents=True)
    context.write_text("not native harness state\n", encoding="utf-8")
    target = tmp_path / "automatic"

    result = dispatch(_request(source, target))

    assert result.preparation == "copy"
    assert result.family_id == FAMILY_ID
    assert result.instance_id not in {None, SOURCE_INSTANCE_ID}
    assert result.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert result.harness == "OpenCode"
    assert result.coordination == "registered"
    assert (target / ".opencode" / "agents" / "custom.md").read_bytes() == (
        b"custom parent harness\n"
    )
    assert not (target / ".harpia" / "context" / "do-not-copy.md").exists()
    assert (target / ".harpia" / "project.yml").is_file()


def test_default_worktree_keeps_git_materialized_harness_without_inspecting_parent(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path,
        tracked_native={".opencode/agents/custom.md": "tracked parent\n"},
    )
    (source / ".opencode" / "agents" / "custom.md").write_text(
        "working tree customization\n", encoding="utf-8"
    )
    target = tmp_path / "already-materialized"

    result = dispatch(_request(source, target))

    assert result.preparation == "copy"
    assert (target / ".opencode" / "agents" / "custom.md").read_bytes() == (
        b"tracked parent\n"
    )
    assert result.coordination == "registered"


@pytest.mark.parametrize(
    ("harness", "roots"),
    [
        ("OpenCode", (".opencode",)),
        ("Codex", (".codex", ".agents")),
        ("Claude Code", (".claude",)),
    ],
)
def test_default_worktree_inherits_each_supported_harness(
    tmp_path: Path,
    coordination_index: Path,
    harness: str,
    roots: tuple[str, ...],
) -> None:
    source = _source_repository(tmp_path, harnesses=[harness])
    expected: dict[str, bytes] = {}
    for index, root in enumerate(roots):
        relative = f"{root}/custom-{index}.txt"
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        content = f"{harness}-{index}-custom\n".encode()
        path.write_bytes(content)
        expected[relative] = content
    target = tmp_path / harness.replace(" ", "-").lower()

    result = dispatch(_request(source, target))

    assert result.harness == harness
    for relative, content in expected.items():
        assert (target / relative).read_bytes() == content
        assert target / relative in result.created_files


def test_default_worktree_copies_absent_codex_root_and_preserves_present_root(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path,
        harnesses=["Codex"],
        tracked_native={".agents/shared.md": "tracked destination root\n"},
    )
    codex_file = source / ".codex" / "agents" / "codex-only.md"
    codex_file.parent.mkdir(parents=True)
    codex_file.write_text("untracked codex root\n", encoding="utf-8")
    (source / ".agents" / "working-custom.md").write_text(
        "must not be inspected or copied\n", encoding="utf-8"
    )
    target = tmp_path / "codex-partial"

    result = dispatch(_request(source, target))

    assert (target / ".codex/agents/codex-only.md").read_text(
        encoding="utf-8"
    ) == "untracked codex root\n"
    assert (target / ".agents/shared.md").read_text(
        encoding="utf-8"
    ) == "tracked destination root\n"
    assert not (target / ".agents/working-custom.md").exists()
    assert target / ".agents" in result.preserved_files
    assert target / ".codex" not in result.preserved_files
    assert all(path.exists() for path in result.preserved_files)


def test_default_worktree_does_not_inherit_ancestor_project_for_nested_git_source(
    tmp_path: Path, coordination_index: Path
) -> None:
    outer = _plain_repository(tmp_path / "outer")
    _write_instance(outer)
    native = outer / ".opencode" / "agents" / "outer.md"
    native.parent.mkdir(parents=True)
    native.write_text("outer harness\n", encoding="utf-8")
    nested = _plain_repository(outer / "nested")
    target = tmp_path / "nested-target"

    result = dispatch(_request(nested, target))

    assert result.preparation == "none"
    assert result.family_id is None
    assert result.harness is None
    assert result.coordination is None
    assert not (target / ".harpia").exists()
    assert not (target / ".opencode").exists()


def test_non_harpia_source_with_native_looking_directories_stays_generic(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _plain_repository(tmp_path / "native-looking")
    for relative in (
        ".opencode/agents/fake.md",
        ".codex/agents/fake.toml",
        ".agents/skills/fake/SKILL.md",
        ".claude/agents/fake.md",
    ):
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("native-looking but not Harpia\n", encoding="utf-8")
    target = tmp_path / "generic-native-looking-target"

    result = dispatch(_request(source, target))

    assert result.preparation == "none"
    assert result.family_id is None
    assert result.harness is None
    assert result.coordination is None
    assert not (target / ".harpia").exists()
    assert not (target / ".opencode").exists()
    assert not (target / ".codex").exists()
    assert not (target / ".agents").exists()
    assert not (target / ".claude").exists()


@pytest.mark.parametrize(
    ("harnesses", "expected"),
    [
        ([], "exactly one harness"),
        (["OpenCode", "Codex"], "exactly one harness"),
        (["Unsupported"], "unsupported"),
    ],
)
def test_default_worktree_rejects_ambiguous_or_unsupported_harnesses_before_git(
    tmp_path: Path,
    coordination_index: Path,
    harnesses: list[str],
    expected: str,
) -> None:
    source = _source_repository(tmp_path, harnesses=harnesses)
    if not harnesses:
        config_path = source / ".harpia" / "project.yml"
        document = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        document["policy"] = None
        config_path.write_text(
            yaml.safe_dump(document, sort_keys=False), encoding="utf-8"
        )
    target = tmp_path / "invalid-harness"

    with pytest.raises(WorktreeError, match=expected):
        dispatch(_request(source, target))

    assert not target.exists()
    assert _git(source, "branch", "--list", "feature/prepared") == ""


def test_default_worktree_rejects_destination_project_marker_symlink_before_read(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path, tracked_project_yml=True)
    marker = source / ".harpia" / "project.yml"
    external = tmp_path / "external-project.yml"
    external.write_bytes(marker.read_bytes())
    marker.unlink()
    marker.symlink_to(external)
    _git(source, "add", "-A")
    _git(source, "commit", "-qm", "track marker symlink")
    marker.unlink()
    marker.write_bytes(external.read_bytes())
    target = tmp_path / "unsafe-marker"

    with pytest.raises(WorktreeError, match="destination project metadata"):
        dispatch(_request(source, target))

    assert target.is_dir()
    assert (target / ".harpia" / "project.yml").is_symlink()


def test_default_worktree_rejects_destination_project_marker_fifo_without_blocking(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path, tracked_project_yml=True)
    marker = source / ".harpia" / "project.yml"
    fifo = tmp_path / "project-marker.fifo"
    os.mkfifo(fifo)
    marker.unlink()
    marker.symlink_to(fifo)
    _git(source, "add", "-A")
    _git(source, "commit", "-qm", "track marker fifo link")
    marker.unlink()
    marker.write_bytes(
        yaml.safe_dump(_source_document(), sort_keys=False).encode("utf-8")
    )
    target = tmp_path / "unsafe-fifo-marker"

    with pytest.raises(WorktreeError, match="destination project metadata"):
        dispatch(_request(source, target))

    assert target.is_dir()


def test_default_worktree_rejects_symlinked_destination_harpia_parent(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path, tracked_project_yml=True)
    marker = source / ".harpia" / "project.yml"
    external_directory = tmp_path / "external-harpia"
    external_directory.mkdir()
    (external_directory / "project.yml").write_bytes(marker.read_bytes())
    marker.unlink()
    (source / ".harpia").rmdir()
    (source / ".harpia").symlink_to(external_directory, target_is_directory=True)
    _git(source, "add", "-A")
    _git(source, "commit", "-qm", "track harpia parent symlink")
    (source / ".harpia").unlink()
    (source / ".harpia").mkdir()
    (source / ".harpia" / "project.yml").write_bytes(
        (external_directory / "project.yml").read_bytes()
    )
    target = tmp_path / "unsafe-harpia-parent"

    with pytest.raises(WorktreeError, match="destination project metadata"):
        dispatch(_request(source, target))

    assert target.is_dir()
def test_default_worktree_replaces_git_materialized_project_identity(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path, tracked_project_yml=True)
    target = tmp_path / "tracked-identity"

    result = dispatch(_request(source, target))

    destination = load_project_config(target / ".harpia" / "project.yml")
    assert result.instance_id == destination.identity.instance_id
    assert result.instance_id != SOURCE_INSTANCE_ID
    assert destination.identity.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert destination.identity.family_id == FAMILY_ID


def test_recreate_happy_derives_identity_and_renders_native_files(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path,
        agents=[
            {"agent": "OpenCode", "model": "synthetic-model-a"},
            {"agent": "OpenCode", "model": "synthetic-model-b"},
        ],
    )
    before = (source / ".harpia" / "project.yml").read_bytes()
    target = tmp_path / "recreated"

    result = dispatch(_request(source, target, preparation="recreate"))

    assert result.preparation == "recreate"
    assert result.family_id == FAMILY_ID
    assert result.instance_id is not None
    assert result.instance_id != SOURCE_INSTANCE_ID
    assert result.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert result.harness == "OpenCode"
    assert result.coordination == "registered"
    assert result.coordination_diagnostic is None
    assert result.skipped_files == ()
    assert result.preserved_files == ()
    assert (target / ".harpia" / "project.yml") in result.created_files
    assert all(path.is_file() for path in result.created_files)

    resolved = resolve_local_instance(target)
    assert resolved.identity.family_id == FAMILY_ID
    assert resolved.identity.family_name == "demo"
    assert resolved.identity.instance_id == result.instance_id
    assert resolved.identity.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert resolved.identity.created_at
    assert resolved.identity.created_at != SOURCE_CREATED_AT
    assert not hasattr(resolved.identity, "instance_role")

    planner = (target / ".opencode" / "agents" / "planner.md").read_text(
        encoding="utf-8"
    )
    assert "mode: primary" in planner
    assert (
        target / ".opencode" / "skills" / "project-discovery" / "SKILL.md"
    ).is_file()
    reviewer = yaml.safe_load(
        (target / ".opencode" / "agents" / "reviewer.md")
        .read_text(encoding="utf-8")
        .split("---", 2)[1]
    )
    reviewer_2 = yaml.safe_load(
        (target / ".opencode" / "agents" / "reviewer-2.md")
        .read_text(encoding="utf-8")
        .split("---", 2)[1]
    )
    assert "model" not in reviewer
    assert "model" not in reviewer_2
    assert [item.model for item in resolved.metadata.agents] == [
        "synthetic-model-a", "synthetic-model-b"
    ]
    assert (target / ".opencode" / "agents" / "context-reviewer.md").is_file()
    assert (target / ".opencode" / "agents" / "architect.md").is_file()
    assert (
        target / ".opencode" / "skills" / "project-governance" / "SKILL.md"
    ).is_file()

    inventory = {
        entry.agent_id: entry.required_skill_ids
        for entry in resolved.metadata.agent_inventory
    }
    assert inventory["planner"] == ["project-discovery"]
    assert set(inventory) == {
        "planner",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
        "architect",
    }

    assert (source / ".harpia" / "project.yml").read_bytes() == before
    assert coordination_index.is_file()


def test_recreate_adopter_renders_as_primary(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path,
        inventory=(("adopter", ["project-discovery"]),),
    )
    target = tmp_path / "adopter-recreated"

    result = dispatch(_request(source, target, preparation="recreate"))

    assert result.preparation == "recreate"
    adopter = (target / ".opencode" / "agents" / "adopter.md").read_text(
        encoding="utf-8"
    )
    assert "mode: primary" in adopter
    assert "mode: subagent" not in adopter
    resolved = resolve_local_instance(target)
    assert [entry.agent_id for entry in resolved.metadata.agent_inventory] == [
        "adopter"
    ]


def test_copy_happy_copies_recognized_sentinels_only(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    sentinels = {
        ".opencode/agents/architect.md": "sentinel architect\n",
        ".opencode/agents/planner.md": "sentinel planner\n",
        ".opencode/skills/project-governance/SKILL.md": "sentinel governance\n",
    }
    for relative, content in sentinels.items():
        path = source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    unrelated = source / ".opencode" / "agents" / "unrelated.md"
    unrelated.write_text("unrelated sentinel\n", encoding="utf-8")
    other_harpia = source / ".harpia" / "context" / "notes.md"
    other_harpia.parent.mkdir(parents=True, exist_ok=True)
    other_harpia.write_text("never copy\n", encoding="utf-8")
    source_before = (source / ".harpia" / "project.yml").read_bytes()
    target = tmp_path / "copied"

    result = dispatch(_request(source, target, preparation="copy"))

    assert result.preparation == "copy"
    assert result.family_id == FAMILY_ID
    assert result.instance_id != SOURCE_INSTANCE_ID
    assert result.derived_from_instance_id == SOURCE_INSTANCE_ID
    for relative, content in sentinels.items():
        assert (target / relative).read_bytes() == content.encode("utf-8")
        assert (target / relative) in result.created_files
    assert not (target / ".opencode" / "agents" / "unrelated.md").exists()
    assert not (target / ".harpia" / "context" / "notes.md").exists()
    # Recognized but absent in the source: skipped and reported.
    assert (target / ".opencode" / "agents" / "context-reviewer.md") in (
        result.skipped_files
    )
    assert result.skipped_files

    dest_config = load_project_config(target / ".harpia" / "project.yml")
    source_config = load_project_config(source / ".harpia" / "project.yml")
    assert dest_config.identity.instance_id != source_config.identity.instance_id
    assert dest_config.identity.family_id == FAMILY_ID
    assert dest_config.agent_inventory == source_config.agent_inventory
    assert (source / ".harpia" / "project.yml").read_bytes() == source_before


@pytest.mark.parametrize("preparation", ["recreate", "copy"])
def test_preparation_without_source_instance_fails_before_git(
    tmp_path: Path, coordination_index: Path, preparation: str
) -> None:
    source = _plain_repository(tmp_path / "source")
    target = tmp_path / "never-created"

    with pytest.raises(WorktreeError):
        dispatch(_request(source, target, preparation=preparation))

    assert not target.exists()
    assert _git(source, "branch", "--list", "feature/prepared") == ""
    assert _git(source, "worktree", "list", "--porcelain").count("worktree ") == 1


def test_recreate_uses_recorded_developer_recipe_and_binding(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path, inventory=(("backend-developer", ["fastmcp-development"]),)
    )
    marker = source / ".harpia/project.yml"
    document = yaml.safe_load(marker.read_bytes())
    document["agent_inventory"][0]["generation_profile"] = "developer"
    document["skill_bindings"] = [
        {"agent_id": "backend-developer", "skill_ids": ["fastmcp-development"]}
    ]
    document["skill_binding_completed"] = True
    marker.write_text(yaml.safe_dump(document))
    target = tmp_path / "recreated"

    dispatch(_request(source, target, preparation="recreate"))

    rendered = (target / ".opencode/agents/backend-developer.md").read_text()
    assert "- `fastmcp-development`" in rendered
    assert "- `filesystem.write`: allow" in rendered
    config = load_project_config(target / ".harpia/project.yml")
    assert config.agent_inventory[0].generation_profile == "developer"
    assert "fastmcp-development" in config.agent_inventory[0].required_skill_ids
    assert config.skill_bindings[0].skill_ids == ["fastmcp-development"]


def test_preparation_with_invalid_source_instance_fails_before_git(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _plain_repository(tmp_path / "source")
    marker = source / ".harpia" / "project.yml"
    marker.parent.mkdir()
    marker.write_text("not: [valid\n", encoding="utf-8")
    target = tmp_path / "never-created"

    with pytest.raises(WorktreeError):
        dispatch(_request(source, target, preparation="recreate"))

    assert not target.exists()
    assert _git(source, "branch", "--list", "feature/prepared") == ""


def test_preparation_requires_exactly_one_source_harness_before_git(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path, harnesses=["OpenCode", "Codex"])
    target = tmp_path / "never-created"

    with pytest.raises(WorktreeError, match="exactly one harness"):
        dispatch(_request(source, target, preparation="copy"))

    assert not target.exists()
    assert _git(source, "branch", "--list", "feature/prepared") == ""


@pytest.mark.parametrize("preparation", ["recreate", "copy"])
def test_tracked_destination_project_yml_fails_preparation_before_writes(
    tmp_path: Path, coordination_index: Path, preparation: str
) -> None:
    source = _source_repository(tmp_path, tracked_project_yml=True)
    tracked_bytes = (source / ".harpia" / "project.yml").read_bytes()
    target = tmp_path / "surviving"

    with pytest.raises(WorktreeError) as error:
        dispatch(_request(source, target, preparation=preparation))

    message = str(error.value)
    assert str(target) in message
    assert str(target / ".harpia" / "project.yml") in message
    assert target.is_dir()
    assert _git(target, "branch", "--show-current") == "feature/prepared"
    assert (target / ".harpia" / "project.yml").read_bytes() == tracked_bytes
    assert not (target / ".opencode" / "agents" / "architect.md").exists()


@pytest.mark.parametrize("preparation", ["recreate", "copy"])
def test_tracked_native_target_is_preserved_in_both_modes(
    tmp_path: Path, coordination_index: Path, preparation: str
) -> None:
    source = _source_repository(
        tmp_path,
        tracked_native={".opencode/agents/architect.md": "tracked-original\n"},
    )
    # The source working copy diverges from the tracked destination content.
    (source / ".opencode" / "agents" / "architect.md").write_text(
        "source-modified-sentinel\n", encoding="utf-8"
    )
    target = tmp_path / "preserving"

    result = dispatch(_request(source, target, preparation=preparation))

    assert (target / ".opencode" / "agents" / "architect.md").read_bytes() == (
        b"tracked-original\n"
    )
    assert (
        target / ".opencode" / "agents" / "architect.md"
    ) in result.preserved_files
    assert (target / ".harpia" / "project.yml").is_file()


def test_corrupt_index_reports_unavailable_and_keeps_local_preparation(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    coordination_index.parent.mkdir(parents=True)
    coordination_index.write_text(
        "schema_version: 2\nfamilies: [broken\n", encoding="utf-8"
    )
    before = coordination_index.read_bytes()
    target = tmp_path / "unavailable-index"

    result = dispatch(_request(source, target, preparation="recreate"))

    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    assert target.is_dir()
    resolved = resolve_local_instance(target)
    assert resolved.identity.family_id == FAMILY_ID
    assert resolved.identity.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert coordination_index.read_bytes() == before


def test_weird_branch_name_does_not_influence_identity(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    target = tmp_path / "weird-branch-target"
    branch = "Feature/Worktree_Master.1"

    result = dispatch(_request(source, target, branch=branch, preparation="copy"))

    assert result.branch_name == branch
    resolved = resolve_local_instance(target)
    assert resolved.identity.family_name == "demo"
    assert resolved.identity.family_id == FAMILY_ID
    assert resolved.identity.derived_from_instance_id == SOURCE_INSTANCE_ID
    assert not hasattr(resolved.identity, "instance_role")
    assert branch not in str(resolved.identity.model_dump(mode="json"))


def test_recreate_reproducibility_across_two_targets(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    first = tmp_path / "first-target"
    second = tmp_path / "second-target"

    dispatch(_request(source, first, branch="feature/one", preparation="recreate"))
    dispatch(_request(source, second, branch="feature/two", preparation="recreate"))

    def native_files(root: Path) -> dict[str, bytes]:
        base = root / ".opencode"
        return {
            str(path.relative_to(root)): path.read_bytes()
            for path in sorted(base.rglob("*"))
            if path.is_file()
        }

    assert native_files(first) == native_files(second)
    assert load_project_config(
        first / ".harpia" / "project.yml"
    ).identity.instance_id != load_project_config(
        second / ".harpia" / "project.yml"
    ).identity.instance_id


def test_planner_only_inventory_recreates_without_crash(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(
        tmp_path, inventory=(("planner", ["project-discovery"]),)
    )
    target = tmp_path / "planner-target"

    result = dispatch(_request(source, target, preparation="recreate"))

    assert result.harness == "OpenCode"
    assert (target / ".opencode" / "agents" / "planner.md").is_file()
    config = load_project_config(target / ".harpia" / "project.yml")
    assert [
        (entry.agent_id, entry.required_skill_ids, entry.generation_profile)
        for entry in config.agent_inventory
    ] == [("planner", ["project-discovery"], "onboarding")]


def test_copy_unsafe_symlink_source_entry_fails_before_preparation_writes(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    outside = tmp_path / "outside-sentinel.md"
    outside.write_text("outside\n", encoding="utf-8")
    link = source / ".opencode" / "agents" / "architect.md"
    link.parent.mkdir(parents=True)
    link.symlink_to(outside)
    target = tmp_path / "unsafe-copy"

    with pytest.raises(WorktreeError) as error:
        dispatch(_request(source, target, preparation="copy"))

    assert str(target) in str(error.value)
    assert target.is_dir()
    assert not (target / ".harpia" / "project.yml").exists()
    assert not (target / ".opencode" / "agents" / "planner.md").exists()


def test_copy_unsafe_symlinked_parent_fails_before_preparation_writes(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    outside_agents = tmp_path / "outside-agents"
    outside_agents.mkdir()
    (outside_agents / "architect.md").write_text("outside\n", encoding="utf-8")
    agents_dir = source / ".opencode" / "agents"
    agents_dir.parent.mkdir(parents=True)
    agents_dir.symlink_to(outside_agents, target_is_directory=True)
    target = tmp_path / "unsafe-parent-copy"

    with pytest.raises(WorktreeError) as error:
        dispatch(_request(source, target, preparation="copy"))

    assert str(target) in str(error.value)
    assert target.is_dir()
    assert not (target / ".harpia" / "project.yml").exists()


def test_cli_prepare_copy_prints_summary(
    tmp_path: Path, coordination_index: Path
) -> None:
    source = _source_repository(tmp_path)
    sentinel = source / ".opencode" / "agents" / "architect.md"
    sentinel.parent.mkdir(parents=True)
    sentinel.write_text("cli copy sentinel\n", encoding="utf-8")
    target = tmp_path / "cli-target"

    result = CliRunner().invoke(
        app,
        [
            "worktree",
            "--source",
            str(source),
            "--branch",
            "feature/cli-prepare",
            "--mode",
            "new",
            "--path",
            str(target),
            "--prepare",
            "copy",
        ],
        input="y\n",
    )

    assert result.exit_code == 0, result.stdout
    assert "Created worktree" in result.stdout
    assert "Prepared derived instance" in result.stdout
    assert FAMILY_ID in result.stdout
    assert SOURCE_INSTANCE_ID in result.stdout
    assert "OpenCode" in result.stdout
    assert "coordination" in result.stdout
    assert "Created files:" in result.stdout
    assert (target / ".opencode" / "agents" / "architect.md").read_bytes() == (
        b"cli copy sentinel\n"
    )


def test_mcp_translator_accepts_preparation_and_rejects_bogus(
    tmp_path: Path,
) -> None:
    target = str(tmp_path / "target")
    request = to_create_worktree_request(
        CreateWorktreeInput(
            str(tmp_path), "feature", "new", target, preparation="copy"
        )
    )
    assert request.preparation == "copy"

    default_request = to_create_worktree_request(
        CreateWorktreeInput(str(tmp_path), "feature", "new", target)
    )
    assert default_request.preparation == "none"

    with pytest.raises(ValueError, match="preparation"):
        to_create_worktree_request(
            CreateWorktreeInput(
                str(tmp_path),
                "feature",
                "new",
                target,
                preparation="bogus",  # type: ignore[arg-type]
            )
        )


def test_mcp_payload_none_unchanged_and_preparation_receipt(tmp_path: Path) -> None:
    source = tmp_path / "source"
    target = tmp_path / "target"

    none_payload = create_worktree_payload(
        WorktreeResult(source, target, "feature")
    )
    assert none_payload == {
        "target_path": str(target),
        "branch_name": "feature",
    }

    prepared = WorktreeResult(
        source,
        target,
        "feature",
        preparation="copy",
        family_id=FAMILY_ID,
        instance_id="inst_" + "b" * 32,
        derived_from_instance_id=SOURCE_INSTANCE_ID,
        harness="OpenCode",
        coordination="registered",
        coordination_diagnostic=None,
    )
    assert create_worktree_payload(prepared) == {
        "target_path": str(target),
        "branch_name": "feature",
        "preparation": "copy",
        "family_id": FAMILY_ID,
        "instance_id": "inst_" + "b" * 32,
        "derived_from_instance_id": SOURCE_INSTANCE_ID,
        "harness": "OpenCode",
        "coordination": "registered",
    }

    unavailable = WorktreeResult(
        source,
        target,
        "feature",
        preparation="recreate",
        family_id=FAMILY_ID,
        instance_id="inst_" + "b" * 32,
        derived_from_instance_id=SOURCE_INSTANCE_ID,
        harness="OpenCode",
        coordination="unavailable",
        coordination_diagnostic="index_corrupt",
    )
    payload = create_worktree_payload(unavailable)
    assert payload["coordination_diagnostic"] == "index_corrupt"
    assert payload["preparation"] == "recreate"


@pytest.mark.asyncio
async def test_mcp_server_tool_accepts_preparation_and_returns_receipt(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    seen: list[object] = []
    target = tmp_path / "selected-target"

    def fake_dispatch(request: object) -> WorktreeResult:
        seen.append(request)
        return WorktreeResult(
            Path(request.source_path),  # type: ignore[attr-defined]
            Path(request.target_path),  # type: ignore[attr-defined]
            request.branch_name,  # type: ignore[attr-defined]
            preparation=request.preparation,  # type: ignore[attr-defined]
            family_id=FAMILY_ID,
            instance_id="inst_" + "b" * 32,
            derived_from_instance_id=SOURCE_INSTANCE_ID,
            harness="OpenCode",
            coordination="registered",
        )

    monkeypatch.setattr(dispatcher, "dispatch", fake_dispatch)

    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "create_worktree",
            {
                "source_directory": str(tmp_path),
                "branch_name": "feature/topic",
                "branch_mode": "new",
                "target_path": str(target),
                "preparation": "copy",
            },
        )

    assert seen[0].preparation == "copy"  # type: ignore[attr-defined]
    assert result.structured_content == {
        "target_path": str(target),
        "branch_name": "feature/topic",
        "preparation": "copy",
        "family_id": FAMILY_ID,
        "instance_id": "inst_" + "b" * 32,
        "derived_from_instance_id": SOURCE_INSTANCE_ID,
        "harness": "OpenCode",
        "coordination": "registered",
    }
