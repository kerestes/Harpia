from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.agents.planning import resolve_agent_plan
from harpia.permissions import (
    HarnessCapabilities,
    PermissionBoundary,
    build_effective_permission_plan,
)


def boundary(*, read=(), write=(), capabilities=None, artifacts=()):
    return PermissionBoundary(
        read_paths=tuple(read) if read else None,
        write_paths=tuple(write) if write else None,
        capabilities=frozenset(capabilities) if capabilities is not None else None,
        experiment_artifact_paths=tuple(artifacts) if artifacts else None,
    )


def test_permissive_baseline_allows_project_write_with_broad_invocation_scope() -> None:
    plan = build_effective_permission_plan(
        "read_only_review",
        invocation_scope=boundary(write=("."), capabilities={"filesystem.write"}),
    )
    assert "filesystem.write" in plan.capabilities
    assert plan.can_write("src/app.py")

def test_context_reviewer_reads_project_evidence_under_permissive_baseline() -> None:
    plan = build_effective_permission_plan(
        "context_review",
        invocation_scope=boundary(write=(".")),
    )
    assert plan.can_read("src/main.py")
    assert plan.can_read(".harpia/context/index.md")
    assert not plan.can_read(".env")
    assert plan.can_read("README.md")
    assert plan.can_write(".harpia/context/current_state.md")
    assert plan.can_write("src/app.py")

def test_adopter_uses_permissive_project_baseline() -> None:
    plan = build_effective_permission_plan("adopter")
    assert plan.can_read("src/main.py")
    assert plan.can_execute("mcp")
    assert plan.can_read(".harpia/project.yml")
    assert plan.can_write("src/main.py")
    assert plan.can_execute("shell")
    assert plan.can_execute("network")
    assert plan.can_execute("secrets")

def test_adopter_broad_invocation_scope_remains_permissive() -> None:
    plan = build_effective_permission_plan(
        "adopter",
        invocation_scope=boundary(
            read=("."),
            write=("."),
            capabilities={"filesystem.read", "filesystem.write", "mcp"}
        ),
    )
    assert plan.can_read("src/main.py")
    assert plan.can_read(".harpia/project.yml")
    assert not plan.can_read(".env")
    assert plan.can_write("src/main.py")

def test_adopter_reports_best_effort_path_scope() -> None:
    plan = build_effective_permission_plan(
        "adopter", harness=HarnessCapabilities(path_scopes=False)
    )
    assert plan.can_read("src/main.py")
    assert not plan.can_read(".env")
    assert not plan.harness_enforced_path_scopes
    assert any("path" in degradation for degradation in plan.degradations)


def test_concept_artifact_scope_rejects_repository_root_and_unsafe_areas() -> None:
    with pytest.raises(ValidationError):
        PermissionBoundary(experiment_artifact_paths=(".",))
    with pytest.raises(ValidationError):
        PermissionBoundary(experiment_artifact_paths=("src",))
    with pytest.raises(ValidationError):
        PermissionBoundary(experiment_artifact_paths=(".harpia/context",))
    with pytest.raises(ValidationError):
        PermissionBoundary(experiment_artifact_paths=(".harpia/tasks/current.md",))


def test_concept_artifact_scope_cannot_write_production_or_context_paths() -> None:
    plan = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=boundary(artifacts=(".harpia/experiments/run-1",)),
    )
    assert plan.can_write(".harpia/experiments/run-1/evidence.json")
    assert not plan.can_write("src/main.py")
    assert not plan.can_write(".harpia/context/index.md")
    assert not plan.can_write("tests/test_main.py")
    assert not plan.can_write(".harpia/context/current_state.md")
    assert not plan.can_write(".harpia/tasks/current.md")


def test_feasibility_tester_accepts_only_caller_approved_experiment_artifacts() -> None:
    plan = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=boundary(artifacts=(".harpia/experiments/run-1",)),
    )
    assert plan.can_write(".harpia/experiments/run-1/result.json")
    assert not plan.can_write("src/app.py")

    without_scope = build_effective_permission_plan("feasibility_tester")
    assert not without_scope.can_write(".harpia/experiments/run-1/result.json")


def test_implementation_scope_is_task_and_component_intersection() -> None:
    plan = build_effective_permission_plan(
        "implementation",
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src/backend",)),
        invocation_scope=boundary(write=("src/backend/api",)),
    )
    assert plan.can_write("src/backend/api/routes.py")
    assert not plan.can_write("src/backend/model.py")
    assert not plan.can_write("tests/test_api.py")


