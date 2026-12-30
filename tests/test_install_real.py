from __future__ import annotations

import json
import os
import shutil
import subprocess
import sysconfig
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace

import pytest

from harpia.adapters.harness.opencode import _strip_jsonc
from harpia.install.contracts import ModelNotFoundError
from harpia.install.flow import DecisionVerification, OllayaEndpoint, TagsResponse
from harpia.install.installer import (
    GpuInfo,
    Installer,
    InstallRequest,
    LocalVenvBuilder,
    RealInstallError,
    SubprocessRunner,
)
from harpia.install.managed_session import ManagedOnboardingResult
from harpia.install.paths import launcher_content
from harpia.install.uninstaller import apply_uninstall


@pytest.fixture(autouse=True)
def isolate_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    bin_dir = tmp_path / "harness-bin"
    bin_dir.mkdir()
    for name in ("opencode", "codex", "claude"):
        executable = bin_dir / name
        executable.write_text(
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then printf 'opencode 2.1.0\n'; else printf 'harpia connected\n'; fi\n",  # noqa: E501
            encoding="utf-8",  # noqa: E501
        )
        executable.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", ""))


@dataclass
class Result:
    returncode: int = 0
    stdout: str = ""
    stderr: str = ""


@dataclass
class FakeRunner:
    calls: list[tuple[tuple[str, ...], Path | None]]
    shell_calls: list[str]
    continuation_result: Result = field(default_factory=Result)

    def run(self, args: Sequence[str], *, cwd: Path | None = None, env=None) -> Result:
        del env
        self.calls.append((tuple(args), cwd))
        if tuple(args) == ("opencode", "--version"):
            return Result(0, stdout="opencode 2.1.0\n")
        if "pip" in args and "wheel" in args:
            wheel_dir = Path(args[args.index("--wheel-dir") + 1])
            wheel_dir.mkdir(parents=True, exist_ok=True)
            (wheel_dir / "fixture-py3-none-any.whl").write_bytes(b"wheel")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if len(args) >= 3 and args[1] == "-c" and "find_spec('harpia')" in args[2]:
            purelib = Path(sysconfig.get_paths()["purelib"]).resolve()
            return Result(
                0,
                json.dumps(
                    {
                        "origin": str(purelib / "harpia" / "__init__.py"),
                        "purelib": str(purelib),
                    }
                ),
            )
        if "harpia.install.continuation" in args:
            if self.continuation_result.returncode == 0:
                state = json.loads(args[args.index("--state") + 1])
                root = Path(state["managed_root"])
                (root / "bin").mkdir(parents=True, exist_ok=True)
                if "--staging" not in args:
                    for name in ("harpia", "harpia-mcp"):
                        (root / "bin" / name).write_text(name, encoding="utf-8")
                (root / "config.yml").write_text("managed: true\n", encoding="utf-8")
                registrations = []
                if "--staging" not in args:
                    for harness in state["compatible_harnesses"]:
                        target_name = {
                            "OpenCode": "opencode.json",
                            "Codex": "config.toml",
                            "Claude Code": ".claude.json",
                        }[harness]
                        definition = (
                            {
                                "type": "local",
                                "command": [str(root / "bin/harpia-mcp")],
                                "protocol": "2026-07-28",
                            }
                            if harness == "OpenCode"
                            else {
                                "type": "stdio",
                                "command": str(root / "bin/harpia-mcp"),
                                "args": [],
                            }
                            if harness == "Claude Code"
                            else {"command": str(root / "bin/harpia-mcp"), "args": []}
                        )
                        config_home = Path.home()
                        if harness == "OpenCode":
                            target = (
                                config_home / ".config" / "opencode" / "opencode.json"
                            )
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_text(
                                json.dumps(
                                    {"mcp": {"servers": {"harpia": definition}}}
                                ),
                                encoding="utf-8",
                            )
                        elif harness == "Codex":
                            target = config_home / ".codex" / "config.toml"
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_text(
                                (
                                    "[mcp_servers.harpia]\n"
                                    f"command = {json.dumps(definition['command'])}\n"
                                    "args = []\n"
                                ),
                                encoding="utf-8",
                            )
                        else:
                            target = config_home / ".claude.json"
                            target.parent.mkdir(parents=True, exist_ok=True)
                            target.write_text(
                                json.dumps({"mcpServers": {"harpia": definition}}),
                                encoding="utf-8",
                            )
                        registrations.append(
                            {
                                "harness": harness,
                                "scope": "user",
                                "name": "harpia",
                                "status": "completed",
                                "definition": definition,
                                "target": str(root / target_name),
                                "message": "",
                                "owned": True,
                            }
                        )
                return Result(
                    0,
                    json.dumps(
                        {
                            "status": "completed",
                            "warnings": [],
                            "registrations": registrations,
                        }
                    )
                    + "\n",
                )
            return self.continuation_result
        return Result()

    def run_shell(self, command: str) -> Result:
        self.shell_calls.append(command)
        return Result()


class FakeVenv:
    def create(self, path: Path) -> None:
        (path / "bin").mkdir(parents=True)
        (path / "bin" / "python").write_text("fake", encoding="utf-8")


class Prompt:
    def confirm(self, message: str) -> bool:
        del message
        return True

    def choose(self, message: str, options: Sequence[str]) -> str:
        del message
        return options[0]

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        return ""


class Detector:
    def detect(self) -> bool:
        return True


class Gpu:
    def detect(self) -> GpuInfo:
        return GpuInfo(False, "CPU")


