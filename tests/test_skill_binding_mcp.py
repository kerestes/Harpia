from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from harpia.config.global_config import DeciderSettings, GlobalConfig, HarnessSettings
from harpia.config.project_config import (
    LibraryVersions,
    ProjectConfig,
    ProjectInfo,
    ProjectPolicy,
    StackSelection,
    create_project_identity,
    load_project_config,
)


def _project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    metadata = root / ".harpia"
    metadata.mkdir()
    config = ProjectConfig(
        schema_version=2,
        identity=create_project_identity("synthetic"),
        project=ProjectInfo(name="synthetic"),
        stack=StackSelection(),
        harnesses=["OpenCode"],
        libraries=LibraryVersions(),
        policy=ProjectPolicy.free_with_git_restrictions(),
    )
    (metadata / "project.yml").write_text(
        yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )
    return root


def _global_config() -> GlobalConfig:
    return GlobalConfig(
        schema_version=1,
        decider=DeciderSettings(
            endpoint_url=None,
            model=None,
            provider="none",
            connect_timeout_seconds=1,
            request_timeout_seconds=1,
            compute_target="unknown",
        ),
        harness=HarnessSettings(
            detected=["OpenCode"], compatible=["OpenCode"],
            registered=["OpenCode"], model_preferences=[],
        ),
    )


def _patch_global_config(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import harpia.engine.use_cases.bind_skills as binding_module
    import harpia.engine.use_cases.implement_stack as stack_module

    monkeypatch.setattr(binding_module, "load_global_config", _global_config)
    monkeypatch.setattr(stack_module, "load_global_config", _global_config)
    monkeypatch.setattr(
        stack_module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
    )


def _materialize_stack(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    _patch_global_config(monkeypatch, tmp_path)
    implement_stack(
        ImplementStackRequest(
            root,
            ApprovedStackPlan(technology_ids=("java", "spring-boot", "postgresql")),
            ("backend-developer",),
        )
    )


@pytest.mark.parametrize("agent_id", ["planner", "adopter"])
def test_init_generated_onboarding_agents_can_complete_binding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_id: str
) -> None:
    from harpia.agents.materialization import (
        plan_adopter_materialization,
        plan_planner_materialization,
    )
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    policy = ProjectPolicy.free_with_git_restrictions()
    if agent_id == "planner":
        onboarding = plan_planner_materialization(
            root, "OpenCode", policy, primary=True
        )
    else:
        onboarding = plan_adopter_materialization(
            root, "OpenCode", primary=True, project_policy=policy
        )
    write_project_files(ProjectWritePlan(root, onboarding.files))

    result = bind_skills(BindSkillsRequest(root, agent_id, ("fastmcp-development",)))

    assert result.agent_id == agent_id
    assert "fastmcp-development" in (
        root / f".opencode/agents/{agent_id}.md"
    ).read_text(encoding="utf-8")


@pytest.mark.parametrize("agent_id", ["planner", "adopter"])
def test_modified_init_generated_onboarding_agent_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_id: str
) -> None:
    from harpia.agents.materialization import (
        plan_adopter_materialization,
        plan_planner_materialization,
    )
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    policy = ProjectPolicy.free_with_git_restrictions()
    onboarding = (
        plan_planner_materialization(root, "OpenCode", policy, primary=True)
        if agent_id == "planner"
        else plan_adopter_materialization(
            root, "OpenCode", primary=True, project_policy=policy
        )
    )
    write_project_files(ProjectWritePlan(root, onboarding.files))
    target = root / f".opencode/agents/{agent_id}.md"
    target.write_bytes(target.read_bytes() + b"\nuser edit\n")
    before = (root / ".harpia/project.yml").read_bytes()

    with pytest.raises(ValueError, match="modified or unowned"):
        bind_skills(BindSkillsRequest(root, agent_id, ("fastmcp-development",)))

    assert (root / ".harpia/project.yml").read_bytes() == before


def test_project_config_accepts_deterministic_project_skill_bindings() -> None:
    from harpia.config.project_config import AgentSkillBinding

    binding = AgentSkillBinding(
        agent_id="planner",
        skill_ids=["server-rendered", "jsp"],
    )
    assert binding.model_dump(mode="json") == {
        "agent_id": "planner",
        "skill_ids": ["server-rendered", "jsp"],
    }


