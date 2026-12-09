from __future__ import annotations

import io
import json
import os
import subprocess
from collections.abc import Sequence
from pathlib import Path

import pytest

from harpia.config.global_config import GlobalConfigError, load_global_config
from harpia.install.contracts import (
    InstallError,
    ModelNotFoundError,
    OllayaResponseError,
)
from harpia.install.flow import OllayaEndpoint
from harpia.install.installer import (
    DEFAULT_OLLAYA_ENDPOINT,
    GpuInfo,
    Installer,
    InstallRequest,
    RealInstallError,
)


class Runner:
    def __init__(self) -> None:
        self.calls: list[tuple[str, ...]] = []

    def run(
        self,
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ):
        del cwd, env
        self.calls.append(tuple(args))
        return type("Result", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    def run_shell(self, command: str):
        del command
        return type("Result", (), {"returncode": 0, "stdout": "", "stderr": ""})()


@pytest.mark.parametrize("answer", ["0", "-1", ""])
def test_console_requires_displayed_model_number(monkeypatch, answer):
    from harpia.install.installer import ConsolePrompt

    monkeypatch.setattr("builtins.input", lambda _: answer)
    with pytest.raises(RealInstallError, match="Invalid selection"):
        ConsolePrompt().choose("Choose a Jev model", ("first", "second"))


def test_dry_run_describes_jev_without_enrollment(capsys, monkeypatch, tmp_path):
    from harpia import secret_store
    from harpia.install.cli import main

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(secret_store, "create_secret_store", lambda: pytest.fail())
    assert main(["--dry-run"]) == 0
    output = capsys.readouterr().out
    assert "Jev" in output and "Ollaya only" not in output


class StreamingRunner(Runner):
    def __init__(self, result=None) -> None:
        super().__init__()
        self.result = result or type(
            "Result", (), {"returncode": 0, "stdout": "", "stderr": ""}
        )()

    def run_streaming(self, args, *, on_output, cwd=None, env=None):
        del cwd, env
        self.calls.append(tuple(args))
        on_output("downloaded 1/2\n")
        on_output("downloaded 2/2\n")
        return self.result


class Prompt:
    def confirm(self, message: str) -> bool:
        del message
        return True

    def choose(self, message: str, options: Sequence[str]) -> str:
        del message
        return options[0]

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        return "manual:model"


class Detector:
    def detect(self) -> bool:
        return True


class Gpu:
    def detect(self) -> GpuInfo:
        return GpuInfo(True, "test GPU", 12)


class Gateway:
    def probe(self, endpoint: OllayaEndpoint) -> bool:
        del endpoint
        return True

    def discover_models(self, endpoint: OllayaEndpoint):
        del endpoint
        raise AssertionError("not used by bootstrap unit test")

    def verify_model(self, endpoint: OllayaEndpoint, model: str):
        del endpoint, model
        raise AssertionError("not used by bootstrap unit test")


def make_installer(runner: Runner) -> Installer:
    return Installer(
        runner=runner,
        venv_builder=type("Venv", (), {"create": lambda self, path: None})(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )


def test_recommendations_are_exactly_three_cross_hardware_items() -> None:
    installer = make_installer(Runner())

    recommendations = installer._recommendations(GpuInfo(False, "CPU"))
    assert [(item.alias, item.identifier) for item in recommendations] == [
        ("small", "decima:small"),
        ("recommended", "winnow:e4b"),
        ("large", "winnow:12b"),
    ]
    assert [(item.alias, item.identifier) for item in installer._recommendations(
        GpuInfo(True, "12 GB GPU", 12)
    )] == [(item.alias, item.identifier) for item in recommendations]
    assert all("pplx-decider:flash" not in item.display for item in recommendations)


def test_pull_progress_is_rendered_through_the_injected_stream(
    capsys: pytest.CaptureFixture[str],
) -> None:
    runner = StreamingRunner()
    make_installer(runner)._bootstrap_model("winnow:e4b")

    output = capsys.readouterr().out
    assert "downloaded 1/2" in output
    assert "downloaded 2/2" in output
    assert runner.calls[0] == ("ollaya", "pull", "winnow:e4b")


def test_model_bootstrap_never_uses_bare_interactive_run() -> None:
    runner = Runner()
    make_installer(runner)._bootstrap_model("winnow:e4b")

    questions = (
        '{"harpia_ready":{"type":"choice","instructions":"Is this Ollaya '
        'model ready for typed decisions?","criteria":["ready","unavailable"]}}'
    )
    assert runner.calls == [
        ("ollaya", "pull", "winnow:e4b"),
        (
            "ollaya",
            "run",
            "winnow:e4b",
            "--questions",
            questions,
            "--format",
            "json",
            "Harpia installer model verification.",
        ),
    ]
    assert ("ollaya", "run", "winnow:e4b") not in runner.calls
    assert all("--non-interactive" not in call for call in runner.calls)


def test_default_endpoint_constant_is_the_local_probe_target() -> None:
    assert DEFAULT_OLLAYA_ENDPOINT == "http://127.0.0.1:11435"


def test_global_config_rejects_non_ollaya_provider(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """schema_version: 1
"""
        + """decider:
  provider: other
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 30
  keep_alive: null
  compute_target: cpu
harness:
  name: OpenCode
  model_preferences: []
""",
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


class SequenceGateway:
    def __init__(self, models: tuple[str, ...]) -> None:
        self.models = models
        self.probes: list[str] = []

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        self.probes.append(endpoint.base_url)
        return endpoint.base_url != DEFAULT_OLLAYA_ENDPOINT

    def discover_models(self, endpoint: OllayaEndpoint):
        del endpoint
        from harpia.install.flow import TagsResponse

        return TagsResponse(models=self.models)

    def verify_model(self, endpoint: OllayaEndpoint, model: str):
        del endpoint
        from harpia.install.flow import DecisionVerification

        if model == "harpia-installer-nonexistent-model":
            raise ModelNotFoundError("MODEL_NOT_FOUND")
        return DecisionVerification(
            answer_type="choice",
            answer="ready",
            probabilities={"ready": 1.0},
            total_duration=1,
            eval_duration=1,
        )


def test_alternate_endpoint_is_authoritative_without_localhost_probe() -> None:
    gateway = SequenceGateway(("existing:model",))
    installer = Installer(
        runner=Runner(),
        venv_builder=type("Venv", (), {"create": lambda self, path: None})(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=gateway,
        system_name="Linux",
    )

    endpoint, model, _ = installer._onboard(
        type(
            "Request",
            (),
            {
                "endpoint_url": "http://alternate.test",
                "decider_model": "existing:model",
                "authorize_model": True,
                "authorize_model_download": None,
                "provider": "ollaya",
            },
        )(),
        GpuInfo(True, "test GPU", 8),
        True,
    )

    assert endpoint.base_url == "http://alternate.test"
    assert model == "existing:model"
    assert gateway.probes == ["http://alternate.test"]


def test_alternate_endpoint_never_bootstraps_a_missing_model() -> None:
    gateway = SequenceGateway(())
    installer = Installer(
        runner=Runner(),
        venv_builder=type("Venv", (), {"create": lambda self, path: None})(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=gateway,
        system_name="Linux",
    )

    request = InstallRequest(
        repository_root=Path.cwd(),
        managed_root=Path("/tmp/harpia-onboarding-test"),
        endpoint_url="http://alternate.test",
        provider="ollaya",
    )
    with pytest.raises(RealInstallError, match="remote model installation"):
        installer._onboard(request, GpuInfo(True, "test GPU", 8), True)


def test_install_request_omits_provider_until_selection() -> None:
    request = InstallRequest(
        repository_root=Path("/synthetic/repository"),
        managed_root=Path("/synthetic/managed"),
    )

    assert request.provider is None


def test_managed_none_selection_precedes_provider_specific_imports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.install import managed_session

    imports: list[str] = []
    original_import = __import__

    def tracking_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name in {"installer", "onboarding"} and level == 1:
            imports.append(name)
        return original_import(name, globals, locals, fromlist, level)

    class Prompt:
        def choose(self, message: str, options: Sequence[str]) -> str:
            del message
            assert options[0] == "Install without System One (no decider)"
            return options[0]

    monkeypatch.setattr("builtins.__import__", tracking_import)
    monkeypatch.setattr(managed_session, "_ManagedPrompt", Prompt)

    result, commit = managed_session._managed_onboard(
        InstallRequest(
            repository_root=Path("/synthetic/repository"),
            managed_root=Path("/synthetic/managed"),
            provider=None,
        )
    )

    assert result == managed_session.ManagedOnboardingResult(
        "none", None, None, "unknown"
    )
    assert commit is None
    assert "onboarding" in imports
    assert "installer" not in imports


def test_managed_jev_selection_dispatches_only_jev_enrollment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.install import managed_session, onboarding

    class Prompt:
        def choose(self, message: str, options: Sequence[str]) -> str:
            del message, options
            raise AssertionError("explicit provider should not prompt")

    calls: list[str] = []

    def enroll(prompt):
        assert isinstance(prompt, Prompt)
        calls.append("jev")
        return "model:jev", None

    monkeypatch.setattr(managed_session, "_ManagedPrompt", Prompt)
    monkeypatch.setattr(onboarding, "enroll_jev_deferred", enroll)

    result, commit = managed_session._managed_onboard(
        InstallRequest(
            repository_root=Path("/synthetic/repository"),
            managed_root=Path("/synthetic/managed"),
            provider="jev",
        )
    )

    assert calls == ["jev"]
    assert result == managed_session.ManagedOnboardingResult(
        "jev", "https://api.typesafe.ai", "model:jev", "remote"
    )
    assert commit is None


def test_managed_ollaya_selection_dispatches_after_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.install import installer as installer_module
    from harpia.install import managed_session
    from harpia.install.contracts import OllayaEndpoint

    class Prompt:
        def choose(self, message: str, options: Sequence[str]) -> str:
            del message, options
            raise AssertionError("explicit provider should not prompt")

    class Detector:
        def detect(self) -> bool:
            return True

    class FakeInstaller:
        def __init__(self, **kwargs) -> None:
            self._ollaya_detector = kwargs["ollaya_detector"]
            self._gpu_detector = kwargs["gpu_detector"]

        def _onboard(self, request, gpu, detector_present):
            assert request.provider == "ollaya"
            assert gpu.description == "GPU detection deferred"
            assert detector_present is True
            return OllayaEndpoint.from_url("http://provider.test"), "model:ollaya", None

    monkeypatch.setattr(managed_session, "_ManagedPrompt", Prompt)
    monkeypatch.setattr(installer_module, "Installer", FakeInstaller)
    monkeypatch.setattr(installer_module, "SubprocessRunner", lambda: object())
    monkeypatch.setattr(installer_module, "LocalVenvBuilder", lambda: object())
    monkeypatch.setattr(
        installer_module, "CliOllayaDetector", lambda runner: Detector()
    )
    monkeypatch.setattr(
        installer_module, "LocalGpuDetector", lambda runner: Detector()
    )
    monkeypatch.setattr(installer_module, "UrllibOllayaGateway", lambda: object())
    monkeypatch.setattr(
        installer_module, "_is_loopback_endpoint", lambda endpoint: False
    )

    result, commit = managed_session._managed_onboard(
        InstallRequest(
            repository_root=Path("/synthetic/repository"),
            managed_root=Path("/synthetic/managed"),
            provider="ollaya",
        )
    )

    assert result == managed_session.ManagedOnboardingResult(
        "ollaya", "http://provider.test", "model:ollaya", "remote"
    )
    assert commit is None


def test_none_provider_onboarding_returns_without_ollaya_interaction() -> None:
    prompt = ScriptedPrompt(("Install without System One (no decider)",), ())
    gateway = InteractiveGateway((), set())
    installer = make_installer(Runner())
    installer._prompt = prompt
    installer._gateway = gateway
    request = InstallRequest(
        repository_root=Path.cwd(),
        managed_root=Path("/tmp/harpia-onboarding-test"),
        provider=None,
    )

    outcome = installer._onboard(request, GpuInfo(False, "not used"), False)

    assert outcome == (None, None, None)
    assert gateway.probes == []
    assert prompt.selections == [
        (
            "Choose a System One provider",
            ("Install without System One (no decider)", "Use Ollaya", "Use Jev"),
        )
    ]


def test_managed_onboarding_protocol_never_serializes_secret(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import managed_session

    secret = "synthetic-managed-secret"
    request = InstallRequest(
        repository_root=Path("/synthetic/repository"),
        managed_root=Path("/synthetic/managed"),
        provider="jev",
    )

    class Commit:
        _secret = secret

        def commit(self) -> None:
            raise AssertionError("abort must not commit")

        def rollback(self) -> None:
            pass

    monkeypatch.setattr(
        managed_session,
        "_managed_onboard",
        lambda value, prompt=None: (
            managed_session.ManagedOnboardingResult("jev", "https://api.typesafe.ai",
                                                     "model:one", "remote"),
            Commit(),
        ),
    )
    # Terminal stdin deliberately contains a conflicting command. Control
    # must arrive only over the dedicated control pipe, never stdin.
    monkeypatch.setattr(managed_session.sys, "stdin", io.StringIO("commit\n"))
    read_fd, write_fd = os.pipe()
    os.write(write_fd, b"abort\n")
    os.close(write_fd)

    assert managed_session._main(request, control_fd=read_fd) == 0
    output = capsys.readouterr().out
    assert secret not in output
    assert secret not in json.dumps(managed_session._request_mapping(request))


def test_managed_child_commit_failure_rolls_back_without_leaking_secret(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import managed_session

    events: list[str] = []

    class Commit:
        def commit(self) -> None:
            events.append("commit")
            raise RuntimeError("synthetic-secret commit details")

        def rollback(self) -> None:
            events.append("rollback")

    def onboard(value, prompt=None):
        del prompt
        return (
            managed_session.ManagedOnboardingResult(
                "jev", "https://api.typesafe.ai", "model:one", "remote"
            ),
            Commit(),
        )

    monkeypatch.setattr(managed_session, "_managed_onboard", onboard)
    monkeypatch.setattr(managed_session.sys, "stdin", io.StringIO("abort\n"))
    request = InstallRequest(
        repository_root=Path("/synthetic/repository"),
        managed_root=Path("/synthetic/managed"),
        provider="jev",
    )
    read_fd, write_fd = os.pipe()
    os.write(write_fd, b"commit\n")
    os.close(write_fd)

    assert managed_session._main(request, control_fd=read_fd) == 1
    assert events == ["commit", "rollback"]
    captured = capsys.readouterr()
    assert "synthetic-secret" not in captured.out + captured.err


def test_managed_onboarding_failure_emits_actionable_sanitized_diagnostic(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import managed_session

    request = InstallRequest(
        repository_root=Path("/synthetic/repository"),
        managed_root=Path("/synthetic/managed"),
        provider="jev",
    )
    raw_detail = "Jev authentication failed: Authorization: Bearer synthetic-secret"
    monkeypatch.setattr(
        managed_session,
        "_managed_onboard",
        lambda value, prompt=None: (_ for _ in ()).throw(RealInstallError(raw_detail)),
    )

    monkeypatch.setattr(managed_session.sys, "stdin", io.StringIO(""))
    assert managed_session._main(request) == 1

    captured = capsys.readouterr()
    assert json.loads(captured.out) == {
        "status": "error",
        "category": "authentication",
    }
    assert "authentication" in captured.err.lower()
    assert "synthetic-secret" not in captured.err
    assert raw_detail not in captured.err


def test_managed_onboarding_suppresses_provider_terminal_output(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import managed_session

    request = InstallRequest(
        repository_root=Path("/synthetic/repository"),
        managed_root=Path("/synthetic/managed"),
        provider="ollaya",
    )

    def noisy_onboard(value, prompt=None):
        del value, prompt
        print("Authorization: Bearer synthetic-secret\x1b[31m")
        print(
            "provider stderr synthetic-secret\x1b[31m",
            file=managed_session.sys.stderr,
        )
        return managed_session.ManagedOnboardingResult(
            "none", None, None, "unknown"
        ), None

    monkeypatch.setattr(managed_session, "_managed_onboard", noisy_onboard)
    monkeypatch.setattr(managed_session.sys, "stdin", io.StringIO("commit\n"))
    read_fd, write_fd = os.pipe()
    os.write(write_fd, b"abort\n")
    os.close(write_fd)

    assert managed_session._main(request, control_fd=read_fd) == 0

    captured = capsys.readouterr()
    assert "synthetic-secret" not in captured.out + captured.err
    assert "\x1b" not in captured.out + captured.err
    assert json.loads(captured.out) == {
        "status": "ready",
        "result": {
            "provider": "none",
            "endpoint_url": None,
            "model": None,
            "compute_target": "unknown",
        },
    }


@pytest.mark.parametrize(
    ("category", "actionable"),
    [
        ("startup", "could not start"),
        ("protocol", "invalid response"),
        ("dependency", "dependencies are unavailable"),
        ("selection", "invalid provider selection"),
        ("authentication", "authentication failed"),
        ("authorization", "was not authorized"),
        ("provider", "selected provider"),
        ("control", "control failed"),
        ("commit", "could not commit"),
        ("terminal", "interactive terminal"),
        ("unknown", "Managed onboarding failed"),
    ],
)
def test_managed_parent_translates_fixed_failure_categories(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    category: str,
    actionable: str,
) -> None:
    from harpia.install import managed_session

    class Stream:
        def close(self) -> None:
            pass

    class Process:
        stdin = Stream()
        stdout = None

        def __init__(self) -> None:
            self.stdout = self

        def readline(self) -> str:
            return json.dumps({"status": "error", "category": category}) + "\n"

        def poll(self) -> int:
            return 1

        def wait(self, *, timeout: float | None = None) -> int:
            del timeout
            return 1

        def close(self) -> None:
            pass

    monkeypatch.setattr(managed_session.subprocess, "Popen", lambda *a, **k: Process())

    with pytest.raises(RealInstallError, match="Managed onboarding failed"):
        managed_session.ManagedOnboardingSession.start(
            Path("/synthetic/python"),
            InstallRequest(
                repository_root=Path("/synthetic/repository"),
                managed_root=tmp_path / "managed",
                provider=None,
            ),
            cwd=tmp_path,
        )

    diagnostic = capsys.readouterr().err
    assert actionable in diagnostic
    assert "category" not in diagnostic


def test_managed_onboarding_start_failure_reaps_child_with_bounded_fallback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from harpia.install import managed_session

    events: list[str] = []

    class Stream:
        def __init__(self, name: str) -> None:
            self.name = name

        def close(self) -> None:
            events.append(f"close-{self.name}")

    class Process:
        def __init__(self) -> None:
            self.stdin = Stream("stdin")
            self.stdout = self
            self.waits = 0

        def readline(self) -> str:
            return '{"status":"error"}\n'

        def close(self) -> None:
            events.append("close-stdout")

        def poll(self) -> None:
            return None

        def terminate(self) -> None:
            events.append("terminate")

        def kill(self) -> None:
            events.append("kill")

        def wait(self, *, timeout: float | None = None) -> int:
            del timeout
            self.waits += 1
            events.append("wait")
            if self.waits == 1:
                raise subprocess.TimeoutExpired("managed-session", 1.0)
            return 1

    process = Process()
    monkeypatch.setattr(
        managed_session.subprocess,
        "Popen",
        lambda *args, **kwargs: process,
    )

    with pytest.raises(RealInstallError, match="Managed onboarding failed"):
        managed_session.ManagedOnboardingSession.start(
            Path("/synthetic/python"),
            InstallRequest(
                repository_root=tmp_path / "repository",
                managed_root=tmp_path / "managed",
                provider="none",
            ),
            cwd=tmp_path,
        )

    assert events == [
        "close-stdin",
        "terminate",
        "wait",
        "kill",
        "wait",
        "close-stdout",
    ]


def test_managed_session_inherits_child_stderr_and_passes_control_fd(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    from harpia.install import managed_session

    captured_args: list[object] = []
    captured_kwargs: dict[str, object] = {}

    class Process:
        stdin = None
        stdout = None
        stderr = None

        def __init__(self) -> None:
            self.stdout = self

        def readline(self) -> str:
            return '{"status":"error"}\n'

        def poll(self) -> int:
            return 1

        def wait(self, *, timeout: float | None = None) -> int:
            del timeout
            return 1

        def close(self) -> None:
            pass

    process = Process()

    def popen(*args, **kwargs):
        captured_args.extend(args[0])
        captured_kwargs.update(kwargs)
        return process

    monkeypatch.setattr(managed_session.subprocess, "Popen", popen)

    with pytest.raises(RealInstallError, match="Managed onboarding failed"):
        managed_session.ManagedOnboardingSession.start(
            Path("/synthetic/python"),
            InstallRequest(
                repository_root=tmp_path / "repository",
                managed_root=tmp_path / "managed",
                provider="none",
            ),
            cwd=tmp_path,
        )

    argv = captured_args
    assert "--control-fd" in argv
    control_fd = int(argv[argv.index("--control-fd") + 1])  # type: ignore[arg-type]
    assert captured_kwargs["pass_fds"] == (control_fd,)
    assert captured_kwargs["stdin"] is None
    assert captured_kwargs["stderr"] is None
    assert captured_kwargs["stdout"] is subprocess.PIPE
    assert "Managed onboarding" in capsys.readouterr().err


def test_managed_session_start_uses_fake_process_and_normalizes_endpoint(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from harpia.install import managed_session

    captured_args: list[object] = []
    captured_kwargs: dict[str, object] = {}

    class Process:
        stdin = None
        stderr = None

        def __init__(self) -> None:
            self.stdout = self

        def readline(self) -> str:
            return (
                json.dumps(
                    {
                        "status": "ready",
                        "result": {
                            "provider": "ollaya",
                            "endpoint_url": "http://100.84.71.9:11435",
                            "model": "model:one",
                            "compute_target": "remote",
                        },
                    }
                )
                + "\n"
            )

        def poll(self) -> int:
            return 1

        def wait(self, *, timeout: float | None = None) -> int:
            del timeout
            return 1

        def close(self) -> None:
            pass

    process = Process()

    def popen(*args, **kwargs):
        captured_args.extend(args[0])
        captured_kwargs.update(kwargs)
        return process

    monkeypatch.setattr(managed_session.subprocess, "Popen", popen)

    session, result = managed_session.ManagedOnboardingSession.start(
        Path("/synthetic/python"),
        InstallRequest(
            repository_root=tmp_path / "repository",
            managed_root=tmp_path / "managed",
            endpoint_url="100.84.71.9",
            provider="ollaya",
        ),
        cwd=tmp_path,
    )
    try:
        assert result == managed_session.ManagedOnboardingResult(
            "ollaya", "http://100.84.71.9:11435", "model:one", "remote"
        )
        argv = captured_args
        request_arg = json.loads(argv[argv.index("--request") + 1])  # type: ignore[arg-type]
        assert request_arg["endpoint_url"] == "http://100.84.71.9:11435"
        control_fd = int(argv[argv.index("--control-fd") + 1])  # type: ignore[arg-type]
        assert captured_kwargs["pass_fds"] == (control_fd,)
        assert captured_kwargs["stdin"] is None
        assert captured_kwargs["stderr"] is None
        assert captured_kwargs["stdout"] is subprocess.PIPE
    finally:
        session.close()


def test_managed_session_rejects_credential_endpoint_before_spawn(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from harpia.install import managed_session

    spawned = False

    def popen(*args, **kwargs):
        nonlocal spawned
        del args, kwargs
        spawned = True
        raise AssertionError("child must not spawn for a credential endpoint")

    monkeypatch.setattr(managed_session.subprocess, "Popen", popen)

    with pytest.raises(InstallError, match="credentials are not supported") as failure:
        managed_session.ManagedOnboardingSession.start(
            Path("/synthetic/python"),
            InstallRequest(
                repository_root=tmp_path / "repository",
                managed_root=tmp_path / "managed",
                endpoint_url="https://user:synthetic-pass@provider.test",
                provider="ollaya",
            ),
            cwd=tmp_path,
        )

    assert not spawned
    assert "synthetic-pass" not in str(failure.value)


def test_managed_session_control_failure_uses_bounded_reap_cleanup(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.install import managed_session

    events: list[str] = []

    class Stream:
        def close(self) -> None:
            events.append("close")

    class Process:
        def __init__(self) -> None:
            self.stdin = Stream()
            self.stdout = Stream()
            self.waits = 0

        def poll(self) -> None:
            return None

        def terminate(self) -> None:
            events.append("terminate")

        def kill(self) -> None:
            events.append("kill")

        def wait(self, *, timeout: float | None = None) -> int:
            assert timeout is not None
            self.waits += 1
            events.append("wait")
            if self.waits < 3:
                raise subprocess.TimeoutExpired("managed-session", timeout)
            return 1

    read_fd, write_fd = os.pipe()
    process = Process()
    session = managed_session.ManagedOnboardingSession(
        process, control_write_fd=write_fd
    )
    try:
        with pytest.raises(RealInstallError, match="control channel"):
            session.commit()

        assert events == [
            "wait",
            "close",
            "terminate",
            "wait",
            "kill",
            "wait",
            "close",
        ]
        assert "could not commit" in capsys.readouterr().err
        assert os.read(read_fd, 100) == b"commit\n"
    finally:
        os.close(read_fd)


def test_managed_session_commit_failure_emits_parent_commit_diagnostic(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.install import managed_session

    class Stream:
        def close(self) -> None:
            pass

    class Process:
        stdin = None

        def __init__(self) -> None:
            self.stdout = Stream()
            self._code: int | None = None

        def poll(self) -> int | None:
            return self._code

        def wait(self, *, timeout: float | None = None) -> int:
            del timeout
            self._code = 1
            return 1

    read_fd, write_fd = os.pipe()
    session = managed_session.ManagedOnboardingSession(
        Process(), control_write_fd=write_fd
    )
    try:
        with pytest.raises(RealInstallError):
            session.commit()

        assert "could not commit its validated credential state" in (
            capsys.readouterr().err
        )
        assert os.read(read_fd, 100) == b"commit\n"
    finally:
        os.close(read_fd)


@pytest.mark.parametrize("control", ["commit", "abort"])
def test_managed_onboarding_fake_protocol_handles_control_boundary(
    control: str,
) -> None:
    from harpia.install import managed_session

    class Stream:
        def __init__(self) -> None:
            self.closed = False

        def close(self) -> None:
            self.closed = True

    class Process:
        stdin = None

        def __init__(self) -> None:
            self.stdout = Stream()
            self._code: int | None = None
            self.waits: list[float | None] = []

        def poll(self) -> int | None:
            return self._code

        def wait(self, *, timeout: float | None = None) -> int:
            self.waits.append(timeout)
            self._code = 0
            return 0

    process = Process()
    read_fd, write_fd = os.pipe()
    session = managed_session.ManagedOnboardingSession(
        process, control_write_fd=write_fd
    )
    try:
        if control == "commit":
            session.commit()
        else:
            session.rollback()
        assert process.poll() == 0
        assert process.waits == [1.0]
        assert process.stdout.closed
        assert os.read(read_fd, 100) == f"{control}\n".encode()
    finally:
        os.close(read_fd)


def test_managed_prompt_uses_supplied_streams() -> None:
    from harpia.install import managed_session

    source = io.BytesIO(b"y\n2\ncustom:model\n")
    output = io.StringIO()
    prompt = managed_session._ManagedPrompt(
        input_stream=source, output_stream=output
    )

    assert prompt.confirm("Continue") is True
    assert source.tell() == 2
    assert prompt.choose("Choose a model", ("first", "second")) == "second"
    assert prompt.text("Ollaya model name") == "custom:model"

    rendered = output.getvalue()
    assert "Continue" in rendered
    assert "second" in rendered
    assert "Ollaya model name" in rendered


def test_managed_prompt_does_not_prefetch_type_ahead() -> None:
    from harpia.install import managed_session

    read_fd, write_fd = os.pipe()
    input_stream = os.fdopen(os.dup(read_fd), "rb", buffering=0)
    try:
        os.write(write_fd, b"y\nparent-line\n")
        os.close(write_fd)
        write_fd = -1
        prompt = managed_session._ManagedPrompt(
            input_stream=input_stream, output_stream=io.StringIO()
        )

        assert prompt.confirm("Continue") is True
        assert os.read(read_fd, len(b"parent-line\n")) == b"parent-line\n"
    finally:
        input_stream.close()
        if write_fd >= 0:
            os.close(write_fd)
        os.close(read_fd)


def test_managed_prompt_eof_is_terminal_failure() -> None:
    from harpia.install import managed_session

    prompt = managed_session._ManagedPrompt(
        input_stream=io.BytesIO(b""), output_stream=io.StringIO()
    )

    with pytest.raises(RealInstallError, match="terminal") as failure:
        prompt.confirm("Continue")

    assert managed_session._failure_category(failure.value) == "terminal"


@pytest.mark.parametrize(
    ("error", "category"),
    [
        (RealInstallError("Unsupported installer provider"), "selection"),
        (RealInstallError("Invalid provider selection"), "selection"),
        (
            RealInstallError("Interactive managed onboarding requires a terminal"),
            "terminal",
        ),
        (EOFError(), "terminal"),
        (json.JSONDecodeError("bad", "doc", 0), "protocol"),
        (ValueError("Invalid model identifier"), "provider"),
        (TypeError("provider response shape invalid"), "provider"),
        (OllayaResponseError("Malformed Ollaya response"), "provider"),
        (ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND"), "provider"),
        (InstallError("Ollaya endpoint credentials are not supported"), "selection"),
        (RealInstallError("Jev authentication failed"), "authentication"),
    ],
)
def test_managed_failure_category_distinguishes_domain_errors(error, category) -> None:
    from harpia.install import managed_session

    assert managed_session._failure_category(error) == category
    assert (
        managed_session._failure_diagnostic(error)
        == managed_session._MANAGED_FAILURE_DIAGNOSTICS[category]
    )


class RetryPrompt(Prompt):
    def __init__(self) -> None:
        self.choices = iter(("Enter another URL",))
        self.urls = iter(("http://available.test",))
        self.messages: list[str] = []

    def choose(self, message: str, options: Sequence[str]) -> str:
        self.messages.append(message)
        return next(self.choices)

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        return next(self.urls)


class RetryingGateway(SequenceGateway):
    def probe(self, endpoint: OllayaEndpoint) -> bool:
        self.probes.append(endpoint.base_url)
        return endpoint.base_url == "http://available.test"


def test_unavailable_explicit_alternate_repeats_choice_and_uses_reentered_url(
    capsys: pytest.CaptureFixture[str],
) -> None:
    gateway = RetryingGateway(("existing:model",))
    prompt = RetryPrompt()
    installer = Installer(
        runner=Runner(),
        venv_builder=type("Venv", (), {"create": lambda self, path: None})(),
        prompt=prompt,
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=gateway,
        system_name="Linux",
    )

    endpoint, model, _ = installer._onboard(
        InstallRequest(
            repository_root=Path.cwd(),
            managed_root=Path("/tmp/harpia-onboarding-test"),
            endpoint_url="http://unavailable.test",
            decider_model="existing:model",
            authorize_model=True,
            provider="ollaya",
        ),
        GpuInfo(True, "test GPU", 8),
        True,
    )

    assert endpoint.base_url == "http://available.test"
    assert model == "existing:model"
    assert gateway.probes == [
        "http://unavailable.test",
        DEFAULT_OLLAYA_ENDPOINT,
        "http://available.test",
    ]
    assert prompt.messages == ["Local Ollaya is unavailable. Choose a setup source"]
    output = capsys.readouterr().out
    assert "Ollaya endpoint is unavailable: http://unavailable.test" in output


class ScriptedPrompt(Prompt):
    def __init__(self, choices: tuple[str, ...], urls: tuple[str, ...]) -> None:
        self.choices = iter(choices)
        self.urls = iter(urls)
        self.selections: list[tuple[str, tuple[str, ...]]] = []
        self.text_prompts: list[str] = []

    def choose(self, message: str, options: Sequence[str]) -> str:
        self.selections.append((message, tuple(options)))
        return next(self.choices)

    def text(self, message: str, default: str | None = None) -> str:
        del default
        self.text_prompts.append(message)
        return next(self.urls)


class InteractiveGateway(SequenceGateway):
    def __init__(self, models: tuple[str, ...], available: set[str]) -> None:
        super().__init__(models)
        self.available = available

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        self.probes.append(endpoint.base_url)
        return endpoint.base_url in self.available


def _interactive_request(endpoint_url: str | None = None) -> InstallRequest:
    return InstallRequest(
        repository_root=Path.cwd(),
        managed_root=Path("/tmp/harpia-onboarding-test"),
        endpoint_url=endpoint_url,
        decider_model="existing:model",
        authorize_model=True,
        provider="ollaya",
    )


def test_interactive_unavailable_alternate_reoffers_available_localhost(
    capsys: pytest.CaptureFixture[str],
) -> None:
    local = DEFAULT_OLLAYA_ENDPOINT
    prompt = ScriptedPrompt(
        ("Enter another URL", "Use local Ollaya"),
        ("http://unavailable.test",),
    )
    gateway = InteractiveGateway(("existing:model",), {local})
    runner = Runner()
    installer = make_installer(runner)
    installer._prompt = prompt
    installer._gateway = gateway

    endpoint, model, _ = installer._onboard(
        _interactive_request(), GpuInfo(False, "CPU"), True
    )

    assert endpoint.base_url == local
    assert model == "existing:model"
    assert gateway.probes == [local, "http://unavailable.test"]
    assert prompt.selections[-1][1] == ("Use local Ollaya", "Enter another URL")
    assert not runner.calls
    assert "Local Ollaya is unavailable" not in capsys.readouterr().out


def test_unavailable_local_retry_reprompts_before_setup_or_download() -> None:
    class FlakyLocalGateway(InteractiveGateway):
        def __init__(self) -> None:
            super().__init__(("existing:model",), {"http://available.test"})
            self.local_checks = 0

        def probe(self, endpoint: OllayaEndpoint) -> bool:
            self.probes.append(endpoint.base_url)
            if endpoint.base_url == DEFAULT_OLLAYA_ENDPOINT:
                self.local_checks += 1
                return self.local_checks == 1
            return endpoint.base_url == "http://available.test"

    prompt = ScriptedPrompt(
        ("Use local Ollaya", "Enter another URL"),
        ("http://available.test",),
    )
    gateway = FlakyLocalGateway()
    runner = Runner()
    installer = make_installer(runner)
    installer._prompt = prompt
    installer._gateway = gateway

    endpoint, model, _ = installer._onboard(
        _interactive_request("http://unavailable.test"),
        GpuInfo(False, "CPU"),
        True,
    )

    assert endpoint.base_url == "http://available.test"
    assert model == "existing:model"
    assert gateway.probes == [
        "http://unavailable.test",
        DEFAULT_OLLAYA_ENDPOINT,
        DEFAULT_OLLAYA_ENDPOINT,
        "http://available.test",
    ]
    assert prompt.selections[-1][1] == ("Set up local Ollaya", "Enter another URL")
    assert not runner.calls


class AuthorizationPrompt(ScriptedPrompt):
    def __init__(self, choices: tuple[str, ...], urls: tuple[str, ...]) -> None:
        super().__init__(choices, urls)
        self.confirmations: list[str] = []

    def choose(self, message: str, options: Sequence[str]) -> str:
        if options in {
            ("Set up local Ollaya", "Enter another URL"),
            ("Use local Ollaya", "Enter another URL"),
        }:
            return super().choose(message, options)
        self.selections.append((message, tuple(options)))
        return options[0]

    def confirm(self, message: str) -> bool:
        self.confirmations.append(message)
        return True


def test_local_setup_with_existing_cli_requires_model_and_download_authorization() -> (
    None
):
    prompt = AuthorizationPrompt(
        ("Set up local Ollaya", "Enter another URL"),
        ("http://available.test",),
    )

    class BootstrappedLocalGateway(InteractiveGateway):
        def __init__(self) -> None:
            super().__init__(("decima:small",), set())
            self.local_probes = 0

        def probe(self, endpoint: OllayaEndpoint) -> bool:
            self.probes.append(endpoint.base_url)
            if endpoint.base_url == DEFAULT_OLLAYA_ENDPOINT:
                self.local_probes += 1
                return self.local_probes >= 2
            return False

    gateway = BootstrappedLocalGateway()
    runner = Runner()
    installer = make_installer(runner)
    installer._prompt = prompt
    installer._gateway = gateway

    from dataclasses import replace

    endpoint, model, _ = installer._onboard(
        replace(_interactive_request(), authorize_model=None),
        GpuInfo(False, "CPU"),
        True,
    )

    assert endpoint.base_url == DEFAULT_OLLAYA_ENDPOINT
    assert model == "decima:small"
    assert len(prompt.confirmations) == 2
    assert "Set decima:small as Harpia's default" in prompt.confirmations[0]
    assert "Download and load Ollaya model decima:small?" in prompt.confirmations[1]
    assert runner.calls[0] == ("ollaya", "pull", "decima:small")
    assert all("install.sh" not in call for call in runner.calls)
    assert prompt.selections[0][1] == ("Set up local Ollaya", "Enter another URL")
    assert gateway.probes == [DEFAULT_OLLAYA_ENDPOINT, DEFAULT_OLLAYA_ENDPOINT]


def test_interactive_local_unavailable_offers_setup_or_existing_endpoint() -> None:
    prompt = ScriptedPrompt(("Enter another URL",), ("http://available.test",))
    gateway = InteractiveGateway(("existing:model",), {"http://available.test"})
    installer = make_installer(Runner())
    installer._prompt = prompt
    installer._gateway = gateway

    endpoint, model, _ = installer._onboard(
        _interactive_request(), GpuInfo(False, "CPU"), False
    )

    assert endpoint.base_url == "http://available.test"
    assert model == "existing:model"
    assert prompt.selections[0][1] == ("Set up local Ollaya", "Enter another URL")
    assert gateway.probes == [DEFAULT_OLLAYA_ENDPOINT, "http://available.test"]


def test_bootstrap_fallback_retries_unavailable_alternate_urls(
    capsys: pytest.CaptureFixture[str],
) -> None:
    class BootstrapFallbackGateway(InteractiveGateway):
        def __init__(self) -> None:
            super().__init__(("decima:small", "existing:model"), {"http://available.test"})

        def probe(self, endpoint: OllayaEndpoint) -> bool:
            self.probes.append(endpoint.base_url)
            return endpoint.base_url == "http://available.test"

    prompt = AuthorizationPrompt(
        ("Set up local Ollaya", "Enter another URL", "Enter another URL"),
        ("http://unavailable.test", "http://available.test"),
    )
    gateway = BootstrapFallbackGateway()
    runner = Runner()
    installer = make_installer(runner)
    installer._prompt = prompt
    installer._gateway = gateway

    endpoint, model, _ = installer._onboard(
        _interactive_request(), GpuInfo(False, "CPU"), True
    )

    assert endpoint.base_url == "http://available.test"
    assert model == "existing:model"
    assert gateway.probes == [
        DEFAULT_OLLAYA_ENDPOINT,
        DEFAULT_OLLAYA_ENDPOINT,
        "http://unavailable.test",
        "http://available.test",
    ]
    assert "Ollaya endpoint is unavailable: http://unavailable.test" in (
        capsys.readouterr().out
    )


def test_interactive_bare_ipv4_is_normalized_before_probe_and_prompt_identifies_input(
) -> None:
    expected = "http://100.84.71.9:11435"
    prompt = ScriptedPrompt(("Enter another URL",), ("100.84.71.9",))
    gateway = InteractiveGateway(("existing:model",), {expected})
    installer = make_installer(Runner())
    installer._prompt = prompt
    installer._gateway = gateway

    endpoint, model, _ = installer._onboard(
        _interactive_request(), GpuInfo(False, "CPU"), False
    )

    assert endpoint.base_url == expected
    assert model == "existing:model"
    assert gateway.probes == [DEFAULT_OLLAYA_ENDPOINT, expected]
    assert prompt.text_prompts == [
        "Existing Ollaya endpoint (IPv4 address or full URL)"
    ]


def test_invalid_bare_ipv4_is_rejected_before_probe() -> None:
    gateway = InteractiveGateway(("existing:model",), set())
    installer = make_installer(Runner())
    installer._gateway = gateway

    with pytest.raises(ValueError):
        installer._onboard(
            _interactive_request("localhost"), GpuInfo(False, "CPU"), True
        )

    assert gateway.probes == []


def test_unicode_bare_port_is_rejected_before_probe() -> None:
    gateway = InteractiveGateway(("existing:model",), set())
    installer = make_installer(Runner())
    installer._gateway = gateway

    with pytest.raises(InstallError):
        installer._onboard(
            _interactive_request("100.84.71.9:١١٤٣٥"), GpuInfo(False, "CPU"), True
        )

    assert gateway.probes == []


@pytest.mark.parametrize(
    ("selected_error", "diagnostic"),
    [
        (ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND"), "not found"),
        (ConnectionError("connection lost"), "transport failed"),
    ],
)
def test_selected_model_not_found_is_distinguished_from_transport_failure(
    selected_error: Exception, diagnostic: str
) -> None:
    class GatewayWithSelectedError:
        def verify_model(self, endpoint: OllayaEndpoint, model: str):
            del endpoint
            if model == "harpia-installer-nonexistent-model":
                raise ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND")
            raise selected_error

    installer = make_installer(Runner())
    installer._gateway = GatewayWithSelectedError()

    endpoint = OllayaEndpoint.from_url("http://ollaya.example.test")
    with pytest.raises(RealInstallError, match=diagnostic):
        installer._verify(endpoint, "missing:model")
