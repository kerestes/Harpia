import importlib
import json
import os
import shutil
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.config.coordination_index import register_or_reconcile_local_instance
from harpia.config.project_origin import resolve_local_instance
from harpia.engine.requests import DiagnosticsRequest
from harpia.engine.use_cases.diagnostics import diagnostics


@pytest.fixture
def roots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    return tmp_path


def _config(root: Path, model: str = "provider/model#opaque") -> None:
    path = root / "config/harpia/config.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 30\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: [Codex]\n  compatible: [Codex]\n"
        f"  registered: [Codex]\n  model_preferences: ['{model}']\n"
    )


def _project(root: Path) -> Path:
    path = root / ".harpia/project.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "schema_version: 2\nidentity:\n"
        f"  family_id: fam_{'a' * 32}\n  family_name: Example\n"
        f"  instance_id: inst_{'a' * 32}\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\nproject:\n  name: Example\n"
        "stack: {id: null, catalog_version: null}\nharnesses: [Codex]\n"
        "libraries: {agents_version: null, skills_version: null}\n"
    )
    return path


def test_project_drift_and_read_only_reconciliation(roots: Path) -> None:
    _config(roots)
    project = roots / "project"
    marker = _project(project)
    native = project / ".codex/agents"
    native.mkdir(parents=True)
    (native / "reviewer.toml").write_text('model = "other"\n')
    (native / "reviewer-2.toml").write_text('name = "reviewer"\n')
    index = roots / "data/harpia/coordination-index.yml"
    assert (
        register_or_reconcile_local_instance(
            index, resolve_local_instance(project)
        ).outcome
        == "registered"
    )
    before = {p: p.read_bytes() for p in (marker, index, *native.iterdir())}

    result = diagnostics(DiagnosticsRequest(project, doctor=True))

    assert result["reviewers"]["materialized_drift"] is True
    assert [slot["materialized_status"] for slot in result["reviewers"]["slots"]] == [
        "drifted",
        "model_absent",
    ]
    assert result["reviewers"]["slots"][0]["model"] == "provider/model#opaque"
    assert result["reconciliation"]["entries"][0]["category"] == "matched"
    assert {p: p.read_bytes() for p in before} == before


def test_invalid_nearest_marker_does_not_fall_back(roots: Path) -> None:
    _config(roots)
    _project(roots)
    nested = roots / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia/project.yml").write_text("bad: metadata")
    result = diagnostics(DiagnosticsRequest(nested, doctor=True))
    assert result["project"]["state"] == "invalid"
    assert result["reconciliation"]["state"] == "not_checked"
    assert result["reviewers"]["state"] == "installation_only"


