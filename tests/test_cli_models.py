import importlib
import json
import socket
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.config.project_config import (
    LibraryVersions,
    ProjectConfig,
    ProjectInfo,
    StackSelection,
    create_project_identity,
)
from harpia.scaffolding.writer import ProjectWriteError


@pytest.fixture
def environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "config" / "harpia" / "config.yml"
    config.parent.mkdir(parents=True)
    config.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "decider": {
                    "provider": "none",
                    "endpoint_url": None,
                    "model": None,
                    "connect_timeout_seconds": 7,
                    "request_timeout_seconds": 31,
                    "keep_alive": None,
                    "compute_target": "unknown",
                },
                "harness": {
                    "detected": ["OpenCode"],
                    "compatible": ["OpenCode"],
                    "registered": ["OpenCode"],
                    "model_preferences": ["old/model"],
                },
            }
        ),
        encoding="utf-8",
    )
    return config, tmp_path


def test_global_set_preview_and_show(environment: tuple[Path, Path]) -> None:
    config, _ = environment
    before = config.read_bytes()
    runner = CliRunner()
    preview = runner.invoke(
        app, ["models", "set", "--global", "--dry-run", "new/model"]
    )
    assert preview.exit_code == 0, preview.output
    assert "old/model" in preview.output and "new/model" in preview.output
    assert config.read_bytes() == before
    result = runner.invoke(app, ["models", "set", "--global", "new/model"])
    assert result.exit_code == 0, result.output
    data = yaml.safe_load(config.read_text())
    assert data["harness"]["model_preferences"] == ["new/model"]
    assert data["decider"]["request_timeout_seconds"] == 31
    show = runner.invoke(app, ["models", "show", "--json"])
    assert show.exit_code == 0, show.output
    payload = json.loads(show.stdout)
    assert payload["harness"] == {
        "detected": ["OpenCode"],
        "compatible": ["OpenCode"],
        "registered": ["OpenCode"],
    }
    assert payload["reviewers"][0]["model"] == "new/model"
    assert payload["reviewers"][0]["materialized_status"] == "unavailable"


def test_repeatable_model_option_preserves_order(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    result = CliRunner().invoke(
        app, ["models", "set", "--global", "--model", "first", "--model", "second"]
    )
    assert result.exit_code == 0, result.output
    assert yaml.safe_load(config.read_text())["harness"]["model_preferences"] == [
        "first", "second"
    ]


def test_model_option_preview_and_invalid_forms_do_not_write(
    environment: tuple[Path, Path],
) -> None:
    config, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2, identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"), stack=StackSelection(),
        harnesses=["OpenCode"], libraries=LibraryVersions(),
    )
    metadata.write_text(yaml.safe_dump(project.model_dump(mode="json")))
    runner = CliRunner()
    global_before, local_before = config.read_bytes(), metadata.read_bytes()
    for scope in ("--global", "--local"):
        preview = runner.invoke(app, [
            "models", "set", scope, "--dry-run", "--model", "a", "--model", "b"
        ])
        assert preview.exit_code == 0, preview.output
        assert "a" in preview.output and "b" in preview.output
        for values in (["--model", "a", "positional"],
                       ["--model", "a", "--model", "b", "--model", "c"],
                       [], ["--model", "bad model"]):
            rejected = runner.invoke(app, ["models", "set", scope, *values])
            assert rejected.exit_code != 0
        assert config.read_bytes() == global_before
        assert metadata.read_bytes() == local_before
    applied = runner.invoke(app, ["models", "set", "--local", "--model", "a"])
    assert applied.exit_code == 0, applied.output
    assert yaml.safe_load(metadata.read_text())["agents"] == [
        {"agent": "OpenCode", "model": "a"}
    ]
    assert config.read_bytes() == global_before
    help_result = runner.invoke(app, ["models", "set", "--help"])
    assert "--model" in help_result.output and "order" in help_result.output


