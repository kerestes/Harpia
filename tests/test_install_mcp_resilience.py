from __future__ import annotations

import json
import shutil
import subprocess
import venv
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace

import pytest

from harpia.adapters.harness import (
    ClaudeCodeAdapter,
    CodexAdapter,
    McpServerDefinition,
    OpenCodeAdapter,
    RegistrationOwnership,
    RegistrationResult,
)
from harpia.install.contracts import CommandResult, OllayaEndpoint, RealInstallError
from harpia.install.installer import (
    AmdGpuDetector,
    GpuInfo,
    IntelGpuDetector,
    LocalGpuDetector,
    NvidiaGpuDetector,
    compute_target,
)
from harpia.install.staging import (
    _clean_source_copy,
    _managed_environment,
    _print_managed_package_check,
    _run_package_command,
)


def _managed_package_origin_result(args: Sequence[str]) -> CommandResult | None:
    """Return the synthetic installed-package provenance for staging fakes."""

    if (
        len(args) >= 3
        and args[1] == "-c"
        and "find_spec('harpia')" in args[2]
    ):
        purelib = "/managed/site-packages"
        return CommandResult(
            0,
            json.dumps(
                {
                    "origin": f"{purelib}/harpia/__init__.py",
                    "purelib": purelib,
                }
            ),
        )
    return None


def test_compute_target_distinguishes_loopback_remote_and_detection_failure() -> None:
    local = OllayaEndpoint.from_url("http://localhost:11435")
    remote = OllayaEndpoint.from_url("https://ollaya.example.test")

    assert compute_target(local, GpuInfo(False, "CPU")) == "cpu"
    assert compute_target(local, GpuInfo(True, "GPU")) == "gpu"
    assert (
        compute_target(local, GpuInfo(False, "failed", detection_failed=True))
        == "unknown"
    )
    assert compute_target(remote, GpuInfo(True, "must not be queried")) == "remote"


def test_managed_environment_removes_checkout_python_import_overrides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PYTHONPATH", "/checkout/src")
    monkeypatch.setenv("PYTHONHOME", "/unexpected/python")

    environment = _managed_environment()

    assert "PYTHONPATH" not in environment
    assert "PYTHONHOME" not in environment
    assert environment["PYTHONNOUSERSITE"] == "1"


def test_package_command_uses_clean_managed_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("PYTHONPATH", "/checkout/src")
    captured: dict[str, object] = {}

    class Runner:
        def run(self, args, **kwargs):
            del args
            captured.update(kwargs)
            return CommandResult(0)

    _run_package_command(
        Runner(),
        ("/managed/bin/python", "-c", "import harpia"),
        cwd=tmp_path,
        failure="package command failed",
    )

    environment = captured["env"]
    assert isinstance(environment, dict)
    assert "PYTHONPATH" not in environment
    assert environment["PYTHONNOUSERSITE"] == "1"


@pytest.mark.parametrize(
    ("child_output", "expected"),
    [
        ("PACKAGE_PRESENT_IN_VENV:/managed/site-packages/harpia/__init__.py", "here"),
        (
            "PACKAGE_PRESENT_OUTSIDE_VENV:/checkout/src/harpia/__init__.py "
            "expected=/managed/site-packages",
            "not here",
        ),
        ("PACKAGE_NOT_PRESENT", "not here"),
    ],
)
def test_package_checkpoint_reports_managed_venv_presence(
    capsys: pytest.CaptureFixture[str],
    child_output: str,
    expected: str,
    tmp_path: Path,
) -> None:
    class Runner:
        def run(self, args, **kwargs):
            del args, kwargs
            return CommandResult(0, stdout=child_output)

    _print_managed_package_check(
        Runner(),
        tmp_path / "python",
        checkpoint="test",
        cwd=tmp_path,
    )

    assert expected in capsys.readouterr().out


def test_vendor_detectors_use_inspection_only() -> None:
    class Runner:
        def __init__(self, results: dict[str, CommandResult]) -> None:
            self.results = results
            self.calls: list[tuple[str, ...]] = []

        def run(self, args, **kwargs):
            del kwargs
            command = tuple(args)
            self.calls.append(command)
            return self.results[command[0]]

    nvidia_runner = Runner({"nvidia-smi": CommandResult(0, "RTX, 8192\n")})
    assert NvidiaGpuDetector(nvidia_runner).detect().available
    amd_runner = Runner({"rocm-smi": CommandResult(0, "GPU 0\n")})
    assert AmdGpuDetector(amd_runner).detect().available
    intel_runner = Runner({"xpu-smi": CommandResult(0, "Device 0\n")})
    assert IntelGpuDetector(intel_runner).detect().available
    assert all("install" not in call for call in nvidia_runner.calls)
    assert all("install" not in call for call in amd_runner.calls)
    assert all("install" not in call for call in intel_runner.calls)


def test_local_detector_reports_unknown_when_a_probe_fails() -> None:
    class BrokenRunner:
        def run(self, args, **kwargs):
            del args, kwargs
            raise RuntimeError("probe failed")

    result = LocalGpuDetector(BrokenRunner()).detect()
    assert result == GpuInfo(False, "Local GPU detection failed", detection_failed=True)


def test_local_detector_exercises_failure_before_success_vendor_order() -> None:
    class Runner:
        def __init__(self) -> None:
            self.calls: list[tuple[str, ...]] = []

        def run(self, args, **kwargs):
            del kwargs
            call = tuple(args)
            self.calls.append(call)
            if call[0] == "nvidia-smi":
                return CommandResult(1, stderr="probe failed")
            if call[0] == "rocm-smi":
                return CommandResult(0, stdout="GPU 0\n")
            raise AssertionError(f"unexpected probe: {call}")

    runner = Runner()
    result = LocalGpuDetector(runner).detect()

    assert result.available
    assert [call[0] for call in runner.calls] == ["nvidia-smi", "rocm-smi"]


