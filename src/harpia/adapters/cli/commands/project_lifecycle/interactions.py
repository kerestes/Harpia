from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

import typer

from harpia.adapters.cli.commands.models import _safe
from harpia.adapters.cli.shared.presentation import build_console, render_section
from harpia.agents.reviewer_models import resolve_reviewer_model_assignment
from harpia.config.global_config import HarnessName
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    ProjectPolicy,
)
from harpia.engine.requests import InitInteraction, SystemOneInteraction


def _confirm_replacement(kind: str, paths: tuple[Path, ...]) -> bool:
    typer.echo(f"Existing {kind} targets will be replaced:")
    for path in paths:
        typer.echo(f"- {path}")
    return typer.confirm(f"Replace these exact {kind} targets?", default=False)


def _choose_harness(harnesses: tuple[HarnessName, ...]) -> HarnessName:
    typer.echo("Select the registered project harness:")
    for index, harness in enumerate(harnesses, start=1):
        typer.echo(f"  {index}. {harness}")
    while True:
        answer = str(typer.prompt("Harness", default="1")).strip()
        try:
            index = int(answer)
        except ValueError:
            typer.echo(
                f"Invalid harness selection. Enter a number from 1 to {len(harnesses)}."
            )
            continue
        if not 1 <= index <= len(harnesses):
            typer.echo(
                f"Invalid harness selection. Enter a number from 1 to {len(harnesses)}."
            )
            continue
        return harnesses[index - 1]


def _choose_project_model(prompt: str, harness: HarnessName) -> AgentModelDeclaration:
    while True:
        value = str(typer.prompt(prompt)).strip()
        try:
            return AgentModelDeclaration(agent=harness, model=value)
        except ValueError:
            typer.echo(
                "Invalid project-local model. Enter a non-empty identifier "
                "without whitespace."
            )


_REVIEWER_PAIR_INTRO = (
    "The reviewer pair (reviewer and reviewer-2) uses the project-local "
    "models selected here."
)
_REVIEWER_PAIR_SEMANTICS = (
    "One model is shared by both reviewers: there is no cross-family "
    "independence. Two distinct models make the reviewers independent."
)


class TerminalDevSetupInteraction:
    """Typer presenter and input boundary for developer setup."""

    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName:
        return _choose_harness(harnesses)

    def confirm_system_one(self, message: str) -> bool:
        return typer.confirm(message, default=False)

    def system_one_interaction(self) -> SystemOneInteraction:
        from harpia.adapters.cli.commands.system_one import TerminalSystemOneInteraction

        return TerminalSystemOneInteraction()

    def choose_agents(
        self, harness: HarnessName, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        if len(configured_models) == 1:
            # Keep the configured suggestion and frame the second-model
            # question in reviewer-pair terms.
            typer.echo(_REVIEWER_PAIR_INTRO)
            selected = [
                AgentModelDeclaration(agent=harness, model=configured_models[0])
            ]
            typer.echo(_REVIEWER_PAIR_SEMANTICS)
            if typer.confirm(
                "Use a second distinct model for the reviewer pair?", default=False
            ):
                selected.append(
                    _choose_project_model("Second reviewer-pair model", harness)
                )
            else:
                typer.echo(
                    f"Warning: both reviewers will share the single model "
                    f"{configured_models[0]}; there is no cross-family "
                    "independence."
                )
            return selected
        if len(configured_models) >= 2:
            if typer.confirm("Use the suggested project-local models?", default=True):
                return [
                    AgentModelDeclaration(agent=harness, model=model)
                    for model in configured_models[:2]
                ]
            return [_choose_project_model("Project-local model", harness)]
        # Fresh setup: ask for the first reviewer-pair model, explain the
        # shared versus independent semantics, then ask about a second
        # distinct model explicitly.
        typer.echo(_REVIEWER_PAIR_INTRO)
        first = _choose_project_model("First reviewer-pair model", harness)
        typer.echo(_REVIEWER_PAIR_SEMANTICS)
        if typer.confirm(
            "Choose a second distinct model for the reviewer pair?", default=False
        ):
            return [
                first,
                _choose_project_model("Second reviewer-pair model", harness),
            ]
        return [first]

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        return _confirm_replacement(kind, paths)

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
        typer.echo("Yes creates this folder as a derived instance of that family.")
        typer.echo("No cancels initialization and writes nothing.")
        return typer.confirm(
            "Is this folder a derived instance of that family?",
            default=False,
        )

    def confirm_policy(self, policy: ProjectPolicy) -> bool:
        typer.echo()
        render_section(build_console(), "Project", [("Selected repository policy", "")])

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
        return _confirm_replacement(kind, paths)

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool:
        typer.echo("Planner policy degradations:")
        for degradation in degradations:
            typer.echo(f"- {degradation}")
        return typer.confirm(
            "Continue with these explicit degradations?", default=False
        )

    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName:
        return _choose_harness(harnesses)

    def confirm_system_one(self, message: str) -> bool:
        return typer.confirm(message, default=False)

    def system_one_interaction(self) -> SystemOneInteraction:
        from harpia.adapters.cli.commands.system_one import TerminalSystemOneInteraction

        return TerminalSystemOneInteraction()

    def choose_agents(
        self, harness: HarnessName, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        render_section(build_console(), "Reviewers", [])
        typer.echo(
            "Optional reviewer launch overrides only; developer and architect models "
            "are unchanged. Leave both empty to use global preferences, or the "
            "harness default if none exist. One model is shared by both reviewers; "
            "two are assigned in order."
        )
        typer.echo(
            "Global suggestions (informational only): "
            + json.dumps(_safe(configured_models))
        )
        selected = []
        for label in ("First reviewer model", "Second reviewer model"):
            while True:
                value = str(typer.prompt(label, default="", show_default=False)).strip()
                if not value:
                    break
                try:
                    selected.append(AgentModelDeclaration(agent=harness, model=value))
                    break
                except ValueError:
                    typer.echo(
                        "Invalid project-local model. "
                        "Enter an identifier without whitespace."
                    )
        models = tuple(item.model for item in selected)
        resolved = resolve_reviewer_model_assignment(models, tuple(configured_models))
        typer.echo("Local reviewer choice: " + json.dumps(_safe(list(models))))
        if resolved.source == "none":
            typer.echo("Effective fallback: harness default; no model is passed.")
        else:
            source = (
                "local choice" if resolved.source == "project" else "global preferences"
            )
            behavior = (
                "shared by both reviewers"
                if resolved.semantics == "shared"
                else "assigned in order"
            )
            typer.echo(
                f"Effective reviewer models from {source}: "
                f"{json.dumps(_safe(list(resolved.models)))} ({behavior})."
            )
        return selected