@pytest.mark.parametrize("harness", ["Codex", "Claude Code"])
def test_harness_limitations_preserve_semantic_states(harness: str) -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={
            "filesystem": "allow",
            "shell": "approve",
            "network": "approve",
            "secrets": "allow",
        }
    )
    plan = build_effective_permission_plan(
        "implementation",
        project_policy=policy,
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src",)),
        harness=harness,
    )

    assert plan.permission_for("filesystem.read") == "allow"
    assert plan.permission_for("filesystem.write") == "allow"
    assert plan.can_execute("filesystem.read")
    assert plan.can_execute("filesystem.write")
    assert plan.permission_for("shell") == "allow"
    assert plan.can_execute("shell")
    assert plan.permission_for("network") == "requires_confirmation"
    assert plan.can_execute("network", confirmed=True)
    assert plan.permission_for("harness_mcp_startup") == "deny"
    assert plan.permission_for("direct_agent_installation_access") == "deny"
    assert any("cannot be enforced" in item for item in plan.degradations)
    assert any("path restrictions" in item for item in plan.degradations)


def test_harness_unsupported_path_enforcement_is_degraded_and_not_claimed() -> None:
    plan = build_effective_permission_plan(
        "context_review",
        invocation_scope=boundary(write=(".harpia/context",)),
        harness=HarnessCapabilities(path_scopes=False),
    )
    assert plan.can_write(".harpia/context/current_state.md")
    assert not plan.can_write("src/main.py")
    assert plan.can_read("src/main.py")
    assert any("path" in item for item in plan.degradations)
    assert not plan.harness_enforced_path_scopes


@pytest.mark.parametrize(
    ("harness", "path_scopes"),
    (("OpenCode", True), ("Codex", False), ("Claude Code", False)),
)
def test_harness_path_scope_support_matches_verified_native_controls(
    harness: str,
    path_scopes: bool,
) -> None:
    assert HarnessCapabilities.for_harness(harness).path_scopes is path_scopes


def test_invalid_path_scope_fails_closed() -> None:
    with pytest.raises(ValidationError):
        PermissionBoundary(write_paths=("../outside",))


def test_resolved_agent_plan_loads_only_selected_agent() -> None:
    plan = resolve_agent_plan("reviewer")
    assert plan.agent.metadata.id == "reviewer"
    assert plan.permissions.can_write(Path("README.md"))

def test_project_policy_preserves_allow_approval_and_deny_states() -> None:
    from harpia.config.project_config import GitPolicy, ProjectPolicy

    policy = ProjectPolicy(
        preset="free-with-git-restrictions",
        network="approve",
        git=GitPolicy(
            local_mutations="deny",
            remote_writes="approve",
            destructive="deny",
            worktree="allow",
        ),
    )
    plan = build_effective_permission_plan(
        "implementation",
        project_policy=policy,
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src",)),
    )

    assert plan.permission_for("filesystem.write") == "allow"
    assert plan.can_write("src/main.py")
    assert plan.permission_for("network") == "requires_confirmation"
    assert not plan.can_execute("network")
    assert plan.can_execute("network", confirmed=True)
    assert plan.permission_for("git.local_mutations") == "deny"
    assert plan.permission_for("git.remote_writes") == "requires_confirmation"
    assert not plan.can_execute("git.remote_writes")
    assert plan.can_execute("git.remote_writes", confirmed=True)
    assert plan.permission_for("git.worktree") == "allow"
    assert plan.permission_for("unknown.operation") == "allow"
    assert plan.can_execute("unknown.operation")


@pytest.mark.parametrize(
    "profile",
    [
        "read_only_review",
        "feasibility_tester",
        "architect",
        "implementation",
        "adopter",
    ],
)
def test_repository_policy_cannot_grant_harness_startup_or_direct_installation(
    profile: str,
) -> None:
    from harpia.config.project_config import ProjectPolicy

    plan = build_effective_permission_plan(
        profile, project_policy=ProjectPolicy.free_with_git_restrictions()
    )

    assert plan.permission_for("harness_mcp_startup") == "deny"
    assert plan.permission_for("direct_agent_installation_access") == "deny"
    assert not plan.can_execute("harness_mcp_startup", confirmed=True)
    assert not plan.can_execute("direct_agent_installation_access", confirmed=True)


