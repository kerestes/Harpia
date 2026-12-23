"""Harpia's terminal entrypoint.

Terminal syntax is translated here. Application behavior belongs in engine
use cases so MCP and other future adapters can reuse it.
"""

from __future__ import annotations

import typer

from harpia.adapters.cli.commands.diagnostics import register_diagnostics
from harpia.adapters.cli.commands.harness import register_harness
from harpia.adapters.cli.commands.install_lifecycle import (
    register_install_lifecycle,
)
from harpia.adapters.cli.commands.models import register_models
from harpia.adapters.cli.commands.project_agents import register_project_agents
from harpia.adapters.cli.commands.project_lifecycle import (
    register_project_lifecycle,
)
from harpia.adapters.cli.commands.reconcile import register_reconcile
from harpia.adapters.cli.commands.root import (
    CliStartup,
    LifecycleGroup,
    command_group,
    version,
)
from harpia.adapters.cli.commands.system_one import register_systemone
from harpia.adapters.cli.commands.worktree import register_worktree

__all__ = ["app", "dev_app", "main"]

app = typer.Typer(
    name="harpia",
    help=(
        "Initialize and manage project-aware agent workflows.\n\n"
        "Example: harpia init\n\n"
        "Exit codes depend on the command; usage errors exit 2. "
        "Some commands may create the managed root and write a startup log."
    ),
    cls=LifecycleGroup,
    no_args_is_help=True,
)


dev_app = typer.Typer(
    help=(
        "Prepare a Harpia contributor checkout.\n\n"
        "Example: harpia dev setup\n\n"
        "Exit 0 on success, 1 on failure, 2 on invalid usage. "
        "Setup writes checkout files; CLI startup may write a managed log."
    )
)
app.add_typer(dev_app, name="dev")

app.callback(invoke_without_command=True)(command_group)
register_project_lifecycle(app, dev_app)
register_project_agents(app)
register_install_lifecycle(app)
register_worktree(app)
register_reconcile(app)
register_models(app)
register_systemone(app)
register_diagnostics(app)
register_harness(app)
app.command("version")(version)


def main() -> None:
    """Run the Harpia CLI."""

    startup = CliStartup()
    try:
        app(obj=startup)
    finally:
        # Root/group help and errors may exit without reaching a command.
        startup.configure()
