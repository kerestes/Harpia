"""Terminal adapter for exact-instance project agent updates."""

from __future__ import annotations

from difflib import unified_diff
from pathlib import Path
from typing import Annotated

import typer

from harpia import __version__
from harpia.adapters.cli.commands.root import StartupRoutingGroup, StderrOnlyCommand
from harpia.engine.use_cases.project_agents_update import (
    AgentUpdateItem,
    apply_approved_agent,
    inspect_project_agents,
)


def register_project_agents(app: typer.Typer) -> None:
    project = typer.Typer(
        help="Inspect and manage the local project instance.", cls=StartupRoutingGroup
    )
    agents = typer.Typer(
        help="Manage the project's inventoried native agents.", cls=StartupRoutingGroup
    )
    app.add_typer(project, name="project")
    project.add_typer(agents, name="agents")
    agents.command("update", cls=StderrOnlyCommand)(update_agents_cli)


def _literal(value: object) -> str:
    """Keep printable ASCII; visibly escape other characters and backslashes."""
    return "".join(
        char if char.isascii() and char.isprintable() and char != "\\"
        else ascii(char)[1:-1]
        for char in str(value)
    )


def _diff_lines(text: str) -> list[str]:
    if not text:
        return []
    lines = text.split("\n")
    terminated = lines[-1] == ""
    if terminated:
        lines.pop()
    result = [line + "\n" for line in lines]
    if not terminated:
        result[-1] = result[-1].removesuffix("\n")
    return result


def _show_item(item: AgentUpdateItem, root: Path) -> None:
    target = item.target.relative_to(root)
    typer.echo(f"- {_literal(item.agent_id)}: {item.state} [{_literal(target)}]")
    if item.blocked is not None:
        typer.echo(f"  Blocked: {_literal(item.blocked)}")
    if item.proposed is None or item.state in {"equal", "unsafe/unverifiable"}:
        return
    before = item.current.decode("utf-8") if item.current is not None else ""
    for line in unified_diff(
        _diff_lines(before), _diff_lines(item.proposed),
        fromfile=f"local/{target}" if item.current is not None else "/dev/null",
        tofile=f"installed/{target}",
    ):
        typer.echo(_literal(line.removesuffix("\n")))
        if not line.endswith("\n"):
            typer.echo(r"\ No newline at end of file")


def _confirm_update(action: str) -> bool:
    """Read one response; do not reprompt after invalid input."""
    answer = typer.prompt(
        f"{action} from installed Harpia {__version__}? [y/N]",
        default="",
        show_default=False,
    )
    response = str(answer).strip().lower()
    if response in {"", "n", "no"}:
        return False
    if response in {"y", "yes"}:
        return True
    raise ValueError("Invalid confirmation")


def update_agents_cli(
    check: Annotated[
        bool, typer.Option("--check", help="Inspect without writing project files.")
    ] = False,
    apply: Annotated[
        bool, typer.Option("--apply", help="Ask before writing each eligible agent.")
    ] = False,
) -> None:
    """Compare or update existing inventoried project agents from this installation.

    Unlike `harpia update`, this does not update the Harpia installation.
    Run from the project root or a subdirectory. --check is project-read-only;
    this command does not write a managed log. --apply requires separate
    affirmative confirmation for each replacement or recreation.

    Exit 0 after inspection or apply without errors, 1 for blocked items,
    failed writes or cancelled confirmation, and 2 for invalid usage.
    """
    if check == apply:
        raise typer.BadParameter("Choose exactly one of --check or --apply.")
    try:
        plan = inspect_project_agents(Path.cwd())
    except (OSError, ValueError, RuntimeError) as exc:
        typer.echo(f"Cannot inspect project agents: {_literal(exc)}", err=True)
        raise typer.Exit(1) from exc

    typer.echo(f"Project: {_literal(plan.root)} ({_literal(plan.harness)})")
    typer.echo(f"Current package: installed Harpia {__version__}")
    differing = sum(
        item.eligible and item.state == "different/indeterminate" for item in plan.items
    )
    missing = sum(item.eligible and item.state == "missing" for item in plan.items)
    blocked = sum(item.blocked is not None for item in plan.items)
    typer.echo(f"Eligible differing agents: {differing}")
    typer.echo(f"Eligible missing agents: {missing}")
    typer.echo(f"Blocked agents: {blocked}")
    typer.echo("Differences do not establish prior version, origin, or customization.")
    if apply:
        typer.echo(
            "Replacement may discard local edits. Writes are independent; "
            "expected-byte checks are not a serialized compare-and-swap. "
            "Rollback is bounded, not durable crash recovery."
        )

    failed = bool(blocked)
    stopped = False
    applied = 0
    for item in plan.items:
        _show_item(item, plan.root)
        if not apply:
            continue
        agent_id = _literal(item.agent_id)
        if not item.eligible or stopped:
            typer.echo(f"Preserved: {agent_id} (left as found)")
            continue
        action = (
            f"Recreate missing agent {agent_id}"
            if item.state == "missing"
            else f"Agent differs; replace {agent_id}"
        )
        try:
            approved = _confirm_update(action)
        except ValueError:
            stopped = failed = True
            approved = False
            typer.echo(
                "Confirmation input is invalid; no further agents will be written.",
                err=True,
            )
        except (typer.Abort, EOFError, KeyboardInterrupt):
            stopped = failed = True
            approved = False
            typer.echo("Confirmation cancelled; no further agents will be written.")
        if not approved:
            typer.echo(f"Preserved: {agent_id} (no affirmative confirmation)")
            continue
        outcome = apply_approved_agent(plan, item.agent_id)
        if outcome.failure is not None:
            failed = True
            if outcome.interrupted:
                stopped = True
                typer.echo(
                    f"Interrupted: {agent_id} [{_literal(outcome.path)}]: "
                    f"{_literal(outcome.failure)} No further agents will be written.",
                    err=True,
                )
                typer.echo(
                    "If the interrupted update left a changed definition, "
                    "verify it before restarting the harness.",
                    err=True,
                )
            else:
                typer.echo(f"Failed: {agent_id}: {_literal(outcome.failure)}", err=True)
            for path in outcome.recovery_paths:
                typer.echo(f"Manual recovery: {_literal(path)}", err=True)
        else:
            applied += 1
            typer.echo(f"Applied: {agent_id} [{_literal(outcome.path)}]")

    if apply and applied:
        typer.echo("Restart the harness to load applied agent definitions.")
    if check:
        typer.echo("Check only: no project files written.")
    if failed:
        raise typer.Exit(1)
