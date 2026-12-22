"""Terminal commands for reviewer-model configuration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

import typer

from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import ChangeModelsRequest, ShowModelsRequest
from harpia.engine.use_cases.model_configuration import ModelRollbackIncompleteError


def register_models(app: typer.Typer) -> None:
    models = typer.Typer(
        help=(
            "Inspect and configure reviewer models.\n\n"
            "Example: harpia models show\n\n"
            "Changes can write configuration; CLI startup may write a managed log. "
            "Exit 0 on success, 1 on failure, 2 for invalid usage."
        )
    )
    app.add_typer(models, name="models")
    models.command("show")(show)
    models.command("set")(set_models)
    models.command("clear")(clear)


def _safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_safe(item) for item in value]
    if not isinstance(value, str):
        return value
    if value.lower().startswith(("http://", "https://")):
        return _safe_endpoint(value)
    return value


def _safe_endpoint(endpoint: str) -> str:
    """Show an origin, marking all potentially sensitive URL components."""
    try:
        parsed = urlsplit(endpoint)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return "[redacted]"
        port = f":{parsed.port}" if parsed.port is not None else ""
        host = parsed.hostname
        if ":" in host:
            host = f"[{host}]"
        origin = f"{parsed.scheme}://{host}{port}"
        if (
            "@" in parsed.netloc
            or parsed.path not in ("", "/")
            or "?" in endpoint
            or "#" in endpoint
        ):
            return origin + "/[redacted]"
        return origin + parsed.path
    except ValueError:
        return "[redacted]"


def _scope(
    global_scope: bool, local_scope: bool
) -> Literal["global", "local"]:
    if global_scope == local_scope:
        raise typer.BadParameter("Choose exactly one of --global or --local.")
    return "global" if global_scope else "local"


def _failure(exc: Exception) -> None:
    # Never echo exception text, which may contain input or config data.
    if "model preferences must be non-empty identifiers" in str(exc):
        typer.echo("model preferences must be non-empty identifiers", err=True)
    else:
        typer.echo("Unable to process model configuration.", err=True)
    raise typer.Exit(1) from exc


def show(
    json_output: Annotated[bool, typer.Option("--json")] = False,
    global_scope: Annotated[bool, typer.Option("--global")] = False,
    local_scope: Annotated[bool, typer.Option("--local")] = False,
) -> None:
    """Display live reviewer assignments and read-only System One settings.

    Example: harpia models show --json

    Use models set with one or two positional identifiers or repeat --model;
    one is shared, while two are assigned to reviewers in order.

    Reads configuration; CLI startup may write a managed log.
    Exit 0 on success, 1 on failure, 2 for invalid usage.
    """
    try:
        result = dispatch(ShowModelsRequest(Path.cwd(), global_scope or local_scope))
    except (ValueError, OSError) as exc:
        _failure(exc)
    if global_scope and not local_scope:
        result.pop("local", None)
    if local_scope and not global_scope:
        result.pop("global", None)
    endpoint = result["decider"]["endpoint"]
    result = _safe(result)
    if endpoint is not None:
        result["decider"]["endpoint"] = _safe_endpoint(endpoint)
    if json_output:
        typer.echo(json.dumps(result))
        return
    harness = result["harness"]
    harness_label = (
        ", ".join(harness["compatible"]) if isinstance(harness, dict) else str(harness)
    )
    typer.echo(
        f"Reviewer models ({harness_label or 'no compatible harness'}): "
        f"{result['semantics']}"
    )
    for slot in result["reviewers"]:
        typer.echo(
            f"- {slot['agent_id']}: {slot['model'] or 'none'} "
            f"({slot['source']}; materialized: {slot['materialized_status']})"
        )
    if result["materialized_drift"]:
        typer.echo(
            "Drift: inspect and update the native reviewer model fields manually."
        )
    typer.echo("System One (read-only): " + json.dumps(result["decider"]))
    for key in ("global", "local"):
        if key in result:
            typer.echo(f"{key}: {json.dumps(result[key])}")


def _change(
    scope: Literal["global", "local"], values: tuple[str, ...], dry_run: bool
) -> None:
    try:
        result = dispatch(ChangeModelsRequest(Path.cwd(), scope, values, dry_run))
    except ModelRollbackIncompleteError as exc:
        typer.echo("Model configuration rollback incomplete.", err=True)
        if exc.recovery_paths:
            typer.echo("Recovery paths: " + json.dumps(exc.recovery_paths), err=True)
        raise typer.Exit(1) from exc
    except (ValueError, OSError, RuntimeError) as exc:
        _failure(exc)
    safe = _safe(result)
    typer.echo(f"{'Preview' if dry_run else 'Updated'} {scope} reviewer models:")
    typer.echo("- " + json.dumps(safe["before"]))
    typer.echo("+ " + json.dumps(safe["after"]))


def set_models(
    models: Annotated[list[str] | None, typer.Argument()] = None,
    model: Annotated[list[str] | None, typer.Option("--model")] = None,
    global_scope: Annotated[bool, typer.Option("--global")] = False,
    local_scope: Annotated[bool, typer.Option("--local")] = False,
    dry_run: Annotated[bool, typer.Option("--dry-run")] = False,
) -> None:
    """Set one or two reviewer models.

    Example: harpia models set --global --model provider/first --model provider/second

    Supply one or two ordered identifiers as positional arguments or repeated
    --model options, not both. One model is shared by both reviewers.

    Writes the selected scope unless --dry-run; does not rematerialize agents.
    CLI startup may write a managed log. Exit 0 on success, 1 on failure,
    2 for invalid usage.
    """
    scope = _scope(global_scope, local_scope)
    if models and model:
        raise typer.BadParameter("Do not mix positional models and --model.")
    values = models or model or []
    if not 1 <= len(values) <= 2:
        raise typer.BadParameter("Set requires one or two model identifiers.")
    _change(scope, tuple(values), dry_run)


def clear(
    global_scope: Annotated[bool, typer.Option("--global")] = False,
    local_scope: Annotated[bool, typer.Option("--local")] = False,
    dry_run: Annotated[bool, typer.Option("--dry-run")] = False,
) -> None:
    """Clear reviewer models in one scope.

    Example: harpia models clear --local --dry-run

    Writes the selected scope unless --dry-run; does not rematerialize agents.
    CLI startup may write a managed log. Exit 0 on success, 1 on failure,
    2 for invalid usage.
    """
    _change(_scope(global_scope, local_scope), (), dry_run)
