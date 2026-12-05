"""Bounded native materialization of canonical agents and their role skills."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.config.resources import resource_root
from harpia.permissions import PermissionBoundary
from harpia.scaffolding.writer import ProjectFile, ProjectWriteTransaction
from harpia.skills.materialization import (
    SkillMaterialization,
    materialize_skill_plan,
    plan_skill_materialization,
)

from .loader import AgentLoader
from .planning import ResolvedAgentPlan, resolve_agent_plan


@dataclass(frozen=True)
class ReviewerMaterialization:
    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]
    degradations: tuple[str, ...] = ()


@dataclass(frozen=True)
class DeveloperProfileMaterialization:
    """Native files and typed plans for the approved contributor profile."""

    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]
    plans: tuple[ResolvedAgentPlan, ...]
    degradations: tuple[str, ...] = ()


def _reviewer_source(identifier: str) -> tuple[dict[str, str], str]:
    path = resource_root() / "libraries" / "agents" / f"{identifier}.md"
    try:
        source = path.read_text(encoding="utf-8")
        frontmatter, body = source.split("---", 2)[1:]
        metadata = yaml.safe_load(frontmatter)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        raise ValueError(f"Invalid or unavailable reviewer resource: {path}") from exc
    if not isinstance(metadata, dict) or metadata.get("id") != identifier:
        raise ValueError(f"Reviewer resource identifier must be {identifier!r}.")
    return metadata, body.lstrip()


def _toml_string(value: str) -> str:
    escapes = {
        "\\": "\\\\",
        '"': '\\"',
        "\b": "\\b",
        "\t": "\\t",
        "\n": "\\n",
        "\f": "\\f",
        "\r": "\\r",
    }
    escaped: list[str] = []
    for character in value:
        if character in escapes:
            escaped.append(escapes[character])
        elif ord(character) < 0x20 or ord(character) == 0x7F:
            escaped.append(f"\\u{ord(character):04X}")
        else:
            escaped.append(character)
    return "".join(escaped)


def _yaml_string(value: str) -> str:
    """Serialize an identifier as a YAML scalar while preserving its type."""
    serialized = yaml.safe_dump(value, default_flow_style=True, sort_keys=False).strip()
    return serialized.removesuffix("\n...")


def plan_reviewer_materialization(
    root: Path,
    harness: str,
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    *,
    replace_targets: tuple[Path, ...] = (),
) -> ReviewerMaterialization:
    """Build a root-contained, no-overwrite native reviewer plan."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    models = project_models or installation_models
    if len(models) > 2:
        raise ValueError("Reviewer materialization supports at most two models.")
    generated: list[ProjectFile] = []
    for index, identifier in enumerate(("reviewer", "reviewer-2")):
        metadata, body = _reviewer_source(identifier)
        model = (
            models[index] if index < len(models) else (models[0] if models else None)
        )
        if harness == "OpenCode":
            path = root / ".opencode" / "agents" / f"{identifier}.md"
            lines = ["---", f"description: {metadata['description']}", "mode: subagent"]
            if model:
                lines.append(f"model: {_yaml_string(model)}")
            text = "\n".join(lines) + "\n---\n" + body
        elif harness == "Codex":
            path = root / ".codex" / "agents" / f"{identifier}.toml"
            fields = [
                f'name = "{identifier}"',
                f'description = "{_toml_string(metadata["description"])}"',
            ]
            if model:
                fields.append(f'model = "{_toml_string(model)}"')
            fields.append(f'developer_instructions = "{_toml_string(body)}"')
            text = "\n".join(fields) + "\n"
        elif harness == "Claude Code":
            path = root / ".claude" / "agents" / f"{identifier}.md"
            lines = [
                "---",
                f"name: {identifier}",
                f"description: {metadata['description']}",
            ]
            if model:
                lines.append(f"model: {_yaml_string(model)}")
            text = "\n".join(lines) + "\n---\n" + body
        else:
            raise ValueError(f"Unsupported selected harness: {harness}")
        if path.exists() or path.is_symlink():
            if path in replace_targets:
                generated.append(ProjectFile(path, text, replace_existing=True))
            continue
        generated.append(ProjectFile(path, text))
    suffix = ".toml" if harness == "Codex" else ".md"
    directory = {
        "OpenCode": ".opencode",
        "Codex": ".codex",
        "Claude Code": ".claude",
    }[harness]
    preserved = tuple(
        path
        for identifier in ("reviewer", "reviewer-2")
        for path in (root / directory / "agents" / f"{identifier}{suffix}",)
        if (path.exists() or path.is_symlink()) and path not in replace_targets
    )
    return ReviewerMaterialization(tuple(generated), preserved)


