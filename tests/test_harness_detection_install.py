from pathlib import Path

from harpia.install.harness_detection import detect_available_harnesses


def test_detection_uses_adapter_availability_in_supported_order(
    tmp_path: Path, monkeypatch
):
    monkeypatch.setenv("PATH", str(tmp_path))
    for name in ("codex", "claude"):
        executable = tmp_path / name
        executable.write_text("#!/bin/sh\nexit 0\n")
        executable.chmod(0o755)

    assert detect_available_harnesses(home=tmp_path) == ("Codex", "Claude Code")


def test_incompatible_opencode_is_excluded_but_other_harnesses_remain(
    tmp_path: Path, monkeypatch
):
    from harpia.install.contracts import CommandResult
    from harpia.install.harness_detection import detect_compatible_harnesses

    monkeypatch.setenv("PATH", str(tmp_path))
    for name in ("opencode", "codex"):
        executable = tmp_path / name
        executable.write_text("#!/bin/sh\nexit 0\n")
        executable.chmod(0o755)

    class Runner:
        def run(self, args, **kwargs):
            return CommandResult(0, "opencode 1.0.0")

    result = detect_compatible_harnesses(Runner(), home=tmp_path)
    assert result.available == ("OpenCode", "Codex")
    assert result.compatible == ("Codex",)
    assert "OpenCode" in result.diagnostics[0]


def test_registration_continues_after_failure_and_preserves_outcomes(tmp_path: Path):
    from harpia.adapters.harness.registration import (
        McpServerDefinition,
        RegistrationResult,
    )
    from harpia.install.registration import register_harnesses

    class Adapter:
        def __init__(self, name, status):
            self.name, self.status = name, status
            self.target = tmp_path / name

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                self.name,
                "user",
                "harpia",
                self.status,
                {},
                self.target,
                owned=self.status == "completed",
            )

    adapters = {
        "Codex": Adapter("Codex", "failed"),
        "Claude Code": Adapter("Claude Code", "completed"),
    }
    results = register_harnesses(adapters, McpServerDefinition("harpia", ("command",)))
    assert [(item.harness, item.status) for item in results] == [
        ("Codex", "failed"),
        ("Claude Code", "completed"),
    ]


def test_global_config_records_availability_separately_from_registration():
    from harpia.config.global_config import GlobalConfig

    config = GlobalConfig.model_validate(
        {
            "schema_version": 1,
            "decider": {
                "provider": "none",
                "endpoint_url": None,
                "model": None,
                "connect_timeout_seconds": 5,
                "request_timeout_seconds": 120,
                "compute_target": "unknown",
            },
            "harness": {
                "model_preferences": ["model-a"],
                "detected": ["Codex", "Claude Code"],
                "compatible": ["Codex", "Claude Code"],
                "registered": ["Claude Code"],
            },
        }
    )
    assert config.harness.detected == ["Codex", "Claude Code"]
    assert config.harness.registered == ["Claude Code"]
    assert config.harness.model_preferences == ["model-a"]


def test_continuation_carries_detection_without_global_selection(tmp_path: Path):
    from harpia.install.continuation_state import ContinuationState

    state = ContinuationState(
        managed_root=tmp_path,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex", "OpenCode"),
        compatible_harnesses=("Codex",),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="none",
    )
    assert ContinuationState.from_mapping(state.as_mapping()) == state


def test_staging_configuration_records_detected_without_registration(tmp_path: Path):
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    state = ContinuationState(
        managed_root=tmp_path,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex",),
        compatible_harnesses=("Codex",),
        model_preferences=("model-a",),
        compute_target="unknown",
        authorize_config=True,
        provider="none",
    )
    finalize_local_installation(state, staging=True)
    config = load_global_config(tmp_path / "config.yml")
    assert config.harness.detected == ["Codex"]
    assert config.harness.registered == []


def test_finalization_persists_only_successful_registrations(
    tmp_path: Path, monkeypatch
):
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.config.global_config import load_global_config
    from harpia.install import continuation
    from harpia.install.continuation_state import ContinuationState

    state = ContinuationState(
        managed_root=tmp_path,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex", "Claude Code"),
        compatible_harnesses=("Codex", "Claude Code"),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="none",
    )

    def register(*args, **kwargs):
        return (), (
            RegistrationResult("Codex", "user", "harpia", "failed", {}),
            RegistrationResult(
                "Claude Code", "user", "harpia", "completed", {}, owned=True
            ),
        )

    monkeypatch.setattr(continuation, "register_installation", register)
    continuation.finalize_installation(state)
    config = load_global_config(tmp_path / "config.yml")
    assert config.harness.detected == ["Codex", "Claude Code"]
    assert config.harness.registered == ["Claude Code"]