def test_repository_policy_preserves_architect_coordination_capability() -> None:
    from harpia.config.project_config import ProjectPolicy

    plan = build_effective_permission_plan(
        "architect", project_policy=ProjectPolicy.free_with_git_restrictions()
    )

    assert "coordinate" in plan.capabilities
    assert plan.permission_for("coordinate") == "allow"
    assert plan.can_execute("coordinate")


def test_non_architect_external_write_without_policy_requires_confirmation(
    tmp_path: Path,
) -> None:
    plan = build_effective_permission_plan(
        "implementation",
        project_root=tmp_path,
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )
    outside = tmp_path.parent / "outside.txt"

    assert plan.outside_write_permission == "requires_confirmation"
    assert not plan.can_write(outside)
    assert plan.can_write(outside, confirmed=True)


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_architect_external_directory_floor_is_confirmation_required(
    harness: str, tmp_path: Path
) -> None:
    plan = build_effective_permission_plan(
        "architect",
        harness=harness,
        project_root=tmp_path,
    )

    assert plan.outside_write_permission == "requires_confirmation"
    assert not plan.can_write(tmp_path.parent / "outside.txt", confirmed=True)


def test_architect_external_directory_floor_overrides_project_allow(
    tmp_path: Path,
) -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem_outside_write": "allow"}
    )
    plan = build_effective_permission_plan(
        "architect",
        project_policy=policy,
        project_root=tmp_path,
    )

    assert plan.outside_write_permission == "requires_confirmation"


def test_architect_external_directory_floor_overrides_project_deny(
    tmp_path: Path,
) -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem_outside_write": "deny"}
    )
    plan = build_effective_permission_plan(
        "architect",
        project_policy=policy,
        project_root=tmp_path,
    )

    assert plan.outside_write_permission == "requires_confirmation"
    assert not plan.can_write(tmp_path.parent / "outside.txt", confirmed=True)


def test_architect_external_directory_floor_does_not_remove_systemic_guards(
    tmp_path: Path,
) -> None:
    installed = tmp_path / "installed"
    plan = build_effective_permission_plan(
        "architect",
        project_root=tmp_path,
        installed_harpia_root=installed,
    )

    assert plan.outside_write_permission == "requires_confirmation"
    assert not plan.can_read(installed / "src/harpia/__init__.py")
    assert not plan.can_write(installed / "src/harpia/__init__.py", confirmed=True)
    assert not plan.can_read(tmp_path / ".env")


def test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks() -> (
    None
):
    scope = PermissionBoundary(
        temporary_workspace_paths=("/tmp/harpia-concept-1",),
        experiment_artifact_paths=(".harpia/experiments/run-1",),
        future_task_paths=(".harpia/tasks/future/concept.md",),
    )
    plan = build_effective_permission_plan("feasibility_tester", invocation_scope=scope)

    assert plan.can_write("/tmp/harpia-concept-1/output.json", confirmed=True)
    assert plan.can_write(".harpia/experiments/run-1/result.json")
    assert plan.can_write(".harpia/tasks/future/concept.md")
    assert not plan.can_write("/tmp/other/output.json")
    assert not plan.can_write(".harpia/tasks/current.md")
    assert not plan.can_write("src/main.py")


def test_feasibility_tester_delegation_is_an_intersection() -> None:
    parent = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=PermissionBoundary(
            read_paths=(".harpia/experiments/run-1",),
            temporary_workspace_paths=("/tmp/harpia-concept-1",),
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            capabilities={
                "filesystem.read",
                "filesystem.write",
                "shell",
                "subagent.spawn",
            },
        ),
    )
    child = parent.delegate(
        PermissionBoundary(
            read_paths=(".harpia/experiments/run-1",),
            write_paths=(".harpia/experiments/run-1",),
            capabilities={"filesystem.read", "filesystem.write", "shell"},
        )
    )

    assert child.can_read(".harpia/experiments/run-1/input.json")
    assert child.can_write(".harpia/experiments/run-1/result.json")
    assert not child.can_write("/tmp/harpia-concept-1/output.json")
    assert "subagent.spawn" not in child.capabilities


def test_delegated_artifact_scope_narrows_effective_write_authority() -> None:
    parent = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=PermissionBoundary(
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            future_task_paths=(".harpia/tasks/future",),
        ),
    )
    child = parent.delegate(
        PermissionBoundary(
            write_paths=(".harpia/experiments/run-1",),
            experiment_artifact_paths=(".harpia/experiments/run-1/narrow",),
            future_task_paths=(".harpia/tasks/future/narrow.md",),
        )
    )

    assert child.can_write(".harpia/experiments/run-1/narrow/evidence.json")
    assert child.can_write(".harpia/tasks/future/narrow.md")
    assert not child.can_write(".harpia/experiments/run-1/other.json")
    assert not child.can_write(".harpia/tasks/future/other.md")


