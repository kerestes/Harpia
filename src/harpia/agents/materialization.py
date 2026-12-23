"""Bounded native materialization of canonical agents and their role skills."""

from __future__ import annotations

import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from harpia.config.global_config import GlobalConfigError, load_global_config
from harpia.config.project_config import (
    AgentGenerationProfile,
    AgentSkillInventory,
    ProjectConfig,
    ProjectPolicy,
)
from harpia.config.resources import resource_root
from harpia.permissions import (
    PermissionBoundary,
    PermissionPlan,
    build_effective_permission_plan,
)
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)
from harpia.skills.contextual import BoundSkillSelection
from harpia.skills.materialization import (
    SkillMaterialization,
    materialize_skill_plan,
    plan_skill_materialization,
)

from .loader import AgentLoader
from .planning import (
    ResolvedAgentPlan,
    bounded_materialization_scopes,
    resolve_agent_plan,
)
from .reviewer_models import REVIEWER_AGENT_IDS, resolve_reviewer_model_assignment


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


# These IDs define the canonical project-facing materialization set.  The
# registry remains the source of exposure and permission metadata; these tuples
# only define deterministic workflow ordering.
CANONICAL_PRIMARY_AGENT_IDS = (
    "architect",
    "vibe-coder",
    "feasibility-tester",
    "solution-explorer",
)
STACK_BASE_AGENT_IDS = (
    "architect",
    "vibe-coder",
    "reviewer",
    "reviewer-2",
    "context-reviewer",
    "feasibility-tester",
    "solution-explorer",
    "system-design-reviewer",
    "security-reviewer",
)
OPTIONAL_GATE_AGENT_IDS = (
    "http-api-reviewer",
    "mcp-protocol-reviewer",
    "dba-reviewer",
    "screen-design-reviewer",
    "system-design-reviewer",
    "qa-regression-reviewer",
    "auth-and-secrets-reviewer",
    "cli-reviewer",
    "performance-reviewer",
    "concurrency-reviewer",
    "observability-reviewer",
    "filesystem-reviewer",
    "security-reviewer",
)
CANONICAL_PROJECT_AGENT_IDS = STACK_BASE_AGENT_IDS


def _native_mode(agent: object, requested_primary: bool) -> str:
    """Resolve native mode from the canonical exposure contract."""
    exposure = getattr(getattr(agent, "metadata", agent), "exposure", None)
    if requested_primary or exposure == "user-facing":
        return "primary"
    return "subagent"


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


def _resolve_reviewer_models(
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
) -> tuple[str | None, str | None]:
    """Assign reviewer models through the single shared resolver.

    Delegates to ``agents.reviewer_models.resolve_reviewer_model_assignment`` so
    materialization and the live MCP resolver cannot diverge: project
    declarations (harness-filtered by callers) win single-source, one model
    is shared, none yields ``(None, None)``, installation preferences are
    sliced to at most two, and more than two project models keep the
    established ``ValueError`` semantics of the init path.
    """
    return resolve_reviewer_model_assignment(
        project_models, installation_models
    ).models


def _reviewer_model_by_id(
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
) -> dict[str, str | None]:
    return resolve_reviewer_model_assignment(
        project_models, installation_models
    ).by_agent_id