@pytest.mark.parametrize("local_state", ["absent", "invalid"])
@pytest.mark.parametrize(
    ("preferences", "models", "source", "semantics"),
    [
        ([], [None, None], "none", "none"),
        (["one"], ["one", "one"], "installation", "shared"),
        (["one", "two"], ["one", "two"], "installation", "distinct"),
    ],
)
def test_installation_reviewer_assignment_without_valid_project(
    roots: Path,
    local_state: str,
    preferences: list[str],
    models: list[str | None],
    source: str,
    semantics: str,
) -> None:
    _config(roots)
    config = roots / "config/harpia/config.yml"
    data = yaml.safe_load(config.read_text())
    data["harness"]["model_preferences"] = preferences
    config.write_text(yaml.safe_dump(data))
    project = roots / "project"
    project.mkdir()
    if local_state == "invalid":
        _project(roots)
        marker = _project(project)
        marker.write_text("invalid: true")
    before = {p: p.read_bytes() for p in roots.rglob("*") if p.is_file()}

    result = diagnostics(DiagnosticsRequest(project, doctor=True))

    assert result["project"]["state"] == local_state
    reviewers = result["reviewers"]
    assert reviewers["state"] == "installation_only"
    assert reviewers["semantics"] == semantics
    assert reviewers["materialized_drift"] is None
    assert [slot["agent_id"] for slot in reviewers["slots"]] == [
        "reviewer",
        "reviewer-2",
    ]
    assert [slot["model"] for slot in reviewers["slots"]] == models
    assert [slot["source"] for slot in reviewers["slots"]] == [source, source]
    assert all(
        slot["materialized_status"] == "not_checked" for slot in reviewers["slots"]
    )
    findings = {item["code"]: item for item in result["findings"]}
    if semantics == "shared":
        assert findings["reviewers_shared"]["severity"] == "info"
    else:
        assert "reviewers_shared" not in findings
    assert result["reconciliation"]["state"] == "not_checked"
    assert {p: p.read_bytes() for p in roots.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("command", ["status", "doctor"])
def test_installation_assignment_is_presented_in_text_and_json(
    roots: Path, command: str
) -> None:
    _config(roots, "https://user:secret@example.com/model")
    runner = CliRunner()
    args = [command, "--directory", str(roots)]
    machine = runner.invoke(app, [*args, "--json"])
    text = runner.invoke(app, args)
    parsed = json.loads(machine.stdout)
    assert parsed["reviewers"]["state"] == "installation_only"
    assert parsed["reviewers"]["slots"][0]["model"] == "https://example.com/[redacted]"
    assert "secret" not in machine.stdout
    assert "secret" not in text.stdout
    # The human path renders the redacted identifier and the reviewer state.
    assert "https://example.com/[redacted]" in text.stdout
    assert "State: installation_only" in text.stdout


@pytest.mark.parametrize("global_state", ["missing", "invalid"])
def test_no_assignment_without_valid_global_config(
    roots: Path, global_state: str
) -> None:
    if global_state == "invalid":
        _config(roots)
        (roots / "config/harpia/config.yml").write_text("bad: config")
    result = diagnostics(DiagnosticsRequest(roots, doctor=True))
    assert result["global_config"]["state"] == global_state
    assert result["reviewers"] == {"state": "not_checked"}


def test_valid_project_reviewer_precedence_and_drift_remain_effective(
    roots: Path,
) -> None:
    _config(roots, "installation")
    project = roots / "project"
    marker = _project(project)
    with marker.open("a") as stream:
        stream.write("agents:\n  - agent: Codex\n    model: project-model\n")
    native = project / ".codex/agents"
    native.mkdir(parents=True)
    (native / "reviewer.toml").write_text('model = "installation"\n')
    result = diagnostics(DiagnosticsRequest(project))
    reviewers = result["reviewers"]
    assert reviewers["state"] == "checked"
    assert reviewers["semantics"] == "shared"
    assert [slot["model"] for slot in reviewers["slots"]] == ["project-model"] * 2
    assert [slot["source"] for slot in reviewers["slots"]] == ["project"] * 2
    assert reviewers["materialized_drift"] is True
    # A single project model is shared by both reviewers: the informational
    # finding is emitted alongside the existing drift finding.
    findings = {item["code"]: item for item in result["findings"]}
    assert findings["reviewers_shared"]["severity"] == "info"
    assert findings["reviewer_drift"]["severity"] == "warning"


def test_checked_distinct_reviewers_emit_no_shared_finding(roots: Path) -> None:
    _config(roots, "installation")
    project = roots / "project"
    marker = _project(project)
    with marker.open("a") as stream:
        stream.write(
            "agents:\n"
            "  - agent: Codex\n    model: project-a\n"
            "  - agent: Codex\n    model: project-b\n"
        )
    result = diagnostics(DiagnosticsRequest(project))
    reviewers = result["reviewers"]
    assert reviewers["state"] == "checked"
    assert reviewers["semantics"] == "distinct"
    assert [slot["model"] for slot in reviewers["slots"]] == [
        "project-a",
        "project-b",
    ]
    assert "reviewers_shared" not in {item["code"] for item in result["findings"]}


def test_checked_reviewers_without_models_emit_no_shared_finding(
    roots: Path,
) -> None:
    config = roots / "config/harpia/config.yml"
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 30\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: [Codex]\n  compatible: [Codex]\n"
        "  registered: [Codex]\n  model_preferences: []\n"
    )
    project = roots / "project"
    _project(project)
    result = diagnostics(DiagnosticsRequest(project))
    reviewers = result["reviewers"]
    assert reviewers["state"] == "checked"
    assert reviewers["semantics"] == "none"
    assert [slot["model"] for slot in reviewers["slots"]] == [None, None]
    assert "reviewers_shared" not in {item["code"] for item in result["findings"]}


