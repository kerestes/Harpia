import json
from pathlib import Path

import pytest

from harpia.adapters.harness import (
    ClaudeCodeAdapter,
    CodexAdapter,
    McpServerDefinition,
    OpenCodeAdapter,
)


@pytest.mark.parametrize(
    "adapter_type", [OpenCodeAdapter, CodexAdapter, ClaudeCodeAdapter]
)
def test_observation_rejects_conflicts_and_recognizes_exact_configuration(
    tmp_path: Path, adapter_type: type
) -> None:
    adapter = adapter_type(home=tmp_path)
    server = McpServerDefinition("harpia", (str(tmp_path / "managed" / "harpia-mcp"),))
    expected = adapter.definition(server)

    assert adapter.observe_for_reconcile(server).state == "missing"
    adapter.target.parent.mkdir(parents=True, exist_ok=True)
    if adapter_type is CodexAdapter:
        adapter.target.write_text(
            '[mcp_servers.harpia]\ncommand = "other"\nargs = []\n'
        )
    elif adapter_type is OpenCodeAdapter:
        adapter.target.write_text(json.dumps({"mcp": {"servers": {"harpia": None}}}))
    else:
        adapter.target.write_text(json.dumps({"mcpServers": {"harpia": None}}))
    assert adapter.observe_for_reconcile(server).state == "conflicting"

    if adapter_type is CodexAdapter:
        adapter.target.write_text(
            f'[mcp_servers.harpia]\ncommand = "{server.command[0]}"\nargs = []\n'
        )
    elif adapter_type is OpenCodeAdapter:
        adapter.target.write_text(
            json.dumps({"mcp": {"servers": {"harpia": expected}}})
        )
    else:
        adapter.target.write_text(json.dumps({"mcpServers": {"harpia": expected}}))
    assert adapter.observe_for_reconcile(server).state == "exact"


def test_opencode_conflicting_second_layer_is_not_confirmed(tmp_path: Path) -> None:
    adapter = OpenCodeAdapter(home=tmp_path)
    server = McpServerDefinition("harpia", (str(tmp_path / "harpia-mcp"),))
    first, second = adapter.snapshot_targets()
    first.parent.mkdir(parents=True)
    first.write_text(
        json.dumps({"mcp": {"servers": {"harpia": adapter.definition(server)}}})
    )
    second.write_text(json.dumps({"mcp": {"servers": {"harpia": None}}}))

    assert adapter.observe_for_reconcile(server).state == "conflicting"


def test_claude_duplicate_json_keys_are_unverifiable(tmp_path: Path) -> None:
    adapter = ClaudeCodeAdapter(home=tmp_path)
    server = McpServerDefinition("harpia", (str(tmp_path / "harpia-mcp"),))
    adapter.target.write_text('{"mcpServers": {"harpia": null, "harpia": null}}')

    assert adapter.observe_for_reconcile(server).state == "unreadable"


def test_reconcile_registers_once_then_observes_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses
    from harpia.install.paths import launcher_content

    home = tmp_path / "home"
    config = home / ".config" / "harpia"
    config.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    executable_dir = tmp_path / "executables"
    executable_dir.mkdir()
    (executable_dir / "codex").write_text("#!/bin/sh\nexit 0\n")
    (executable_dir / "codex").chmod(0o755)
    monkeypatch.setenv("PATH", str(executable_dir))
    (config / "config.yml").write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 120\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: []\n  compatible: []\n  registered: []\n"
        "  model_preferences: [model-a]\n"
    )
    interpreter = config / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("#!/bin/sh\nexit 0\n")
    interpreter.chmod(0o755)
    launcher = config / "bin" / "harpia-mcp"
    launcher.parent.mkdir()
    launcher.write_bytes(
        launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")
    )
    launcher.chmod(0o755)

    class Interaction:
        def __init__(self) -> None:
            self.questions: list[str] = []

        def status(self, name: str, state: str) -> None:
            pass

        def confirm(self, name: str) -> bool:
            self.questions.append(name)
            return True

    interaction = Interaction()
    first = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert first.exit_code == 0
    assert interaction.questions == ["Codex"]
    assert load_global_config(config / "config.yml").harness.registered == ["Codex"]
    assert load_global_config(config / "config.yml").harness.model_preferences == [
        "model-a"
    ]
    target = home / ".codex" / "config.toml"
    original = target.read_bytes()

    second = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert second.exit_code == 0
    assert interaction.questions == ["Codex"]
    assert target.read_bytes() == original


