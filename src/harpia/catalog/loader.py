"""Load, validate, and resolve Harpia's declarative catalog resources."""

from __future__ import annotations

from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from harpia.catalog.models import (
    Catalog,
    CompatibilityCategory,
    EntityCategory,
    QuestionsCatalog,
    RelationType,
    TechnologyCatalog,
    TechnologyEntity,
)
from harpia.config.resources import resource_root

T = TypeVar("T", bound=BaseModel)

__all__ = [
    "AmbiguousAliasError",
    "CatalogValidationError",
    "UnknownAliasError",
    "entities_by_category",
    "incoming_entities",
    "list_technology_entries",
    "load_catalog",
    "normalize_alias",
    "outgoing_entities",
    "resolve_question_options",
    "resolve_technology",
]


class CatalogValidationError(ValueError):
    """Raised when catalog structure or an explicit catalog reference is invalid."""


class UnknownAliasError(LookupError):
    """Raised when an alias is not present in the requested category."""


class AmbiguousAliasError(LookupError):
    """Raised when an alias identifies multiple entries in a category."""


# Facade category -> entity category. ``database`` is the only rename.
_FACADE_TO_ENTITY_CATEGORY: dict[str, EntityCategory] = {
    "language": "language",
    "framework": "framework",
    "database": "primary_database",
    "auxiliary_store": "auxiliary_store",
    "frontend_technology": "frontend_technology",
}

# Closed set of question options sources.
_QUESTION_OPTIONS_SOURCES = frozenset(
    {
        "backend_languages",
        "selected_backend_language.frameworks",
        "frontend_technologies",
        "primary_databases",
        "auxiliary_stores",
    }
)

# Closed relation endpoint category pairs: type -> (source category, target category).
_RELATION_ENDPOINTS: dict[str, tuple[EntityCategory, EntityCategory]] = {
    "implemented_under": ("framework", "language"),
    "runs_on": ("language", "runtime"),
}


def normalize_alias(value: str) -> str:
    """Normalize an alias case-insensitively, ignoring punctuation and spaces."""
    return "".join(character for character in value.casefold() if character.isalnum())


