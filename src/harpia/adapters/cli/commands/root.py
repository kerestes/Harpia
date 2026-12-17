from __future__ import annotations

import logging

import typer
from typer import _click
from typer.core import TyperGroup

from harpia import __version__
from harpia.logging import log_process_start


class LifecycleGroup(TyperGroup):
    def list_commands(self, ctx: _click.Context) -> list[str]:
        order = (
            "init", "models", "status", "doctor", "reconcile", "worktree",
            "dev", "update", "uninstall", "version",
        )
        commands = super().list_commands(ctx)
        return [name for name in order if name in commands] + [
            name for name in commands if name not in order
        ]


def version() -> None:
    """Show the installed version.

    Example: harpia version

    Exit 0 on success. CLI startup may write a managed log.
    """
    typer.echo(__version__)


def command_group(
    context: typer.Context,
    show_version: bool = typer.Option(
        False,
        "--version",
        help="Show the installed Harpia version.",
        is_eager=True,
    ),
) -> None:
    """Manage Harpia projects and agent libraries."""

    command = context.invoked_subcommand or ("version" if show_version else "help")
    log_process_start(logging.getLogger("harpia"), "CLI", command=command)
    if show_version:
        typer.echo(__version__)
        raise typer.Exit()
    if context.invoked_subcommand is None:
        typer.echo(context.get_help())
