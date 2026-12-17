from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from harpia.adapters.cli.shared.coordination_presenter import _DIAGNOSTIC_PHRASES
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import ReconcileInstancesRequest
from harpia.engine.use_cases.reconcile_instances import (
    ReconcileInstancesError,
    ReconcileInstancesResult,
)


def register_reconcile(app: typer.Typer) -> None:
    app.command("reconcile")(reconcile_cli)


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

    Example: harpia reconcile --check

    --check does not heal the index; CLI startup may write a managed log.
    Exit 1 for remaining divergence or failure, 0 otherwise, 2 for invalid usage.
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


def _short_id(value: str) -> str:
    return f"{value[:12]}..." if len(value) > 12 else value



def _parent_label(value: str | None) -> str:
    return value or "none"



def _echo_reconcile_result(
    result: ReconcileInstancesResult, *, check: bool
) -> bool:
    """Print one line per entry; return True when divergence remains."""

    report = result.report
    healings_by_instance = {
        healing.instance_id: healing for healing in result.applied_healings
    }
    failures_by_instance = {
        failure.instance_id: failure for failure in result.failed_healings
    }
    typer.echo(
        "Reconcile check (no changes written)" if check else "Reconcile applied"
    )
    if report.state == "ok":
        typer.echo("Coordination index: ok")
    elif report.state == "missing":
        typer.echo(
            "Coordination index: missing (no instances are registered yet)"
        )
    else:
        phrase = _DIAGNOSTIC_PHRASES.get(
            report.diagnostic or "",
            "coordination registration did not complete",
        )
        detail = f" [{report.diagnostic}]" if report.diagnostic else ""
        typer.echo(
            f"Coordination index unavailable{detail}: {phrase}; "
            "nothing can be healed while the index is unavailable. "
            "Next step: repair or remove the coordination index."
        )
    for entry in report.entries:
        typer.echo(
            f"- {_short_id(entry.family_id)}/{_short_id(entry.instance_id)}:"
            f" {entry.category}"
        )
        healing = healings_by_instance.get(entry.instance_id)
        if healing is not None:
            if healing.locator_healed:
                typer.echo(
                    f"  locator healed: {healing.previous_locator} -> "
                    f"{healing.new_locator}"
                )
            if healing.edge_healed:
                typer.echo(
                    f"  parent healed: "
                    f"{_parent_label(healing.previous_derived_from_instance_id)}"
                    f" -> {_parent_label(healing.new_derived_from_instance_id)}"
                )
        failure = failures_by_instance.get(entry.instance_id)
        if failure is not None:
            typer.echo(
                f"  healing failed [{failure.diagnostic or failure.outcome}]"
            )
        if (
            entry.indexed_family_id is not None
            and entry.local_family_ids
            and set(entry.local_family_ids) != {entry.indexed_family_id}
        ):
            typer.echo(
                f"  family mismatch: indexed family "
                f"{entry.indexed_family_id}; local family "
                f"{', '.join(entry.local_family_ids)} (left unchanged)"
            )
        if entry.edge_status == "divergent":
            suffix = "" if check else " (not healed)"
            indexed_parent = _parent_label(
                entry.indexed_derived_from_instance_id
            )
            if len(entry.local_locators) > 1:
                for locator, local_parent in zip(
                    entry.local_locators,
                    entry.local_derived_from_instance_ids,
                    strict=True,
                ):
                    typer.echo(
                        f"  edge divergent: {locator} local parent "
                        f"{_parent_label(local_parent)} "
                        f"(indexed parent {indexed_parent}){suffix}"
                    )
            else:
                typer.echo(
                    f"  edge divergent: indexed parent "
                    f"{indexed_parent}"
                    f" -> local parent "
                    f"{_parent_label(entry.local_derived_from_instance_id)}"
                    f"{suffix}"
                )
        if entry.category == "duplicate":
            typer.echo(
                f"  live locators: {', '.join(entry.local_locators)}; "
                f"indexed locator: {entry.indexed_locator}; "
                f"left unchanged — resolve copies manually"
            )
        elif entry.category == "moved":
            typer.echo(
                f"  indexed locator: {entry.indexed_locator}; "
                f"local locator: {', '.join(entry.local_locators)}"
            )
        elif entry.category == "stale":
            typer.echo(
                f"  indexed locator: {entry.indexed_locator}; "
                f"entry retained, not deleted"
            )
        elif entry.category == "pending" and entry.local_locators:
            typer.echo(
                f"  local locator: {', '.join(entry.local_locators)}; "
                f"not registered automatically"
            )
    for anomaly in report.anomalies:
        if anomaly.kind == "cycle":
            members = ", ".join(
                _short_id(member) for member in anomaly.cycle_instance_ids
            )
            typer.echo(f"- anomaly cycle (informational): {members}")
        else:
            typer.echo(
                f"- anomaly orphan (informational): "
                f"{_short_id(anomaly.instance_id)} "
                f"parent {_parent_label(anomaly.parent_instance_id)}"
            )
    return any(
        entry.category != "matched" or entry.edge_status == "divergent"
        for entry in report.entries
    )