def _read_yaml(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as stream:
            value = yaml.safe_load(stream)
    except (OSError, yaml.YAMLError) as exc:
        raise CatalogValidationError(
            f"Unable to read catalog resource {path}: {exc}"
        ) from exc
    if not isinstance(value, dict):
        raise CatalogValidationError(f"Catalog resource must contain a mapping: {path}")
    return value


def _parse(model: type[T], raw: dict[str, Any], path: Path) -> T:
    try:
        return model.model_validate(raw)
    except ValidationError as exc:
        raise CatalogValidationError(f"Invalid catalog resource {path}: {exc}") from exc


def load_questions(path: Path | None = None) -> QuestionsCatalog:
    """Load the approved question resource."""
    return _parse(
        QuestionsCatalog,
        _read_yaml(path or resource_root() / "catalog/stacks/questions.yml"),
        path or Path("questions.yml"),
    )


def load_technologies(path: Path | None = None) -> TechnologyCatalog:
    """Load the approved technology resource."""
    return _parse(
        TechnologyCatalog,
        _read_yaml(path or resource_root() / "catalog/stacks/technologies.yml"),
        path or Path("technologies.yml"),
    )


def _entity_category(facade_category: str) -> EntityCategory:
    try:
        return _FACADE_TO_ENTITY_CATEGORY[facade_category]
    except KeyError:
        raise CatalogValidationError(
            f"Unknown technology category {facade_category!r}"
        ) from None


def entities_by_category(
    catalog: Catalog, category: EntityCategory
) -> tuple[TechnologyEntity, ...]:
    """Return entities of one category in catalog file order."""
    return tuple(
        entity
        for entity in catalog.technologies.entities
        if entity.category == category
    )


def _adjacency(
    technologies: TechnologyCatalog,
) -> tuple[
    dict[tuple[str, str], tuple[TechnologyEntity, ...]],
    dict[tuple[str, str], tuple[TechnologyEntity, ...]],
]:
    """Build loader-private outgoing/incoming adjacency keyed by (type, endpoint id)."""
    by_id = {entity.id: entity for entity in technologies.entities}
    outgoing: dict[tuple[str, str], list[TechnologyEntity]] = {}
    incoming: dict[tuple[str, str], list[TechnologyEntity]] = {}
    for relation in technologies.relations:
        source = by_id.get(relation.source)
        target = by_id.get(relation.target)
        if source is None or target is None:
            raise CatalogValidationError(
                f"Unknown relation endpoint in relation {relation.type!r} "
                f"{relation.source!r} -> {relation.target!r}"
            )
        outgoing.setdefault((relation.type, relation.source), []).append(target)
        incoming.setdefault((relation.type, relation.target), []).append(source)
    frozen_outgoing = {key: tuple(value) for key, value in outgoing.items()}
    frozen_incoming = {key: tuple(value) for key, value in incoming.items()}
    return frozen_outgoing, frozen_incoming


def outgoing_entities(
    catalog: Catalog, entity_id: str, relation_type: RelationType
) -> tuple[TechnologyEntity, ...]:
    """Return targets reachable from ``entity_id`` in relation order."""
    outgoing, _ = _adjacency(catalog.technologies)
    return outgoing.get((relation_type, entity_id), ())


def incoming_entities(
    catalog: Catalog, entity_id: str, relation_type: RelationType
) -> tuple[TechnologyEntity, ...]:
    """Return sources reaching ``entity_id`` in relation order."""
    _, incoming = _adjacency(catalog.technologies)
    return incoming.get((relation_type, entity_id), ())


def _validate_references(
    questions: QuestionsCatalog, technologies: TechnologyCatalog
) -> None:
    by_id: dict[str, TechnologyEntity] = {}
    for entity in technologies.entities:
        if entity.id in by_id:
            raise CatalogValidationError(
                f"Duplicate canonical id {entity.id!r} in entities"
            )
        by_id[entity.id] = entity

    for entity in technologies.entities:
        normalized_id = normalize_alias(entity.id)
        seen: set[str] = set()
        for alias in entity.aliases:
            normalized = normalize_alias(alias)
            if normalized == normalized_id:
                raise CatalogValidationError(
                    f"Invalid alias {alias!r} for entity {entity.id!r}: "
                    "alias duplicates the entity id"
                )
            if normalized in seen:
                raise CatalogValidationError(
                    f"Invalid alias {alias!r} for entity {entity.id!r}: "
                    "duplicate alias"
                )
            seen.add(normalized)

    seen_relations: set[tuple[str, str, str]] = set()
    for relation in technologies.relations:
        triple = (relation.type, relation.source, relation.target)
        if triple in seen_relations:
            raise CatalogValidationError(
                f"Duplicate relation {relation.type!r} "
                f"{relation.source!r} -> {relation.target!r}"
            )
        seen_relations.add(triple)
        source = by_id.get(relation.source)
        target = by_id.get(relation.target)
        if source is None or target is None:
            raise CatalogValidationError(
                f"Unknown relation endpoint in relation {relation.type!r} "
                f"{relation.source!r} -> {relation.target!r}"
            )
        expected = _RELATION_ENDPOINTS.get(relation.type)
        if expected is None or (source.category, target.category) != expected:
            raise CatalogValidationError(
                f"Invalid relation category pair for {relation.type!r}: "
                f"{relation.source!r} ({source.category}) -> "
                f"{relation.target!r} ({target.category})"
            )

    outgoing, incoming = _adjacency(technologies)
    for entity in technologies.entities:
        if entity.category == "framework" and not outgoing.get(
            ("implemented_under", entity.id)
        ):
            raise CatalogValidationError(
                f"Framework {entity.id!r} has no implemented_under relation"
            )
        if entity.category == "runtime" and not incoming.get(
            ("runs_on", entity.id)
        ):
            raise CatalogValidationError(
                f"Runtime {entity.id!r} has no incoming runs_on relation"
            )

    def _category_nonempty(category: EntityCategory) -> bool:
        return any(entity.category == category for entity in technologies.entities)

    for question in questions.questions:
        if question.options_source is not None and question.choices is not None:
            raise CatalogValidationError(
                f"Question {question.id!r} sets both options_source and choices"
            )
        options_source = question.options_source
        if options_source is None:
            continue
        if options_source not in _QUESTION_OPTIONS_SOURCES:
            raise CatalogValidationError(
                f"Unknown question options source {options_source!r}"
            )
        if options_source == "backend_languages" and not _category_nonempty("language"):
            raise CatalogValidationError("Question references empty backend_languages")
        if options_source == "selected_backend_language.frameworks" and not any(
            incoming.get(("implemented_under", entity.id))
            for entity in technologies.entities
            if entity.category == "language"
        ):
            raise CatalogValidationError(
                "Question references selected backend language frameworks"
            )
        if options_source == "frontend_technologies" and not _category_nonempty(
            "frontend_technology"
        ):
            raise CatalogValidationError(
                "Question references empty frontend_technologies"
            )
        if options_source == "primary_databases" and not _category_nonempty(
            "primary_database"
        ):
            raise CatalogValidationError("Question references empty primary_databases")
        if options_source == "auxiliary_stores" and not _category_nonempty(
            "auxiliary_store"
        ):
            raise CatalogValidationError("Question references empty auxiliary_stores")


def load_catalog(root: Path | None = None) -> Catalog:
    """Load both approved resources and validate all explicit references."""
    base = root or resource_root()
    questions = load_questions(base / "catalog/stacks/questions.yml")
    technologies = load_technologies(base / "catalog/stacks/technologies.yml")
    _validate_references(questions, technologies)
    return Catalog(questions=questions, technologies=technologies)


def resolve_question_options(
    catalog: Catalog,
    question_id: str,
    *,
    selected_backend_language: str | None = None,
) -> list[Any]:
    """Resolve one question's declared source without guessing context."""
    question = next(
        (item for item in catalog.questions.questions if item.id == question_id),
        None,
    )
    if question is None:
        raise CatalogValidationError(f"Unknown question {question_id!r}")
    source = question.options_source
    if source is None:
        return list(question.choices or [])
    if source == "backend_languages":
        return list(entities_by_category(catalog, "language"))
    if source == "frontend_technologies":
        return list(entities_by_category(catalog, "frontend_technology"))
    if source == "primary_databases":
        return list(entities_by_category(catalog, "primary_database"))
    if source == "auxiliary_stores":
        return list(entities_by_category(catalog, "auxiliary_store"))
    if source == "selected_backend_language.frameworks":
        if selected_backend_language is None:
            raise CatalogValidationError(
                "selected_backend_language is required for framework options"
            )
        language = next(
            (
                item
                for item in entities_by_category(catalog, "language")
                if item.id == selected_backend_language
            ),
            None,
        )
        if language is None:
            raise CatalogValidationError(
                f"Unknown backend language {selected_backend_language!r}"
            )
        return list(incoming_entities(catalog, language.id, "implemented_under"))
    raise CatalogValidationError(f"Unknown question options source {source!r}")


def _matches(entity: TechnologyEntity, normalized: str) -> bool:
    return normalize_alias(entity.id) == normalized or any(
        normalize_alias(alias) == normalized for alias in entity.aliases
    )


def resolve_technology(
    catalog: Catalog, category: CompatibilityCategory, name: str
) -> str:
    """Resolve one facade-category-scoped technology name to its canonical ID."""
    entity_category = _entity_category(category)
    normalized = normalize_alias(name)
    if not normalized:
        raise UnknownAliasError(f"Unknown alias {name!r} in {category}")
    matches: set[str] = set()
    if entity_category == "language":
        for language in entities_by_category(catalog, "language"):
            runtimes = outgoing_entities(catalog, language.id, "runs_on")
            if _matches(language, normalized) or any(
                _matches(runtime, normalized) for runtime in runtimes
            ):
                matches.add(language.id)
    else:
        for entity in entities_by_category(catalog, entity_category):
            if _matches(entity, normalized):
                matches.add(entity.id)
    if not matches:
        raise UnknownAliasError(f"Unknown alias {name!r} in {category}")
    if len(matches) > 1:
        raise AmbiguousAliasError(
            f"Ambiguous alias {name!r} in {category}: {sorted(matches)}"
        )
    return sorted(matches)[0]


def list_technology_entries(
    catalog: Catalog, category: CompatibilityCategory
) -> tuple[tuple[str, str], ...]:
    """Return canonical compatibility entries in entity file order."""
    entity_category = _entity_category(category)
    return tuple(
        (entity.id, entity.label)
        for entity in entities_by_category(catalog, entity_category)
    )