def test_bind_mcp_contract_exposes_restart_architect_handoff() -> None:
    from fastmcp import Client

    import harpia.adapters.mcp.server as server

    async def check() -> None:
        async with Client(server.mcp) as client:
            tools = {tool.name: tool for tool in await client.list_tools()}
        assert "list_skills" in tools
        assert "bind_skills" in tools
        schema = tools["bind_skills"].output_schema
        assert schema is not None
        assert "restart_harness" in schema["required"]
        assert "next_agent" in schema["required"]

    pytest.importorskip("pytest_asyncio")
    import asyncio

    asyncio.run(check())


def test_list_skills_is_body_free_and_binding_materializes_second_phase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest, ListSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.engine.use_cases.list_skills import list_skills

    root = _project(tmp_path)
    result = list_skills(ListSkillsRequest())
    contextual = next(
        item for item in result.skills if item.id == "fastmcp-development"
    )
    assert contextual.classification == "contextual"
    assert not hasattr(contextual, "body")

    import harpia.engine.use_cases.bind_skills as module

    monkeypatch.setattr(module, "load_global_config", lambda: _global_config())
    bound = bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    assert bound.restart_harness is True
    assert bound.next_agent == "architect"
    assert root / ".harpia/project.yml" not in bound.preserved_files
    from harpia.adapters.mcp.skill_binding import bind_skills_payload

    payload = bind_skills_payload(bound)
    assert str(root / ".harpia/project.yml") not in payload["preserved_files"]
    assert (root / ".opencode/skills/fastmcp-development/SKILL.md").is_file()
    planner_text = (root / ".opencode/agents/planner.md").read_text(encoding="utf-8")
    assert "mode: primary" in planner_text
    assert "fastmcp-development" in planner_text
    stored = yaml.safe_load((root / ".harpia/project.yml").read_text(encoding="utf-8"))
    assert stored["skill_bindings"] == [
        {"agent_id": "planner", "skill_ids": ["fastmcp-development"]}
    ]
    assert stored["agent_inventory"][0]["generation_profile"] == "onboarding"

    before = (root / ".harpia/project.yml").read_bytes()
    retry = bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    assert retry.created_files == ()
    assert (root / ".harpia/project.yml").read_bytes() == before


def test_list_and_bind_expose_angular_ssr_as_contextual_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest, ListSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.engine.use_cases.list_skills import list_skills

    root = _project(tmp_path)
    listed = {item.id: item for item in list_skills(ListSkillsRequest()).skills}
    angular_ssr = listed["angular-ssr"]
    assert angular_ssr.classification == "contextual"
    assert not hasattr(angular_ssr, "body")
    for definition_id in (
        "kotlin",
        "ktor",
        "typescript",
        "angular",
        "go",
        "fastapi",
        "vue",
        "rust",
        "axum",
    ):
        entry = listed[definition_id]
        assert entry.classification == "definition"
        assert entry.applicability == ({"entity": definition_id},)

    import harpia.engine.use_cases.bind_skills as module

    monkeypatch.setattr(module, "load_global_config", lambda: _global_config())
    bound = bind_skills(
        BindSkillsRequest(root, "frontend-developer", ("angular-ssr",))
    )
    assert bound.skill_ids == ("angular-ssr",)
    assert (root / ".opencode/skills/angular-ssr/SKILL.md").is_file()
    stored = yaml.safe_load((root / ".harpia/project.yml").read_text(encoding="utf-8"))
    assert stored["skill_bindings"] == [
        {"agent_id": "frontend-developer", "skill_ids": ["angular-ssr"]}
    ]


def test_successful_binding_persists_marker_and_blocks_later_stack_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest, ImplementStackRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))

    stored = yaml.safe_load((root / ".harpia/project.yml").read_text())
    assert stored["skill_binding_completed"] is True
    loaded = load_project_config(root / ".harpia/project.yml")
    assert loaded.skill_binding_completed is True
    assert [
        (binding.agent_id, tuple(binding.skill_ids))
        for binding in loaded.skill_bindings
    ] == [("planner", ("fastmcp-development",))]
    before = (root / ".harpia/project.yml").read_bytes()

    with pytest.raises(ValueError, match="binding"):
        implement_stack(
            ImplementStackRequest(
                root,
                ApprovedStackPlan(technology_ids=("java",)),
                ("backend-developer",),
            )
        )
    assert (root / ".harpia/project.yml").read_bytes() == before


