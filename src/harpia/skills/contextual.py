"""Resolve explicitly selected contextual skill resources."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .loader import Skill, SkillLoader, SkillRegistryError, SkillResourceError

_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


class _ContextualSkillSelection(BaseModel):
    """Shared shape for activation-specific contextual selections."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    role: str = Field(min_length=1, max_length=64)
    skill_ids: list[str] = Field(default_factory=list)

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        value = value.strip()
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("contextual selection roles must be lowercase kebab-case")
        return value

    @field_validator("skill_ids")
    @classmethod
    def validate_skill_ids(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("contextual skill selection contains duplicate IDs")
        if any(not _IDENTIFIER.fullmatch(item) for item in value):
            raise ValueError(
                "contextual skill selection IDs must be lowercase kebab-case IDs"
            )
        return value


class ContextualSkillSelection(_ContextualSkillSelection):
    """A typed task selection containing canonical contextual skill IDs."""

    activation: Literal["task"] = "task"


TaskSkillSelection = ContextualSkillSelection


class InvocationSkillSelection(_ContextualSkillSelection):
    """A typed invocation selection containing canonical contextual skill IDs."""

    activation: Literal["invocation"] = "invocation"


class VerificationSkillSelection(_ContextualSkillSelection):
    """A typed verification selection containing canonical verification IDs."""

    activation: Literal["verification"] = "verification"


class BoundSkillSelection(_ContextualSkillSelection):
    """Project-confirmed definition/contextual skills for one agent.

    Applicability and compatible-role metadata are discovery hints only.  The
    binding boundary still rejects identity skills and leaves dependency and
    conflict enforcement to composition.
    """


class ContextualSkillSelectionError(ValueError):
    """Raised when an explicit contextual skill selection is invalid."""


@dataclass(frozen=True)
class ResolvedContextualSkills:
    """An activation-specific selection and its validated resources."""

    selection: _ContextualSkillSelection
    skill_ids: tuple[str, ...]
    skills: tuple[Skill, ...]


def _validate_selection_entries(
    selection: _ContextualSkillSelection,
    loader: SkillLoader,
    expected_activation: Literal["task", "invocation", "verification"],
) -> None:
    selected = set(selection.skill_ids)
    entries = []
    for skill_id in selection.skill_ids:
        try:
            entry = loader.registry.by_id(skill_id)
        except KeyError as exc:
            raise ContextualSkillSelectionError(
                f"Unknown skill ID: {skill_id}"
            ) from exc
        if (
            entry.classification != "contextual"
            or expected_activation not in entry.activations
        ):
            raise ContextualSkillSelectionError(
                "Selected skill is not contextual and "
                f"{expected_activation}-activatable: {skill_id}"
            )
        if entry.compatible_roles and selection.role not in entry.compatible_roles:
            raise ContextualSkillSelectionError(
                f"Skill {skill_id!r} is not compatible with role {selection.role!r}"
            )
        entries.append(entry)

    for entry in entries:
        missing = [
            dependency
            for dependency in entry.dependencies
            if dependency not in selected
        ]
        if missing:
            raise ContextualSkillSelectionError(
                f"Skill {entry.id!r} has unresolved dependency: {missing[0]}"
            )
        if any(
            dependency_entry.classification != "contextual"
            or expected_activation not in dependency_entry.activations
            for dependency_entry in (
                loader.registry.by_id(dependency) for dependency in entry.dependencies
            )
        ):
            raise ContextualSkillSelectionError(
                "Skill "
                f"{entry.id!r} depends on a non-contextual or non-"
                f"{expected_activation} skill"
            )
        for conflict in entry.conflicts:
            if conflict in selected:
                raise ContextualSkillSelectionError(
                    f"Selected skills declare a conflict: {entry.id} and {conflict}"
                )

    for entry in entries:
        if any(entry.id in other.conflicts for other in entries):
            conflicting = next(
                other.id for other in entries if entry.id in other.conflicts
            )
            raise ContextualSkillSelectionError(
                f"Selected skills declare a conflict: {entry.id} and {conflicting}"
            )


def _resolve_contextual_selection(
    selection: _ContextualSkillSelection,
    *,
    expected_type: type[_ContextualSkillSelection],
    expected_activation: Literal["task", "invocation", "verification"],
    error_label: str,
    resource_root: Path | None,
) -> ResolvedContextualSkills:
    if not isinstance(selection, expected_type):
        raise ContextualSkillSelectionError(
            f"{error_label} skill selection must be a typed selection"
        )
    try:
        loader = SkillLoader(resource_root)
    except SkillRegistryError as exc:
        raise ContextualSkillSelectionError(
            f"Invalid {error_label} skill registry: {exc}"
        ) from exc
    _validate_selection_entries(selection, loader, expected_activation)
    try:
        skills = loader.load_many(selection.skill_ids)
    except SkillResourceError as exc:
        raise ContextualSkillSelectionError(
            f"Selected {error_label} skill resource is invalid: {exc}"
        ) from exc
    return ResolvedContextualSkills(
        selection=selection,
        skill_ids=tuple(selection.skill_ids),
        skills=skills,
    )


def resolve_contextual_skills(
    selection: ContextualSkillSelection,
    *,
    resource_root: Path | None = None,
) -> ResolvedContextualSkills:
    """Resolve only explicit, contextual, task-activated skill IDs."""

    return _resolve_contextual_selection(
        selection,
        expected_type=ContextualSkillSelection,
        expected_activation="task",
        error_label="contextual",
        resource_root=resource_root,
    )


def resolve_invocation_skills(
    selection: InvocationSkillSelection,
    *,
    resource_root: Path | None = None,
) -> ResolvedContextualSkills:
    """Resolve only explicit, contextual, invocation-activated skill IDs."""

    return _resolve_contextual_selection(
        selection,
        expected_type=InvocationSkillSelection,
        expected_activation="invocation",
        error_label="invocation",
        resource_root=resource_root,
    )


def resolve_verification_skills(
    selection: VerificationSkillSelection,
    *,
    resource_root: Path | None = None,
) -> ResolvedContextualSkills:
    """Resolve only explicit, contextual, verification-activated skill IDs."""

    return _resolve_contextual_selection(
        selection,
        expected_type=VerificationSkillSelection,
        expected_activation="verification",
        error_label="verification",
        resource_root=resource_root,
    )


def resolve_bound_skills(
    selection: BoundSkillSelection,
    *,
    resource_root: Path | None = None,
) -> ResolvedContextualSkills:
    """Load project-bound non-identity skills without semantic fit inference."""
    if not isinstance(selection, BoundSkillSelection):
        raise ContextualSkillSelectionError(
            "bound skill selection must be a typed selection"
        )
    try:
        loader = SkillLoader(resource_root)
    except SkillRegistryError as exc:
        raise ContextualSkillSelectionError(
            f"Invalid bound skill registry: {exc}"
        ) from exc
    entries = []
    for skill_id in selection.skill_ids:
        try:
            entry = loader.registry.by_id(skill_id)
        except KeyError as exc:
            raise ContextualSkillSelectionError(
                f"Unknown skill ID: {skill_id}"
            ) from exc
        if entry.classification == "identity":
            raise ContextualSkillSelectionError(
                f"Identity skill cannot be project-bound: {skill_id}"
            )
        entries.append(entry)
    for entry in entries:
        selected = set(selection.skill_ids)
        missing = [
            dependency
            for dependency in entry.dependencies
            if dependency not in selected
        ]
        if missing:
            # Dependencies already supplied by the target's role are resolved
            # by composition; only dependencies missing from both groups fail
            # there.
            continue
        if any(
            conflict in selected
            for conflict in entry.conflicts
        ):
            raise ContextualSkillSelectionError(
                f"Selected skills declare a conflict: {entry.id}"
            )
    try:
        skills = loader.load_many(selection.skill_ids)
    except SkillResourceError as exc:
        raise ContextualSkillSelectionError(
            f"Selected bound skill resource is invalid: {exc}"
        ) from exc
    return ResolvedContextualSkills(
        selection=selection,
        skill_ids=tuple(selection.skill_ids),
        skills=skills,
    )


__all__ = [
    "ContextualSkillSelection",
    "ContextualSkillSelectionError",
    "BoundSkillSelection",
    "InvocationSkillSelection",
    "ResolvedContextualSkills",
    "TaskSkillSelection",
    "VerificationSkillSelection",
    "resolve_contextual_skills",
    "resolve_invocation_skills",
    "resolve_verification_skills",
    "resolve_bound_skills",
]