def test_installation_registers_only_compatible_and_keeps_partial_success(
    tmp_path: Path, monkeypatch
):
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration

    monkeypatch.setenv("HOME", str(tmp_path))

    class Adapter:
        def __init__(self, name, status):
            self.name, self.status = name, status
            self.target = tmp_path / (name + ".json")

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                self.name,
                "user",
                "harpia",
                self.status,
                {},
                self.target,
                owned=self.status == "completed",
            )

    adapters = {
        "Codex": Adapter("Codex", "failed"),
        "Claude Code": Adapter("Claude Code", "completed"),
        "OpenCode": Adapter("OpenCode", "completed"),
    }
    monkeypatch.setattr(registration, "supported_adapters", lambda **kwargs: adapters)
    warnings, results = registration.register_installation(
        tmp_path / "harpia-mcp", b"harpia", b"mcp", harnesses=("Codex", "Claude Code")
    )
    assert [(item.harness, item.status) for item in results] == [
        ("Codex", "failed"),
        ("Claude Code", "completed"),
    ]
    assert any("Codex" in warning for warning in warnings)


def test_detection_without_harnesses_gives_supported_guidance(
    tmp_path: Path, monkeypatch
):
    import pytest

    from harpia.install.contracts import RealInstallError
    from harpia.install.harness_detection import require_compatible_harnesses

    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(RealInstallError, match="OpenCode.*Codex.*Claude Code"):
        require_compatible_harnesses(object(), home=tmp_path)


