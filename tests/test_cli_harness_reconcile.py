import sys
from io import StringIO
from pathlib import Path

import pytest
from typer.testing import CliRunner

from harpia.adapters.cli.app import app


def test_help_documents_consent_and_exit_codes() -> None:
    result = CliRunner().invoke(app, ["harness", "reconcile", "--help"])
    assert result.exit_code == 0
    assert "consent" in result.output.lower()
    assert "130" in result.output


def test_no_terminal_never_registers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    root = home / ".config" / "harpia"
    root.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "codex").write_text("#!/bin/sh\nexit 0\n")
    (bindir / "codex").chmod(0o755)
    monkeypatch.setenv("PATH", str(bindir))
    (root / "config.yml").write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 120\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: []\n  compatible: []\n  registered: []\n"
        "  model_preferences: []\n"
    )
    result = CliRunner().invoke(app, ["harness", "reconcile"], input="y\n")
    assert result.exit_code == 1
    assert "terminal" in result.output.lower()
    assert not (home / ".codex" / "config.toml").exists()


@pytest.mark.parametrize("answer,registered", [("\n", False), ("yes\n", True)])
def test_terminal_consent_is_individual_and_default_no(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: str,
    registered: bool,
) -> None:
    from harpia.adapters.cli.commands.harness import TerminalHarnessInteraction
    from harpia.config.global_config import load_global_config
    from harpia.install.paths import launcher_content

    home = tmp_path / "home"
    root = home / ".config" / "harpia"
    root.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "codex").write_text("#!/bin/sh\nexit 0\n")
    (bindir / "codex").chmod(0o755)
    monkeypatch.setenv("PATH", str(bindir))
    (root / "config.yml").write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 120\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: []\n  compatible: []\n  registered: []\n"
        "  model_preferences: []\n"
    )
    interpreter = root / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("#!/bin/sh\nexit 0\n")
    interpreter.chmod(0o755)
    launcher = root / "bin" / "harpia-mcp"
    launcher.parent.mkdir()
    launcher.write_bytes(
        launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")
    )
    launcher.chmod(0o755)
    confirm = TerminalHarnessInteraction.confirm

    def pretend_terminal(self, name):
        monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
        return confirm(self, name)

    monkeypatch.setattr(TerminalHarnessInteraction, "confirm", pretend_terminal)

    result = CliRunner().invoke(app, ["harness", "reconcile"], input=answer)
    assert result.exit_code == 0, result.output
    assert "[y/N]" in result.output
    assert "\x1b[" not in result.output
    assert ("declined" in result.output) != registered
    assert (home / ".codex" / "config.toml").exists() == registered
    assert load_global_config(root / "config.yml").harness.registered == (
        ["Codex"] if registered else []
    )


def test_invalid_arguments_exit_two() -> None:
    result = CliRunner().invoke(app, ["harness", "reconcile", "--json"])
    assert result.exit_code == 2


def test_cli_exposes_interruption_and_saved_progress(monkeypatch) -> None:
    from harpia.adapters.cli.commands import harness
    from harpia.engine.use_cases.harness_reconcile import HarnessReconcileResult

    monkeypatch.setattr(
        harness,
        "dispatch",
        lambda request: HarnessReconcileResult(
            130,
            (("Codex", "registered"),),
            ("Interrupted; completed progress will be saved if possible.",),
            True,
        ),
    )
    result = CliRunner().invoke(app, ["harness", "reconcile"])
    assert result.exit_code == 130
    assert "Codex: registered" in result.output
    assert "state saved" in result.output


def test_prompt_retries_and_failure_use_stderr(monkeypatch) -> None:
    from harpia.adapters.cli.commands import harness
    from harpia.engine.use_cases.harness_reconcile import HarnessReconcileResult

    def dispatch(request):
        monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
        assert not request.interaction.confirm("Codex")
        return HarnessReconcileResult(
            1, (("Codex", "registration failed; rollback failed"),),
            ("No compatible harness was found.",), True
        )

    monkeypatch.setattr(harness, "dispatch", dispatch)
    result = CliRunner().invoke(app, ["harness", "reconcile"], input="maybe\nn\n")
    assert result.exit_code == 1
    assert "Register Harpia" in result.stderr
    assert "Enter yes or no" in result.stderr
    assert "rollback failed" in result.stderr
    assert "No compatible harness" in result.stderr
    assert "Reconciliation incomplete" in result.stderr
    assert "Global harness state saved" in result.stdout
    assert "Register Harpia" not in result.stdout
    assert "rollback failed" not in result.stdout


@pytest.mark.parametrize("no_color", [False, True])
def test_status_terminal_palette_and_no_color(monkeypatch, no_color) -> None:
    from harpia.adapters.cli.commands.harness import TerminalHarnessInteraction

    class Terminal(StringIO):
        def isatty(self):
            return True

    stream = Terminal()
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setenv("TERM", "xterm")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    if no_color:
        monkeypatch.setenv("NO_COLOR", "1")
    else:
        monkeypatch.delenv("NO_COLOR", raising=False)
    TerminalHarnessInteraction().status("Codex", "confirmed unchanged")
    output = stream.getvalue()
    assert "confirmed unchanged" in output
    if no_color:
        assert "\x1b[" not in output
    else:
        assert "\x1b[32m" in output
