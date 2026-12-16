from __future__ import annotations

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
from harpia.engine.use_cases.dev_setup import DeveloperSetupError


def dev_setup() -> None:
    """Prepare the invocation directory as a Harpia contributor checkout.

    Example: harpia dev setup

    Writes checkout metadata and native resources with replacement confirmation.
    Exit 0 on success, 1 on failure. CLI startup may write a managed log.
    """

    try:
        result = dispatch(
            DevSetupRequest(
                project_root=Path.cwd(),
                interaction=TerminalDevSetupInteraction(),
            )
        )
    except DeveloperSetupError as exc:
        typer.echo(f"Developer setup failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Prepared Harpia contributor checkout at {result.address}")
    _echo_coordination_state(
        f"Registered project with Harpia core ({len(result.agent_ids)} curated agents, "
        f"{len(result.skill_ids)} skills).",
        result.coordination,
        result.coordination_diagnostic,
        retry_on_rerun=True,
        locator_healed=result.locator_healed,
        previous_derived_from_instance_id=(
            result.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=result.new_derived_from_instance_id,
    )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing Harpia target: {path}")