def test_continuation_protocol_accepts_partial_failure(tmp_path: Path):
    import json

    from harpia.install.contracts import CommandResult
    from harpia.install.staging import _read_continuation

    for name in (".venv/bin/python", "config.yml", "bin/harpia", "bin/harpia-mcp"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fake")
    command = str(tmp_path / "bin/harpia-mcp")
    payload = {
        "status": "completed",
        "warnings": [],
        "registrations": [
            {
                "harness": "Codex",
                "scope": "user",
                "name": "harpia",
                "status": "failed",
                "definition": {"command": command, "args": []},
                "target": str(tmp_path / "config.toml"),
                "message": "failed",
                "owned": False,
            },
            {
                "harness": "Claude Code",
                "scope": "user",
                "name": "harpia",
                "status": "completed",
                "definition": {"type": "stdio", "command": command, "args": []},
                "target": str(tmp_path / ".claude.json"),
                "message": "",
                "owned": True,
            },
        ],
    }
    _, registrations = _read_continuation(
        CommandResult(0, json.dumps(payload)),
        tmp_path,
        staging=False,
        compatible_harnesses=("Codex", "Claude Code"),
    )
    assert [item.status for item in registrations] == ["failed", "completed"]


def test_failed_registration_restores_previous_bytes_before_continuing(tmp_path: Path):
    from harpia.adapters.harness.registration import (
        McpServerDefinition,
        RegistrationResult,
    )
    from harpia.install.registration import register_harnesses

    target = tmp_path / "config.toml"
    target.write_bytes(b"original")

    class FailedAdapter:
        def __init__(self):
            self.target = target

        def register(self, server, *, previously_owned):
            self.target.write_bytes(b"partial")
            return RegistrationResult("Codex", "user", "harpia", "failed", {}, target)

    results = register_harnesses(
        {"Codex": FailedAdapter()}, McpServerDefinition("harpia", ("command",))
    )
    assert results[0].status == "failed"
    assert target.read_bytes() == b"original"


def test_registration_exception_restores_prior_state(tmp_path: Path):
    import pytest

    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install.registration import register_harnesses

    target = tmp_path / "config.toml"
    target.write_bytes(b"original")

    class BrokenAdapter:
        def __init__(self):
            self.target = target

        def register(self, server, *, previously_owned):
            self.target.write_bytes(b"partial")
            raise RuntimeError("write failed")

    with pytest.raises(RuntimeError, match="write failed"):
        register_harnesses(
            {"Codex": BrokenAdapter()}, McpServerDefinition("harpia", ("command",))
        )
    assert target.read_bytes() == b"original"


def test_real_file_adapters_persist_partial_failure(tmp_path: Path, monkeypatch):
    from harpia.adapters.harness.claude_code import ClaudeCodeAdapter
    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.config.global_config import load_global_config
    from harpia.install import continuation, registration
    from harpia.install.continuation_state import ContinuationState

    home = tmp_path / "home"
    home.mkdir()
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("codex", "claude"):
        exe = bin_dir / name
        exe.write_text("#!/bin/sh\nexit 0\n")
        exe.chmod(0o755)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("PATH", str(bin_dir))
    codex = home / ".codex" / "config.toml"
    codex.parent.mkdir()
    codex.write_text("[mcp_servers\ninvalid")
    adapters = {
        "Codex": CodexAdapter(home=home),
        "Claude Code": ClaudeCodeAdapter(home=home),
    }
    monkeypatch.setattr(registration, "supported_adapters", lambda **kwargs: adapters)
    root = tmp_path / "managed"
    root.mkdir()
    state = ContinuationState(
        managed_root=root,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex", "Claude Code"),
        compatible_harnesses=("Codex", "Claude Code"),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="none",
    )
    warnings, results = continuation.finalize_installation(state)
    assert [item.harness for item in results] == ["Codex", "Claude Code"]
    assert results[0].status != "completed"
    assert results[1].status == "completed" and results[1].owned
    assert codex.read_text() == "[mcp_servers\ninvalid"
    assert "Codex" in warnings[0]
    assert load_global_config(root / "config.yml").harness.registered == ["Claude Code"]


def test_registration_exception_is_reported_and_next_harness_runs(tmp_path: Path):
    from harpia.adapters.harness.registration import (
        McpServerDefinition,
        RegistrationResult,
    )
    from harpia.install.registration import register_harnesses

    class Adapter:
        def __init__(self, name, fails):
            self.name, self.fails = name, fails
            self.target = tmp_path / name

        def definition(self, server):
            return {"command": server.command[0], "args": []}

        def register(self, server, *, previously_owned):
            if self.fails:
                self.target.write_text("partial")
                raise OSError("registration failed")
            return RegistrationResult(
                self.name,
                "user",
                "harpia",
                "completed",
                self.definition(server),
                self.target,
                owned=True,
            )

    results = register_harnesses(
        {"Codex": Adapter("Codex", True), "Claude Code": Adapter("Claude Code", False)},
        McpServerDefinition("harpia", ("command",)),
    )
    assert [item.status for item in results] == ["failed", "completed"]
    assert not (tmp_path / "Codex").exists()


def test_unsafe_harness_target_is_reported_without_blocking_others(tmp_path: Path):
    from harpia.adapters.harness.registration import (
        McpServerDefinition,
        RegistrationResult,
    )
    from harpia.install.registration import register_harnesses

    class Adapter:
        def __init__(self, name, target):
            self.target = target
            self.name = name

        def definition(self, server):
            return {"command": server.command[0], "args": []}

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                self.name,
                "user",
                "harpia",
                "completed",
                self.definition(server),
                self.target,
                owned=True,
            )

    unsafe = tmp_path / "unsafe"
    unsafe.mkdir()
    results = register_harnesses(
        {
            "Codex": Adapter("Codex", unsafe),
            "Claude Code": Adapter("Claude Code", tmp_path / "safe"),
        },
        McpServerDefinition("harpia", ("command",)),
    )
    assert [item.status for item in results] == ["failed", "completed"]
    assert unsafe.is_dir()


def test_configuration_distinguishes_incompatible_from_registration_failure():
    from harpia.config.global_config import GlobalConfig

    config = GlobalConfig.model_validate(
        {
            "schema_version": 1,
            "decider": {
                "provider": "none",
                "endpoint_url": None,
                "model": None,
                "connect_timeout_seconds": 5,
                "request_timeout_seconds": 120,
                "compute_target": "unknown",
            },
            "harness": {
                "model_preferences": [],
                "detected": ["OpenCode", "Codex", "Claude Code"],
                "compatible": ["Codex", "Claude Code"],
                "registered": ["Claude Code"],
            },
        }
    )
    assert set(config.harness.detected) - set(config.harness.compatible) == {"OpenCode"}
    assert set(config.harness.compatible) - set(config.harness.registered) == {"Codex"}


