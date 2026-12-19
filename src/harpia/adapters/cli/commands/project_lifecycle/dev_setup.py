from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import typer

from harpia.adapters.cli.commands.project_lifecycle.interactions import (
    TerminalDevSetupInteraction,
)
from harpia.adapters.cli.shared.coordination_presenter import (
    _echo_coordination_state,
)
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import DevSetupRequest
from harpia.engine.use_cases.dev_setup import DeveloperSetupError, DevSetupPreview


def dev_setup(
    check: bool = typer.Option(
        False, "--check", help="Preview without checkout writes."
    ),
    repair: bool = typer.Option(False, "--repair", help="Repair eligible metadata."),
    refresh: bool = typer.Option(
        False, "--refresh", help="Replace changed generated targets."
    ),
    json_output: bool = typer.Option(
        False, "--json", help="Present the preview as JSON."
    ),
) -> None:
    """Prepare the invocation directory as a Harpia contributor checkout.

    Example: harpia dev setup

    Writes checkout metadata and native resources with replacement confirmation.
    Exit 0 on success, 1 on failure. CLI startup may write a managed log.
    """

    if json_output and not check:
        typer.echo("--json requires --check.", err=True)
        raise typer.Exit(2)
    try:
        result = dispatch(
            DevSetupRequest(
                project_root=Path.cwd(),
                interaction=(
                    None if json_output and check else TerminalDevSetupInteraction()
                ),
                check=check,
                repair=repair,
                refresh=refresh,
            )
        )
    except DeveloperSetupError as exc:
        typer.echo(f"Developer setup failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    if isinstance(result, DevSetupPreview):
        payload = asdict(result)
        if json_output:
            typer.echo(json.dumps(payload))
        else:
            for key, value in payload.items():
                typer.echo(f"{key}: {json.dumps(value)}")
        return
    typer.echo(f"Prepared Harpia contributor checkout at {result.address}")
    if result.backup_path is not None:
        typer.echo(f"Original metadata backup: {result.backup_path}")
        typer.echo(
            "Snapshot checks are not atomic compare-and-swap; "
            "rollback is not durable crash recovery."
        )
        typer.echo("Regenerated metadata fields: " + ", ".join(result.discarded_fields))
        for item in result.retired_inventory:
            typer.echo(f"Retired inventory entry: {item}")
        for item in result.retired_skills:
            typer.echo(f"Retired skill inventory entry: {item}")
        for path in result.possible_orphans:
            typer.echo(
                f"Possible retired orphan (preserved; ownership uncertain): {path}"
            )
    _echo_coordination_state(
        f"Registered project with Harpia core ({len(result.agent_ids)} curated agents, "
        f"{len(result.skill_ids)} skills).",
        result.coordination,
        result.coordination_diagnostic,
        retry_on_rerun=True,
        locator_healed=result.locator_healed,
        previous_derived_from_instance_id=(result.previous_derived_from_instance_id),
        new_derived_from_instance_id=result.new_derived_from_instance_id,
    )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing Harpia target: {path}")
