"""Native materialization tests for resolved portable skill plans."""

import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from harpia.agents import (
    materialize_agent_skills,
    plan_agent_skill_materialization,
    resolve_agent_plan,
)
from harpia.skills import (
    ResolvedSkillPlan,
    SkillCompositionError,
    SkillMaterializationError,
    materialize_skill_plan,
    plan_skill_materialization,
)

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("harness", "relative_root"),
    (
        ("OpenCode", ".opencode/skills"),
        ("Codex", ".agents/skills"),
        ("Claude Code", ".claude/skills"),
    ),
)
def test_materializes_exact_resolved_ids_with_portable_bytes(
    tmp_path: Path, harness: str, relative_root: str
) -> None:
    resolved = resolve_agent_plan("backend-developer", resource_root=ROOT)

    planned = plan_skill_materialization(tmp_path, harness, resolved.skill_plan)

    assert [item.path.relative_to(tmp_path).as_posix() for item in planned.files] == [
        f"{relative_root}/{skill_id}/SKILL.md"
        for skill_id in resolved.skill_plan.skill_ids
    ]
    for item, skill in zip(planned.files, resolved.skill_plan.skills, strict=True):
        assert item.content.encode("utf-8") == skill.source.read_bytes()


@pytest.mark.parametrize("harness", ("OpenCode", "Codex", "Claude Code"))
def test_materialization_is_selected_only_and_deterministic(
    tmp_path: Path, harness: str
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)

    first = plan_skill_materialization(tmp_path, harness, resolved.skill_plan)
    second = plan_skill_materialization(tmp_path, harness, resolved.skill_plan)

    assert tuple((item.path, item.content) for item in first.files) == tuple(
        (item.path, item.content) for item in second.files
    )
    assert all("frontend-development" not in str(item.path) for item in first.files)


@pytest.mark.parametrize("harness", ("OpenCode", "Codex", "Claude Code"))
def test_existing_targets_and_symlinks_are_preserved(
    tmp_path: Path, harness: str
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    skill_id = resolved.skill_plan.skill_ids[0]
    relative = {
        "OpenCode": ".opencode",
        "Codex": ".agents",
        "Claude Code": ".claude",
    }[harness]
    target = tmp_path / relative / "skills" / skill_id / "SKILL.md"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"user content")
    link_target = tmp_path / "unrelated-skill.md"
    link_target.write_bytes(b"link content")
    link = (
        tmp_path / relative / "skills" / resolved.skill_plan.skill_ids[1] / "SKILL.md"
    )
    link.parent.mkdir(parents=True)
    link.symlink_to(link_target)

    planned = plan_skill_materialization(tmp_path, harness, resolved.skill_plan)

    assert target in planned.preserved
    assert link in planned.preserved
    assert target.read_bytes() == b"user content"
    assert link.is_symlink()
    assert all(item.path not in {target, link} for item in planned.files)


def test_confirmed_skill_target_can_be_replaced_without_losing_ownership_flag(
    tmp_path: Path,
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    target = tmp_path / ".opencode/skills/project-governance/SKILL.md"
    target.parent.mkdir(parents=True)
    target.write_text("stale generated skill", encoding="utf-8")

    planned = plan_skill_materialization(
        tmp_path, "OpenCode", resolved.skill_plan, replace_targets=(target,)
    )

    replacement = next(item for item in planned.files if item.path == target)
    assert replacement.replace_existing
    assert replacement.content != "stale generated skill"
    assert target not in planned.preserved


def test_resolved_agent_plan_is_the_materialization_input(tmp_path: Path) -> None:
    agent_plan = resolve_agent_plan("reviewer", resource_root=ROOT)

    planned = plan_agent_skill_materialization(tmp_path, "OpenCode", agent_plan)

    assert tuple(item.path.name for item in planned.files) == tuple(
        "SKILL.md" for _ in agent_plan.skill_plan.skill_ids
    )
    assert agent_plan.permissions == resolve_agent_plan(
        "reviewer", resource_root=ROOT
    ).permissions


def test_materialization_applies_through_bounded_writer(tmp_path: Path) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)

    planned, transaction = materialize_skill_plan(
        tmp_path, "Claude Code", resolved.skill_plan
    )

    assert transaction is not None
    assert len(transaction.created_files) == len(planned.files)
    for item in planned.files:
        assert item.path.read_bytes() == item.content.encode("utf-8")
    unrelated = tmp_path / "unrelated.txt"
    unrelated.write_text("keep", encoding="utf-8")
    preview, no_transaction = materialize_agent_skills(
        tmp_path, "Claude Code", resolved, preview=True
    )
    assert preview.files == ()
    assert no_transaction is None
    assert unrelated.read_text(encoding="utf-8") == "keep"


