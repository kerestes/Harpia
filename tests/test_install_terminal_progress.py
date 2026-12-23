from __future__ import annotations

import io
import os
import threading
from pathlib import Path

import pytest

from harpia.install import updater
from harpia.install.terminal_progress import TerminalProgress


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_update_shows_banner_before_failure(monkeypatch, tmp_path: Path) -> None:
    output = Terminal()
    monkeypatch.setattr("sys.stdout", output)

    class FailedUpdater:
        def update_stable(self, managed_root: Path) -> None:
            raise updater.UpdateError("fixture failure")

    monkeypatch.setattr(updater, "build_production_updater", lambda: FailedUpdater())
    assert updater.main(managed_root=tmp_path) == 1
    assert "██╗  ██╗" in output.getvalue()


def test_narrow_terminal_and_interrupted_activity(monkeypatch) -> None:
    output = Terminal()
    monkeypatch.setattr(os, "get_terminal_size", lambda fd: os.terminal_size((30, 24)))
    monkeypatch.setattr(output, "fileno", lambda: 1)
    before = set(threading.enumerate())
    with pytest.raises(KeyboardInterrupt):
        with TerminalProgress(output) as progress:
            progress.stage("Building wheel")
            raise KeyboardInterrupt
    assert "────── HARPIA ──────" in output.getvalue()
    assert "Building wheel" in output.getvalue()
    assert "██╗" not in output.getvalue()
    assert set(threading.enumerate()) <= before


def test_strict_ascii_activity_and_diagnostic_do_not_raise() -> None:
    class AsciiTerminal(io.TextIOWrapper):
        def isatty(self) -> bool:
            return True

        def fileno(self) -> int:
            return 1

    raw = io.BytesIO()
    output = AsciiTerminal(raw, encoding="ascii", errors="strict", write_through=True)
    with TerminalProgress(output) as progress:
        progress.stage("Café — ünïcode stage")
        progress.diagnostic("incompatible harness: café — ünïcode")
    assert b"HARPIA" in raw.getvalue()
    assert b"?" in raw.getvalue() or b"Caf" in raw.getvalue()
    assert b"incompatible harness" in raw.getvalue()


def test_non_terminal_ignores_force_color(monkeypatch) -> None:
    output = io.StringIO()
    monkeypatch.setenv("FORCE_COLOR", "1")
    with TerminalProgress(output) as progress:
        progress.stage("Building wheel")
    assert output.getvalue() == ""


def test_activity_advances_and_stops() -> None:
    class ObservedTerminal(Terminal):
        def __init__(self) -> None:
            super().__init__()
            self.advanced = threading.Event()

        def write(self, text: str) -> int:
            result = super().write(text)
            if "/ Building wheel" in text:
                self.advanced.set()
            return result

    output = ObservedTerminal()
    with TerminalProgress(output) as progress:
        progress.stage("Building wheel")
        assert output.advanced.wait(8), "activity did not advance"
        worker = progress._thread
    text = output.getvalue()
    assert "| Building wheel" in text
    assert "/ Building wheel" in text
    assert worker is not None and not worker.is_alive()
    assert output.getvalue() == text

def _ascii_stream(raw: io.BytesIO, *, tty: bool = False) -> io.TextIOWrapper:
    class AsciiTerminal(io.TextIOWrapper):
        def isatty(self) -> bool:
            return tty

        def fileno(self) -> int:
            return 1

    return AsciiTerminal(raw, encoding="ascii", errors="strict", write_through=True)


def test_shared_safe_print_replaces_non_ascii_and_preserves_capable_stream(
    monkeypatch,
) -> None:
    import sys

    from harpia.install.terminal_progress import safe_print, write_safe_text

    raw = io.BytesIO()
    stream = _ascii_stream(raw)
    safe_print("café — ünïcode", file=stream)
    assert b"caf?" in raw.getvalue()
    capable = io.StringIO()
    write_safe_text(capable, "café — ünïcode\n")
    assert capable.getvalue() == "café — ünïcode\n"
    monkeypatch.setattr(sys, "stdout", _ascii_stream(io.BytesIO()))
    safe_print("default stream café")