def test_phase_two_preserves_phase_one_composition_and_inventory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _materialize_stack(root, tmp_path, monkeypatch)
    before = yaml.safe_load((root / ".harpia/project.yml").read_text())
    before_inventory = {
        item["agent_id"]: tuple(item["required_skill_ids"])
        for item in before["agent_inventory"]
    }

    bind_skills(BindSkillsRequest(root, "backend-developer", ("fastmcp-development",)))

    stored = yaml.safe_load((root / ".harpia/project.yml").read_text())
    inventory = {
        item["agent_id"]: tuple(item["required_skill_ids"])
        for item in stored["agent_inventory"]
    }
    backend_skills = inventory["backend-developer"]
    assert (
        backend_skills[: len(before_inventory["backend-developer"])]
        == (before_inventory["backend-developer"])
    )
    assert backend_skills[-1] == "fastmcp-development"
    assert set(inventory) == set(before_inventory)


def test_definition_binding_preserves_permission_plan(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.agents import resolve_agent_plan
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    result = bind_skills(
        BindSkillsRequest(root, "planner", ("frontend-accessibility",))
    )

    assert result.skill_ids == ("frontend-accessibility",)
    from harpia.skills import BoundSkillSelection

    assert (
        resolve_agent_plan("planner").permissions
        == resolve_agent_plan(
            "planner",
            bound_selection=BoundSkillSelection(
                role="planner", skill_ids=["frontend-accessibility"]
            ),
        ).permissions
    )


def test_user_modified_agent_target_is_a_closed_conflict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _materialize_stack(root, tmp_path, monkeypatch)
    target = root / ".opencode/agents/backend-developer.md"
    target.write_text("user-owned content\n", encoding="utf-8")
    before = (root / ".harpia/project.yml").read_bytes()

    with pytest.raises(ValueError, match="conflict"):
        bind_skills(
            BindSkillsRequest(root, "backend-developer", ("fastmcp-development",))
        )
    assert target.read_text(encoding="utf-8") == "user-owned content\n"
    assert (root / ".harpia/project.yml").read_bytes() == before


def test_symlink_agent_target_is_rejected_before_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    agents = root / ".opencode/agents"
    agents.mkdir(parents=True)
    outside = tmp_path / "outside-agent.md"
    outside.write_text("outside\n", encoding="utf-8")
    symlink = agents / "planner.md"
    symlink.symlink_to(outside)

    with pytest.raises(ValueError, match="conflict|unsafe|regular"):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))


def test_symlinked_native_agent_parent_is_rejected_before_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    outside = tmp_path / "outside"
    (outside / "agents").mkdir(parents=True)
    (outside / "agents/planner.md").write_text("outside\n", encoding="utf-8")
    (root / ".opencode").symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match="conflict|read|symlink"):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))

    assert (outside / "agents/planner.md").read_text(encoding="utf-8") == "outside\n"


def test_config_write_boundary_conflict_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    import harpia.engine.use_cases.bind_skills as binding_module

    original = binding_module.write_project_files
    changed = False

    def race(plan: object):
        nonlocal changed
        if not changed:
            changed = True
            config_path = root / ".harpia/project.yml"
            config_path.write_bytes(config_path.read_bytes() + b"# concurrent\n")
        return original(plan)  # type: ignore[arg-type]

    monkeypatch.setattr(binding_module, "write_project_files", race)
    with pytest.raises(ValueError, match="conflict"):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))

    assert b"# concurrent\n" in (root / ".harpia/project.yml").read_bytes()