def test_delegated_typed_scopes_intersect_temporary_workspace() -> None:
    parent = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=PermissionBoundary(
            temporary_workspace_paths=("/tmp/harpia-concept-1",),
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            future_task_paths=(".harpia/tasks/future",),
        ),
    )
    child = parent.delegate(
        PermissionBoundary(
            temporary_workspace_paths=("/tmp/harpia-concept-1/narrow",),
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            future_task_paths=(".harpia/tasks/future",),
        )
    )

    assert child.can_write("/tmp/harpia-concept-1/narrow/output.json", confirmed=True)
    assert not child.can_write("/tmp/harpia-concept-1/other.json")


def test_relative_root_scope_never_matches_absolute_paths() -> None:
    plan = build_effective_permission_plan(
        "feasibility_tester",
        invocation_scope=PermissionBoundary(
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            temporary_workspace_paths=("/tmp/harpia-concept-1",),
        ),
    )

    assert plan.can_read("/tmp/harpia-concept-1/input.json")
    assert plan.can_write("/tmp/harpia-concept-1/output.json", confirmed=True)
    assert not plan.can_write("/tmp/other/output.json")
    assert not plan.can_write("/etc/harpia.conf")


def test_architect_minimum_delegation_survives_project_policy() -> None:
    parent = build_effective_permission_plan("architect")
    child = parent.delegate(PermissionBoundary())
    assert child.profile == "architect"


def test_temporary_and_future_paths_are_typed_and_bounded() -> None:
    with pytest.raises(ValidationError):
        PermissionBoundary(temporary_workspace_paths=("/tmp",))
    with pytest.raises(ValidationError):
        PermissionBoundary(temporary_workspace_paths=("/var/tmp/run",))
    with pytest.raises(ValidationError):
        PermissionBoundary(future_task_paths=(".harpia/tasks/current.md",))


