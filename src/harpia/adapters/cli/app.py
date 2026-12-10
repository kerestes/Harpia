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
    ReconcileInstancesRequest,
)
from harpia.engine.use_cases.dev_setup import DeveloperSetupError
from harpia.engine.use_cases.initialize_project import InitializationError
from harpia.engine.use_cases.reconcile_instances import (
    ReconcileInstancesError,
    ReconcileInstancesResult,
)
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
        self, family_name: str, parent_locator: str | None, known_instances: int
    ) -> bool:
        if parent_locator is not None:
            typer.echo(
                f"A project family named '{family_name}' is already known "
                f"({known_instances} known instance(s)). This folder would "
                f"be derived from the newest known instance at {parent_locator}."
            )
        else:
            typer.echo(
                f"A project family named '{family_name}' is already known "
                f"({known_instances} known instance(s); newest instance "
                "location is not known)."
            )
        typer.echo(
            "Yes creates this folder as a derived instance of that family."
        )
        typer.echo("No cancels initialization and writes nothing.")
        return typer.confirm(
            "Is this folder a derived instance of that family?",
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
    "edge_updated": (
        "the coordination index recorded a different parent instance; "
        "it was updated from the local identity"
    ),
    "locator_healed": (
        "the coordination index pointed at this instance's previous "
        "location; it was updated to the current location"
    ),
}

_CONFLICT_DIAGNOSTICS = ("identity_family_mismatch",)


def _echo_coordination_state(
    registered_message: str,
    coordination: str,
    diagnostic: str | None,
    *,
    retry_on_rerun: bool = False,
    locator_healed: bool = False,
    previous_derived_from_instance_id: str | None = None,
    new_derived_from_instance_id: str | None = None,
) -> None:
    if coordination == "registered":
        typer.echo(registered_message)
        if locator_healed or diagnostic == "locator_healed":
            phrase = _DIAGNOSTIC_PHRASES["locator_healed"]
            typer.echo(f"Coordination healing: {phrase} [locator_healed].")
        if diagnostic == "edge_updated":
            phrase = _DIAGNOSTIC_PHRASES["edge_updated"]
            typer.echo(
                f"Coordination healing: {phrase} "
                f"(parent {previous_derived_from_instance_id or 'none'} -> "
                f"{new_derived_from_instance_id or 'none'}) [edge_updated]."
            )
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


def _short_id(value: str) -> str:
    return f"{value[:12]}..." if len(value) > 12 else value


def _parent_label(value: str | None) -> str:
    return value or "none"