def test_opencode_new_registration_omits_protocol_and_preserves_explicit_mode(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"mcp": {"servers": {}}}), encoding="utf-8")

    def register(args, **kwargs):
        del args, kwargs
        target.write_text(
            json.dumps(
                {
                    "mcp": {
                        "servers": {
                            "harpia": {"type": "local", "command": ["harpia-mcp"]}
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    adapter = OpenCodeAdapter(home=home, command_runner=register)
    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))
    assert result.status == "completed"
    assert (
        json.loads(target.read_text())["mcp"]["servers"]["harpia"]["protocol"]
        == "2026-07-28"
    )

    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["harpia-mcp"],
                            "protocol": "legacy",
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    preserved = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))
    assert preserved.status == "completed"
    assert (
        json.loads(target.read_text())["mcp"]["servers"]["harpia"]["protocol"]
        == "2026-07-28"
    )


def test_opencode_retries_only_protocol_negotiation_failure(tmp_path: Path) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    calls: list[list[str]] = []

    def retry(args, **kwargs):
        del kwargs
        calls.append(args)
        if len(calls) == 1:
            return SimpleNamespace(
                returncode=1, stdout="", stderr="protocol negotiation failed"
            )
        target.write_text(
            '{"mcp":{"servers":{"harpia":{"type":"local","command":["harpia-mcp"]}}}}',
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(home=home, command_runner=retry).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )
    assert result.status == "completed"
    assert len(calls) == 2
    assert calls[1] == calls[0]
    assert "--protocol" not in calls[1]
    assert (
        json.loads(target.read_text())["mcp"]["servers"]["harpia"]["protocol"]
        == "2026-07-28"
    )


def test_clean_source_copy_excludes_generated_install_artifacts(tmp_path: Path) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    for name in ("build", "dist", "demo.egg-info", ".venv"):
        (repository / name).mkdir()
        (repository / name / "stale").write_text("stale", encoding="utf-8")
    (repository / "src").mkdir()
    (repository / "src" / "current.py").write_text("current", encoding="utf-8")
    destination = tmp_path / "copy"

    _clean_source_copy(repository, destination)

    assert (destination / "src" / "current.py").read_text() == "current"
    assert not (destination / "build").exists()
    assert not (destination / "dist").exists()
    assert not (destination / "demo.egg-info").exists()
    assert not (destination / ".venv").exists()


def _api_response(payload: dict[str, object]) -> str:
    return json.dumps({
        "location": {"directory": str(Path.cwd())},
        "data": payload["data"],
    })


def test_selected_harness_health_uses_bounded_native_command(tmp_path: Path) -> None:
    calls: list[tuple[list[str], float]] = []

    def health(args, *, timeout, **kwargs):
        del kwargs
        calls.append((args, timeout))
        return SimpleNamespace(returncode=0, stdout=_api_response({"data": [{"name": "harpia", "status": {"status": "connected"}, "integrationID": "local"}]}), stderr="")  # noqa: E501

    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}
                }
            }
        ),
        encoding="utf-8",
    )
    adapter = OpenCodeAdapter(home=home, health_runner=health)
    assert adapter.verify_health() == (True, "")
    assert calls == [(["opencode", "api", "mcp.list", "--param", f"location[directory]={Path.cwd()}"], 30.0)]  # noqa: E501


