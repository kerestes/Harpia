"""Deterministically compose the skills selected for one agent invocation."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from harpia.catalog.loader import CatalogValidationError
from harpia.catalog.models import Catalog

from .contextual import (
    BoundSkillSelection,
    ContextualSkillSelection,
    ContextualSkillSelectionError,
    InvocationSkillSelection,
    ResolvedContextualSkills,
    VerificationSkillSelection,
    resolve_bound_skills,
    resolve_contextual_skills,
    resolve_invocation_skills,
    resolve_verification_skills,
)
from .loader import Skill, SkillLoader, SkillRegistryError, SkillResourceError
from .models import ApprovedStackPlan
from .planning import (
    ApprovedStackPlanError,
    ResolvedApprovedStackPlan,
    resolve_approved_stack_plan,
)

_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


class SkillCompositionError(ValueError):
    """Raised when a hierarchical skill plan cannot be resolved safely."""


@dataclass(frozen=True)
class _ResolvedPersistedApprovedSkills:
    """The phase-one approved group recovered from project inventory."""

    skill_ids: tuple[str, ...]
    skills: tuple[Skill, ...]


@dataclass(frozen=True)
class ResolvedSkillPlan:
    """The ordered, deduplicated skills for one agent invocation.

    ``role_skill_ids`` contains the agent's identity and role-level definition
    bindings. Optional approved-stack and contextual groups follow it in that
    order. Verification resources are exposed in a distinct trailing group.
    """

    role_skill_ids: tuple[str, ...]
    approved_stack_skill_ids: tuple[str, ...]
    contextual_skill_ids: tuple[str, ...]
    skill_ids: tuple[str, ...]
    skills: tuple[Skill, ...]
    verification_skill_ids: tuple[str, ...] = ()
    bound_skill_ids: tuple[str, ...] = ()

    @property
    def identity_skill_ids(self) -> tuple[str, ...]:
        """Return role identity resources in their composed order."""

        role_ids = set(self.role_skill_ids)
        return tuple(
            skill.metadata.name
            for skill in self.skills
            if skill.metadata.name in role_ids
            and skill.entry.classification == "identity"
        )

    @property
    def role_definition_skill_ids(self) -> tuple[str, ...]:
        """Return role-level definition resources in their composed order."""

        role_ids = set(self.role_skill_ids)
        return tuple(
            skill.metadata.name
            for skill in self.skills
            if skill.metadata.name in role_ids
            and skill.entry.classification == "definition"
        )

    @property
    def project_bound_skill_ids(self) -> tuple[str, ...]:
        """Return the explicitly confirmed project-bound group."""
        return self.bound_skill_ids


def _validate_role_skills(role: str, role_skills: Sequence[Skill]) -> tuple[Skill, ...]:
    if not isinstance(role, str) or not _IDENTIFIER.fullmatch(role.strip()):
        raise SkillCompositionError(
            "agent role must be a typed lowercase kebab-case ID"
        )

    result = tuple(role_skills)
    if any(not isinstance(skill, Skill) for skill in result):
        raise SkillCompositionError("role skills must be typed skill resources")
    seen: set[str] = set()
    for skill in result:
        if skill.metadata.name in seen:
            raise SkillCompositionError("role skill bindings contain duplicate IDs")
        seen.add(skill.metadata.name)
        if skill.entry.classification not in {"identity", "definition"}:
            raise SkillCompositionError(
                "Role skill is not an identity or role definition: "
                f"{skill.metadata.name}"
            )
        if "role" not in skill.entry.activations:
            raise SkillCompositionError(
                f"Role skill is not role-activatable: {skill.metadata.name}"
            )
    return result


def _merge_groups(
    role_skills: tuple[Skill, ...],
    approved_stack: ResolvedApprovedStackPlan | _ResolvedPersistedApprovedSkills | None,
    bound: ResolvedContextualSkills | None,
    contextual: Sequence[ResolvedContextualSkills],
    verification: ResolvedContextualSkills | None,
) -> ResolvedSkillPlan:
    contextual_skills = tuple(
        skill for selection in contextual for skill in selection.skills
    )
    groups = (
        role_skills,
        approved_stack.skills if approved_stack is not None else (),
        bound.skills if bound is not None else (),
        contextual_skills,
        verification.skills if verification is not None else (),
    )
    group_ids: list[list[str]] = [[], [], [], [], []]
    ordered: list[Skill] = []
    selected: dict[str, Skill] = {}
    for group_index, group in enumerate(groups):
        for skill in group:
            skill_id = skill.metadata.name
            if skill_id not in selected:
                selected[skill_id] = skill
                ordered.append(skill)
                group_ids[group_index].append(skill_id)

    for skill in ordered:
        selected_ids = set(selected)
        missing = [
            dependency
            for dependency in skill.entry.dependencies
            if dependency not in selected_ids
        ]
        if missing:
            raise SkillCompositionError(
                f"Skill {skill.metadata.name!r} has unresolved dependency: {missing[0]}"
            )
        for conflict in skill.entry.conflicts:
            if conflict in selected_ids:
                raise SkillCompositionError(
                    "Composed skills declare a conflict: "
                    f"{skill.metadata.name} and {conflict}"
                )

    for skill in ordered:
        for other in ordered:
            if skill.metadata.name in other.entry.conflicts:
                raise SkillCompositionError(
                    f"Composed skills declare a conflict: {skill.metadata.name} and "
                    f"{other.metadata.name}"
                )

    return ResolvedSkillPlan(
        role_skill_ids=tuple(group_ids[0]),
        approved_stack_skill_ids=tuple(group_ids[1]),
        contextual_skill_ids=tuple(group_ids[3]),
        skill_ids=tuple(skill.metadata.name for skill in ordered),
        skills=tuple(ordered),
        verification_skill_ids=tuple(group_ids[4]),
        bound_skill_ids=tuple(group_ids[2]),
    )


def resolve_skill_plan(
    role: str,
    role_skills: Sequence[Skill],
    *,
    approved_stack_plan: ApprovedStackPlan | None = None,
    approved_stack_skill_ids: Sequence[str] | None = None,
    bound_selection: BoundSkillSelection | None = None,
    contextual_selection: ContextualSkillSelection | None = None,
    invocation_selection: InvocationSkillSelection | None = None,
    verification_selection: VerificationSkillSelection | None = None,
    resource_root: Path | None = None,
    catalog: Catalog | None = None,
) -> ResolvedSkillPlan:
    """Resolve role, approved-stack, and contextual skills without inference.

    The role bindings are always resolved first. The optional additions
    must be their existing typed models; dictionaries, descriptions, aliases,
    and model output are not converted at this boundary.  Omitting both
    additions is a valid role-only resolution and does not require catalog
    resources.
    """

    role_resources = _validate_role_skills(role, role_skills)

    if approved_stack_plan is not None and not isinstance(
        approved_stack_plan, ApprovedStackPlan
    ):
        raise SkillCompositionError("approved stack addition must be a typed plan")
    if approved_stack_plan is not None and approved_stack_skill_ids is not None:
        raise SkillCompositionError(
            "approved stack plan and persisted approved skills are mutually exclusive"
        )
    if contextual_selection is not None and not isinstance(
        contextual_selection, ContextualSkillSelection
    ):
        raise SkillCompositionError("contextual addition must be a typed selection")
    if bound_selection is not None and not isinstance(
        bound_selection, BoundSkillSelection
    ):
        raise SkillCompositionError("bound addition must be a typed selection")
    if invocation_selection is not None and not isinstance(
        invocation_selection, InvocationSkillSelection
    ):
        raise SkillCompositionError("invocation addition must be a typed selection")
    if verification_selection is not None and not isinstance(
        verification_selection, VerificationSkillSelection
    ):
        raise SkillCompositionError("verification addition must be a typed selection")
    for selection_name, selection in (
        ("bound", bound_selection),
        ("contextual", contextual_selection),
        ("invocation", invocation_selection),
        ("verification", verification_selection),
    ):
        if selection is not None and selection.role != role.strip():
            raise SkillCompositionError(
                f"{selection_name.title()} selection role {selection.role!r} does not "
                f"match agent role {role.strip()!r}"
            )
    approved_stack: (
        ResolvedApprovedStackPlan | _ResolvedPersistedApprovedSkills | None
    ) = None
    if approved_stack_plan is not None:
        try:
            approved_stack = resolve_approved_stack_plan(
                approved_stack_plan,
                catalog=catalog,
                resource_root=resource_root,
            )
        except (
            ApprovedStackPlanError,
            CatalogValidationError,
            SkillRegistryError,
            SkillResourceError,
        ) as exc:
            raise SkillCompositionError(
                f"Invalid approved-stack skill composition: {exc}"
            ) from exc
    elif approved_stack_skill_ids is not None:
        try:
            loader = SkillLoader(resource_root)
            ids = tuple(approved_stack_skill_ids)
            if len(ids) != len(set(ids)):
                raise SkillCompositionError(
                    "Persisted approved-stack skills contain duplicate IDs"
                )
            skills = loader.load_many(ids)
            if any(
                skill.entry.classification != "definition"
                or "approved-plan" not in skill.entry.activations
                for skill in skills
            ):
                raise SkillCompositionError(
                    "Persisted approved-stack skills are not approved definitions"
                )
            approved_stack = _ResolvedPersistedApprovedSkills(ids, skills)
        except (SkillRegistryError, SkillResourceError) as exc:
            raise SkillCompositionError(
                f"Invalid persisted approved-stack skill composition: {exc}"
            ) from exc

    contextual: list[ResolvedContextualSkills] = []
    bound: ResolvedContextualSkills | None = None
    if bound_selection is not None:
        try:
            bound = resolve_bound_skills(
                bound_selection, resource_root=resource_root
            )
        except ContextualSkillSelectionError as exc:
            raise SkillCompositionError(
                f"Invalid bound skill composition: {exc}"
            ) from exc
    if contextual_selection is not None:
        try:
            contextual.append(
                resolve_contextual_skills(
                    contextual_selection, resource_root=resource_root
                )
            )
        except ContextualSkillSelectionError as exc:
            raise SkillCompositionError(
                f"Invalid contextual skill composition: {exc}"
            ) from exc
    if invocation_selection is not None:
        try:
            contextual.append(
                resolve_invocation_skills(
                    invocation_selection, resource_root=resource_root
                )
            )
        except ContextualSkillSelectionError as exc:
            raise SkillCompositionError(
                f"Invalid invocation skill composition: {exc}"
            ) from exc

    verification: ResolvedContextualSkills | None = None
    if verification_selection is not None:
        try:
            verification = resolve_verification_skills(
                verification_selection, resource_root=resource_root
            )
        except ContextualSkillSelectionError as exc:
            raise SkillCompositionError(
                f"Invalid verification skill composition: {exc}"
            ) from exc

    return _merge_groups(
        role_resources, approved_stack, bound, contextual, verification
    )


__all__ = ["ResolvedSkillPlan", "SkillCompositionError", "resolve_skill_plan"]
