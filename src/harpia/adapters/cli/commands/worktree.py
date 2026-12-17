from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal

import typer

from harpia.engine.dispatcher import dispatch


class TerminalWorktreeInteraction:
    """CLI confirmation for the exact resolved worktree target."""

    def confirm_target(self, target: Path) -> bool:
        typer.echo(f"Worktree target: {target}")
        return typer.confirm("Create this Git worktree?", default=False)


def register_worktree(app: typer.Typer) -> None:
    app.command("worktree")(create_worktree_cli)


def create_worktree_cli(
    branch: Annotated[str, typer.Option(..., "--branch", help="Local branch name.")],
    mode: Annotated[
        Literal["new", "existing"],
        typer.Option(..., "--mode", help="Branch mode: new or existing."),
    ],
    source: Annotated[
        Path, typer.Option("--source", help="Source Git worktree.")
    ] = Path("."),
    path: Annotated[
        Path | None, typer.Option("--path", help="Optional worktree destination.")
    ] = None,
    prepare: Annotated[
        Literal["none", "recreate", "copy"],
        typer.Option(
            "--prepare",
            help="Harpia preparation: none, recreate, or copy (default: none).",
        ),
    ] = "none",
) -> None:
    """Create a Git worktree after confirming the resolved destination.

    Example: harpia worktree --branch feature --mode new

    Writes a worktree and optionally prepares a derived Harpia instance.
    CLI startup may write a managed log. Exit 0 on success, 1 on failure,
    2 for invalid usage.
    """
    from harpia.engine.requests import CreateWorktreeRequest
    from harpia.engine.use_cases.create_worktree import WorktreeError

    try:
        result = dispatch(
            CreateWorktreeRequest(
                source_path=source,
                branch_name=branch,
                branch_mode=mode,
                target_path=path,
                interaction=TerminalWorktreeInteraction(),
                preparation=prepare,
            )
        )
    except WorktreeError as exc:
        typer.echo(f"Worktree creation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        f"Created worktree at {result.target_path} on branch {result.branch_name}"
    )
    if getattr(result, "preparation", "none") != "none":
        coordination_line = (
            f"Prepared derived instance: family {result.family_id}, "
            f"instance {result.instance_id}, "
            f"derived-from {result.derived_from_instance_id}, "
            f"harness {result.harness}, coordination {result.coordination}"
        )
        if result.coordination_diagnostic is not None:
            coordination_line += (
                f" (diagnostic: {result.coordination_diagnostic})"
            )
        typer.echo(coordination_line)
        typer.echo(f"Created files: {len(result.created_files)}")
        for created_path in result.created_files:
            typer.echo(f"  {created_path}")
        typer.echo(f"Preserved files: {len(result.preserved_files)}")
        for preserved_path in result.preserved_files:
            typer.echo(f"  {preserved_path}")
        typer.echo(f"Skipped files: {len(result.skipped_files)}")
        for skipped_path in result.skipped_files:
            typer.echo(f"  {skipped_path}")
