from __future__ import annotations

import typer

from harpia.adapters.cli.commands.project_lifecycle.dev_setup import dev_setup
from harpia.adapters.cli.commands.project_lifecycle.init import init

__all__ = ["register_project_lifecycle"]


def register_project_lifecycle(app: typer.Typer, dev_app: typer.Typer) -> None:
    dev_app.command("setup")(dev_setup)
    app.command("init")(init)
