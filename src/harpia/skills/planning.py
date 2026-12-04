"""Resolve explicit approved technology plans into definition skills."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, TypeVar

from harpia.catalog.loader import load_catalog
from harpia.catalog.models import Catalog, Framework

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
    technologies = catalog.technologies
    for language in technologies.backend_languages:
        _append_unique(references, language.skill_references)
        for framework in language.frameworks:
            _append_unique(references, framework.skill_references)
            if framework.server_rendering is not None:
                _append_unique(
                    references, framework.server_rendering.renderer_references
                )
    for mode in technologies.frontend.rendering_modes:
        _append_unique(references, mode.skill_references)
    for technology in technologies.frontend.technologies:
        _append_unique(references, technology.skill_references)
    for data_model in technologies.databases.data_models:
        _append_unique(references, data_model.skill_references)
    for database in technologies.databases.primary:
        _append_unique(references, database.skill_references)
    for store in technologies.databases.auxiliary:
        _append_unique(references, store.skill_references)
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
    output, or candidate list is consulted by this function.
    """

    if not isinstance(plan, ApprovedStackPlan):
        raise ApprovedStackPlanError("approved stack plan must be a typed plan")
    selected_catalog = catalog or load_catalog(resource_root)
    loader = SkillLoader(resource_root)
    _validate_catalog_skill_references(selected_catalog, loader)
    technologies = selected_catalog.technologies
    skill_ids: list[str] = []

    language = (
        _by_id(
            technologies.backend_languages, plan.backend_language, "backend language"
        )
        if plan.backend_language is not None
        else None
    )
    if language is not None:
        _append_unique(skill_ids, language.skill_references)

    if plan.runtime is not None:
        if language is None:
            raise ApprovedStackPlanError("A runtime requires a backend language")
        if language.runtime.id != plan.runtime:
            raise ApprovedStackPlanError(
                f"Runtime {plan.runtime!r} does not belong to backend language "
                f"{plan.backend_language!r}"
            )

    framework: Framework | None = None
    if plan.framework is not None:
        if language is None:
            raise ApprovedStackPlanError("A framework requires a backend language")
        framework = _by_id(language.frameworks, plan.framework, "framework")
        _append_unique(skill_ids, framework.skill_references)

    if plan.frontend_rendering_mode == "server-rendered":
        if framework is None:
            raise ApprovedStackPlanError(
                "Server-rendered frontend selection requires a backend framework"
            )
        rendering = framework.server_rendering
        if rendering is None or not rendering.supported:
            raise ApprovedStackPlanError(
                f"Framework {framework.id!r} does not support server rendering"
            )
        _append_unique(skill_ids, rendering.renderer_references)

    if plan.frontend_rendering_mode is not None:
        mode = _by_id(
            technologies.frontend.rendering_modes,
            plan.frontend_rendering_mode,
            "frontend rendering mode",
        )
        _append_unique(skill_ids, mode.skill_references)
        if plan.frontend_technology is not None and mode.technology_ids:
            if plan.frontend_technology not in mode.technology_ids:
                raise ApprovedStackPlanError(
                    f"Frontend technology {plan.frontend_technology!r} does not belong "
                    f"to rendering mode {plan.frontend_rendering_mode!r}"
                )
        elif plan.frontend_technology is not None:
            raise ApprovedStackPlanError(
                f"Frontend technology {plan.frontend_technology!r} does not belong "
                f"to rendering mode {plan.frontend_rendering_mode!r}"
            )

    if plan.frontend_technology is not None:
        frontend_technology = _by_id(
            technologies.frontend.technologies,
            plan.frontend_technology,
            "frontend technology",
        )
        _append_unique(skill_ids, frontend_technology.skill_references)

    data_model = None
    if plan.primary_database_model is not None:
        data_model = _by_id(
            technologies.databases.data_models,
            plan.primary_database_model,
            "primary database model",
        )
        if data_model.selection_kind != "selection_sentinel":
            _append_unique(skill_ids, data_model.skill_references)

    database = None
    if plan.primary_database is not None:
        if plan.primary_database == "no-primary-database":
            sentinel = _by_id(
                technologies.databases.data_models,
                "no-primary-database",
                "primary database sentinel",
            )
            if sentinel.selection_kind != "selection_sentinel":
                raise ApprovedStackPlanError(
                    "no-primary-database is not a selection sentinel"
                )
            if data_model is not None and data_model.id != sentinel.id:
                raise ApprovedStackPlanError(
                    "No primary database does not belong to the selected data model"
                )
        else:
            if data_model is None:
                raise ApprovedStackPlanError(
                    "A primary database requires an explicit data model"
                )
            database = _by_id(
                technologies.databases.primary,
                plan.primary_database,
                "primary database",
            )
            if database.category != data_model.id:
                raise ApprovedStackPlanError(
                    f"Primary database {plan.primary_database!r} does not belong "
                    f"to data model {data_model.id!r}"
                )
            _append_unique(skill_ids, database.skill_references)

    if plan.auxiliary_store is not None:
        store = _by_id(
            technologies.databases.auxiliary,
            plan.auxiliary_store,
            "auxiliary store",
        )
        if plan.auxiliary_store == "no-auxiliary-store":
            if store.selection_kind != "selection_sentinel":
                raise ApprovedStackPlanError(
                    "no-auxiliary-store is not a selection sentinel"
                )
        else:
            if store.selection_kind == "selection_sentinel":
                raise ApprovedStackPlanError(
                    f"Invalid auxiliary store selection: {plan.auxiliary_store}"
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