def test_shared_safe_write_omits_only_on_second_failure() -> None:
    from harpia.install.terminal_progress import write_safe_text

    class AlwaysStrict:
        def write(self, text: str) -> int:
            raise UnicodeEncodeError("ascii", text, 0, 1, "strict")

        def flush(self) -> None:
            pass

    write_safe_text(AlwaysStrict(), "café")  # type: ignore[arg-type]


def test_non_tty_progress_and_pull_output_are_safe(monkeypatch) -> None:
    import sys

    from harpia.install import installer

    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(raw))
    installer._print_progress("café — ünïcode")
    Installer_pull_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(Installer_pull_raw, tty=True))
    installer.Installer._render_pull_output("pulling café — ünïcode\n")
    assert b"caf?" in raw.getvalue()
    assert b"pulling caf?" in Installer_pull_raw.getvalue()


def test_console_prompts_are_safe_on_strict_streams(monkeypatch) -> None:
    import sys

    from harpia.install.installer import ConsolePrompt

    err_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stderr", _ascii_stream(err_raw))
    monkeypatch.setattr(sys, "stdin", io.StringIO("y\n"))
    assert ConsolePrompt().confirm("café — confirm?") is True
    assert b"caf?" in err_raw.getvalue()

    out_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(out_raw))
    monkeypatch.setattr(sys, "stdin", io.StringIO("2\n"))
    assert ConsolePrompt().choose(
        "café — choose", ("café-one", "café-two")
    ) == "café-two"
    assert b"caf?" in out_raw.getvalue()
    assert b"Choose an option" in out_raw.getvalue()

    out_raw2 = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(out_raw2))
    monkeypatch.setattr(sys, "stdin", io.StringIO("café-value\n"))
    assert ConsolePrompt().text("café — enter") == "café-value"
    assert b"caf?" in out_raw2.getvalue()


def test_installer_main_reports_warning_and_failure_safely(
    monkeypatch, tmp_path
) -> None:
    import sys
    from types import SimpleNamespace

    from harpia.config import paths
    from harpia.install import installer as installer_module

    class FakeInstaller:
        def install(self, request):
            return SimpleNamespace(
                managed_root=tmp_path / "café-managed",
                managed_command=tmp_path / "harpia",
                external_command=tmp_path / "harpia",
                managed_mcp_command=tmp_path / "harpia-mcp",
                external_mcp_command=tmp_path / "harpia-mcp",
                conflicts=("café-conflict",),
                warnings=("café-warning",),
                registrations=(),
            )

    out_raw = io.BytesIO()
    err_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(out_raw))
    monkeypatch.setattr(sys, "stderr", _ascii_stream(err_raw))
    monkeypatch.setattr(
        paths, "managed_installation_path", lambda: tmp_path / "café-managed"
    )
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: FakeInstaller()
    )
    assert installer_module.main(["--apply", "--repo-root", str(tmp_path)]) == 0
    assert b"caf?-warning" in out_raw.getvalue()
    assert b"caf?-conflict" in err_raw.getvalue()

    class FailingInstaller:
        def install(self, request):
            raise installer_module.InstallError("café-failure")

    err_raw2 = io.BytesIO()
    monkeypatch.setattr(sys, "stderr", _ascii_stream(err_raw2))
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(
        installer_module, "build_production_installer", lambda: FailingInstaller()
    )
    assert installer_module.main(["--apply", "--repo-root", str(tmp_path)]) == 1
    assert b"caf?-failure" in err_raw2.getvalue()


def test_updater_main_reports_warning_and_failure_safely(
    monkeypatch, tmp_path
) -> None:
    import sys
    from types import SimpleNamespace

    from harpia.install import updater as updater_module

    class FakeUpdater:
        def update(self, **kwargs):
            return SimpleNamespace(
                virtual_environment=tmp_path / "café-venv",
                warnings=("café-warning",),
                release_tag=None,
            )

    out_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(out_raw))
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    monkeypatch.setattr(
        updater_module, "build_production_updater", lambda: FakeUpdater()
    )
    assert updater_module.main(tmp_path, tmp_path) == 0
    assert b"caf?-warning" in out_raw.getvalue()

    class FailingUpdater:
        def update(self, **kwargs):
            raise updater_module.UpdateError("café-failure")

    err_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stderr", _ascii_stream(err_raw))
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(
        updater_module, "build_production_updater", lambda: FailingUpdater()
    )
    assert updater_module.main(tmp_path, tmp_path) == 1
    assert b"caf?-failure" in err_raw.getvalue()