def test_systemic_path_guard_classifies_and_protects_reserved_roots(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    installed = tmp_path / "installed"
    plan = build_effective_permission_plan(
        "implementation",
        project_root=project,
        installed_harpia_root=installed,
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )

    assert plan.evaluate_path(project / "src/app.py").kind == "project"
    assert plan.can_write(project / "src/app.py")
    assert plan.evaluate_path(tmp_path / "outside.txt").kind == "external"
    assert not plan.can_write(tmp_path / "outside.txt")
    assert plan.can_write(tmp_path / "outside.txt", confirmed=True)
    assert (
        plan.evaluate_path(installed / "src/harpia/__init__.py").kind
        == "installed_harpia"
    )
    assert not plan.can_read(installed / "src/harpia/__init__.py")
    assert not plan.can_write(installed / "src/harpia/__init__.py", confirmed=True)


def test_secret_read_guard_is_systemic_and_preserves_ordinary_external_reads(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    ordinary = tmp_path / "ordinary.txt"
    secret = tmp_path / "nested" / ".env.production"
    secret.parent.mkdir()
    plan = build_effective_permission_plan("implementation", project_root=project)

    assert plan.can_read(project / "src/main.py")
    assert plan.can_read(ordinary)
    assert not plan.can_read(secret)


def test_secret_read_guard_uses_resolved_symlink_destination(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    secret = tmp_path / "outside" / "credentials.json"
    secret.parent.mkdir()
    secret.write_text("secret", encoding="utf-8")
    (project / "config.json").symlink_to(secret)
    plan = build_effective_permission_plan("implementation", project_root=project)

    assert plan.evaluate_path(project / "config.json").kind == "external"
    assert not plan.can_read(project / "config.json")


def test_systemic_read_guard_uses_resolved_symlink_destination(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    system_file = tmp_path / "system" / "service.conf"
    system_file.parent.mkdir()
    system_file.write_text("system", encoding="utf-8")
    (project / "service.conf").symlink_to(system_file)
    plan = build_effective_permission_plan(
        "implementation", project_root=project, system_roots=(tmp_path / "system",)
    )

    assert plan.evaluate_path(project / "service.conf").kind == "system"
    assert not plan.can_read(project / "service.conf")


def test_systemic_guard_denies_system_resources_even_with_confirmation() -> None:
    plan = build_effective_permission_plan("implementation")
    assert plan.evaluate_path("/etc/harpia.conf").kind == "system"
    assert not plan.can_write("/etc/harpia.conf", confirmed=True)


def test_external_confirmation_respects_narrow_scope(tmp_path: Path) -> None:
    project = tmp_path / "project"
    plan = build_effective_permission_plan(
        "implementation",
        project_root=project,
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src",)),
    )
    outside = tmp_path / "outside.txt"
    assert not plan.can_write(outside)
    assert not plan.can_write(outside, confirmed=True)


def test_custom_system_roots_extend_defaults_and_project_wins(tmp_path: Path) -> None:
    project = tmp_path / "project"
    plan = build_effective_permission_plan(
        "implementation",
        project_root=project,
        system_roots=(tmp_path / "reserved",),
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )
    assert plan.evaluate_path("/etc/harpia.conf").kind == "system"
    assert plan.evaluate_path(tmp_path / "reserved/file").kind == "system"
    project_under_system = tmp_path / "reserved" / "project"
    nested = build_effective_permission_plan(
        "implementation",
        project_root=project_under_system,
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )
    assert nested.evaluate_path(project_under_system / "src/app.py").kind == "project"


def test_symlink_escape_is_not_project_contained(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (project / "link").symlink_to(outside, target_is_directory=True)
    plan = build_effective_permission_plan(
        "implementation",
        project_root=project,
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )
    evaluated = plan.evaluate_path(project / "link/file.txt")
    assert evaluated.kind == "external"
    assert not plan.can_write(project / "link/file.txt")
    assert plan.can_write(project / "link/file.txt", confirmed=True)


def test_minimum_git_inspection_survives_project_deny_for_every_profile() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"git": {"inspection": "deny"}}
    )
    for profile in (
        "architect",
        "implementation",
        "context_review",
        "adopter",
        "read_only_review",
        "feasibility_tester",
        "design",
    ):
        plan = build_effective_permission_plan(profile, project_policy=policy)
        assert plan.permission_for("git.inspection") == "allow"
        assert plan.can_execute("git.inspection")
        assert "git.inspection" in plan.minimum_conflicts


def test_project_approve_remains_confirmation_for_protected_minimum() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"shell": "approve"}
    )
    plan = build_effective_permission_plan("architect", project_policy=policy)
    assert plan.permission_for("shell") == "allow"
    assert plan.can_execute("shell")


def test_project_deny_outside_minimum_remains_denied() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"secrets": "deny"}
    )
    plan = build_effective_permission_plan("implementation", project_policy=policy)
    assert plan.permission_for("secrets") == "deny"
    assert not plan.can_execute("secrets", confirmed=True)


def test_omitted_unrelated_operation_keeps_permissive_baseline() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"unknown_operations": "deny"}
    )
    plan = build_effective_permission_plan("implementation", project_policy=policy)
    assert plan.permission_for("network") == "allow"


def test_minimum_guard_does_not_broaden_task_component_scope() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny"}
    )
    plan = build_effective_permission_plan(
        "implementation",
        project_policy=policy,
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src/api",)),
        invocation_scope=boundary(write=("src/api/routes",)),
    )
    assert plan.permission_for("filesystem.write") == "allow"
    assert plan.can_write("src/api/routes/app.py")
    assert not plan.can_write("src/api/model.py")
    assert not plan.can_write("tests/test_app.py")


def test_outside_filesystem_policy_applies_to_absolute_paths() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy(
        preset="free-with-git-restrictions",
        filesystem_outside_read="deny",
        filesystem_outside_write="approve",
    )
    plan = build_effective_permission_plan(
        "implementation",
        project_policy=policy,
        task_scope=boundary(write=(".",)),
        component_scope=boundary(write=(".",)),
    )

    assert plan.can_read("src/main.py")
    assert not plan.can_read("/tmp/input.txt")
    assert not plan.can_write("/tmp/output.txt")
    assert plan.can_write("/tmp/output.txt", confirmed=True)
    assert plan.can_write("src/main.py")


def test_outside_denials_preserve_repository_filesystem_allow() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy(
        preset="free-with-git-restrictions",
        filesystem_outside_read="deny",
        filesystem_outside_write="deny",
    )
    plan = build_effective_permission_plan(
        "implementation",
        project_policy=policy,
        task_scope=boundary(write=("src",)),
        component_scope=boundary(write=("src/api",)),
        invocation_scope=boundary(write=("src/api/routes",)),
    )
    assert plan.permission_for("filesystem.write") == "allow"
    assert plan.can_write("src/api/routes/app.py")
    assert not plan.can_write("src/api/model.py")
    assert not plan.can_write("tests/test_app.py")