def test_installer_preview_describes_detection_not_selection(capsys):
    from harpia.install.cli import main

    assert main(["--dry-run"]) == 0
    output = capsys.readouterr().out
    assert "detects supported harnesses" in output
    assert "Select OpenCode" not in output


def test_all_registration_failures_are_reported(tmp_path: Path, monkeypatch):
    import pytest

    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration

    monkeypatch.setenv("HOME", str(tmp_path))

    class Adapter:
        target = tmp_path / "config.toml"

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                "Codex",
                "user",
                "harpia",
                "failed",
                {},
                self.target,
                message="fixture failure",
            )

    monkeypatch.setattr(
        registration, "supported_adapters", lambda **kwargs: {"Codex": Adapter()}
    )
    with pytest.raises(RuntimeError, match="Codex.*fixture failure"):
        registration.register_installation(
            tmp_path / "mcp", b"cli", b"mcp", harnesses=("Codex",)
        )


def test_symlink_parent_is_not_rewritten_on_rejection(tmp_path):
    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install.registration import register_harnesses

    home = tmp_path / "home"
    home.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    target = outside / "config.toml"
    target.write_bytes(b"original")
    (home / ".codex").symlink_to(outside, target_is_directory=True)
    before = target.stat().st_mtime_ns
    (result,) = register_harnesses(
        {"Codex": CodexAdapter(home=home)}, McpServerDefinition("harpia", ("command",))
    )
    assert result.status == "failed"
    assert target.read_bytes() == b"original"
    assert target.stat().st_mtime_ns == before


def test_operational_exception_recovers_and_continues(tmp_path):
    import subprocess

    from harpia.adapters.harness.registration import (
        McpServerDefinition,
        RegistrationResult,
    )
    from harpia.install.registration import register_harnesses

    class Adapter:
        def __init__(self, name):
            self.name = name
            self.target = tmp_path / name

        def definition(self, server):
            return {}

        def register(self, server, *, previously_owned):
            self.target.write_text("partial" if self.name == "Codex" else "success")
            if self.name == "Codex":
                raise subprocess.SubprocessError("secret detail")
            return RegistrationResult(
                self.name, "user", "harpia", "completed", {}, self.target, owned=True
            )

    results = register_harnesses(
        {n: Adapter(n) for n in ("Codex", "Claude Code")},
        McpServerDefinition("harpia", ("command",)),
    )
    assert [r.status for r in results] == ["failed", "completed"]
    assert "secret detail" not in results[0].message
    assert not (tmp_path / "Codex").exists()
    assert (tmp_path / "Claude Code").read_text() == "success"


def test_duplicate_compatible_rejected():
    import pytest
    from pydantic import ValidationError

    from harpia.config.global_config import HarnessSettings

    with pytest.raises(ValidationError):
        HarnessSettings(
            detected=["Codex"],
            compatible=["Codex", "Codex"],
            registered=[],
            model_preferences=[],
        )


def test_install_request_rejects_obsolete_harness(tmp_path):
    import pytest

    from harpia.install.contracts import InstallRequest

    with pytest.raises(ValueError, match="harness"):
        InstallRequest(tmp_path, tmp_path / "managed", harness="Codex")


def test_operational_failure_with_incomplete_recovery_stops(tmp_path, monkeypatch):
    import subprocess

    import pytest

    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install import registration

    class Adapter:
        target = tmp_path / "config"

        def register(self, server, *, previously_owned):
            self.target.write_text("partial")
            raise subprocess.SubprocessError("private")

    def fail_restore(snapshots):
        raise OSError("rollback incomplete")

    monkeypatch.setattr(registration, "_restore_targets", fail_restore)
    with pytest.raises(OSError, match="rollback incomplete"):
        registration.register_harnesses(
            {"Codex": Adapter()}, McpServerDefinition("harpia", ("command",))
        )
    assert Adapter.target.read_text() == "partial"


def test_installer_reports_surviving_nonregular_registration(tmp_path):
    import subprocess

    import pytest

    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install.registration import register_harnesses

    class Adapter:
        target = tmp_path / "config"

        def register(self, server, *, previously_owned):
            self.target.mkdir()
            (self.target / "partial").write_text("keep")
            raise subprocess.SubprocessError("failed")

    with pytest.raises(OSError, match="rollback verification failed"):
        register_harnesses(
            {"Codex": Adapter()}, McpServerDefinition("harpia", ("command",))
        )
    assert (Adapter.target / "partial").read_text() == "keep"


