"""Managed-interpreter provider onboarding session.

The session is intentionally a small process protocol.  Only validated,
non-secret onboarding facts cross its stdout boundary.  A deferred Jev
``SecretCommit`` remains in the managed process until the host sends the
commit or abort command.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import NoReturn, Protocol, TextIO

from .contracts import (
    JEV_ENDPOINT_URL,
    InstallRequest,
    RealInstallError,
)


@dataclass(frozen=True)
class ManagedOnboardingResult:
    """Non-secret provider facts returned by the managed session."""

    provider: str
    endpoint_url: str | None
    model: str | None
    compute_target: str


class _CommitHandle(Protocol):
    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class _DiscardingOutput(io.TextIOBase):
    """Sink for provider progress that must never reach the terminal."""

    def write(self, value: str) -> int:
        return len(value)


def _managed_environment() -> dict[str, str]:
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment.pop("PYTHONHOME", None)
    environment["PYTHONNOUSERSITE"] = "1"
    return environment


def _request_mapping(request: InstallRequest) -> dict[str, object]:
    """Serialize only the request fields needed by onboarding."""

    return {
        "repository_root": str(request.repository_root),
        "managed_root": str(request.managed_root),
        "endpoint_url": request.endpoint_url,
        "decider_model": request.decider_model,
        "authorize_ollaya_install": request.authorize_ollaya_install,
        "authorize_model": request.authorize_model,
        "authorize_model_download": request.authorize_model_download,
        "provider": request.provider,
    }


def _request_from_mapping(value: object) -> InstallRequest:
    if not isinstance(value, dict):
        raise ValueError("Managed onboarding request is invalid")
    allowed = {
        "repository_root",
        "managed_root",
        "endpoint_url",
        "decider_model",
        "authorize_ollaya_install",
        "authorize_model",
        "authorize_model_download",
        "provider",
    }
    if set(value) != allowed:
        raise ValueError("Managed onboarding request is invalid")
    paths = ("repository_root", "managed_root")
    if any(not isinstance(value[name], str) for name in paths):
        raise ValueError("Managed onboarding request is invalid")
    optional_strings = ("endpoint_url", "decider_model", "provider")
    if any(
        value[name] is not None and not isinstance(value[name], str)
        for name in optional_strings
    ):
        raise ValueError("Managed onboarding request is invalid")
    optional_bools = (
        "authorize_ollaya_install",
        "authorize_model",
        "authorize_model_download",
    )
    if any(
        value[name] is not None and not isinstance(value[name], bool)
        for name in optional_bools
    ):
        raise ValueError("Managed onboarding request is invalid")
    return InstallRequest(
        repository_root=Path(value["repository_root"]),
        managed_root=Path(value["managed_root"]),
        endpoint_url=value["endpoint_url"],
        decider_model=value["decider_model"],
        authorize_ollaya_install=value["authorize_ollaya_install"],
        authorize_model=value["authorize_model"],
        authorize_model_download=value["authorize_model_download"],
        provider=value["provider"],
    )


def _tty() -> TextIO:
    try:
        return open("/dev/tty", "r+", encoding="utf-8")
    except OSError as exc:
        raise RealInstallError(
            "Interactive managed onboarding requires a terminal"
        ) from exc


class _ManagedPrompt:
    """Prompt through the controlling terminal, never the protocol pipe."""

    def confirm(self, message: str) -> bool:
        with _tty() as terminal:
            terminal.write(f"{message} [y/N] ")
            terminal.flush()
            return terminal.readline().strip().lower() in {"y", "yes"}

    def choose(self, message: str, options: Sequence[str]) -> str:
        with _tty() as terminal:
            terminal.write(message + "\n")
            for index, option in enumerate(options, start=1):
                terminal.write(f"  {index}. {option}\n")
            terminal.write("Choose an option: ")
            terminal.flush()
            answer = terminal.readline().strip()
        try:
            number = int(answer)
        except ValueError as exc:
            raise RealInstallError("Invalid selection") from exc
        if not 1 <= number <= len(options):
            raise RealInstallError("Invalid selection")
        return options[number - 1]

    def text(self, message: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None else ""
        with _tty() as terminal:
            terminal.write(f"{message}{suffix}: ")
            terminal.flush()
            value = terminal.readline().strip()
        return value or (default or "")


def _managed_onboard(
    request: InstallRequest,
) -> tuple[ManagedOnboardingResult, _CommitHandle | None]:
    from .installer import (
        GpuInfo,
        LocalGpuDetector,
        LocalVenvBuilder,
        SubprocessRunner,
        UrllibOllayaGateway,
        _is_loopback_endpoint,
    )
    from .onboarding import (
        enroll_jev_deferred,
        select_provider,
    )

    prompt = _ManagedPrompt()
    runner = SubprocessRunner()
    provider = select_provider(request.provider, prompt)
    model: str | None
    if provider == "none":
        return ManagedOnboardingResult("none", None, None, "unknown"), None
    if provider == "jev":
        jev_model, commit = enroll_jev_deferred(prompt)
        return (
            ManagedOnboardingResult("jev", JEV_ENDPOINT_URL, jev_model, "remote"),
            commit,
        )

    from .installer import CliOllayaDetector, Installer

    installer = Installer(
        runner=runner,
        venv_builder=LocalVenvBuilder(),
        prompt=prompt,
        ollaya_detector=CliOllayaDetector(runner),
        gpu_detector=LocalGpuDetector(runner),
        gateway=UrllibOllayaGateway(),
        system_name="Linux",
    )
    detector_present = installer._ollaya_detector.detect()
    endpoint, model, _ = installer._onboard(
        replace(request, provider="ollaya"),
        GpuInfo(False, "GPU detection deferred"),
        detector_present,
    )
    if endpoint is None or model is None:
        raise RealInstallError("Ollaya onboarding did not select a model")
    if _is_loopback_endpoint(endpoint):
        try:
            gpu = installer._gpu_detector.detect()
        except Exception:
            gpu = GpuInfo(False, "Local GPU detection failed", detection_failed=True)
        target = "gpu" if gpu.available and not gpu.detection_failed else (
            "unknown" if gpu.detection_failed else "cpu"
        )
    else:
        target = "remote"
    return ManagedOnboardingResult("ollaya", endpoint.base_url, model, target), None


class ManagedOnboardingSession:
    """Parent-side handle for the managed onboarding process."""

    def __init__(self, process: subprocess.Popen[str]) -> None:
        self._process = process
        self._committed = False

    @staticmethod
    def _close_streams(
        process: subprocess.Popen[str], *, stdin: bool, stdout: bool
    ) -> None:
        for name, enabled in (("stdin", stdin), ("stdout", stdout)):
            if not enabled:
                continue
            try:
                stream = getattr(process, name)
                if stream is not None:
                    stream.close()
            except Exception:
                pass

    @staticmethod
    def _terminate_and_reap(process: subprocess.Popen[str]) -> None:
        """Stop a failed child and close/reap it within bounded waits."""

        ManagedOnboardingSession._close_streams(
            process, stdin=True, stdout=False
        )
        try:
            if process.poll() is None:
                process.terminate()
        except Exception:
            pass
        needs_fallback = False
        try:
            process.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            needs_fallback = True
        except Exception:
            needs_fallback = True
        if needs_fallback:
            try:
                process.kill()
            except Exception:
                pass
            try:
                process.wait(timeout=1.0)
            except Exception:
                pass
        ManagedOnboardingSession._close_streams(
            process, stdin=False, stdout=True
        )

    @classmethod
    def _startup_failure(
        cls,
        process: subprocess.Popen[str],
        message: str,
        *,
        diagnostic: str | None = None,
    ) -> NoReturn:
        _emit_failure_diagnostic(RealInstallError(diagnostic or message))
        cls._terminate_and_reap(process)
        raise RealInstallError(message)

    @classmethod
    def start(
        cls, interpreter: Path, request: InstallRequest, *, cwd: Path
    ) -> tuple[ManagedOnboardingSession, ManagedOnboardingResult]:
        process = subprocess.Popen(
            [
                str(interpreter),
                "-m",
                "harpia.install.managed_session",
                "--request",
                json.dumps(
                    _request_mapping(request), separators=(",", ":"), sort_keys=True
                ),
            ],
            cwd=cwd,
            env=_managed_environment(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        assert process.stdout is not None
        line = process.stdout.readline()
        if not line:
            cls._startup_failure(process, "Managed onboarding returned no result")
        try:
            payload = json.loads(line)
        except (TypeError, ValueError, json.JSONDecodeError):
            cls._startup_failure(
                process, "Managed onboarding returned malformed output"
            )
        if not isinstance(payload, dict) or payload.get("status") != "ready":
            cls._startup_failure(
                process,
                "Managed onboarding failed",
                diagnostic="Managed onboarding provider failure",
            )
        result = payload.get("result")
        if not isinstance(result, dict):
            cls._startup_failure(
                process, "Managed onboarding returned malformed output"
            )
        try:
            managed_result = ManagedOnboardingResult(
                provider=result["provider"],
                endpoint_url=result["endpoint_url"],
                model=result["model"],
                compute_target=result["compute_target"],
            )
        except (KeyError, TypeError):
            cls._startup_failure(
                process, "Managed onboarding returned malformed output"
            )
        if managed_result.provider not in {"ollaya", "jev", "none"}:
            cls._startup_failure(
                process, "Managed onboarding returned invalid provider"
            )
        return cls(process), managed_result

    def _send(self, command: str) -> None:
        if self._process.stdin is None:
            self._terminate_and_reap(self._process)
            raise RealInstallError("Managed onboarding control channel unavailable")
        try:
            self._process.stdin.write(command + "\n")
            self._process.stdin.flush()
            code = self._process.wait(timeout=1.0)
        except Exception as exc:
            self._terminate_and_reap(self._process)
            raise RealInstallError(
                "Managed onboarding control channel failed"
            ) from exc
        if code != 0:
            self._terminate_and_reap(self._process)
            raise RealInstallError("Managed onboarding session failed")
        self._close_streams(self._process, stdin=True, stdout=True)

    def commit(self) -> None:
        if not self._committed:
            self._send("commit")
            self._committed = True

    def rollback(self) -> None:
        if self._process.poll() is None:
            self._send("abort")
        else:
            self._close_streams(self._process, stdin=True, stdout=True)

    def close(self) -> None:
        if self._process.poll() is None:
            self.rollback()
        else:
            self._close_streams(self._process, stdin=True, stdout=True)


def _failure_diagnostic(error: BaseException, *, commit: bool = False) -> str:
    """Map onboarding failures to fixed, actionable terminal guidance."""

    if commit:
        return (
            "Managed onboarding could not commit its validated credential state. "
            "Rerun the installer to retry."
        )
    detail = str(error).casefold()
    if "authentication" in detail or "credential" in detail:
        return (
            "Managed onboarding authentication failed. Verify the provider "
            "credential and try again."
        )
    if "authorization" in detail or "authorized" in detail:
        return (
            "Managed onboarding was not authorized to complete the requested "
            "provider setup. Rerun and authorize it."
        )
    if "provider" in detail or "model" in detail or "ollaya" in detail:
        return (
            "Managed onboarding could not reach or validate the selected "
            "provider. Check provider availability and try again."
        )
    if "selection" in detail or "input" in detail or "invalid" in detail:
        return (
            "Managed onboarding received an invalid selection. Rerun the "
            "installer and choose a supported option."
        )
    return (
        "Managed onboarding failed. Rerun the installer and check provider setup."
    )


def _emit_failure_diagnostic(error: BaseException, *, commit: bool = False) -> None:
    print(
        f"Harpia: {_failure_diagnostic(error, commit=commit)}",
        file=sys.stderr,
        flush=True,
    )


def _main(request: InstallRequest) -> int:
    from contextlib import redirect_stdout

    try:
        # Provider progress is untrusted and may contain credentials or
        # terminal controls. Only fixed diagnostics below reach stderr.
        with redirect_stdout(_DiscardingOutput()):
            result, commit = _managed_onboard(request)
        print(
            json.dumps(
                {
                    "status": "ready",
                    "result": {
                        "provider": result.provider,
                        "endpoint_url": result.endpoint_url,
                        "model": result.model,
                        "compute_target": result.compute_target,
                    },
                },
                separators=(",", ":"),
            ),
            flush=True,
        )
        command = sys.stdin.readline().strip()
        if command == "commit":
            if commit is not None:
                try:
                    commit.commit()
                except Exception:
                    try:
                        commit.rollback()
                    except Exception:
                        pass
                    _emit_failure_diagnostic(
                        RealInstallError("managed credential commit failed"),
                        commit=True,
                    )
                    return 1
            return 0
        if command == "abort":
            return 0
        _emit_failure_diagnostic(RealInstallError("invalid control request"))
        return 1
    except Exception as exc:
        # Never serialize exception text: provider adapters may include
        # untrusted or credential-adjacent diagnostics.
        _emit_failure_diagnostic(exc)
        print(json.dumps({"status": "error"}), flush=True)
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harpia.install.managed_session")
    parser.add_argument("--request", required=True)
    args = parser.parse_args(argv)
    try:
        request = _request_from_mapping(json.loads(args.request))
    except (TypeError, ValueError, json.JSONDecodeError):
        _emit_failure_diagnostic(ValueError("invalid managed onboarding request"))
        print(json.dumps({"status": "error"}), flush=True)
        return 1
    return _main(request)


if __name__ == "__main__":
    raise SystemExit(main())
