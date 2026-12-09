"""The real, testable Phase 1 Harpia installation use case.

The shell script is only a thin Linux adapter.  All mutating operations are
behind injected command, virtual-environment, prompt, Ollaya, and GPU
boundaries so the installation policy can be tested without changing a host.
"""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
import termios
import urllib.error
import urllib.request
import venv
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlsplit

from harpia.adapters.harness import RegistrationResult, supported_adapters
from harpia.adapters.harness.base import _safe_diagnostic
from harpia.secret_store import SecretCommit, defer_secret_persistence

from .continuation_state import ContinuationState
from .contracts import (
    CONFIG_FILENAME,
    DEFAULT_OLLAYA_ENDPOINT,
    JEV_ENDPOINT_URL,
    OPENCODE_MINIMUM_VERSION,
    CommandResult,
    CommandRunner,
    DecisionVerification,
    InstallError,
    ModelNotFoundError,
    OllayaEndpoint,
    OllayaGateway,
    OllayaResponseError,
    OpenCodeCompatibilityError,
    TagsResponse,
    VenvBuilder,
    validate_harness,
    validate_model_identifier,
    validate_model_preferences,
)
from .contracts import (
    InstallRequest as InstallRequest,
)
from .contracts import (
    RealInstallError as RealInstallError,
)
from .managed_session import ManagedOnboardingResult, ManagedOnboardingSession
from .onboarding import coordinate_onboarding, enroll_jev, select_provider
from .paths import external_launcher_path, external_mcp_launcher_path
from .staging import StagingLifecycle

OFFICIAL_OLLAYA_INSTALLER_COMMAND = "curl -fsSL https://ollaya.dev/install.sh | sh"
MANAGED_COMMAND_NAME = "harpia"
MANAGED_MCP_COMMAND_NAME = "harpia-mcp"


class Prompt(Protocol):
    def confirm(self, message: str) -> bool:
        """Request an explicit yes/no authorization."""

    def choose(self, message: str, options: Sequence[str]) -> str:
        """Choose one value from options."""

    def text(self, message: str, default: str | None = None) -> str:
        """Request one text value."""


class OllayaDetector(Protocol):
    def detect(self) -> bool:
        """Return whether the Ollaya CLI is available."""


_OLLAYA_STANDARD_EXECUTABLE_LOCATIONS = (
    "~/.local/bin/ollaya",
    "/usr/local/bin/ollaya",
    "/usr/bin/ollaya",
)
_PREREQUISITE_NAME = r"[A-Za-z][A-Za-z0-9_.+:-]*"
_MISSING_PREREQUISITE_PATTERNS = (
    re.compile(
        rf"\b(?P<name>{_PREREQUISITE_NAME})\b\s+"
        r"(?:is\s+)?(?:required|missing|not found|not installed)\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b(?:requires?|needs?)\b\s*:?[ \t]*(?:the\s+)?"
        rf"(?P<name>{_PREREQUISITE_NAME})\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b(?:command not found|not found|not installed)\s*:?[ \t]*"
        rf"(?P<name>{_PREREQUISITE_NAME})\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"(?:^|:\s*)(?P<name>{_PREREQUISITE_NAME})\s*:\s*"
        r"(?:command\s+)?not found\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\binstall\s+(?:the\s+)?(?P<name>{_PREREQUISITE_NAME})\b",
        re.IGNORECASE,
    ),
)
_PREREQUISITE_STOP_WORDS = {
    "a",
    "an",
    "first",
    "it",
    "package",
    "prerequisite",
    "the",
    "this",
    "to",
}


def _named_missing_prerequisites(output: str) -> tuple[str, ...]:
    names: list[str] = []
    for pattern in _MISSING_PREREQUISITE_PATTERNS:
        for match in pattern.finditer(output):
            name = match.group("name")
            if name.lower() in _PREREQUISITE_STOP_WORDS or name in names:
                continue
            names.append(name)
    return tuple(names)


def _captured_streams(result: CommandResult) -> str:
    streams: list[str] = []
    if result.stdout:
        streams.append(f"stdout:\n{result.stdout.rstrip()}")
    if result.stderr:
        streams.append(f"stderr:\n{result.stderr.rstrip()}")
    return "\n".join(streams)


def _format_ollaya_command_failure(result: CommandResult) -> str:
    message = f"Ollaya installer command failed with exit code {result.returncode}."
    prerequisites = _named_missing_prerequisites(
        "\n".join(stream for stream in (result.stdout, result.stderr) if stream)
    )
    if prerequisites:
        label = (
            "Missing prerequisite"
            if len(prerequisites) == 1
            else "Missing prerequisites"
        )
        message += (
            f" {label}: {', '.join(prerequisites)}. "
            "Install the named prerequisite(s) and rerun the Ollaya installer."
        )
    diagnostics = _captured_streams(result)
    if diagnostics:
        message += f"\nOllaya installer diagnostics:\n{diagnostics}"
    else:
        message += "\nOllaya installer produced no stdout or stderr."
    return message


def _format_ollaya_detection_failure(result: CommandResult) -> str:
    executable = shutil.which("ollaya")
    lookup = (
        f"ollaya was found at {executable}"
        if executable
        else "ollaya was not found on PATH"
    )
    message = (
        "Ollaya installer command succeeded with exit code "
        f"{result.returncode}, but post-install executable detection failed. "
        f"Executable lookup result: {lookup}. "
        "Checked standard install locations: "
        f"{', '.join(_OLLAYA_STANDARD_EXECUTABLE_LOCATIONS)}."
    )
    diagnostics = _captured_streams(result)
    if diagnostics:
        message += f"\nOllaya installer diagnostics:\n{diagnostics}"
    return message