def plan_adopter_materialization(
    root: Path,
    harness: str,
    *,
    replace_targets: tuple[Path, ...] = (),
    primary: bool = False,
) -> ReviewerMaterialization:
    """Plan the canonical adopter and its resolved role skills."""
    return _plan_support_agent_materialization(
        root,
        harness,
        "adopter",
        replace_targets=replace_targets,
        primary=primary,
    )


def plan_context_reviewer_materialization(
    root: Path,
    harness: str,
    *,
    replace_targets: tuple[Path, ...] = (),
) -> ReviewerMaterialization:
    """Plan the context reviewer and its resolved role skills."""
    return _plan_support_agent_materialization(
        root,
        harness,
        "context-reviewer",
        replace_targets=replace_targets,
        primary=False,
    )


_OPENCODE_GIT_COMMANDS: dict[str, tuple[str, ...]] = {
    "git.inspection": (
        "git status*",
        "git diff*",
        "git log*",
        "git show*",
        "git branch --show-current*",
        "git branch --list*",
        "git tag --list*",
        "git rev-parse*",
        "git ls-files*",
        "git remote -v*",
        "git remote get-url*",
        "git describe*",
        "git blame*",
        "git shortlog*",
    ),
    "git.local_mutations": (
        "git add*",
        "git commit*",
        "git checkout*",
        "git switch*",
        "git merge*",
        "git rebase*",
        "git cherry-pick*",
        "git revert*",
        "git stash*",
        "git reset*",
        "git restore*",
        "git branch --create*",
        "git branch --move*",
        "git branch --delete*",
        "git tag --create*",
        "git tag --delete*",
    ),
    "git.remote_writes": (
        "git push*",
        "git send-pack*",
        "git receive-pack*",
        "git remote add*",
        "git remote set-url*",
        "git remote rename*",
        "git remote remove*",
    ),
    "git.destructive": (
        "git clean*",
        "git reset --hard*",
        "git checkout --*",
        "git restore*",
        "git branch -D*",
        "git branch --delete*",
        "git reflog delete*",
        "git gc*",
        "git prune*",
    ),
    "git.worktree": ("git worktree*",),
}


def _opencode_permission_effect(permission: str) -> str:
    return {
        "allow": "allow",
        "requires_confirmation": "ask",
        "deny": "deny",
    }[permission]


def _opencode_edit_resource(path: str) -> str:
    # OpenCode edit resources are project-relative. Its wildcard already spans
    # the repository tree, while path descendants use the documented `/**` form.
    return "*" if path == "." else f"{path.rstrip('/')}/**"


def _opencode_permission_rules(
    agent_plan: ResolvedAgentPlan,
) -> list[dict[str, str]]:
    """Render the typed role boundary as OpenCode V2 agent permission rules."""

    plan = agent_plan.permissions
    rules: list[dict[str, str]] = []
    if "filesystem.read" in plan.capabilities:
        rules.append({"action": "read", "resource": "*", "effect": "allow"})
        rules.extend(
            {
                "action": "read",
                "resource": path,
                "effect": "deny",
            }
            for path in plan.read_denied_paths
        )
    else:
        rules.append({"action": "read", "resource": "*", "effect": "deny"})

    # Grep's permission resource is the search expression, not a file path.
    # Deny it so it cannot bypass path-specific read rules. Render shell from
    # the effective plan so native metadata cannot contradict typed authority.
    rules.extend(
        (
            {"action": "grep", "resource": "*", "effect": "deny"},
            {
                "action": "shell",
                "resource": "*",
                "effect": _opencode_permission_effect(
                    plan.permission_for("shell")
                ),
            },
            {"action": "external_directory", "resource": "*", "effect": "deny"},
            {"action": "edit", "resource": "*", "effect": "deny"},
        )
    )
    if "filesystem.write" in plan.capabilities:
        for path in plan.write_paths:
            rules.append(
                {
                    "action": "edit",
                    "resource": _opencode_edit_resource(path),
                    "effect": "allow",
                }
            )

    # OpenCode applies the last matching permission rule. Start Git commands
    # from a deny-by-default rule, then project only the typed operation states;
    # denied categories are emitted after allowed categories so overlaps such as
    # `git reset --hard` cannot be reopened by a broader mutation rule.
    rules.append({"action": "shell", "resource": "git *", "effect": "deny"})
    for operation, commands in _OPENCODE_GIT_COMMANDS.items():
        effect = _opencode_permission_effect(plan.permission_for(operation))
        rules.extend(
            {"action": "shell", "resource": command, "effect": effect}
            for command in commands
        )
    return rules