def test_selected_harness_health_fails_closed_on_missing_cli(tmp_path: Path) -> None:
    def missing(args, **kwargs):
        del args, kwargs
        raise FileNotFoundError("not installed")

    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"mcp": {"servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}}}))  # noqa: E501
    adapter = OpenCodeAdapter(home=home, health_runner=missing)
    healthy, message = adapter.verify_health()
    assert not healthy
    assert message == "OpenCode MCP API health check unavailable"


def test_native_health_commands_are_harness_specific(tmp_path: Path) -> None:
    expected = (
        (CodexAdapter, ["codex", "mcp", "list"]),
        (ClaudeCodeAdapter, ["claude", "mcp", "get", "harpia"]),
    )
    for adapter_type, command in expected:
        calls: list[list[str]] = []

        def make_health(record: list[list[str]]):
            def health(args, **kwargs):
                del kwargs
                record.append(args)
                return SimpleNamespace(
                    returncode=0, stdout="harpia connected", stderr=""
                )

            return health

        home = tmp_path / adapter_type.__name__
        adapter = adapter_type(home=home, health_runner=make_health(calls))
        adapter.target.parent.mkdir(parents=True, exist_ok=True)
        if adapter_type is CodexAdapter:
            adapter.target.write_text(
                '[mcp_servers.harpia]\ncommand = "harpia-mcp"\nargs = []\n',
                encoding="utf-8",
            )
        else:
            adapter.target.write_text(
                json.dumps(
                    {
                        "mcpServers": {
                            "harpia": {
                                "type": "stdio",
                                "command": "harpia-mcp",
                                "args": [],
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
        assert adapter.verify_health() == (True, "")
        assert calls == [command]


def test_clean_copy_cannot_mix_stale_generated_module_with_current_source(
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    current = repository / "src" / "harpia" / "adapters" / "mcp"
    stale = repository / "build" / "lib" / "harpia" / "adapters" / "mcp"
    current.mkdir(parents=True)
    stale.mkdir(parents=True)
    (current / "server.py").write_text("CURRENT_MCP", encoding="utf-8")
    (stale / "server.py").write_text("STALE_MCP", encoding="utf-8")
    destination = tmp_path / "copy"

    _clean_source_copy(repository, destination)

    assert (
        destination / "src/harpia/adapters/mcp/server.py"
    ).read_text() == "CURRENT_MCP"
    assert not (destination / "build/lib/harpia/adapters/mcp/server.py").exists()


def test_package_failure_diagnostic_is_bounded_sanitized_and_redacted() -> None:
    class Runner:
        def run(self, args, *, cwd=None, env=None):
            del args, cwd, env
            return CommandResult(
                1,
                stderr="https://user:secret@example.test/pkg\x1b[31m" + "x" * 5000,
            )

    try:
        _run_package_command(
            Runner(),
            ("python", "-m", "pip"),
            cwd=Path("/tmp"),
            failure="package failed",
        )
    except RealInstallError as exc:
        message = str(exc)
    else:  # pragma: no cover - the assertion above is the behavior under test
        raise AssertionError("package failure did not raise")

    assert "secret" not in message
    assert "\x1b" not in message
    assert len(message) < 1400
    assert "package failed" in message


def test_selected_registration_must_be_completed_and_owned(tmp_path: Path) -> None:
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv/bin/python",
        root / "config.yml",
        root / "bin/harpia",
        root / "bin/harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok", encoding="utf-8")
    registration = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": "preserved",
        "definition": {
            "type": "local",
            "command": [str(root / "bin/harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "kept",
        "owned": False,
    }
    payload = {"status": "completed", "warnings": [], "registrations": [registration]}

    with pytest.raises(ValueError, match="did not register any harness"):
        _read_continuation(
            CommandResult(0, json.dumps(payload)),
            root,
            staging=False,
            compatible_harnesses=("OpenCode",),
        )


def test_opencode_health_requires_named_connected_entry(tmp_path: Path) -> None:
    def health(args, **kwargs):
        del args, kwargs
        return SimpleNamespace(returncode=0, stdout="other connected\n", stderr="")

    adapter = OpenCodeAdapter(home=tmp_path / "home", health_runner=health)
    healthy, message = adapter.verify_health()
    assert not healthy
    assert "harpia" in message.lower()


def test_opencode_snapshot_paths_include_both_json_layers(
    tmp_path: Path, monkeypatch
) -> None:
    from harpia.install.installer import Installer

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(
        "harpia.install.installer.supported_adapters",
        lambda **kwargs: {
            "OpenCode": OpenCodeAdapter(home=home),
        },
    )
    json_path = home / ".config/opencode/opencode.json"
    jsonc_path = home / ".config/opencode/opencode.jsonc"
    json_path.parent.mkdir(parents=True)
    json_path.write_text("{}", encoding="utf-8")
    jsonc_path.write_text("{}", encoding="utf-8")

    snapshots = Installer._snapshot_harness_files()

    assert set(snapshots) == {json_path, jsonc_path}


def test_opencode_generic_failure_is_not_retried_and_keeps_diagnostic(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    calls: list[list[str]] = []

    def failure(args, **kwargs):
        del kwargs
        calls.append(args)
        return SimpleNamespace(
            returncode=1,
            stdout="",
            stderr="transport failed during protocol negotiation",
        )

    result = OpenCodeAdapter(home=home, command_runner=failure).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )
    assert result.status == "failed"
    assert len(calls) == 1
    assert "transport failed" in result.message


def test_local_gpu_success_wins_over_unrelated_vendor_failure() -> None:
    detector = LocalGpuDetector(object())

    class Success:
        def detect(self):
            return GpuInfo(True, "NVIDIA")

    class Failure:
        def detect(self):
            raise RuntimeError("unrelated vendor failure")

    detector._detectors = (Success(), Failure())

    assert detector.detect() == GpuInfo(True, "NVIDIA")


def test_compute_target_values_persist_through_continuation_and_global_yaml(
    tmp_path: Path,
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    for target in ("cpu", "gpu", "remote", "unknown"):
        root = tmp_path / target
        interpreter = root / ".venv/bin/python"
        interpreter.parent.mkdir(parents=True)
        interpreter.write_text("managed", encoding="utf-8")
        state = ContinuationState(
            root,
            "https://ollaya.example.test",
            "model:one",
            ("OpenCode",), ("OpenCode",),
            (),
            target,
            True,
        )
        finalize_local_installation(state, staging=True)
        loaded = load_global_config(root / "config.yml")
        assert loaded.decider.compute_target == target


def test_none_provider_finalizes_explicit_null_decider_configuration(
    tmp_path: Path,
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    root = tmp_path / "managed-none"
    root.mkdir()
    state = ContinuationState(
        root,
        None,
        None,
        ("Codex",), ("Codex",),
        (),
        "unknown",
        True,
        provider="none",
    )

    finalize_local_installation(state, staging=True)

    loaded = load_global_config(root / "config.yml")
    assert loaded.decider.provider == "none"
    assert loaded.decider.endpoint_url is None
    assert loaded.decider.model is None
    assert loaded.decider.compute_target == "unknown"


def test_jev_installation_generates_approved_provider_timeouts(tmp_path: Path) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    root = tmp_path / "managed-jev"
    root.mkdir()
    state = ContinuationState(
        root,
        "https://api.typesafe.ai",
        "jev-model",
        ("Codex",), ("Codex",),
        (),
        "remote",
        True,
        provider="jev",
    )

    finalize_local_installation(state, staging=True)

    loaded = load_global_config(root / "config.yml")
    assert loaded.decider.connect_timeout_seconds == 5
    assert loaded.decider.request_timeout_seconds == 30


def test_ollaya_installation_generates_approved_provider_timeouts(
    tmp_path: Path,
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    root = tmp_path / "managed-ollaya"
    root.mkdir()
    state = ContinuationState(
        root,
        "https://ollaya.example.test",
        "ollaya-model",
        ("Codex",), ("Codex",),
        (),
        "remote",
        True,
    )

    finalize_local_installation(state, staging=True)

    loaded = load_global_config(root / "config.yml")
    assert loaded.decider.connect_timeout_seconds == 5
    assert loaded.decider.request_timeout_seconds == 120


def test_existing_provider_timeouts_are_preserved_during_refinalization(
    tmp_path: Path,
) -> None:
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    root = tmp_path / "managed-existing"
    root.mkdir()
    (root / "config.yml").write_text(
        """\
schema_version: 1
decider:
  endpoint_url: https://api.typesafe.ai
  provider: jev
  model: configured-model
  auth_reference: jev
  connect_timeout_seconds: 17
  request_timeout_seconds: 43
  keep_alive: null
  compute_target: remote
harness:
  detected: [Codex]
  compatible: [Codex]
  registered: [Codex]
  model_preferences: []
""",
        encoding="utf-8",
    )
    state = ContinuationState(
        root,
        "https://api.typesafe.ai",
        "new-model",
        ("Codex",), ("Codex",),
        (),
        "remote",
        True,
        provider="jev",
    )

    finalize_local_installation(state, staging=True)

    loaded = load_global_config(root / "config.yml")
    assert loaded.decider.connect_timeout_seconds == 17
    assert loaded.decider.request_timeout_seconds == 43


@pytest.mark.parametrize("failure_step", ("wheel", "install", "import"))
def test_pre_promotion_artifact_failures_preserve_previous_root(
    tmp_path: Path, failure_step: str
) -> None:
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.staging import StagingLifecycle

    class Runner:
        def run(self, args, *, cwd=None, env=None):
            del cwd, env
            if args == ("opencode", "--version"):
                return SimpleNamespace(returncode=0, stdout="2.1.0\n", stderr="")
            if "pip" in args and "wheel" in args:
                if failure_step == "wheel":
                    return CommandResult(1, stderr="wheel failed")
                wheel_dir = Path(args[args.index("--wheel-dir") + 1])
                wheel_dir.mkdir(parents=True, exist_ok=True)
                (wheel_dir / "harpia.whl").write_bytes(b"wheel")
            elif "pip" in args and "install" in args and failure_step == "install":
                return CommandResult(1, stderr="install failed")
            elif "-c" in args and failure_step == "import":
                return CommandResult(1, stderr="import failed")
            return CommandResult(0)

    class Venv:
        def create(self, path: Path) -> None:
            (path / "bin").mkdir(parents=True)
            (path / "bin/python").write_text("managed", encoding="utf-8")

    repository = tmp_path / "repository"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='harpia'\n")
    root = tmp_path / "managed"
    root.mkdir()
    marker = root / "old-runtime"
    marker.write_text("previous", encoding="utf-8")
    state = ContinuationState(
        root, "http://127.0.0.1:11435", "model:one",
        ("OpenCode",), ("OpenCode",), (), "cpu", True,
    )

    with pytest.raises(RealInstallError):
        StagingLifecycle(
            runner=Runner(), venv_builder=Venv(), progress=lambda _: None
        ).install(
            root=root,
            repository=repository,
            continuation=state,
            restore_references=lambda: (_ for _ in ()).throw(
                AssertionError("pre-promotion failure changed references")
            ),
        )

    assert marker.read_text(encoding="utf-8") == "previous"


@pytest.mark.parametrize(
    ("adapter_type", "connected", "negative"),
    [
        (
            OpenCodeAdapter,
            '{"servers":[{"name":"harpia","status":"connected","type":"local","command":["harpia-mcp"]}]}',  # noqa: E501
            '{"servers":[{"name":"harpia","status":"disconnected"}]}',
        ),
        (
            CodexAdapter,
            "harpia connected",
            "harpia disconnected",
        ),
        (
            ClaudeCodeAdapter,
            "harpia: connected",
            "harpia: failed",
        ),
    ],
)
def test_health_parser_requires_the_named_harpia_record(
    adapter_type, connected: str, negative: str, tmp_path: Path
) -> None:
    adapter = adapter_type(home=tmp_path / adapter_type.__name__)
    adapter.target.parent.mkdir(parents=True, exist_ok=True)
    if adapter_type is OpenCodeAdapter:
        adapter.target.write_text(
            json.dumps(
                {
                    "mcp": {
                        "servers": {
                            "harpia": {"type": "local", "command": ["harpia-mcp"]}
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
    elif adapter_type is CodexAdapter:
        adapter.target.write_text(
            '[mcp_servers.harpia]\ncommand = "harpia-mcp"\nargs = []\n',
            encoding="utf-8",
        )
    else:
        adapter.target.write_text(
            json.dumps(
                {
                    "mcpServers": {
                        "harpia": {"type": "stdio", "command": "harpia-mcp", "args": []}
                    }
                }
            ),
            encoding="utf-8",
        )
    assert adapter.parse_health_output(connected, "") == (True, "")
    assert adapter.parse_health_output(negative, "")[0] is False


@pytest.mark.parametrize(
    "adapter_type", [OpenCodeAdapter, CodexAdapter, ClaudeCodeAdapter]
)
def test_health_parser_rejects_unrelated_or_ambiguous_harpia_records(
    adapter_type, tmp_path: Path
) -> None:
    adapter = adapter_type(home=tmp_path / adapter_type.__name__)
    assert not adapter.parse_health_output("other connected\nharpia failed", "")[0]
    assert not adapter.parse_health_output("harpia connected\nharpia connected", "")[0]
    assert not adapter.parse_health_output("harpia unsupported", "")[0]


@pytest.mark.parametrize("remainder", ["connected, failed", "connected not connected"])
def test_health_parser_rejects_contradictory_text_status_remainders(
    remainder: str, tmp_path: Path
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}
                }
            }
        ),
        encoding="utf-8",
    )

    healthy, _ = OpenCodeAdapter(home=home).parse_health_output(
        f"harpia {remainder}", ""
    )

    assert not healthy


def test_health_parser_combines_stdout_and_stderr_records(tmp_path: Path) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}
                }
            }
        ),
        encoding="utf-8",
    )

    healthy, _ = OpenCodeAdapter(home=home).parse_health_output(
        "harpia connected", "harpia failed"
    )

    assert not healthy


@pytest.mark.parametrize(
    ("adapter_type", "document"),
    [
        (
            OpenCodeAdapter,
            {
                "mcp": {
                    "servers": {"harpia": {"type": "remote", "command": ["harpia-mcp"]}}
                }
            },
        ),
        (
            ClaudeCodeAdapter,
            {
                "mcpServers": {
                    "harpia": {"type": "wrong", "command": "harpia-mcp", "args": []}
                }
            },
        ),
    ],
)
def test_health_parser_validates_stored_adapter_definition(
    adapter_type, document: dict[str, object], tmp_path: Path
) -> None:
    home = tmp_path / adapter_type.__name__
    adapter = adapter_type(home=home)
    adapter.target.parent.mkdir(parents=True, exist_ok=True)
    adapter.target.write_text(json.dumps(document), encoding="utf-8")

    healthy, _ = adapter.parse_health_output("harpia connected", "")

    assert not healthy


def test_shared_sanitizer_redacts_json_quoted_compound_and_bare_auth_values() -> None:
    from harpia.adapters.harness.base import _safe_health_text
    from harpia.adapters.harness.opencode import _safe_command_text

    diagnostic = (
        '{"api-key": "quoted-api", "client.api_key": "compound-api", '
        '"Authorization": "Bearer quoted-bearer", "password": "quoted pass"} '
        "Bearer bare-bearer Basic bare-basic"
    )

    safe = _safe_health_text(diagnostic)

    assert safe == _safe_command_text(diagnostic)
    for secret in (
        "quoted-api",
        "compound-api",
        "quoted-bearer",
        "quoted pass",
        "bare-bearer",
        "bare-basic",
    ):
        assert secret not in safe


def test_shared_health_diagnostics_redact_credentials_tokens_and_controls() -> None:
    from harpia.adapters.harness.base import _safe_health_text

    diagnostic = (
        "https://user:password@example.test/api?token=secret&api_key=key "
        "Authorization: Bearer bearer-secret password=hunter2 secret=shh "
        "prompt=do-not-leak\x1b[31m" + "x" * 1000
    )
    safe = _safe_health_text(diagnostic)
    for secret in (
        "password",
        "secret",
        "key",
        "bearer-secret",
        "hunter2",
        "shh",
        "do-not-leak",
    ):
        assert secret not in safe
    assert "\x1b" not in safe
    assert len(safe) <= 515


def test_opencode_modern_fallback_pins_every_layer_before_retry(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    paths = [
        home / ".config" / "opencode" / "opencode.json",
        home / ".config" / "opencode" / "opencode.jsonc",
    ]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    calls: list[list[str]] = []

    def register(args, **kwargs):
        del kwargs
        calls.append(args)
        if len(calls) == 1:
            payload = (
                '{"mcp":{"servers":{"harpia":{"type":"local",'
                '"command":["harpia-mcp"]}}}}'
            )
            for path in paths:
                path.write_text(payload, encoding="utf-8")
            return SimpleNamespace(
                returncode=1, stdout="", stderr="protocol negotiation failed"
            )
        assert all(
            json.loads(path.read_text())["mcp"]["servers"]["harpia"]["protocol"]
            == "2026-07-28"
            for path in paths
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(home=home, command_runner=register).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )
    assert result.status == "completed"
    assert len(calls) == 2
    assert all("--protocol" not in call for call in calls)
    assert all(
        json.loads(path.read_text())["mcp"]["servers"]["harpia"]["protocol"]
        == "2026-07-28"
        for path in paths
    )


def test_staging_rollback_continues_after_reference_restore_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.staging import StagingLifecycle

    root = tmp_path / "managed"
    root.mkdir()
    (root / "old-runtime").write_text("old", encoding="utf-8")
    repository = tmp_path / "repository"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='harpia'\n")
    state = ContinuationState(
        root, "http://127.0.0.1:11435", "model:one",
        ("OpenCode",), ("OpenCode",), (), "cpu", True,
    )

    class Runner:
        def run(self, args, *, cwd=None, env=None):
            del cwd, env
            if args == ("opencode", "--version"):
                return SimpleNamespace(returncode=0, stdout="2.1.0\n", stderr="")
            package_origin = _managed_package_origin_result(args)
            if package_origin is not None:
                return package_origin
            if "pip" in args and "wheel" in args:
                wheel_dir = Path(args[args.index("--wheel-dir") + 1])
                wheel_dir.mkdir(parents=True, exist_ok=True)
                (wheel_dir / "harpia.whl").write_bytes(b"wheel")
            if "harpia.install.continuation" in args:
                continuation_root = Path(
                    json.loads(args[args.index("--state") + 1])["managed_root"]
                )
                (continuation_root / "config.yml").write_text("new", encoding="utf-8")
                (continuation_root / "bin").mkdir(exist_ok=True)
                (continuation_root / "bin" / "harpia").write_text(
                    "new", encoding="utf-8"
                )
                (continuation_root / "bin" / "harpia-mcp").write_text(
                    "new", encoding="utf-8"
                )
                if "--staging" not in args:
                    for layer in layers:
                        layer.write_text("new-layer", encoding="utf-8")
                registrations = (
                    []
                    if "--staging" in args
                    else [
                        {
                            "harness": "OpenCode",
                            "scope": "user",
                            "name": "harpia",
                            "status": "completed",
                            "definition": {
                                "type": "local",
                                "command": [
                                    str(continuation_root / "bin" / "harpia-mcp")
                                ],
                            },
                            "target": str(root / "opencode.json"),
                            "message": "",
                            "owned": True,
                        }
                    ]
                )
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps(
                        {
                            "status": "completed",
                            "warnings": [],
                            "registrations": registrations,
                        }
                    ),
                    stderr="",
                )
            return SimpleNamespace(returncode=0, stdout="", stderr="")

    class Venv:
        def create(self, path: Path) -> None:
            (path / "bin").mkdir(parents=True)
            (path / "bin" / "python").write_text("python", encoding="utf-8")

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    layers = (
        home / ".config/opencode/opencode.json",
        home / ".config/opencode/opencode.jsonc",
    )
    for layer in layers:
        layer.parent.mkdir(parents=True, exist_ok=True)
        layer.write_text("old-layer", encoding="utf-8")
    from harpia.install.installer import Installer
    from harpia.install.paths import external_launcher_path, external_mcp_launcher_path

    launchers = (external_launcher_path(), external_mcp_launcher_path())
    for launcher in launchers:
        launcher.parent.mkdir(parents=True, exist_ok=True)
        launcher.write_text("old-launcher", encoding="utf-8")
    harness_before = {path: path.read_bytes() for path in layers}
    external_before = {path: path.read_bytes() for path in launchers}
    restored = {"references": False}

    def restore_references() -> None:
        restored["references"] = True
        Installer._restore_lifecycle_references(
            object.__new__(Installer), harness_before, external_before, root
        )
        raise OSError("verification failed")

    def failed_harness_verification(snapshots: dict[Path, bytes | None]) -> None:
        del snapshots
        raise OSError("harness verification failed")

    monkeypatch.setattr(
        Installer, "_verify_harness_files", staticmethod(failed_harness_verification)
    )
    monkeypatch.setattr(
        "harpia.install.staging._verify_selected_harness",
        lambda _: (_ for _ in ()).throw(OSError("health failed")),
    )
    with pytest.raises(RealInstallError, match="safe lifecycle rollback failed"):
        StagingLifecycle(
            runner=Runner(), venv_builder=Venv(), progress=lambda _: None
        ).install(
            root=root,
            repository=repository,
            continuation=state,
            restore_references=restore_references,
        )
    assert restored["references"] is True
    assert (root / "old-runtime").read_text(encoding="utf-8") == "old"
    assert all(layer.read_text(encoding="utf-8") == "old-layer" for layer in layers)
    assert all(
        launcher.read_text(encoding="utf-8") == "old-launcher" for launcher in launchers
    )


def test_clean_wheel_import_excludes_stale_generated_package(
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    shutil.copytree(
        Path(__file__).parents[1],
        repository,
        ignore=shutil.ignore_patterns(".git", ".venv", "build", "dist", "*.egg-info"),
    )
    stale = repository / "build" / "lib" / "harpia" / "adapters" / "mcp"
    stale.mkdir(parents=True)
    (stale / "server.py").write_text("STALE_MCP = True\n", encoding="utf-8")
    clean = tmp_path / "clean-source"
    _clean_source_copy(repository, clean)
    wheel_dir = tmp_path / "wheel"
    wheel_dir.mkdir()
    built = subprocess.run(
        ["uv", "build", "--wheel", "--out-dir", str(wheel_dir), str(clean)],
        cwd=clean,
        capture_output=True,
        text=True,
        check=False,
    )
    assert built.returncode == 0, built.stderr
    wheels = tuple(wheel_dir.glob("*.whl"))
    assert len(wheels) == 1
    managed_venv = tmp_path / "managed-venv"
    venv.EnvBuilder(with_pip=True).create(managed_venv)
    interpreter = managed_venv / "bin" / "python"
    installed = subprocess.run(
        [
            "uv",
            "pip",
            "install",
            "--python",
            str(interpreter),
            str(wheels[0]),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert installed.returncode == 0, installed.stderr
    imported = subprocess.run(
        [
            str(interpreter),
            "-c",
            "import harpia.adapters.mcp.server as s; "
            "print(s.__file__); print(hasattr(s, 'main'))",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert imported.returncode == 0, imported.stderr
    assert str(managed_venv) in imported.stdout
    assert "True" in imported.stdout
    assert "STALE_MCP" not in imported.stdout


@pytest.mark.parametrize("status", ["preserved", "conflicting", "skipped"])
def test_selected_registration_statuses_fail_closed(
    status: str, tmp_path: Path
) -> None:
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv/bin/python",
        root / "config.yml",
        root / "bin/harpia",
        root / "bin/harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok", encoding="utf-8")
    item = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": status,
        "definition": {
            "type": "local",
            "command": [str(root / "bin/harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "diagnostic",
        "owned": False,
    }
    with pytest.raises(ValueError, match="did not register any harness"):
        _read_continuation(
            CommandResult(
                0,
                json.dumps(
                    {"status": "completed", "warnings": [], "registrations": [item]}
                ),
            ),
            root,
            staging=False,
            compatible_harnesses=("OpenCode",),
        )


@pytest.mark.parametrize(
    ("endpoint_url", "expected_target", "detector_result", "expect_probe"),
    [
        ("http://127.0.0.1:11435", "gpu", GpuInfo(True, "NVIDIA"), True),
        ("http://127.0.0.1:11435", "cpu", GpuInfo(False, "CPU"), True),
        (
            "http://127.0.0.1:11435",
            "unknown",
            GpuInfo(False, "failed", detection_failed=True),
            True,
        ),
        ("https://ollaya.example.test", "remote", GpuInfo(True, "must not run"), False),
    ],
)
def test_installer_routes_compute_detection_and_persists_target(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    endpoint_url: str,
    expected_target: str,
    detector_result: GpuInfo,
    expect_probe: bool,
) -> None:
    from harpia.install.flow import DecisionVerification
    from harpia.install.installer import Installer, InstallRequest

    class Runner:
        def __init__(self) -> None:
            self.state: dict[str, object] | None = None

        def run(self, args, *, cwd=None, env=None):
            del cwd, env
            if args == ("opencode", "--version"):
                return SimpleNamespace(returncode=0, stdout="2.1.0\n", stderr="")
            package_origin = _managed_package_origin_result(args)
            if package_origin is not None:
                return package_origin
            if "pip" in args and "wheel" in args:
                wheel_dir = Path(args[args.index("--wheel-dir") + 1])
                wheel_dir.mkdir(parents=True, exist_ok=True)
                (wheel_dir / "harpia.whl").write_bytes(b"wheel")
            if "harpia.install.continuation" in args:
                self.state = json.loads(args[args.index("--state") + 1])
                root = Path(self.state["managed_root"])
                (root / ".venv" / "bin" / "python").write_text(
                    "python", encoding="utf-8"
                )
                (root / "config.yml").write_text("config", encoding="utf-8")
                (root / "bin").mkdir(exist_ok=True)
                for name in ("harpia", "harpia-mcp"):
                    (root / "bin" / name).write_text(name, encoding="utf-8")
                registrations = (
                    []
                    if "--staging" in args
                    else [
                        {
                            "harness": "OpenCode",
                            "scope": "user",
                            "name": "harpia",
                            "status": "completed",
                            "definition": {
                                "type": "local",
                                "command": [str(root / "bin/harpia-mcp")],
                                "protocol": "2026-07-28",
                            },
                            "target": str(root / "opencode.json"),
                            "message": "",
                            "owned": True,
                        }
                    ]
                )
                return SimpleNamespace(
                    returncode=0,
                    stdout=json.dumps(
                        {
                            "status": "completed",
                            "warnings": [],
                            "registrations": registrations,
                        }
                    ),
                    stderr="",
                )
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        def run_shell(self, command):
            del command
            return SimpleNamespace(returncode=0, stdout="", stderr="")

    class Detector:
        def detect(self) -> bool:
            return True

    class GpuDetector:
        def __init__(self) -> None:
            self.calls = 0

        def detect(self) -> GpuInfo:
            self.calls += 1
            return detector_result

    class Venv:
        def create(self, path: Path) -> None:
            (path / "bin").mkdir(parents=True)
            (path / "bin/python").write_text("python", encoding="utf-8")

    class Prompt:
        def confirm(self, message: str) -> bool:
            del message
            return True

        def choose(self, message, options):
            del message
            return options[0]

        def text(self, message: str, default=None) -> str:
            del message, default
            return ""

    runner = Runner()
    detector = GpuDetector()
    installer = Installer(
        runner=runner,
        venv_builder=Venv(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=detector,
        gateway=object(),
        system_name="Linux",
    )
    installer._onboard = lambda request, gpu, detector_present: (
        OllayaEndpoint.from_url(endpoint_url),
        "model:one",
        DecisionVerification("choice", "ready", {"ready": 1.0}, 1, 1),
    )
    monkeypatch.setattr(
        "harpia.install.staging._verify_selected_harness", lambda _: None
    )
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text("[project]\nname='harpia'\n", encoding="utf-8")
    installer.install(
        InstallRequest(
            repo,
            tmp_path / "managed",
            endpoint_url=endpoint_url,
            decider_model="model:one",
            model_preferences=(),
            authorize_config=True,
            provider="ollaya",
        )
    )
    assert runner.state is not None
    assert runner.state["compute_target"] == expected_target
    assert (detector.calls > 0) is expect_probe


@pytest.mark.parametrize(
    "adapter_type", [OpenCodeAdapter, CodexAdapter, ClaudeCodeAdapter]
)
def test_health_parser_fails_closed_when_native_configuration_is_missing(
    adapter_type, tmp_path: Path
) -> None:
    adapter = adapter_type(home=tmp_path / adapter_type.__name__)

    healthy, message = adapter.parse_health_output("harpia connected", "")

    assert not healthy
    assert "configuration" in message.lower()


@pytest.mark.parametrize(
    "adapter_type", [OpenCodeAdapter, CodexAdapter, ClaudeCodeAdapter]
)
def test_health_parser_requires_complete_expected_definition(
    adapter_type, tmp_path: Path
) -> None:
    home = tmp_path / adapter_type.__name__
    adapter = adapter_type(home=home)
    definition = adapter.definition(
        McpServerDefinition("harpia", (str(tmp_path / "bin" / "harpia-mcp"), "--stdio"))
    )
    adapter.target.parent.mkdir(parents=True, exist_ok=True)
    if adapter_type is OpenCodeAdapter:
        adapter.target.write_text(
            json.dumps(
                {
                    "mcp": {
                        "servers": {"harpia": {**definition, "protocol": "2026-07-28"}}
                    }
                }
            ),
            encoding="utf-8",
        )
        output = json.dumps(
            {
                "servers": [
                    {
                        "name": "harpia",
                        "status": "connected",
                        **definition,
                        "protocol": "legacy",
                    }
                ]
            }
        )
    elif adapter_type is CodexAdapter:
        adapter.target.write_text(
            '[mcp_servers.harpia]\ncommand = "'
            + definition["command"]
            + '"\nargs = ["--stdio"]\n',
            encoding="utf-8",
        )
        output = json.dumps(
            {
                "name": "harpia",
                "status": "connected",
                "command": definition["command"],
                "args": ["wrong"],
            }
        )
    else:
        adapter.target.write_text(
            json.dumps({"mcpServers": {"harpia": definition}}), encoding="utf-8"
        )
        output = json.dumps(
            {"name": "harpia", "status": "connected", **definition, "args": ["wrong"]}
        )

    healthy, _ = adapter.parse_health_output(output, "")

    assert not healthy


def test_shared_diagnostic_sanitizer_redacts_bare_auth_keys_prompts_and_controls() -> (
    None
):
    from harpia.adapters.harness.base import _safe_health_text

    diagnostic = (
        "https://user:password@example.test/path "
        "Authorization: Bearer auth-secret Basic basic-secret "
        "Bearer bare-secret Basic bare-basic "
        "api-key=api-secret x-api-key: x-secret password: pass-secret "
        "secret=secret-value prompt: sensitive prompt\x1b[31m"
    )

    safe = _safe_health_text(diagnostic)

    assert "user:password" not in safe
    for secret in (
        "auth-secret",
        "basic-secret",
        "bare-secret",
        "bare-basic",
        "api-secret",
        "x-secret",
        "pass-secret",
        "secret-value",
        "sensitive prompt",
    ):
        assert secret not in safe
    assert "\x1b" not in safe


def test_opencode_entryless_layer_fallback_uses_guarded_expected_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.adapters.harness.opencode as opencode_module

    home = tmp_path / "home"
    paths = [
        home / ".config" / "opencode" / "opencode.json",
        home / ".config" / "opencode" / "opencode.jsonc",
    ]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    expected_contents: dict[Path, bytes | None] = {}
    original_write = opencode_module.write_json

    def guarded_write(path, document, *, expected_content=None):
        expected_contents[path] = expected_content
        return original_write(path, document, expected_content=expected_content)

    monkeypatch.setattr(opencode_module, "write_json", guarded_write)
    calls: list[list[str]] = []

    def register(args, **kwargs):
        del kwargs
        calls.append(args)
        if len(calls) == 1:
            return SimpleNamespace(
                returncode=1, stdout="", stderr="protocol negotiation failed"
            )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(home=home, command_runner=register).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "completed"
    assert all(expected_contents.get(path) is not None for path in paths)


def test_opencode_protocol_fallback_creates_pinned_entry_before_retry_when_missing(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    calls: list[list[str]] = []

    def register(args, **kwargs):
        del kwargs
        calls.append(args)
        if len(calls) == 1:
            return SimpleNamespace(
                returncode=1, stdout="", stderr="protocol negotiation failed"
            )
        stored = json.loads(target.read_text(encoding="utf-8"))
        assert stored["mcp"]["servers"]["harpia"]["protocol"] == "2026-07-28"
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(home=home, command_runner=register).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "completed"
    assert len(calls) == 2


def test_opencode_protocol_fallback_refuses_retry_when_pin_cannot_be_persisted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    calls: list[list[str]] = []

    def register(args, **kwargs):
        del kwargs
        calls.append(args)
        return SimpleNamespace(
            returncode=1, stdout="", stderr="protocol negotiation failed"
        )

    monkeypatch.setattr(
        OpenCodeAdapter,
        "_persist_modern_protocol",
        lambda self, server: (False, "injected persistence failure"),
    )
    result = OpenCodeAdapter(home=home, command_runner=register).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "failed"
    assert len(calls) == 1
    assert "persistence failure" in result.message


def test_opencode_jsonc_only_harpia_entry_does_not_require_json_target(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    config_dir = home / ".config" / "opencode"
    config_dir.mkdir(parents=True)
    (config_dir / "opencode.json").write_text(
        '{"mcp":{"servers":{}}}', encoding="utf-8"
    )
    jsonc = config_dir / "opencode.jsonc"
    jsonc.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}
                }
            }
        ),
        encoding="utf-8",
    )

    result = OpenCodeAdapter(home=home).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "completed"
    assert (
        "harpia"
        not in json.loads((config_dir / "opencode.json").read_text(encoding="utf-8"))[
            "mcp"
        ]["servers"]
    )


def test_opencode_jsonc_only_entry_is_observable_and_removable_across_layers(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    config_dir = home / ".config" / "opencode"
    config_dir.mkdir(parents=True)
    (config_dir / "opencode.json").write_text(
        '{"mcp":{"servers":{}}}', encoding="utf-8"
    )
    jsonc = config_dir / "opencode.jsonc"
    server = McpServerDefinition("harpia", ("harpia-mcp",))
    jsonc.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["harpia-mcp"],
                            "protocol": "2026-07-28",
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    adapter = OpenCodeAdapter(home=home)
    ownership = RegistrationOwnership.from_definition(
        harness=adapter.harness,
        scope=adapter.scope,
        name="harpia",
        definition=adapter.definition(server),
    )

    observation = adapter.observe(ownership)
    removed = adapter.remove(ownership)

    assert observation.state == "exact"
    assert removed.status == "completed"
    assert "harpia" not in json.loads(jsonc.read_text())["mcp"]["servers"]


def test_direct_registration_rollback_attempts_all_targets_after_one_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.install.registration import _restore_targets

    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    first.write_bytes(b"new")
    second.write_bytes(b"new")
    original_write = Path.write_bytes
    writes: list[Path] = []

    def fail_first(path: Path, data: bytes) -> int:
        writes.append(path)
        if path == first:
            raise OSError("first restore failed")
        return original_write(path, data)

    monkeypatch.setattr(Path, "write_bytes", fail_first)

    with pytest.raises(OSError, match="first restore failed"):
        _restore_targets({first: b"old-first", second: b"old-second"})

    assert writes == [first, second]
    assert second.read_bytes() == b"old-second"


@pytest.mark.parametrize(
    "adapter_type", [OpenCodeAdapter, CodexAdapter, ClaudeCodeAdapter]
)
def test_health_parser_fails_closed_when_native_configuration_is_unreadable(
    adapter_type, tmp_path: Path
) -> None:
    adapter = adapter_type(home=tmp_path / adapter_type.__name__)
    adapter.target.parent.mkdir(parents=True, exist_ok=True)
    adapter.target.mkdir()

    healthy, message = adapter.parse_health_output("harpia connected", "")

    assert not healthy
    assert "unreadable" in message.lower()


def test_health_parser_rejects_top_level_and_nested_contradictory_harpia_records(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["harpia-mcp"],
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    output = json.dumps(
        {
            "name": "harpia",
            "status": "connected",
            "type": "local",
            "command": ["harpia-mcp"],
            "servers": [{"name": "harpia", "status": "failed", "type": "local"}],
        }
    )

    healthy, _ = OpenCodeAdapter(home=home).parse_health_output(output, "")

    assert not healthy


def test_direct_registration_rejects_selected_non_success_and_restores_launchers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.registration as registration_module
    from harpia.install.paths import (
        external_launcher_path,
        external_mcp_launcher_path,
        launcher_content,
    )

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    previous_root = tmp_path / "previous"
    interpreter = previous_root / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("python", encoding="utf-8")
    old_command = launcher_content(interpreter, "harpia.adapters.cli.app", "harpia")
    old_mcp = launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")
    for path, content in (
        (external_launcher_path(), old_command),
        (external_mcp_launcher_path(), old_mcp),
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    target = tmp_path / "opencode.json"
    target.write_text("old-config", encoding="utf-8")

    class Adapter:
        harness = "OpenCode"
        scope = "user"

        def __init__(self, path: Path) -> None:
            self.target = path

        def snapshot_targets(self):
            return (self.target,)

        def register(self, server, *, previously_owned=False):
            del previously_owned
            self.target.write_text("new-config", encoding="utf-8")
            return RegistrationResult(
                harness=self.harness,
                scope=self.scope,
                name=server.name,
                status="preserved",
                definition={"type": "local", "command": list(server.command)},
                target=self.target,
                owned=False,
            )

    adapter = Adapter(target)
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"OpenCode": adapter},
    )

    with pytest.raises(RuntimeError, match="No harness registration succeeded"):
        registration_module.register_installation(
            tmp_path / "new" / "harpia-mcp",
            b"new-command",
            b"new-mcp",
            previous_root=previous_root,
            harnesses=("OpenCode",),
        )

    assert target.read_text(encoding="utf-8") == "old-config"
    assert external_launcher_path().read_bytes() == old_command
    assert external_mcp_launcher_path().read_bytes() == old_mcp


def test_opencode_entryless_layer_change_is_guarded_before_fallback_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.adapters.harness.opencode as opencode_module

    home = tmp_path / "home"
    paths = [
        home / ".config" / "opencode" / "opencode.json",
        home / ".config" / "opencode" / "opencode.jsonc",
    ]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    changed = paths[1]
    original_write = opencode_module.write_json
    injected = False

    def concurrent_write(path, document, *, expected_content=None):
        nonlocal injected
        if path == changed and not injected:
            injected = True
            changed.write_text('{"intervening":true}', encoding="utf-8")
        return original_write(path, document, expected_content=expected_content)

    monkeypatch.setattr(opencode_module, "write_json", concurrent_write)
    calls: list[list[str]] = []

    def register(args, **kwargs):
        del kwargs
        calls.append(args)
        return SimpleNamespace(
            returncode=1, stdout="", stderr="protocol negotiation failed"
        )

    result = OpenCodeAdapter(home=home, command_runner=register).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "failed"
    assert len(calls) == 1
    assert changed.read_text(encoding="utf-8") == '{"intervening":true}'


def test_opencode_structured_api_retries_pending_with_location(tmp_path: Path) -> None:
    home = tmp_path / "home"
    target = home / ".config/opencode/opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"mcp": {"servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}}}))  # noqa: E501
    calls: list[list[str]] = []
    delays: list[float] = []
    responses = [
        {"data": []},
        {"data": [{"name": "harpia", "status": {"status": "pending"}, "integrationID": "local"}]},  # noqa: E501
        {"data": [{"name": "harpia", "status": {"status": "connected"}, "integrationID": "local"}]},  # noqa: E501
    ]

    def health(args, **kwargs):
        del kwargs
        calls.append(args)
        return SimpleNamespace(returncode=0, stdout=_api_response(responses.pop(0)), stderr="")  # noqa: E501

    location = tmp_path / "project"
    result = OpenCodeAdapter(home=home, health_runner=health, health_sleeper=delays.append).verify_health(location=location)  # noqa: E501
    assert result == (True, "")
    assert len(calls) == 3
    assert delays == [2.0, 2.0]
    assert all(f"location[directory]={location}" in call for call in calls)


def test_opencode_structured_api_malformed_fails_without_readiness_retry(tmp_path: Path) -> None:  # noqa: E501
    home = tmp_path / "home"
    target = home / ".config/opencode/opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"mcp": {"servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}}}))  # noqa: E501
    calls: list[list[str]] = []

    def health(args, **kwargs):
        del kwargs
        calls.append(args)
        return SimpleNamespace(returncode=0, stdout=_api_response({"data": [{"name": "harpia", "status": {"status": "wat"}, "integrationID": "local"}]}), stderr="")  # noqa: E501

    result = OpenCodeAdapter(home=home, health_runner=health, health_sleeper=lambda _: None).verify_health()  # noqa: E501
    assert result == (False, "OpenCode MCP API health check failed: unknown Harpia status")  # noqa: E501
    assert len(calls) == 1


def test_opencode_api_supports_v2_operation_name(tmp_path: Path) -> None:
    home = tmp_path / "home"
    target = home / ".config/opencode/opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"mcp": {"servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}}}))  # noqa: E501
    calls: list[list[str]] = []

    def health(args, **kwargs):
        del kwargs
        calls.append(args)
        if args[2] == "mcp.list":
            return SimpleNamespace(returncode=1, stdout="", stderr="unknown operation mcp.list")  # noqa: E501
        return SimpleNamespace(returncode=0, stdout=_api_response({"data": [{"name": "harpia", "status": {"status": "connected"}, "integrationID": "local"}]}), stderr="")  # noqa: E501

    assert OpenCodeAdapter(home=home, health_runner=health).verify_health() == (True, "")  # noqa: E501
    assert [call[2] for call in calls] == ["mcp.list", "v2.mcp.list"]