def test_registration_warnings_distinguish_outcomes(tmp_path, monkeypatch):
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration

    monkeypatch.setenv("HOME", str(tmp_path))

    class Adapter:
        def __init__(self, name, status):
            self.name, self.status = name, status
            self.target = tmp_path / (name + ".json")

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                self.name,
                "user",
                "harpia",
                self.status,
                {},
                self.target,
                owned=self.status == "completed",
            )

    adapters = {
        name: Adapter(name, status)
        for name, status in (
            ("Codex", "skipped"),
            ("Claude Code", "preserved"),
            ("OpenCode", "completed"),
        )
    }
    monkeypatch.setattr(registration, "supported_adapters", lambda **kwargs: adapters)
    warnings, _ = registration.register_installation(
        tmp_path / "mcp", b"cli", b"mcp", harnesses=tuple(adapters)
    )
    assert any("Codex MCP registration skipped:" in item for item in warnings)
    assert any("Claude Code MCP registration preserved:" in item for item in warnings)


def test_installation_rollback_does_not_touch_symlinked_harness_parent(
    tmp_path, monkeypatch
):
    import os

    import pytest

    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    outside = tmp_path / "outside"
    outside.mkdir()
    target = outside / "config.toml"
    target.write_bytes(b"unchanged")
    os.utime(target, ns=(1000000000, 1000000000))
    (home / ".codex").symlink_to(outside, target_is_directory=True)

    class Failed:
        target = home / "failed.json"

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                "Claude Code", "user", "harpia", "failed", {}, self.target
            )

    adapters = {"Codex": CodexAdapter(home=home), "Claude Code": Failed()}
    monkeypatch.setattr(registration, "supported_adapters", lambda **kwargs: adapters)
    for selected in (("Codex",), ("Claude Code",)):
        with pytest.raises(RuntimeError, match="No harness registration succeeded"):
            registration.register_installation(
                tmp_path / "mcp", b"cli", b"mcp", harnesses=selected
            )
        assert target.read_bytes() == b"unchanged"
        assert target.stat().st_mtime_ns == 1000000000


def test_real_codex_unrepresentable_table_does_not_block_claude(tmp_path, monkeypatch):
    from harpia.adapters.harness.claude_code import ClaudeCodeAdapter
    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.install import registration

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name in ("codex", "claude"):
        executable = bin_dir / name
        executable.write_text("#!/bin/sh\nexit 0\n")
        executable.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir))
    target = home / ".codex" / "config.toml"
    target.parent.mkdir()
    original = b'[mcp_servers."harpia"]\ncommand = "old"\n'
    target.write_bytes(original)
    adapters = {
        "Codex": CodexAdapter(home=home),
        "Claude Code": ClaudeCodeAdapter(home=home),
    }
    monkeypatch.setattr(registration, "supported_adapters", lambda **kwargs: adapters)
    warnings, results = registration.register_installation(
        tmp_path / "harpia-mcp", b"cli", b"mcp", harnesses=tuple(adapters)
    )
    assert [r.status for r in results] == ["failed", "completed"]
    assert results[1].owned and (home / ".claude.json").is_file()
    assert target.read_bytes() == original
    assert "could not be located uniquely" not in str(warnings)


def test_codex_programming_value_error_remains_explicit(tmp_path, monkeypatch):
    import pytest

    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install.registration import register_harnesses

    adapter = CodexAdapter(home=tmp_path)

    def broken(*args, **kwargs):
        raise ValueError("Codex ownership table could not be located uniquely")

    monkeypatch.setattr(adapter, "register", broken)
    with pytest.raises(ValueError, match="could not be located uniquely"):
        register_harnesses(
            {"Codex": adapter}, McpServerDefinition("harpia", ("command",))
        )


def test_real_codex_table_failure_reports_incomplete_recovery(tmp_path, monkeypatch):
    import pytest

    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.adapters.harness.registration import McpServerDefinition
    from harpia.install import registration

    target = tmp_path / ".codex" / "config.toml"
    target.parent.mkdir()
    target.write_text('[mcp_servers."harpia"]\ncommand = "old"\n')

    class Later:
        target = tmp_path / "later"

        def register(self, server, *, previously_owned):
            self.target.write_text("should not run")

    def fail_restore(snapshots):
        raise OSError("recovery incomplete")

    monkeypatch.setattr(registration, "_restore_targets", fail_restore)
    with pytest.raises(OSError, match="recovery incomplete"):
        registration.register_harnesses(
            {"Codex": CodexAdapter(home=tmp_path), "Claude Code": Later()},
            McpServerDefinition("harpia", ("command",)),
        )
    assert not Later.target.exists()


