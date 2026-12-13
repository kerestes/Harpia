from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from harpia.adapters.cli.presenters import _echo_reconcile_result
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import ReconcileInstancesRequest
from harpia.engine.use_cases.reconcile_instances import ReconcileInstancesError


def reconcile_cli(
    directory: Annotated[
        Path,
        typer.Argument(
            help="Project directory or subfolder to reconcile (default: current "
            "directory)."
        ),
    ] = Path("."),
    check: Annotated[
        bool,
        typer.Option(
            "--check",
            help="Read-only check: report divergence and exit 1 if any remains.",
        ),
    ] = False,
) -> None:
    """Reconcile the presented instance's family with the coordination index.

    By default, moved locators and divergent derivation edges of
    presented instances are healed from local identity. Pending,
    stale, and duplicate instances are only reported.
    """

    try:
        result = dispatch(
            ReconcileInstancesRequest(directory=directory, apply=not check)
        )
    except ReconcileInstancesError as exc:
        typer.echo(f"Reconciliation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    if _echo_reconcile_result(result, check=check):
        raise typer.Exit(code=1)
