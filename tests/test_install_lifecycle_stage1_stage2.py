from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import sysconfig
from pathlib import Path
from types import SimpleNamespace

import pytest

import harpia
from harpia.adapters.harness import ClaudeCodeAdapter
from harpia.install.continuation import finalize_installation
from harpia.install.continuation_state import ContinuationState
from harpia.install.contracts import ModelNotFoundError
from harpia.install.flow import DecisionVerification, OllayaEndpoint, TagsResponse
from harpia.install.installer import GpuInfo, Installer, InstallRequest
from harpia.install.paths import launcher_content
from harpia.install.uninstaller import apply_uninstall, build_uninstall_plan


@pytest.fixture(autouse=True)
def fake_selected_harness_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bin_dir = tmp_path / "harness-bin"
    bin_dir.mkdir()
    for name in ("opencode", "codex", "claude"):
        executable = bin_dir / name
        executable.write_text(
            "#!/bin/sh\nif [ \"$1\" = \"--version\" ]; then printf 'opencode 2.1.0\n'; else printf 'harpia connected\n'; fi\n", encoding="utf-8"  # noqa: E501
        )
        executable.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", ""))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "home" / ".config"))


class Runner:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[str, ...], Path | None]] = []

    def run(self, args, *, cwd=None, env=None):
        del env
        self.calls.append((tuple(args), cwd))
        if tuple(args) == ("opencode", "--version"):
            return SimpleNamespace(returncode=0, stdout="opencode 2.1.0\n", stderr="")
        if "pip" in args and "wheel" in args:
            wheel_dir = Path(args[args.index("--wheel-dir") + 1])
            wheel_dir.mkdir(parents=True, exist_ok=True)
            (wheel_dir / "fixture-py3-none-any.whl").write_bytes(b"wheel")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if len(args) >= 3 and args[1] == "-c" and "find_spec('harpia')" in args[2]:
            purelib = Path(sysconfig.get_paths()["purelib"]).resolve()
            return SimpleNamespace(
                returncode=0,
                stdout=json.dumps(
                    {
                        "origin": str(purelib / "harpia" / "__init__.py"),
                        "purelib": str(purelib),
                    }
                ),
                stderr="",
            )
        if "harpia.install.continuation" in args:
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
                        target = config_home / ".config" / "opencode" / "opencode.json"
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_text(
                            json.dumps({"mcp": {"servers": {"harpia": definition}}}),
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
            return SimpleNamespace(
                returncode=0,
                stdout=(
                    json.dumps(
                        {
                            "status": "completed",
                            "warnings": [],
                            "registrations": registrations,
                        }
                    )
                    + "\n"
                ),
                stderr="",
            )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    def run_shell(self, command):
        del command
        return SimpleNamespace(returncode=0, stdout="", stderr="")


class Venv:
    def create(self, path: Path) -> None:
        (path / "bin").mkdir(parents=True)
        (path / "bin" / "python").write_text("managed", encoding="utf-8")


class Prompt:
    def confirm(self, message: str) -> bool:
        del message
        return True

    def choose(self, message: str, options: tuple[str, ...]) -> str:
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
            raise ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND")
        return DecisionVerification("choice", "ready", {"ready": 1.0}, 1, 1)


def test_install_apply_survives_unicode_incompatible_harness_diagnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import paths
    from harpia.install import installer as installer_module

    class IncompatibleUnicodeRunner(Runner):
        def run(self, args, *, cwd=None, env=None):
            if tuple(args) == ("opencode", "--version"):
                return SimpleNamespace(
                    returncode=0, stdout="opencode 1.0.0 — café ünïcode\n", stderr=""
                )
            return super().run(args, cwd=cwd, env=env)

    class AsciiTerminal(io.TextIOWrapper):
        def isatty(self) -> bool:
            return True

        def fileno(self) -> int:
            return 1

    raw = io.BytesIO()
    output = AsciiTerminal(raw, encoding="ascii", errors="strict", write_through=True)
    monkeypatch.setattr(sys, "stdout", output)
    repository = tmp_path / "source"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='fixture'\n")
    root = tmp_path / "managed"
    monkeypatch.setattr(paths, "managed_installation_path", lambda: root)
    instance = Installer(
        runner=IncompatibleUnicodeRunner(), venv_builder=Venv(), prompt=Prompt(),
        ollaya_detector=Detector(), gpu_detector=Gpu(), gateway=Gateway(),
    )
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: instance
    )
    assert installer_module.main(["--apply", "--repo-root", str(repository)]) == 0
    assert b"Finalizing under the managed interpreter" in raw.getvalue()
    assert (root / "config.yml").exists()


