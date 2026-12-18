"""Terminal command for the single global System One configuration."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Annotated

import click
import typer

from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import SetSystemOneRequest
from harpia.engine.use_cases.set_system_one import (
    SystemOneError,
    SystemOneRollbackIncompleteError,
)
from harpia.install.contracts import validate_model_identifier
from harpia.secret_store import read_secret_input


class TerminalSystemOneInteraction:
    """Typer presenter and protected-secret input boundary."""

    def choose(self, message: str, options: Sequence[str]) -> str:
        opts = tuple(options)
        typer.echo(message)
        for index, option in enumerate(opts, start=1):
            typer.echo(f"  {index}. {option}")
        answer = str(typer.prompt("Choose an option")).strip()
        try:
            number = int(answer)
        except ValueError:
            raise SystemOneError(f"Invalid selection; choose 1-{len(opts)}") from None
        if not 1 <= number <= len(opts):
            raise SystemOneError(f"Invalid selection; choose 1-{len(opts)}")
        return opts[number - 1]

    def confirm(self, message: str) -> bool:
        return bool(typer.confirm(message, default=False))

    def text(self, message: str, default: str | None = None) -> str:
        return str(typer.prompt(message, default=default or ""))

    def inform(self, message: str) -> None:
        typer.echo(message)

    def read_secret(self, prompt: str) -> str:
        return read_secret_input(prompt)


def register_systemone(app: typer.Typer) -> None:
    systemone = typer.Typer(
        help=(
            "Configure the single global System One provider.\n\n"
            "Example: harpia systemone set --provider ollaya --model winnow:e4b\n\n"
            "Successful changes write the global configuration; CLI startup "
            "may write a managed log. Exit 0 on success, 1 on failure, "
            "2 for invalid usage. Provider and model options may each appear once."
        )
    )
    app.add_typer(systemone, name="systemone")
    systemone.command("set")(set_systemone)


def set_systemone(
    provider: Annotated[
        list[str] | None,
        typer.Option(
            "--provider",
            help=(
                "Select provider: ollaya, jev, or none. "
                "Omit for interactive selection."
            ),
        ),
    ] = None,
    model: Annotated[
        list[str] | None,
        typer.Option(
            "--model",
            help=(
                "Model to configure. Alone, updates only the model "
                "for the current provider."
            ),
        ),
    ] = None,
    credential: Annotated[
        bool,
        typer.Option(
            "--credential",
            help=(
                "Prompt for a new Jev credential through protected "
                "input (never an argument)."
            ),
        ),
    ] = False,
) -> None:
    """Set the global System One provider, model, and/or Jev credential.

    Example: harpia systemone set --provider jev --model jev:model

    Exit 0 on success, 1 on failure, 2 for invalid usage. A successful
    change may require restarting an MCP session to take effect.
    """
    if provider and len(provider) > 1:
        raise typer.BadParameter("--provider may only be specified once.")
    if model and len(model) > 1:
        raise typer.BadParameter("--model may only be specified once.")
    selected_provider = provider[0] if provider else None
    selected_model = model[0] if model else None
    if selected_provider is not None and selected_provider not in {
        "ollaya", "jev", "none"
    }:
        raise typer.BadParameter("Provider must be ollaya, jev, or none.")
    if selected_model is not None:
        try:
            validate_model_identifier(selected_model)
        except ValueError:
            raise typer.BadParameter("Model must be a non-empty identifier.") from None
    if selected_provider == "none" and (selected_model is not None or credential):
        raise typer.BadParameter(
            "Provider none cannot be combined with a model or credential."
        )
    if selected_provider == "ollaya" and credential:
        raise typer.BadParameter("A credential update is only available for Jev.")
    request = SetSystemOneRequest(
        provider=selected_provider,  # type: ignore[arg-type]
        model=selected_model,
        credential=credential,
        interaction=TerminalSystemOneInteraction(),
    )
    try:
        result = dispatch(request)
    except SystemOneRollbackIncompleteError:
        typer.echo(
            "System One update was incomplete; "
            "recovery of the previous configuration or credential may be required.",
            err=True,
        )
        raise typer.Exit(1) from None
    except SystemOneError as exc:
        # A model identifier is caller-controlled and may contain sensitive input.
        message = str(exc)
        if selected_model:
            message = message.replace(selected_model, "[redacted]")
        typer.echo(message, err=True)
        raise typer.Exit(1) from exc
    except (click.Abort, typer.Abort, EOFError, KeyboardInterrupt):
        typer.echo(
            "System One setup was cancelled before any configuration was saved.",
            err=True,
        )
        raise typer.Exit(1) from None
    except Exception:
        typer.echo("Unable to update System One configuration.", err=True)
        raise typer.Exit(1) from None
    endpoint = result.endpoint_url or "none"
    typer.echo(
        f"System One configured: provider={result.provider} "
        f"model={result.model or 'none'} endpoint={endpoint}"
    )
    if result.credential_updated:
        typer.echo("Jev credential updated.")
    if result.changed:
        typer.echo(
            "Note: a successful change may require restarting an MCP "
            "session to take effect."
        )