def test_special_global_file_does_not_block(roots: Path) -> None:
    config = roots / "config/harpia/config.yml"
    config.parent.mkdir(parents=True)
    os.mkfifo(config)
    result = diagnostics(DiagnosticsRequest(roots))
    assert result["global_config"]["state"] == "invalid"


def test_global_config_final_symlink_is_valid_and_used(roots: Path) -> None:
    _config(roots)
    config = roots / "config/harpia/config.yml"
    target = config.with_name("actual.yml")
    config.rename(target)
    config.symlink_to(target.name)
    project = roots / "project"
    _project(project)
    before = target.read_bytes()

    result = diagnostics(DiagnosticsRequest(project, doctor=True))

    assert result["global_config"]["state"] == "valid"
    assert result["reviewers"]["state"] == "checked"
    assert target.read_bytes() == before
    assert config.is_symlink()


@pytest.mark.parametrize("target_kind", ["dangling", "fifo"])
def test_global_config_symlink_to_unusable_target_is_invalid(
    roots: Path, target_kind: str
) -> None:
    config = roots / "config/harpia/config.yml"
    config.parent.mkdir(parents=True)
    target = config.with_name("target")
    if target_kind == "fifo":
        os.mkfifo(target)
    config.symlink_to(target.name)

    result = diagnostics(DiagnosticsRequest(roots))

    assert result["global_config"]["state"] == "invalid"


def test_special_project_marker_is_invalid_and_not_followed(roots: Path) -> None:
    _config(roots)
    project = roots / "project"
    marker = _project(project)
    marker.unlink()
    os.mkfifo(marker)
    result = diagnostics(DiagnosticsRequest(project, doctor=True))
    assert result["project"]["state"] == "invalid"
    assert result["reconciliation"]["state"] == "not_checked"


def test_url_identifiers_redact_credentials(roots: Path) -> None:
    _config(roots, "https://user:secret@example.com/model?token=secret")
    result = diagnostics(DiagnosticsRequest(roots))
    assert result["global_config"]["harness"]["model_preferences"] == [
        "https://example.com/[redacted]"
    ]
    assert "secret" not in repr(result)


def test_unavailable_index_is_distinct_from_missing(roots: Path) -> None:
    _config(roots)
    index = roots / "data/harpia/coordination-index.yml"
    index.parent.mkdir(parents=True)
    os.mkfifo(index)
    result = diagnostics(DiagnosticsRequest(roots, doctor=True))
    assert result["index"]["state"] == "unavailable"
    assert any(
        item["code"] == "index_unavailable" and item["severity"] == "error"
        for item in result["findings"]
    )