def _echo_reconcile_result(
    result: ReconcileInstancesResult, *, check: bool
) -> bool:
    """Print one line per entry; return True when divergence remains."""

    report = result.report
    healings_by_instance = {
        healing.instance_id: healing for healing in result.applied_healings
    }
    failures_by_instance = {
        failure.instance_id: failure for failure in result.failed_healings
    }
    typer.echo(
        "Reconcile check (no changes written)" if check else "Reconcile applied"
    )
    if report.state == "ok":
        typer.echo("Coordination index: ok")
    elif report.state == "missing":
        typer.echo(
            "Coordination index: missing (no instances are registered yet)"
        )
    else:
        phrase = _DIAGNOSTIC_PHRASES.get(
            report.diagnostic or "",
            "coordination registration did not complete",
        )
        detail = f" [{report.diagnostic}]" if report.diagnostic else ""
        typer.echo(
            f"Coordination index unavailable{detail}: {phrase}; "
            "nothing can be healed while the index is unavailable. "
            "Next step: repair or remove the coordination index."
        )
    for entry in report.entries:
        typer.echo(
            f"- {_short_id(entry.family_id)}/{_short_id(entry.instance_id)}:"
            f" {entry.category}"
        )
        healing = healings_by_instance.get(entry.instance_id)
        if healing is not None:
            if healing.locator_healed:
                typer.echo(
                    f"  locator healed: {healing.previous_locator} -> "
                    f"{healing.new_locator}"
                )
            if healing.edge_healed:
                typer.echo(
                    f"  parent healed: "
                    f"{_parent_label(healing.previous_derived_from_instance_id)}"
                    f" -> {_parent_label(healing.new_derived_from_instance_id)}"
                )
        failure = failures_by_instance.get(entry.instance_id)
        if failure is not None:
            typer.echo(
                f"  healing failed [{failure.diagnostic or failure.outcome}]"
            )
        if (
            entry.indexed_family_id is not None
            and entry.local_family_ids
            and set(entry.local_family_ids) != {entry.indexed_family_id}
        ):
            typer.echo(
                f"  family mismatch: indexed family "
                f"{entry.indexed_family_id}; local family "
                f"{', '.join(entry.local_family_ids)} (left unchanged)"
            )
        if entry.edge_status == "divergent":
            suffix = "" if check else " (not healed)"
            indexed_parent = _parent_label(
                entry.indexed_derived_from_instance_id
            )
            if len(entry.local_locators) > 1:
                for locator, local_parent in zip(
                    entry.local_locators,
                    entry.local_derived_from_instance_ids,
                    strict=True,
                ):
                    typer.echo(
                        f"  edge divergent: {locator} local parent "
                        f"{_parent_label(local_parent)} "
                        f"(indexed parent {indexed_parent}){suffix}"
                    )
            else:
                typer.echo(
                    f"  edge divergent: indexed parent "
                    f"{indexed_parent}"
                    f" -> local parent "
                    f"{_parent_label(entry.local_derived_from_instance_id)}"
                    f"{suffix}"
                )
        if entry.category == "duplicate":
            typer.echo(
                f"  live locators: {', '.join(entry.local_locators)}; "
                f"indexed locator: {entry.indexed_locator}; "
                f"left unchanged — resolve copies manually"
            )
        elif entry.category == "moved":
            typer.echo(
                f"  indexed locator: {entry.indexed_locator}; "
                f"local locator: {', '.join(entry.local_locators)}"
            )
        elif entry.category == "stale":
            typer.echo(
                f"  indexed locator: {entry.indexed_locator}; "
                f"entry retained, not deleted"
            )
        elif entry.category == "pending" and entry.local_locators:
            typer.echo(
                f"  local locator: {', '.join(entry.local_locators)}; "
                f"not registered automatically"
            )
    for anomaly in report.anomalies:
        if anomaly.kind == "cycle":
            members = ", ".join(
                _short_id(member) for member in anomaly.cycle_instance_ids
            )
            typer.echo(f"- anomaly cycle (informational): {members}")
        else:
            typer.echo(
                f"- anomaly orphan (informational): "
                f"{_short_id(anomaly.instance_id)} "
                f"parent {_parent_label(anomaly.parent_instance_id)}"
            )
    return any(
        entry.category != "matched" or entry.edge_status == "divergent"
        for entry in report.entries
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
        locator_healed=result.locator_healed,
        previous_derived_from_instance_id=(
            result.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=result.new_derived_from_instance_id,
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
        locator_healed=result.locator_healed,
        previous_derived_from_instance_id=(
            result.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=result.new_derived_from_instance_id,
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
    prepare: Annotated[
        Literal["none", "recreate", "copy"],
        typer.Option(
            "--prepare",
            help="Harpia preparation: none, recreate, or copy (default: none).",
        ),
    ] = "none",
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
                preparation=prepare,
            )
        )
    except WorktreeError as exc:
        typer.echo(f"Worktree creation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        f"Created worktree at {result.target_path} on branch {result.branch_name}"
    )
    if getattr(result, "preparation", "none") != "none":
        coordination_line = (
            f"Prepared derived instance: family {result.family_id}, "
            f"instance {result.instance_id}, "
            f"derived-from {result.derived_from_instance_id}, "
            f"harness {result.harness}, coordination {result.coordination}"
        )
        if result.coordination_diagnostic is not None:
            coordination_line += (
                f" (diagnostic: {result.coordination_diagnostic})"
            )
        typer.echo(coordination_line)
        typer.echo(f"Created files: {len(result.created_files)}")
        for created_path in result.created_files:
            typer.echo(f"  {created_path}")
        typer.echo(f"Preserved files: {len(result.preserved_files)}")
        for preserved_path in result.preserved_files:
            typer.echo(f"  {preserved_path}")
        typer.echo(f"Skipped files: {len(result.skipped_files)}")
        for skipped_path in result.skipped_files:
            typer.echo(f"  {skipped_path}")


@app.command("reconcile")
def reconcile_cli(
    directory: Annotated[
        Path,
        typer.Argument(
            help="Project directory or subfolder to reconcile (default: current "
            "directory)."
        ),
    ] = Path("."),
    check: Annotated[
        bool,
        typer.Option(
            "--check",
            help="Read-only check: report divergence and exit 1 if any remains.",
        ),
    ] = False,
) -> None:
    """Reconcile the presented instance's family with the coordination index.

    By default, moved locators and divergent derivation edges of
    presented instances are healed from local identity. Pending,
    stale, and duplicate instances are only reported.
    """

    try:
        result = dispatch(
            ReconcileInstancesRequest(directory=directory, apply=not check)
        )
    except ReconcileInstancesError as exc:
        typer.echo(f"Reconciliation failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    if _echo_reconcile_result(result, check=check):
        raise typer.Exit(code=1)
