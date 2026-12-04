"""Harpia's terminal entrypoint.

Terminal syntax is translated here. Application behavior belongs in engine
use cases so MCP and other future adapters can reuse it.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Literal, cast

import typer

from harpia import __version__
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    ProjectPolicy,
)
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import InitializeProjectRequest, InitInteraction
from harpia.engine.use_cases.initialize_project import InitializationError
from harpia.logging import log_process_start

app = typer.Typer(
    name="harpia",
    help="Initialize and manage project-aware agent workflows.",
    no_args_is_help=True,
)


class TerminalInitInteraction(InitInteraction):
    """Typer presenter and input boundary for the init use case."""

    def ask_repository_name(self) -> str:
        return str(typer.prompt("Repository name"))

    def choose_filesystem_policy(self) -> Literal["allow"]:
        typer.echo("Filesystem capability group: project files are allowed.")
        return cast(
            Literal["allow"],
            str(typer.prompt("Filesystem policy", default="allow")).strip(),
        )

    def choose_shell_policy(self) -> Literal["allow"]:
        typer.echo("Shell capability group: shell operations are allowed.")
        return cast(
            Literal["allow"],
            str(typer.prompt("Shell policy", default="allow")).strip(),
        )

    def choose_git_policy(self) -> GitPolicy:
        typer.echo("Git capability group: choose each repository-specific operation.")
        local_mutations = str(
            typer.prompt("Git local mutations policy", default="allow")
        ).strip()
        remote_writes = str(
            typer.prompt("Git remote writes policy", default="deny")
        ).strip()
        destructive = str(
            typer.prompt("Git destructive policy", default="deny")
        ).strip()
        worktree = str(typer.prompt("Git worktree policy", default="deny")).strip()
        return GitPolicy(
            local_mutations=cast(Permission, local_mutations),
            remote_writes=cast(Permission, remote_writes),
            destructive=cast(Permission, destructive),
            worktree=cast(Permission, worktree),
        )

    def choose_docker_policy(self) -> DockerPolicy:
        typer.echo(
            "Docker capability group: inspection is allowed; privileged, "
            "host-mounted, and destructive operations are denied."
        )
        builds_and_runs = str(
            typer.prompt("Docker build/run policy", default="approve")
        ).strip()
        return DockerPolicy(builds_and_runs=cast(Literal["approve"], builds_and_runs))

    def choose_network_policy(self) -> Literal["allow", "approve", "deny"]:
        return cast(
            Literal["allow", "approve", "deny"],
            str(typer.prompt("Network policy", default="allow")).strip(),
        )

    def choose_secrets_policy(self) -> Literal["deny"]:
        typer.echo("Secrets capability group: access is denied by default.")
        return cast(
            Literal["deny"],
            str(typer.prompt("Secrets policy", default="deny")).strip(),
        )

    def confirm_policy(self, policy: ProjectPolicy) -> bool:
        typer.echo("Selected repository policy:")
        typer.echo(f"- preset: {policy.preset}")
        typer.echo(f"- filesystem: {policy.filesystem}")
        typer.echo(f"- shell: {policy.shell}")
        typer.echo(f"- git.inspection: {policy.git.inspection}")
        typer.echo(f"- git.local_mutations: {policy.git.local_mutations}")
        typer.echo(f"- git.remote_writes: {policy.git.remote_writes}")
        typer.echo(f"- git.destructive: {policy.git.destructive}")
        typer.echo(f"- git.worktree: {policy.git.worktree}")
        typer.echo(f"- docker.inspection: {policy.docker.inspection}")
        typer.echo(f"- docker.builds_and_runs: {policy.docker.builds_and_runs}")
        typer.echo(f"- docker.privileged: {policy.docker.privileged}")
        typer.echo(f"- docker.host_mounts: {policy.docker.host_mounts}")
        typer.echo(f"- docker.destructive: {policy.docker.destructive}")
        typer.echo(f"- network: {policy.network}")
        typer.echo(f"- secrets: {policy.secrets}")
        typer.echo(
            "- direct_agent_installation_access: "
            f"{policy.direct_agent_installation_access}"
        )
        typer.echo(f"- harness_mcp_startup: {policy.harness_mcp_startup}")
        typer.echo(f"- subagent_spawning: {policy.subagent_spawning}")
        typer.echo(f"- mcp_access: {policy.mcp_access}")
        typer.echo(f"- unknown_operations: {policy.unknown_operations}")
        return typer.confirm(
            "Confirm this repository policy before writing?", default=False
        )

    def inform(self, message: str) -> None:
        typer.echo(message)

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        typer.echo(f"Existing {kind} targets will be replaced:")
        for path in paths:
            typer.echo(f"- {path}")
        return typer.confirm(f"Replace these exact {kind} targets?", default=False)

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool:
        typer.echo("Planner policy degradations:")
        for degradation in degradations:
            typer.echo(f"- {degradation}")
        return typer.confirm(
            "Continue with these explicit degradations?", default=False
        )

    def choose_agents(
        self, harness: str, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        if len(configured_models) == 1:
            selected = [
                AgentModelDeclaration(agent=harness, model=configured_models[0])
            ]
            if typer.confirm("Add a second project agent/model?", default=False):
                model = typer.prompt("Second agent model")
                selected.append(AgentModelDeclaration(agent=harness, model=model))
            return selected
        if len(configured_models) == 2:
            if typer.confirm("Keep the two configured project agents?", default=True):
                return [
                    AgentModelDeclaration(agent=harness, model=model)
                    for model in configured_models
                ]
            return [
                AgentModelDeclaration(
                    agent=harness, model=typer.prompt("First agent model")
                ),
                AgentModelDeclaration(
                    agent=harness, model=typer.prompt("Second agent model")
                ),
            ]
        model = typer.prompt("Project agent model")
        return [AgentModelDeclaration(agent=harness, model=model)]


@app.callback(invoke_without_command=True)
def command_group(
    context: typer.Context,
    show_version: bool = typer.Option(
        False,
        "--version",
        help="Show the installed Harpia version.",
        is_eager=True,
    ),
) -> None:
    """Manage Harpia projects and agent libraries."""

    command = context.invoked_subcommand or ("version" if show_version else "help")
    log_process_start(logging.getLogger("harpia"), "CLI", command=command)
    if show_version:
        typer.echo(__version__)
        raise typer.Exit()
    if context.invoked_subcommand is None:
        typer.echo(context.get_help())


@app.command("init")
def init() -> None:
    """Initialize the invocation directory as an initial Harpia project."""

    try:
        result = dispatch(
            InitializeProjectRequest(
                project_root=Path.cwd(), interaction=TerminalInitInteraction()
            )
        )
    except InitializationError as exc:
        typer.echo(f"Initialization failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Initialized {result.project.project.name} at {result.address}")
    typer.echo(
        f"Registered project with Harpia core ({len(result.project.agents)} agent(s))."
    )
    if result.adoption_mode:
        typer.echo(
            "Repository adoption is not implemented; only the inert adopter "
            "placeholder was materialized."
        )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing planner target: {path}")


@app.command("uninstall")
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


def main() -> None:
    """Run the Harpia CLI."""

    from harpia.logging import configure_logging

    configure_logging()
    app()
