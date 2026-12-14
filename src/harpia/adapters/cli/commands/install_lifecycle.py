from __future__ import annotations

import typer


def register_install_lifecycle(app: typer.Typer) -> None:
    app.command("update")(update)
    app.command("uninstall")(uninstall)


def update() -> None:
    """Update the managed runtime from the current Harpia checkout."""

    from harpia.install.updater import main as update_main

    raise typer.Exit(code=update_main())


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
