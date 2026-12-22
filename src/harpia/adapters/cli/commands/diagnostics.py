"""CLI presentation for read-only diagnostics.

The human path renders the engine result with the card-001 shared
presenter: approved section titles and order, human labels, the local
diagnostic-state palette, the reviewer slot table, and severity-ordered
findings, plus a doctor-only debug-logging hint. The ``--json`` path
stays byte-identical through ``presentation.emit_json``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Annotated, Any

import typer
from rich.console import Console
from rich.text import Text

from harpia.adapters.cli.shared import presentation
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import DiagnosticsRequest

_NONE = "none"
_DEBUG_HINT = (
    "Debug logging: set HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr."
)

# Approved card-002 decision Q1: a local mapping from diagnostic states to
# shared palette words; the original state words render. Unknown states
# carry no style and render plain via ``style_for_state``.
_STATE_TO_PALETTE: Mapping[str, str] = {
    "valid": "ok",
    "checked": "ok",
    "ok": "ok",
    "installation_only": "info",
    "not_checked": "info",
    "absent": "info",
    "repairable": "warning",
    "missing": "warning",
    "unavailable": "warning",
    "invalid": "error",
    "unsafe": "error",
}

# Deterministic order for the reconciliation entry summary breakdown.
_RECONCILIATION_CATEGORIES: Sequence[str] = (
    "matched",
    "moved",
    "stale",
    "duplicate",
    "pending",
)


def register_diagnostics(app: typer.Typer) -> None:
    app.command("status")(status)
    app.command("doctor")(doctor)


def _state_style(state: str) -> str:
    """Return the approved style for a diagnostic state, or "" if unknown."""
    return presentation.style_for_state(_STATE_TO_PALETTE.get(state, ""))


def _value_text(value: object) -> str:
    """Render one payload value as plain label-row text.

    Approved micro-details: booleans render as ``present``/``missing``
    words, ``None`` and empty lists render as ``none``, and non-empty
    lists render comma-joined.
    """
    if isinstance(value, bool):
        return "present" if value else "missing"
    if value is None:
        return _NONE
    if isinstance(value, (list, tuple)):
        return ", ".join(str(item) for item in value) if value else _NONE
    return str(value)


def _print_section(
    console: Console, title: str, rows: Sequence[tuple[str, object, bool]]
) -> None:
    """Print an approved section: bold title, then dim ``label: value`` rows.

    Each row is ``(label, value, is_state)``. State rows assemble a dim
    label with the palette-colored state word, because the whole-row dim
    of ``render_section`` cannot carry per-word color; plain rows render
    as dim label rows per the presentation standard.
    """
    presentation.render_section(console, title, [])
    for label, value, is_state in rows:
        if is_state:
            state = str(value)
            console.print(
                Text.assemble((f"{label}: ", "dim"), (state, _state_style(state)))
            )
        else:
            console.print(Text(f"{label}: {_value_text(value)}", style="dim"))


def _entries_summary(entries: Sequence[Mapping[str, Any]]) -> str:
    """Render the approved entry summary: total plus per-category counts."""
    if not entries:
        return _NONE
    counts: dict[str, int] = {}
    for entry in entries:
        category = str(entry.get("category", ""))
        counts[category] = counts.get(category, 0) + 1
    known = [c for c in _RECONCILIATION_CATEGORIES if c in counts]
    extra = sorted(set(counts) - set(_RECONCILIATION_CATEGORIES))
    parts = [f"{counts[c]} {c}" for c in known + extra]
    return f"{len(entries)} — {', '.join(parts)}"


def _reconciliation_rows(
    reconciliation: Mapping[str, Any],
) -> list[tuple[str, object, bool]]:
    """Summary rows: state, entry counts, anomaly count, and diagnostic."""
    rows: list[tuple[str, object, bool]] = [("State", reconciliation["state"], True)]
    if "entries" in reconciliation:
        rows.append(("Entries", _entries_summary(reconciliation["entries"]), False))
        rows.append(
            ("Anomalies", len(reconciliation.get("anomalies") or []), False)
        )
        rows.append(("Diagnostic", reconciliation.get("diagnostic"), False))
    return rows


def _render_version(console: Console, result: Mapping[str, Any]) -> None:
    _print_section(console, "Version", [("Version", result["version"], False)])


def _render_installation(console: Console, result: Mapping[str, Any]) -> None:
    installation = result["installation"]
    _print_section(
        console,
        "Installation",
        [
            ("Path", installation["path"], False),
            ("Present", installation["present"], False),
            ("Venv path", installation["venv_path"], False),
            ("Venv present", installation["venv_present"], False),
        ],
    )


def _render_global_config(console: Console, result: Mapping[str, Any]) -> None:
    config = result["global_config"]
    rows: list[tuple[str, object, bool]] = [
        ("Path", config["path"], False),
        ("State", config["state"], True),
    ]
    if "harness" in config:
        harness = config["harness"]
        decider = config["decider"]
        rows.extend(
            [
                ("Detected harnesses", harness["detected"], False),
                ("Compatible harnesses", harness["compatible"], False),
                ("Registered harnesses", harness["registered"], False),
                ("Model preferences", harness["model_preferences"], False),
                ("Decider provider", decider["provider"], False),
                ("Decider endpoint", decider["endpoint"], False),
                ("Decider model", decider["model"], False),
                ("Decider compute target", decider["compute_target"], False),
            ]
        )
        if "hint" in decider:
            rows.append(("Decider hint", decider["hint"], False))
    _print_section(console, "Global configuration", rows)


def _render_project(console: Console, result: Mapping[str, Any]) -> None:
    project = result["project"]
    rows: list[tuple[str, object, bool]] = [("State", project["state"], True)]
    if "root" in project:
        rows.extend(
            [
                ("Root", project["root"], False),
                ("Family ID", project["family_id"], False),
                ("Instance ID", project["instance_id"], False),
                (
                    "Derived from instance ID",
                    project["derived_from_instance_id"],
                    False,
                ),
                ("Harnesses", project["harnesses"], False),
            ]
        )
    _print_section(console, "Project", rows)


def _render_index(console: Console, result: Mapping[str, Any]) -> None:
    index = result["index"]
    _print_section(
        console,
        "Coordination index",
        [
            ("Path", index["path"], False),
            ("State", index["state"], True),
            ("Diagnostic", index["diagnostic"], False),
        ],
    )


def _render_reviewers(console: Console, result: Mapping[str, Any]) -> None:
    reviewers = result["reviewers"]
    rows: list[tuple[str, object, bool]] = [("State", reviewers["state"], True)]
    if "semantics" in reviewers:
        rows.append(("Semantics", reviewers["semantics"], False))
    if "materialized_drift" in reviewers:
        rows.append(("Materialized drift", reviewers["materialized_drift"], False))
    _print_section(console, "Reviewers", rows)
    slots = reviewers.get("slots")
    if slots:
        presentation.render_reviewer_slots(console, slots)


def _render_reconciliation(console: Console, result: Mapping[str, Any]) -> None:
    _print_section(
        console, "Reconciliation", _reconciliation_rows(result["reconciliation"])
    )


def _render_findings(console: Console, result: Mapping[str, Any]) -> None:
    presentation.render_section(console, "Findings", [])
    findings = result.get("findings") or []
    if findings:
        presentation.render_findings(console, findings)
    else:
        console.print(Text("None", style="dim"))


def _render_developer_setup(console: Console, result: Mapping[str, Any]) -> None:
    setup = result["developer_setup"]
    _print_section(
        console,
        "Developer setup",
        [
            ("Root", setup["root"], False),
            ("Classification", setup["classification"], True),
            ("Diagnostic", setup["diagnostic"], False),
        ],
    )


def render_diagnostics(
    console: Console, result: Mapping[str, Any], *, doctor: bool
) -> None:
    """Render the diagnostics result as the approved human output.

    Pure function: it writes only to the given console. Sections follow
    the approved order; the doctor-only debug-logging hint renders after
    the Findings section, and the doctor-only Developer setup section
    renders when the payload includes it.
    """
    _render_version(console, result)
    _render_installation(console, result)
    _render_global_config(console, result)
    _render_project(console, result)
    _render_index(console, result)
    _render_reviewers(console, result)
    _render_reconciliation(console, result)
    _render_findings(console, result)
    if doctor:
        console.print(Text(_DEBUG_HINT, style="dim"))
    if doctor and "developer_setup" in result:
        _render_developer_setup(console, result)


def _run(directory: Path | None, json_output: bool, *, doctor_mode: bool) -> None:
    try:
        result = dispatch(DiagnosticsRequest(directory or Path.cwd(), doctor_mode))
    except (ValueError, OSError):
        typer.echo("Unable to run diagnostics; check the supplied directory.", err=True)
        raise typer.Exit(1) from None
    if json_output:
        presentation.emit_json(result)
    else:
        render_diagnostics(presentation.get_console(), result, doctor=doctor_mode)
    if doctor_mode and any(item["severity"] == "error" for item in result["findings"]):
        raise typer.Exit(1)


def status(
    directory: Annotated[Path | None, typer.Option("--directory")] = None,
    json_output: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Show installation and project status.

    Example: harpia status --directory . --json

    Inspects state without changing it; CLI startup may write a managed log.
    Exit 0 for reported findings, 1 on failure, 2 for invalid usage.
    """
    _run(directory, json_output, doctor_mode=False)


def doctor(
    directory: Annotated[Path | None, typer.Option("--directory")] = None,
    json_output: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Check installation and project health.

    Example: harpia doctor --directory . --json

    Checks without applying changes; CLI startup may write a managed log.
    Exit 1 for error findings or failure, 0 otherwise, 2 for invalid usage.
    """
    _run(directory, json_output, doctor_mode=True)