def _plan_support_agent_materialization(
    root: Path,
    harness: str,
    agent_id: str,
    *,
    replace_targets: tuple[Path, ...],
    primary: bool,
) -> ReviewerMaterialization:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    agent = AgentLoader().load(agent_id)
    resolved = resolve_agent_plan(agent_id, harness=harness)
    body = agent.body
    description = agent.metadata.description
    mode = "primary" if primary else "subagent"
    if harness == "OpenCode":
        path = root / f".opencode/agents/{agent_id}.md"
        metadata = {
            "description": description,
            "mode": mode,
            "permissions": _opencode_permission_rules(resolved),
        }
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        native = f"---\n{native_frontmatter}\n---\n"
    elif harness == "Codex":
        path = root / f".codex/agents/{agent_id}.toml"
        if not resolved.permissions.harness_enforced_path_scopes:
            body += (
                "\n\n## Best-effort filesystem boundary\n\n"
                "This Codex agent definition cannot enforce per-agent file path "
                "permissions. Follow the path boundaries above as instructions, "
                "but do not claim that Codex enforces them natively.\n"
            )
        native = (
            f'name = "{agent_id}"\n'
            f'description = "{_toml_string(description)}"\n'
            f'developer_instructions = "{_toml_string(body)}"\n'
        )
    elif harness == "Claude Code":
        path = root / f".claude/agents/{agent_id}.md"
        metadata = {"name": agent_id, "description": description}
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        native = f"---\n{native_frontmatter}\n---\n"
        if not resolved.permissions.harness_enforced_path_scopes:
            body += (
                "\n\n## Best-effort filesystem boundary\n\n"
                "This Claude Code agent definition cannot enforce per-agent "
                "file path permissions. Follow the path boundaries above as "
                "instructions, but do not claim that Claude Code enforces them "
                "natively.\n"
            )
    else:
        raise ValueError(f"Unsupported selected harness: {harness}")
    files = [ProjectFile(path, native if harness == "Codex" else native + body)]
    preserved: list[Path] = []
    if path.exists() or path.is_symlink():
        if path in replace_targets:
            files[0] = ProjectFile(
                path, files[0].content, replace_existing=True
            )
        else:
            files.clear()
            preserved.append(path)

    skills = plan_agent_skill_materialization(
        root, harness, resolved, replace_targets=replace_targets
    )
    for skill_file in skills.files:
        if skill_file.path in replace_targets:
            files.append(
                ProjectFile(
                    skill_file.path,
                    skill_file.content,
                    replace_existing=skill_file.path.exists()
                    or skill_file.path.is_symlink(),
                )
            )
        else:
            files.append(skill_file)
    preserved.extend(skills.preserved)
    return ReviewerMaterialization(
        tuple(files),
        tuple(preserved),
        resolved.permissions.degradations,
    )


def _agent_source_body(identifier: str) -> str:
    path = resource_root() / "libraries" / "agents" / f"{identifier}.md"
    source = path.read_text(encoding="utf-8")
    return source.split("---", 2)[2].lstrip()