def test_config_write_failure_rolls_back_native_materialization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    import harpia.scaffolding.writer as writer

    config_path = root / ".harpia/project.yml"
    before = config_path.read_bytes()
    original_write = writer._write_file

    def fail_for_config(
        transaction: object,
        target: Path,
        content: str,
        replace_existing: bool = False,
        expected_bytes: bytes | None = None,
    ) -> None:
        if target == config_path:
            raise OSError("injected project config interruption")
        original_write(transaction, target, content, replace_existing, expected_bytes)

    monkeypatch.setattr(writer, "_write_file", fail_for_config)

    with pytest.raises(ValueError, match="Project config conflict"):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))

    assert config_path.read_bytes() == before
    assert not (root / ".opencode/agents/planner.md").exists()
    assert not (root / ".opencode/skills/fastmcp-development/SKILL.md").exists()


@pytest.mark.asyncio
async def test_mcp_reports_incomplete_rollback_with_relative_recovery_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastmcp import Client
    from fastmcp.exceptions import ToolError

    import harpia.adapters.mcp.server as server
    import harpia.scaffolding.writer as writer
    from harpia.agents.materialization import plan_planner_materialization
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    write_project_files(
        ProjectWritePlan(
            root,
            plan_planner_materialization(
                root,
                "OpenCode",
                ProjectPolicy.free_with_git_restrictions(),
                primary=True,
            ).files,
        )
    )
    target = root / ".opencode/agents/planner.md"
    original_agent = target.read_bytes()
    config = root / ".harpia/project.yml"
    original_config = config.read_bytes()
    original_write = writer._write_file
    original_restore = writer._restore_file

    def fail_config(
        transaction, path, content, replace_existing=False, expected_bytes=None
    ):
        if path == config:
            raise OSError("sensitive injected diagnostic")
        return original_write(
            transaction, path, content, replace_existing, expected_bytes
        )

    def fail_agent_restore(path, content, mode):
        if path == target:
            raise OSError("sensitive restore diagnostic")
        return original_restore(path, content, mode)

    monkeypatch.setattr(writer, "_write_file", fail_config)
    monkeypatch.setattr(writer, "_restore_file", fail_agent_restore)
    async with Client(server.mcp) as client:
        with pytest.raises(ToolError) as error:
            await client.call_tool(
                "bind_skills",
                {
                    "directory": str(root),
                    "agent_id": "planner",
                    "skill_ids": ["fastmcp-development"],
                },
            )

    message = str(error.value)
    assert "rollback incomplete" in message
    assert ".opencode/agents/planner.md" in message
    assert str(root) not in message
    assert "sensitive" not in message
    assert target.read_bytes() != original_agent
    assert config.read_bytes() == original_config


def test_agent_write_boundary_expected_bytes_rejects_late_user_edit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.agents.materialization import plan_planner_materialization
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.scaffolding.writer import ProjectWritePlan, write_project_files

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    write_project_files(
        ProjectWritePlan(
            root,
            plan_planner_materialization(
                root,
                "OpenCode",
                ProjectPolicy.free_with_git_restrictions(),
                primary=True,
            ).files,
        )
    )
    import harpia.engine.use_cases.bind_skills as binding_module

    original = binding_module.write_project_files
    changed = False

    def race(plan: object):
        nonlocal changed
        if not changed:
            changed = True
            target = root / ".opencode/agents/planner.md"
            target.write_text("late user edit\n", encoding="utf-8")
        return original(plan)  # type: ignore[arg-type]

    monkeypatch.setattr(binding_module, "write_project_files", race)
    with pytest.raises(ValueError, match="conflict"):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))

    assert (root / ".opencode/agents/planner.md").read_text(
        encoding="utf-8"
    ) == "late user edit\n"


def test_binding_different_agents_preserves_shared_skill_and_first_agent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest, ImplementStackRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    first = root / ".opencode/agents/planner.md"
    first_bytes = first.read_bytes()
    shared = root / ".opencode/skills/fastmcp-development/SKILL.md"
    shared_bytes = shared.read_bytes()
    bind_skills(
        BindSkillsRequest(root, "backend-developer", ("fastmcp-development",))
    )
    config = load_project_config(root / ".harpia/project.yml")
    assert {item.agent_id for item in config.skill_bindings} == {
        "planner", "backend-developer"
    }
    assert {item.agent_id for item in config.agent_inventory} == {
        "planner", "backend-developer"
    }
    assert first.read_bytes() == first_bytes
    assert shared.read_bytes() == shared_bytes
    before = {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }
    for agent_id in ("planner", "backend-developer"):
        retry = bind_skills(
            BindSkillsRequest(root, agent_id, ("fastmcp-development",))
        )
        assert retry.created_files == ()
        with pytest.raises(ValueError, match="divergent"):
            bind_skills(BindSkillsRequest(root, agent_id, ("server-rendered",)))
    with pytest.raises(ValueError, match="binding"):
        implement_stack(
            ImplementStackRequest(
                root, ApprovedStackPlan(technology_ids=("java",)), ("planner",)
            )
        )
    assert {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    } == before