def test_unsupported_harness_is_explicit(tmp_path: Path) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)

    with pytest.raises(
        SkillMaterializationError, match="Unsupported selected harness: Unknown"
    ):
        plan_skill_materialization(tmp_path, "Unknown", resolved.skill_plan)


def test_invalid_resolved_plan_stops_on_missing_or_contradictory_resources(
    tmp_path: Path,
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    skill = resolved.skill_plan.skills[0]
    missing = skill.source.parent / "missing-SKILL.md"
    missing_skill = type(skill)(skill.metadata, skill.body, missing, skill.entry)
    invalid = ResolvedSkillPlan(
        role_skill_ids=resolved.skill_plan.role_skill_ids,
        approved_stack_skill_ids=resolved.skill_plan.approved_stack_skill_ids,
        contextual_skill_ids=resolved.skill_plan.contextual_skill_ids,
        skill_ids=resolved.skill_plan.skill_ids,
        skills=(missing_skill,),
    )

    with pytest.raises(SkillCompositionError, match="resolved skill plan"):
        plan_skill_materialization(tmp_path, "OpenCode", invalid)


def test_contradictory_resolved_resources_stop_materialization(tmp_path: Path) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    first, second = resolved.skill_plan.skills[:2]
    conflicting_entry = first.entry.model_copy(
        update={"conflicts": [second.metadata.name]}
    )
    conflicting = type(first)(
        first.metadata, first.body, first.source, conflicting_entry
    )
    invalid = ResolvedSkillPlan(
        role_skill_ids=resolved.skill_plan.role_skill_ids,
        approved_stack_skill_ids=resolved.skill_plan.approved_stack_skill_ids,
        contextual_skill_ids=resolved.skill_plan.contextual_skill_ids,
        skill_ids=resolved.skill_plan.skill_ids,
        skills=(conflicting, second),
    )

    with pytest.raises(SkillCompositionError, match="contradictory"):
        plan_skill_materialization(tmp_path, "Codex", invalid)


def test_materialization_revalidates_source_provenance_and_containment(
    tmp_path: Path,
) -> None:
    resource_root = tmp_path / "resources"
    shutil.copytree(ROOT / "libraries", resource_root / "libraries")
    resolved = resolve_agent_plan("reviewer", resource_root=resource_root)
    skill = resolved.skill_plan.skills[0]
    outside = tmp_path / "outside-SKILL.md"
    outside.write_bytes(skill.source.read_bytes())
    forged = replace(skill, source=outside)
    forged_plan = replace(
        resolved.skill_plan,
        skills=(forged, *resolved.skill_plan.skills[1:]),
    )

    with pytest.raises(SkillCompositionError, match="provenance|root"):
        plan_skill_materialization(tmp_path, "OpenCode", forged_plan)


def test_materialization_rejects_inconsistent_source_root(
    tmp_path: Path,
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    skill = resolved.skill_plan.skills[0]
    inconsistent = replace(skill, source_root=tmp_path)
    invalid = replace(
        resolved.skill_plan,
        skills=(inconsistent, *resolved.skill_plan.skills[1:]),
    )

    with pytest.raises(SkillCompositionError, match="provenance|root"):
        plan_skill_materialization(tmp_path, "OpenCode", invalid)


def test_materialization_revalidates_symlinked_source_immediately_before_read(
    tmp_path: Path,
) -> None:
    resource_root = tmp_path / "resources"
    shutil.copytree(ROOT / "libraries", resource_root / "libraries")
    resolved = resolve_agent_plan("reviewer", resource_root=resource_root)
    skill = resolved.skill_plan.skills[0]
    outside = tmp_path / "outside-SKILL.md"
    outside.write_bytes(skill.source.read_bytes())
    skill.source.unlink()
    skill.source.symlink_to(outside)

    with pytest.raises(SkillCompositionError, match="provenance|root|symlink"):
        plan_skill_materialization(tmp_path, "OpenCode", resolved.skill_plan)


def _copy_libraries(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "libraries", tmp_path / "libraries")
    return tmp_path


def test_materialization_copies_whole_package_including_references(
    tmp_path: Path,
) -> None:
    resource_root = _copy_libraries(tmp_path)
    references = (
        resource_root / "libraries/skills/project-governance/references"
    )
    (references / "sub").mkdir(parents=True)
    (references / "notes.md").write_text("Package notes.\n", encoding="utf-8")
    (references / "sub" / "deep.md").write_text("Deep note.\n", encoding="utf-8")

    resolved = resolve_agent_plan("reviewer", resource_root=resource_root)
    target_root = tmp_path / "project"
    target_root.mkdir()

    planned, transaction = materialize_skill_plan(
        target_root, "OpenCode", resolved.skill_plan
    )

    planned_relatives = [
        item.path.relative_to(target_root).as_posix() for item in planned.files
    ]
    assert (
        ".opencode/skills/project-governance/references/notes.md"
        in planned_relatives
    )
    assert (
        ".opencode/skills/project-governance/references/sub/deep.md"
        in planned_relatives
    )
    assert transaction is not None
    assert (
        target_root / ".opencode/skills/project-governance/references/notes.md"
    ).read_text(encoding="utf-8") == "Package notes.\n"
    assert (
        target_root
        / ".opencode/skills/project-governance/references/sub/deep.md"
    ).read_text(encoding="utf-8") == "Deep note.\n"
    assert (
        target_root / ".opencode/skills/project-governance/SKILL.md"
    ).is_file()


def test_materialization_preserves_existing_targets_per_package_file(
    tmp_path: Path,
) -> None:
    resource_root = _copy_libraries(tmp_path)
    references = (
        resource_root / "libraries/skills/project-governance/references"
    )
    references.mkdir(parents=True)
    (references / "notes.md").write_text("Package notes.\n", encoding="utf-8")

    resolved = resolve_agent_plan("reviewer", resource_root=resource_root)
    skill_target = tmp_path / ".opencode/skills/project-governance/SKILL.md"
    skill_target.parent.mkdir(parents=True)
    skill_target.write_text("user skill body", encoding="utf-8")
    reference_target = (
        tmp_path / ".opencode/skills/project-governance/references/notes.md"
    )
    reference_target.parent.mkdir(parents=True)
    reference_target.write_text("user notes", encoding="utf-8")

    planned = plan_skill_materialization(tmp_path, "OpenCode", resolved.skill_plan)

    assert skill_target in planned.preserved
    assert reference_target in planned.preserved
    assert all(
        item.path not in {skill_target, reference_target} for item in planned.files
    )
    assert skill_target.read_text(encoding="utf-8") == "user skill body"
    assert reference_target.read_text(encoding="utf-8") == "user notes"


def test_materialization_preserves_only_the_existing_file_of_a_package(
    tmp_path: Path,
) -> None:
    resource_root = _copy_libraries(tmp_path)
    references = (
        resource_root / "libraries/skills/project-governance/references"
    )
    references.mkdir(parents=True)
    (references / "notes.md").write_text("Package notes.\n", encoding="utf-8")

    resolved = resolve_agent_plan("reviewer", resource_root=resource_root)
    skill_target = tmp_path / ".opencode/skills/project-governance/SKILL.md"
    skill_target.parent.mkdir(parents=True)
    skill_target.write_text("user skill body", encoding="utf-8")

    planned = plan_skill_materialization(tmp_path, "OpenCode", resolved.skill_plan)

    reference_target = (
        tmp_path / ".opencode/skills/project-governance/references/notes.md"
    )
    assert skill_target in planned.preserved
    assert reference_target in {item.path for item in planned.files}
    assert reference_target not in planned.preserved


def test_hand_built_skill_without_package_files_materializes_single_file(
    tmp_path: Path,
) -> None:
    resolved = resolve_agent_plan("reviewer", resource_root=ROOT)
    skill = resolved.skill_plan.skills[0]
    single = replace(skill, package_files=())
    plan = replace(
        resolved.skill_plan,
        skills=(single, *resolved.skill_plan.skills[1:]),
    )

    planned = plan_skill_materialization(tmp_path, "Codex", plan)

    skill_files = [
        item.path
        for item in planned.files
        if skill.metadata.name in item.path.parts
    ]
    assert [item.name for item in skill_files] == ["SKILL.md"]
