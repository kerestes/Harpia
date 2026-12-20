from __future__ import annotations

import typer


def register_install_lifecycle(app: typer.Typer) -> None:
    app.command("update")(update)
    app.command("uninstall")(uninstall)


def update(
    dev: bool = typer.Option(
        False,
        "--dev",
        help="Update from the exact Harpia checkout in the current directory.",
    ),
) -> None:
    """Update the managed runtime from the latest stable release.

    Example: harpia update --dev

    Bare update uses the latest eligible stable release. ``--dev`` uses the
    exact Harpia checkout in the current directory. Exit 0 on success, 1 on
    failure.
    CLI startup may write a managed log.
    """

    from harpia.install.updater import main as update_main

    raise typer.Exit(code=update_main(dev=True) if dev else update_main())


def uninstall(
    apply: bool = typer.Option(
        False, "--apply", help="Confirm and apply disposable managed-root removal."
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Preview removal without applying it."
    ),
) -> None:
    """Preview or remove the disposable Harpia installation.

    Example: harpia uninstall --dry-run

    Preview does not remove artifacts; CLI startup may create the managed root
    and write a log. Apply asks for confirmation. The managed root, including
    Harpia's global config.yml, is removed; global reviewer and decider model
    settings are removed with it. Projects, credentials, external model artifacts
    and unrelated harness settings are preserved.
    Exit 0 on success, 1 on failure or refusal, 2 for invalid mode.
    """
    if apply == dry_run:
        typer.echo("Choose exactly one of --dry-run or --apply.")
        raise typer.Exit(code=2)
    from harpia.install.uninstaller import main as uninstall_main

    raise typer.Exit(code=uninstall_main(["--apply" if apply else "--dry-run"]))