def test_composition_plan_exposes_deterministic_phase_groups() -> None:
    from harpia.agents import resolve_agent_plan
    from harpia.skills import (
        ApprovedStackPlan,
        BoundSkillSelection,
        ContextualSkillSelection,
        VerificationSkillSelection,
    )

    plan = resolve_agent_plan(
        "backend-developer",
        approved_stack_plan=ApprovedStackPlan(technology_ids=("java",)),
        bound_selection=BoundSkillSelection(
            role="backend-developer", skill_ids=["fastmcp-development"]
        ),
        contextual_selection=ContextualSkillSelection(
            role="backend-developer", skill_ids=["api-contract-change"]
        ),
        verification_selection=VerificationSkillSelection(
            role="backend-developer", skill_ids=["verification"]
        ),
    ).skill_plan

    assert plan.role_skill_ids == (
        "project-governance",
        "test-driven-development",
        "backend-development",
        "backend-architecture",
        "backend-api-contracts",
        "backend-validation-and-errors",
        "testing-strategy",
    )
    assert plan.approved_stack_skill_ids == ("java",)
    assert plan.bound_skill_ids == ("fastmcp-development",)
    assert plan.contextual_skill_ids == ("api-contract-change",)
    assert plan.verification_skill_ids == ("verification",)
    assert plan.skill_ids == (
        *plan.role_skill_ids,
        *plan.approved_stack_skill_ids,
        *plan.bound_skill_ids,
        *plan.contextual_skill_ids,
        *plan.verification_skill_ids,
    )


def test_binding_rejects_identity_and_divergence_without_replacing_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    import harpia.engine.use_cases.bind_skills as module

    monkeypatch.setattr(module, "load_global_config", lambda: _global_config())
    with pytest.raises(ValueError, match="Identity skill"):
        bind_skills(BindSkillsRequest(root, "planner", ("project-governance",)))
    bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    before = (root / ".harpia/project.yml").read_bytes()
    with pytest.raises(ValueError, match="divergent"):
        bind_skills(BindSkillsRequest(root, "planner", ("server-rendered",)))
    assert (root / ".harpia/project.yml").read_bytes() == before


def test_mcp_binding_diagnostics_are_actionable_and_sanitized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastmcp.exceptions import ToolError

    from harpia.adapters.mcp.skill_binding import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    with pytest.raises(ToolError, match="skill selection") as invalid:
        bind_skills(str(root), "planner", ["missing-secret-skill"])
    assert str(root) not in str(invalid.value)
    assert "missing-secret-skill" not in str(invalid.value)

    bind_skills(str(root), "planner", ["fastmcp-development"])
    before = (root / ".harpia/project.yml").read_bytes()
    with pytest.raises(ToolError, match="already bound") as divergent:
        bind_skills(str(root), "planner", ["server-rendered"])
    assert str(root) not in str(divergent.value)
    assert (root / ".harpia/project.yml").read_bytes() == before


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        ("composition", "dependencies, conflicts, and resources"),
        ("unexpected", "temporarily unavailable"),
    ],
)
def test_mcp_binding_failure_mapping_hides_internal_details(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: str, expected: str
) -> None:
    from fastmcp.exceptions import ToolError

    from harpia.adapters.mcp import skill_binding
    from harpia.skills.composition import SkillCompositionError

    def fail(_request: object) -> None:
        detail = f"{tmp_path}/secret-content"
        if error == "composition":
            raise SkillCompositionError(detail)
        raise RuntimeError(detail)

    monkeypatch.setattr(skill_binding.dispatcher, "dispatch", fail)
    with pytest.raises(ToolError, match=expected) as result:
        skill_binding.bind_skills(str(tmp_path), "planner", ["example"])
    assert str(tmp_path) not in str(result.value)
    assert "secret-content" not in str(result.value)


