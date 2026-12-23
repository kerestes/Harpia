"""Managed-interpreter provider onboarding session.

Prompts use the inherited terminal stdin and stderr.  Stdout carries only
protocol JSON, and commit/abort travel over a dedicated control pipe.  A
deferred Jev ``SecretCommit`` remains in the managed process until the host
sends the commit or abort command over that pipe.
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
from typing import Any, BinaryIO, NoReturn, Protocol, TextIO

from .contracts import (
    JEV_ENDPOINT_URL,
    InstallError,
    InstallRequest,
    ModelNotFoundError,
    OllayaEndpoint,
    OllayaResponseError,
    RealInstallError,
)
from .terminal_progress import safe_print, write_safe_text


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


class _PromptLike(Protocol):
    def confirm(self, message: str) -> bool: ...

    def choose(self, message: str, options: Sequence[str]) -> str: ...

    def text(self, message: str, default: str | None = None) -> str: ...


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


_TERMINAL_MESSAGE = "Interactive managed onboarding requires a terminal"


def _default_prompt_input() -> tuple[BinaryIO | TextIO, bool]:
    """Return an unbuffered duplicate of inherited stdin when available.

    Reading one byte at a time from a duplicated fd avoids buffered
    prefetch, so input typed ahead for later parent prompts stays in the
    kernel instead of being discarded with this process.
    """

    try:
        descriptor = sys.stdin.fileno()
    except Exception:
        return sys.stdin, False
    try:
        duplicated = os.dup(descriptor)
    except OSError:
        return sys.stdin, False
    return os.fdopen(duplicated, "rb", buffering=0), True


class _ManagedPrompt:
    """Prompt through inherited stdin/stderr, never the protocol pipe.

    The output stream is captured at construction time.  The caller can
    therefore redirect Python stdout/stderr to a discarding sink during
    onboarding while prompt text still reaches the inherited terminal
    stderr.
    """

    def __init__(
        self,
        input_stream: BinaryIO | TextIO | None = None,
        output_stream: TextIO | None = None,
    ) -> None:
        self._input: BinaryIO | TextIO
        if input_stream is None:
            self._input, self._owns_input = _default_prompt_input()
        else:
            self._input = input_stream
            self._owns_input = False
        self._output = output_stream if output_stream is not None else sys.stderr

    def close(self) -> None:
        if not self._owns_input:
            return
        self._owns_input = False
        try:
            self._input.close()
        except Exception:
            pass

    def _write(self, value: str) -> None:
        try:
            if not write_safe_text(self._output, value):
                raise RealInstallError(_TERMINAL_MESSAGE)
        except (OSError, ValueError) as exc:
            raise RealInstallError(_TERMINAL_MESSAGE) from exc

    def _readline(self) -> str:
        raw = bytearray()
        text: list[str] = []
        saw_bytes = False
        while True:
            try:
                chunk: Any = self._input.read(1)
            except (OSError, ValueError) as exc:
                raise RealInstallError(_TERMINAL_MESSAGE) from exc
            if not chunk:
                if raw or text:
                    break
                raise RealInstallError(_TERMINAL_MESSAGE)
            if isinstance(chunk, (bytes, bytearray)):
                saw_bytes = True
                if chunk == b"\n":
                    break
                raw.extend(chunk)
            else:
                if chunk == "\n":
                    break
                text.append(str(chunk))
        if saw_bytes:
            return raw.decode("utf-8", errors="replace")
        return "".join(text)

    def confirm(self, message: str) -> bool:
        self._write(f"{message} [y/N] ")
        return self._readline().strip().lower() in {"y", "yes"}

    def choose(self, message: str, options: Sequence[str]) -> str:
        self._write(message + "\n")
        for index, option in enumerate(options, start=1):
            self._write(f"  {index}. {option}\n")
        self._write("Choose an option: ")
        answer = self._readline().strip()
        try:
            number = int(answer)
        except ValueError as exc:
            raise RealInstallError("Invalid selection") from exc
        if not 1 <= number <= len(options):
            raise RealInstallError("Invalid selection")
        return options[number - 1]

    def text(self, message: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None else ""
        self._write(f"{message}{suffix}: ")
        value = self._readline().strip()
        return value or (default or "")


def _managed_onboard(
    request: InstallRequest,
    prompt: _PromptLike | None = None,
) -> tuple[ManagedOnboardingResult, _CommitHandle | None]:
    # Provider selection is deliberately the first onboarding operation.  Do not
    # import provider collaborators until the selected branch needs them: the
    # managed runtime must support the provider-neutral ``none`` path even when
    # an optional provider dependency is unavailable.
    from .onboarding import select_provider

    selected_prompt = prompt if prompt is not None else _ManagedPrompt()
    provider = select_provider(request.provider, selected_prompt)
    if provider == "none":
        return ManagedOnboardingResult("none", None, None, "unknown"), None
    if provider == "jev":
        from .onboarding import enroll_jev_deferred

        jev_model, commit = enroll_jev_deferred(selected_prompt)
        return (
            ManagedOnboardingResult("jev", JEV_ENDPOINT_URL, jev_model, "remote"),
            commit,
        )

    # Ollaya-only collaborators are imported after explicit selection.  In
    # particular, this keeps their dependency/import failures from hiding the
    # provider prompt or affecting the no-decider branch.
    from .installer import (
        CliOllayaDetector,
        GpuInfo,
        Installer,
        LocalGpuDetector,
        LocalVenvBuilder,
        SubprocessRunner,
        UrllibOllayaGateway,
        _is_loopback_endpoint,
    )

    runner = SubprocessRunner()
    installer = Installer(
        runner=runner,
        venv_builder=LocalVenvBuilder(),
        prompt=selected_prompt,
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

    def __init__(
        self,
        process: subprocess.Popen[str],
        control_write_fd: int | None = None,
    ) -> None:
        self._process = process
        self._control_write_fd = control_write_fd
        self._committed = False

    @staticmethod
    def _close_fd(descriptor: int | None) -> None:
        if descriptor is None:
            return
        try:
            os.close(descriptor)
        except OSError:
            pass

    def _close_control(self) -> None:
        descriptor = self._control_write_fd
        self._control_write_fd = None
        self._close_fd(descriptor)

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
        category: str = "startup",
        control_write_fd: int | None = None,
    ) -> NoReturn:
        _emit_failure_diagnostic(category=category)
        cls._terminate_and_reap(process)
        cls._close_fd(control_write_fd)
        raise RealInstallError(message)

    @classmethod
    def start(
        cls, interpreter: Path, request: InstallRequest, *, cwd: Path
    ) -> tuple[ManagedOnboardingSession, ManagedOnboardingResult]:
        # Validate (and canonicalize) any supplied endpoint in the parent
        # before it can enter child argv or be observed in /proc/<pid>/cmdline.
        # OllayaEndpoint.from_url rejects credential-bearing URLs. Its
        # InstallError propagates before any pipe or child process exists.
        if request.endpoint_url is not None:
            endpoint = OllayaEndpoint.from_url(request.endpoint_url)
            request = replace(request, endpoint_url=endpoint.base_url)
        control_read_fd, control_write_fd = os.pipe()
        try:
            process = subprocess.Popen(
                [
                    str(interpreter),
                    "-m",
                    "harpia.install.managed_session",
                    "--request",
                    json.dumps(
                        _request_mapping(request), separators=(",", ":"), sort_keys=True
                    ),
                    "--control-fd",
                    str(control_read_fd),
                ],
                cwd=cwd,
                env=_managed_environment(),
                stdin=None,
                stdout=subprocess.PIPE,
                stderr=None,
                text=True,
                pass_fds=(control_read_fd,),
            )
        except Exception:
            cls._close_fd(control_read_fd)
            cls._close_fd(control_write_fd)
            raise
        # The child owns its inherited copy of the read end now.
        cls._close_fd(control_read_fd)
        assert process.stdout is not None
        line = process.stdout.readline()
        if not line:
            cls._startup_failure(
                process,
                "Managed onboarding returned no result",
                control_write_fd=control_write_fd,
            )
        try:
            payload = json.loads(line)
        except (TypeError, ValueError, json.JSONDecodeError):
            cls._startup_failure(
                process,
                "Managed onboarding returned malformed output",
                category="protocol",
                control_write_fd=control_write_fd,
            )
        if not isinstance(payload, dict) or payload.get("status") != "ready":
            raw_category: object = (
                payload.get("category") if isinstance(payload, dict) else None
            )
            category = (
                raw_category
                if isinstance(raw_category, str)
                and _is_failure_category(raw_category)
                else "startup"
            )
            cls._startup_failure(
                process,
                "Managed onboarding failed",
                category=category,
                control_write_fd=control_write_fd,
            )
        result = payload.get("result")
        if not isinstance(result, dict):
            cls._startup_failure(
                process,
                "Managed onboarding returned malformed output",
                category="protocol",
                control_write_fd=control_write_fd,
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
                process,
                "Managed onboarding returned malformed output",
                category="protocol",
                control_write_fd=control_write_fd,
            )
        if managed_result.provider not in {"ollaya", "jev", "none"}:
            cls._startup_failure(
                process,
                "Managed onboarding returned invalid provider",
                category="protocol",
                control_write_fd=control_write_fd,
            )
        return cls(process, control_write_fd=control_write_fd), managed_result

    @staticmethod
    def _emit_send_failure(*, commit: bool) -> None:
        if commit:
            _emit_failure_diagnostic(commit=True)
        else:
            _emit_failure_diagnostic(category="control")

    def _send(self, command: str) -> None:
        is_commit = command == "commit"
        if self._control_write_fd is None:
            self._terminate_and_reap(self._process)
            self._emit_send_failure(commit=is_commit)
            raise RealInstallError("Managed onboarding control channel unavailable")
        try:
            pending: bytes | memoryview = f"{command}\n".encode()
            while pending:
                written = os.write(self._control_write_fd, pending)
                if written <= 0:
                    raise OSError("Managed onboarding control pipe closed")
                pending = pending[written:]
            code = self._process.wait(timeout=1.0)
        except Exception as exc:
            self._terminate_and_reap(self._process)
            self._close_control()
            self._emit_send_failure(commit=is_commit)
            raise RealInstallError(
                "Managed onboarding control channel failed"
            ) from exc
        if code != 0:
            self._terminate_and_reap(self._process)
            self._close_control()
            self._emit_send_failure(commit=is_commit)
            if is_commit:
                raise RealInstallError("Managed onboarding commit failed")
            raise RealInstallError("Managed onboarding session failed")
        self._close_control()
        self._close_streams(self._process, stdin=True, stdout=True)

    def commit(self) -> None:
        if not self._committed:
            self._send("commit")
            self._committed = True

    def rollback(self) -> None:
        if self._process.poll() is None:
            self._send("abort")
        else:
            self._close_control()
            self._close_streams(self._process, stdin=True, stdout=True)

    def close(self) -> None:
        if self._process.poll() is None:
            self.rollback()
        else:
            self._close_control()
            self._close_streams(self._process, stdin=True, stdout=True)


_MANAGED_FAILURE_DIAGNOSTICS: dict[str, str] = {
    "startup": (
        "Managed onboarding could not start. Rerun the installer and try again."
    ),
    "protocol": (
        "Managed onboarding returned an invalid response. Rerun the installer "
        "to retry."
    ),
    "terminal": (
        "Managed onboarding requires an interactive terminal. Rerun the "
        "installer in a terminal and try again."
    ),
    "dependency": (
        "Managed onboarding dependencies are unavailable. Reinstall Harpia and "
        "rerun the installer."
    ),
    "selection": (
        "Managed onboarding received an invalid provider selection. Rerun the "
        "installer and choose a supported option."
    ),
    "authentication": (
        "Managed onboarding authentication failed. Verify the provider "
        "credential and try again."
    ),
    "authorization": (
        "Managed onboarding was not authorized to complete the requested setup. "
        "Rerun and authorize it."
    ),
    "provider": (
        "Managed onboarding could not reach or validate the selected provider. "
        "Check provider availability and try again."
    ),
    "control": (
        "Managed onboarding control failed. Rerun the installer to retry."
    ),
    "commit": (
        "Managed onboarding could not commit its validated credential state. "
        "Rerun the installer to retry."
    ),
    "unknown": "Managed onboarding failed. Rerun the installer and try again.",
}


def _is_failure_category(value: object) -> bool:
    return isinstance(value, str) and value in _MANAGED_FAILURE_DIAGNOSTICS


def _failure_category(error: BaseException) -> str:
    """Classify a known failure without forwarding its exception text."""

    if isinstance(error, ImportError):
        return "dependency"
    # Only protocol-boundary JSON decoding is a protocol failure. Domain
    # validation and provider-response errors carry their own categories
    # below and must not be swallowed by the broad ValueError hierarchy
    # (InstallError and its provider subclasses inherit from ValueError).
    if isinstance(error, json.JSONDecodeError):
        return "protocol"
    if isinstance(error, EOFError):
        return "terminal"
    if isinstance(error, (OllayaResponseError, ModelNotFoundError)):
        return "provider"
    detail = str(error).casefold()
    if "terminal" in detail:
        return "terminal"
    if isinstance(error, InstallError) and not isinstance(error, RealInstallError):
        return "selection"
    if "authentication" in detail or "credential" in detail:
        return "authentication"
    if "authorization" in detail or "authorized" in detail:
        return "authorization"
    if (
        "selection" in detail
        or "invalid provider" in detail
        or ("unsupported" in detail and "provider" in detail)
    ):
        return "selection"
    if "dependency" in detail or "dependencies" in detail:
        return "dependency"
    if "storage" in detail or "input is unavailable" in detail:
        return "authentication"
    if "provider" in detail or "model" in detail or "ollaya" in detail:
        return "provider"
    return "unknown"


def _failure_diagnostic(
    error: BaseException | None = None,
    *,
    category: str | None = None,
    commit: bool = False,
) -> str:
    """Return only a fixed diagnostic for a managed-session failure."""

    if commit:
        category = "commit"
    elif not _is_failure_category(category):
        category = _failure_category(error) if error is not None else "unknown"
    assert category is not None
    return _MANAGED_FAILURE_DIAGNOSTICS[category]


def _emit_failure_diagnostic(
    error: BaseException | None = None,
    *,
    category: str | None = None,
    commit: bool = False,
) -> None:
    safe_print(
        f"Harpia: {_failure_diagnostic(error, category=category, commit=commit)}",
        file=sys.stderr,
        flush=True,
    )


def _read_control_command(control_fd: int) -> str:
    """Read the single commit/abort command from the dedicated pipe."""

    with os.fdopen(control_fd, "r", encoding="utf-8") as stream:
        return stream.readline().strip()


def _main(request: InstallRequest, control_fd: int | None = None) -> int:
    from contextlib import redirect_stderr, redirect_stdout

    # Capture the inherited terminal stderr for prompts before Python
    # stdout/stderr are redirected to the discarding sink below. Provider
    # progress therefore stays suppressed while prompts remain visible,
    # and stdout (restored after onboarding) carries protocol JSON only.
    prompt = _ManagedPrompt(output_stream=sys.stderr)
    try:
        try:
            with (
                redirect_stdout(_DiscardingOutput()),
                redirect_stderr(_DiscardingOutput()),
            ):
                result, commit = _managed_onboard(request, prompt)
        finally:
            prompt.close()
        safe_print(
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
        if control_fd is None:
            _emit_failure_diagnostic(category="control")
            return 1
        try:
            command = _read_control_command(control_fd)
        except (OSError, ValueError):
            _emit_failure_diagnostic(category="control")
            return 1
        if command == "commit":
            if commit is not None:
                try:
                    commit.commit()
                except Exception:
                    try:
                        commit.rollback()
                    except Exception:
                        pass
                    # The parent surfaces the fixed commit diagnostic when
                    # it observes this nonzero exit over the control pipe.
                    return 1
            return 0
        if command == "abort":
            return 0
        _emit_failure_diagnostic(category="control")
        return 1
    except Exception as exc:
        # Never serialize exception text: provider adapters may include
        # untrusted or credential-adjacent diagnostics.
        category = _failure_category(exc)
        _emit_failure_diagnostic(category=category)
        safe_print(json.dumps({"status": "error", "category": category}), flush=True)
        return 1
    finally:
        prompt.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harpia.install.managed_session")
    parser.add_argument("--request", required=True)
    parser.add_argument("--control-fd", required=True, type=int)
    args = parser.parse_args(argv)
    try:
        request = _request_from_mapping(json.loads(args.request))
    except (TypeError, ValueError, json.JSONDecodeError):
        _emit_failure_diagnostic(category="protocol")
        safe_print(json.dumps({"status": "error", "category": "protocol"}), flush=True)
        return 1
    return _main(request, control_fd=args.control_fd)


if __name__ == "__main__":
    raise SystemExit(main())