def _stack_agent_file(agent_plan: ResolvedAgentPlan, harness: str) -> ProjectFile:
    agent = agent_plan.agent
    required = agent_plan.skill_plan.skill_ids
    skill_lines = "\n".join(f"- `{skill_id}`" for skill_id in required)
    instructions = (
        agent.body.rstrip() + "\n\n## Required skills\n\n" + skill_lines + "\n"
    )
    if harness == "OpenCode":
        path = Path(".opencode/agents") / f"{agent.metadata.id}.md"
        content = (
            "---\n"
            f"description: {agent.metadata.description}\n"
            "mode: subagent\n---\n" + instructions
        )
    elif harness == "Codex":
        path = Path(".codex/agents") / f"{agent.metadata.id}.toml"
        escaped = (
            instructions.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        )
        description = agent.metadata.description.replace('"', '\\"')
        content = (
            f'name = "{agent.metadata.id}"\n'
            f'description = "{description}"\n'
            f'developer_instructions = "{escaped}"\n'
        )
    elif harness == "Claude Code":
        path = Path(".claude/agents") / f"{agent.metadata.id}.md"
        preload = ", ".join(required)
        content = (
            "---\n"
            f"name: {agent.metadata.id}\n"
            f"description: {agent.metadata.description}\n"
            f"skills: [{preload}]\n"
            "---\n" + instructions
        )
    else:
        raise ValueError(f"Unsupported selected harness: {harness}")
    return ProjectFile(path, content)


DEVELOPER_PROFILE_AGENTS = (
    "architect",
    "backend-developer",
    "reviewer",
    "reviewer-2",
    "context-reviewer",
    "qa-engineer",
    "security-reviewer",
    "mcp-specialist",
)


def _permission_instructions(plan: ResolvedAgentPlan) -> str:
    lines = [
        "",
        "## Effective Harpia operation permissions",
        "",
        "These typed permissions are resolved by Harpia for this agent invocation; "
        "native harness metadata is only an additional boundary where supported.",
    ]
    lines.extend(
        f"- `{operation}`: {state}"
        for operation, state in sorted(plan.permissions.operation_permissions.items())
    )
    return "\n".join(lines) + "\n"


def _developer_agent_file(
    root: Path, harness: str, plan: ResolvedAgentPlan
) -> ProjectFile:
    agent = plan.agent
    required = plan.skill_plan.skill_ids
    skill_lines = "\n".join(f"- `{skill_id}`" for skill_id in required)
    body = (
        agent.body.rstrip()
        + "\n\n## Required skills\n\n"
        + skill_lines
        + "\n"
        + _permission_instructions(plan)
    )
    if harness == "OpenCode":
        path = root / ".opencode" / "agents" / f"{agent.metadata.id}.md"
        metadata = {
            "description": agent.metadata.description,
            "mode": "subagent",
            "permissions": _opencode_permission_rules(plan),
        }
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        content = f"---\n{native_frontmatter}\n---\n{body}"
    elif harness == "Codex":
        path = root / ".codex" / "agents" / f"{agent.metadata.id}.toml"
        if not plan.permissions.harness_enforced_path_scopes:
            body += (
                "\n## Best-effort filesystem boundary\n\n"
                "This Codex agent definition cannot enforce per-agent file path "
                "permissions. Follow the path boundaries above as instructions, "
                "but do not claim that Codex enforces them natively.\n"
            )
        content = (
            f'name = "{agent.metadata.id}"\n'
            f'description = "{_toml_string(agent.metadata.description)}"\n'
            f'developer_instructions = "{_toml_string(body)}"\n'
        )
    elif harness == "Claude Code":
        path = root / ".claude" / "agents" / f"{agent.metadata.id}.md"
        metadata = {
            "name": agent.metadata.id,
            "description": agent.metadata.description,
            "skills": list(required),
        }
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        if not plan.permissions.harness_enforced_path_scopes:
            body += (
                "\n## Best-effort filesystem boundary\n\n"
                "This Claude Code agent definition cannot enforce per-agent file "
                "path permissions. Follow the path boundaries above as instructions, "
                "but do not claim that Claude Code enforces them natively.\n"
            )
        content = f"---\n{native_frontmatter}\n---\n{body}"
    else:
        raise ValueError(f"Unsupported selected harness: {harness}")
    return ProjectFile(path, content)


