"""Harpia's terminal entrypoint.

Terminal syntax is translated here. Application behavior belongs in engine
use cases so MCP and other future adapters can reuse it.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Annotated, Literal

import typer

from harpia import __version__
from harpia.config.global_config import HarnessName
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    ProjectPolicy,
)
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import (
    DevSetupRequest,
    InitializeProjectRequest,
    InitInteraction,
)
from harpia.engine.use_cases.dev_setup import DeveloperSetupError
from harpia.engine.use_cases.initialize_project import InitializationError
from harpia.logging import log_process_start

app = typer.Typer(
    name="harpia",
    help="Initialize and manage project-aware agent workflows.",
    no_args_is_help=True,
)


dev_app = typer.Typer(help="Prepare a Harpia contributor checkout.")
app.add_typer(dev_app, name="dev")


class TerminalDevSetupInteraction:
    """Typer presenter and input boundary for developer setup."""

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        typer.echo(f"Existing {kind} targets will be replaced:")
        for path in paths:
            typer.echo(f"- {path}")
        return typer.confirm(f"Replace these exact {kind} targets?", default=False)

    def inform(self, message: str) -> None:
        typer.echo(message)


class TerminalInitInteraction(InitInteraction):
    """Typer presenter and input boundary for the init use case."""

    _permission_labels = {
        "allow": "allow (a)",
        "approve": "approve (b)",
        "deny": "deny (c)",
    }

    def _choose_permission(
        self, label: str, *, default: Permission, choices: tuple[Permission, ...]
    ) -> Permission:
        typer.echo(f"\n{label}.")
        if not getattr(self, "_permission_meanings_shown", False):
            typer.echo(
                "Permission meanings: allow permits without confirmation; "
                "approve requires confirmation before allowing; deny does not "
                "permit the operation."
            )
            self._permission_meanings_shown = True
        typer.echo(
            "Choices: " + ", ".join(self._permission_labels[item] for item in choices)
        )
        while True:
            answer = (
                str(typer.prompt(f"{label} policy", default=default)).strip().lower()
            )
            if not answer:
                return default
            for choice in choices:
                if (
                    answer == choice
                    or answer == {"allow": "a", "approve": "b", "deny": "c"}[choice]
                ):
                    return choice
            typer.echo(
                "Invalid choice. Valid choices: "
                + ", ".join(self._permission_labels[item] for item in choices)
                + "\n"
            )

    def ask_repository_name(self) -> str:
        return str(typer.prompt("Repository name"))

    def choose_filesystem_outside_read_policy(self) -> Permission:
        return self._choose_permission(
            "Outside-repository filesystem read access",
            default="approve",
            choices=("allow", "approve", "deny"),
        )

    def choose_filesystem_outside_write_policy(self) -> Permission:
        return self._choose_permission(
            "Outside-repository filesystem write access",
            default="approve",
            choices=("allow", "approve", "deny"),
        )

    def choose_git_policy(self) -> GitPolicy:
        typer.echo("\nGit policy covers repository operations.")
        local_mutations = self._choose_permission(
            "Git local mutations", default="allow", choices=("allow", "approve", "deny")
        )
        remote_writes = self._choose_permission(
            "Git remote writes", default="deny", choices=("allow", "approve", "deny")
        )
        destructive = self._choose_permission(
            "Git destructive operations",
            default="deny",
            choices=("allow", "approve", "deny"),
        )
        worktree = self._choose_permission(
            "Git worktree operations",
            default="deny",
            choices=("allow", "approve", "deny"),
        )
        return GitPolicy(
            local_mutations=local_mutations,
            remote_writes=remote_writes,
            destructive=destructive,
            worktree=worktree,
        )

    def choose_docker_policy(self) -> DockerPolicy:
        typer.echo(
            "\nBasic Docker inspection is allowed. All non-privileged Docker "
            "operations require confirmation; privileged operations are denied."
        )
        return DockerPolicy()

    def choose_network_policy(self) -> Literal["allow", "approve", "deny"]:
        return self._choose_permission(
            "Network access covers outbound network operations",
            default="allow",
            choices=("allow", "approve", "deny"),
        )

    def choose_secrets_policy(self) -> Permission:
        # Secrets access follows the permissive project-policy default.
        return "allow"

    def confirm_derived_instance(
        self, family_name: str, master_locator: str | None, known_instances: int
    ) -> bool:
        if master_locator is not None:
            typer.echo(
                f"A project family named '{family_name}' is already known "
                f"(master at {master_locator}, {known_instances} known "
                "instance(s))."
            )
        else:
            typer.echo(
                f"A project family named '{family_name}' is already known "
                f"({known_instances} known instance(s); master location is "
                "not known)."
            )
        typer.echo(
            "Yes creates this folder as a derived worktree instance of that family."
        )
        typer.echo("No cancels initialization and writes nothing.")
        return typer.confirm(
            "Is this folder a derived worktree instance of that family?",
            default=False,
        )

    def confirm_policy(self, policy: ProjectPolicy) -> bool:
        typer.echo("\nSelected repository policy:")

        def present(field: str, value: object, description: str) -> None:
            typer.echo(f"- {field}: {value} — {description}")

        present("preset", policy.preset, "repository permission preset")
        present(
            "filesystem_outside_read",
            policy.filesystem_outside_read,
            "outside-repository reads; repository-relative reads are allow",
        )
        present(
            "filesystem_outside_write",
            policy.filesystem_outside_write,
            "outside-repository writes; repository-relative writes are allow",
        )
        present("shell", policy.shell, "normal project commands and tests are allow")
        present(
            "git.inspection", policy.git.inspection, "Git status and history inspection"
        )
        present("git.local_mutations", policy.git.local_mutations, "local Git changes")
        present(
            "git.remote_writes",
            policy.git.remote_writes,
            "writes to remote repositories",
        )
        present("git.destructive", policy.git.destructive, "destructive Git operations")
        present("git.worktree", policy.git.worktree, "Git worktree operations")
        present("docker.inspection", policy.docker.inspection, "Docker inspection")
        present(
            "docker.builds_and_runs",
            policy.docker.builds_and_runs,
            "Docker builds and runs",
        )
        present(
            "docker.privileged",
            policy.docker.privileged,
            "privileged Docker operations",
        )
        present(
            "docker.host_mounts",
            policy.docker.host_mounts,
            "Docker host mounts requiring confirmation",
        )
        present(
            "docker.destructive",
            policy.docker.destructive,
            "destructive Docker operations requiring confirmation",
        )
        present("network", policy.network, "outbound network operations")
        present("secrets", policy.secrets, "credentials and sensitive values")
        present(
            "direct_agent_installation_access",
            policy.direct_agent_installation_access,
            "direct agent installation access",
        )
        present(
            "harness_mcp_startup", policy.harness_mcp_startup, "harness MCP startup"
        )
        present("subagent_spawning", policy.subagent_spawning, "starting subagents")
        present("mcp_access", policy.mcp_access, "MCP tool access")
        present(
            "unknown_operations",
            policy.unknown_operations,
            "operations without a specific policy",
        )
        typer.echo()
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
        self, harness: HarnessName, configured_models: list[str]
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


_DIAGNOSTIC_PHRASES = {
    "index_corrupt": (
        "the coordination index could not be read (it is corrupt or invalid)"
    ),
    "unsupported_schema_version": (
        "the coordination index uses an unsupported schema version"
    ),
    "index_write_failed": "the coordination index could not be written",
    "identity_family_mismatch": (
        "the index already records this instance under a different family"
    ),
    "identity_role_mismatch": (
        "the index already records this instance with a different role"
    ),
    "second_master_for_family": (
        "the family already has a different master instance"
    ),
}

_CONFLICT_DIAGNOSTICS = (
    "identity_family_mismatch",
    "identity_role_mismatch",
    "second_master_for_family",
)


def _echo_coordination_state(
    registered_message: str,
    coordination: str,
    diagnostic: str | None,
    *,
    retry_on_rerun: bool = False,
) -> None:
    if coordination == "registered":
        typer.echo(registered_message)
        return
    phrase = _DIAGNOSTIC_PHRASES.get(
        diagnostic or "", "coordination registration did not complete"
    )
    if coordination == "unavailable":
        next_step = (
            "repair or remove the coordination index; rerunning dev setup "
            "will retry coordination"
            if retry_on_rerun
            else "repair or remove the coordination index; this instance "
            "will not be registered automatically"
        )
    elif diagnostic == "index_write_failed":
        next_step = (
            "make the coordination index location writable; rerunning dev "
            "setup will retry coordination"
            if retry_on_rerun
            else "make the coordination index location writable; this "
            "instance will not be registered automatically"
        )
    elif diagnostic in _CONFLICT_DIAGNOSTICS:
        next_step = (
            "reconcile this instance with the coordination index manually; "
            "the instance will not be adopted automatically"
        )
    else:
        next_step = (
            "reconcile the instance copies manually; the instance will not "
            "be adopted automatically"
        )
    detail = f" [{diagnostic}]" if diagnostic else ""
    typer.echo(
        f"The local result is valid and usable; central coordination is "
        f"{coordination}: {phrase}{detail}. Next step: {next_step}."
    )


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


@dev_app.command("setup")
def dev_setup() -> None:
    """Prepare the invocation directory as a Harpia contributor checkout."""

    try:
        result = dispatch(
            DevSetupRequest(
                project_root=Path.cwd(),
                interaction=TerminalDevSetupInteraction(),
            )
        )
    except DeveloperSetupError as exc:
        typer.echo(f"Developer setup failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"Prepared Harpia contributor checkout at {result.address}")
    _echo_coordination_state(
        f"Registered project with Harpia core ({len(result.agent_ids)} curated agents, "
        f"{len(result.skill_ids)} skills).",
        result.coordination,
        result.coordination_diagnostic,
        retry_on_rerun=True,
    )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing Harpia target: {path}")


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
    _echo_coordination_state(
        f"Registered project with Harpia core ({len(result.project.agents)} agent(s)).",
        result.coordination,
        result.coordination_diagnostic,
        retry_on_rerun=False,
    )
    if result.adoption_mode:
        typer.echo(
            "Repository adoption is not implemented; only the inert adopter "
            "placeholder was materialized."
        )
    for path in result.preserved_files:
        typer.echo(f"Preserved existing planner target: {path}")


@app.command("update")
def update() -> None:
    """Update the managed runtime from the current Harpia checkout."""

    from harpia.install.updater import main as update_main

    raise typer.Exit(code=update_main())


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


class TerminalWorktreeInteraction:
    """CLI confirmation for the exact resolved worktree target."""

    def confirm_target(self, target: Path) -> bool:
        typer.echo(f"Worktree target: {target}")
        return typer.confirm("Create this Git worktree?", default=False)


@app.command("worktree")
def create_worktree_cli(
    branch: Annotated[str, typer.Option(..., "--branch", help="Local branch name.")],
    mode: Annotated[
        Literal["new", "existing"],
        typer.Option(..., "--mode", help="Branch mode: new or existing."),
    ],
    source: Annotated[
        Path, typer.Option("--source", help="Source Git worktree.")
    ] = Path("."),
    path: Annotated[
        Path | None, typer.Option("--path", help="Optional worktree destination.")
    ] = None,
) -> None:
    """Create a Git worktree after confirming the resolved destination."""
    from harpia.engine.requests import CreateWorktreeRequest
    from harpia.engine.use_cases.create_worktree import WorktreeError

    try:
        result = dispatch(
            CreateWorktreeRequest(
                source_path=source,
                branch_name=branch,
                branch_mode=mode,
                target_path=path,
                interaction=TerminalWorktreeInteraction(),
            )
        )
    except WorktreeError as exc:
        typer.echo(f"Worktree creation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        f"Created worktree at {result.target_path} on branch {result.branch_name}"
    )