@dataclass(frozen=True)
class ModelRecommendation:
    """One approved installer recommendation and its user-facing metadata."""

    alias: str
    identifier: str
    parameter_scale: str
    approximate_weights: str
    compatibility: str

    @property
    def display(self) -> str:
        return (
            f"{self.alias} -> {self.identifier} | {self.parameter_scale} | "
            f"~{self.approximate_weights} | {self.compatibility}"
        )


MODEL_RECOMMENDATIONS: tuple[ModelRecommendation, ...] = (
    ModelRecommendation(
        alias="small",
        identifier="decima:small",
        parameter_scale="122M parameters",
        approximate_weights="510 MB",
        compatibility="CPU-friendly and GPU-compatible",
    ),
    ModelRecommendation(
        alias="recommended",
        identifier="winnow:e4b",
        parameter_scale="approximately 4.6B parameters",
        approximate_weights="8.0 GB",
        compatibility=(
            "CPU-compatible but much slower; GPU-compatible when memory permits"
        ),
    ),
    ModelRecommendation(
        alias="large",
        identifier="winnow:12b",
        parameter_scale="12B parameters",
        approximate_weights="12.7 GB",
        compatibility=(
            "CPU-compatible but much slower; intended for GPUs with sufficient memory"
        ),
    ),
)


@dataclass(frozen=True)
class GpuInfo:
    available: bool
    description: str
    memory_gb: float | None = None
    detection_failed: bool = False


class GpuDetector(Protocol):
    def detect(self) -> GpuInfo:
        """Detect GPU capability without installing drivers."""


