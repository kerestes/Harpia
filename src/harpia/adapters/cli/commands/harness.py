"""Interactive harness registration reconciliation."""

from __future__ import annotations

import sys

import typer
from rich.text import Text

from harpia.adapters.cli.shared.presentation import (
    build_console,
    render_section,
    style_for_state,
)
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import HarnessReconcileRequest


class TerminalHarnessInteraction:
    def status(self, name: str, state: str) -> None:
        severity = (
            "warning"
            if "conflicting" in state or state == "incompatible"
            else "success"
            if state == "confirmed unchanged"
            else "info"
        )
        display = (
            f"compatible; {state}"
            if state not in {"not detected", "incompatible"}
            else state
        )
        console = (
            build_console(file=sys.stderr)
            if "conflicting" in state
            else build_console()
        )
        console.print(
            Text.assemble((f"{name}: ", ""), (display, style_for_state(severity)))
        )

    def confirm(self, name: str) -> bool:
        if not sys.stdin.isatty():
            raise EOFError
        while True:
            typer.echo(f"Register Harpia for {name}? [y/N]: ", nl=False, err=True)
            answer = sys.stdin.readline()
            if not answer:
                raise EOFError
            answer = answer.strip().lower()
            if answer in {"", "n", "no"}:
                return False
            if answer in {"y", "yes"}:
                return True
            typer.echo("Enter yes or no.", err=True)


def register_harness(app: typer.Typer) -> None:
    group = typer.Typer(help="Inspect and reconcile user-scope harness registrations.")
    app.add_typer(group, name="harness")
    group.command("reconcile")(reconcile)


def reconcile() -> None:
    """Reconcile supported harness MCP registrations with individual consent.

    Example: harpia harness reconcile

    Detects supported harnesses and updates global Harpia availability.
    Explicit consent is required for each external registration; existing
    conflicts are preserved. No live MCP health check is promised.

    Exit 0 on normal completion (including refusal), 1 on operational failure,
    conflict, no compatible harness or partial result, 2 on invalid usage,
    and 130 on interruption. CLI startup may write a managed log.
    """
    console = build_console()
    errors = build_console(file=sys.stderr)
    render_section(console, "Reconciliation", ())
    try:
        result = dispatch(HarnessReconcileRequest(TerminalHarnessInteraction()))
    except KeyboardInterrupt:
        errors.print("Reconciliation interrupted; progress could not be assessed.")
        raise typer.Exit(130) from None
    for name, state in result.outcomes:
        if state not in {
            "not detected",
            "incompatible",
            "confirmed unchanged",
            "not registered",
            "conflicting or unverifiable; preserved",
        }:
            severity = (
                "success"
                if state == "registered"
                else ("info" if state == "declined" else "error")
            )
            (errors if severity == "error" else console).print(
                Text.assemble((f"{name}: ", ""), (state, style_for_state(severity)))
            )
    for diagnostic in result.diagnostics:
        errors.print(Text(diagnostic, style=style_for_state("warning")))
    if result.persisted:
        console.print("Global harness state saved.")
    if result.exit_code == 0:
        console.print(
            Text("Reconciliation complete.", style=style_for_state("success"))
        )
    elif result.exit_code == 130:
        errors.print(
            Text(
                "Reconciliation interrupted; see progress above.",
                style=style_for_state("warning"),
            )
        )
    else:
        errors.print(
            Text(
                "Reconciliation incomplete; retry after resolving the reported issue.",
                style=style_for_state("error"),
            )
        )
    raise typer.Exit(result.exit_code)
