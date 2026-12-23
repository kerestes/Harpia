from pathlib import Path

import pytest
import yaml

from harpia.agents.materialization import plan_planner_materialization
from harpia.config.project_config import ProjectPolicy, create_project_identity
from harpia.engine.use_cases.project_agents_update import (
    apply_approved_agent,
    inspect_project_agents,
)
from harpia.scaffolding.writer import ProjectWritePlan, write_project_files


@pytest.fixture
def inventory_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for env in ("HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME"):
        monkeypatch.setenv(env, str(tmp_path / env))
    policy = ProjectPolicy.free_with_git_restrictions()
    metadata = tmp_path / ".harpia/project.yml"
    metadata.parent.mkdir()
    metadata.write_text(yaml.safe_dump({
        "schema_version": 2,
        "identity": create_project_identity("example").model_dump(mode="json"),
        "project": {"name": "example"},
        "harnesses": ["OpenCode"],
        "stack": {},
        "libraries": {},
        "policy": policy.model_dump(mode="json"),
        "agent_inventory": [{
            "agent_id": "planner",
            "generation_profile": "onboarding",
            "required_skill_ids": ["project-discovery"],
        }],
    }))
    native = plan_planner_materialization(tmp_path, "OpenCode", policy)
    write_project_files(ProjectWritePlan(tmp_path, native.files))
    return tmp_path


@pytest.mark.parametrize("change", ["target", "appearance", "metadata", "skill"])
def test_approval_is_conditional_on_fresh_project_state(
    inventory_project: Path, change: str,
) -> None:
    metadata = inventory_project / ".harpia/project.yml"
    skill = inventory_project / ".opencode/skills/project-discovery/SKILL.md"
    target = inventory_project / ".opencode/agents/planner.md"
    assert inspect_project_agents(inventory_project).items[0].state == "equal"
    if change == "appearance":
        target.unlink()
    else:
        target.write_text("local notes\n")
    plan = inspect_project_agents(inventory_project)
    assert plan.items[0].eligible
    expected_target = b"local notes\n"
    if change in {"target", "appearance"}:
        expected_target = b"new operator notes\n"
        target.write_bytes(expected_target)
    elif change == "metadata":
        metadata.write_bytes(metadata.read_bytes() + b"\n# metadata kept")
    else:
        skill.write_bytes(skill.read_bytes() + b"\n# skill kept")
    metadata_before = metadata.read_bytes()
    skill_before = skill.read_bytes()

    outcome = apply_approved_agent(plan, "planner")

    assert outcome.failure is not None
    assert {
        "target": "Target bytes changed",
        "appearance": "Target bytes changed",
        "metadata": "metadata changed",
        "skill": "skills no longer verify",
    }[change] in outcome.failure
    assert target.read_bytes() == expected_target
    assert metadata.read_bytes() == metadata_before
    assert skill.read_bytes() == skill_before


@pytest.mark.parametrize(
    "kind", ["file-link", "parent-link", "invalid-text", "directory"]
)
def test_unverifiable_native_target_never_becomes_eligible(
    inventory_project: Path, kind: str,
) -> None:
    target = inventory_project / ".opencode/agents/planner.md"
    target.unlink()
    sentinel = inventory_project / "sentinel"
    sentinel.write_text("unrelated")
    if kind == "file-link":
        target.symlink_to(sentinel)
    elif kind == "parent-link":
        target.parent.rmdir()
        directory = inventory_project / "other-agents"
        directory.mkdir()
        target.parent.symlink_to(directory, target_is_directory=True)
    elif kind == "invalid-text":
        target.write_bytes(b"\xff")
    else:
        target.mkdir()

    item = inspect_project_agents(inventory_project).items[0]

    assert item.state == "unsafe/unverifiable"
    assert item.blocked and not item.eligible
    assert sentinel.read_text() == "unrelated"


@pytest.mark.parametrize("incomplete", [False, True])
def test_write_failure_reports_bounded_recovery(
    inventory_project: Path,
    monkeypatch: pytest.MonkeyPatch,
    incomplete: bool,
) -> None:
    from harpia.scaffolding import writer

    target = inventory_project / ".opencode/agents/planner.md"
    target.write_text("local notes\n")
    plan = inspect_project_agents(inventory_project)
    actual_replace = writer.os.replace
    attempts = 0

    def replace(src: Path, dst: Path) -> None:
        nonlocal attempts
        if dst == target:
            attempts += 1
            if attempts == 1 or incomplete:
                raise OSError("synthetic filesystem failure")
        actual_replace(src, dst)

    monkeypatch.setattr(writer.os, "replace", replace)
    outcome = apply_approved_agent(plan, "planner")

    assert outcome.failure and "synthetic filesystem failure" in outcome.failure
    assert outcome.recovery_paths == ((target,) if incomplete else ())
    assert target.read_text() == "local notes\n"
