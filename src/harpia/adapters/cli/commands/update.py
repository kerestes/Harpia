from __future__ import annotations

import typer


def update() -> None:
    """Update the managed runtime from the current Harpia checkout."""

    from harpia.install.updater import main as update_main

    raise typer.Exit(code=update_main())