def test_opencode_api_accepts_observed_v2_envelope_without_integration_id() -> None:
    from harpia.adapters.harness.opencode import _parse_opencode_mcp_api

    payload = {
        "location": {
            "directory": "/tmp/project",
            "workspaceID": None,
            "project": {
                "id": "project-id",
                "directory": "/tmp/project",
                "canonical": "/tmp/project",
            },
        },
        "data": [{"name": "harpia", "status": {"status": "connected"}}],
    }
    assert _parse_opencode_mcp_api(json.dumps(payload)) == ("connected", "")


def test_opencode_api_accepts_observed_empty_v2_envelope() -> None:
    from harpia.adapters.harness.opencode import _parse_opencode_mcp_api

    payload = {
        "location": {
            "directory": "/tmp/project",
            "workspaceID": None,
            "project": {
                "id": "project-id",
                "directory": "/tmp/project",
                "canonical": "/tmp/project",
            },
        },
        "data": [],
    }
    assert _parse_opencode_mcp_api(json.dumps(payload)) == (
        "empty",
        "Harpia record is absent",
    )


def _write_opencode_layer(path: Path, entry: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"mcp": {"servers": {"harpia": entry}}}))


def test_opencode_api_failed_error_is_sanitized_and_visible() -> None:
    from harpia.adapters.harness.opencode import _parse_opencode_mcp_api

    result = _parse_opencode_mcp_api(
        _api_response(
            {
                "data": [
                    {
                        "name": "harpia",
                        "status": {
                            "status": "failed",
                            "error": "spawn failed token=secret-value",
                        },
                    }
                ]
            }
        )
    )
    assert result[0] == "failed"
    assert "spawn failed" in result[1]
    assert "secret-value" not in result[1]


