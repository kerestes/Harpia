from pathlib import Path

import yaml

from harpia.agents.materialization import plan_planner_materialization
from harpia.config.project_config import ProjectPolicy


def test_renderers_are_deterministic_and_omit_model(tmp_path: Path) -> None:
    policy = ProjectPolicy.free_with_git_restrictions()
    for harness, suffix in (
        ("OpenCode", ".opencode/agents/planner.md"),
        ("Codex", ".codex/agents/planner.toml"),
        ("Claude Code", ".claude/agents/planner.md"),
    ):
        first = plan_planner_materialization(tmp_path, harness, policy)
        second = plan_planner_materialization(tmp_path, harness, policy)
        assert tuple((f.path, f.content) for f in first.files) == tuple(
            (f.path, f.content) for f in second.files
        )
        assert (tmp_path / suffix).name == "planner.md" or "planner" in first.files[
            0
        ].content
        assert "model" not in first.files[0].content.lower()


def test_preview_preserves_existing_targets_without_writes(tmp_path: Path) -> None:
    target = tmp_path / ".opencode/agents/planner.md"
    target.parent.mkdir(parents=True)
    target.write_text("user content", encoding="utf-8")
    planned = plan_planner_materialization(
        tmp_path, "OpenCode", ProjectPolicy.free_with_git_restrictions()
    )
    assert planned.files
    assert target in planned.preserved
    assert target.read_text(encoding="utf-8") == "user content"


def test_native_skill_metadata_uses_name_and_supported_fields(tmp_path: Path) -> None:
    planned = plan_planner_materialization(
        tmp_path, "OpenCode", ProjectPolicy.free_with_git_restrictions()
    )
    skill = next(file for file in planned.files if file.path.name == "SKILL.md")
    assert "name: project-discovery" in skill.content
    assert "id:" not in skill.content
    assert "policy_profile:" not in skill.content


def test_unsupported_policy_restrictions_are_explicit(tmp_path: Path) -> None:
    policy = ProjectPolicy(
        preset="free-with-git-restrictions", network="deny", secrets="deny"
    )
    planned = plan_planner_materialization(tmp_path, "Claude Code", policy)
    assert planned.degradations[:3] == (
        "network restriction cannot be enforced by the selected harness",
        "secrets restriction cannot be enforced by the selected harness",
        (
            "per-agent filesystem path restrictions are best-effort; "
            "selected harness does not enforce them natively"
        ),
    )


def test_planner_can_be_materialized_as_subagent_without_duplicate_skill(
    tmp_path: Path,
) -> None:
    planned = plan_planner_materialization(
        tmp_path,
        "OpenCode",
        ProjectPolicy.free_with_git_restrictions(),
        primary=False,
        include_discovery_skill=False,
    )
    assert len(planned.files) == 1
    assert "mode: subagent" in planned.files[0].content


def test_canonical_skill_is_portable_and_copied_byte_for_byte(tmp_path: Path) -> None:
    from harpia.config.resources import resource_root

    canonical = (
        resource_root() / "libraries" / "skills" / "project-discovery" / "SKILL.md"
    ).read_bytes()
    assert b"name: project-discovery" in canonical
    assert b"id:" not in canonical
    assert b"role:" not in canonical
    assert b"skills:" not in canonical
    assert b"policy_profile:" not in canonical
    for harness in ("OpenCode", "Codex", "Claude Code"):
        planned = plan_planner_materialization(
            tmp_path,
            harness,
            ProjectPolicy.free_with_git_restrictions(),
        )
        skill = next(file for file in planned.files if file.path.name == "SKILL.md")
        assert skill.content.encode() == canonical


def test_planner_opencode_metadata_uses_effective_plan(tmp_path: Path) -> None:
    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "deny", "shell": "approve"}
    )
    planned = plan_planner_materialization(tmp_path, "OpenCode", policy)
    frontmatter = next(
        yaml.safe_load(item.content.split("---", 2)[1])
        for item in planned.files
        if item.path.name == "planner.md"
    )
    rules = frontmatter["permissions"]
    assert {
        "action": "edit",
        "resource": ".harpia/tasks/**",
        "effect": "allow",
    } in rules
    assert not any(
        rule["action"] == "edit"
        and rule["resource"] == "*"
        and rule["effect"] == "allow"
        for rule in rules
    )
    assert {"action": "shell", "resource": "*", "effect": "ask"} not in rules
    body = next(
        item.content for item in planned.files if item.path.name == "planner.md"
    )
    assert "harness_mcp_startup`: deny" in body
    assert "direct_agent_installation_access`: deny" in body


def test_planner_opencode_projects_filesystem_approval_as_ask(
    tmp_path: Path,
) -> None:
    policy = ProjectPolicy.free_with_git_restrictions().model_copy(
        update={"filesystem": "approve"}
    )
    planned = plan_planner_materialization(tmp_path, "OpenCode", policy)
    content = next(
        item.content for item in planned.files if item.path.name == "planner.md"
    )
    rules = yaml.safe_load(content.split("---", 2)[1])["permissions"]
    assert {"action": "read", "resource": "*", "effect": "ask"} not in rules
    assert {"action": "edit", "resource": "*", "effect": "ask"} not in rules
