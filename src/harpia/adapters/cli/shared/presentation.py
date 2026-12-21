"""Shared CLI presentation helpers: the Harpia CLI output standard.

This module owns the terminal presentation of Harpia CLI output and is
the single source for the approved presentation standard:

- Console factory: ``build_console`` creates a rich console with
  ``highlight=False`` for deterministic output. When ``force_terminal``
  is omitted, the factory derives terminal capability from the real
  stream TTY status: a non-TTY stream never receives styling,
  independently of ``FORCE_COLOR`` (rich 15 otherwise treats any
  non-empty ``FORCE_COLOR`` as a terminal override). ``NO_COLOR`` is
  honored natively by rich. An explicit ``force_terminal`` remains the
  test/developer override. ``get_console`` exposes a lazily created
  module-level singleton for command consumers.
- State palette (basic rich style names only): ``ok``/``success`` are
  green, ``info``/``informational`` are blue, ``warning`` is yellow, and
  ``error`` is red. Unknown states carry no style.
- Section titles are bold; label lines (``label: value``) are dim.
  Approved section titles: Version, Installation, Global configuration,
  Project, Coordination index, Reviewers, Reconciliation, Findings,
  Developer setup.
- Findings render severity-ordered (error > warning > info, stable within
  each severity) with the severity colored per the palette above.
- The reviewer slot table has exactly the columns Agent, Model, Source,
  and Materialized status.
- The ``--json`` path stays byte-identical: ``emit_json`` is the only
  JSON helper and no renderer may touch the JSON path.

This module stays within the CLI adapter line budget enforced by
``tests/test_cli_layout.py``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from typing import Any, TextIO

import typer
from rich.console import Console
from rich.table import Table
from rich.text import Text

STATE_STYLES: Mapping[str, str] = {
    "ok": "green",
    "success": "green",
    "info": "blue",
    "informational": "blue",
    "warning": "yellow",
    "error": "red",
}

_SEVERITY_ORDER: Mapping[str, int] = {"error": 0, "warning": 1, "info": 2}
_UNKNOWN_SEVERITY_RANK: int = len(_SEVERITY_ORDER)

_console: Console | None = None


def _stream_is_tty(stream: TextIO) -> bool:
    """Return the stream's real TTY status, defensively."""
    isatty = getattr(stream, "isatty", None)
    if not callable(isatty):
        return False
    try:
        return bool(isatty())
    except ValueError:
        # I/O operation on closed file (e.g., at the end of a pytest run).
        return False


def build_console(
    *,
    file: TextIO | None = None,
    force_terminal: bool | None = None,
    no_color: bool | None = None,
) -> Console:
    """Create the Harpia CLI console.

    ``highlight`` is disabled for deterministic output. When
    ``force_terminal`` is omitted, the factory derives it from the real
    stream TTY status instead of delegating to rich's environment
    detection: a non-TTY stream never receives styling, independently of
    ``FORCE_COLOR`` (rich 15 treats any non-empty ``FORCE_COLOR``,
    including ``FORCE_COLOR=0``, as a terminal override). ``NO_COLOR``
    is honored natively by rich. An explicit ``force_terminal`` remains
    the test/developer override.
    """
    if force_terminal is None:
        force_terminal = _stream_is_tty(file if file is not None else sys.stdout)
    return Console(
        file=file,
        force_terminal=force_terminal,
        no_color=no_color,
        highlight=False,
    )


def get_console() -> Console:
    """Return the lazily created module-level console singleton."""
    global _console
    if _console is None:
        _console = build_console()
    return _console


def style_for_state(state: str) -> str:
    """Return the approved style for a state, or "" for unknown states."""
    return STATE_STYLES.get(state, "")


def render_state(console: Console, state: str) -> Text:
    """Render the state word with its approved style.

    Unknown states render plain. The console parameter keeps the renderer
    signature uniform across this module; the style comes from
    ``STATE_STYLES``.
    """
    return Text(state, style=style_for_state(state))


def render_section(
    console: Console, title: str, rows: Sequence[tuple[str, str]]
) -> None:
    """Print a bold section title followed by dim ``label: value`` lines.

    Approved section titles: Version, Installation, Global configuration,
    Project, Coordination index, Reviewers, Reconciliation, Findings,
    Developer setup.
    """
    console.print(Text(title, style="bold"))
    for label, value in rows:
        console.print(Text(f"{label}: {value}", style="dim"))


def render_findings(
    console: Console, findings: Sequence[Mapping[str, Any]]
) -> None:
    """Print findings ordered by severity: error > warning > info.

    The sort is stable, preserving the original relative order within the
    same severity. Severities outside the approved vocabulary sort last
    and render plain. Each finding shows its severity (colored per
    ``STATE_STYLES``), code, and remedy.
    """
    ordered = sorted(
        findings,
        key=lambda finding: _SEVERITY_ORDER.get(
            str(finding.get("severity", "")), _UNKNOWN_SEVERITY_RANK
        ),
    )
    for finding in ordered:
        severity = str(finding.get("severity", ""))
        code = str(finding.get("code", ""))
        remedy = str(finding.get("remedy", ""))
        console.print(
            Text.assemble(
                (f"{severity} ", style_for_state(severity)),
                (f"{code}: {remedy}", ""),
            )
        )


def render_reviewer_slots(
    console: Console, slots: Sequence[Mapping[str, Any]]
) -> None:
    """Print the reviewer slot table with the approved four columns.

    Columns: Agent, Model, Source, Materialized status. Each slot mapping
    carries ``agent_id``, ``model``, ``source``, and
    ``materialized_status`` (and possibly ``materialized_model``, which
    is not part of the table). A ``None`` model renders as an empty
    string.
    """
    table = Table()
    for column in ("Agent", "Model", "Source", "Materialized status"):
        table.add_column(column)
    for slot in slots:
        model = slot.get("model")
        table.add_row(
            str(slot.get("agent_id", "")),
            "" if model is None else str(model),
            str(slot.get("source", "")),
            str(slot.get("materialized_status", "")),
        )
    console.print(table)


def emit_json(payload: object) -> None:
    """Emit ``payload`` exactly as the diagnostics ``--json`` path does.

    This is ``typer.echo(json.dumps(payload))`` with default
    serialization (``ensure_ascii=True``, no indent), keeping ``--json``
    output byte-identical. No renderer may touch the JSON path.
    """
    typer.echo(json.dumps(payload))