class Gateway:
    def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
        del endpoint
        return TagsResponse(("model:one",))

    def verify_model(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        del endpoint
        if model == "harpia-installer-nonexistent-model":
            raise ModelNotFoundError("MODEL_NOT_FOUND")
        return DecisionVerification("choice", "unavailable", {"unavailable": 1.0}, 1, 1)


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text("[project]\nname='fake'\n", encoding="utf-8")
    return repo


def make_installer(runner: FakeRunner | None = None) -> tuple[Installer, FakeRunner]:
    actual = runner or FakeRunner([], [])
    return Installer(
        runner=actual,
        venv_builder=FakeVenv(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    ), actual


def request(repo: Path, managed: Path) -> InstallRequest:
    return InstallRequest(
        repository_root=repo,
        managed_root=managed,
        endpoint_url="http://127.0.0.1:11435",
        decider_model="model:one",
        compute_target="cpu",
        authorize_config=True,
        provider="ollaya",
    )


def test_install_never_invokes_provider_collaborators(tmp_path: Path) -> None:
    class Forbidden:
        def __getattr__(self, name):
            pytest.fail(f"unexpected provider collaborator access: {name}")

    installer, runner = make_installer()
    installer._ollaya_detector = Forbidden()
    installer._gpu_detector = Forbidden()
    installer._gateway = Forbidden()
    installer.install(request(make_repo(tmp_path), tmp_path / "managed"))
    continuation = next(
        call for call, _ in runner.calls if "harpia.install.continuation" in call
    )
    state = json.loads(continuation[continuation.index("--state") + 1])
    assert state["provider"] == "undecided"
    assert state["model"] is None


def test_reinstall_copies_previous_configuration_into_staging(tmp_path: Path) -> None:
    class ObservingRunner(FakeRunner):
        def run(self, args, *, cwd=None, env=None):
            if "harpia.install.continuation" in args and "--staging" in args:
                state = json.loads(args[args.index("--state") + 1])
                copied = Path(state["managed_root"]) / "config.yml"
                assert copied.read_bytes() == original
            return super().run(args, cwd=cwd, env=env)

    root = tmp_path / "managed"
    root.mkdir()
    original = b"synthetic configuration\n"
    (root / "config.yml").write_bytes(original)
    installer, _ = make_installer(ObservingRunner([], []))
    installer.install(request(make_repo(tmp_path), root))


def test_reinstall_rejects_symlinked_config_without_touching_target(
    tmp_path: Path,
) -> None:
    root = tmp_path / "managed"
    root.mkdir()
    target = tmp_path / "external"
    target.write_bytes(b"untouched")
    (root / "config.yml").symlink_to(target)
    installer, _ = make_installer()
    with pytest.raises(RealInstallError):
        installer.install(request(make_repo(tmp_path), root))
    assert target.read_bytes() == b"untouched"
    assert (root / "config.yml").is_symlink()


@pytest.mark.parametrize("fail_after_promotion", [False, True])
def test_reinstall_preserves_config_and_rolls_back_after_promotion(
    tmp_path: Path, fail_after_promotion: bool
) -> None:
    from harpia.config.global_config import load_global_config, save_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation

    class ConfigRunner(FakeRunner):
        def run(self, args, *, cwd=None, env=None):
            if "harpia.install.continuation" not in args:
                return super().run(args, cwd=cwd, env=env)
            state = ContinuationState.from_mapping(
                json.loads(args[args.index("--state") + 1])
            )
            if "--staging" in args:
                finalize_local_installation(state, staging=True)
                return Result(0, json.dumps({
                    "status": "completed", "warnings": [], "registrations": []
                }))
            if fail_after_promotion:
                return Result(1, stderr="synthetic failure")
            saved = (state.managed_root / "config.yml").read_bytes()
            result = super().run(args, cwd=cwd, env=env)
            (state.managed_root / "config.yml").write_bytes(saved)
            finalize_local_installation(state, staging=True)
            return result

    root = tmp_path / "managed"
    root.mkdir()
    document = {
        "schema_version": 1,
        "decider": {
            "provider": "jev", "endpoint_url": "https://api.typesafe.ai",
            "model": "existing-model", "auth_reference": "custom-reference",
            "connect_timeout_seconds": 9, "request_timeout_seconds": 77,
            "keep_alive": "10m", "compute_target": "remote",
        },
        "harness": {
            "detected": ["Codex"], "compatible": ["Codex"],
            "registered": ["Codex"], "model_preferences": ["reviewer"],
        },
    }
    save_global_config(document, root / "config.yml")
    original = (root / "config.yml").read_bytes()
    installer, _ = make_installer(ConfigRunner([], []))
    install_request = request(make_repo(tmp_path), root)
    if fail_after_promotion:
        with pytest.raises(RealInstallError):
            installer.install(install_request)
        assert (root / "config.yml").read_bytes() == original
    else:
        installer.install(install_request)
        config = load_global_config(root / "config.yml")
        assert config.decider.auth_reference == "custom-reference"
        assert config.decider.request_timeout_seconds == 77
        assert config.decider.keep_alive == "10m"
        assert config.harness.model_preferences == ["reviewer"]


def _valid_jev_document() -> dict:
    return {
        "schema_version": 1,
        "decider": {
            "provider": "jev", "endpoint_url": "https://api.typesafe.ai",
            "model": "existing-model", "auth_reference": "jev",
            "connect_timeout_seconds": 9, "request_timeout_seconds": 77,
            "keep_alive": "10m", "compute_target": "remote",
        },
        "harness": {
            "detected": ["Codex"], "compatible": ["Codex"],
            "registered": ["Codex"], "model_preferences": ["reviewer"],
        },
    }


class FinalizingRunner(FakeRunner):
    """Fake continuation that runs real staging finalization, like production."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.staged_config_modes: list[int] = []

    def run(self, args, *, cwd=None, env=None):
        if "harpia.install.continuation" not in args:
            return super().run(args, cwd=cwd, env=env)
        from harpia.install.continuation_state import ContinuationState
        from harpia.install.finalization import finalize_local_installation

        state = ContinuationState.from_mapping(
            json.loads(args[args.index("--state") + 1])
        )
        if "--staging" in args:
            copied = state.managed_root / "config.yml"
            if copied.exists():
                self.staged_config_modes.append(copied.stat().st_mode & 0o777)
            try:
                finalize_local_installation(state, staging=True)
            except ValueError:
                return Result(1, stderr="synthetic finalization failure")
            return Result(0, json.dumps({
                "status": "completed", "warnings": [], "registrations": []
            }))
        saved = (state.managed_root / "config.yml").read_bytes()
        result = super().run(args, cwd=cwd, env=env)
        (state.managed_root / "config.yml").write_bytes(saved)
        finalize_local_installation(state, staging=True)
        return result


def test_reinstall_invalid_config_fails_through_staging_finalization(
    tmp_path: Path,
) -> None:
    root = tmp_path / "managed"
    root.mkdir()
    original = b"invalid: configuration\n"
    (root / "config.yml").write_bytes(original)
    installer, _ = make_installer(FinalizingRunner([], []))
    with pytest.raises(RealInstallError):
        installer.install(request(make_repo(tmp_path), root))
    assert (root / "config.yml").read_bytes() == original
    assert [path.name for path in root.iterdir()] == ["config.yml"]
    assert not list(tmp_path.glob(".managed.staging-*"))
    assert not list(tmp_path.glob(".managed.backup-*"))


def test_reinstall_staging_copy_preserves_config_mode(tmp_path: Path) -> None:
    import stat as stat_module

    from harpia.config.global_config import save_global_config

    root = tmp_path / "managed"
    root.mkdir()
    config_path = root / "config.yml"
    save_global_config(_valid_jev_document(), config_path)
    config_path.chmod(0o600)
    runner = FinalizingRunner([], [])
    installer, _ = make_installer(runner)
    installer.install(request(make_repo(tmp_path), root))
    # The staged copy itself already carries the preserved mode, and the
    # promoted finalized config never loosens it.
    assert runner.staged_config_modes == [0o600]
    assert stat_module.S_IMODE(config_path.stat().st_mode) == 0o600


def test_reinstall_preserves_secret_store_without_exposure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    import stat as stat_module

    from harpia.config.global_config import save_global_config
    from harpia.config.paths import secret_directory_path
    from harpia.secret_store import create_secret_store

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    synthetic_secret = "synthetic-jev-credential-value"
    store = create_secret_store()
    store.store("jev", synthetic_secret)
    secret_path = secret_directory_path() / "jev"
    secret_bytes = secret_path.read_bytes()
    secret_mode = stat_module.S_IMODE(secret_path.stat().st_mode)
    assert secret_bytes == synthetic_secret.encode()

    root = tmp_path / "managed"
    root.mkdir()
    save_global_config(_valid_jev_document(), root / "config.yml")
    runner = FinalizingRunner([], [])
    installer, _ = make_installer(runner)
    installer.install(request(make_repo(tmp_path), root))

    assert secret_path.read_bytes() == secret_bytes
    assert stat_module.S_IMODE(secret_path.stat().st_mode) == secret_mode
    assert synthetic_secret not in str(runner.calls)
    captured = capsys.readouterr()
    assert synthetic_secret not in captured.out
    assert synthetic_secret not in captured.err
    assert synthetic_secret.encode() not in (root / "config.yml").read_bytes()
    for path in root.rglob("*"):
        if path.is_file():
            assert synthetic_secret.encode() not in path.read_bytes(), path


def test_console_confirm_eof_declines_without_stdout_prompt(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.install.installer import ConsolePrompt

    def closed_input(*args: object) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", closed_input)
    assert ConsolePrompt().confirm("Write Harpia global configuration?") is False
    captured = capsys.readouterr()
    assert "Write Harpia global configuration?" not in captured.out
    assert "Write Harpia global configuration?" in captured.err


def test_installer_confirm_eof_is_typed_not_authorized(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.install.installer import ConsolePrompt

    def closed_input(*args: object) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", closed_input)
    installer, _ = make_installer()
    installer._prompt = ConsolePrompt()
    repo = make_repo(tmp_path)
    unauthenticated = InstallRequest(
        repository_root=repo, managed_root=tmp_path / "managed"
    )
    with pytest.raises(RealInstallError, match="not authorized"):
        installer.install(unauthenticated)
    captured = capsys.readouterr()
    assert "Traceback" not in captured.out
    assert "Traceback" not in captured.err
    assert "[y/N]" not in captured.out


@pytest.fixture
def forbid_jev_credentials(monkeypatch):
    from harpia import secret_store

    def forbidden(*args):
        pytest.fail("Non-Jev installation accessed a Jev credential boundary")

    monkeypatch.setattr(secret_store, "create_secret_store", forbidden)
    monkeypatch.setattr(secret_store, "read_secret_input", forbidden)


@pytest.mark.usefixtures("forbid_jev_credentials")
def test_install_transfers_typed_state_to_managed_interpreter(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    installer, runner = make_installer()

    installer.install(request(repo, managed))

    assert runner.calls[2][0][1:3] == ("-m", "pip")
    assert "wheel" in runner.calls[1][0]
    assert runner.calls[2][0][1:3] == ("-m", "pip")
    assert runner.calls[2][0][3] == "install"
    assert runner.calls[2][0][-1].endswith(".whl")
    import_call = next(
        call
        for call, _ in runner.calls
        if call[1:3] == ("-c", "import harpia.adapters.mcp.server")
    )
    assert import_call[1] == "-c"
    continuation = next(
        call for call, _ in runner.calls if "harpia.install.continuation" in call
    )
    assert continuation[:4] == (
        str(Path(continuation[0]).parent.parent.parent / ".venv" / "bin" / "python"),
        "-m",
        "harpia.install.continuation",
        "--state",
    )
    assert "--staging" in continuation
    state = json.loads(continuation[4])
    assert set(state) == {
        "managed_root",
        "endpoint_url",
        "model",
        "detected_harnesses",
        "compatible_harnesses",
        "model_preferences",
        "compute_target",
        "authorize_config",
        "provider",
    }


def test_install_does_not_start_managed_onboarding(
    tmp_path: Path,
) -> None:
    events: list[str] = []

    class Session:
        def commit(self) -> None:
            events.append("commit")

        def rollback(self) -> None:
            events.append("rollback")

    def start(interpreter: Path, request: InstallRequest, *, cwd: Path):
        del request
        assert interpreter.is_file()
        assert cwd.name.startswith(".managed.staging-")
        events.append("onboarding")
        return Session(), ManagedOnboardingResult("none", None, None, "unknown")

    repo = make_repo(tmp_path)
    installer = Installer(
        runner=FakeRunner([], []),
        venv_builder=FakeVenv(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
        managed_session_factory=start,
    )

    installer._prompt.choose = lambda *args: pytest.fail("unexpected harness selection")
    installer.install(
        InstallRequest(
            repository_root=repo,
            managed_root=tmp_path / "managed",
            authorize_config=True,
            provider="none",
        )
    )

    assert events == []


@pytest.mark.usefixtures("forbid_jev_credentials")
def test_install_skips_ollaya_and_gpu_and_stages_undecided_state(
    tmp_path: Path,
) -> None:
    class ForbiddenDetector:
        def detect(self) -> bool:
            raise AssertionError("disabled provider must not inspect Ollaya")

    class ForbiddenGpu:
        def detect(self) -> GpuInfo:
            raise AssertionError("disabled provider must not inspect GPU")

    repo = make_repo(tmp_path)
    runner = FakeRunner([], [])
    installer = Installer(
        runner=runner,
        venv_builder=FakeVenv(),
        prompt=Prompt(),
        ollaya_detector=ForbiddenDetector(),
        gpu_detector=ForbiddenGpu(),
        gateway=type(
            "ForbiddenGateway",
            (),
            {
                "probe": lambda self, endpoint: (_ for _ in ()).throw(
                    AssertionError("disabled provider must not probe")
                ),
                "discover_models": lambda self, endpoint: (_ for _ in ()).throw(
                    AssertionError("disabled provider must not discover")
                ),
                "verify_model": lambda self, endpoint, model: (_ for _ in ()).throw(
                    AssertionError("disabled provider must not verify")
                ),
            },
        )(),
        system_name="Linux",
    )
    install_request = InstallRequest(
        repository_root=repo,
        managed_root=tmp_path / "managed-none",
        authorize_config=True,
        provider=None,
    )

    installer.install(install_request)

    continuation_states = [
        json.loads(args[args.index("--state") + 1])
        for args, _ in runner.calls
        if "harpia.install.continuation" in args
    ]
    assert len(continuation_states) == 2
    assert all(state["provider"] == "undecided" for state in continuation_states)
    assert all(state["endpoint_url"] is None for state in continuation_states)
    assert all(state["model"] is None for state in continuation_states)
    assert all(state["compute_target"] == "unknown" for state in continuation_states)
    assert not runner.shell_calls


@pytest.mark.parametrize(
    "existing,replace,scenario",
    [
        (False, False, "success"),
        (True, False, "reuse"),
        (True, True, "replace"),
        (False, False, "staging failure"),
        (True, False, "invalid authentication"),
        (False, False, "bad readiness"),
        (False, False, "invalid selection"),
        (False, False, "storage unavailable"),
        (True, True, "bad readiness"),
        (False, False, "store failed"),
        (False, False, "provider unavailable"),
    ],
)
def test_jev_enrollment(
    tmp_path, monkeypatch, capsys, existing, replace, scenario
) -> None:
    import httpx

    from harpia import secret_store
    from harpia.config.global_config import load_global_config
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.finalization import finalize_local_installation
    from harpia.install.staging import StagingLifecycle

    old, new = "synthetic-old-token", "synthetic-new-token"
    saved = {"jev": old} if existing else {}
    credential = old if existing and not replace else new
    events = []

    class Store:
        def lookup(self, reference):
            assert reference == "jev"
            if scenario == "storage unavailable":
                raise secret_store.SecretStoreError("unavailable")
            return saved.get(reference)

        def store(self, reference, secret, *, confirm_replace=False):
            assert reference == "jev" and confirm_replace == replace
            assert events[-1] == "readiness"
            if scenario == "store failed":
                raise secret_store.SecretStoreError("unavailable")
            saved[reference] = secret
            events.append("stored")

    class JevPrompt(Prompt):
        def choose(self, message, options):
            if message == "Choose a System One provider":
                assert "Use Jev" in options
                return "Use Jev"
            assert tuple(options) == ("first", "selected")
            return "" if scenario == "invalid selection" else "selected"

        def confirm(self, message):
            assert existing and "replace" in message.lower()
            return replace

    def hidden(prompt):
        events.append("input")
        return new

    def discover(url, *, headers, timeout):
        assert url == "https://api.typesafe.ai/v1/models"
        assert headers["Authorization"] == f"Bearer {credential}"
        events.append("discovery")
        if scenario == "invalid authentication":
            return httpx.Response(401)
        if scenario == "provider unavailable":
            return httpx.Response(503)
        models = [{"name": "first"}, {"name": "selected"}]
        return httpx.Response(200, json={"models": models})

    def verify(url, *, headers, json, timeout):
        assert url == "https://api.typesafe.ai/v1/systemone"
        assert headers["Authorization"] == f"Bearer {credential}"
        assert json["model"] == "selected"
        assert saved == ({"jev": old} if existing else {})
        events.append("readiness")
        if scenario == "bad readiness":
            return httpx.Response(200, json={})
        return httpx.Response(
            200,
            json={
                "model": "effective",
                "usage": {"input_tokens": 1, "output_tokens": 1},
                "answers": {
                    "decision": {
                        "type": "choice",
                        "value": "ready",
                        "confidence": 1,
                        "probabilities": {"ready": 1},
                    }
                },
            },
        )

    def stage(self, *, root, continuation, **kwargs):
        if scenario == "staging failure":
            raise RealInstallError("staging failed")
        root.mkdir()
        state = ContinuationState.from_mapping(json.loads(continuation.as_json()))
        assert credential not in state.as_json()
        finalize_local_installation(state, staging=True)
        return (), ()

    monkeypatch.setattr(secret_store, "create_secret_store", Store)
    monkeypatch.setattr(secret_store, "read_secret_input", hidden)
    monkeypatch.setattr(httpx, "get", discover)
    monkeypatch.setattr(httpx, "post", verify)
    monkeypatch.setattr(StagingLifecycle, "install", stage)
    from harpia.install.onboarding import enroll_jev

    root = tmp_path / "managed"

    def enroll_and_finalize():
        selected = enroll_jev(JevPrompt())
        state = ContinuationState(
            managed_root=root, endpoint_url="https://api.typesafe.ai",
            model=selected, detected_harnesses=("Codex",),
            compatible_harnesses=("Codex",), model_preferences=(),
            compute_target="remote", authorize_config=True, provider="jev",
        )
        stage(None, root=root, continuation=state)

    errors = {
        "bad readiness": "response",
        "invalid authentication": "authentication",
        "storage unavailable": "storage",
        "invalid selection": "selection",
        "staging failure": "staging failed",
        "store failed": "storage",
        "provider unavailable": "provider unavailable",
    }
    if scenario in errors:
        with pytest.raises(RealInstallError, match=errors[scenario]) as failure:
            enroll_and_finalize()
        assert credential not in str(failure.value)
    else:
        enroll_and_finalize()
        config_path = root / "config.yml"
        config = load_global_config(config_path).decider
        assert (
            config.provider,
            config.auth_reference,
            config.model,
            config.compute_target,
            config.endpoint_url,
        ) == (
            "jev",
            "jev",
            "selected",
            "remote",
            "https://api.typesafe.ai",
        )
        assert credential not in config_path.read_text()
    wrote = scenario in {"success", "replace", "staging failure"}
    assert ("stored" in events) == wrote
    assert saved == ({"jev": new} if wrote else {"jev": old} if existing else {})
    assert ("input" in events) == (
        (not existing or replace) and scenario != "storage unavailable"
    )
    assert credential not in str(capsys.readouterr())


def test_continuation_failure_resets_disposable_root(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "old-user-content").write_text("old", encoding="utf-8")
    installer, _ = make_installer(
        FakeRunner([], [], Result(1, stderr="managed phase failed"))
    )

    with pytest.raises(RealInstallError, match="continuation failed"):
        installer.install(request(repo, managed))
    assert managed.exists()
    assert (managed / "old-user-content").read_text(encoding="utf-8") == "old"


def test_reinstall_resets_root_without_manifest_or_ownership(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "config.yml").write_text("old", encoding="utf-8")
    (managed / "manifest.yml").write_text("legacy", encoding="utf-8")
    installer, _ = make_installer()

    installer.install(request(repo, managed))

    assert not (managed / "manifest.yml").exists()
    config = managed / "config.yml"
    assert not config.exists() or config.read_text(encoding="utf-8") != "old"


def _write_offline_test_package(repository: Path) -> None:
    repository.mkdir()
    (repository / "pyproject.toml").write_text(
        """[build-system]
requires = []
build-backend = "backend"
backend-path = ["."]

[project]
name = "managed-continuation-fixture"
version = "0.0.0"
""",
        encoding="utf-8",
    )
    (repository / "backend.py").write_text(
        r"""from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

NAME = "managed_continuation_fixture-0.0.0"
DIST_INFO = NAME + ".dist-info"
FILES = {
    "harpia/__init__.py": "",
    "harpia/adapters/__init__.py": "",
    "harpia/adapters/cli/__init__.py": "",
    "harpia/adapters/cli/app.py": "def main(): print('fixture harpia')\n",
    "harpia/adapters/mcp/__init__.py": "",
    "harpia/adapters/mcp/server.py": "def main(): print('fixture mcp')\n",
    "harpia/install/__init__.py": "",
    "harpia/install/continuation.py": r'''
import json
import sys
from pathlib import Path

def main():
    state = json.loads(sys.argv[sys.argv.index("--state") + 1])
    root = Path(state["managed_root"])
    (root / "bin").mkdir(parents=True, exist_ok=True)
    if "--staging" not in sys.argv:
        (root / "bin" / "harpia").write_text("fixture launcher", encoding="utf-8")
        (root / "bin" / "harpia-mcp").write_text(
            "fixture mcp launcher", encoding="utf-8"
        )
    (root / "managed-continuation.json").write_text(
        json.dumps({"executable": sys.executable, "state": state}), encoding="utf-8"
    )
    (root / "config.yml").write_text("managed: true\n", encoding="utf-8")
    registrations = []
    if "--staging" not in sys.argv:
        for harness in state["compatible_harnesses"]:
            target_name = {
                "OpenCode": "opencode.json",
                "Codex": "config.toml",
                "Claude Code": ".claude.json",
            }[harness]
            if harness == "OpenCode":
                definition = {
                            "type": "local",
                            "command": [str(root / "bin/harpia-mcp")],
                            "protocol": "2026-07-28",
                        }
                target = Path.home() / ".config" / "opencode" / "opencode.json"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    json.dumps({"mcp": {"servers": {"harpia": definition}}}),
                    encoding="utf-8",
                )
            elif harness == "Claude Code":
                definition = {
                    "type": "stdio", "command": str(root / "bin/harpia-mcp"), "args": []
                }
            else:
                definition = {"command": str(root / "bin/harpia-mcp"), "args": []}
            registrations.append(
                {
                    "harness": harness, "scope": "user", "name": "harpia",
                    "status": "completed", "definition": definition,
                    "target": str(root / target_name), "message": "", "owned": True,
                }
            )
    print(
        json.dumps(
            {"status": "completed", "warnings": [], "registrations": registrations}
        )
    )

if __name__ == "__main__":
    main()
''',
}
METADATA = "Metadata-Version: 2.1\nName: managed-continuation-fixture\nVersion: 0.0.0\n"
WHEEL = (
    "Wheel-Version: 1.0\nGenerator: fixture\n"
    "Root-Is-Purelib: true\nTag: py3-none-any\n"
)

def _metadata(path):
    path.mkdir(parents=True, exist_ok=True)
    (path / "METADATA").write_text(METADATA)
    (path / "WHEEL").write_text(WHEEL)
    return path.name

def prepare_metadata_for_build_wheel(metadata_directory, config_settings=None):
    return _metadata(Path(metadata_directory) / DIST_INFO)

def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    filename = NAME + "-py3-none-any.whl"
    with ZipFile(Path(wheel_directory) / filename, "w", ZIP_DEFLATED) as archive:
        for name, content in FILES.items():
            archive.writestr(name, content)
        archive.writestr(DIST_INFO + "/METADATA", METADATA)
        archive.writestr(DIST_INFO + "/WHEEL", WHEEL)
        archive.writestr(DIST_INFO + "/RECORD", "")
    return filename
""",
        encoding="utf-8",
    )


def test_production_lifecycle_imports_current_mcp_from_managed_venv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repository = tmp_path / "repository"
    shutil.copytree(
        Path(__file__).parents[1],
        repository,
        ignore=shutil.ignore_patterns(
            ".git",
            ".venv",
            "build",
            "dist",
            "*.egg-info",
            ".mypy_cache",
            ".pytest_cache",
            ".ruff_cache",
        ),
    )
    stale = repository / "build" / "lib" / "harpia" / "adapters" / "mcp"
    stale.mkdir(parents=True)
    (stale / "server.py").write_text("STALE_MCP = True\n", encoding="utf-8")

    harness_bin = tmp_path / "production-harness-bin"
    harness_bin.mkdir()
    opencode = harness_bin / "opencode"
    opencode.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        "if sys.argv[1:] == ['--version']:\n"
        "    print('opencode 2.1.0')\n"
        "elif sys.argv[1:3] == ['mcp', 'add']:\n"
        "    path = os.path.join(os.environ['HOME'], '.config', 'opencode', "
        "'opencode.json')\n"
        "    os.makedirs(os.path.dirname(path), exist_ok=True)\n"
        "    with open(path, 'w', encoding='utf-8') as stream:\n"
        "        json.dump({'mcp': {'servers': {'harpia': "
        "{'type': 'local', 'command': [sys.argv[-1]]}}}}, stream)\n"
        "else:\n"
        '    print(\'{"location":{"directory":"."},"data":[{"name":"harpia","status":{"status":"connected"},"integrationID":"local"}]}\')\n',  # noqa: E501
        encoding="utf-8",
    )
    opencode.chmod(0o755)
    monkeypatch.setenv(
        "PATH", str(harness_bin) + os.pathsep + os.environ.get("PATH", "")
    )

    managed = tmp_path / "managed"
    installer = Installer(
        runner=SubprocessRunner(),
        venv_builder=LocalVenvBuilder(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )

    installer.install(request(repository, managed))

    imported = subprocess.run(
        [
            str(managed / ".venv" / "bin" / "python"),
            "-c",
            "import harpia.adapters.mcp.server as server; "
            "print(server.__file__); print(hasattr(server, 'main'))",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert imported.returncode == 0, imported.stderr
    assert str(managed / ".venv") in imported.stdout
    assert "STALE_MCP" not in imported.stdout


def test_real_fixture_executes_installed_continuation(tmp_path: Path) -> None:
    repository = tmp_path / "fixture"
    _write_offline_test_package(repository)
    managed = tmp_path / "managed"
    installer = Installer(
        runner=SubprocessRunner(),
        venv_builder=LocalVenvBuilder(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )

    installer.install(request(repository, managed))

    evidence = json.loads((managed / "managed-continuation.json").read_text())
    assert (
        Path(evidence["executable"]).resolve()
        == (managed / ".venv" / "bin" / "python").resolve()
    )
    assert evidence["state"]["managed_root"] == str(managed)
    assert "harpia/install/continuation.py" in (repository / "backend.py").read_text(
        encoding="utf-8"
    )
    config = managed / ".venv" / "pyvenv.cfg"
    config.write_text(
        "\n".join(
            f"home = {tmp_path / 'missing-base'}" if line.startswith("home =") else line
            for line in config.read_text().splitlines()
        ) + "\n"
    )
    installer.install(request(repository, managed))
    assert (managed / ".venv" / "bin" / "python").is_file()
    assert json.loads((managed / "managed-continuation.json").read_text())["state"][
        "managed_root"
    ] == str(managed)


def test_uninstall_removes_disposable_root_after_authorization(tmp_path: Path) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "config.yml").write_text("replace", encoding="utf-8")
    result = apply_uninstall(managed, authorized=False)
    assert not result.applied and managed.exists()
    result = apply_uninstall(managed, authorized=True)
    assert result.applied and result.root_removed and not managed.exists()


def test_failed_install_can_retry_without_stale_runtime_reference(
    tmp_path: Path,
) -> None:
    class RetryRunner(FakeRunner):
        fail_once = True

        def run(
            self, args: Sequence[str], *, cwd: Path | None = None, env=None
        ) -> Result:
            if "harpia.install.continuation" in args and self.fail_once:
                self.fail_once = False
                self.calls.append((tuple(args), cwd))
                return Result(1, stderr="managed phase failed")
            return super().run(args, cwd=cwd, env=env)

    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "old-runtime").write_text("usable", encoding="utf-8")
    runner = RetryRunner([], [])
    installer, _ = make_installer(runner)

    with pytest.raises(RealInstallError):
        installer.install(request(repo, managed))
    assert (managed / "old-runtime").read_text(encoding="utf-8") == "usable"

    installer.install(request(repo, managed))
    assert not (managed / "old-runtime").exists()
    assert (managed / "config.yml").exists()


def test_reinstall_migrates_staging_launcher_and_jsonc_registration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.registration as registration_module
    from harpia.adapters.harness import OpenCodeAdapter
    from harpia.install import continuation as continuation_module
    from harpia.install.continuation import finalize_installation
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.paths import external_launcher_path

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "old-runtime").write_text("usable", encoding="utf-8")
    old_staging = tmp_path / ".old-staging"
    old_interpreter = old_staging / ".venv" / "bin" / "python"
    old_interpreter.parent.mkdir(parents=True)
    old_interpreter.write_text("old", encoding="utf-8")
    external_launcher_path().parent.mkdir(parents=True)
    external_launcher_path().write_bytes(
        launcher_content(old_interpreter, "harpia.adapters.cli.app", "harpia")
    )
    config = home / ".config" / "opencode" / "opencode.jsonc"
    config.parent.mkdir(parents=True)
    old_mcp = old_staging / "bin" / "harpia-mcp"
    config.write_text(
        json.dumps(
            {
                "theme": "dark",
                "mcp": {
                    "servers": {
                        "other": {"type": "local", "command": ["other"]},
                        "harpia": {"type": "local", "command": [str(old_mcp)]},
                    }
                },
            }
        )[:-1]
        + ",\n}\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        continuation_module, "verify_managed_runtime", lambda root: "test smoke"
    )
    adapter = OpenCodeAdapter(home=home)
    from harpia.install import installer as installer_module
    from harpia.install.harness_detection import HarnessDetection

    monkeypatch.setattr(
        installer_module,
        "require_compatible_harnesses",
        lambda runner: HarnessDetection(("OpenCode",), ("OpenCode",), ()),
    )
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"OpenCode": adapter},
    )

    class ProductionRunner(FakeRunner):
        def run(self, args, *, cwd=None, env=None) -> Result:
            if "harpia.install.continuation" not in args:
                return super().run(args, cwd=cwd, env=env)
            state = ContinuationState.from_mapping(
                json.loads(args[args.index("--state") + 1])
            )
            staging = "--staging" in args
            previous = (
                Path(args[args.index("--previous-root") + 1])
                if "--previous-root" in args
                else None
            )
            warnings, registrations = finalize_installation(
                state, staging=staging, register=not staging, previous_root=previous
            )
            from harpia.install.continuation import _registration_mapping

            return Result(
                0,
                json.dumps(
                    {
                        "status": "completed",
                        "warnings": list(warnings),
                        "registrations": [
                            _registration_mapping(item) for item in registrations
                        ],
                    }
                ),
            )

    installer, _ = make_installer(ProductionRunner([], []))
    installer.install(request(repo, managed))

    assert external_launcher_path().read_bytes() == launcher_content(
        managed / ".venv" / "bin" / "python", "harpia.adapters.cli.app", "harpia"
    )
    document = json.loads(_strip_jsonc(config.read_text(encoding="utf-8")))
    assert document["mcp"]["servers"]["harpia"]["command"] == [
        str(managed / "bin" / "harpia-mcp")
    ]
    assert document["mcp"]["servers"]["other"] == {
        "type": "local",
        "command": ["other"],
    }
    assert not list(tmp_path.glob(".managed.backup-*"))


def test_failed_promotion_restores_old_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "old-runtime").write_text("usable", encoding="utf-8")
    installer, _ = make_installer()
    original_rename = Path.rename

    def fail_promotion(self: Path, target: Path) -> Path:
        if self.name.startswith(".managed.staging-") and Path(target) == managed:
            raise OSError("promotion failed")
        return original_rename(self, target)

    monkeypatch.setattr(Path, "rename", fail_promotion)
    with pytest.raises(OSError, match="promotion failed"):
        installer.install(request(repo, managed))

    assert (managed / "old-runtime").read_text(encoding="utf-8") == "usable"
    assert not list(tmp_path.glob(".managed.backup-*"))
    assert not list(tmp_path.glob(".managed.staging-*"))


def test_backup_cleanup_is_post_commit_and_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "old-runtime").write_text("usable", encoding="utf-8")
    installer, _ = make_installer()
    import harpia.install.staging as staging_module

    original_rmtree = staging_module.shutil.rmtree

    def fail_backup_cleanup(path: Path, *args, **kwargs) -> None:
        if Path(path).name.startswith(".managed.backup-"):
            raise OSError("backup cleanup failed")
        original_rmtree(path, *args, **kwargs)

    monkeypatch.setattr(staging_module.shutil, "rmtree", fail_backup_cleanup)
    result = installer.install(request(repo, managed))

    assert managed.is_dir()
    assert not (managed / "old-runtime").exists()
    assert list(tmp_path.glob(".managed.backup-*"))
    assert any("backup cleanup failed" in warning for warning in result.warnings)


def test_registration_failure_after_swap_restores_runtime_and_external_refs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    import harpia.install.registration as registration_module
    from harpia.adapters.harness import RegistrationResult
    from harpia.install.continuation import finalize_installation
    from harpia.install.continuation_state import ContinuationState
    from harpia.install.paths import external_launcher_path

    class Adapter:
        def __init__(self, name: str, *, fail: bool) -> None:
            self.harness = name
            self.fail = fail
            self.target = tmp_path / f"{name}.json"

        def register(self, server, *, previously_owned=False):
            del previously_owned
            self.target.write_text(server.name, encoding="utf-8")
            return RegistrationResult(
                self.harness,
                "user",
                server.name,
                "failed" if self.fail else "completed",
                {"command": list(server.command)},
                self.target,
                message="injected failure" if self.fail else "",
                owned=not self.fail,
            )

    first = Adapter("first", fail=False)
    second = Adapter("second", fail=True)
    first.target.write_text("old-first", encoding="utf-8")
    second.target.write_text("old-second", encoding="utf-8")
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"first": first, "second": second},
    )

    class ProductionContinuationRunner(FakeRunner):
        def run(self, args: Sequence[str], *, cwd=None, env=None) -> Result:
            if "harpia.install.continuation" not in args:
                return super().run(args, cwd=cwd, env=env)
            state = ContinuationState.from_mapping(
                json.loads(args[args.index("--state") + 1])
            )
            staging = "--staging" in args
            previous_index = (
                args.index("--previous-root") + 1 if "--previous-root" in args else None
            )
            previous_root = Path(args[previous_index]) if previous_index else None
            try:
                warnings, registrations = finalize_installation(
                    state,
                    register=not staging,
                    staging=staging,
                    previous_root=previous_root,
                )
            except Exception as exc:
                return Result(1, stderr=str(exc))
            from harpia.install.continuation import _registration_mapping

            return Result(
                0,
                json.dumps(
                    {
                        "status": "completed",
                        "warnings": list(warnings),
                        "registrations": [
                            _registration_mapping(item) for item in registrations
                        ],
                    }
                ),
            )

    repo = make_repo(tmp_path)
    managed = tmp_path / "managed"
    (managed / ".venv" / "bin").mkdir(parents=True)
    (managed / ".venv" / "bin" / "python").write_text("old", encoding="utf-8")
    (managed / "old-runtime").write_text("usable", encoding="utf-8")
    old_launcher = launcher_content(
        managed / ".venv" / "bin" / "python", "harpia.adapters.cli.app", "harpia"
    )
    external_launcher_path().parent.mkdir(parents=True)
    external_launcher_path().write_bytes(old_launcher)
    installer, _ = make_installer(ProductionContinuationRunner([], []))
    restore_events: list[str] = []
    restore_references = installer._restore_lifecycle_references

    def observe_reference_restore(harness_before, external_before, root) -> None:
        backup = next(tmp_path.glob(".managed.backup-*"))
        assert root.is_dir() and not (root / "old-runtime").exists()
        assert (backup / "old-runtime").read_text(encoding="utf-8") == "usable"
        restore_events.append("references-restored-before-root-recovery")
        restore_references(harness_before, external_before, root)

    monkeypatch.setattr(
        installer, "_restore_lifecycle_references", observe_reference_restore
    )
    with pytest.raises(RealInstallError, match="continuation failed"):
        installer.install(request(repo, managed))

    assert restore_events == ["references-restored-before-root-recovery"]
    assert (managed / "old-runtime").read_text(encoding="utf-8") == "usable"
    assert external_launcher_path().read_bytes() == old_launcher
    assert first.target.read_text(encoding="utf-8") == "old-first"
    assert second.target.read_text(encoding="utf-8") == "old-second"


def test_ollaya_gateway_uses_minimal_typed_request_and_recognizes_model_not_found(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import io
    import urllib.error

    from harpia.install.installer import UrllibOllayaGateway

    requests = []

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        if json.loads(request.data)["model"] == "harpia-installer-nonexistent-model":
            raise urllib.error.HTTPError(
                request.full_url,
                404,
                "Not Found",
                {},
                io.BytesIO(b'{"error":"missing","code":"MODEL_NOT_FOUND"}'),
            )

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return None

            def read(self):
                return json.dumps(
                    {
                        "answer": {"type": "choice", "value": "unavailable"},
                        "probabilities": {"unavailable": 1.0},
                        "total_duration": 1,
                        "eval_duration": 1,
                    }
                ).encode()

        return Response()

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    gateway = UrllibOllayaGateway(timeout_seconds=2)
    endpoint = OllayaEndpoint.from_url("http://ollaya.example.test")

    with pytest.raises(ModelNotFoundError):
        gateway.verify_model(endpoint, "harpia-installer-nonexistent-model")
    verification = gateway.verify_model(endpoint, "selected:model")

    assert verification.answer == "unavailable"
    assert len(requests) == 2
    for request, timeout in requests:
        assert request.full_url == endpoint.decide_url
        assert request.method == "POST"
        assert timeout == 2
        payload = json.loads(request.data)
        assert set(payload) == {"model", "state", "questions"}
        assert payload["questions"]["harpia_liveness"]["criteria"] == [
            "responded",
            "unavailable",
        ]


def test_managed_runtime_smoke_reports_paths_and_sanitized_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.install import continuation

    root = tmp_path / "managed"
    interpreter = root / ".venv/bin/python"
    launcher = root / "bin/harpia-mcp"
    interpreter.parent.mkdir(parents=True)
    launcher.parent.mkdir(parents=True)
    interpreter.write_text("python", encoding="utf-8")
    launcher.write_text("launcher", encoding="utf-8")
    monkeypatch.setattr(continuation.sys, "executable", str(interpreter))

    def runner(args, **kwargs):
        assert args == [str(launcher)]
        assert kwargs["timeout"] == 5.0
        return Result(1, stderr="child failed password=secret-value")

    with pytest.raises(RuntimeError, match="child failed"):
        continuation.verify_managed_runtime(root, runner=runner)
    output = capsys.readouterr().err
    assert str(interpreter) in output
    assert str(launcher) in output
    assert "password=secret-value" not in output
    assert "child failed" in output


def test_install_detects_all_harnesses_without_selection(tmp_path: Path, monkeypatch):
    from harpia.install import installer as module

    captured = []

    def install(self, **kwargs):
        captured.append(kwargs["continuation"])
        return (), ()

    monkeypatch.setattr(module.StagingLifecycle, "install", install)
    instance, _ = make_installer()
    instance._prompt.choose = lambda *args: pytest.fail("unexpected harness selection")
    instance.install(
        InstallRequest(
            repository_root=make_repo(tmp_path),
            managed_root=tmp_path / "managed",
            provider="none",
            authorize_config=True,
        )
    )
    assert captured[0].detected_harnesses == ("OpenCode", "Codex", "Claude Code")
    assert captured[0].compatible_harnesses == captured[0].detected_harnesses


@pytest.mark.parametrize("managed_session", [False, True])
@pytest.mark.parametrize("harness_link", ["parent", "file"])
def test_installer_failure_preserves_symlinked_references_and_restores_safe_files(
    tmp_path, monkeypatch, managed_session, harness_link
):
    home = Path.home()
    home.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    protected = outside / "config.toml"
    protected.write_bytes(b"protected harness")
    os.utime(protected, ns=(1000000000, 1000000000))
    if harness_link == "parent":
        (home / ".codex").symlink_to(outside, target_is_directory=True)
    else:
        (home / ".codex").mkdir()
        (home / ".codex" / "config.toml").symlink_to(protected)
    safe_harness = home / ".claude.json"
    safe_harness.write_bytes(b"old harness")
    launchers = home / ".local" / "bin"
    launchers.mkdir(parents=True)
    protected_launcher = outside / "launcher"
    protected_launcher.write_bytes(b"protected launcher")
    os.utime(protected_launcher, ns=(1000000000, 1000000000))
    (launchers / "harpia").symlink_to(protected_launcher)
    safe_launcher = launchers / "harpia-mcp"
    safe_launcher.write_bytes(b"old launcher")

    class FailingRunner(FakeRunner):
        def run(self, args, *, cwd=None, env=None):
            if "harpia.install.continuation" in args and "--staging" not in args:
                safe_harness.write_bytes(b"partial harness")
                safe_launcher.write_bytes(b"partial launcher")
                return Result(1, stderr="synthetic final failure")
            return super().run(args, cwd=cwd, env=env)

    class Session:
        def rollback(self):
            pass

        def commit(self):
            pass

    def start(*args, **kwargs):
        return Session(), ManagedOnboardingResult("none", None, None, "unknown")

    runner = FailingRunner([], [])
    installer, _ = make_installer(runner)
    if managed_session:
        installer._managed_session_factory = start
    repo = make_repo(tmp_path)
    with pytest.raises(RealInstallError, match="synthetic final failure"):
        installer.install(
            InstallRequest(
                repo,
                tmp_path / "managed",
                provider="none",
                authorize_config=True,
            )
        )
    assert protected.read_bytes() == b"protected harness"
    assert protected.stat().st_mtime_ns == 1000000000
    assert protected_launcher.read_bytes() == b"protected launcher"
    assert protected_launcher.stat().st_mtime_ns == 1000000000
    assert (launchers / "harpia").is_symlink()
    assert safe_harness.read_bytes() == b"old harness"
    assert safe_launcher.read_bytes() == b"old launcher"
    assert not (tmp_path / "managed").exists()


@pytest.mark.parametrize("managed_session", [False, True])
def test_installer_rejects_symlinked_launcher_parent_before_mutation(
    tmp_path, managed_session
):
    home = Path.home()
    (home / ".local").mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    protected = outside / "harpia"
    protected.write_bytes(b"protected")
    os.utime(protected, ns=(1000000000, 1000000000))
    (home / ".local" / "bin").symlink_to(outside, target_is_directory=True)
    installer, runner = make_installer()
    if managed_session:
        installer._managed_session_factory = lambda *a, **kw: pytest.fail(
            "must not start"
        )
    with pytest.raises(RealInstallError, match="symlinked path component"):
        installer.install(
            InstallRequest(
                make_repo(tmp_path),
                tmp_path / "managed",
                provider="none",
                authorize_config=True,
            )
        )
    assert protected.read_bytes() == b"protected"
    assert protected.stat().st_mtime_ns == 1000000000
    assert not runner.calls
    assert not (outside / "harpia-mcp").exists()


@pytest.mark.parametrize("managed_session", [False, True])
def test_installer_reports_incomplete_lifecycle_reference_recovery(
    tmp_path, monkeypatch, managed_session
):
    home = Path.home()
    home.mkdir()
    target = home / ".claude.json"
    target.write_bytes(b"old")
    write = Path.write_bytes

    def fail_restore(path, content):
        if path == target and content == b"old":
            raise OSError("synthetic recovery failure")
        return write(path, content)

    monkeypatch.setattr(Path, "write_bytes", fail_restore)

    class Runner(FakeRunner):
        def run(self, args, *, cwd=None, env=None):
            if "harpia.install.continuation" in args and "--staging" not in args:
                target.write_bytes(b"partial")
                return Result(1, stderr="final failure")
            return super().run(args, cwd=cwd, env=env)

    class Session:
        def rollback(self):
            pass

        def commit(self):
            pass

    installer, _ = make_installer(Runner([], []))
    if managed_session:
        installer._managed_session_factory = lambda *a, **kw: (
            Session(),
            ManagedOnboardingResult("none", None, None, "unknown"),
        )
    with pytest.raises(
        RealInstallError,
        match="safe lifecycle rollback failed.*synthetic recovery failure",
    ):
        installer.install(
            InstallRequest(
                make_repo(tmp_path),
                tmp_path / "managed",
                provider="none",
                authorize_config=True,
            )
        )
    assert target.read_bytes() == b"partial"