@pytest.fixture
def scenario(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from harpia.install.paths import launcher_content

    home = tmp_path / "home"
    root = home / ".config" / "harpia"
    root.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    bindir = tmp_path / "executables"
    bindir.mkdir()
    monkeypatch.setenv("PATH", str(bindir))
    (root / "config.yml").write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 120\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: []\n  compatible: []\n  registered: []\n"
        "  model_preferences: [model-a]\n"
    )
    interpreter = root / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("#!/bin/sh\nexit 0\n")
    interpreter.chmod(0o755)
    launcher = root / "bin" / "harpia-mcp"
    launcher.parent.mkdir()
    launcher.write_bytes(
        launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")
    )
    launcher.chmod(0o755)

    def available(name: str, output: str = "") -> None:
        target = bindir / name
        target.write_text(f"#!/bin/sh\nprintf '%s\\n' '{output}'\n")
        target.chmod(0o755)

    return home, root, available


class Answers:
    def __init__(self, *answers: object) -> None:
        self.answers = list(answers)
        self.questions: list[str] = []
        self.states: list[tuple[str, str]] = []

    def status(self, name: str, state: str) -> None:
        self.states.append((name, state))

    def confirm(self, name: str) -> bool:
        self.questions.append(name)
        answer = self.answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return bool(answer)


def test_interrupt_during_global_save_is_reported_as_interruption(
    scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    home, _, available = scenario
    available("codex")
    monkeypatch.setattr(
        harness_reconcile,
        "save_global_config",
        lambda *a, **k: (_ for _ in ()).throw(KeyboardInterrupt()),
    )
    result = harness_reconcile.reconcile_harnesses(
        HarnessReconcileRequest(Answers(True))
    )

    assert result.exit_code == 130
    assert not result.persisted
    assert "external" in " ".join(result.diagnostics).lower()
    assert (home / ".codex" / "config.toml").is_file()


def test_refusal_records_detection_without_registration(scenario) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    interaction = Answers(False)
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    settings = load_global_config(root / "config.yml").harness
    assert result.exit_code == 0
    assert interaction.questions == ["Codex"]
    assert (settings.detected, settings.compatible, settings.registered) == (
        ["Codex"],
        ["Codex"],
        [],
    )
    assert settings.model_preferences == ["model-a"]
    assert not (home / ".codex" / "config.toml").exists()


def test_conflicting_entries_are_preserved_without_consent_prompt(scenario) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    available("claude")
    codex = home / ".codex" / "config.toml"
    codex.parent.mkdir()
    codex.write_text('[mcp_servers.harpia]\ncommand = "/other/harpia-mcp"\nargs = []\n')
    claude = home / ".claude.json"
    claude.write_text('{"mcpServers":{"harpia":null},"secret":"not for output"}')
    originals = (codex.read_bytes(), claude.read_bytes())
    interaction = Answers(True, True)
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert result.exit_code == 1
    assert interaction.questions == []
    assert (codex.read_bytes(), claude.read_bytes()) == originals
    assert load_global_config(root / "config.yml").harness.registered == []
    assert "secret" not in repr(result)


def test_invalid_launcher_stops_approved_registration(scenario) -> None:
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    (root / "bin" / "harpia-mcp").write_text("foreign launcher")
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == 1
    assert "launcher" in repr(result)
    assert not (home / ".codex" / "config.toml").exists()


def test_incompatible_opencode_and_no_compatible_harness(scenario) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    _, root, available = scenario
    available("opencode", "1.9.9")
    result = reconcile_harnesses(HarnessReconcileRequest(Answers()))
    settings = load_global_config(root / "config.yml").harness
    assert result.exit_code == 1
    assert settings.detected == ["OpenCode"]
    assert settings.compatible == settings.registered == []
    assert "2.1.0" in repr(result)
    assert "No compatible" in repr(result)


def test_interruption_after_success_persists_completed_progress(scenario) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    available("claude")
    interaction = Answers(True, KeyboardInterrupt())
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    settings = load_global_config(root / "config.yml").harness
    assert result.exit_code == 130
    assert result.persisted
    assert settings.detected == settings.compatible == ["Codex", "Claude Code"]
    assert settings.registered == ["Codex"]
    assert (home / ".codex" / "config.toml").is_file()
    assert not (home / ".claude.json").exists()


def test_failed_registration_rolls_back_and_retry_succeeds(
    scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    available("claude")
    original = ClaudeCodeAdapter.register

    def fail(self, server, *, previously_owned=False):
        self.target.write_text('{"mcpServers": {"harpia": "incomplete"}}')
        return RegistrationResult(
            self.harness,
            "user",
            server.name,
            "failed",
            self.definition(server),
            message="secret diagnostic",
        )

    monkeypatch.setattr(ClaudeCodeAdapter, "register", fail)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True, True)))
    assert result.exit_code == 1
    assert "restored" in repr(result)
    assert "secret diagnostic" not in repr(result)
    assert not (home / ".claude.json").exists()
    assert load_global_config(root / "config.yml").harness.registered == ["Codex"]
    monkeypatch.setattr(ClaudeCodeAdapter, "register", original)
    retry = Answers(True)
    result = reconcile_harnesses(HarnessReconcileRequest(retry))
    assert result.exit_code == 0
    assert retry.questions == ["Claude Code"]
    assert load_global_config(root / "config.yml").harness.registered == [
        "Codex",
        "Claude Code",
    ]


