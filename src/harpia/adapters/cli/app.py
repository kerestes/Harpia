"""Harpia's terminal entrypoint.

Terminal syntax is translated here. Application behavior belongs in engine
use cases so MCP and other future adapters can reuse it.
"""

from __future__ import annotations

import typer

from harpia.adapters.cli.commands.dev_setup import dev_setup
from harpia.adapters.cli.commands.init import init
from harpia.adapters.cli.commands.reconcile import reconcile_cli
from harpia.adapters.cli.commands.root import command_group
from harpia.adapters.cli.commands.uninstall import uninstall
from harpia.adapters.cli.commands.update import update
from harpia.adapters.cli.commands.worktree import create_worktree_cli
from harpia.adapters.cli.interactions import (
    TerminalDevSetupInteraction,
    TerminalInitInteraction,
    TerminalWorktreeInteraction,
)
from harpia.adapters.cli.presenters import _echo_coordination_state

__all__ = [
    "TerminalDevSetupInteraction",
    "TerminalInitInteraction",
    "TerminalWorktreeInteraction",
    "_echo_coordination_state",
    "app",
    "dev_app",
    "main",
]

app = typer.Typer(
    name="harpia",
    help="Initialize and manage project-aware agent workflows.",
    no_args_is_help=True,
)


dev_app = typer.Typer(help="Prepare a Harpia contributor checkout.")
app.add_typer(dev_app, name="dev")

app.callback(invoke_without_command=True)(command_group)
dev_app.command("setup")(dev_setup)
app.command("init")(init)
app.command("update")(update)
app.command("uninstall")(uninstall)
app.command("worktree")(create_worktree_cli)
app.command("reconcile")(reconcile_cli)


def main() -> None:
    """Run the Harpia CLI."""

    from harpia.logging import configure_logging

    configure_logging()
    app()
