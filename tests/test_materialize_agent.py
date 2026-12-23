"""Regression coverage for directory-bound additive agent materialization.

These tests exercise the directory-present path against the real
``GlobalConfig`` schema shape. The selected harness must come from the
project metadata, not the removed global ``HarnessSettings.name`` field;
legacy-shape doubles that carried a ``name`` attribute previously masked
this failure mode.
"""

from pathlib import Path

import pytest

from harpia.config.project_config import load_project_config
from harpia.engine.requests import MaterializeAgentRequest
from harpia.engine.use_cases.materialize_agent import materialize_agent


@pytest.fixture
def isolated_global_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """Isolate the user home and write a real schema-v1 global config."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    config_path = tmp_path / "config" / "harpia" / "config.yml"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 30\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: [OpenCode]\n  compatible: [OpenCode]\n"
        "  registered: [OpenCode]\n  model_preferences: []\n",
        encoding="utf-8",
    )
    return config_path


def _project(root: Path, harnesses: str = "OpenCode") -> Path:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        "schema_version: 2\nidentity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project: {name: Example}\nstack: {id: null, catalog_version: null}\n"
        f"harnesses: [{harnesses}]\n"
        "libraries: {agents_version: null, skills_version: null}\n",
        encoding="utf-8",
    )
    return marker


def test_directory_path_materializes_project_harness(
    tmp_path: Path, isolated_global_config: Path
) -> None:
    """The native target follows the project-selected harness, not the global one.

    The isolated global config registers only OpenCode while the project
    selects Codex; a correct implementation materializes the Codex target.
    """
    project = tmp_path / "project"
    project.mkdir()
    marker = _project(project, harnesses="Codex")

    result = materialize_agent(MaterializeAgentRequest(project, "vibe-coder"))

    assert result.materialized is True
    assert result.created_files
    assert result.resolved_root == project.resolve()
    assert result.instance_id == "inst_0123456789abcdef0123456789abcdef"
    assert (project / ".codex" / "agents" / "vibe-coder.toml").is_file()
    assert load_project_config(marker).agent_inventory[0].generation_profile == (
        "standard"
    )
    before = marker.read_bytes()
    retry = materialize_agent(MaterializeAgentRequest(project, "vibe-coder"))
    assert retry.created_files == ()
    assert marker.read_bytes() == before


def test_directory_without_exactly_one_harness_fails_before_writes(
    tmp_path: Path, isolated_global_config: Path
) -> None:
    """A project without exactly one selected harness fails the shared contract."""
    project = tmp_path / "project"
    project.mkdir()
    _project(project, harnesses="")

    with pytest.raises(ValueError, match="exactly one harness"):
        materialize_agent(MaterializeAgentRequest(project, "vibe-coder"))

    assert not (project / ".opencode").exists()
    assert not (project / ".codex").exists()
    assert not (project / ".claude").exists()