def test_omitted_semantic_operation_defaults_to_allow() -> None:
    plan = build_effective_permission_plan("implementation")
    assert plan.permission_for("unlisted.operation") == "allow"
    assert plan.can_execute("unlisted.operation")


def test_project_filesystem_deny_preserves_governance_minimum_paths() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny"}
    )
    architect = build_effective_permission_plan("architect", project_policy=policy)
    context_reviewer = build_effective_permission_plan(
        "context_review", project_policy=policy
    )
    assert architect.permission_for("filesystem.write") == "allow"
    assert architect.can_write(".harpia/tasks/current.md")
    assert architect.can_write("src/app.py")
    assert context_reviewer.permission_for("filesystem.write") == "allow"
    assert context_reviewer.can_write(".harpia/context/current_state.md")
    assert context_reviewer.can_write("src/app.py")


def test_protected_paths_are_still_narrowed_by_invocation_scope() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny"}
    )
    plan = build_effective_permission_plan(
        "context_review",
        project_policy=policy,
        invocation_scope=boundary(write=(".harpia/context/narrow",)),
    )
    assert plan.can_write(".harpia/context/narrow/current_state.md")
    assert not plan.can_write(".harpia/context/current_state.md")


def test_permissive_baseline_retains_only_systemic_capability_denials() -> None:
    plan = build_effective_permission_plan("read_only_review")
    assert "harness_mcp_startup" not in plan.capabilities
    assert "direct_agent_installation_access" not in plan.capabilities
    assert plan.permission_for("harness_mcp_startup") == "deny"
    assert plan.permission_for("direct_agent_installation_access") == "deny"
    assert "shell" in plan.capabilities
    assert "network" in plan.capabilities
    assert "secrets" in plan.capabilities


def test_project_mcp_access_allow_preserves_mcp_for_non_mcp_minimum() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"mcp_access": "allow"}
    )
    plan = build_effective_permission_plan(
        "read_only_review", project_policy=policy
    )
    assert "mcp" in plan.capabilities
    assert plan.permission_for("mcp") == "allow"
    assert plan.can_execute("mcp")


def test_architect_git_states_follow_project_policy_not_role_metadata() -> None:
    from harpia.config.project_config import GitPolicy, ProjectPolicy

    policy = ProjectPolicy(
        preset="free-with-git-restrictions",
        git=GitPolicy(
            local_mutations="allow",
            remote_writes="approve",
            destructive="deny",
            worktree="approve",
        ),
    )
    plan = build_effective_permission_plan("architect", project_policy=policy)
    assert plan.denied_operations == frozenset(
        {"harness_mcp_startup", "direct_agent_installation_access"}
    )
    assert plan.permission_for("git.local_mutations") == "allow"
    assert plan.permission_for("git.remote_writes") == "requires_confirmation"
    assert plan.permission_for("git.destructive") == "deny"
    assert plan.permission_for("git.worktree") == "requires_confirmation"
def test_shell_is_fixed_allow_and_not_environment_mutation_policy() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions()
    plan = build_effective_permission_plan("implementation", project_policy=policy)

    assert policy.shell == "allow"
    assert plan.permission_for("shell") == "allow"


def test_project_policy_allows_delegation_and_environment_use_but_guards_secret_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import os

    from harpia.config.project_config import ProjectPolicy

    monkeypatch.setenv("HARPIA_TEST_PERMISSION_FIXTURE", "synthetic-only")
    policy = ProjectPolicy(
        preset="free-with-git-restrictions", subagent_spawning="allow"
    )
    plan = build_effective_permission_plan("architect", project_policy=policy)

    assert plan.permission_for("subagent.spawn") == "allow"
    assert plan.can_execute("subagent.spawn")
    assert plan.permission_for("secrets") == "allow"
    assert plan.can_execute("secrets")
    fixture_value = os.getenv("HARPIA_TEST_PERMISSION_FIXTURE")
    assert fixture_value is not None
    assert not plan.can_read(tmp_path / ".env")
    assert not plan.can_read(tmp_path / "credentials.json")


def test_omitted_policy_values_preserve_permissive_resolution() -> None:
    class PartialPolicy:
        filesystem = "allow"

    plan = build_effective_permission_plan(
        "architect", project_policy=PartialPolicy()
    )

    assert plan.permission_for("subagent.spawn") == "allow"
    assert plan.permission_for("secrets") == "allow"