def test_save_failure_discloses_external_progress_then_retry_observes(
    scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    home, root, available = scenario
    available("codex")
    save = harness_reconcile.save_global_config

    def fail(*args, **kwargs):
        raise OSError("private configuration")

    monkeypatch.setattr(harness_reconcile, "save_global_config", fail)
    first = harness_reconcile.reconcile_harnesses(
        HarnessReconcileRequest(Answers(True))
    )
    assert first.exit_code == 1
    assert not first.persisted
    assert "external registrations" in repr(first)
    assert "private configuration" not in repr(first)
    assert (home / ".codex" / "config.toml").is_file()
    assert load_global_config(root / "config.yml").harness.registered == []
    monkeypatch.setattr(harness_reconcile, "save_global_config", save)
    retry = Answers()
    second = harness_reconcile.reconcile_harnesses(HarnessReconcileRequest(retry))
    assert second.exit_code == 0
    assert retry.questions == []
    assert load_global_config(root / "config.yml").harness.registered == ["Codex"]


def test_disappearing_harness_does_not_remove_external_configuration(scenario) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    assert reconcile_harnesses(HarnessReconcileRequest(Answers(True))).exit_code == 0
    target = home / ".codex" / "config.toml"
    before = target.read_bytes()
    (home.parent / "executables" / "codex").unlink()
    result = reconcile_harnesses(HarnessReconcileRequest(Answers()))
    assert result.exit_code == 1
    assert target.read_bytes() == before
    settings = load_global_config(root / "config.yml").harness
    assert settings.detected == settings.compatible == settings.registered == []


def test_opencode_uses_fake_runner_and_verifies_both_layers(
    scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("opencode", "2.1.0")
    config = home / ".config" / "opencode" / "opencode.json"
    config.parent.mkdir(parents=True)
    config.write_text('{"theme":"dark"}')
    calls = []

    def fake_registration(self, server):
        calls.append(tuple(server.command))
        config.write_text(
            json.dumps(
                {
                    "theme": "dark",
                    "mcp": {
                        "servers": {
                            "harpia": {"type": "local", "command": list(server.command)}
                        }
                    },
                }
            )
        )
        return True, "", False

    monkeypatch.setattr(OpenCodeAdapter, "_run_registration_command", fake_registration)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == 0
    assert len(calls) == 1
    assert json.loads(config.read_text())["theme"] == "dark"
    assert load_global_config(root / "config.yml").harness.registered == ["OpenCode"]
    before = config.read_bytes()
    result = reconcile_harnesses(HarnessReconcileRequest(Answers()))
    assert result.exit_code == 0
    assert len(calls) == 1
    assert config.read_bytes() == before


def test_opencode_second_layer_conflict_is_never_replaced(scenario) -> None:
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("opencode", "2.2.0")
    adapter = OpenCodeAdapter(home=home)
    first, second = adapter.snapshot_targets()
    first.parent.mkdir(parents=True)
    expected = adapter.definition(
        McpServerDefinition("harpia", (str(root / "bin" / "harpia-mcp"),))
    )
    first.write_text(json.dumps({"mcp": {"servers": {"harpia": expected}}}))
    second.write_text('{"mcp":{"servers":{"harpia":{"type":"remote","url":"secret"}}}}')
    before = (first.read_bytes(), second.read_bytes())
    interaction = Answers(True)
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert result.exit_code == 1
    assert interaction.questions == []
    assert (first.read_bytes(), second.read_bytes()) == before
    assert "secret" not in repr(result)


def test_global_config_conflict_preserves_changed_config_and_external_success(scenario):
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    path = root / "config.yml"

    class ConcurrentChange(Answers):
        def confirm(self, name):
            path.write_text(path.read_text().replace("model-a", "model-b"))
            return True

    result = reconcile_harnesses(HarnessReconcileRequest(ConcurrentChange()))
    assert result.exit_code == 1
    assert not result.persisted
    assert "model-b" in path.read_text()
    assert (home / ".codex" / "config.toml").exists()
    assert "external registrations" in repr(result)


def test_rollback_failure_is_disclosed(scenario, monkeypatch: pytest.MonkeyPatch):
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    _, _, available = scenario
    available("codex")

    def fail(self, server, *, previously_owned=False):
        return RegistrationResult(self.harness, "user", server.name, "failed", {})

    def fail_restore(snapshots):
        raise OSError("private")

    monkeypatch.setattr(CodexAdapter, "register", fail)
    monkeypatch.setattr(harness_reconcile, "_restore_targets", fail_restore)
    result = harness_reconcile.reconcile_harnesses(
        HarnessReconcileRequest(Answers(True))
    )
    assert result.exit_code == 1
    assert "rollback failed" in repr(result)
    assert "private" not in repr(result)


def test_interrupted_registration_restores_then_saves(scenario, monkeypatch):
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")

    def interrupt(self, server, *, previously_owned=False):
        self.target.parent.mkdir(parents=True, exist_ok=True)
        self.target.write_text("partial")
        raise KeyboardInterrupt

    monkeypatch.setattr(CodexAdapter, "register", interrupt)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == 130
    assert result.persisted
    assert not (home / ".codex" / "config.toml").exists()
    assert load_global_config(root / "config.yml").harness.registered == []


@pytest.mark.parametrize("kind", ["directory", "symlink", "fifo"])
@pytest.mark.parametrize("interrupted", [False, True])
def test_nonregular_partial_registration_is_preserved_and_reported(
    scenario, monkeypatch, kind, interrupted
):
    import os

    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, _, available = scenario
    available("codex")
    target = home / ".codex" / "config.toml"
    other = home / "other"
    other.write_text("untouched")

    def fail(self, server, *, previously_owned=False):
        target.parent.mkdir(parents=True, exist_ok=True)
        if kind == "directory":
            target.mkdir()
            (target / "partial").write_text("keep")
        elif kind == "symlink":
            target.symlink_to(other)
        else:
            os.mkfifo(target)
        if interrupted:
            raise KeyboardInterrupt
        return RegistrationResult(self.harness, "user", server.name, "failed", {})

    monkeypatch.setattr(CodexAdapter, "register", fail)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == (130 if interrupted else 1)
    assert result.persisted
    assert "rollback failed" in repr(result)
    assert target.lstat()
    assert other.read_text() == "untouched"
    if kind == "directory":
        assert (target / "partial").read_text() == "keep"
    elif kind == "symlink":
        assert target.is_symlink()


def test_eof_does_not_authorize_second_registration_and_persists(scenario):
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    available("claude")
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True, EOFError())))
    assert result.exit_code == 1
    assert result.persisted
    assert (home / ".codex" / "config.toml").exists()
    assert not (home / ".claude.json").exists()
    assert load_global_config(root / "config.yml").harness.registered == ["Codex"]