def plan_developer_profile_materialization(
    root: Path,
    harness: str,
    project_policy: object,
    *,
    replace_targets: tuple[Path, ...] = (),
) -> DeveloperProfileMaterialization:
    """Plan only the approved contributor agents and their role skills."""
    if harness not in {"OpenCode", "Codex", "Claude Code"}:
        raise ValueError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")

    resource = resource_root()
    plans = tuple(
        resolve_agent_plan(
            agent_id,
            resource_root=resource,
            project_policy=project_policy,
            task_scope=(
                PermissionBoundary(
                    write_paths=(".",), name="developer_setup_task"
                )
                if agent_id == "backend-developer"
                else None
            ),
            component_scope=(
                PermissionBoundary(
                    write_paths=(".",), name="developer_setup_component"
                )
                if agent_id == "backend-developer"
                else None
            ),
            harness=harness,
        )
        for agent_id in DEVELOPER_PROFILE_AGENTS
    )
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    seen_files: set[Path] = set()
    seen_preserved: set[Path] = set()
    for plan in plans:
        agent_file = _developer_agent_file(root, harness, plan)
        if agent_file.path in seen_files:
            continue
        if agent_file.path.exists() or agent_file.path.is_symlink():
            if agent_file.path in replace_targets:
                files.append(
                    ProjectFile(
                        agent_file.path, agent_file.content, replace_existing=True
                    )
                )
            elif agent_file.path not in seen_preserved:
                preserved.append(agent_file.path)
                seen_preserved.add(agent_file.path)
        else:
            files.append(agent_file)
        seen_files.add(agent_file.path)

        skills = plan_agent_skill_materialization(
            root, harness, plan, replace_targets=replace_targets
        )
        for item in skills.files:
            if item.path in seen_files:
                continue
            files.append(item)
            seen_files.add(item.path)
        for path in skills.preserved:
            if path not in seen_preserved:
                preserved.append(path)
                seen_preserved.add(path)

    degradations = tuple(
        dict.fromkeys(
            degradation
            for plan in plans
            for degradation in plan.permissions.degradations
        )
    )
    return DeveloperProfileMaterialization(
        tuple(files), tuple(preserved), plans, degradations
    )


def plan_stack_agent_materialization(
    root: Path, harness: str, agent_plans: tuple[ResolvedAgentPlan, ...]
) -> ReviewerMaterialization:
    """Plan native definitions for selected agents, preserving existing files."""
    if harness not in {"OpenCode", "Codex", "Claude Code"}:
        raise ValueError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    for plan in agent_plans:
        planned = _stack_agent_file(plan, harness)
        target = root / planned.path
        if target.exists() or target.is_symlink():
            preserved.append(target)
        else:
            files.append(planned)
    return ReviewerMaterialization(tuple(files), tuple(preserved))

def plan_agent_skill_materialization(
    root: Path,
    harness: str,
    agent_plan: ResolvedAgentPlan,
    *,
    replace_targets: tuple[Path, ...] = (),
) -> SkillMaterialization:
    """Materialize exactly the skills in one resolved agent plan."""
    if not isinstance(agent_plan, ResolvedAgentPlan):
        raise ValueError("Agent skill materialization requires a resolved agent plan")
    return plan_skill_materialization(
        root,
        harness,
        agent_plan.skill_plan,
        replace_targets=replace_targets,
    )


def materialize_agent_skills(
    root: Path,
    harness: str,
    agent_plan: ResolvedAgentPlan,
    *,
    preview: bool = False,
) -> tuple[SkillMaterialization, ProjectWriteTransaction | None]:
    """Apply one agent's resolved skills through the bounded project writer."""
    if not isinstance(agent_plan, ResolvedAgentPlan):
        raise ValueError("Agent skill materialization requires a resolved agent plan")
    return materialize_skill_plan(root, harness, agent_plan.skill_plan, preview=preview)


__all__ = [
    "DEVELOPER_PROFILE_AGENTS",
    "DeveloperProfileMaterialization",
    "ReviewerMaterialization",
    "materialize_agent_skills",
    "plan_context_reviewer_materialization",
    "plan_developer_profile_materialization",
    "plan_agent_skill_materialization",
    "plan_reviewer_materialization",
    "plan_stack_agent_materialization",
    "plan_adopter_materialization",
]
