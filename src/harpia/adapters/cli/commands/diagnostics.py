"""CLI presentation for read-only diagnostics."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import DiagnosticsRequest


def register_diagnostics(app: typer.Typer) -> None:
    app.command("status")(status)
    app.command("doctor")(doctor)


def _run(directory: Path | None, json_output: bool, *, doctor_mode: bool) -> None:
    try:
        result = dispatch(DiagnosticsRequest(directory or Path.cwd(), doctor_mode))
    except (ValueError, OSError):
        typer.echo("Unable to run diagnostics; check the supplied directory.", err=True)
        raise typer.Exit(1) from None
    if json_output:
        typer.echo(json.dumps(result))
    else:
        for key, value in result.items():
            typer.echo(f"{key}: {json.dumps(value, ensure_ascii=True)}")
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