def test_reconciliation_explicitly_requests_read_only(
    roots: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _config(roots)
    project = roots / "project"
    _project(project)
    module = importlib.import_module("harpia.engine.use_cases.diagnostics")
    original = module.reconcile_instances
    calls = []

    def observe(request):
        calls.append(request.apply)
        return original(request)

    monkeypatch.setattr(module, "reconcile_instances", observe)
    result = diagnostics(DiagnosticsRequest(project, doctor=True))
    assert calls == [False]
    assert result["reconciliation"]["entries"][0]["category"] == "pending"


def test_reconciliation_does_not_expose_url_credentials_in_family_names(
    roots: Path,
) -> None:
    _config(roots)
    project = roots / "project"
    marker = _project(project)
    marker.write_text(
        marker.read_text().replace(
            "family_name: Example", "family_name: https://user:secret@example.com/name"
        )
    )
    result = diagnostics(DiagnosticsRequest(project, doctor=True))
    assert "secret" not in repr(result)


def test_excessively_nested_project_yaml_remains_partial_invalid_result(
    roots: Path,
) -> None:
    _config(roots)
    project = roots / "project"
    marker = _project(project)
    marker.write_text("value: " + "[" * 2000 + "]" * 2000)
    result = diagnostics(DiagnosticsRequest(project, doctor=True))
    assert result["project"]["state"] == "invalid"
    assert result["global_config"]["state"] == "valid"


@pytest.mark.parametrize("scenario", ["moved", "stale", "duplicate", "family", "edge"])
def test_family_reconciliation_reports_warnings_without_writes(
    roots: Path, scenario: str
) -> None:
    _config(roots)
    project = roots / "project"
    _project(project)
    index = roots / "data/harpia/coordination-index.yml"
    register_or_reconcile_local_instance(index, resolve_local_instance(project))
    data = yaml.safe_load(index.read_text())
    family = data["families"][0]
    entry = family["instances"][0]
    if scenario == "moved":
        moved = roots / "moved"
        shutil.move(project, moved)
        project = moved
    elif scenario == "stale":
        stale = dict(entry)
        stale["instance_id"] = "inst_" + "b" * 32
        stale["locator"] = str(roots / "missing")
        family["instances"].append(stale)
    elif scenario == "duplicate":
        copy = roots / "copy"
        shutil.copytree(project, copy)
        project = copy
    elif scenario == "family":
        family["family_id"] = "fam_" + "b" * 32
    elif scenario == "edge":
        entry["derived_from_instance_id"] = "inst_" + "b" * 32
    unrelated = dict(entry)
    unrelated.update(instance_id="inst_" + "c" * 32, locator=str(roots / "unrelated"))
    data["families"].append(
        {
            "family_id": "fam_" + "c" * 32,
            "family_name": "Unrelated",
            "instances": [unrelated],
        }
    )
    index.write_text(yaml.safe_dump(data))
    before = index.read_bytes()

    result = diagnostics(DiagnosticsRequest(project, doctor=True))

    codes = {item["code"] for item in result["findings"]}
    expected = {
        "moved": "instance_moved",
        "stale": "instance_stale",
        "duplicate": "instance_duplicate",
        "family": "family_divergent",
        "edge": "edge_divergent",
    }
    assert expected[scenario] in codes
    assert all(
        entry["instance_id"] != "inst_" + "c" * 32
        for entry in result["reconciliation"]["entries"]
    )
    assert index.read_bytes() == before


def test_absent_and_unparseable_reviewer_files_are_not_drift(roots: Path) -> None:
    _config(roots)
    project = roots / "project"
    _project(project)
    native = project / ".codex/agents"
    native.mkdir(parents=True)
    (native / "reviewer.toml").write_text("not valid toml [")
    result = diagnostics(DiagnosticsRequest(project))
    assert [slot["materialized_status"] for slot in result["reviewers"]["slots"]] == [
        "unparseable",
        "absent",
    ]
    assert result["reviewers"]["materialized_drift"] is False


def test_doctor_warning_does_not_inherit_reconcile_exit_policy(roots: Path) -> None:
    _config(roots)
    project = roots / "project"
    _project(project)
    result = CliRunner().invoke(app, ["doctor", "--directory", str(project), "--json"])
    assert result.exit_code == 0
    assert "instance_pending" in result.stdout


def test_invalid_indexed_marker_does_not_discard_other_diagnostics(roots: Path) -> None:
    _config(roots)
    project = roots / "project"
    _project(project)
    other = roots / "other"
    other_marker = _project(other)
    other_marker.write_text(
        other_marker.read_text().replace("inst_" + "a" * 32, "inst_" + "b" * 32)
    )
    index = roots / "data/harpia/coordination-index.yml"
    for path in (project, other):
        register_or_reconcile_local_instance(index, resolve_local_instance(path))
    other_marker.write_text("value: " + "[" * 2000 + "]" * 2000)
    result = diagnostics(DiagnosticsRequest(project, doctor=True))
    assert result["global_config"]["state"] == "valid"
    assert result["project"]["state"] == "valid"
    assert result["reconciliation"]["state"] == "ok"
    assert any(
        entry["category"] == "stale" for entry in result["reconciliation"]["entries"]
    )