def plan_reviewer_materialization(
    root: Path,
    harness: str,
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    *,
    replace_targets: tuple[Path, ...] = (),
    include_required_skills: bool = False,
    project_policy: object | None = None,
    installed_harpia_root: Path | None = None,
) -> ReviewerMaterialization:
    """Plan native reviewer definitions and, for init, their required skills."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    reviewer_models = _resolve_reviewer_models(project_models, installation_models)
    resolved_plans = {
        identifier: resolve_agent_plan(
            identifier,
            harness=harness,
            project_policy=project_policy,
            project_root=root,
            installed_harpia_root=installed_harpia_root,
        )
        for identifier in ("reviewer", "reviewer-2")
    }
    generated: list[ProjectFile] = []
    for index, identifier in enumerate(("reviewer", "reviewer-2")):
        planned = _stack_agent_file(
            resolved_plans[identifier], harness, model=reviewer_models[index]
        )
        path = root / planned.path
        if path.exists() or path.is_symlink():
            if path in replace_targets:
                generated.append(
                    ProjectFile(path, planned.content, replace_existing=True)
                )
            continue
        generated.append(ProjectFile(path, planned.content))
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
    if include_required_skills:
        skill_files: dict[Path, ProjectFile] = {}
        skill_collisions: list[Path] = []
        for resolved in resolved_plans.values():
            skills = plan_agent_skill_materialization(
                root, harness, resolved, replace_targets=replace_targets
            )
            for item in skills.files:
                skill_files.setdefault(item.path, item)
            skill_collisions.extend(skills.preserved)
        generated.extend(skill_files.values())
        preserved += tuple(dict.fromkeys(skill_collisions))
    degradations = tuple(
        dict.fromkeys(
            degradation
            for plan in resolved_plans.values()
            for degradation in plan.permissions.degradations
        )
    )
    return ReviewerMaterialization(tuple(generated), preserved, degradations)


def plan_adopter_materialization(
    root: Path,
    harness: str,
    *,
    replace_targets: tuple[Path, ...] = (),
    primary: bool = False,
    project_policy: object | None = None,
    installed_harpia_root: Path | None = None,
) -> ReviewerMaterialization:
    """Plan the canonical adopter and its resolved role skills."""
    return _plan_support_agent_materialization(
        root,
        harness,
        "adopter",
        replace_targets=replace_targets,
        primary=primary,
        project_policy=project_policy,
        installed_harpia_root=installed_harpia_root,
    )


def plan_context_reviewer_materialization(
    root: Path,
    harness: str,
    *,
    replace_targets: tuple[Path, ...] = (),
    project_policy: object | None = None,
    installed_harpia_root: Path | None = None,
) -> ReviewerMaterialization:
    """Plan the context reviewer and its resolved role skills."""
    return _plan_support_agent_materialization(
        root,
        harness,
        "context-reviewer",
        replace_targets=replace_targets,
        primary=False,
        project_policy=project_policy,
        installed_harpia_root=installed_harpia_root,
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


_OPENCODE_EFFECT_RESTRICTIVENESS = {"allow": 0, "ask": 1, "deny": 2}


def _opencode_git_rules(plan: PermissionPlan) -> list[dict[str, str]]:
    """Render de-duplicated Git rules without allowing overlap reopenings."""
    pattern_operations: dict[str, list[str]] = {}
    for operation, commands in _OPENCODE_GIT_COMMANDS.items():
        for command in commands:
            pattern_operations.setdefault(command, []).append(operation)

    def sort_key(item: tuple[str, list[str]]) -> tuple[int, int, str]:
        pattern = item[0]
        # Broad patterns must precede more specific patterns. The latter can
        # then narrow a command without a later broad rule reopening it.
        return (len(pattern.replace("*", "")), -pattern.count("*"), pattern)

    ordered_patterns = sorted(pattern_operations.items(), key=sort_key)
    prefixes = {
        pattern: pattern[:-1] if pattern.endswith("*") else pattern
        for pattern, _operations in ordered_patterns
    }
    rules: list[dict[str, str]] = []
    for pattern, operations in ordered_patterns:
        prefix = prefixes[pattern]
        overlapping_operations = [
            operation
            for other_pattern, other_operations in ordered_patterns
            if prefix.startswith(prefixes[other_pattern])
            for operation in other_operations
        ]
        effects = [
            _opencode_permission_effect(plan.permission_for(operation))
            for operation in (*operations, *overlapping_operations)
        ]
        effect = max(effects, key=_OPENCODE_EFFECT_RESTRICTIVENESS.__getitem__)
        if effect != "allow":
            rules.append({"action": "shell", "resource": pattern, "effect": effect})
    return rules


def _opencode_edit_resource(path: str) -> str:
    # OpenCode edit resources are project-relative. Its wildcard already spans
    # the repository tree, while path descendants use the documented `/**` form.
    return "*" if path == "." else f"{path.rstrip('/')}/**"


def _opencode_permission_rules(
    agent_plan: ResolvedAgentPlan | PermissionPlan,
) -> list[dict[str, str]]:
    """Render the typed role boundary as OpenCode V2 agent permission rules."""

    plan = (
        agent_plan.permissions
        if isinstance(agent_plan, ResolvedAgentPlan)
        else agent_plan
    )
    rules: list[dict[str, str]] = []
    read_effect = _opencode_permission_effect(
        plan.permission_for("filesystem.read")
    )
    # OpenCode defaults are positive. Emit only a restrictive operation rule;
    # an allow state needs no native entry.
    if read_effect != "allow":
        rules.append({"action": "read", "resource": "*", "effect": read_effect})
    rules.extend(
        {
            "action": "read",
            "resource": path,
            "effect": "deny",
        }
        for path in plan.read_denied_paths
    )

    # Grep is omitted so OpenCode retains the permissive native default. Render
    # shell from the effective plan so native metadata cannot contradict typed
    # authority.
    shell_effect = _opencode_permission_effect(plan.permission_for("shell"))
    if shell_effect != "allow":
        rules.append({"action": "shell", "resource": "*", "effect": shell_effect})
    # The architect's semantic contract exposes an external-directory
    # confirmation floor even though its bounded write paths do not grant
    # arbitrary outside writes.  Systemic/project denials remain denials.
    outside_permission = plan.outside_write_permission
    if (
        plan.profile == "architect"
        and outside_permission == "requires_confirmation"
    ):
        outside_effect = "ask"
    else:
        outside_effect = (
            "deny"
            if not plan.outside_write_capability
            else _opencode_permission_effect(outside_permission)
        )
    if outside_effect != "allow":
        rules.append(
            {"action": "external_directory", "resource": "*", "effect": outside_effect}
        )
    write_effect = _opencode_permission_effect(
        plan.permission_for("filesystem.write")
    )
    bounded_write = write_effect != "allow" or "." not in plan.write_paths
    if bounded_write:
        rules.append(
            {
                "action": "edit",
                "resource": "*",
                "effect": write_effect if write_effect != "allow" else "deny",
            }
        )
    if write_effect != "deny":
        for path in plan.write_paths:
            if path == "." and write_effect == "allow":
                continue
            rules.append(
                {
                    "action": "edit",
                    "resource": _opencode_edit_resource(path),
                    "effect": write_effect,
                }
            )

    # OpenCode can express absolute path resources. Emit these after broad
    # read/edit rules so installed Harpia and system paths cannot be reopened
    # by the permissive project baseline.
    systemic_roots = (plan.installed_harpia_root, *plan.system_roots)
    seen_roots: set[Path] = set()
    for root in systemic_roots:
        if root is None or root in seen_roots:
            continue
        seen_roots.add(root)
        resource = root.as_posix().rstrip("/") or "/"
        descendants = f"{resource}/**" if resource != "/" else "/**"
        rules.extend(
            {
                "action": action,
                "resource": path,
                "effect": "deny",
            }
            for action in ("read", "edit")
            for path in (resource, descendants)
        )

    # OpenCode applies the last matching permission rule. Start Git commands
    # from the permissive typed baseline, then project only known operation
    # states;
    # denied categories are emitted after allowed categories so overlaps such as
    # `git reset --hard` cannot be reopened by a broader mutation rule.
    rules.extend(_opencode_git_rules(plan))
    return rules


def _plan_support_agent_materialization(
    root: Path,
    harness: str,
    agent_id: str,
    *,
    replace_targets: tuple[Path, ...],
    primary: bool,
    project_policy: object | None = None,
    installed_harpia_root: Path | None = None,
) -> ReviewerMaterialization:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    resolved = resolve_agent_plan(
        agent_id,
        harness=harness,
        project_policy=project_policy,
        project_root=root,
        installed_harpia_root=installed_harpia_root,
    )
    native = _stack_agent_file(resolved, harness, primary=primary)
    path = root / native.path
    files = [ProjectFile(path, native.content)]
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


def plan_canonical_agent_materialization(
    root: Path,
    harness: str,
    *,
    replace_targets: tuple[Path, ...] = (),
    project_policy: object | None = None,
    installed_harpia_root: Path | None = None,
) -> tuple[ReviewerMaterialization, ...]:
    """Plan the common stack-materialization base without optional gates."""
    return tuple(
        _plan_support_agent_materialization(
            root,
            harness,
            agent_id,
            replace_targets=replace_targets,
            primary=False,
            project_policy=project_policy,
            installed_harpia_root=installed_harpia_root,
        )
        for agent_id in CANONICAL_PROJECT_AGENT_IDS
    )


def _agent_source_body(identifier: str) -> str:
    path = resource_root() / "libraries" / "agents" / f"{identifier}.md"
    source = path.read_text(encoding="utf-8")
    return source.split("---", 2)[2].lstrip()


def _stack_agent_file(
    agent_plan: ResolvedAgentPlan,
    harness: str,
    model: str | None = None,
    *,
    primary: bool = False,
) -> ProjectFile:
    agent = agent_plan.agent
    effective_model = (
        model
        if model and agent.metadata.id in REVIEWER_AGENT_IDS
        else None
    )
    required = agent_plan.skill_plan.skill_ids
    skill_lines = "\n".join(f"- `{skill_id}`" for skill_id in required)
    instructions = (
        agent.body.rstrip()
        + "\n\n## Required skills\n\n"
        + skill_lines
        + "\n"
        + _permission_instructions(agent_plan)
    )
    if harness in {"Codex", "Claude Code"}:
        instructions += _best_effort_path_disclosure(harness)
    if harness == "OpenCode":
        path = Path(".opencode/agents") / f"{agent.metadata.id}.md"
        model_line = (
            f"model: {_yaml_string(effective_model)}\n" if effective_model else ""
        )
        content = (
            "---\n"
            f"description: {agent.metadata.description}\n"
            f"mode: {_native_mode(agent_plan.agent, primary)}\n"
            + yaml.safe_dump(
                {"permissions": _opencode_permission_rules(agent_plan)},
                sort_keys=False,
            )
            + model_line
            + "---\n"
            + instructions
        )
    elif harness == "Codex":
        path = Path(".codex/agents") / f"{agent.metadata.id}.toml"
        model_line = (
            f'model = "{_toml_string(effective_model)}"\n' if effective_model else ""
        )
        content = (
            f'name = "{agent.metadata.id}"\n'
            f'description = "{_toml_string(agent.metadata.description)}"\n'
            + model_line
            + f'developer_instructions = "{_toml_string(instructions)}"\n'
        )
    elif harness == "Claude Code":
        path = Path(".claude/agents") / f"{agent.metadata.id}.md"
        preload = ", ".join(required)
        model_line = (
            f"model: {_yaml_string(effective_model)}\n" if effective_model else ""
        )
        content = (
            "---\n"
            f"name: {agent.metadata.id}\n"
            f"description: {agent.metadata.description}\n"
            + model_line
            + f"skills: [{preload}]\n"
            "---\n" + instructions
        )
    else:
        raise ValueError(f"Unsupported selected harness: {harness}")
    return ProjectFile(path, content)


def _native_agent_relative_path(harness: str, agent_id: str) -> Path:
    suffix = ".toml" if harness == "Codex" else ".md"
    directory = {
        "OpenCode": ".opencode",
        "Codex": ".codex",
        "Claude Code": ".claude",
    }[harness]
    return Path(directory) / "agents" / f"{agent_id}{suffix}"


def _read_native_regular_bytes(root: Path, path: Path) -> bytes:
    """Read an existing native target through a no-follow regular descriptor."""
    parent_descriptor: int | None = None
    try:
        relative = path.relative_to(root)
    except (OSError, ValueError) as exc:
        if parent_descriptor is not None:
            os.close(parent_descriptor)
        raise ValueError(f"Agent target conflict: cannot inspect {path}") from exc
    try:
        parent_descriptor = os.open(
            root,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        for component in relative.parts[:-1]:
            next_descriptor = os.open(
                component,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                dir_fd=parent_descriptor,
            )
            os.close(parent_descriptor)
            parent_descriptor = next_descriptor
        # O_NONBLOCK prevents a FIFO (or other special file) from blocking in
        # open before the fstat below can reject non-regular targets. The
        # fstat rejection runs before any read; regular files ignore
        # O_NONBLOCK, so their reads remain correct.
        descriptor = os.open(
            relative.name,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
            dir_fd=parent_descriptor,
        )
    except (OSError, ValueError) as exc:
        if parent_descriptor is not None:
            os.close(parent_descriptor)
        raise ValueError(f"Agent target conflict: cannot read {path}") from exc
    try:
        descriptor_stat = os.fstat(descriptor)
        path_stat = os.stat(
            relative.name, dir_fd=parent_descriptor, follow_symlinks=False
        )
        if not stat.S_ISREG(descriptor_stat.st_mode) or not os.path.samestat(
            descriptor_stat, path_stat
        ):
            raise ValueError(f"Agent target conflict: target changed: {path}")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    except ValueError:
        raise
    except OSError as exc:
        raise ValueError(f"Agent target conflict: cannot read {path}") from exc
    finally:
        os.close(descriptor)
        if parent_descriptor is not None:
            os.close(parent_descriptor)


DEVELOPER_PROFILE_AGENTS = (
    "architect",
    "vibe-coder",
    "backend-developer",
    "reviewer",
    "reviewer-2",
    "context-reviewer",
    "feasibility-tester",
    "solution-explorer",
    "system-design-reviewer",
    "security-reviewer",
    "mcp-protocol-reviewer",
    "cli-reviewer",
    "filesystem-reviewer",
    "qa-regression-reviewer",
)


def initial_additive_profile(agent_id: str) -> AgentGenerationProfile:
    """Select the renderer owned by a new additive installation."""
    return "onboarding" if agent_id in {"planner", "adopter"} else "standard"


def current_installation_models() -> tuple[str, ...]:
    """Use the installed preferences when present, not when invalid."""
    try:
        return tuple(load_global_config().harness.model_preferences)[:2]
    except GlobalConfigError as exc:
        if not isinstance(exc.__cause__, FileNotFoundError):
            raise
        return ()


def _validate_profile(agent_id: str, profile: AgentGenerationProfile) -> None:
    if profile == "onboarding" and agent_id not in {"planner", "adopter"}:
        raise ValueError(f"Unsupported onboarding generation profile for {agent_id}")
    if profile == "developer" and agent_id not in DEVELOPER_PROFILE_AGENTS:
        raise ValueError(f"Unsupported developer generation profile for {agent_id}")


def require_inventory_profile(entry: AgentSkillInventory) -> AgentGenerationProfile:
    profile = entry.generation_profile
    if profile is None:
        raise ValueError(f"Missing generation_profile for {entry.agent_id}")
    _validate_profile(entry.agent_id, profile)
    return profile


def inventory_skill_inputs(
    config: ProjectConfig, entry: AgentSkillInventory, role_ids: list[str]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    bound = next(
        (tuple(item.skill_ids) for item in config.skill_bindings
         if item.agent_id == entry.agent_id),
        (),
    )
    excluded = set(role_ids) | set(bound)
    approved = tuple(
        skill for skill in entry.required_skill_ids if skill not in excluded
    )
    return approved, bound


def resolve_profile_agent(
    agent_id: str,
    profile: AgentGenerationProfile,
    *,
    root: Path,
    harness: str,
    project_policy: object | None,
    approved_stack_skill_ids: tuple[str, ...] = (),
    bound_selection: BoundSkillSelection | None = None,
    resources: Path | None = None,
) -> ResolvedAgentPlan:
    _validate_profile(agent_id, profile)
    task, component = bounded_materialization_scopes(agent_id)
    if profile == "developer" and agent_id == "backend-developer":
        task = PermissionBoundary(write_paths=(".",), name="developer_setup_task")
        component = PermissionBoundary(
            write_paths=(".",), name="developer_setup_component"
        )
    if profile == "onboarding" and agent_id == "planner" and project_policy is None:
        project_policy = ProjectPolicy.free_with_git_restrictions()
    return resolve_agent_plan(
        agent_id,
        resource_root=resources,
        project_policy=project_policy,
        project_root=root,
        harness=harness,
        task_scope=task,
        component_scope=component,
        approved_stack_skill_ids=approved_stack_skill_ids,
        bound_selection=bound_selection,
    )


def render_profile_agent(
    root: Path,
    harness: str,
    profile: AgentGenerationProfile,
    plan: ResolvedAgentPlan,
    model: str | None,
) -> ProjectFile:
    if profile == "developer":
        return _developer_agent_file(root, harness, plan, model)
    # The dedicated init planner substitutes this canonical rendering for its
    # definition; init adopter uses the same primary recipe. Reviewer and
    # context-reviewer init definitions use the ordinary non-primary recipe.
    return _stack_agent_file(
        plan, harness, model=model, primary=profile == "onboarding"
    )


def plan_inventory_agent(
    root: Path,
    harness: str,
    config: ProjectConfig,
    entry: AgentSkillInventory,
    installation_models: tuple[str, ...],
    *,
    resources: Path | None = None,
) -> tuple[ProjectFile, ResolvedAgentPlan]:
    profile = require_inventory_profile(entry)
    agent = AgentLoader(resources).load(entry.agent_id)
    approved, bound = inventory_skill_inputs(config, entry, agent.metadata.skills)
    plan = resolve_profile_agent(
        entry.agent_id, profile, root=root, harness=harness,
        project_policy=config.policy, approved_stack_skill_ids=approved,
        bound_selection=(
            BoundSkillSelection(role=agent.metadata.role, skill_ids=list(bound))
            if bound else None
        ),
        resources=resources,
    )
    project_models = tuple(
        item.model for item in config.agents if item.agent == harness
    )
    models = _reviewer_model_by_id(project_models, installation_models)
    model = models.get(entry.agent_id)
    return render_profile_agent(root, harness, profile, plan, model), plan


def _permission_instructions(plan: ResolvedAgentPlan | PermissionPlan) -> str:
    lines = [
        "",
        "## Effective Harpia operation permissions",
        "",
        "These typed permissions are resolved by Harpia for this agent invocation; "
        "native harness metadata is only an additional boundary where supported.",
    ]
    permissions = (
        plan.permissions if isinstance(plan, ResolvedAgentPlan) else plan
    )
    lines.extend(
        f"- `{operation}`: {state}"
        for operation, state in sorted(permissions.operation_permissions.items())
    )
    if permissions.profile == "architect":
        external_directory = {
            "allow": "allow",
            "requires_confirmation": "ask",
            "deny": "deny",
        }[permissions.outside_write_permission]
        lines.append(f"- `external_directory`: {external_directory}")
    return "\n".join(lines) + "\n"


def _best_effort_path_disclosure(harness: str) -> str:
    """Describe harnesses that cannot enforce native per-agent path scopes."""
    if harness not in {"Codex", "Claude Code"}:
        return ""
    return (
        "\n## Best-effort filesystem boundary\n\n"
        f"This {harness} agent definition cannot enforce per-agent file path "
        "permissions. Follow the path boundaries above as instructions, but do "
        f"not claim that {harness} enforces them natively.\n"
    )


def _developer_agent_file(
    root: Path, harness: str, plan: ResolvedAgentPlan, model: str | None = None
) -> ProjectFile:
    agent = plan.agent
    effective_model = (
        model if model and agent.metadata.id in REVIEWER_AGENT_IDS else None
    )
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
            "mode": _native_mode(agent, False),
            "permissions": _opencode_permission_rules(plan),
        }
        if effective_model:
            metadata["model"] = effective_model
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        content = f"---\n{native_frontmatter}\n---\n{body}"
    elif harness == "Codex":
        path = root / ".codex" / "agents" / f"{agent.metadata.id}.toml"
        if harness in {"Codex", "Claude Code"}:
            body += _best_effort_path_disclosure(harness)
        model_line = (
            f'model = "{_toml_string(effective_model)}"\n' if effective_model else ""
        )
        content = (
            f'name = "{agent.metadata.id}"\n'
            f'description = "{_toml_string(agent.metadata.description)}"\n'
            + model_line
            + f'developer_instructions = "{_toml_string(body)}"\n'
        )
    elif harness == "Claude Code":
        path = root / ".claude" / "agents" / f"{agent.metadata.id}.md"
        metadata = {
            "name": agent.metadata.id,
            "description": agent.metadata.description,
        }
        if effective_model:
            metadata["model"] = effective_model
        metadata["skills"] = list(required)
        native_frontmatter = yaml.safe_dump(
            metadata, sort_keys=False, allow_unicode=True
        ).rstrip()
        if harness in {"Codex", "Claude Code"}:
            body += _best_effort_path_disclosure(harness)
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
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    existing_config: ProjectConfig | None = None,
) -> DeveloperProfileMaterialization:
    """Plan only the approved contributor agents and their role skills."""
    if harness not in {"OpenCode", "Codex", "Claude Code"}:
        raise ValueError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    reviewer_model_by_id = _reviewer_model_by_id(project_models, installation_models)

    resource = resource_root()
    prior = {
        entry.agent_id: entry
        for entry in (existing_config.agent_inventory if existing_config else ())
    }
    profiles: dict[str, AgentGenerationProfile | None] = {}
    plans: list[ResolvedAgentPlan] = []
    for agent_id in DEVELOPER_PROFILE_AGENTS:
        entry = prior.get(agent_id)
        profile = entry.generation_profile if entry is not None else "developer"
        profiles[agent_id] = profile
        approved: tuple[str, ...] = ()
        bound: tuple[str, ...] = ()
        agent = AgentLoader(resource).load(agent_id)
        if existing_config is not None:
            approved, bound = inventory_skill_inputs(
                existing_config,
                entry or AgentSkillInventory(agent_id=agent_id),
                agent.metadata.skills,
            )
        plans.append(resolve_profile_agent(
            agent_id, profile or "developer", resources=resource, root=root,
            project_policy=project_policy, harness=harness,
            approved_stack_skill_ids=approved,
            bound_selection=(
                BoundSkillSelection(role=agent.metadata.role, skill_ids=list(bound))
                if bound else None
            ),
        ))
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    seen_files: set[Path] = set()
    seen_preserved: set[Path] = set()
    for plan in plans:
        agent_id = plan.agent.metadata.id
        profile = profiles[agent_id]
        rendered = render_profile_agent(
            root, harness, profile or "developer", plan,
            reviewer_model_by_id.get(agent_id),
        )
        agent_file = ProjectFile(root / rendered.path, rendered.content)
        if agent_file.path in seen_files:
            continue
        exists = agent_file.path.exists() or agent_file.path.is_symlink()
        if profile is None:
            # The developer rendering above is only a comparison baseline here.
            # A matching file needs no write and does not establish its profile.
            if (
                not exists
                or agent_file.path in replace_targets
                or _read_native_regular_bytes(root, agent_file.path)
                != agent_file.content.encode("utf-8")
            ):
                raise ValueError(
                    f"Cannot regenerate {agent_id} without a recorded "
                    "generation_profile. Restore .harpia/project.yml with "
                    "the project's known profile before retrying."
                )
            preserved.append(agent_file.path)
            seen_preserved.add(agent_file.path)
        elif exists:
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
        tuple(files), tuple(preserved), tuple(plans), degradations
    )


def plan_stack_agent_materialization(
    root: Path,
    harness: str,
    agent_plans: tuple[ResolvedAgentPlan, ...],
    *,
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    verify_existing: bool = False,
    baseline_plans: dict[str, ResolvedAgentPlan] | None = None,
    profiles: dict[str, AgentGenerationProfile] | None = None,
) -> ReviewerMaterialization:
    """Plan stack agents, optionally requiring existing definitions to match."""
    if harness not in {"OpenCode", "Codex", "Claude Code"}:
        raise ValueError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    reviewer_model_by_id = _reviewer_model_by_id(project_models, installation_models)
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    for plan in agent_plans:
        agent_id = plan.agent.metadata.id
        profile = (profiles or {}).get(agent_id, "standard")
        model = reviewer_model_by_id.get(agent_id)
        planned = render_profile_agent(
            root, harness, profile, plan, model
        )
        target = root / planned.path
        if target.exists() or target.is_symlink():
            if verify_existing:
                current = _read_native_regular_bytes(root, target)
                if current != planned.content.encode("utf-8"):
                    baseline = (baseline_plans or {}).get(agent_id)
                    if baseline is None or current != render_profile_agent(
                        root, harness, profile, baseline, model,
                    ).content.encode("utf-8"):
                        raise ValueError(
                            f"Agent target conflict: existing definition does not "
                            f"match the planned composition or baseline: {target}"
                        )
                    files.append(
                        ProjectFile(
                            target, planned.content, replace_existing=True,
                            expected_bytes=current,
                        )
                    )
                    continue
            preserved.append(target)
        else:
            files.append(planned)
    degradations = tuple(
        dict.fromkeys(
            degradation
            for plan in agent_plans
            for degradation in plan.permissions.degradations
        )
    )
    return ReviewerMaterialization(tuple(files), tuple(preserved), degradations)


def plan_bound_agent_materialization(
    root: Path,
    harness: str,
    agent_id: str,
    bound_skill_ids: tuple[str, ...],
    *,
    approved_stack_skill_ids: tuple[str, ...] = (),
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    project_policy: object | None = None,
    replace_targets: tuple[Path, ...] = (),
    primary: bool | None = None,
    generation_profile: AgentGenerationProfile | None = None,
) -> ReviewerMaterialization:
    """Plan one target agent with its confirmed project-bound skill group.

    The generated agent definition is explicitly replaceable by the binding
    operation so the native definition records the new required-skill list.
    Skill package files retain the normal independent no-overwrite behavior.
    """
    if harness not in {"OpenCode", "Codex", "Claude Code"}:
        raise ValueError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    profile = generation_profile or initial_additive_profile(agent_id)
    if generation_profile is None and primary is not None:
        profile = "onboarding" if primary else "standard"
    resolved = resolve_profile_agent(
        agent_id,
        profile,
        project_policy=project_policy,
        root=root,
        harness=harness,
        bound_selection=BoundSkillSelection(
            role=AgentLoader(resource_root()).load(agent_id).metadata.role,
            skill_ids=list(bound_skill_ids),
        ),
        approved_stack_skill_ids=approved_stack_skill_ids,
    )
    model_by_id = _reviewer_model_by_id(project_models, installation_models)
    model = model_by_id.get(agent_id)
    agent_file = render_profile_agent(root, harness, profile, resolved, model)
    baseline = resolve_profile_agent(
        agent_id, profile, root=root, harness=harness,
        project_policy=project_policy,
        approved_stack_skill_ids=approved_stack_skill_ids,
    )
    baseline_file = render_profile_agent(root, harness, profile, baseline, model)
    target = root / agent_file.path
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    try:
        target_mode = target.lstat().st_mode
    except FileNotFoundError:
        target_mode = None
    except OSError as exc:
        raise ValueError(f"Agent target conflict: cannot inspect {target}") from exc
    if target_mode is not None:
        current = _read_native_regular_bytes(root, target)
        if current != baseline_file.content.encode("utf-8"):
            raise ValueError(
                "Agent target conflict: existing file is modified or unowned: "
                f"{target}"
            )
        if target in replace_targets:
            files.append(
                ProjectFile(
                    target,
                    agent_file.content,
                    replace_existing=True,
                    expected_bytes=baseline_file.content.encode("utf-8"),
                )
            )
        else:
            preserved.append(target)
    else:
        files.append(ProjectFile(target, agent_file.content))
    skills = plan_agent_skill_materialization(
        root, harness, resolved, replace_targets=replace_targets
    )
    files.extend(skills.files)
    preserved.extend(skills.preserved)
    return ReviewerMaterialization(
        tuple(files),
        tuple(dict.fromkeys(preserved)),
        resolved.permissions.degradations,
    )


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
    "STACK_BASE_AGENT_IDS",
    "CANONICAL_PRIMARY_AGENT_IDS",
    "CANONICAL_PROJECT_AGENT_IDS",
    "OPTIONAL_GATE_AGENT_IDS",
    "DeveloperProfileMaterialization",
    "ReviewerMaterialization",
    "materialize_agent_skills",
    "plan_context_reviewer_materialization",
    "plan_developer_profile_materialization",
    "plan_agent_skill_materialization",
    "plan_reviewer_materialization",
    "plan_stack_agent_materialization",
    "plan_bound_agent_materialization",
    "plan_adopter_materialization",
    "plan_canonical_agent_materialization",
]

# Planner is a canonical role with an explicit permission contract. Its current
# minimum mission is the architect governance mission until a distinct planner
# profile is approved.
PLANNER_PERMISSION_PROFILE = "architect"

# Planner materialization belongs to the canonical agent runtime boundary.  The
# planner is an agent resource, so its policy projection and native rendering
# live alongside the other agent materializers.
class PlannerResource(BaseModel):
    """Planner frontmatter, aligned with the shared agent contract.

    The planner is a registered canonical agent (see
    ``libraries/agents/registry.yml``), so its frontmatter carries the same
    ``exposure`` / ``permission_profile`` fields as every other agent
    instead of a planner-only ``policy_profile``. The effective permission
    profile remains ``PLANNER_PERMISSION_PROFILE`` below.
    """

    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    exposure: str = Field(min_length=1)
    role: str = Field(min_length=1)
    permission_profile: str = Field(min_length=1)
    skills: list[str]


class SkillResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    description: str = Field(min_length=1)


@dataclass(frozen=True)
class HarnessPolicyCapabilities:
    """Restrictions that the native planner format can enforce."""

    filesystem: bool
    shell: bool
    network: bool
    secrets: bool


class PlannerMaterializationError(ValueError):
    """Raised when planner resources or materialization inputs are invalid."""


@dataclass(frozen=True)
class PlannerPolicy:
    filesystem: str
    shell: str
    network: str
    secrets: str
    direct_agent_installation_access: Literal["deny"] = "deny"
    protected_paths: tuple[str, ...] = (".harpia", ".opencode", ".codex", ".claude")


@dataclass(frozen=True)
class PlannerMaterialization:
    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]
    degradations: tuple[str, ...]
    policy: PlannerPolicy
    capabilities: HarnessPolicyCapabilities


def _resource(name: str) -> tuple[PlannerResource, str]:
    path = resource_root() / "libraries" / "agents" / "planner.md"
    try:
        text = path.read_text(encoding="utf-8")
        raw, body = text.split("---", 2)[1:]
        metadata = PlannerResource.model_validate(yaml.safe_load(raw))
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise PlannerMaterializationError(
            f"Invalid or unavailable planner resource: {path}"
        ) from exc
    if metadata.id != name:
        raise PlannerMaterializationError(
            f"Planner resource identifier must be {name!r}."
        )
    return metadata, body.lstrip()


def _skill_resource() -> tuple[SkillResource, str]:
    path = resource_root() / "libraries" / "skills" / "project-discovery" / "SKILL.md"
    try:
        source = path.read_text(encoding="utf-8")
        raw, _body = source.split("---", 2)[1:]
        metadata = SkillResource.model_validate(yaml.safe_load(raw))
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise PlannerMaterializationError(
            f"Invalid or unavailable discovery skill resource: {path}"
        ) from exc
    if metadata.name != path.parent.name or not re.fullmatch(
        r"[a-z0-9]+(?:-[a-z0-9]+)*", metadata.name
    ):
        raise PlannerMaterializationError(
            "Discovery skill name must match its parent and use a portable "
            "lowercase identifier."
        )
    return metadata, source


def load_planner_resources() -> tuple[
    tuple[PlannerResource, str], tuple[SkillResource, str]
]:
    """Load and validate canonical planner and discovery resources."""
    return _resource("planner"), _skill_resource()


def project_planner_policy(project: ProjectPolicy) -> PlannerPolicy:
    """Project policy is an upper bound; planner permissions never broaden it."""
    return PlannerPolicy(
        project.filesystem,
        project.shell,
        project.network,
        getattr(project, "secrets", "allow"),
    )


def harness_policy_capabilities(harness: str) -> HarnessPolicyCapabilities:
    """Return restrictions supported by each native renderer."""
    if harness == "OpenCode":
        return HarnessPolicyCapabilities(True, True, True, True)
    if harness == "Codex":
        return HarnessPolicyCapabilities(True, True, True, False)
    if harness == "Claude Code":
        return HarnessPolicyCapabilities(True, True, False, False)
    raise PlannerMaterializationError(f"Unsupported selected harness: {harness}")


def _degradations(
    policy: PlannerPolicy, capabilities: HarnessPolicyCapabilities
) -> tuple[str, ...]:
    requested = (
        ("filesystem", policy.filesystem, capabilities.filesystem),
        ("shell", policy.shell, capabilities.shell),
        ("network", policy.network, capabilities.network),
        ("secrets", policy.secrets, capabilities.secrets),
    )
    return tuple(
        f"{name} restriction cannot be enforced by the selected harness"
        for name, value, supported in requested
        if value != "allow" and not supported
    )


def _policy_text(policy: PlannerPolicy) -> str:
    return (
        "\n## Effective Harpia policy\n\n"
        f"- filesystem: `{policy.filesystem}`\n- shell: `{policy.shell}`\n"
        f"- network: `{policy.network}`\n- secrets: `{policy.secrets}`\n"
        "- direct access to the managed installation directory: `deny`\n"
        "- protected paths: `.harpia/`, native harness configuration, and "
        "the managed installation directory\n"
    )


def _render(
    harness: str,
    root: Path,
    policy: PlannerPolicy,
    *,
    primary: bool,
    include_discovery_skill: bool,
    effective_plan: PermissionPlan,
) -> tuple[ProjectFile, ...]:
    (agent, agent_body), (_skill, skill_text) = load_planner_resources()
    body = agent_body + _permission_instructions(effective_plan)
    mode = _native_mode(agent, primary)
    if harness == "OpenCode":
        agent_path = root / ".opencode/agents/planner.md"
        skill_path = root / ".opencode/skills/project-discovery/SKILL.md"
        agent_text = (
            f"---\ndescription: {agent.description}\nmode: {mode}\n"
            + yaml.safe_dump(
                {"permissions": _opencode_permission_rules(effective_plan)},
                sort_keys=False,
            )
            + "---\n"
            + body
        )
    elif harness == "Codex":
        agent_path = root / ".codex/agents/planner.toml"
        skill_path = root / ".agents/skills/project-discovery/SKILL.md"
        # Instructions are TOML basic string; no model is intentionally emitted.
        escaped = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        body += _best_effort_path_disclosure(harness)
        escaped = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        agent_text = (
            f'name = "planner"\ndescription = "{agent.description}"\n'
            f'instructions = "{escaped}"\n'
        )
    elif harness == "Claude Code":
        agent_path = root / ".claude/agents/planner.md"
        skill_path = root / ".claude/skills/project-discovery/SKILL.md"
        body += _best_effort_path_disclosure(harness)
        agent_text = (
            f"---\nname: {agent.id}\ndescription: {agent.description}\n---\n"
            + body
        )
    else:
        raise PlannerMaterializationError(f"Unsupported selected harness: {harness}")
    files = [ProjectFile(agent_path, agent_text)]
    if include_discovery_skill:
        files.append(ProjectFile(skill_path, skill_text))
    return tuple(files)


def plan_planner_materialization(
    root: Path,
    harness: str,
    policy: ProjectPolicy,
    *,
    replace_targets: tuple[Path, ...] = (),
    primary: bool = True,
    include_discovery_skill: bool = True,
) -> PlannerMaterialization:
    """Build a deterministic, root-contained no-overwrite plan without writing."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise PlannerMaterializationError(f"Project root is not a directory: {root}")
    effective = project_planner_policy(policy)
    capabilities = harness_policy_capabilities(harness)
    effective_plan = build_effective_permission_plan(
        PLANNER_PERMISSION_PROFILE,
        project_policy=policy,
        project_root=root,
        harness=harness,
    )
    degradations = tuple(
        dict.fromkeys(
            (*_degradations(effective, capabilities), *effective_plan.degradations)
        )
    )
    generated = _render(
        harness,
        root,
        effective,
        primary=primary,
        include_discovery_skill=include_discovery_skill,
        effective_plan=effective_plan,
    )
    planner_plan = resolve_agent_plan(
        "planner",
        project_policy=policy,
        project_root=root,
        harness=harness,
    )
    canonical = _stack_agent_file(planner_plan, harness, primary=primary)
    generated = (
        ProjectFile(root / canonical.path, canonical.content),
        *generated[1:],
    )
    files: list[ProjectFile] = []
    preserved: list[Path] = []
    for item in generated:
        if item.path.exists() or item.path.is_symlink():
            if item.path in replace_targets:
                files.append(
                    ProjectFile(item.path, item.content, replace_existing=True)
                )
            else:
                preserved.append(item.path)
        else:
            files.append(item)
    return PlannerMaterialization(
        tuple(files), tuple(preserved), degradations, effective, capabilities
    )


