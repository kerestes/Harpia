"""Fail-closed intersection of role, project, task, component and harness bounds."""

from __future__ import annotations

from fnmatch import fnmatchcase
from functools import cache
from pathlib import Path
from typing import Literal, cast

from pydantic import BaseModel, ConfigDict, Field

from .models import (
    Capability,
    EvaluatedPath,
    HarnessCapabilities,
    PathKind,
    PermissionBoundary,
    PermissionError,
    normalize_path,
)

OperationPermission = Literal["allow", "requires_confirmation", "deny"]
_SYSTEMICALLY_DENIED_OPERATIONS = frozenset(
    {"harness_mcp_startup", "direct_agent_installation_access"}
)

# Secret and credential names are systemic read guards. They apply to every
# effective plan; role-specific generated/native-directory restrictions do not.
_SECRET_READ_DENIALS = (
    "**/.env*",
    ".env*",
    "**/secrets",
    "**/secrets/**",
    "**/secrets.*",
    "secrets.*",
    "**/.secrets",
    "**/.secrets/**",
    "**/credentials",
    "**/credentials/**",
    "**/credentials.*",
    "credentials.*",
    "**/.netrc",
    ".netrc",
    "**/service-account*.json",
    "service-account*.json",
    "**/.ssh",
    "**/.ssh/**",
    "**/.aws",
    "**/.aws/**",
    "**/.azure",
    "**/.azure/**",
    "**/certs",
    "**/certs/**",
    "**/certificates",
    "**/certificates/**",
    "**/*.pem",
    "**/*.key",
    "**/*.p12",
    "**/*.pfx",
    "**/*.jks",
    "**/id_rsa*",
    "**/id_ed25519*",
)


_OPERATION_CAPABILITIES: dict[str, Capability] = {
    "filesystem.read": "filesystem.read",
    "filesystem.write": "filesystem.write",
    "shell": "shell",
    "network": "network",
    "secrets": "secrets",
    "git.inspection": "git",
    "git.local_mutations": "git",
    "git.remote_writes": "git",
    "git.destructive": "git",
    "git.worktree": "git",
    "docker.inspection": "docker",
    "docker.builds_and_runs": "docker",
    "docker.privileged": "docker",
    "docker.host_mounts": "docker",
    "docker.destructive": "docker",
    "mcp": "mcp",
    "subagent.spawn": "subagent.spawn",
    "coordinate": "coordinate",
    "harness_mcp_startup": "harness_mcp_startup",
    "direct_agent_installation_access": "direct_agent_installation_access",
}


def _operation_permission(value: object) -> OperationPermission:
    if value == "allow":
        return "allow"
    if value == "approve":
        return "requires_confirmation"
    return "deny"


