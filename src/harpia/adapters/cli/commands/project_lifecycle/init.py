from __future__ import annotations

from pathlib import Path

import typer

from harpia.adapters.cli.commands.project_lifecycle.interactions import (
    TerminalInitInteraction,
)
from harpia.adapters.cli.shared.coordination_presenter import (
    _echo_coordination_state,
)
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import InitializeProjectRequest
from harpia.engine.use_cases.initialize_project import InitializationError


def init() -> None:
    """Initialize the invocation directory as a Harpia project.

    Example: harpia init

    Prompts before writing project files and attempts coordination registration.
    Exit 0 on success, 1 on failure. CLI startup may write a managed log.
    """

    try:
        result = dispatch(
            InitializeProjectRequest(
                project_root=Path.cwd(), interaction=TerminalInitInteraction()
            )
        )
    except InitializationError as exc:
        typer.echo(f"Initialization failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Initialized {result.project.project.name} at {result.address}")
    _echo_coordination_state(
        f"Registered project with Harpia core ({len(result.project.agents)} agent(s)).",
        result.coordination,
        result.coordination_diagnostic,
        retry_on_rerun=False,
        locator_healed=result.locator_healed,
        previous_derived_from_instance_id=(
            result.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=result.new_derived_from_instance_id,
    )
    if result.adoption_mode:
        typer.echo(
            "Repository adoption is not implemented; only the inert adopter "
            "placeholder was materialized."
        )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing planner target: {path}")