def test_opencode_api_accepts_needs_auth_and_connected_title() -> None:
    from harpia.adapters.harness.opencode import _parse_opencode_mcp_api

    needs_auth = _parse_opencode_mcp_api(
        _api_response(
            {
                "data": [
                    {
                        "name": "harpia",
                        "status": {"status": "needs_auth", "error": "login required"},
                    }
                ]
            }
        )
    )
    connected = _parse_opencode_mcp_api(
        _api_response(
            {
                "data": [
                    {
                        "name": "harpia",
                        "title": "Harpia",
                        "status": {"status": "connected"},
                    }
                ]
            }
        )
    )
    assert needs_auth == (
        "needs_auth", "Harpia connection is needs_auth: login required"
    )
    assert connected == ("connected", "")


def test_opencode_malformed_protocol_is_controlled(tmp_path: Path) -> None:
    home = tmp_path / "home"
    target = home / ".config/opencode/opencode.json"
    _write_opencode_layer(
        target,
        {"type": "local", "command": ["harpia-mcp"], "protocol": []},
    )
    healthy, message = OpenCodeAdapter(home=home).verify_health()
    assert not healthy
    assert "protocol" in message.lower()
    assert "TypeError" not in message


def test_opencode_identical_dual_layers_are_valid(tmp_path: Path) -> None:
    home = tmp_path / "home"
    entry = {"type": "local", "command": ["harpia-mcp"]}
    _write_opencode_layer(home / ".config/opencode/opencode.json", entry)
    _write_opencode_layer(home / ".config/opencode/opencode.jsonc", entry)

    adapter = OpenCodeAdapter(
        home=home,
        health_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0,
            stdout=_api_response(
                {
                    "data": [
                        {
                            "name": "harpia",
                            "status": {"status": "connected"},
                        }
                    ]
                }
            ),
            stderr="",
        ),
    )
    assert adapter.verify_health() == (True, "")