@pytest.mark.parametrize("kind", ["modified", "symlink"])
def test_mcp_rejects_unsafe_existing_skill_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    from fastmcp.exceptions import ToolError

    from harpia.adapters.mcp.skill_binding import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    artifact = root / ".opencode/skills/fastmcp-development/SKILL.md"
    artifact.parent.mkdir(parents=True)
    outside = tmp_path / "secret-file"
    outside.write_text("secret-content", encoding="utf-8")
    if kind == "symlink":
        artifact.symlink_to(outside)
    else:
        artifact.write_text("secret-content", encoding="utf-8")
    config = (root / ".harpia/project.yml").read_bytes()

    with pytest.raises(ToolError, match="skill artifact") as result:
        bind_skills(str(root), "planner", ["fastmcp-development"])
    assert str(tmp_path) not in str(result.value)
    assert "secret-content" not in str(result.value)
    assert (root / ".harpia/project.yml").read_bytes() == config
    assert not (root / ".opencode/agents/planner.md").exists()
    assert artifact.read_text(encoding="utf-8") == "secret-content"


@pytest.mark.parametrize(
    ("relation", "other", "reason"),
    [
        ("dependencies", "server-rendered", "unresolved dependency"),
        ("conflicts", "project-discovery", "conflict"),
    ],
)
def test_real_composition_failure_reaches_sanitized_mcp_diagnostic(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    relation: str,
    other: str,
    reason: str,
) -> None:
    import shutil

    from fastmcp.exceptions import ToolError

    from harpia.adapters.mcp import skill_binding
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills
    from harpia.skills.composition import SkillCompositionError

    resources = tmp_path / "resources"
    checkout = Path(__file__).resolve().parents[1]
    shutil.copytree(checkout / "libraries", resources / "libraries")
    registry = resources / "libraries/skills/registry.yml"
    data = yaml.safe_load(registry.read_text(encoding="utf-8"))
    entry = next(s for s in data["skills"] if s["id"] == "fastmcp-development")
    entry[relation] = [other]
    registry.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    monkeypatch.setenv("HARPIA_DATA_DIR", str(resources))
    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    before = (root / ".harpia/project.yml").read_bytes()

    with pytest.raises(SkillCompositionError, match=reason):
        bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    with pytest.raises(
        ToolError, match="dependencies, conflicts, and resources"
    ) as exc:
        skill_binding.bind_skills(str(root), "planner", ["fastmcp-development"])
    assert str(tmp_path) not in str(exc.value)
    assert other not in str(exc.value)
    assert (root / ".harpia/project.yml").read_bytes() == before
    assert not (root / ".opencode").exists()


def test_second_binding_transaction_failure_preserves_first_binding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.scaffolding.writer as writer
    from harpia.engine.requests import BindSkillsRequest
    from harpia.engine.use_cases.bind_skills import bind_skills

    root = _project(tmp_path)
    _patch_global_config(monkeypatch, tmp_path)
    bind_skills(BindSkillsRequest(root, "planner", ("fastmcp-development",)))
    before = {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }
    config = root / ".harpia/project.yml"
    original_write = writer._write_file
    saw_second_agent = False

    def fail_config(
        transaction, target, content, replace_existing=False, expected_bytes=None
    ):
        nonlocal saw_second_agent
        if target == config:
            saw_second_agent = (
                root / ".opencode/agents/backend-developer.md"
            ).is_file()
            raise OSError("injected config failure")
        return original_write(
            transaction, target, content, replace_existing, expected_bytes
        )

    monkeypatch.setattr(writer, "_write_file", fail_config)
    with pytest.raises(ValueError, match="Project config conflict"):
        bind_skills(
            BindSkillsRequest(
                root, "backend-developer", ("fastmcp-development", "server-rendered")
            )
        )
    assert saw_second_agent
    assert {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    } == before
    loaded = load_project_config(config)
    assert [item.agent_id for item in loaded.skill_bindings] == ["planner"]
    assert [item.agent_id for item in loaded.agent_inventory] == ["planner"]
