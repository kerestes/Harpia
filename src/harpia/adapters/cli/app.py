"""Harpia's terminal entrypoint.

Terminal syntax is translated here. Application behavior belongs in engine
use cases so MCP and other future adapters can reuse it.
"""

from __future__ import annotations

import typer

from harpia.adapters.cli.commands.diagnostics import register_diagnostics
from harpia.adapters.cli.commands.install_lifecycle import (
    register_install_lifecycle,
)
from harpia.adapters.cli.commands.models import register_models
from harpia.adapters.cli.commands.project_lifecycle import (
    register_project_lifecycle,
)
from harpia.adapters.cli.commands.reconcile import register_reconcile
from harpia.adapters.cli.commands.root import command_group
from harpia.adapters.cli.commands.worktree import register_worktree

__all__ = ["app", "dev_app", "main"]

app = typer.Typer(
    name="harpia",
    help="Initialize and manage project-aware agent workflows.",
    no_args_is_help=True,
)


dev_app = typer.Typer(help="Prepare a Harpia contributor checkout.")
app.add_typer(dev_app, name="dev")

app.callback(invoke_without_command=True)(command_group)
register_project_lifecycle(app, dev_app)
register_install_lifecycle(app)
register_worktree(app)
register_reconcile(app)
register_models(app)
register_diagnostics(app)


def main() -> None:
    """Run the Harpia CLI."""

    from harpia.logging import configure_logging

    configure_logging()
    app()
