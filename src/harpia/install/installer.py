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
import uuid
import venv
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast

from harpia.adapters.harness import RegistrationResult, supported_adapters

from .continuation_state import ContinuationState
from .flow import (
    DecisionVerification,
    InstallError,
    OllayaEndpoint,
    OllayaGateway,
    TagsResponse,
    validate_harness,
    validate_model_identifier,
    validate_model_preferences,
)
from .paths import external_launcher_path, external_mcp_launcher_path

DEFAULT_OLLAYA_ENDPOINT = "http://127.0.0.1:11435"
OLLAYA_ONLY_MESSAGE = (
    "Harpia v0.1 supports Ollaya only; other providers and API-key-based "
    "providers are not supported."
)
OFFICIAL_OLLAYA_INSTALLER_COMMAND = "curl -fsSL https://ollaya.dev/install.sh | sh"
MANAGED_COMMAND_NAME = "harpia"
MANAGED_MCP_COMMAND_NAME = "harpia-mcp"
CONFIG_FILENAME = "config.yml"


class RealInstallError(InstallError):
    """Raised when an installation cannot be completed safely."""


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""


class CommandRunner(Protocol):
    def run(
        self,
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        """Run an argv command without invoking a shell."""

    def run_shell(self, command: str) -> CommandResult:
        """Run an explicitly authorized shell command."""


class VenvBuilder(Protocol):
    def create(self, path: Path) -> None:
        """Create a virtual environment at path."""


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
        if result.returncode != 0:
            return GpuInfo(False, "No NVIDIA GPU was detected")
        line = result.stdout.strip().splitlines()[0] if result.stdout.strip() else ""
        name, _, raw_memory = line.partition(",")
        try:
            memory_gb = float(raw_memory.strip()) / 1024 if raw_memory.strip() else None
        except ValueError:
            memory_gb = None
        description = name.strip() or "NVIDIA GPU detected"
        return GpuInfo(True, description, memory_gb)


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
        except (OSError, ValueError, UnicodeError) as exc:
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
            "state": "Harpia installer model verification.",
            "questions": {
                "harpia_ready": {
                    "type": "choice",
                    "instructions": "Is this Ollaya model ready for typed decisions?",
                    "criteria": ["ready", "unavailable"],
                }
            },
        }
        return DecisionVerification.from_payload(
            self._request(endpoint.decide_url, method="POST", payload=payload)
        )


