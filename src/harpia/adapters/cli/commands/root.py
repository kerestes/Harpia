from __future__ import annotations

import logging

import typer
from typer import _click
from typer.core import TyperCommand, TyperGroup

from harpia import __version__
from harpia.logging import configure_logging, log_process_start


class CliStartup:
    """Configure logging once the executable knows the selected command."""

    def __init__(self) -> None:
        self._logger: logging.Logger | None = None
        self._command: str | None = None

    def configure(self, *, file_logging: bool = True) -> None:
        if self._logger is None:
            self._logger = configure_logging(file_logging=file_logging)
            if self._command is not None:
                log_process_start(self._logger, "CLI", command=self._command)

    def record_command(self, command: str) -> None:
        self._command = command
        if self._logger is not None:
            log_process_start(self._logger, "CLI", command=command)


class StderrOnlyCommand(TyperCommand):
    """A command whose startup must not open managed log storage."""


class StartupRoutingGroup(TyperGroup):
    """Defer startup along branches that contain a stderr-only command."""

    def resolve_command(
        self, ctx: _click.Context, args: list[str]
    ) -> tuple[str | None, _click.Command | None, list[str]]:
        name, command, remaining = super().resolve_command(ctx, args)
        startup = ctx.find_object(CliStartup)
        if startup is not None and not isinstance(command, StartupRoutingGroup):
            # The leaf has been resolved, but its options have not been parsed.
            startup.configure(file_logging=not isinstance(command, StderrOnlyCommand))
        return name, command, remaining


class LifecycleGroup(StartupRoutingGroup):
    def list_commands(self, ctx: _click.Context) -> list[str]:
        order = (
            "init", "project", "models", "status", "doctor", "reconcile", "worktree",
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
    startup = context.find_object(CliStartup)
    if startup is None:
        log_process_start(logging.getLogger("harpia"), "CLI", command=command)
    else:
        startup.record_command(command)
        if show_version or context.invoked_subcommand is None:
            startup.configure()
    if show_version:
        typer.echo(__version__)
        raise typer.Exit()
    if context.invoked_subcommand is None:
        typer.echo(context.get_help())
