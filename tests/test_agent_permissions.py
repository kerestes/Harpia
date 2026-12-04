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


def test_reviewers_and_gates_are_read_only_even_with_broad_invocation_scope() -> None:
    plan = build_effective_permission_plan(
        "read_only_review",
        invocation_scope=boundary(write=(".",), capabilities={"filesystem.write"}),
    )
    assert "filesystem.write" not in plan.capabilities
    assert not plan.can_write("src/app.py")


def test_context_reviewer_reads_project_evidence_but_writes_only_context() -> None:
    plan = build_effective_permission_plan(
        "context_review",
        invocation_scope=boundary(write=(".",)),
    )
    assert plan.can_read("src/main.py")
    assert plan.can_read(".harpia/context/index.md")
    assert not plan.can_read(".env")
    assert not plan.can_read("config/.env.production")
    assert not plan.can_read("secrets/provider.json")
    assert not plan.can_read(".opencode/agents/context-reviewer.md")
    assert plan.can_write(".harpia/context/current_state.md")
    assert not plan.can_write("src/app.py")


def test_adopter_can_read_and_use_mcp_without_write_or_shell() -> None:
    plan = build_effective_permission_plan("adopter")
    assert plan.can_read("src/main.py")
    assert plan.can_execute("mcp")
    assert plan.can_read(".harpia/context/index.md")
    assert not plan.can_read(".harpia/project.yml")
    assert not plan.can_read(".harpia/tasks/current.md")
    assert not plan.can_read(".opencode/opencode.json")
    assert not plan.can_read(".git/config")
    assert not plan.can_read("node_modules/pkg/package.json")
    assert not plan.can_read(".env")
    assert not plan.can_read("config/.env.production")
    assert not plan.can_read("secrets/provider.json")
    assert not plan.can_read("secrets.json")
    assert not plan.can_read("config/credentials.yaml")
    assert not plan.can_read(".netrc")
    assert not plan.can_read("service-account.json")
    assert not plan.can_read("secrets.json")
    assert not plan.can_read("config/credentials.yaml")
    assert not plan.can_read(".netrc")
    assert not plan.can_read("service-account.json")
    assert not plan.can_read("secrets.json")
    assert not plan.can_read("config/credentials.yaml")
    assert not plan.can_read(".netrc")
    assert not plan.can_read("service-account.json")
    assert not plan.can_read("certs/service.pem")
    assert not plan.can_read("certs/archive.p12")
    assert not plan.can_write("src/main.py")
    assert not plan.can_execute("shell")
    assert not plan.can_execute("network")
    assert not plan.can_execute("secrets")


def test_adopter_denied_read_paths_survive_a_broad_invocation_scope() -> None:
    plan = build_effective_permission_plan(
        "adopter",
        invocation_scope=boundary(
            read=(".",),
            write=(".",),
            capabilities={"filesystem.read", "filesystem.write", "mcp"},
        ),
    )

    assert plan.can_read("src/main.py")
    assert not plan.can_read(".harpia/project.yml")
    assert not plan.can_read(".env")
    assert not plan.can_read("nested/config/.env.production")
    assert not plan.can_read("nested/secrets/provider.json")
    assert not plan.can_read("nested/secrets.json")
    assert not plan.can_read("nested/credentials.yaml")
    assert not plan.can_read("nested/.netrc")
    assert not plan.can_read("nested/service-account.json")
    assert not plan.can_read("nested/certs/service.pem")
    assert not plan.can_write("src/main.py")


def test_adopter_reports_best_effort_path_scope() -> None:
    plan = build_effective_permission_plan(
        "adopter",
        harness=HarnessCapabilities(path_scopes=False),
    )

    assert plan.can_read("src/main.py")
    assert not plan.can_read(".env")
    assert plan.can_read(".harpia/context/index.md")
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
        "concept_tester",
        invocation_scope=boundary(artifacts=(".harpia/experiments/run-1",)),
    )
    assert plan.can_write(".harpia/experiments/run-1/evidence.json")
    assert not plan.can_write("src/main.py")
    assert not plan.can_write(".harpia/context/index.md")
    assert not plan.can_write("tests/test_main.py")
    assert not plan.can_write(".harpia/context/current_state.md")
    assert not plan.can_write(".harpia/tasks/current.md")


def test_concept_tester_accepts_only_caller_approved_experiment_artifacts() -> None:
    plan = build_effective_permission_plan(
        "concept_tester",
        invocation_scope=boundary(artifacts=(".harpia/experiments/run-1",)),
    )
    assert plan.can_write(".harpia/experiments/run-1/result.json")
    assert not plan.can_write("src/app.py")

    without_scope = build_effective_permission_plan("concept_tester")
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
    assert not plan.permissions.can_write(Path("README.md"))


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
    assert plan.permission_for("unknown.operation") == "deny"


@pytest.mark.parametrize(
    "profile",
    ["read_only_review", "concept_tester", "architect", "implementation", "adopter"],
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


def test_concept_tester_can_use_only_bounded_temporary_workspace_and_future_tasks() -> (
    None
):
    scope = PermissionBoundary(
        temporary_workspace_paths=("/tmp/harpia-concept-1",),
        experiment_artifact_paths=(".harpia/experiments/run-1",),
        future_task_paths=(".harpia/tasks/future/concept.md",),
    )
    plan = build_effective_permission_plan("concept_tester", invocation_scope=scope)

    assert plan.can_write("/tmp/harpia-concept-1/output.json")
    assert plan.can_write(".harpia/experiments/run-1/result.json")
    assert plan.can_write(".harpia/tasks/future/concept.md")
    assert not plan.can_write("/tmp/other/output.json")
    assert not plan.can_write(".harpia/tasks/current.md")
    assert not plan.can_write("src/main.py")


def test_concept_tester_delegation_is_an_intersection() -> None:
    parent = build_effective_permission_plan(
        "concept_tester",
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
        "concept_tester",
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
        "concept_tester",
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

    assert child.can_write("/tmp/harpia-concept-1/narrow/output.json")
    assert not child.can_write("/tmp/harpia-concept-1/other.json")


def test_relative_root_scope_never_matches_absolute_paths() -> None:
    plan = build_effective_permission_plan(
        "concept_tester",
        invocation_scope=PermissionBoundary(
            experiment_artifact_paths=(".harpia/experiments/run-1",),
            temporary_workspace_paths=("/tmp/harpia-concept-1",),
        ),
    )

    assert not plan.can_read("/tmp/harpia-concept-1/input.json")
    assert plan.can_write("/tmp/harpia-concept-1/output.json")
    assert not plan.can_write("/tmp/other/output.json")
    assert not plan.can_write("/etc/harpia.conf")


def test_delegation_requires_effective_spawn_permission() -> None:
    parent = build_effective_permission_plan("architect")
    with pytest.raises(Exception, match="subagent"):
        parent.delegate(PermissionBoundary())


def test_temporary_and_future_paths_are_typed_and_bounded() -> None:
    with pytest.raises(ValidationError):
        PermissionBoundary(temporary_workspace_paths=("/tmp",))
    with pytest.raises(ValidationError):
        PermissionBoundary(temporary_workspace_paths=("/var/tmp/run",))
    with pytest.raises(ValidationError):
        PermissionBoundary(future_task_paths=(".harpia/tasks/current.md",))