def test_install_terminal_activity_starts_after_authorization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import paths
    from harpia.install import installer as installer_module

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    output = Terminal()
    monkeypatch.setattr(sys, "stdout", output)
    repository = tmp_path / "source"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='fixture'\n")
    root = tmp_path / "managed"
    monkeypatch.setattr(paths, "managed_installation_path", lambda: root)

    class CheckingPrompt(Prompt):
        def confirm(self, message: str) -> bool:
            assert "Creating managed virtual environment" not in output.getvalue()
            return super().confirm(message)

    installer = Installer(
        runner=Runner(),
        venv_builder=Venv(),
        prompt=CheckingPrompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
    )
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: installer
    )
    assert installer_module.main(["--apply", "--repo-root", str(repository)]) == 0
    assert output.getvalue().count("██╗  ██╗") == 1
    assert "Creating managed virtual environment" in output.getvalue()
    assert "Finalizing under the managed interpreter" in output.getvalue()


@pytest.mark.parametrize("width", [30, 80])
def test_install_apply_survives_ascii_terminal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, width: int
) -> None:
    from harpia.config import paths
    from harpia.install import installer as installer_module

    class AsciiTerminal(io.TextIOWrapper):
        def isatty(self) -> bool:
            return True

        def fileno(self) -> int:
            return 1

    raw = io.BytesIO()
    output = AsciiTerminal(raw, encoding="ascii", errors="strict", write_through=True)
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(
        os, "get_terminal_size", lambda fd: os.terminal_size((width, 24))
    )
    repository = tmp_path / "source"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='fixture'\n")
    root = tmp_path / "managed"
    monkeypatch.setattr(paths, "managed_installation_path", lambda: root)
    instance = Installer(
        runner=Runner(), venv_builder=Venv(), prompt=Prompt(),
        ollaya_detector=Detector(), gpu_detector=Gpu(), gateway=Gateway(),
    )
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: instance
    )
    assert installer_module.main(["--apply", "--repo-root", str(repository)]) == 0
    assert b"HARPIA" in raw.getvalue()
    assert b"Finalizing under the managed interpreter" in raw.getvalue()
    assert (root / "config.yml").exists()


def test_install_entrypoint_interrupt_stops_activity_and_preserves_old_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import threading

    from harpia.config import paths
    from harpia.install import installer as installer_module

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    output = Terminal()
    monkeypatch.setattr(sys, "stdout", output)
    repository = tmp_path / "source"
    repository.mkdir()
    (repository / "pyproject.toml").write_text("[project]\nname='fixture'\n")
    root = tmp_path / "managed"
    root.mkdir()
    (root / "old").write_text("preserved")
    monkeypatch.setattr(paths, "managed_installation_path", lambda: root)

    class InterruptedVenv:
        def create(self, path: Path) -> None:
            assert "Creating managed virtual environment" in output.getvalue()
            raise KeyboardInterrupt

    instance = Installer(
        runner=Runner(), venv_builder=InterruptedVenv(), prompt=Prompt(),
        ollaya_detector=Detector(), gpu_detector=Gpu(), gateway=Gateway(),
    )
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: instance
    )
    before = set(threading.enumerate())
    with pytest.raises(KeyboardInterrupt):
        installer_module.main(["--apply", "--repo-root", str(repository)])
    assert set(threading.enumerate()) <= before
    assert (root / "old").read_text() == "preserved"
    assert len(list(tmp_path.glob(".managed.staging-*"))) == 1


def test_host_bootstrap_import_isolated_from_managed_dependencies(
    tmp_path: Path,
) -> None:
    code = """
import builtins
real = builtins.__import__
def guarded(name, *args, **kwargs):
    if name.split('.')[0] in {'pydantic', 'platformdirs', 'yaml'}:
        raise ModuleNotFoundError(name)
    return real(name, *args, **kwargs)
builtins.__import__ = guarded
import harpia.install.installer
import harpia.install.uninstaller
"""
    env = dict(os.environ)
    env.update(
        HOME=str(tmp_path / "home"),
        XDG_CONFIG_HOME=str(tmp_path / "xdg-config"),
        XDG_DATA_HOME=str(tmp_path / "xdg-data"),
        XDG_CACHE_HOME=str(tmp_path / "xdg-cache"),
    )
    env["PYTHONPATH"] = str(Path(__file__).parents[1] / "src")
    completed = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True
    )
    assert completed.returncode == 0, completed.stderr


