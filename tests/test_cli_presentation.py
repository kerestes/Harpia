"""Focused tests for the shared CLI presentation module."""

import io
import json
import re

import pytest
import typer
from rich.console import Console

from harpia.adapters.cli.shared import presentation

ANSI_ESCAPE = re.compile(r"\x1b\[")


@pytest.fixture(autouse=True)
def _deterministic_terminal_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Control the environment variables rich uses for terminal detection."""
    monkeypatch.setenv("TERM", "xterm")
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)


def _styled_console() -> Console:
    return presentation.build_console(
        file=io.StringIO(), force_terminal=True, no_color=False
    )


def _plain_console() -> Console:
    return presentation.build_console(file=io.StringIO(), no_color=True)


def test_build_console_emits_ansi_when_terminal_forced() -> None:
    console = _styled_console()
    console.print(presentation.render_state(console, "error"))
    assert ANSI_ESCAPE.search(console.file.getvalue())


def test_build_console_no_color_suppresses_ansi() -> None:
    console = presentation.build_console(
        file=io.StringIO(), force_terminal=True, no_color=True
    )
    console.print(presentation.render_state(console, "error"))
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_build_console_force_terminal_false_suppresses_ansi() -> None:
    console = presentation.build_console(file=io.StringIO(), force_terminal=False)
    console.print(presentation.render_state(console, "error"))
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_force_color_does_not_style_non_tty_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FORCE_COLOR must not leak styling into non-TTY output.

    rich 15 treats any non-empty FORCE_COLOR as a terminal override; the
    factory clamps terminal capability to the real TTY status instead.
    """
    monkeypatch.setenv("FORCE_COLOR", "1")
    console = presentation.build_console(file=io.StringIO())
    console.print(presentation.render_state(console, "error"))
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_force_color_zero_does_not_style_non_tty_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FORCE_COLOR=0 (intending to disable color) must not force styling."""
    monkeypatch.setenv("FORCE_COLOR", "0")
    console = presentation.build_console(file=io.StringIO())
    console.print(presentation.render_state(console, "error"))
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_explicit_force_terminal_override_styles_despite_force_color(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The explicit force_terminal=True test/developer hatch still styles."""
    monkeypatch.setenv("FORCE_COLOR", "1")
    console = presentation.build_console(
        file=io.StringIO(), force_terminal=True, no_color=False
    )
    console.print(presentation.render_state(console, "error"))
    assert ANSI_ESCAPE.search(console.file.getvalue())


def test_build_console_honors_no_color_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("NO_COLOR", "1")
    console = presentation.build_console(file=io.StringIO(), force_terminal=True)
    console.print(presentation.render_state(console, "error"))
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_build_console_disables_highlight() -> None:
    console = _styled_console()
    console.print("42")
    assert not ANSI_ESCAPE.search(console.file.getvalue())


def test_get_console_is_a_lazy_singleton() -> None:
    console = presentation.get_console()
    assert isinstance(console, Console)
    assert presentation.get_console() is console


@pytest.mark.parametrize(
    ("state", "style"),
    [
        ("ok", "green"),
        ("success", "green"),
        ("info", "blue"),
        ("informational", "blue"),
        ("warning", "yellow"),
        ("error", "red"),
    ],
)
def test_style_for_state_approved_mapping(state: str, style: str) -> None:
    assert presentation.style_for_state(state) == style
    assert presentation.STATE_STYLES[state] == style


def test_style_for_state_unknown_is_empty() -> None:
    assert presentation.style_for_state("mystery") == ""


def test_render_state_styles_known_and_leaves_unknown_plain() -> None:
    console = _styled_console()
    styled = presentation.render_state(console, "ok")
    assert styled.style == "green"
    console.print(styled)
    assert ANSI_ESCAPE.search(console.file.getvalue())

    plain_console = _styled_console()
    plain = presentation.render_state(plain_console, "mystery")
    assert str(plain) == "mystery"
    plain_console.print(plain)
    assert not ANSI_ESCAPE.search(plain_console.file.getvalue())