class PermissionProfile(BaseModel):
    """Role baseline; read-denial patterns cannot be widened by later scopes."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str
    capabilities: frozenset[Capability]
    read_paths: tuple[str, ...]
    write_paths: tuple[str, ...]
    read_denied_paths: tuple[str, ...] = ()
    required_scopes: frozenset[str] = frozenset()
    denied_operations: frozenset[str] = frozenset()


class PermissionPlan(BaseModel):
    """Effective, typed authority for one selected agent invocation."""

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    profile: str
    capabilities: frozenset[Capability]
    read_paths: tuple[str, ...]
    read_denied_paths: tuple[str, ...]
    write_paths: tuple[str, ...]
    temporary_workspace_paths: tuple[str, ...] = ()
    experiment_artifact_paths: tuple[str, ...] = ()
    future_task_paths: tuple[str, ...] = ()
    permissions: dict[str, OperationPermission] = Field(default_factory=dict)
    degradations: tuple[str, ...] = ()
    harness_enforced_path_scopes: bool = True
    denied_operations: frozenset[str] = frozenset()
    minimum_conflicts: tuple[str, ...] = ()
    project_root: Path | None = None
    installed_harpia_root: Path | None = None
    system_roots: tuple[Path, ...] = ()
    outside_read_permission: OperationPermission = "allow"
    outside_write_permission: OperationPermission = "requires_confirmation"
    outside_policy_applied: bool = False
    outside_write_capability: bool = True

    @property
    def operation_permissions(self) -> dict[str, OperationPermission]:
        """Return semantic operation states for adapter/runtime consumers."""

        return self.permissions

    def permission_for(self, operation: str) -> OperationPermission:
        """Return allow for an omitted operation declaration."""

        return self.permissions.get(operation, "allow")

    def requires_confirmation(self, operation: str) -> bool:
        return self.permission_for(operation) == "requires_confirmation"

    def can_execute(self, operation: str, *, confirmed: bool = False) -> bool:
        state = self.permission_for(operation)
        return state == "allow" or (state == "requires_confirmation" and confirmed)

    def can_read(self, path: str | Path, *, confirmed: bool = False) -> bool:
        # Outside policy is an additional narrowing layer. It can never grant
        # filesystem authority that the effective role/scope plan removed.
        if not self.can_execute("filesystem.read", confirmed=confirmed):
            return False
        evaluated = self.evaluate_path(path)
        if evaluated.kind in {"system", "installed_harpia"}:
            return False
        scoped_path = str(evaluated.path)
        if evaluated.kind == "project" and self.project_root:
            scoped_path = str(evaluated.path.relative_to(self.project_root))
        readable = _contains(self.read_paths, scoped_path)
        if evaluated.kind == "external" and "." in self.read_paths:
            readable = True
        if not readable or _matches_any_read_deny(self.read_denied_paths, scoped_path):
            return False
        if evaluated.kind == "external":
            state = self.outside_read_permission
            return state == "allow" or (state == "requires_confirmation" and confirmed)
        return True

    def evaluate_path(self, path: str | Path) -> EvaluatedPath:
        """Classify a path before applying filesystem permission semantics."""
        candidate = Path(path).expanduser()
        if not candidate.is_absolute():
            candidate = (self.project_root or Path.cwd()) / candidate
        try:
            candidate = candidate.resolve(strict=False)
        except (OSError, RuntimeError) as exc:
            raise PermissionError("unable to resolve permission path safely") from exc
        if self.installed_harpia_root and _within(
            candidate, self.installed_harpia_root
        ):
            kind = "installed_harpia"
        elif _within(candidate, self.project_root or Path.cwd()):
            kind = "project"
        elif any(_within(candidate, root) for root in self.system_roots):
            kind = "system"
        else:
            kind = "external"
        return EvaluatedPath(path=candidate, kind=cast("PathKind", kind))

    def can_write(self, path: str | Path, *, confirmed: bool = False) -> bool:
        if not self.can_execute("filesystem.write", confirmed=confirmed):
            return False
        evaluated = self.evaluate_path(path)
        if evaluated.kind in {"system", "installed_harpia"}:
            return False
        if evaluated.kind == "external":
            # Relative scopes never authorize an absolute outside target.
            scoped = str(evaluated.path)
            scoped_allowed = _contains(self.write_paths, ".") or _contains(
                self.write_paths, scoped
            ) or _contains(self.temporary_workspace_paths, scoped)
            if not scoped_allowed:
                return False
            if not self.outside_write_capability:
                return False
            state = self.outside_write_permission
            return state == "allow" or (state == "requires_confirmation" and confirmed)
        scoped_path = str(evaluated.path)
        if evaluated.kind == "project" and self.project_root:
            scoped_path = str(evaluated.path.relative_to(self.project_root))
        return _contains(self.write_paths, scoped_path) or _contains(
            self.temporary_workspace_paths, str(path)
        )

    def delegate(self, boundary: PermissionBoundary) -> PermissionPlan:
        """Return a child plan strictly intersected with this effective plan."""
        if not self.can_execute("subagent.spawn"):
            raise PermissionError("subagent delegation requires subagent.spawn")
        capabilities, reads, writes = _apply_boundary(
            self.capabilities, self.read_paths, self.write_paths, boundary
        )
        temporary = _intersect(
            self.temporary_workspace_paths, boundary.temporary_workspace_paths or ()
        )
        artifacts = _intersect(
            self.experiment_artifact_paths, boundary.experiment_artifact_paths or ()
        )
        future = _intersect(self.future_task_paths, boundary.future_task_paths or ())
        if (
            boundary.experiment_artifact_paths is not None
            or boundary.future_task_paths is not None
        ):
            typed_writes = tuple((*artifacts, *future))
            writes = tuple(
                sorted(
                    {
                        narrowed
                        for current in writes
                        for narrowed in _intersect((current,), typed_writes)
                    }
                    | set(typed_writes)
                )
            )
        permissions = {
            operation: (
                state if _OPERATION_CAPABILITIES[operation] in capabilities else "deny"
            )
            for operation, state in self.permissions.items()
        }
        return PermissionPlan(
            profile=self.profile,
            capabilities=capabilities,
            read_paths=reads,
            read_denied_paths=self.read_denied_paths,
            write_paths=writes,
            temporary_workspace_paths=temporary,
            experiment_artifact_paths=artifacts,
            future_task_paths=future,
            permissions=permissions,
            degradations=self.degradations,
            harness_enforced_path_scopes=self.harness_enforced_path_scopes,
            denied_operations=self.denied_operations,
            minimum_conflicts=self.minimum_conflicts,
            project_root=self.project_root,
            installed_harpia_root=self.installed_harpia_root,
            system_roots=self.system_roots,
            outside_read_permission=self.outside_read_permission,
            outside_write_permission=self.outside_write_permission,
            outside_policy_applied=self.outside_policy_applied,
            outside_write_capability=self.outside_write_capability
        )


def _within(candidate: Path, root: Path) -> bool:
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _contains(scopes: tuple[str, ...], path: str) -> bool:
    candidate = path.strip().replace("\\", "/")
    if candidate.startswith("/"):
        if any(part in {"", ".", ".."} for part in candidate.split("/")[1:]):
            return False
        return any(
            scope.startswith("/")
            and (candidate == scope or candidate.startswith(scope + "/"))
            for scope in scopes
        )
    try:
        candidate = normalize_path(candidate)
    except PermissionError:
        return False
    return any(
        scope == "." or candidate == scope or candidate.startswith(scope + "/")
        for scope in scopes
    )


def _matches_any_read_deny(patterns: tuple[str, ...], path: str) -> bool:
    """Match immutable, case-insensitive path globs; ``**`` spans path segments."""
    candidate = path.strip().replace("\\", "/").casefold()
    if candidate.startswith("/"):
        # Absolute paths are used for resolved external destinations. Keep
        # their components so a recursive secret pattern cannot be bypassed by
        # a symlink or by spelling the path absolutely.
        path_parts = tuple(part for part in candidate.split("/") if part)
    else:
        try:
            candidate = normalize_path(candidate)
        except PermissionError:
            return False
        path_parts = tuple(candidate.split("/"))

    def matches(pattern: str) -> bool:
        pattern_parts = tuple(pattern.casefold().split("/"))

        @cache
        def visit(pattern_index: int, path_index: int) -> bool:
            if pattern_index == len(pattern_parts):
                return path_index == len(path_parts)
            segment = pattern_parts[pattern_index]
            if segment == "**":
                return visit(pattern_index + 1, path_index) or (
                    path_index < len(path_parts)
                    and visit(pattern_index, path_index + 1)
                )
            return (
                path_index < len(path_parts)
                and fnmatchcase(path_parts[path_index], segment)
                and visit(pattern_index + 1, path_index + 1)
            )

        return visit(0, 0)

    return any(matches(pattern) for pattern in patterns)


def _intersect(left: tuple[str, ...], right: tuple[str, ...]) -> tuple[str, ...]:
    result: set[str] = set()
    for one in left:
        for two in right:
            if one == two or one == "." or two == ".":
                result.add(two if one == "." else one)
            elif one.startswith(two + "/"):
                result.add(one)
            elif two.startswith(one + "/"):
                result.add(two)
    return tuple(sorted(result))


def _apply_boundary(
    capabilities: frozenset[Capability],
    read_paths: tuple[str, ...],
    write_paths: tuple[str, ...],
    boundary: PermissionBoundary | None,
) -> tuple[frozenset[Capability], tuple[str, ...], tuple[str, ...]]:
    if boundary is None:
        return capabilities, read_paths, write_paths
    if boundary.capabilities is not None:
        capabilities = frozenset(capabilities.intersection(boundary.capabilities))
    if boundary.read_paths is not None:
        read_paths = _intersect(read_paths, boundary.read_paths)
    if boundary.write_paths is not None:
        write_paths = _intersect(write_paths, boundary.write_paths)
    return capabilities, read_paths, write_paths


def _profile(name: str) -> PermissionProfile:
    common_read: tuple[str, ...] = (".",)
    secret_read_denials = _SECRET_READ_DENIALS
    generated_read_denials = (
        "**/.git",
        "**/.git/**",
        "**/node_modules",
        "**/node_modules/**",
        "**/vendor",
        "**/vendor/**",
        "**/.venv",
        "**/.venv/**",
        "**/build",
        "**/build/**",
        "**/dist",
        "**/dist/**",
        "**/.next",
        "**/.next/**",
        "**/target",
        "**/target/**",
        "**/coverage",
        "**/coverage/**",
        "**/.cache",
        "**/.cache/**",
    )
    if name == "architect":
        return PermissionProfile(
            name=name,
            capabilities=frozenset({"filesystem.read", "git", "coordinate"}),
            read_paths=common_read,
            write_paths=(),
            denied_operations=frozenset(
                {
                    "git.local_mutations",
                    "git.remote_writes",
                    "git.destructive",
                    "git.worktree",
                }
            ),
        )
    if name == "feasibility_tester":
        return PermissionProfile(
            name=name,
            capabilities=frozenset(
                {"filesystem.read", "filesystem.write", "shell", "subagent.spawn"}
            ),
            read_paths=common_read,
            write_paths=("__experiment_artifact__",),
            required_scopes=frozenset({"experiment_artifact"}),
        )
    if name == "implementation":
        return PermissionProfile(
            name=name,
            capabilities=frozenset(
                {"filesystem.read", "filesystem.write", "shell", "git", "network"}
            ),
            read_paths=common_read,
            write_paths=(".",),
            required_scopes=frozenset({"task", "component"}),
        )
    if name == "express_implementation":
        return PermissionProfile(
            name=name,
            capabilities=frozenset(
                {
                    "filesystem.read",
                    "filesystem.write",
                    "shell",
                    "git",
                    "mcp",
                    "coordinate",
                }
            ),
            read_paths=common_read,
            write_paths=(".",),
            required_scopes=frozenset({"task", "component"}),
            denied_operations=frozenset(
                {
                    "network",
                    "git.remote_writes",
                    "git.destructive",
                    "git.worktree",
                }
            ),
        )
    if name == "design":
        return PermissionProfile(
            name=name,
            capabilities=frozenset({"filesystem.read", "filesystem.write", "shell"}),
            read_paths=common_read,
            write_paths=(".",),
            required_scopes=frozenset({"task", "component"}),
        )
    if name == "read_only_review":
        return PermissionProfile(
            name=name,
            capabilities=frozenset({"filesystem.read", "coordinate"}),
            read_paths=common_read,
            write_paths=(),
        )
    if name == "adopter":
        return PermissionProfile(
            name=name,
            capabilities=frozenset({"filesystem.read", "mcp", "coordinate"}),
            read_paths=common_read,
            write_paths=(),
            read_denied_paths=(
                *secret_read_denials,
                *generated_read_denials,
                ".harpia",
                "**/.harpia",
                ".harpia/project.yml",
                ".harpia/tasks/**",
                ".harpia/agents/**",
                ".harpia/skills/**",
                "**/.harpia/project.yml",
                "**/.harpia/tasks/**",
                "**/.harpia/agents/**",
                "**/.harpia/skills/**",
                ".opencode",
                ".opencode/**",
                "**/.opencode",
                "**/.opencode/**",
                ".codex",
                ".codex/**",
                "**/.codex",
                "**/.codex/**",
                ".claude",
                ".claude/**",
                "**/.claude",
                "**/.claude/**",
            ),
        )
    if name == "context_review":
        return PermissionProfile(
            name=name,
            capabilities=frozenset({"filesystem.read", "filesystem.write"}),
            read_paths=common_read,
            write_paths=(".harpia/context",),
            read_denied_paths=(
                *secret_read_denials,
                *generated_read_denials,
                "**/.opencode",
                "**/.opencode/**",
                "**/.codex",
                "**/.codex/**",
                "**/.claude",
                "**/.claude/**",
            ),
        )
    raise PermissionError(f"unknown permission profile: {name}")


_MINIMUM_OPERATIONS: dict[str, frozenset[str]] = {
    "architect": frozenset(
        {
            "filesystem.read",
            "filesystem.write",
            "shell",
            "mcp",
            "coordinate",
            "subagent.spawn",
            "git.inspection",
        }
    ),
    "implementation": frozenset(
        {"filesystem.read", "filesystem.write", "shell", "git.inspection"}
    ),
    "express_implementation": frozenset(
        {
            "filesystem.read",
            "filesystem.write",
            "shell",
            "git.inspection",
            "mcp",
            "coordinate",
        }
    ),
    "context_review": frozenset(
        {"filesystem.read", "filesystem.write", "git.inspection"}
    ),
    "adopter": frozenset({"filesystem.read", "mcp", "git.inspection"}),
    "read_only_review": frozenset({"filesystem.read", "git.inspection"}),
    "feasibility_tester": frozenset(
        {"filesystem.read", "filesystem.write", "shell", "git.inspection"}
    ),
    "design": frozenset(
        {"filesystem.read", "filesystem.write", "shell", "git.inspection"}
    ),
}


_MINIMUM_WRITE_PATHS: dict[str, tuple[str, ...]] = {
    "architect": (".harpia/tasks",),
    "context_review": (".harpia/context",),
}


def _minimum_write_paths(profile: str) -> tuple[str, ...]:
    return _MINIMUM_WRITE_PATHS.get(profile, ())


def _minimum_capabilities(profile: str) -> frozenset[Capability]:
    return frozenset(
        _OPERATION_CAPABILITIES[operation]
        for operation in _MINIMUM_OPERATIONS.get(profile, frozenset())
    )


def _project_operation_value(project_policy: object, operation: str) -> object:
    git = getattr(project_policy, "git", None)
    docker = getattr(project_policy, "docker", None)
    fields: dict[str, object] = {
        "filesystem.read": getattr(project_policy, "filesystem", "deny"),
        "filesystem.write": getattr(project_policy, "filesystem", "deny"),
        "shell": getattr(project_policy, "shell", "deny"),
        "network": getattr(project_policy, "network", "deny"),
        "secrets": getattr(project_policy, "secrets", "allow"),
        "git.inspection": getattr(git, "inspection", "deny"),
        "git.local_mutations": getattr(git, "local_mutations", "deny"),
        "git.remote_writes": getattr(git, "remote_writes", "deny"),
        "git.destructive": getattr(git, "destructive", "deny"),
        "git.worktree": getattr(git, "worktree", "deny"),
        "docker.inspection": getattr(docker, "inspection", "deny"),
        "docker.builds_and_runs": getattr(docker, "builds_and_runs", "deny"),
        "docker.privileged": getattr(docker, "privileged", "deny"),
        "docker.host_mounts": getattr(docker, "host_mounts", "deny"),
        "docker.destructive": getattr(docker, "destructive", "deny"),
        "mcp": getattr(project_policy, "mcp_access", "deny"),
        "subagent.spawn": getattr(project_policy, "subagent_spawning", "allow"),
        "harness_mcp_startup": getattr(
            project_policy, "harness_mcp_startup", "deny"
        ),
        "direct_agent_installation_access": getattr(
            project_policy, "direct_agent_installation_access", "deny"
        ),
    }
    return fields.get(operation, "allow")


def _project_boundary(project_policy: object | None) -> PermissionBoundary | None:
    if project_policy is None:
        return None
    if isinstance(project_policy, PermissionBoundary):
        return project_policy
    # ProjectPolicy is intentionally translated here; it remains a semantic
    # project policy and does not become a shell-command permission manifest.
    capabilities: set[str] = set()
    # Repository-relative filesystem access is fixed allow; outside values
    # narrow only absolute-path checks and must not remove this capability.
    capabilities.update({"filesystem.read", "filesystem.write"})
    for field in ("shell", "network", "secrets", "mcp"):
        default = "allow" if field == "secrets" else "deny"
        value = getattr(project_policy, field, default)
        if value in {"allow", "approve"}:
            capabilities.add(field)
    git = getattr(project_policy, "git", None)
    if git is not None and any(
        getattr(git, field, "deny") in {"allow", "approve"}
        for field in (
            "inspection",
            "local_mutations",
            "remote_writes",
            "destructive",
            "worktree",
        )
    ):
        capabilities.add("git")
    docker = getattr(project_policy, "docker", None)
    if docker is not None and any(
        getattr(docker, field, "deny") in {"allow", "approve"}
        for field in (
            "inspection",
            "builds_and_runs",
            "privileged",
            "host_mounts",
            "destructive",
        )
    ):
        capabilities.add("docker")
    if getattr(project_policy, "subagent_spawning", "allow") in {"allow", "approve"}:
        capabilities.add("subagent.spawn")
    return PermissionBoundary(
        capabilities=frozenset(capabilities), name="project_policy"
    )


def _apply_project_policy(
    capabilities: frozenset[Capability],
    read_paths: tuple[str, ...],
    write_paths: tuple[str, ...],
    project_policy: object | None,
) -> tuple[frozenset[Capability], tuple[str, ...], tuple[str, ...]]:
    if project_policy is None or isinstance(project_policy, PermissionBoundary):
        return (
            _apply_boundary(capabilities, read_paths, write_paths, project_policy)
            if isinstance(project_policy, PermissionBoundary)
            else (capabilities, read_paths, write_paths)
        )

    # Project allow/approve values never narrow the permissive baseline.
    # Denials are applied to coarse capabilities where they have one-to-one
    # meaning; operation-level denials remain explicit in the operation map.
    denied = {
        field
        for field in ("shell", "network", "secrets")
        if getattr(
            project_policy, field, "allow" if field == "secrets" else "deny"
        ) == "deny"
    }
    if getattr(project_policy, "mcp_access", "deny") == "deny":
        denied.add("mcp")
    filesystem_denied = getattr(project_policy, "filesystem", "deny") == "deny"
    if filesystem_denied:
        denied.update({"filesystem.read", "filesystem.write"})
    capabilities = frozenset(
        capability for capability in capabilities if capability not in denied
    )
    return capabilities, read_paths, write_paths


def _operation_permissions(
    project_policy: object | None,
    capabilities: frozenset[Capability],
    denied_operations: frozenset[str] = frozenset(),
    protected_operations: frozenset[str] = frozenset(),
) -> dict[str, OperationPermission]:
    """Translate semantic policy values after all capability intersections."""

    if project_policy is None or isinstance(project_policy, PermissionBoundary):
        values: dict[str, object] = {}
    else:
        git = getattr(project_policy, "git", None)
        docker = getattr(project_policy, "docker", None)
        values = {
            "filesystem.read": "allow",
            "filesystem.write": "allow",
            "filesystem_outside_read": getattr(
                project_policy, "filesystem_outside_read", "deny"
            ),
            "filesystem_outside_write": getattr(
                project_policy, "filesystem_outside_write", "deny"
            ),
            "shell": "allow",
            "network": getattr(project_policy, "network", "deny"),
            "secrets": getattr(project_policy, "secrets", "allow"),
            "git.inspection": getattr(git, "inspection", "deny"),
            "git.local_mutations": getattr(git, "local_mutations", "deny"),
            "git.remote_writes": getattr(git, "remote_writes", "deny"),
            "git.destructive": getattr(git, "destructive", "deny"),
            "git.worktree": getattr(git, "worktree", "deny"),
            "docker.inspection": getattr(docker, "inspection", "deny"),
            "docker.builds_and_runs": getattr(docker, "builds_and_runs", "deny"),
            "docker.privileged": getattr(docker, "privileged", "deny"),
            "docker.host_mounts": getattr(docker, "host_mounts", "deny"),
            "docker.destructive": getattr(docker, "destructive", "deny"),
            "mcp": getattr(project_policy, "mcp_access", "deny"),
            "subagent.spawn": getattr(project_policy, "subagent_spawning", "allow"),
            "harness_mcp_startup": getattr(
                project_policy, "harness_mcp_startup", "deny"
            ),
            "direct_agent_installation_access": getattr(
                project_policy, "direct_agent_installation_access", "deny"
            ),
        }

    result: dict[str, OperationPermission] = {}
    for operation, capability in _OPERATION_CAPABILITIES.items():
        if operation in denied_operations:
            result[operation] = "deny"
        elif capability not in capabilities:
            result[operation] = "deny"
        elif project_policy is None or isinstance(project_policy, PermissionBoundary):
            result[operation] = "allow"
        elif operation in values:
            state = _operation_permission(values[operation])
            if operation in protected_operations and values[operation] == "deny":
                state = "allow"
            result[operation] = state
        else:
            # A role capability not represented by repository policy remains
            # available when it survives the role/scope intersections.
            result[operation] = "allow"
    return result


def _harness(value: HarnessCapabilities | str | None) -> HarnessCapabilities | None:
    if value is None:
        return None
    return HarnessCapabilities.for_harness(value) if isinstance(value, str) else value


def build_effective_permission_plan(
    profile: str,
    *,
    project_policy: object | None = None,
    task_scope: PermissionBoundary | None = None,
    component_scope: PermissionBoundary | None = None,
    invocation_scope: PermissionBoundary | None = None,
    harness: HarnessCapabilities | str | None = None,
    project_root: str | Path | None = None,
    installed_harpia_root: str | Path | None = None,
    system_roots: tuple[str | Path, ...] | None = None,
) -> PermissionPlan:
    """Build permissions by intersection; no layer can broaden the baseline."""

    role = _profile(profile)
    protected_operations = _MINIMUM_OPERATIONS.get(profile, frozenset())
    role_denied_operations = frozenset(
        {
            *_SYSTEMICALLY_DENIED_OPERATIONS,
            *(role.denied_operations if profile == "express_implementation" else ()),
        }
    )
    protected_capabilities = _minimum_capabilities(profile)
    protected_write_paths = _minimum_write_paths(profile)
    systemic_capabilities = frozenset(
        _OPERATION_CAPABILITIES[operation]
        for operation in _SYSTEMICALLY_DENIED_OPERATIONS
    )
    capabilities = frozenset(_OPERATION_CAPABILITIES.values()).difference(
        systemic_capabilities
    )
    read_paths: tuple[str, ...] = (".",)
    read_denied_paths: tuple[str, ...] = _SECRET_READ_DENIALS
    write_paths: tuple[str, ...] = (".",)
    temporary_workspace_paths: tuple[str, ...] = ()
    experiment_artifact_paths: tuple[str, ...] = ()
    future_task_paths: tuple[str, ...] = ()
    degradations: list[str] = []
    capabilities, read_paths, write_paths = _apply_project_policy(
        capabilities, read_paths, write_paths, project_policy
    )
    # Project policy can narrow only non-protected mission capabilities.
    capabilities = capabilities.union(protected_capabilities)
    # Protected mission paths are restored before execution-scope narrowing.
    if (
        project_policy is not None
        and not isinstance(project_policy, PermissionBoundary)
        and getattr(project_policy, "filesystem", "deny") == "deny"
    ):
        if protected_write_paths:
            write_paths = protected_write_paths
        elif role.required_scopes:
            write_paths = (".",)
    else:
        write_paths = tuple(dict.fromkeys((*write_paths, *protected_write_paths)))

    if "task" in role.required_scopes:
        if task_scope is None:
            write_paths = ()
        else:
            capabilities, read_paths, write_paths = _apply_boundary(
                capabilities, read_paths, write_paths, task_scope
            )
            if task_scope.write_paths is None:
                write_paths = ()
    if "component" in role.required_scopes:
        if component_scope is None:
            write_paths = ()
        else:
            capabilities, read_paths, write_paths = _apply_boundary(
                capabilities, read_paths, write_paths, component_scope
            )
            if component_scope.write_paths is None:
                write_paths = ()
    if "experiment_artifact" in role.required_scopes:
        artifacts = (
            invocation_scope.experiment_artifact_paths if invocation_scope else None
        )
        experiment_artifact_paths = _intersect((".",), artifacts or ())
        write_paths = experiment_artifact_paths
    if role.name == "feasibility_tester" and invocation_scope is not None:
        temporary_workspace_paths = invocation_scope.temporary_workspace_paths or ()
        future_task_paths = invocation_scope.future_task_paths or ()
        write_paths = tuple(dict.fromkeys((*write_paths, *future_task_paths)))
    capabilities, read_paths, write_paths = _apply_boundary(
        capabilities, read_paths, write_paths, invocation_scope
    )
    # The experiment marker is never an externally reportable path.
    write_paths = tuple(
        path for path in write_paths if path != "__experiment_artifact__"
    )

    native = _harness(harness)
    enforced_paths = True
    if native is not None:
        support = {
            "filesystem.read": native.filesystem_read,
            "filesystem.write": native.filesystem_write,
            "shell": native.shell,
            "git": native.git,
            "docker": native.docker,
            "network": native.network,
            "secrets": native.secrets,
        }
        for capability, supported in support.items():
            if capability in capabilities and not supported:
                # Native capability support is an enforcement concern, not a
                # semantic permission decision. Preserve the selected
                # allow/confirmation state and disclose the degradation.
                degradations.append(
                    f"{capability} restriction cannot be enforced by selected harness"
                )
        bounded_paths = bool(read_denied_paths) or any(
            path != "." for path in (*read_paths, *write_paths)
        )
        if bounded_paths and not native.path_scopes:
            enforced_paths = False
            degradations.append(
                "per-agent filesystem path restrictions are best-effort; "
                "selected harness does not enforce them natively"
            )
    resolved_project = (
        Path(project_root).expanduser().resolve()
        if project_root
        else Path.cwd().resolve()
    )
    if installed_harpia_root is None:
        from harpia.config.paths import managed_installation_path

        installed_harpia_root = managed_installation_path()
    installed_root = Path(installed_harpia_root).expanduser().resolve()
    default_system_roots = ("/etc", "/usr", "/bin", "/sbin", "/lib", "/var")
    configured_system_roots = tuple(system_roots or ())
    reserved_roots = tuple(
        dict.fromkeys(
            Path(item).expanduser().resolve()
            for item in (*default_system_roots, *configured_system_roots)
        )
    )
    minimum_conflicts = tuple(
        operation
        for operation in protected_operations
        if project_policy is not None
        and not isinstance(project_policy, PermissionBoundary)
        and _project_operation_value(project_policy, operation) == "deny"
    )
    degradations.extend(
        f"protected minimum overrides project deny: {operation}"
        for operation in minimum_conflicts
    )
    outside_write_permission = (
        _operation_permission(
            getattr(project_policy, "filesystem_outside_write", "approve")
        )
        if project_policy is not None
        and not isinstance(project_policy, PermissionBoundary)
        else "requires_confirmation"
    )
    if profile == "architect" and outside_write_permission != "requires_confirmation":
        outside_write_permission = "requires_confirmation"
    return PermissionPlan(
        profile=role.name,
        capabilities=capabilities,
        read_paths=read_paths,
        read_denied_paths=read_denied_paths,
        write_paths=write_paths,
        temporary_workspace_paths=temporary_workspace_paths,
        experiment_artifact_paths=experiment_artifact_paths,
        future_task_paths=future_task_paths,
        permissions=_operation_permissions(
            project_policy,
            capabilities,
            role_denied_operations,
            protected_operations,
        ),
        denied_operations=role_denied_operations,
        minimum_conflicts=minimum_conflicts,
        outside_read_permission=(
            _operation_permission(
                getattr(project_policy, "filesystem_outside_read", "allow")
            )
            if project_policy is not None
            and not isinstance(project_policy, PermissionBoundary)
            else "allow"
        ),
        outside_write_permission=outside_write_permission,
        outside_policy_applied=(
            project_policy is not None
            and not isinstance(project_policy, PermissionBoundary)
        ),
        outside_write_capability="filesystem.write" in role.capabilities,
        degradations=tuple(degradations),
        harness_enforced_path_scopes=enforced_paths,
        project_root=resolved_project,
        installed_harpia_root=installed_root,
        system_roots=reserved_roots,
    )


def permission_profile(name: str) -> PermissionProfile:
    """Return one immutable role baseline for inspection and resolution."""

    return _profile(name)


resolve_permissions = build_effective_permission_plan
baseline_profile = permission_profile

__all__ = [
    "PermissionPlan",
    "PermissionProfile",
    "OperationPermission",
    "build_effective_permission_plan",
    "permission_profile",
    "baseline_profile",
    "resolve_permissions",
]