def test_continuation_state_is_typed_and_contains_no_secret_fields() -> None:
    state = ContinuationState(
        Path("/tmp/harpia"),
        "http://127.0.0.1:11435",
        "model:one",
        ("OpenCode",), ("OpenCode",),
        (),
        "cpu",
        True,
    )
    mapping = state.as_mapping()
    assert set(mapping) == {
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
    assert ContinuationState.from_mapping(mapping) == state


def test_none_provider_continuation_is_closed_and_requires_unknown_compute(
) -> None:
    state = ContinuationState(
        managed_root=Path("/tmp/harpia-none"),
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex",), compatible_harnesses=("Codex",),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="none",
    )

    assert state.as_mapping()["provider"] == "none"
    assert state.as_mapping()["endpoint_url"] is None
    assert state.as_mapping()["model"] is None
    assert ContinuationState.from_mapping(state.as_mapping()) == state
    with pytest.raises(ValueError):
        ContinuationState(
            managed_root=Path("/tmp/harpia-none"),
            endpoint_url=None,
            model=None,
            detected_harnesses=("Codex",), compatible_harnesses=("Codex",),
            model_preferences=(),
            compute_target="cpu",
            authorize_config=True,
            provider="none",
        )


def test_install_invokes_real_managed_interpreter_continuation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local" / "share"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(home / ".cache"))
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    managed = tmp_path / "managed"
    runner = Runner()
    installer = Installer(
        runner=runner,
        venv_builder=Venv(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )
    installer.install(
        InstallRequest(
            repository_root=repo,
            managed_root=managed,
            endpoint_url="http://127.0.0.1:11435",
            decider_model="model:one",
            compute_target="cpu",
            authorize_config=True,
            provider="ollaya",
        )
    )
    assert runner.calls[1][0][3] == "wheel"
    assert runner.calls[2][0][3] == "install"
    import_call = next(
        call for call, _ in runner.calls
        if call[1:3] == ("-c", "import harpia.adapters.mcp.server")
    )
    assert import_call[1] == "-c"
    import_cwd = next(
        cwd
        for call, cwd in runner.calls
        if call[1:3] == ("-c", "import harpia.adapters.mcp.server")
    )
    assert import_cwd != repo
    continuation_calls = [
        call for call, _ in runner.calls if "harpia.install.continuation" in call
    ]
    continuation_cwds = [
        cwd for call, cwd in runner.calls if "harpia.install.continuation" in call
    ]
    assert all(cwd != repo for cwd in continuation_cwds)
    assert continuation_cwds[0] == Path(
        json.loads(continuation_calls[0][4])["managed_root"]
    )
    assert continuation_cwds[1] == managed
    state = ContinuationState.from_mapping(json.loads(continuation_calls[0][4]))
    assert state.managed_root.name.startswith(".managed.staging-")
    final_state = ContinuationState.from_mapping(json.loads(continuation_calls[1][4]))
    assert final_state.managed_root == tmp_path / "managed"


def test_production_continuation_finalizes_launchers_at_canonical_root(
    tmp_path: Path,
) -> None:
    staging = tmp_path / ".managed.staging"
    interpreter = staging / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("managed", encoding="utf-8")
    state = ContinuationState(
        staging,
        "http://127.0.0.1:11435",
        "model:one",
        ("OpenCode",), ("OpenCode",),
        (),
        "cpu",
        True,
    )

    finalize_installation(state, register=False, staging=True)

    assert not (staging / "bin" / "harpia").exists()
    assert not (staging / "bin" / "harpia-mcp").exists()

    canonical = tmp_path / "managed"
    staging.rename(canonical)
    final_state = ContinuationState(
        canonical,
        state.endpoint_url,
        state.model,
        state.detected_harnesses, state.compatible_harnesses,
        state.model_preferences,
        state.compute_target,
        state.authorize_config,
    )
    finalize_installation(final_state, register=False)

    launcher = (canonical / "bin" / "harpia").read_bytes()
    mcp_launcher = (canonical / "bin" / "harpia-mcp").read_bytes()
    assert launcher == launcher_content(
        canonical / ".venv" / "bin" / "python",
        "harpia.adapters.cli.app",
        "harpia",
    )
    assert mcp_launcher == launcher_content(
        canonical / ".venv" / "bin" / "python",
        "harpia.adapters.mcp.server",
        "harpia-mcp",
    )
    assert str(staging).encode() not in launcher
    assert str(staging).encode() not in mcp_launcher


def test_installed_launcher_is_found_through_path_and_forwards_arguments(
    tmp_path: Path,
) -> None:
    root = tmp_path / "managed"
    interpreter = root / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.symlink_to(Path(sys.executable))
    state = ContinuationState(
        root,
        "http://127.0.0.1:11435",
        "model:one",
        ("OpenCode",), ("OpenCode",),
        (),
        "cpu",
        True,
    )
    finalize_installation(state, register=False)
    path = tmp_path / "path"
    path.mkdir()
    launcher = path / "harpia"
    launcher.write_bytes((root / "bin" / "harpia").read_bytes())
    launcher.chmod(0o755)
    environment = dict(
        os.environ,
        HOME=str(tmp_path / "home"),
        XDG_CONFIG_HOME=str(tmp_path / "xdg-config"),
        XDG_DATA_HOME=str(tmp_path / "xdg-data"),
        XDG_CACHE_HOME=str(tmp_path / "xdg-cache"),
        PATH=str(path),
        PYTHONPATH=os.pathsep.join(
            (str(Path(__file__).parents[1] / "src"), sysconfig.get_paths()["purelib"])
        ),
    )
    completed = subprocess.run(
        ["harpia", "--version"],
        env=environment,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() == harpia.__version__


def test_disposable_uninstall_removes_root_and_reserved_entry_only(
    tmp_path: Path, monkeypatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    (root / "config.yml").write_text("replaceable", encoding="utf-8")
    adapter = ClaudeCodeAdapter(home=home)
    adapter.target.parent.mkdir(parents=True)
    adapter.target.write_text(
        json.dumps(
            {
                "settings": {"keep": True},
                "mcpServers": {
                    "other": {"command": "other"},
                    "harpia": {"command": "modified"},
                },
            }
        ),
        encoding="utf-8",
    )
    plan = build_uninstall_plan(root)
    assert plan.root_present
    result = apply_uninstall(root, authorized=True)
    assert result.applied
    assert not root.exists()
    remaining = json.loads(adapter.target.read_text(encoding="utf-8"))
    assert remaining["settings"] == {"keep": True}
    assert remaining["mcpServers"] == {"other": {"command": "other"}}


def test_install_does_not_prompt_for_preferences(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local" / "share"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(home / ".cache"))

    class RecordingPrompt(Prompt):
        def __init__(self) -> None:
            self.text_messages: list[str] = []

        def text(self, message: str, default: str | None = None) -> str:
            self.text_messages.append(message)
            return ""

    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    prompt = RecordingPrompt()
    installer = Installer(
        runner=Runner(),
        venv_builder=Venv(),
        prompt=prompt,
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )

    installer.install(
        InstallRequest(
            repository_root=repo,
            managed_root=tmp_path / "managed",
            endpoint_url="http://127.0.0.1:11435",
            decider_model="model:one",
            compute_target="cpu",
            authorize_config=True,
            provider="ollaya",
        )
    )

    assert prompt.text_messages == []


def test_installer_and_staging_share_contract_definitions() -> None:
    from typing import get_type_hints

    from harpia.install import contracts, installer, staging

    assert installer.CONFIG_FILENAME is contracts.CONFIG_FILENAME
    assert installer.CommandResult is contracts.CommandResult
    assert installer.CommandRunner is contracts.CommandRunner
    assert installer.VenvBuilder is contracts.VenvBuilder
    assert (
        get_type_hints(contracts.CommandRunner.run)["return"] is contracts.CommandResult
    )
    assert staging.CommandRunner is contracts.CommandRunner
    assert staging.VenvBuilder is contracts.VenvBuilder
    assert staging._continuation_artifacts(Path("/managed"), staging=True)[1] == (
        Path("/managed") / contracts.CONFIG_FILENAME
    )


def test_staging_continuation_preserves_all_state_fields(tmp_path: Path) -> None:
    from harpia.install.staging import StagingLifecycle

    root = tmp_path / "managed"
    runner = Runner()
    continuation = ContinuationState(
        root,
        "https://example.test/ollaya",
        "model:custom",
        ("Codex",), ("Codex",),
        ("model:one", "model:two"),
        "gpu",
        False,
    )
    lifecycle = StagingLifecycle(
        runner=runner, venv_builder=Venv(), progress=lambda _: None
    )
    lifecycle.install(
        root=root,
        repository=tmp_path,
        continuation=continuation,
        restore_references=lambda: None,
    )

    continuation_calls = [
        call for call, _ in runner.calls if "harpia.install.continuation" in call
    ]
    for args in continuation_calls:
        state = ContinuationState.from_mapping(
            json.loads(args[args.index("--state") + 1])
        )
        mapping = state.as_mapping()
        original = continuation.as_mapping()
        assert {
            key: value for key, value in mapping.items() if key != "managed_root"
        } == {key: value for key, value in original.items() if key != "managed_root"}
    final_state = ContinuationState.from_mapping(
        json.loads(continuation_calls[-1][continuation_calls[-1].index("--state") + 1])
    )
    assert final_state.managed_root == root


@pytest.mark.parametrize(
    "origin",
    ["outside", "missing"],
)
def test_staging_preparation_rejects_untrusted_package_origin(
    tmp_path: Path, origin: str
) -> None:
    from harpia.install.contracts import RealInstallError
    from harpia.install.staging import StagingLifecycle

    class OriginRunner(Runner):
        def run(self, args, *, cwd=None, env=None):
            if (
                len(args) >= 3
                and args[1] == "-c"
                and "find_spec('harpia')" in args[2]
            ):
                purelib = tmp_path / "purelib"
                package = (
                    purelib / "harpia" / "__init__.py"
                    if origin == "missing"
                    else tmp_path / "checkout" / "harpia" / "__init__.py"
                )
                payload = {
                    "origin": None if origin == "missing" else str(package),
                    "purelib": str(purelib),
                }
                return SimpleNamespace(
                    returncode=0, stdout=json.dumps(payload), stderr=""
                )
            return super().run(args, cwd=cwd, env=env)

    root = tmp_path / "managed"
    repository = tmp_path / "repo"
    repository.mkdir()
    runner = OriginRunner()
    lifecycle = StagingLifecycle(
        runner=runner, venv_builder=Venv(), progress=lambda _: None
    )

    with pytest.raises(RealInstallError, match="package origin"):
        lifecycle.prepare(root=root, repository=repository)
    assert not any(
        "import harpia.adapters.mcp.server" in call for call, _ in runner.calls
    )


def test_staging_preparation_builds_unique_runtime_before_continuation(
    tmp_path: Path,
) -> None:
    from harpia.install.staging import StagingLifecycle

    root = tmp_path / "managed"
    repository = tmp_path / "repo"
    repository.mkdir()
    runner = Runner()
    lifecycle = StagingLifecycle(
        runner=runner, venv_builder=Venv(), progress=lambda _: None
    )

    prepared = lifecycle.prepare(root=root, repository=repository)

    assert prepared.staging_root.parent == root.parent
    assert prepared.staging_root.name.startswith(".managed.staging-")
    assert prepared.staging_root != root
    assert (prepared.staging_root / ".venv" / "bin" / "python").is_file()
    assert not any("harpia.install.continuation" in call for call, _ in runner.calls)

    prepared.abort()
    assert not prepared.staging_root.exists()


def test_staging_commits_deferred_secret_after_final_continuation(
    tmp_path: Path,
) -> None:
    from harpia.install.staging import StagingLifecycle

    root = tmp_path / "managed"
    events: list[str] = []
    lifecycle = StagingLifecycle(
        runner=Runner(), venv_builder=Venv(), progress=lambda _: None
    )
    state = ContinuationState(
        root, "https://example.test", "model:one",
        ("Codex",), ("Codex",), (), "remote", True,
    )

    lifecycle.install(
        root=root,
        repository=tmp_path,
        continuation=state,
        restore_references=lambda: events.append("restore-references"),
        commit_secret=lambda: events.append("commit-secret"),
        restore_secret=lambda: events.append("restore-secret"),
    )

    assert events == ["commit-secret"]


def test_secret_commit_failure_restores_references_and_previous_root(
    tmp_path: Path,
) -> None:
    from harpia.install.contracts import RealInstallError
    from harpia.install.staging import StagingLifecycle

    root = tmp_path / "managed"
    root.mkdir()
    (root / "old-runtime").write_text("usable", encoding="utf-8")
    events: list[str] = []
    lifecycle = StagingLifecycle(
        runner=Runner(), venv_builder=Venv(), progress=lambda _: None
    )
    state = ContinuationState(
        root, "https://example.test", "model:one",
        ("Codex",), ("Codex",), (), "remote", True,
    )

    def fail_commit() -> None:
        events.append("commit-secret")
        raise RealInstallError("secret commit failed")

    with pytest.raises(
        RealInstallError, match="Durable Jev credential persistence failed"
    ):
        lifecycle.install(
            root=root,
            repository=tmp_path,
            continuation=state,
            restore_references=lambda: events.append("restore-references"),
            commit_secret=fail_commit,
            restore_secret=lambda: events.append("restore-secret"),
        )

    assert events == ["commit-secret", "restore-references", "restore-secret"]
    assert (root / "old-runtime").read_text(encoding="utf-8") == "usable"


def test_secret_commit_compensation_removes_new_secret_after_partial_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.secret_store as secret_store
    from harpia.install.contracts import RealInstallError
    from harpia.install.staging import StagingLifecycle

    secret_directory = tmp_path / "data" / "harpia" / "secrets"
    monkeypatch.setattr(
        secret_store, "secret_directory_path", lambda: secret_directory
    )
    store = secret_store.create_secret_store()
    with secret_store.defer_secret_persistence() as persistence:
        store.store("jev", "synthetic-secret")
    assert persistence.commit is not None
    commit = persistence.commit

    root = tmp_path / "managed"
    root.mkdir()
    (root / "old-runtime").write_text("usable", encoding="utf-8")
    lifecycle = StagingLifecycle(
        runner=Runner(), venv_builder=Venv(), progress=lambda _: None
    )
    state = ContinuationState(
        root, "https://example.test", "model:one",
        ("Codex",), ("Codex",), (), "remote", True,
    )

    def publish_then_fail() -> None:
        commit.commit()
        raise RealInstallError("synthetic post-publish failure")

    with pytest.raises(RealInstallError, match="Durable Jev credential persistence"):
        lifecycle.install(
            root=root,
            repository=tmp_path,
            continuation=state,
            restore_references=lambda: None,
            commit_secret=publish_then_fail,
            restore_secret=commit.rollback,
        )

    assert not (secret_directory / "jev").exists()
    assert (root / "old-runtime").read_text(encoding="utf-8") == "usable"


def test_promoted_install_logging_uses_canonical_root(tmp_path: Path) -> None:
    import logging

    from harpia.install.staging import StagingLifecycle

    repo = tmp_path / "repo"
    repo.mkdir()
    root = tmp_path / "managed"
    lifecycle = StagingLifecycle(
        runner=Runner(), venv_builder=Venv(), progress=lambda _: None
    )
    state = ContinuationState(
        root, "http://127.0.0.1:11435", "model:one",
        ("OpenCode",), ("OpenCode",), (), "cpu", True,
    )
    lifecycle.install(
        root=root,
        repository=repo,
        continuation=state,
        restore_references=lambda: None,
    )
    logger = logging.getLogger("harpia")
    expected_path = root / "runtime" / "logs" / "harpia.log"
    assert logger._harpia_configuration[1] == str(expected_path)
    logger.info("canonical rotation target")
    assert "canonical rotation target" in expected_path.read_text()


def test_continuation_failure_logs_sanitized_exception_category(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    import logging

    import harpia.install.continuation as continuation_module
    from harpia.logging import configure_logging

    marker = "PRIVATE_CONTINUATION_DETAIL"
    root = tmp_path / "managed"
    state = ContinuationState(
        root, "http://127.0.0.1:11435", "model:one",
        ("OpenCode",), ("OpenCode",), (), "cpu", True,
    )
    configure_logging(managed_root=root)
    monkeypatch.setattr(
        continuation_module,
        "finalize_installation",
        lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError(marker)),
    )
    assert continuation_module.main(["--state", state.as_json()]) == 1
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    log_text = (root / "runtime" / "logs" / "harpia.log").read_text()
    assert "cause: RuntimeError" in log_text
    assert marker not in log_text
    assert marker in capsys.readouterr().err


def test_continuation_protocol_validates_and_propagates_registration_outcomes(
    tmp_path: Path,
) -> None:
    from harpia.adapters.harness import RegistrationResult
    from harpia.install.contracts import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv" / "bin" / "python",
        root / "config.yml",
        root / "bin" / "harpia",
        root / "bin" / "harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok")
    registration = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": "completed",
        "definition": {
            "type": "local",
            "command": [str(root / "bin" / "harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "",
        "owned": True,
    }
    parsed = _read_continuation(
        CommandResult(
            0,
            json.dumps(
                {"status": "completed", "warnings": [], "registrations": [registration]}
            ),
        ),
        root,
        staging=False,
        compatible_harnesses=("OpenCode",),
    )
    assert parsed[0] == ()
    assert parsed[1] == (
        RegistrationResult(
            harness="OpenCode",
            scope="user",
            name="harpia",
            status="completed",
            definition=registration["definition"],
            target=Path(registration["target"]),
            message="",
            owned=True,
        ),
    )

    registration["owned"] = "yes"
    with pytest.raises(ValueError):
        _read_continuation(
            CommandResult(
                0,
                json.dumps(
                    {
                        "status": "completed",
                        "warnings": [],
                        "registrations": [registration],
                    }
                ),
            ),
            root,
            staging=False,
        compatible_harnesses=("OpenCode",),
        )


@pytest.mark.parametrize(
    "change",
    [
        {"harness": "Unknown"},
        {"scope": "project"},
        {"name": "other"},
        {"definition": {"type": "local", "command": ["unexpected"]}},
        {"target": None},
        {"status": "failed"},
    ],
)
def test_continuation_protocol_rejects_incoherent_registration_records(
    tmp_path: Path, change: dict[str, object]
) -> None:
    from harpia.install.contracts import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv" / "bin" / "python",
        root / "config.yml",
        root / "bin" / "harpia",
        root / "bin" / "harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok")
    registration: dict[str, object] = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": "completed",
        "definition": {
            "type": "local",
            "command": [str(root / "bin" / "harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "",
        "owned": True,
    }
    registration.update(change)
    payload = {"status": "completed", "warnings": [], "registrations": [registration]}

    with pytest.raises(ValueError):
        _read_continuation(
            CommandResult(0, json.dumps(payload)), root,
            staging=False, compatible_harnesses=("OpenCode",),
        )


def test_continuation_protocol_rejects_duplicate_registration_records(
    tmp_path: Path,
) -> None:
    from harpia.install.contracts import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv" / "bin" / "python",
        root / "config.yml",
        root / "bin" / "harpia",
        root / "bin" / "harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok")
    registration = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": "completed",
        "definition": {
            "type": "local",
            "command": [str(root / "bin" / "harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "",
        "owned": True,
    }
    payload = {
        "status": "completed",
        "warnings": [],
        "registrations": [registration, registration],
    }
    with pytest.raises(ValueError):
        _read_continuation(
            CommandResult(0, json.dumps(payload)), root,
            staging=False, compatible_harnesses=("OpenCode",),
        )


def test_continuation_protocol_sanitizes_terminal_control_characters(
    tmp_path: Path,
) -> None:
    from harpia.install.contracts import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv" / "bin" / "python",
        root / "config.yml",
        root / "bin" / "harpia",
        root / "bin" / "harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok")
    registration = {
        "harness": "OpenCode",
        "scope": "user",
        "name": "harpia",
        "status": "completed",
        "definition": {
            "type": "local",
            "command": [str(root / "bin" / "harpia-mcp")],
            "protocol": "2026-07-28",
        },
        "target": str(root / "opencode.json"),
        "message": "safe\n\x1b[2Jtext",
        "owned": True,
    }
    payload = {
        "status": "completed",
        "warnings": ["warning\r\ntext"],
        "registrations": [registration],
    }
    warnings, results = _read_continuation(
        CommandResult(0, json.dumps(payload)), root,
        staging=False, compatible_harnesses=("OpenCode",),
    )

    assert warnings == ("warning  text",)
    assert results[0].message == "safe  [2Jtext"


def test_opencode_rollback_restoration_logs_outcome_without_contents(
    tmp_path: Path, monkeypatch
) -> None:
    import logging

    from harpia.install.registration import _restore_targets
    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path / "logs")
    target = tmp_path / "home" / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text("secret-config-marker", encoding="utf-8")
    _restore_targets({target: b'{"restored":true}'})
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "logs" / "runtime" / "logs" / "harpia.log").read_text()
    assert "operation=rollback-restoration" in text
    assert "target=opencode.json" in text
    assert "started" in text and "completed" in text and "pid=" in text
    assert "secret-config-marker" not in text and "restored" not in text