def test_observation_failure_does_not_stop_other_harnesses(scenario, monkeypatch):
    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    available("claude")

    def unreadable(self, server):
        raise OSError("private configuration")

    monkeypatch.setattr(CodexAdapter, "observe_for_reconcile", unreadable)
    interaction = Answers(True)
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert result.exit_code == 1
    assert interaction.questions == ["Claude Code"]
    assert (home / ".claude.json").is_file()
    assert load_global_config(root / "config.yml").harness.registered == ["Claude Code"]
    assert "private configuration" not in repr(result)


def test_missing_previously_registered_entry_is_offered_again(scenario):
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, _, available = scenario
    available("codex")
    assert reconcile_harnesses(HarnessReconcileRequest(Answers(True))).exit_code == 0
    target = home / ".codex" / "config.toml"
    target.unlink()
    retry = Answers(True)
    assert reconcile_harnesses(HarnessReconcileRequest(retry)).exit_code == 0
    assert retry.questions == ["Codex"]
    assert target.is_file()


def test_symlinked_harness_configuration_is_preserved(scenario, tmp_path: Path):
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, _, available = scenario
    available("claude")
    other = tmp_path / "foreign.json"
    other.write_text('{"foreign": "keep"}')
    (home / ".claude.json").symlink_to(other)
    interaction = Answers(True)
    result = reconcile_harnesses(HarnessReconcileRequest(interaction))
    assert result.exit_code == 1
    assert interaction.questions == []
    assert (home / ".claude.json").is_symlink()
    assert other.read_text() == '{"foreign": "keep"}'


