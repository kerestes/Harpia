"""Resolve explicit approved technology plans into definition skills."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, TypeVar

from harpia.catalog.loader import (
    entities_by_category,
    incoming_entities,
    load_catalog,
    outgoing_entities,
)
from harpia.catalog.models import Catalog

from .loader import Skill, SkillLoader, SkillResourceError
from .models import ApprovedStackPlan


class ApprovedStackPlanError(ValueError):
    """Raised when an explicit plan is unknown, inconsistent, or unsafe."""


class _CatalogEntry(Protocol):
    id: str


CatalogEntry = TypeVar("CatalogEntry", bound=_CatalogEntry)


@dataclass(frozen=True)
class ResolvedApprovedStackPlan:
    """The selected plan and only the definition resources it names."""

    plan: ApprovedStackPlan
    skill_ids: tuple[str, ...]
    skills: tuple[Skill, ...]


def _append_unique(target: list[str], values: Iterable[str]) -> None:
    for value in values:
        if value not in target:
            target.append(value)


def _catalog_skill_ids(catalog: Catalog) -> tuple[str, ...]:
    """Return all skill references declared by catalog technology resources."""

    references: list[str] = []
    for entity in catalog.technologies.entities:
        _append_unique(references, entity.skill_references)
    return tuple(references)


def _validate_catalog_skill_references(
    catalog: Catalog, loader: SkillLoader
) -> None:
    """Validate catalog references against typed registry metadata."""

    for skill_id in _catalog_skill_ids(catalog):
        try:
            entry = loader.registry.by_id(skill_id)
        except KeyError as exc:
            raise ApprovedStackPlanError(
                f"Catalog contains unknown skill reference: {skill_id}"
            ) from exc
        if entry.classification != "definition":
            raise ApprovedStackPlanError(
                f"Catalog skill reference is not a definition skill: {skill_id}"
            )
        if "approved-plan" not in entry.activations:
            raise ApprovedStackPlanError(
                f"Catalog skill reference is not approved-plan activatable: {skill_id}"
            )


def _by_id(
    entries: Iterable[CatalogEntry], identifier: str, kind: str
) -> CatalogEntry:
    for entry in entries:
        if entry.id == identifier:
            return entry
    raise ApprovedStackPlanError(f"Unknown {kind}: {identifier}")


def _load_selected(
    loader: SkillLoader, skill_ids: list[str]
) -> tuple[Skill, ...]:
    try:
        return loader.load_many(skill_ids)
    except SkillResourceError as exc:
        raise ApprovedStackPlanError(
            f"Selected approved-plan skill resource is invalid: {exc}"
        ) from exc


def resolve_approved_stack_plan(
    plan: ApprovedStackPlan,
    *,
    catalog: Catalog | None = None,
    resource_root: Path | None = None,
) -> ResolvedApprovedStackPlan:
    """Resolve only explicit canonical IDs from one validated catalog.

    Missing optional fields remain missing.  No alias, description, model
    output, or candidate list is consulted by this function.  Rendering
    mode is plan context only in this card: it selects no skill and imposes
    no compatibility validation.
    """

    if not isinstance(plan, ApprovedStackPlan):
        raise ApprovedStackPlanError("approved stack plan must be a typed plan")
    selected_catalog = catalog or load_catalog(resource_root)
    loader = SkillLoader(resource_root)
    _validate_catalog_skill_references(selected_catalog, loader)
    skill_ids: list[str] = []

    language = (
        _by_id(
            entities_by_category(selected_catalog, "language"),
            plan.backend_language,
            "backend language",
        )
        if plan.backend_language is not None
        else None
    )
    if language is not None:
        _append_unique(skill_ids, language.skill_references)

    if plan.runtime is not None:
        if language is None:
            raise ApprovedStackPlanError("A runtime requires a backend language")
        reachable = {
            item.id
            for item in outgoing_entities(selected_catalog, language.id, "runs_on")
        }
        if plan.runtime not in reachable:
            raise ApprovedStackPlanError(
                f"Runtime {plan.runtime!r} does not belong to backend language "
                f"{plan.backend_language!r}"
            )

    if plan.framework is not None:
        if language is None:
            raise ApprovedStackPlanError("A framework requires a backend language")
        framework = _by_id(
            incoming_entities(selected_catalog, language.id, "implemented_under"),
            plan.framework,
            "framework",
        )
        _append_unique(skill_ids, framework.skill_references)

    if plan.frontend_technology is not None:
        frontend_technology = _by_id(
            entities_by_category(selected_catalog, "frontend_technology"),
            plan.frontend_technology,
            "frontend technology",
        )
        _append_unique(skill_ids, frontend_technology.skill_references)

    if plan.primary_database is not None:
        database = _by_id(
            entities_by_category(selected_catalog, "primary_database"),
            plan.primary_database,
            "primary database",
        )
        _append_unique(skill_ids, database.skill_references)

    if plan.auxiliary_store is not None:
        store = _by_id(
            entities_by_category(selected_catalog, "auxiliary_store"),
            plan.auxiliary_store,
            "auxiliary store",
        )
        _append_unique(skill_ids, store.skill_references)

    skills = _load_selected(loader, skill_ids)
    for skill in skills:
        entry = skill.entry
        if (
            entry.classification != "definition"
            or "approved-plan" not in entry.activations
        ):
            raise ApprovedStackPlanError(
                f"Selected skill is not an approved definition resource: {entry.id}"
            )
    return ResolvedApprovedStackPlan(
        plan=plan, skill_ids=tuple(skill_ids), skills=skills
    )


__all__ = [
    "ApprovedStackPlanError",
    "ResolvedApprovedStackPlan",
    "resolve_approved_stack_plan",
]