class SubprocessRunner:
    def run(
        self,
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        try:
            completed = subprocess.run(
                list(args),
                cwd=cwd,
                env=env,
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            return CommandResult(returncode=127, stderr=str(exc))
        return CommandResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

    def run_shell(self, command: str) -> CommandResult:
        try:
            completed = subprocess.run(
                command,
                shell=True,
                executable="/bin/bash",
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            return CommandResult(returncode=127, stderr=str(exc))
        return CommandResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

    def run_streaming(
        self,
        args: Sequence[str],
        *,
        on_output: Callable[[str], None],
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        """Run an argv command while forwarding combined output as it arrives."""

        try:
            process = subprocess.Popen(
                list(args),
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except OSError as exc:
            return CommandResult(returncode=127, stderr=str(exc))

        assert process.stdout is not None
        stream = cast(Any, process.stdout)
        chunks: list[str] = []
        while True:
            chunk = stream.read1(4096)
            if not chunk:
                break
            text = chunk.decode("utf-8", errors="replace")
            chunks.append(text)
            on_output(text)
        return CommandResult(
            returncode=process.wait(),
            stdout="".join(chunks),
        )


class LocalVenvBuilder:
    def create(self, path: Path) -> None:
        venv.EnvBuilder(with_pip=True, clear=False).create(path)


class CliOllayaDetector:
    def __init__(self, runner: CommandRunner) -> None:
        self._runner = runner

    def detect(self) -> bool:
        result = self._runner.run(("ollaya", "--version"))
        return result.returncode == 0


class NvidiaGpuDetector:
    """Inspect NVIDIA hardware through the existing ``nvidia-smi`` command."""

    def __init__(self, runner: CommandRunner) -> None:
        self._runner = runner

    def detect(self) -> GpuInfo:
        result = self._runner.run(
            (
                "nvidia-smi",
                "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits",
            )
        )
        if result.returncode == 127:
            return GpuInfo(False, "NVIDIA inspection tool unavailable")
        if result.returncode != 0:
            return GpuInfo(False, "NVIDIA GPU detection failed", detection_failed=True)
        line = result.stdout.strip().splitlines()[0] if result.stdout.strip() else ""
        if not line:
            return GpuInfo(False, "No NVIDIA GPU was detected")
        name, separator, raw_memory = line.partition(",")
        if not separator or not name.strip():
            return GpuInfo(False, "NVIDIA GPU detection failed", detection_failed=True)
        try:
            memory_gb = float(raw_memory.strip()) / 1024 if raw_memory.strip() else None
        except ValueError:
            memory_gb = None
        return GpuInfo(True, name.strip(), memory_gb)


class AmdGpuDetector:
    """Inspect AMD hardware through the existing ``rocminfo`` command."""

    def __init__(self, runner: CommandRunner) -> None:
        self._runner = runner

    def detect(self) -> GpuInfo:
        result = self._runner.run(("rocm-smi",))
        if result.returncode == 127:
            result = self._runner.run(("rocminfo",))
        if result.returncode == 127:
            return GpuInfo(False, "AMD inspection tool unavailable")
        if result.returncode != 0:
            return GpuInfo(False, "AMD GPU detection failed", detection_failed=True)
        output = result.stdout.strip()
        if not output:
            return GpuInfo(False, "AMD GPU detection failed", detection_failed=True)
        return GpuInfo(True, "AMD GPU detected")


class IntelGpuDetector:
    """Inspect Intel hardware through the existing ``xpu-smi`` command."""

    def __init__(self, runner: CommandRunner) -> None:
        self._runner = runner

    def detect(self) -> GpuInfo:
        result = self._runner.run(("xpu-smi", "discovery"))
        if result.returncode == 127:
            return GpuInfo(False, "Intel inspection tool unavailable")
        if result.returncode != 0:
            return GpuInfo(False, "Intel GPU detection failed", detection_failed=True)
        output = result.stdout.strip()
        if not output:
            return GpuInfo(False, "Intel GPU detection failed", detection_failed=True)
        return GpuInfo(True, "Intel GPU detected")


class LocalGpuDetector:
    """Combine local vendor probes without installing or changing drivers."""

    def __init__(self, runner: CommandRunner) -> None:
        self._detectors = (
            NvidiaGpuDetector(runner),
            AmdGpuDetector(runner),
            IntelGpuDetector(runner),
        )

    def detect(self) -> GpuInfo:
        """Aggregate independent probes, preferring confirmed hardware."""

        detected: list[GpuInfo] = []
        for detector in self._detectors:
            try:
                item = detector.detect()
            except Exception:
                item = GpuInfo(False, "GPU vendor probe failed", detection_failed=True)
            detected.append(item)
            if item.available:
                return item
        if any(item.detection_failed for item in detected):
            return GpuInfo(False, "Local GPU detection failed", detection_failed=True)
        return GpuInfo(False, "No usable local GPU detected")


class UrllibOllayaGateway:
    """HTTP adapter for Ollaya's typed native endpoints only."""

    def __init__(self, timeout_seconds: float = 100.0) -> None:
        self._timeout_seconds = timeout_seconds

    def _request(
        self,
        url: str,
        *,
        method: str = "GET",
        payload: Mapping[str, object] | None = None,
    ) -> object:
        body = None
        headers: dict[str, str] = {}
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(
                request, timeout=self._timeout_seconds
            ) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            try:
                payload = json.loads(exc.read().decode("utf-8"))
            except (OSError, ValueError, UnicodeError):
                payload = None
            if (
                isinstance(payload, Mapping)
                and payload.get("code") == "MODEL_NOT_FOUND"
            ):
                raise ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND") from exc
            raise RealInstallError(f"Ollaya request failed: {url}") from exc
        except (ValueError, UnicodeError) as exc:
            raise OllayaResponseError("Malformed Ollaya response") from exc
        except OSError as exc:
            raise RealInstallError(f"Ollaya request failed: {url}") from exc

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        try:
            request = urllib.request.Request(endpoint.root_url, method="GET")
            with urllib.request.urlopen(request, timeout=self._timeout_seconds):
                return True
        except (OSError, urllib.error.URLError):
            return False

    def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
        return TagsResponse.from_payload(self._request(endpoint.tags_url))

    def verify_model(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        # This is a typed probe, not a chat or text-generation request.
        payload = {
            "model": model,
            "state": "Harpia installer liveness check.",
            "questions": {
                "harpia_liveness": {
                    "type": "choice",
                    "instructions": "Respond to this typed request.",
                    "criteria": ["responded", "unavailable"],
                }
            },
        }
        return DecisionVerification.from_payload(
            self._request(endpoint.decide_url, method="POST", payload=payload)
        )


@dataclass(frozen=True)
class InstallResult:
    managed_root: Path
    virtual_environment: Path
    managed_command: Path
    external_command: Path
    managed_mcp_command: Path
    external_mcp_command: Path
    config_path: Path
    conflicts: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    registrations: tuple[RegistrationResult, ...] = ()


def _lexical_path(path: Path) -> Path:
    """Return an absolute path without resolving any symlink."""

    return Path(os.path.abspath(os.path.expanduser(os.fspath(path))))


def _ensure_no_symlink_components(path: Path, *, label: str) -> Path:
    """Reject a path whose existing components could redirect filesystem I/O."""

    lexical = _lexical_path(path)
    current = Path(lexical.anchor)
    for component in lexical.parts[1:]:
        current /= component
        if current.is_symlink():
            raise RealInstallError(
                f"{label} contains a symlinked path component: {current}"
            )
    return lexical


class _OnboardingCollaborators:
    """Expose the installer's onboarding operations through a typed boundary."""

    def __init__(self, installer: Installer, gpu: GpuInfo) -> None:
        self._installer = installer
        self._gpu = gpu

    def progress(self, message: str) -> None:
        self._installer._progress(message)

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        return self._installer._probe(endpoint)

    def discover(self, endpoint: OllayaEndpoint) -> TagsResponse:
        return self._installer._discover(endpoint)

    def choose(self, message: str, options: Sequence[str]) -> str:
        return self._installer._prompt.choose(message, options)

    def text(self, message: str) -> str:
        return self._installer._prompt.text(message)

    def confirm(self, message: str) -> bool:
        return self._installer._prompt.confirm(message)

    def install_ollaya(self, request: InstallRequest) -> bool:
        self._installer._progress("Installing Ollaya")
        result = self._installer._runner.run_shell(OFFICIAL_OLLAYA_INSTALLER_COMMAND)
        if result.returncode != 0:
            raise RealInstallError(_format_ollaya_command_failure(result))
        present = self._installer._ollaya_detector.detect()
        default = OllayaEndpoint.from_url(DEFAULT_OLLAYA_ENDPOINT)
        if not present and request.endpoint_url == default.base_url:
            raise RealInstallError(_format_ollaya_detection_failure(result))
        return present

    def choose_recommended_model(self) -> str:
        selected, _ = self._installer._choose_model(
            self._installer._recommendations(self._gpu), recommendations=True
        )
        return selected

    def choose_model(self, models: Sequence[str]) -> str:
        selected, _ = self._installer._choose_model(models)
        return selected

    def confirm_model(self, request: InstallRequest, model: str) -> None:
        self._installer._confirm_model(request, model)

    def authorize_download(self, request: InstallRequest, model: str) -> None:
        self._installer._authorize_download(request, model)

    def bootstrap_model(self, model: str) -> None:
        self._installer._bootstrap_model(model)

    def verify(self, endpoint: OllayaEndpoint, model: str) -> DecisionVerification:
        return self._installer._verify(endpoint, model)


def _is_loopback_endpoint(endpoint: OllayaEndpoint) -> bool:
    hostname = urlsplit(endpoint.base_url).hostname
    return hostname in {"localhost", "127.0.0.1"}


def compute_target(endpoint: OllayaEndpoint, gpu: GpuInfo | None) -> str:
    """Classify compute placement without querying or controlling remote hardware."""

    if not _is_loopback_endpoint(endpoint):
        return "remote"
    if gpu is None or gpu.detection_failed:
        return "unknown"
    return "gpu" if gpu.available else "cpu"


_OPENCODE_VERSION_PATTERN = re.compile(
    r"^\s*(?:opencode(?:\s+version)?\s+)?v?(\d+)\.(\d+)\.(\d+)(?:\s+.*)?$",
    re.IGNORECASE,
)


def _parse_opencode_version(output: str) -> tuple[int, int, int] | None:
    match = _OPENCODE_VERSION_PATTERN.match(output.strip())
    if match is None:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def _require_opencode_compatibility(runner: CommandRunner) -> None:
    result = runner.run(("opencode", "--version"))
    detected = _safe_diagnostic((result.stdout or result.stderr).strip())
    version = _parse_opencode_version(result.stdout) if result.returncode == 0 else None
    if version is None or version < OPENCODE_MINIMUM_VERSION:
        detail = detected or "no version output"
        raise OpenCodeCompatibilityError(
            "OpenCode >= 2.1.0 is required; detected: " + detail
        )


class Installer:
    """Apply the approved Linux installation flow through injectable seams."""

    def __init__(
        self,
        *,
        runner: CommandRunner,
        venv_builder: VenvBuilder,
        prompt: Prompt,
        ollaya_detector: OllayaDetector,
        gpu_detector: GpuDetector,
        gateway: OllayaGateway,
        system_name: str | None = None,
        managed_session_factory: Callable[..., object] | None = None,
    ) -> None:
        self._runner = runner
        self._venv_builder = venv_builder
        self._prompt = prompt
        self._ollaya_detector = ollaya_detector
        self._gpu_detector = gpu_detector
        self._gateway = gateway
        self._system_name = system_name or platform.system()
        self._managed_session_factory = managed_session_factory

    def _probe(self, endpoint: OllayaEndpoint) -> bool:
        """Probe liveness when supported, retaining old injected gateway fakes."""

        probe = getattr(self._gateway, "probe", None)
        if probe is None:
            try:
                self._gateway.discover_models(endpoint)
            except Exception:
                return False
            return True
        try:
            return bool(probe(endpoint))
        except Exception:
            return False

    def _discover(self, endpoint: OllayaEndpoint) -> TagsResponse:
        try:
            tags = self._gateway.discover_models(endpoint)
        except Exception as exc:
            raise RealInstallError("Ollaya model discovery failed") from exc
        if not isinstance(tags, TagsResponse):
            raise RealInstallError("Ollaya /api/tags response was malformed")
        return tags

    def _verify(self, endpoint: OllayaEndpoint, model: str) -> DecisionVerification:
        try:
            self._gateway.verify_model(endpoint, "harpia-installer-nonexistent-model")
        except ModelNotFoundError:
            pass
        except OllayaResponseError as exc:
            raise RealInstallError(
                "Ollaya negative-control response was malformed"
            ) from exc
        except Exception as exc:
            raise RealInstallError("Ollaya negative-control transport failed") from exc
        else:
            raise RealInstallError(
                "Ollaya negative control did not return MODEL_NOT_FOUND"
            )
        try:
            verification = self._gateway.verify_model(endpoint, model)
        except ModelNotFoundError as exc:
            raise RealInstallError(
                f"Ollaya selected model was not found: {model}"
            ) from exc
        except OllayaResponseError as exc:
            raise RealInstallError(
                "Ollaya selected-model response was malformed"
            ) from exc
        except Exception as exc:
            raise RealInstallError("Ollaya selected-model transport failed") from exc
        if not isinstance(verification, DecisionVerification):
            raise RealInstallError("Ollaya /api/decide verification was malformed")
        return verification

    @staticmethod
    def _recommendations(
        gpu: GpuInfo,
    ) -> tuple[ModelRecommendation, ...]:
        """Return the fixed three-item cross-hardware recommendation menu."""

        del gpu
        return MODEL_RECOMMENDATIONS

    def _choose_model(
        self,
        options: Sequence[str | ModelRecommendation],
        *,
        recommendations: bool = False,
    ) -> tuple[str, bool]:
        menu = tuple(options)
        manual = "Enter a model name manually"
        identifiers_by_display: dict[str, str] = {}
        display_options: list[str] = []
        for option in menu:
            if isinstance(option, ModelRecommendation):
                display = option.display
                identifiers_by_display[display] = option.identifier
                identifiers_by_display[option.alias] = option.identifier
                display_options.append(display)
            else:
                display_options.append(option)
        if recommendations and manual not in display_options:
            display_options.append(manual)
        selected = self._prompt.choose(
            "Select the Ollaya decider model", tuple(display_options)
        )
        if selected == manual:
            return validate_model_identifier(
                self._prompt.text("Ollaya model name"), field_name="Ollaya model"
            ), True
        selected_identifier = identifiers_by_display.get(selected, selected)
        return validate_model_identifier(selected_identifier), True

    def _confirm_model(self, request: InstallRequest, model: str) -> None:
        authorization = request.authorize_model
        if authorization is None:
            authorization = self._prompt.confirm(
                f"Set {model} as Harpia's default Ollaya decider model?"
            )
        if not authorization:
            raise RealInstallError("The Harpia default model was not confirmed")

    @staticmethod
    def _render_pull_output(output: str) -> None:
        print(output, end="", flush=True)

    def _bootstrap_model(self, model: str) -> None:
        self._progress(f"Downloading Ollaya model {model}")
        streaming_runner = getattr(self._runner, "run_streaming", None)
        if callable(streaming_runner):
            pull = streaming_runner(
                ("ollaya", "pull", model),
                on_output=self._render_pull_output,
            )
        else:
            # Retain compatibility with older injected test runners while the
            # production boundary uses the streaming implementation above.
            pull = self._runner.run(("ollaya", "pull", model))
        if pull.returncode != 0:
            diagnostics = _captured_streams(pull)
            detail = (
                f"\n{diagnostics}"
                if diagnostics
                else "\nOllaya model pull produced no stdout or stderr."
            )
            raise RealInstallError(
                f"Ollaya model download failed with exit code {pull.returncode}."
                f"{detail}"
            )
        self._progress(f"Loading Ollaya model {model}")
        # Supplying typed questions, a concrete state, and JSON output uses the
        # documented run contract and cannot fall through to the terminal prompt.
        questions = json.dumps(
            {
                "harpia_ready": {
                    "type": "choice",
                    "instructions": "Is this Ollaya model ready for typed decisions?",
                    "criteria": ["ready", "unavailable"],
                }
            },
            separators=(",", ":"),
        )
        run = self._runner.run(
            (
                "ollaya",
                "run",
                model,
                "--questions",
                questions,
                "--format",
                "json",
                "Harpia installer model verification.",
            )
        )
        if run.returncode != 0:
            detail = run.stderr.strip() or run.stdout.strip()
            raise RealInstallError(f"Ollaya model load failed: {detail}")

    def _authorize_download(self, request: InstallRequest, model: str) -> None:
        authorization = request.authorize_model_download
        if authorization is None:
            authorization = self._prompt.confirm(
                f"Download and load Ollaya model {model}?"
            )
        if not authorization:
            raise RealInstallError("Ollaya model download was not authorized")

    def _onboard(
        self, request: InstallRequest, gpu: GpuInfo, detector_present: bool
    ) -> tuple[OllayaEndpoint | None, str | None, DecisionVerification | None]:
        """Delegate endpoint selection and model readiness to onboarding."""

        return coordinate_onboarding(
            _OnboardingCollaborators(self, gpu), request, detector_present
        )

    @staticmethod
    def _progress(message: str) -> None:
        print(f"Harpia: {message}...", flush=True)

    @staticmethod
    def _snapshot_harness_files() -> dict[Path, bytes | None]:
        snapshots: dict[Path, bytes | None] = {}
        for adapter in supported_adapters(home=Path.home()).values():
            snapshot_targets = getattr(adapter, "snapshot_targets", None)
            targets = (
                snapshot_targets() if callable(snapshot_targets) else (adapter.target,)
            )
            for target in targets:
                try:
                    snapshots[target] = (
                        target.read_bytes()
                        if target.is_file() and not target.is_symlink()
                        else None
                    )
                except OSError:
                    snapshots[target] = None
        return snapshots

    @staticmethod
    def _restore_harness_files(snapshots: dict[Path, bytes | None]) -> None:
        errors: list[str] = []
        for target, content in snapshots.items():
            try:
                if content is None:
                    if target.is_file() and not target.is_symlink():
                        target.unlink()
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(content)
            except Exception as exc:
                errors.append(f"{target}: {exc}")
        if errors:
            raise OSError("; ".join(errors))

    @staticmethod
    def _verify_harness_files(snapshots: dict[Path, bytes | None]) -> None:
        errors: list[str] = []
        for target, content in snapshots.items():
            try:
                actual = (
                    target.read_bytes()
                    if target.is_file() and not target.is_symlink()
                    else None
                )
            except OSError as exc:
                errors.append(f"{target}: {exc}")
                continue
            if actual != content:
                errors.append(f"harness rollback verification failed: {target}")
        if errors:
            raise OSError("; ".join(errors))

    @staticmethod
    def _restore_external_launchers(
        previous: dict[Path, bytes | None], root: Path
    ) -> None:
        from .paths import launcher_content

        expected = {
            external_launcher_path(): launcher_content(
                root / ".venv" / "bin" / "python", "harpia.adapters.cli.app", "harpia"
            ),
            external_mcp_launcher_path(): launcher_content(
                root / ".venv" / "bin" / "python",
                "harpia.adapters.mcp.server",
                "harpia-mcp",
            ),
        }
        errors: list[str] = []
        for path, content in previous.items():
            try:
                if content is None:
                    if (
                        path.is_file()
                        and not path.is_symlink()
                        and path.read_bytes() == expected[path]
                    ):
                        path.unlink()
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
            except Exception as exc:
                errors.append(f"{path}: {exc}")
        if errors:
            raise OSError("; ".join(errors))

    @staticmethod
    def _verify_external_launchers(previous: dict[Path, bytes | None]) -> None:
        errors: list[str] = []
        for path, content in previous.items():
            try:
                actual = (
                    path.read_bytes()
                    if path.is_file() and not path.is_symlink()
                    else None
                )
            except OSError as exc:
                errors.append(f"{path}: {exc}")
                continue
            if actual != content:
                errors.append(f"launcher rollback verification failed: {path}")
        if errors:
            raise OSError("; ".join(errors))

    def _restore_lifecycle_references(
        self,
        harness_before: dict[Path, bytes | None],
        external_before: dict[Path, bytes | None],
        root: Path,
    ) -> None:
        errors: list[str] = []
        try:
            self._restore_harness_files(harness_before)
        except Exception as exc:
            errors.append(str(exc))
        try:
            self._restore_external_launchers(external_before, root)
        except Exception as exc:
            errors.append(str(exc))
        try:
            self._verify_harness_files(harness_before)
        except Exception as exc:
            errors.append(str(exc))
        try:
            self._verify_external_launchers(external_before)
        except Exception as exc:
            errors.append(str(exc))
        if errors:
            raise OSError("; ".join(errors))

    def install(self, request: InstallRequest) -> InstallResult:
        """Prepare the managed runtime before entering provider onboarding."""

        # Existing injected collaborators are intentionally retained as a
        # compatibility seam for deterministic legacy unit tests. Production
        # always uses the managed subprocess session below.
        if self._managed_session_factory is None and (
            not isinstance(self._runner, SubprocessRunner)
            or not isinstance(self._gateway, UrllibOllayaGateway)
            or not isinstance(self._ollaya_detector, CliOllayaDetector)
        ):
            return self._install_legacy(request)
        if self._system_name != "Linux":
            raise RealInstallError("Harpia installation is Linux only")
        if not ((3, 11) <= sys.version_info[:2] < (3, 16)):
            raise RealInstallError(
                "Python 3.11-3.15 is required for Harpia installation"
            )

        root = _lexical_path(request.managed_root)
        _ensure_no_symlink_components(root, label="Managed installation root")
        repository = _lexical_path(request.repository_root)
        if not (repository / "pyproject.toml").is_file():
            raise RealInstallError(
                f"Repository root does not contain pyproject.toml: {repository}"
            )
        if root.exists() and (root.is_symlink() or not root.is_dir()):
            raise RealInstallError(
                f"Managed installation root is not a directory: {root}"
            )

        external_command = external_launcher_path()
        external_mcp_command = external_mcp_launcher_path()
        external_before: dict[Path, bytes | None] = {}
        for path in (external_command, external_mcp_command):
            _ensure_no_symlink_components(
                path.parent, label="User-local launcher directory"
            )
            if path.is_symlink():
                external_before[path] = None
            elif path.is_file():
                external_before[path] = path.read_bytes()
            else:
                external_before[path] = None

        harness_before = self._snapshot_harness_files()
        lifecycle = StagingLifecycle(
            runner=self._runner,
            venv_builder=self._venv_builder,
            progress=self._progress,
        )
        prepared = lifecycle.prepare(root=root, repository=repository)
        session: object | None = None
        try:
            factory = self._managed_session_factory
            if factory is None:
                factory = ManagedOnboardingSession.start
            started = factory(
                prepared.staging_root / ".venv" / "bin" / "python",
                request,
                cwd=prepared.staging_root,
            )
            if (
                not isinstance(started, tuple)
                or len(started) != 2
                or not isinstance(started[1], ManagedOnboardingResult)
            ):
                raise RealInstallError("Managed onboarding returned an invalid session")
            session, onboarding = started
            provider = onboarding.provider
            endpoint_url = onboarding.endpoint_url
            model = onboarding.model
            target = onboarding.compute_target
            if provider == "none":
                if (
                    endpoint_url is not None
                    or model is not None
                    or target != "unknown"
                ):
                    raise RealInstallError(
                        "Managed onboarding returned invalid none state"
                    )
            elif provider == "jev":
                if (
                    endpoint_url != JEV_ENDPOINT_URL
                    or model is None
                    or target != "remote"
                ):
                    raise RealInstallError(
                        "Managed onboarding returned invalid Jev state"
                    )
            elif provider == "ollaya":
                if endpoint_url is None or model is None:
                    raise RealInstallError(
                        "Managed onboarding returned incomplete Ollaya state"
                    )
                OllayaEndpoint.from_url(endpoint_url)
            else:
                raise RealInstallError("Managed onboarding returned invalid provider")

            harness = request.harness or self._prompt.choose(
                "Select the harness", ("OpenCode", "Claude Code", "Codex")
            )
            harness = validate_harness(harness)
            if harness == "OpenCode":
                _require_opencode_compatibility(self._runner)
            preferences = request.model_preferences
            if preferences is None:
                collected: list[str] = []
                for number in range(1, 4):
                    value = self._prompt.text(
                        "Preferred harness model "
                        f"{number} (optional; press Enter to continue):"
                    )
                    if not value:
                        break
                    collected.append(value)
                preferences = tuple(collected)
            preferences = validate_model_preferences(preferences)
            authorize_config = request.authorize_config
            if authorize_config is None:
                authorize_config = self._prompt.confirm(
                    "Write validated Harpia global configuration to "
                    f"{root / CONFIG_FILENAME}?"
                )
            if not authorize_config:
                raise RealInstallError(
                    "Writing Harpia global configuration was not authorized"
                )

            continuation = ContinuationState(
                managed_root=root,
                endpoint_url=endpoint_url,
                model=model,
                harness=harness,
                model_preferences=preferences or (),
                compute_target=target,
                authorize_config=True,
                provider=provider,
            )
            session_handle = cast(Any, session)
            warnings, registrations = lifecycle.commit(
                prepared=prepared,
                continuation=continuation,
                restore_references=lambda: self._restore_lifecycle_references(
                    harness_before, external_before, root
                ),
                commit_secret=session_handle.commit,
                restore_secret=session_handle.rollback,
            )
        except Exception:
            if session is not None:
                rollback = getattr(session, "rollback", None)
                if callable(rollback):
                    try:
                        rollback()
                    except Exception:
                        pass
                if prepared.staging_root.exists():
                    prepared.abort()
            elif prepared.staging_root.exists():
                prepared.abort()
            raise

        close = getattr(session, "close", None)
        if callable(close):
            close()
        warning_items = list(warnings)
        path_entries = os.environ.get("PATH", "").split(os.pathsep)
        if str(external_command.parent) not in path_entries:
            warning_items.append(
                "User-local command directory is not on PATH: "
                f"{external_command.parent}; shell startup files were not modified"
            )
        return InstallResult(
            managed_root=root,
            virtual_environment=root / ".venv",
            managed_command=root / "bin" / MANAGED_COMMAND_NAME,
            external_command=external_command,
            managed_mcp_command=root / "bin" / MANAGED_MCP_COMMAND_NAME,
            external_mcp_command=external_mcp_command,
            config_path=root / CONFIG_FILENAME,
            conflicts=tuple(warning_items),
            warnings=tuple(warning_items),
            registrations=registrations,
        )

    def _install_legacy(self, request: InstallRequest) -> InstallResult:
        """Build in a staging root and swap only after managed finalization."""
        if self._system_name != "Linux":
            raise RealInstallError("Harpia installation is Linux only")
        if not ((3, 11) <= sys.version_info[:2] < (3, 16)):
            raise RealInstallError(
                "Python 3.11-3.15 is required for Harpia installation"
            )

        root = _lexical_path(request.managed_root)
        _ensure_no_symlink_components(root, label="Managed installation root")
        repository = _lexical_path(request.repository_root)
        if not (repository / "pyproject.toml").is_file():
            raise RealInstallError(
                f"Repository root does not contain pyproject.toml: {repository}"
            )
        if root.exists() and (root.is_symlink() or not root.is_dir()):
            raise RealInstallError(
                f"Managed installation root is not a directory: {root}"
            )

        external_command = external_launcher_path()
        external_mcp_command = external_mcp_launcher_path()
        external_before: dict[Path, bytes | None] = {}
        for path in (external_command, external_mcp_command):
            try:
                _ensure_no_symlink_components(
                    path.parent, label="User-local launcher directory"
                )
                if path.is_symlink():
                    external_before[path] = None
                elif path.is_file():
                    external_before[path] = path.read_bytes()
                else:
                    external_before[path] = None
            except OSError as exc:
                external_before[path] = None
                if path.parent.exists():
                    raise RealInstallError(
                        f"Cannot inspect external launcher: {path}"
                    ) from exc

        provider = select_provider(request.provider, self._prompt)
        secret_commit: SecretCommit | None = None
        if provider == "none":
            endpoint_url = None
            model = None
            target = "unknown"
        elif provider == "jev":
            with defer_secret_persistence() as persistence:
                model = enroll_jev(self._prompt)
            secret_commit = persistence.commit
            endpoint_url = JEV_ENDPOINT_URL
            target = "remote"
        else:
            self._progress("Detecting Ollaya")
            detector_present = self._ollaya_detector.detect()
            # Model recommendations are deliberately independent of local hardware.
            endpoint, model, _verification = self._onboard(
                replace(request, provider=provider),
                GpuInfo(False, "GPU detection deferred"),
                detector_present,
            )
            if endpoint is None or model is None:
                raise RealInstallError("Ollaya onboarding did not select a model")
            endpoint_url = endpoint.base_url
            if _is_loopback_endpoint(endpoint):
                try:
                    gpu = self._gpu_detector.detect()
                except Exception:
                    gpu = GpuInfo(
                        False, "Local GPU detection failed", detection_failed=True
                    )
                target = compute_target(
                    endpoint, gpu if isinstance(gpu, GpuInfo) else None
                )
            else:
                target = compute_target(endpoint, None)
        harness = request.harness or self._prompt.choose(
            "Select the harness", ("OpenCode", "Claude Code", "Codex")
        )
        harness = validate_harness(harness)
        if harness == "OpenCode":
            _require_opencode_compatibility(self._runner)
        preferences = request.model_preferences
        if preferences is None:
            collected: list[str] = []
            for number in range(1, 4):
                value = self._prompt.text(
                    "Preferred harness model "
                    f"{number} (optional; press Enter to continue):"
                )
                if not value:
                    break
                collected.append(value)
            preferences = tuple(collected)
        preferences = validate_model_preferences(preferences)
        authorize_config = request.authorize_config
        if authorize_config is None:
            authorize_config = self._prompt.confirm(
                "Write validated Harpia global configuration to "
                f"{root / CONFIG_FILENAME}?"
            )
        if not authorize_config:
            raise RealInstallError(
                "Writing Harpia global configuration was not authorized"
            )

        root.parent.mkdir(parents=True, exist_ok=True)
        harness_before = self._snapshot_harness_files()
        continuation = ContinuationState(
            managed_root=root,
            endpoint_url=endpoint_url,
            model=model,
            harness=harness,
            model_preferences=preferences or (),
            compute_target=target or "cpu",
            authorize_config=True,
            provider=provider,
        )
        warnings, registrations = StagingLifecycle(
            runner=self._runner,
            venv_builder=self._venv_builder,
            progress=self._progress,
        ).install(
            root=root,
            repository=repository,
            continuation=continuation,
            restore_references=lambda: self._restore_lifecycle_references(
                harness_before, external_before, root
            ),
            **(
                {
                    "commit_secret": secret_commit.commit,
                    "restore_secret": secret_commit.rollback,
                }
                if secret_commit is not None
                else {}
            ),
        )
        warning_items = list(warnings)

        path_entries = os.environ.get("PATH", "").split(os.pathsep)
        if str(external_command.parent) not in path_entries:
            warning_items.append(
                "User-local command directory is not on PATH: "
                f"{external_command.parent}; shell startup files were not modified"
            )
        environment = root / ".venv"
        command_path = root / "bin" / MANAGED_COMMAND_NAME
        mcp_command_path = root / "bin" / MANAGED_MCP_COMMAND_NAME
        return InstallResult(
            managed_root=root,
            virtual_environment=environment,
            managed_command=command_path,
            external_command=external_command,
            managed_mcp_command=mcp_command_path,
            external_mcp_command=external_mcp_command,
            config_path=root / CONFIG_FILENAME,
            conflicts=tuple(warning_items),
            warnings=tuple(warning_items),
            registrations=registrations,
        )


def _flush_pending_tty_input() -> None:
    if sys.stdin.isatty():
        termios.tcflush(sys.stdin.fileno(), termios.TCIFLUSH)


class ConsolePrompt:
    def confirm(self, message: str) -> bool:
        _flush_pending_tty_input()
        answer = input(f"{message} [y/N] ").strip().lower()
        return answer in {"y", "yes"}

    def choose(self, message: str, options: Sequence[str]) -> str:
        _flush_pending_tty_input()
        print(message, flush=True)
        for index, option in enumerate(options, start=1):
            print(f"  {index}. {option}", flush=True)
        answer = input("Choose an option: ").strip()
        try:
            number = int(answer)
        except ValueError as exc:
            raise RealInstallError("Invalid selection") from exc
        if not 1 <= number <= len(options):
            raise RealInstallError("Invalid selection")
        return options[number - 1]

    def text(self, message: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None else ""
        _flush_pending_tty_input()
        separator = " " if message.endswith(":") else ": "
        value = input(f"{message}{suffix}{separator}").strip()
        return value or (default or "")


def build_production_installer() -> Installer:
    runner = SubprocessRunner()
    return Installer(
        runner=runner,
        venv_builder=LocalVenvBuilder(),
        prompt=ConsolePrompt(),
        ollaya_detector=CliOllayaDetector(runner),
        gpu_detector=LocalGpuDetector(runner),
        gateway=UrllibOllayaGateway(),
    )


def main(argv: list[str] | None = None) -> int:
    from harpia.logging import configure_logging

    configure_logging(file_logging=False).info("Starting Harpia installer")
    import argparse

    parser = argparse.ArgumentParser(prog="install.sh")
    parser.add_argument("--apply", action="store_true", required=True)
    parser.add_argument("--repo-root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        from harpia.config.paths import managed_installation_path

        result = build_production_installer().install(
            InstallRequest(
                repository_root=args.repo_root,
                managed_root=managed_installation_path(),
                provider=None,
            )
        )
    except (InstallError, OSError, urllib.error.URLError) as exc:
        print(f"Harpia installation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Harpia installed in {result.managed_root}")
    print(f"Managed command: {result.managed_command}")
    print(f"User-local command: {result.external_command}")
    managed_mcp = getattr(result, "managed_mcp_command", result.managed_command)
    external_mcp = getattr(result, "external_mcp_command", result.external_command)
    print(f"Managed MCP command: {managed_mcp}")
    print(f"User-local MCP command: {external_mcp}")
    print(
        "If `harpia` is not found immediately, open a new terminal or refresh "
        "the shell command lookup; Harpia does not modify shell startup files."
    )
    for conflict in result.conflicts:
        print(f"Conflict: {conflict}", file=sys.stderr)
    for warning in result.warnings:
        print(f"Warning: {warning}")
    for registration in getattr(result, "registrations", ()):
        stream = (
            sys.stderr
            if registration.status in {"conflicting", "failed"}
            else sys.stdout
        )
        detail = f": {registration.message}" if registration.message else ""
        status = (
            "registration completed"
            if registration.status == "completed"
            else registration.status
        )
        print(
            f"MCP registration ({registration.harness}): {status}{detail}",
            file=stream,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