@dataclass(frozen=True)
class InstallRequest:
    repository_root: Path
    managed_root: Path
    endpoint_url: str | None = None
    decider_model: str | None = None
    harness: str | None = None
    model_preferences: tuple[str, ...] | None = None
    compute_target: str | None = None
    authorize_ollaya_install: bool | None = None
    authorize_model: bool | None = None
    authorize_model_download: bool | None = None
    authorize_config: bool | None = None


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
    ) -> None:
        self._runner = runner
        self._venv_builder = venv_builder
        self._prompt = prompt
        self._ollaya_detector = ollaya_detector
        self._gpu_detector = gpu_detector
        self._gateway = gateway
        self._system_name = system_name or platform.system()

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
            verification = self._gateway.verify_model(endpoint, model)
        except Exception as exc:
            raise RealInstallError(
                "Ollaya typed readiness verification failed"
            ) from exc
        if not isinstance(verification, DecisionVerification):
            raise RealInstallError("Ollaya /api/decide verification was malformed")
        if verification.answer_type != "choice" or verification.answer != "ready":
            raise RealInstallError(
                "Ollaya /api/decide verification requires typed choice: ready"
            )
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
    ) -> tuple[OllayaEndpoint, str, DecisionVerification]:
        """Complete Ollaya-first onboarding before managed files are changed."""

        print(OLLAYA_ONLY_MESSAGE, flush=True)
        default = OllayaEndpoint.from_url(DEFAULT_OLLAYA_ENDPOINT)
        endpoint: OllayaEndpoint | None = None
        tags: TagsResponse | None = None
        if request.endpoint_url is None:
            self._progress(f"Probing local Ollaya endpoint {DEFAULT_OLLAYA_ENDPOINT}")
            if self._probe(default):
                endpoint, tags = default, self._discover(default)
        else:
            configured_url = request.endpoint_url
            configured = OllayaEndpoint.from_url(configured_url)
            if configured.base_url == default.base_url:
                # The default URL is local onboarding, not an arbitrary alternate
                # endpoint. If the local CLI is absent, retain the install branch.
                if detector_present and self._probe(default):
                    endpoint, tags = default, self._discover(default)
            elif hasattr(self._gateway, "probe"):
                # Even a supplied alternate URL is considered only after the
                # default local endpoint has been probed.
                self._progress(
                    f"Probing local Ollaya endpoint {DEFAULT_OLLAYA_ENDPOINT}"
                )
                if self._probe(default):
                    endpoint, tags = default, self._discover(default)
                elif self._probe(configured):
                    endpoint, tags = configured, self._discover(configured)
                else:
                    raise RealInstallError("Configured Ollaya endpoint is unavailable")
            elif self._probe(configured):
                # Legacy injected gateways without a liveness method cannot
                # distinguish a probe; retain their explicit endpoint behavior.
                endpoint, tags = configured, self._discover(configured)
            else:
                raise RealInstallError("Configured Ollaya endpoint is unavailable")

        if endpoint is None:
            if not detector_present:
                authorization = request.authorize_ollaya_install
                if authorization is None:
                    authorization = self._prompt.confirm(
                        "Ollaya is unavailable locally. Authorize the official Ollaya "
                        f"installer command {OFFICIAL_OLLAYA_INSTALLER_COMMAND}?"
                    )
                if not authorization:
                    raise RealInstallError("Ollaya installation was not authorized")
                self._progress("Installing Ollaya")
                result = self._runner.run_shell(OFFICIAL_OLLAYA_INSTALLER_COMMAND)
                if result.returncode != 0:
                    raise RealInstallError(_format_ollaya_command_failure(result))
                detector_present = self._ollaya_detector.detect()
                if not detector_present and request.endpoint_url == default.base_url:
                    raise RealInstallError(_format_ollaya_detection_failure(result))
                if detector_present and self._probe(default):
                    endpoint, tags = default, self._discover(default)
            if endpoint is None and detector_present:
                # An installed CLI can bootstrap a local server/model without
                # changing a service unit or an external OLLAYA_DEVICE setting.
                selected, _ = self._choose_model(
                    self._recommendations(gpu), recommendations=True
                )
                self._confirm_model(request, selected)
                self._authorize_download(request, selected)
                self._bootstrap_model(selected)
                if self._probe(default):
                    endpoint, tags = default, self._discover(default)
                if (
                    endpoint is not None
                    and tags is not None
                    and selected not in tags.models
                ):
                    raise RealInstallError(
                        f"Ollaya did not report bootstrapped model: {selected}"
                    )
                if endpoint is not None and tags is not None:
                    return endpoint, selected, self._verify(endpoint, selected)

            if endpoint is None:
                existing = self._prompt.confirm(
                    "Is an existing Ollaya decider available at another URL?"
                )
                if not existing:
                    raise RealInstallError("No local Ollaya decider is available")
                alternate = OllayaEndpoint.from_url(
                    self._prompt.text("Existing Ollaya endpoint")
                )
                if not self._probe(alternate):
                    raise RealInstallError(
                        "The alternate Ollaya endpoint is unavailable"
                    )
                endpoint, tags = alternate, self._discover(alternate)

        assert endpoint is not None
        assert tags is not None
        if tags.models:
            if request.decider_model is not None:
                model = validate_model_identifier(request.decider_model)
                if model not in tags.models:
                    raise RealInstallError(
                        f"Selected Ollaya model is not available: {model}"
                    )
                # A supplied model is an explicit typed request; interactive
                # onboarding still confirms models selected from a menu.
                if request.authorize_model is False:
                    raise RealInstallError("The Harpia default model was not confirmed")
            else:
                model, _ = self._choose_model(tags.models)
                self._confirm_model(request, model)
        else:
            if endpoint.base_url != default.base_url:
                raise RealInstallError(
                    "The alternate Ollaya endpoint has no existing model; "
                    "remote model installation is not supported"
                )
            model, _ = self._choose_model(
                self._recommendations(gpu), recommendations=True
            )
            self._confirm_model(request, model)
            self._authorize_download(request, model)
            self._bootstrap_model(model)
            if self._probe(endpoint):
                tags = self._discover(endpoint)
            if model not in tags.models:
                raise RealInstallError(
                    f"Ollaya did not report bootstrapped model: {model}"
                )
        return endpoint, model, self._verify(endpoint, model)

    @staticmethod
    def _progress(message: str) -> None:
        print(f"Harpia: {message}...", flush=True)

    @staticmethod
    def _continuation_artifacts(
        root: Path, *, staging: bool = False
    ) -> tuple[Path, ...]:
        artifacts = [root / ".venv" / "bin" / "python", root / CONFIG_FILENAME]
        if not staging:
            artifacts.extend((root / "bin" / "harpia", root / "bin" / "harpia-mcp"))
        return tuple(artifacts)

    @staticmethod
    def _read_continuation(
        result: CommandResult, root: Path, *, staging: bool = False
    ) -> tuple[str, ...]:
        """Validate the managed process protocol and its required artifacts."""

        if result.returncode != 0:
            detail = result.stderr.strip() or result.stdout.strip()
            raise RealInstallError(
                f"Managed installation continuation failed: {detail}"
            )
        raw = result.stdout.strip()
        try:
            payload = json.loads(raw)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            raise RealInstallError(
                "Managed installation continuation returned malformed protocol output"
            ) from exc
        if not isinstance(payload, dict) or payload.get("status") != "completed":
            raise RealInstallError(
                "Managed installation continuation did not report status: completed"
            )
        warnings = payload.get("warnings", [])
        if not isinstance(warnings, list) or any(
            not isinstance(item, str) for item in warnings
        ):
            raise RealInstallError(
                "Managed installation continuation returned invalid warnings"
            )
        missing = tuple(
            str(path)
            for path in Installer._continuation_artifacts(root, staging=staging)
            if not path.is_file()
        )
        if missing:
            raise RealInstallError(
                "Managed installation continuation did not create required artifacts: "
                + ", ".join(missing)
            )
        return tuple(warnings)

    @staticmethod
    def _snapshot_harness_files() -> dict[Path, bytes | None]:
        snapshots: dict[Path, bytes | None] = {}
        for adapter in supported_adapters(home=Path.home()).values():
            target = adapter.target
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
        for target, content in snapshots.items():
            if content is None:
                try:
                    target.unlink()
                except FileNotFoundError:
                    pass
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)

    @staticmethod
    def _restore_external_launchers(
        previous: dict[Path, bytes | None], root: Path
    ) -> None:
        from .paths import launcher_content

        expected = {
            external_launcher_path(): launcher_content(
                root / ".venv" / "bin" / "python",
                "harpia.adapters.cli.app",
                "harpia",
            ),
            external_mcp_launcher_path(): launcher_content(
                root / ".venv" / "bin" / "python",
                "harpia.adapters.mcp.server",
                "harpia-mcp",
            ),
        }
        for path, content in previous.items():
            if content is None:
                try:
                    if (
                        path.is_file()
                        and not path.is_symlink()
                        and path.read_bytes() == expected[path]
                    ):
                        path.unlink()
                except OSError:
                    raise
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)

    def install(self, request: InstallRequest) -> InstallResult:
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

        self._progress("Detecting Ollaya")
        detector_present = self._ollaya_detector.detect()
        gpu = self._gpu_detector.detect()
        endpoint, model, _verification = self._onboard(request, gpu, detector_present)
        target = request.compute_target
        if target is None:
            options = ("cpu", "gpu") if gpu.available else ("cpu",)
            target = self._prompt.choose(
                "Decider compute target "
                f"({gpu.description}; no drivers will be installed)",
                options,
            )
        if target not in {"cpu", "gpu"} or (target == "gpu" and not gpu.available):
            raise RealInstallError("The selected decider compute target is unavailable")
        harness = request.harness or self._prompt.choose(
            "Select the harness", ("OpenCode", "Claude Code", "Codex")
        )
        harness = validate_harness(harness)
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
        stage = root.parent / f".{root.name}.staging-{uuid.uuid4().hex}"
        backup = root.parent / f".{root.name}.backup-{uuid.uuid4().hex}"
        old_present = root.exists()
        harness_before = self._snapshot_harness_files()
        warnings: list[str] = []

        def run_continuation(
            continuation_root: Path,
            *,
            staging: bool,
            previous_root: Path | None = None,
        ) -> None:
            state = ContinuationState(
                managed_root=continuation_root,
                endpoint_url=endpoint.base_url,
                model=model,
                harness=harness,
                model_preferences=preferences or (),
                compute_target=target or "cpu",
                authorize_config=True,
            )
            args = [
                str(continuation_root / ".venv" / "bin" / "python"),
                "-m",
                "harpia.install.continuation",
                "--state",
                state.as_json(),
            ]
            if staging:
                args.append("--staging")
            elif previous_root is not None:
                args.extend(("--previous-root", str(previous_root)))
            result = self._runner.run(tuple(args), cwd=repository)
            warnings.extend(
                self._read_continuation(result, continuation_root, staging=staging)
            )

        old_root_moved = False
        swapped = False
        try:
            stage.mkdir()
            self._progress("Creating managed virtual environment")
            self._venv_builder.create(stage / ".venv")
            interpreter = stage / ".venv" / "bin" / "python"
            if not interpreter.is_file():
                raise RealInstallError(
                    f"Managed venv has no interpreter: {interpreter}"
                )
            self._progress("Installing Harpia package")
            install_result = self._runner.run(
                (str(interpreter), "-m", "pip", "install", "."), cwd=repository
            )
            if install_result.returncode != 0:
                detail = install_result.stderr.strip() or install_result.stdout.strip()
                raise RealInstallError(f"Harpia package installation failed: {detail}")
            self._progress("Preparing under the managed interpreter")
            run_continuation(stage, staging=True)

            if old_present:
                root.rename(backup)
                old_root_moved = True
            stage.rename(root)
            swapped = True
            self._progress("Finalizing under the managed interpreter")
            run_continuation(
                root, staging=False, previous_root=root if old_present else None
            )
        except (InstallError, OSError) as exc:
            rollback_error: Exception | None = None
            try:
                # Restore references while both the replacement and the backup
                # remain available. Only after references are safe to point at
                # the old canonical path may the replacement be removed.
                if swapped:
                    self._restore_harness_files(harness_before)
                    self._restore_external_launchers(external_before, root)
                if old_root_moved:
                    if not backup.exists() or backup.is_symlink():
                        raise OSError(
                            f"old managed root backup is unavailable: {backup}"
                        )
                    displaced = root.parent / f".{root.name}.failed-{uuid.uuid4().hex}"
                    if root.exists():
                        root.rename(displaced)
                    try:
                        backup.rename(root)
                    except OSError:
                        if displaced.exists() and not root.exists():
                            displaced.rename(root)
                        raise
                    if displaced.exists():
                        shutil.rmtree(displaced)
                elif swapped and root.exists() and not root.is_symlink():
                    shutil.rmtree(root)
                if stage.exists() and not stage.is_symlink():
                    shutil.rmtree(stage)
            except (OSError, RealInstallError) as restore_exc:
                rollback_error = restore_exc
            if rollback_error is not None:
                raise RealInstallError(
                    f"{exc}; safe lifecycle rollback failed: {rollback_error}; "
                    f"retaining managed root {root}"
                ) from exc
            raise

        # Backup removal is post-commit housekeeping. A failure here must not
        # turn a usable replacement into a rollback attempt.
        if backup.exists():
            try:
                shutil.rmtree(backup)
            except OSError as cleanup_error:
                warnings.append(
                    f"Retained previous managed-root backup after cleanup failure: "
                    f"{backup}: {cleanup_error}"
                )

        path_entries = os.environ.get("PATH", "").split(os.pathsep)
        if str(external_command.parent) not in path_entries:
            warnings.append(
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
            conflicts=tuple(warnings),
            warnings=tuple(warnings),
            registrations=(),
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
            return options[int(answer) - 1]
        except (IndexError, ValueError) as exc:
            raise RealInstallError("Invalid selection") from exc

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
        gpu_detector=NvidiaGpuDetector(runner),
        gateway=UrllibOllayaGateway(),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="install.sh")
    parser.add_argument("--apply", action="store_true", required=True)
    parser.add_argument("--repo-root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        from .flow import managed_installation_path

        result = build_production_installer().install(
            InstallRequest(
                repository_root=args.repo_root,
                managed_root=managed_installation_path(),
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
        print(
            f"MCP registration ({registration.harness}): {registration.status}{detail}",
            file=stream,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
