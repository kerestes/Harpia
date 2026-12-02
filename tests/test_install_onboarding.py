from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest

from harpia.config.global_config import GlobalConfigError, load_global_config
from harpia.install.flow import OllayaEndpoint
from harpia.install.installer import (
    DEFAULT_OLLAYA_ENDPOINT,
    GpuInfo,
    Installer,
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
        del endpoint, model
        from harpia.install.flow import DecisionVerification

        return DecisionVerification(
            answer_type="choice",
            answer="ready",
            probabilities={"ready": 1.0},
            total_duration=1,
            eval_duration=1,
        )


def test_alternate_endpoint_is_considered_only_after_default_probe() -> None:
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
            },
        )(),
        GpuInfo(True, "test GPU", 8),
        True,
    )

    assert endpoint.base_url == "http://alternate.test"
    assert model == "existing:model"
    assert gateway.probes == [DEFAULT_OLLAYA_ENDPOINT, "http://alternate.test"]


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

    request = type(
        "Request",
        (),
        {
            "endpoint_url": "http://alternate.test",
            "decider_model": None,
            "authorize_model": None,
            "authorize_model_download": None,
        },
    )()
    with pytest.raises(RealInstallError, match="remote model installation"):
        installer._onboard(request, GpuInfo(True, "test GPU", 8), True)