def test_opencode_failed_registration_restores_both_layers(
    scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, _, available = scenario
    available("opencode", "2.1.0")
    adapter = OpenCodeAdapter(home=home)
    first, second = adapter.snapshot_targets()
    first.parent.mkdir(parents=True)
    first.write_text('{"theme":"keep"}')
    second.write_text('{"layout":"keep"}')
    before = (first.read_bytes(), second.read_bytes())

    def fail_after_writes(self, server):
        first.write_text('{"changed":true}')
        second.write_text('{"changed":true}')
        return False, "private diagnostic", False

    monkeypatch.setattr(OpenCodeAdapter, "_run_registration_command", fail_after_writes)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == 1
    assert "restored" in repr(result)
    assert "private diagnostic" not in repr(result)
    assert (first.read_bytes(), second.read_bytes()) == before


def test_symlinked_managed_launcher_never_authorizes_registration(scenario, tmp_path):
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases.harness_reconcile import reconcile_harnesses

    home, root, available = scenario
    available("codex")
    launcher = root / "bin" / "harpia-mcp"
    other = tmp_path / "external-launcher"
    other.write_bytes(launcher.read_bytes())
    other.chmod(0o755)
    launcher.unlink()
    launcher.symlink_to(other)
    result = reconcile_harnesses(HarnessReconcileRequest(Answers(True)))
    assert result.exit_code == 1
    assert launcher.is_symlink()
    assert not (home / ".codex" / "config.toml").exists()


def test_interrupted_registration_with_failed_rollback_is_disclosed(
    scenario, monkeypatch
):
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    _, _, available = scenario
    available("codex")

    def interrupt(self, server, *, previously_owned=False):
        raise KeyboardInterrupt

    def fail_restore(snapshots):
        raise OSError("private")

    monkeypatch.setattr(CodexAdapter, "register", interrupt)
    monkeypatch.setattr(harness_reconcile, "_restore_targets", fail_restore)
    result = harness_reconcile.reconcile_harnesses(
        HarnessReconcileRequest(Answers(True))
    )
    assert result.exit_code == 130
    assert result.persisted
    assert "rollback failed" in repr(result)
    assert "private" not in repr(result)


@pytest.mark.parametrize(
    "error,exit_code",
    [(KeyboardInterrupt(), 130), (EOFError(), 1), (RuntimeError("private"), 1)],
)
def test_status_failure_keeps_later_verified_registration(
    scenario, monkeypatch, error, exit_code
):
    import yaml

    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    home, root, available = scenario
    available("codex")
    available("claude")
    config_path = root / "config.yml"
    document = yaml.safe_load(config_path.read_text())
    document["harness"].update(
        detected=["Claude Code"], compatible=["Claude Code"], registered=["Claude Code"]
    )
    config_path.write_text(yaml.safe_dump(document))
    server = McpServerDefinition("harpia", (str(root / "bin" / "harpia-mcp"),))
    claude = home / ".claude.json"
    claude.write_text(
        json.dumps(
            {"mcpServers": {"harpia": ClaudeCodeAdapter(home=home).definition(server)}}
        )
    )
    original = claude.read_bytes()
    save = harness_reconcile.save_global_config
    saves = []

    def count_save(*args, **kwargs):
        saves.append(1)
        return save(*args, **kwargs)

    monkeypatch.setattr(harness_reconcile, "save_global_config", count_save)

    class FailingStatus(Answers):
        def status(self, name, state):
            if name == "Codex":
                raise error
            super().status(name, state)

    interaction = FailingStatus()
    result = harness_reconcile.reconcile_harnesses(HarnessReconcileRequest(interaction))
    settings = load_global_config(config_path).harness
    assert result.exit_code == exit_code
    assert result.persisted
    assert saves == [1]
    assert settings.detected == settings.compatible == ["Codex", "Claude Code"]
    assert settings.registered == ["Claude Code"]
    assert settings.model_preferences == ["model-a"]
    assert interaction.questions == []
    assert claude.read_bytes() == original
    assert not (home / ".codex" / "config.toml").exists()
    assert "private" not in repr(result)


@pytest.mark.parametrize(
    "error,exit_code", [(KeyboardInterrupt(), 130), (EOFError(), 1)]
)
def test_interrupt_during_observation_retains_prior_state_without_new_claims(
    scenario, monkeypatch, error, exit_code
):
    import yaml

    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import HarnessReconcileRequest
    from harpia.engine.use_cases import harness_reconcile

    home, root, available = scenario
    available("opencode", "2.1.0")
    available("codex")
    available("claude")
    config_path = root / "config.yml"
    document = yaml.safe_load(config_path.read_text())
    document["harness"].update(
        detected=["Claude Code"], compatible=["Claude Code"], registered=["Claude Code"]
    )
    config_path.write_text(yaml.safe_dump(document))
    server = McpServerDefinition("harpia", (str(root / "bin" / "harpia-mcp"),))
    claude = home / ".claude.json"
    claude.write_text(
        json.dumps(
            {"mcpServers": {"harpia": ClaudeCodeAdapter(home=home).definition(server)}}
        )
    )
    original = claude.read_bytes()
    opencode = OpenCodeAdapter(home=home)
    opencode.target.parent.mkdir(parents=True)
    opencode.target.write_text(
        json.dumps({"mcp": {"servers": {"harpia": opencode.definition(server)}}})
    )
    opencode_before = opencode.target.read_bytes()
    save = harness_reconcile.save_global_config
    saves = []

    def count_save(*args, **kwargs):
        saves.append(1)
        return save(*args, **kwargs)

    def interrupt(self, server):
        raise error

    monkeypatch.setattr(harness_reconcile, "save_global_config", count_save)
    monkeypatch.setattr(CodexAdapter, "observe_for_reconcile", interrupt)
    interaction = Answers()
    result = harness_reconcile.reconcile_harnesses(HarnessReconcileRequest(interaction))
    settings = load_global_config(config_path).harness
    assert result.exit_code == exit_code
    assert result.persisted
    assert saves == [1]
    assert (
        settings.detected
        == settings.compatible
        == settings.registered
        == ["Claude Code"]
    )
    assert settings.model_preferences == ["model-a"]
    assert "unverified" in " ".join(result.diagnostics).lower()
    assert interaction.questions == []
    assert claude.read_bytes() == original
    assert opencode.target.read_bytes() == opencode_before
    assert not (home / ".codex" / "config.toml").exists()
