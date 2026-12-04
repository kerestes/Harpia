"""Bounded native materialization of resolved portable skill resources."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)

from .composition import ResolvedSkillPlan, SkillCompositionError
from .loader import Skill

_SUPPORTED_SKILL_ROOTS = {
    "OpenCode": ".opencode/skills",
    "Codex": ".agents/skills",
    "Claude Code": ".claude/skills",
}


class SkillMaterializationError(ValueError):
    """Raised when a resolved skill plan cannot be materialized safely."""


@dataclass(frozen=True)
class SkillMaterialization:
    """A deterministic no-overwrite native skill write plan."""

    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]


def _validate_plan(plan: ResolvedSkillPlan) -> tuple[Skill, ...]:
    if not isinstance(plan, ResolvedSkillPlan):
        raise SkillMaterializationError(
            "Materialization requires a resolved skill plan"
        )

    group_ids = (
        *plan.role_skill_ids,
        *plan.approved_stack_skill_ids,
        *plan.contextual_skill_ids,
        *plan.verification_skill_ids,
    )
    if tuple(group_ids) != plan.skill_ids:
        raise SkillCompositionError(
            "Invalid resolved skill plan: group IDs do not match resolved skill IDs"
        )
    if len(plan.skill_ids) != len(set(plan.skill_ids)):
        raise SkillCompositionError(
            "Invalid resolved skill plan: duplicate resolved skill IDs"
        )
    if len(plan.skills) != len(plan.skill_ids):
        raise SkillCompositionError(
            "Invalid resolved skill plan: selected resources do not match IDs"
        )

    selected = set(plan.skill_ids)
    resources: list[Skill] = []
    for skill_id, skill in zip(plan.skill_ids, plan.skills, strict=True):
        if not isinstance(skill, Skill) or skill.metadata.name != skill_id:
            raise SkillCompositionError(
                "Invalid resolved skill plan: selected resource does not match ID"
            )
        missing = [
            dependency
            for dependency in skill.entry.dependencies
            if dependency not in selected
        ]
        if missing:
            raise SkillCompositionError(
                f"Invalid resolved skill plan: unresolved dependency {missing[0]!r}"
            )
        conflicts = set(skill.entry.conflicts) & selected
        if conflicts:
            raise SkillCompositionError(
                "Invalid resolved skill plan: contradictory resources "
                f"{skill_id!r} and {sorted(conflicts)[0]!r}"
            )
        resources.append(skill)

    for skill in resources:
        for other in resources:
            if skill.metadata.name in other.entry.conflicts:
                raise SkillCompositionError(
                    "Invalid resolved skill plan: contradictory resources "
                    f"{skill.metadata.name!r} and {other.metadata.name!r}"
                )
    return tuple(resources)


def _read_validated_source(skill: Skill) -> str:
    """Revalidate canonical provenance and containment immediately before reading."""

    if skill.source_root is None:
        raise SkillCompositionError(
            f"Invalid resolved skill plan: missing source provenance for "
            f"{skill.metadata.name!r}"
        )
    try:
        source_root = skill.source_root.expanduser().resolve(strict=True)
        source = skill.source.expanduser().resolve(strict=True)
        expected = (source_root / skill.entry.source).resolve(strict=True)
        source.relative_to(source_root)
        if skill.source != source:
            raise ValueError("source is not canonical")
        if source != expected:
            raise ValueError("source does not match registered provenance")
        if skill.source.is_symlink():
            raise ValueError("source is an unsafe symlink")
        if not source.is_file():
            raise ValueError("source is not a regular file")
        return source.read_bytes().decode("utf-8")
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        raise SkillCompositionError(
            "Invalid resolved skill plan: unsafe source provenance or unavailable "
            f"{skill.metadata.name!r}"
        ) from exc


def plan_skill_materialization(
    root: Path,
    harness: str,
    plan: ResolvedSkillPlan,
    *,
    replace_targets: tuple[Path, ...] = (),
) -> SkillMaterialization:
    """Build a deterministic, root-contained, no-overwrite skill plan.

    The complete canonical ``SKILL.md`` source is copied as UTF-8 text.  Native
    harnesses receive the same portable content; only its destination changes.
    """
    if harness not in _SUPPORTED_SKILL_ROOTS:
        raise SkillMaterializationError(f"Unsupported selected harness: {harness}")
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise SkillMaterializationError(f"Project root is not a directory: {root}")

    resources = _validate_plan(plan)
    skill_root = root / _SUPPORTED_SKILL_ROOTS[harness]
    generated: list[ProjectFile] = []
    preserved: list[Path] = []
    for skill in resources:
        content = _read_validated_source(skill)
        target = skill_root / skill.metadata.name / "SKILL.md"
        if target.exists() or target.is_symlink():
            if target in replace_targets:
                generated.append(ProjectFile(target, content, replace_existing=True))
                continue
            preserved.append(target)
            continue
        generated.append(ProjectFile(target, content))
    return SkillMaterialization(tuple(generated), tuple(preserved))


def materialize_skill_plan(
    root: Path,
    harness: str,
    plan: ResolvedSkillPlan,
    *,
    preview: bool = False,
    replace_targets: tuple[Path, ...] = (),
) -> tuple[SkillMaterialization, ProjectWriteTransaction | None]:
    """Apply a resolved skill plan through the bounded project writer."""
    planned = plan_skill_materialization(
        root, harness, plan, replace_targets=replace_targets
    )
    if preview or not planned.files:
        return planned, None
    transaction = write_project_files(ProjectWritePlan(root, planned.files))
    return planned, transaction


__all__ = [
    "SkillMaterialization",
    "SkillMaterializationError",
    "materialize_skill_plan",
    "plan_skill_materialization",
]