def test_render_section_prints_title_and_label_lines() -> None:
    console = _plain_console()
    presentation.render_section(
        console,
        "Version",
        [("Version", "1.2.3"), ("Released", "2026-12-21")],
    )
    value = console.file.getvalue()
    assert "Version" in value
    assert "Version: 1.2.3" in value
    assert "Released: 2026-12-21" in value


def test_render_section_title_is_bold_and_labels_dim() -> None:
    console = _styled_console()
    presentation.render_section(console, "Project", [("Name", "Example")])
    lines = console.file.getvalue().splitlines()
    assert len(lines) == 2
    assert "\x1b[1m" in lines[0]
    assert "\x1b[2m" in lines[1]
    assert "Name: Example" in lines[1]


def test_render_findings_orders_by_severity_stably() -> None:
    console = _plain_console()
    findings = [
        {"code": "info_a", "severity": "info", "remedy": "first info"},
        {"code": "error_a", "severity": "error", "remedy": "the error"},
        {"code": "warning_a", "severity": "warning", "remedy": "a warning"},
        {"code": "info_b", "severity": "info", "remedy": "second info"},
    ]
    presentation.render_findings(console, findings)
    value = console.file.getvalue()
    positions = [
        value.index(code) for code in ("error_a", "warning_a", "info_a", "info_b")
    ]
    assert positions == sorted(positions)
    assert "the error" in value
    assert "a warning" in value
    assert "first info" in value
    assert "second info" in value


def test_render_findings_colors_each_severity() -> None:
    console = _styled_console()
    findings = [
        {"code": "e1", "severity": "error", "remedy": "fix it"},
        {"code": "w1", "severity": "warning", "remedy": "check it"},
        {"code": "i1", "severity": "info", "remedy": "note it"},
    ]
    presentation.render_findings(console, findings)
    lines = console.file.getvalue().splitlines()
    assert len(lines) == 3
    assert "\x1b[31m" in lines[0]
    assert "\x1b[33m" in lines[1]
    assert "\x1b[34m" in lines[2]


def test_render_reviewer_slots_renders_four_column_table() -> None:
    console = _plain_console()
    slots = [
        {
            "agent_id": "reviewer-a",
            "model": "model-one",
            "source": "project",
            "materialized_status": "matched",
            "materialized_model": "model-one",
        },
        {
            "agent_id": "reviewer-b",
            "model": None,
            "source": "global",
            "materialized_status": "model_absent",
        },
        {
            "agent_id": "reviewer-c",
            "model": "model-two",
            "source": "catalog",
            "materialized_status": "drifted",
        },
        {
            "agent_id": "reviewer-d",
            "model": None,
            "source": "global",
            "materialized_status": "absent",
        },
        {
            "agent_id": "reviewer-e",
            "model": None,
            "source": "project",
            "materialized_status": "not_checked",
        },
    ]
    presentation.render_reviewer_slots(console, slots)
    value = console.file.getvalue()
    lines = value.splitlines()
    header_cells = [cell.strip() for cell in lines[1].split("┃") if cell.strip()]
    assert header_cells == ["Agent", "Model", "Source", "Materialized status"]
    body_rows = [
        [cell.strip() for cell in line.split("│")[1:-1]]
        for line in lines
        if line.startswith("│")
    ]
    assert body_rows == [
        ["reviewer-a", "model-one", "project", "matched"],
        ["reviewer-b", "", "global", "model_absent"],
        ["reviewer-c", "model-two", "catalog", "drifted"],
        ["reviewer-d", "", "global", "absent"],
        ["reviewer-e", "", "project", "not_checked"],
    ]
    assert "None" not in value


def test_emit_json_is_byte_identical_to_diagnostics_json_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    monkeypatch.setattr(typer, "echo", lambda message: captured.append(message))
    payload = {"status": "ok", "count": 2, "note": "café"}
    presentation.emit_json(payload)
    assert len(captured) == 1
    assert captured[0] == json.dumps(payload)
    assert "caf\\u00e9" in captured[0]