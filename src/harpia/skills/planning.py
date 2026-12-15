"""Resolve explicit approved technology plans into definition skills."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, TypeVar

from harpia.catalog.loader import (
    incoming_entities,
    load_catalog,
    outgoing_entities,
)
from harpia.catalog.models import Catalog, TechnologyEntity

from .loader import Skill, SkillLoader, SkillResourceError
from .models import ApprovedStackPlan, SkillApplicabilitySelector


class ApprovedStackPlanError(ValueError):
    """Raised when an explicit plan is unknown, inconsistent, or unsafe."""


class StackDependencyError(ApprovedStackPlanError):
    """A selected framework or runtime needs one graph-declared language."""

    def __init__(self, kind: str, identifier: str, alternatives: tuple[str, ...]):
        self.kind = kind
        self.identifier = identifier
        self.alternatives = alternatives
        super().__init__(
            f"{kind.capitalize()} {identifier!r} requires a selected language; "
            f"available alternatives: {', '.join(alternatives)}"
        )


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


def _validate_applies_to_against_catalog(catalog: Catalog, loader: SkillLoader) -> None:
    """Fail closed on unknown entities, categories, or data tags.

    Every skill declaring a non-empty ``applies_to`` must also be a
    definition skill activatable by an approved plan, mirroring the former
    catalog-reference validation scope.
    """

    entities = catalog.technologies.entities
    entity_ids = {entity.id for entity in entities}
    entity_by_id = {entity.id: entity for entity in entities}
    categories = {entity.category for entity in entities}
    data_tags = {
        entity.data_category
        for entity in entities
        if entity.category == "storage" and entity.data_category is not None
    }
    for entry in loader.registry.skills:
        if not entry.applies_to:
            continue
        if entry.classification != "definition":
            raise ApprovedStackPlanError(
                f"Skill with applies_to is not a definition skill: {entry.id}"
            )
        if "approved-plan" not in entry.activations:
            raise ApprovedStackPlanError(
                f"Skill with applies_to is not approved-plan activatable: {entry.id}"
            )
        for selector in entry.applies_to:
            if selector.entity is not None and selector.entity not in entity_ids:
                raise ApprovedStackPlanError(
                    f"Skill {entry.id} applies_to references unknown entity: "
                    f"{selector.entity}"
                )
            if selector.entity is not None:
                selected_entity = entity_by_id.get(selector.entity)
                if (
                    selected_entity is not None
                    and selected_entity.category == "runtime"
                ):
                    raise ApprovedStackPlanError(
                        f"Skill {entry.id} applies_to must not reference a "
                        f"runtime entity: {selector.entity}"
                    )
            if selector.category == "runtime":
                raise ApprovedStackPlanError(
                    f"Skill {entry.id} applies_to must not reference the "
                    "runtime category"
                )
            if selector.category is not None and selector.category not in categories:
                raise ApprovedStackPlanError(
                    f"Skill {entry.id} applies_to references unknown category: "
                    f"{selector.category}"
                )
            if (
                selector.data_category is not None
                and selector.data_category not in data_tags
            ):
                raise ApprovedStackPlanError(
                    f"Skill {entry.id} applies_to references unknown "
                    f"data_category: {selector.data_category}"
                )


def _selector_matches_entity(
    selector: SkillApplicabilitySelector, entity: TechnologyEntity
) -> bool:
    if selector.entity is not None:
        return selector.entity == entity.id
    if selector.category != entity.category:
        return False
    if selector.data_category is None:
        return True
    return entity.data_category == selector.data_category


def _skills_for_entity(
    loader: SkillLoader, entity: TechnologyEntity | None
) -> list[str]:
    """Return registry-ordered skill IDs whose selector matches ``entity``."""

    if entity is None:
        return []
    return [
        entry.id
        for entry in loader.registry.skills
        if any(
            _selector_matches_entity(selector, entity) for selector in entry.applies_to
        )
    ]


def _skills_for_storage_category(
    loader: SkillLoader, store: TechnologyEntity
) -> list[str]:
    """Return category-selected skills for a storage entity.

    Only category selectors (with or without a data tag) participate here;
    Concrete entity selectors run at the following anchor.
    """

    return [
        entry.id
        for entry in loader.registry.skills
        if any(
            selector.category == "storage"
            and (
                selector.data_category is None
                or selector.data_category == store.data_category
            )
            for selector in entry.applies_to
        )
    ]


def _skills_for_storage_entity(
    loader: SkillLoader, store: TechnologyEntity
) -> list[str]:
    return [
        entry.id
        for entry in loader.registry.skills
        if any(selector.entity == store.id for selector in entry.applies_to)
    ]


def _by_id(entries: Iterable[CatalogEntry], identifier: str, kind: str) -> CatalogEntry:
    for entry in entries:
        if entry.id == identifier:
            return entry
    raise ApprovedStackPlanError(f"Unknown {kind}: {identifier}")


def _load_selected(loader: SkillLoader, skill_ids: list[str]) -> tuple[Skill, ...]:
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

    IDs are processed in selection order, with duplicate skills omitted.
    Storage category selectors precede entity selectors for each store.
    """

    if not isinstance(plan, ApprovedStackPlan):
        raise ApprovedStackPlanError("approved stack plan must be a typed plan")
    selected_catalog = catalog or load_catalog(resource_root)
    loader = SkillLoader(resource_root)
    _validate_applies_to_against_catalog(selected_catalog, loader)
    skill_ids: list[str] = []

    selected = [
        _by_id(selected_catalog.technologies.entities, identifier, "technology")
        for identifier in dict.fromkeys(plan.technology_ids)
    ]
    selected_ids = {entity.id for entity in selected}
    for entity in selected:
        if entity.category == "framework":
            alternatives = outgoing_entities(
                selected_catalog, entity.id, "implemented_under"
            )
            if not selected_ids.intersection(item.id for item in alternatives):
                raise StackDependencyError(
                    "framework", entity.id, tuple(item.id for item in alternatives)
                )
        elif entity.category == "runtime":
            alternatives = incoming_entities(selected_catalog, entity.id, "runs_on")
            if not selected_ids.intersection(item.id for item in alternatives):
                raise StackDependencyError(
                    "runtime", entity.id, tuple(item.id for item in alternatives)
                )
    for entity in selected:
        if entity.category == "storage":
            _append_unique(skill_ids, _skills_for_storage_category(loader, entity))
            _append_unique(skill_ids, _skills_for_storage_entity(loader, entity))
        else:
            _append_unique(skill_ids, _skills_for_entity(loader, entity))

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