def test_verify_managed_runtime_and_continuation_protocol_are_safe(
    monkeypatch, tmp_path
) -> None:
    import sys

    from harpia.install import continuation as continuation_module
    from harpia.install.continuation_state import ContinuationState

    err_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stderr", _ascii_stream(err_raw))
    from types import SimpleNamespace as _NS
    class _QuietLogger:
        def error(self, *args, **kwargs): pass
        def info(self, *args, **kwargs): pass
    monkeypatch.setattr(
        continuation_module, "logging",
        _NS(getLogger=lambda *args, **kwargs: _QuietLogger()),
    )
    with pytest.raises(RuntimeError):
        continuation_module.verify_managed_runtime(tmp_path / "café-managed")
    assert b"Harpia:" in err_raw.getvalue()
    assert b"caf?" in err_raw.getvalue()

    root = tmp_path / "managed"
    for artifact in (
        root / ".venv" / "bin" / "python",
        root / "config.yml",
        root / "bin" / "harpia",
        root / "bin" / "harpia-mcp",
    ):
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text("ok")
    state = ContinuationState(
        root, "http://127.0.0.1:11435", "model:one",
        ("OpenCode",), ("OpenCode",), (), "cpu", True
    )
    monkeypatch.setattr(
        continuation_module, "finalize_installation",
        lambda *args, **kwargs: (("café-warning",), ()),
    )
    out_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(out_raw))
    assert continuation_module.main(["--state", state.as_json()]) == 0
    assert b"caf\\u00e9-warning" in out_raw.getvalue()


def test_onboarding_endpoint_managed_prompt_and_staging_writes_are_safe(
    monkeypatch, tmp_path
) -> None:
    import sys

    from harpia.install import managed_session
    from harpia.install import onboarding as onboarding_module
    from harpia.install import staging as staging_module
    from harpia.install.contracts import CommandResult

    class FakeCollaborators:
        def __init__(self) -> None:
            self.choices = iter(["Use local Ollaya", "Set up local Ollaya"])

        def choose(self, message, options):
            return next(self.choices)

        def probe(self, endpoint):
            return False

        def discover(self, endpoint):
            return None

    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(raw))
    _, _, setup = onboarding_module._choose_existing_endpoint(
        FakeCollaborators(), local_available=True, recheck_local_on_selection=True
    )
    assert setup is True
    assert b"Ollaya endpoint is unavailable" in raw.getvalue()

    prompt_raw = io.BytesIO()
    prompt = managed_session._ManagedPrompt(
        input_stream=io.BytesIO(b"y\n"), output_stream=_ascii_stream(prompt_raw)
    )
    assert prompt.confirm("café — continue?") is True
    assert b"caf?" in prompt_raw.getvalue()

    staging_raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", _ascii_stream(staging_raw))

    class Runner:
        def run(self, args, **kwargs):
            return CommandResult(
                0, stdout="PACKAGE_PRESENT_IN_VENV:/café/harpia/__init__.py"
            )

    staging_module._print_managed_package_check(
        Runner(), tmp_path / "python", checkpoint="café-check", cwd=tmp_path
    )
    assert b"caf?" in staging_raw.getvalue()
    monkeypatch.setattr(
        staging_module, "_check_managed_package_origin",
        lambda *args, **kwargs: staging_module.PackageOriginCheck(
            tmp_path / "harpia", tmp_path
        ),
    )
    staging_module._require_managed_package_origin(
        Runner(), tmp_path / "python", checkpoint="café-final", cwd=tmp_path
    )
    assert b"caf?-final" in staging_raw.getvalue()