def materialize_planner(
    root: Path,
    harness: str,
    policy: ProjectPolicy,
    *,
    preview: bool = False,
    confirm_degradations: bool = False,
) -> tuple[PlannerMaterialization, ProjectWriteTransaction | None]:
    planned = plan_planner_materialization(root, harness, policy)
    if planned.degradations and not confirm_degradations and not preview:
        raise PlannerMaterializationError(
            "Planner policy degradation requires explicit confirmation."
        )
    if preview or not planned.files:
        return planned, None
    transaction = write_project_files(ProjectWritePlan(root, planned.files))
    return planned, transaction


__all__ = [
    "DEVELOPER_PROFILE_AGENTS",
    "STACK_BASE_AGENT_IDS",
    "CANONICAL_PRIMARY_AGENT_IDS",
    "CANONICAL_PROJECT_AGENT_IDS",
    "OPTIONAL_GATE_AGENT_IDS",
    "DeveloperProfileMaterialization",
    "ReviewerMaterialization",
    "materialize_agent_skills",
    "plan_context_reviewer_materialization",
    "plan_developer_profile_materialization",
    "plan_agent_skill_materialization",
    "plan_reviewer_materialization",
    "plan_stack_agent_materialization",
    "plan_bound_agent_materialization",
    "plan_adopter_materialization",
    "plan_canonical_agent_materialization",
    "PlannerMaterialization",
    "PlannerMaterializationError",
    "PlannerPolicy",
    "HarnessPolicyCapabilities",
    "PlannerResource",
    "SkillResource",
    "load_planner_resources",
    "materialize_planner",
    "plan_planner_materialization",
    "project_planner_policy",
    "harness_policy_capabilities",
]