def test_undecided_provider_is_reported_without_changes(
    environment: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = environment
    data = yaml.safe_load(config.read_text())
    data["decider"]["provider"] = "undecided"
    config.write_text(yaml.safe_dump(data))
    before = config.read_bytes()

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("network is forbidden")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    runner = CliRunner()
    for args in (["models", "show"], ["status"], ["doctor"]):
        for suffix in ([], ["--json"]):
            result = runner.invoke(app, [*args, *suffix])
            assert result.exit_code == 0, result.output
            assert "undecided" in result.output
            assert "run harpia systemone set" in result.output
            assert "not yet available" not in result.output.lower()
            if suffix and args[0] != "models":
                finding = next(
                    item for item in json.loads(result.stdout)["findings"]
                    if item["code"] == "decider_undecided"
                )
                assert finding["severity"] == "info"
    assert config.read_bytes() == before


def test_local_snapshot_precedence_and_clear(environment: tuple[Path, Path]) -> None:
    config, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    metadata.write_text(
        yaml.safe_dump(project.model_dump(mode="json")), encoding="utf-8"
    )
    original = yaml.safe_load(metadata.read_text())
    global_before = config.read_bytes()
    runner = CliRunner()
    preview = runner.invoke(
        app, ["models", "set", "--local", "--dry-run", "local/model"]
    )
    assert preview.exit_code == 0, preview.output
    assert yaml.safe_load(metadata.read_text()) == original
    result = runner.invoke(app, ["models", "set", "--local", "local/model"])
    assert result.exit_code == 0, result.output
    changed = yaml.safe_load(metadata.read_text())
    assert changed.pop("agents") == [{"agent": "OpenCode", "model": "local/model"}]
    original.pop("agents")
    assert changed == original
    assert config.read_bytes() == global_before
    show = runner.invoke(app, ["models", "show", "--json", "--local"])
    assert show.exit_code == 0, show.output
    payload = json.loads(show.stdout)
    assert payload["semantics"] == "shared"
    assert [slot["source"] for slot in payload["reviewers"]] == ["project", "project"]
    cleared = runner.invoke(app, ["models", "clear", "--local"])
    assert cleared.exit_code == 0, cleared.output
    assert yaml.safe_load(metadata.read_text())["agents"] == []


def test_scope_and_invalid_model_leave_file_unchanged(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    before = config.read_bytes()
    runner = CliRunner()
    for args in (
        ["models", "set", "a"],
        ["models", "set", "--global", "--local", "a"],
        ["models", "set", "--global", "a", "b", "c"],
        ["models", "set", "--global", "bad model"],
    ):
        assert runner.invoke(app, args).exit_code != 0
        assert config.read_bytes() == before


def test_global_symlink_rejected_without_writing(
    environment: tuple[Path, Path],
) -> None:
    config, root = environment
    target = root / "outside.yml"
    target.write_bytes(config.read_bytes())
    config.unlink()
    config.symlink_to(target)
    before = target.read_bytes()
    result = CliRunner().invoke(app, ["models", "clear", "--global"])
    assert result.exit_code != 0
    assert target.read_bytes() == before


def test_show_redacts_decider_endpoint_credentials(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    data = yaml.safe_load(config.read_text())
    data["decider"].update(
        provider="ollaya",
        endpoint_url="http://user:synthetic-secret@example.test:1234",
        model="system/model",
    )
    config.write_text(yaml.safe_dump(data))
    result = CliRunner().invoke(app, ["models", "show", "--json", "--global"])
    assert result.exit_code == 1
    assert "synthetic-secret" not in result.output
    assert "Unable to process model configuration." in result.output


def test_show_preserves_safe_endpoint_port(environment: tuple[Path, Path]) -> None:
    config, _ = environment
    data = yaml.safe_load(config.read_text())
    data["decider"].update(
        provider="ollaya",
        endpoint_url="http://127.0.0.1:11435",
        model="system/model",
    )
    config.write_text(yaml.safe_dump(data))
    result = CliRunner().invoke(app, ["models", "show", "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["decider"]["endpoint"] == "http://127.0.0.1:11435"


def test_show_marks_real_configured_endpoint_path_as_redacted(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    data = yaml.safe_load(config.read_text())
    data["decider"].update(
        provider="ollaya",
        endpoint_url="http://example.test/synthetic-path-secret",
        model="system/model",
    )
    config.write_text(yaml.safe_dump(data))
    result = CliRunner().invoke(app, ["models", "show", "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["decider"]["endpoint"] == (
        "http://example.test/[redacted]"
    )
    assert "synthetic-path-secret" not in result.output


def test_url_shaped_model_secrets_are_redacted_in_preview(
    environment: tuple[Path, Path],
) -> None:
    result = CliRunner().invoke(
        app,
        [
            "models",
            "set",
            "--global",
            "--dry-run",
            "https://user:synthetic-secret@example.test/path?token=synthetic-token",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "[redacted]" in result.output
    assert "synthetic-secret" not in result.output
    assert "synthetic-token" not in result.output


def test_global_writer_rejects_dangling_symlink_created_during_validation(
    environment: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config, root = environment
    data = yaml.safe_load(config.read_text())
    config.unlink()
    module = importlib.import_module("harpia.config.global_config")
    load = module.load_global_config

    def create_conflict(path: Path):
        validated = load(path)
        config.symlink_to(root / "absent")
        return validated

    monkeypatch.setattr(module, "load_global_config", create_conflict)
    with pytest.raises(ValueError):
        module.save_global_config(data, config)
    assert config.is_symlink()


def test_global_writer_validates_before_replacement(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    before = config.read_bytes()
    document = yaml.safe_load(before)
    document["decider"]["request_timeout_seconds"] = -1
    module = importlib.import_module("harpia.config.global_config")
    with pytest.raises(ValueError):
        module.save_global_config(document, config, expected_bytes=before)
    assert config.read_bytes() == before
    assert sorted(config.parent.iterdir()) == [config]


def test_local_symlink_is_rejected(environment: tuple[Path, Path]) -> None:
    _, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    outside = root / "outside.yml"
    outside.write_text(yaml.safe_dump(project.model_dump(mode="json")))
    before = outside.read_bytes()
    metadata.symlink_to(outside)
    for args in (
        ["models", "set", "--local", "new/model"],
        ["models", "set", "--local", "--dry-run", "new/model"],
    ):
        assert CliRunner().invoke(app, args).exit_code != 0
        assert outside.read_bytes() == before


def test_drift_and_model_absent_are_distinguished(
    environment: tuple[Path, Path],
) -> None:
    _, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    metadata.write_text(yaml.safe_dump(project.model_dump(mode="json")))
    native = root / ".opencode" / "agents"
    native.mkdir(parents=True)
    (native / "reviewer.md").write_text("---\nmodel: other/model\n---\n")
    (native / "reviewer-2.md").write_text("---\nname: reviewer-2\n---\n")
    runner = CliRunner()
    show = runner.invoke(app, ["models", "show", "--json"])
    assert show.exit_code == 0, show.output
    payload = json.loads(show.stdout)
    assert payload["materialized_drift"] is True
    assert [slot["materialized_status"] for slot in payload["reviewers"]] == [
        "drifted",
        "model_absent",
    ]
    (native / "reviewer.md").write_text("---\nname: reviewer\n---\n")
    show = runner.invoke(app, ["models", "show", "--json"])
    assert json.loads(show.stdout)["materialized_drift"] is False


def test_identical_assignments_and_global_clear(environment: tuple[Path, Path]) -> None:
    config, _ = environment
    runner = CliRunner()
    result = runner.invoke(app, ["models", "set", "--global", "same", "same"])
    assert result.exit_code == 0, result.output
    show = runner.invoke(app, ["models", "show", "--json", "--global"])
    payload = json.loads(show.stdout)
    assert payload["semantics"] == "shared"
    assert payload["global"] == ["same", "same"]
    result = runner.invoke(app, ["models", "clear", "--global"])
    assert result.exit_code == 0, result.output
    assert yaml.safe_load(config.read_text())["harness"]["model_preferences"] == []
    show = runner.invoke(app, ["models", "show", "--json"])
    assert json.loads(show.stdout)["semantics"] == "none"


def test_opaque_identifiers_in_show_and_previews(
    environment: tuple[Path, Path],
) -> None:
    config, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    metadata.write_text(yaml.safe_dump(project.model_dump(mode="json")))
    runner = CliRunner()
    old, new = "vendor/model#variant", "vendor/model?variant"
    assert runner.invoke(app, ["models", "set", "--global", old]).exit_code == 0
    for args in (["models", "show"], ["models", "show", "--json", "--global"]):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
        assert old in result.output
    preview = runner.invoke(app, ["models", "set", "--global", "--dry-run", new])
    assert preview.exit_code == 0
    assert old in preview.output and new in preview.output
    assert runner.invoke(app, ["models", "set", "--local", old]).exit_code == 0
    local = runner.invoke(app, ["models", "show", "--json", "--local"])
    assert local.exit_code == 0
    assert json.loads(local.stdout)["local"][0]["model"] == old
    preview = runner.invoke(app, ["models", "set", "--local", "--dry-run", new])
    assert preview.exit_code == 0
    assert old in preview.output and new in preview.output
    assert yaml.safe_load(config.read_text())["harness"]["model_preferences"] == [old]


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://user:synthetic-user-secret@example.test:1234/synthetic-path-secret"
        "?token=synthetic-query-secret#synthetic-fragment-secret",
        "https://example.test/synthetic-path-secret",
    ],
)
def test_presenter_redacts_endpoint_parts(
    environment: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
    endpoint: str,
) -> None:
    module = importlib.import_module("harpia.adapters.cli.commands.models")
    original = module.dispatch

    def dispatch_with_endpoint(request):
        result = original(request)
        result["decider"]["endpoint"] = endpoint
        return result

    monkeypatch.setattr(module, "dispatch", dispatch_with_endpoint)
    result = CliRunner().invoke(app, ["models", "show", "--json"])
    assert result.exit_code == 0, result.output
    shown = json.loads(result.stdout)["decider"]["endpoint"]
    assert "example.test" in shown and "[redacted]" in shown
    for secret in (
        "synthetic-user-secret",
        "synthetic-path-secret",
        "synthetic-query-secret",
        "synthetic-fragment-secret",
    ):
        assert secret not in result.output


def test_global_config_under_symlinked_ancestor(
    environment: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config, root = environment
    link = root / "linked-config"
    link.symlink_to(config.parent.parent, target_is_directory=True)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(link))
    runner = CliRunner()
    assert runner.invoke(app, ["models", "show"]).exit_code == 0
    result = runner.invoke(app, ["models", "set", "--global", "new/model"])
    assert result.exit_code == 0, result.output
    assert yaml.safe_load(config.read_text())["harness"]["model_preferences"] == [
        "new/model"
    ]


def test_finalization_under_symlinked_ancestor_preserves_timeouts(
    environment: tuple[Path, Path],
) -> None:
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    config, root = environment
    link = root / "linked-config"
    link.symlink_to(config.parent.parent, target_is_directory=True)
    state = ContinuationState(
        managed_root=link / "harpia",
        endpoint_url=None,
        model=None,
        detected_harnesses=("OpenCode",),
        compatible_harnesses=("OpenCode",),
        model_preferences=("new/model",),
        compute_target="unknown",
        authorize_config=False,
        provider="none",
    )
    finalize_local_installation(state, staging=True)
    saved = yaml.safe_load(config.read_text())
    assert saved["decider"]["connect_timeout_seconds"] == 7
    assert saved["decider"]["request_timeout_seconds"] == 31
    assert saved["harness"]["model_preferences"] == ["new/model"]


def test_stale_global_expected_bytes_preserves_competing_write(
    environment: tuple[Path, Path],
) -> None:
    config, _ = environment
    original = config.read_bytes()
    document = yaml.safe_load(original)
    competing = original + b"\n# competing change\n"
    config.write_bytes(competing)
    module = importlib.import_module("harpia.config.global_config")
    with pytest.raises(ValueError, match="changed"):
        module.save_global_config(document, config, expected_bytes=original)
    assert config.read_bytes() == competing
    assert list(config.parent.iterdir()) == [config]


def test_global_conflict_after_temporary_validation(
    environment: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config, _ = environment
    original = config.read_bytes()
    document = yaml.safe_load(original)
    competing = original + b"\n# competing change\n"
    module = importlib.import_module("harpia.config.global_config")
    load = module.load_global_config

    def competing_write(path: Path):
        validated = load(path)
        config.write_bytes(competing)
        return validated

    monkeypatch.setattr(module, "load_global_config", competing_write)
    with pytest.raises(ValueError, match="changed"):
        module.save_global_config(document, config, expected_bytes=original)
    assert config.read_bytes() == competing
    assert list(config.parent.iterdir()) == [config]


@pytest.mark.parametrize("incomplete", [False, True])
def test_local_write_failure_reports_only_safe_recovery_paths(
    environment: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
    incomplete: bool,
) -> None:
    _, root = environment
    metadata = root / ".harpia" / "project.yml"
    metadata.parent.mkdir()
    project = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("demo"),
        project=ProjectInfo(name="demo"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
    )
    metadata.write_text(yaml.safe_dump(project.model_dump(mode="json")))
    before = metadata.read_bytes()
    module = importlib.import_module("harpia.engine.use_cases.model_configuration")

    def fail_write(plan):
        paths = (metadata, root.parent / "synthetic-secret") if incomplete else ()
        raise ProjectWriteError("synthetic-secret", recovery_paths=paths)

    monkeypatch.setattr(module, "write_project_files", fail_write)
    result = CliRunner().invoke(app, ["models", "set", "--local", "new/model"])
    assert result.exit_code == 1
    assert "synthetic-secret" not in result.output and str(root) not in result.output
    if incomplete:
        assert "rollback incomplete" in result.output.lower()
        assert ".harpia/project.yml" in result.output
    else:
        assert "rollback incomplete" not in result.output.lower()
        assert "Unable to process model configuration." in result.output
    assert metadata.read_bytes() == before