def test_codex_table_location_failure_has_specific_value_error_type(tmp_path):
    import pytest

    from harpia.adapters.harness.codex import CodexAdapter, CodexTableLocationError
    from harpia.adapters.harness.registration import McpServerDefinition

    target = tmp_path / ".codex" / "config.toml"
    target.parent.mkdir()
    target.write_text('[mcp_servers."harpia"]\ncommand = "old"\n')
    assert issubclass(CodexTableLocationError, ValueError)
    with pytest.raises(CodexTableLocationError):
        CodexAdapter(home=tmp_path).register(
            McpServerDefinition("harpia", ("command",))
        )


def test_codex_removal_preserves_unrepresentable_table(tmp_path):
    from harpia.adapters.harness.codex import CodexAdapter
    from harpia.adapters.harness.registration import RegistrationOwnership

    target = tmp_path / ".codex" / "config.toml"
    target.parent.mkdir()
    original = '[mcp_servers."harpia"]\ncommand = "old"\n'
    target.write_text(original)
    ownership = RegistrationOwnership.from_definition(
        harness="Codex", scope="user", name="harpia", definition={"command": "old"}
    )
    result = CodexAdapter(home=tmp_path).remove(ownership)
    assert result.status == "failed"
    assert target.read_text() == original


def test_installation_rollback_preserves_symlinked_launchers(tmp_path, monkeypatch):
    import os

    import pytest

    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration

    for case in ("file", "parent"):
        home = tmp_path / case
        home.mkdir()
        monkeypatch.setenv("HOME", str(home))
        outside = tmp_path / (case + "-outside")
        outside.mkdir()
        target = outside / "harpia"
        target.write_bytes(b"outside")
        os.utime(target, ns=(1000000000, 1000000000))
        local = home / ".local"
        local.mkdir()
        if case == "file":
            (local / "bin").mkdir()
            (local / "bin" / "harpia").symlink_to(target)
        else:
            (local / "bin").symlink_to(outside, target_is_directory=True)

        class Failed:
            target = home / "config"

            def register(self, server, *, previously_owned):
                return RegistrationResult(
                    "Codex", "user", "harpia", "failed", {}, self.target
                )

        monkeypatch.setattr(
            registration, "supported_adapters", lambda **kwargs: {"Codex": Failed()}
        )
        with pytest.raises(RuntimeError, match="No harness registration succeeded"):
            registration.register_installation(
                tmp_path / "mcp", b"cli", b"mcp", harnesses=("Codex",)
            )
        assert target.read_bytes() == b"outside"
        assert target.stat().st_mtime_ns == 1000000000
        assert not (outside / "harpia-mcp").exists()


def test_launcher_rollback_failure_is_reported(tmp_path, monkeypatch):
    import pytest

    from harpia.adapters.harness.registration import RegistrationResult
    from harpia.install import registration
    from harpia.install.paths import launcher_content

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    launcher = home / ".local" / "bin" / "harpia"
    launcher.parent.mkdir(parents=True)
    old_root = tmp_path / "old"
    old = launcher_content(
        old_root / ".venv/bin/python", "harpia.adapters.cli.app", "harpia"
    )
    launcher.write_bytes(old)
    original_write = Path.write_bytes

    def write(path, data):
        if path == launcher and data == old:
            raise OSError("synthetic rollback failure")
        return original_write(path, data)

    monkeypatch.setattr(Path, "write_bytes", write)

    class Failed:
        target = home / "config"

        def register(self, server, *, previously_owned):
            return RegistrationResult(
                "Codex", "user", "harpia", "failed", {}, self.target
            )

    monkeypatch.setattr(
        registration, "supported_adapters", lambda **kwargs: {"Codex": Failed()}
    )
    with pytest.raises(
        RuntimeError, match="rollback failed.*synthetic rollback failure"
    ):
        registration.register_installation(
            tmp_path / "mcp",
            b"new",
            b"mcp",
            previous_root=old_root,
            harnesses=("Codex",),
        )
    assert launcher.read_bytes() == b"new"
    assert not (launcher.parent / "harpia-mcp").exists()
