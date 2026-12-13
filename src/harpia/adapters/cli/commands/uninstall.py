from __future__ import annotations

import typer


def uninstall(
    apply: bool = typer.Option(
        False, "--apply", help="Confirm and apply safe manifest-owned removal."
    ),
) -> None:
    """Plan or apply removal of Harpia-owned installation artifacts."""

    if not apply:
        typer.echo("Use `harpia uninstall --apply` to remove Harpia-owned artifacts.")
        raise typer.Exit(code=2)
    from harpia.install.uninstaller import main as uninstall_main

    raise typer.Exit(code=uninstall_main(["--apply"]))