def test_opencode_operation_probe_is_outside_readiness_budget(tmp_path: Path) -> None:
    home = tmp_path / "home"
    _write_opencode_layer(
        home / ".config/opencode/opencode.json",
        {"type": "local", "command": ["harpia-mcp"]},
    )
    calls: list[list[str]] = []
    delays: list[float] = []

    def health(args, **kwargs):
        del kwargs
        calls.append(args)
        if args[2] == "mcp.list":
            return SimpleNamespace(returncode=1, stdout="", stderr="unknown operation")
        return SimpleNamespace(
            returncode=0,
            stdout=_api_response({"data": []}),
            stderr="",
        )

    result = OpenCodeAdapter(
        home=home, health_runner=health, health_sleeper=delays.append
    ).verify_health()
    assert not result[0]
    assert len(calls) == 6
    assert delays == [2.0, 2.0, 2.0, 2.0]


def test_opencode_health_failure_exposes_sanitized_api_error(tmp_path: Path) -> None:
    home = tmp_path / "home"
    _write_opencode_layer(
        home / ".config/opencode/opencode.json",
        {"type": "local", "command": ["harpia-mcp"]},
    )
    adapter = OpenCodeAdapter(
        home=home,
        health_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0,
            stdout=_api_response(
                {
                    "data": [
                        {
                            "name": "harpia",
                            "status": {
                                "status": "failed",
                                "error": "process exited password=super-secret",
                            },
                        }
                    ]
                }
            ),
            stderr="",
        ),
    )
    healthy, message = adapter.verify_health()
    assert not healthy
    assert "process exited" in message
    assert "super-secret" not in message


def test_opencode_live_nested_failure_preserves_import_diagnostic() -> None:
    from harpia.adapters.harness.opencode import _parse_opencode_mcp_api

    result = _parse_opencode_mcp_api(
        json.dumps(
            {
                "location": {"directory": "/tmp/project"},
                "data": [
                    {
                        "name": "harpia",
                        "status": {
                            "status": "failed",
                            "error": (
                                "Connection closed: MCP server process exited "
                                "with code 1: ModuleNotFoundError: "
                                "No module named 'harpia'"
                            ),
                        },
                    }
                ],
            }
        )
    )
    assert result[0] == "failed"
    assert "managed launcher/package import failure" in result[1]
    assert "ModuleNotFoundError: No module named 'harpia'" in result[1]
