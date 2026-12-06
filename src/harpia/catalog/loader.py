"""Load, validate, and resolve Harpia's declarative catalog resources."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, Literal, TypeVar

import yaml
from pydantic import BaseModel, ValidationError

from harpia.catalog.models import Catalog, QuestionsCatalog, TechnologyCatalog
from harpia.config.resources import resource_root

T = TypeVar("T", bound=BaseModel)


class CatalogValidationError(ValueError):
    """Raised when catalog structure or an explicit catalog reference is invalid."""


class UnknownAliasError(LookupError):
    """Raised when an alias is not present in the requested namespace."""


class AmbiguousAliasError(LookupError):
    """Raised when an alias identifies multiple entries in a namespace."""


TechnologyCategory = Literal["language", "framework", "database", "auxiliary_store"]

COMPATIBILITY_CATEGORIES: tuple[str, ...] = (
    "language",
    "framework",
    "database",
    "auxiliary_store",
)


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


def _unique(entries: Iterable[Any], namespace: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for entry in entries:
        if entry.id in result:
            raise CatalogValidationError(
                f"Duplicate canonical id {entry.id!r} in {namespace}"
            )
        result[entry.id] = entry
    return result


def _validate_references(
    questions: QuestionsCatalog, technologies: TechnologyCatalog
) -> None:
    languages = _unique(technologies.backend_languages, "backend_languages")
    runtimes = _unique(
        (language.runtime for language in technologies.backend_languages), "runtimes"
    )
    framework_entries = [
        framework
        for language in technologies.backend_languages
        for framework in language.frameworks
    ]
    # ``no-framework`` is the approved shared option repeated under each language.
    # Other framework IDs must remain unique across the flattened namespace.
    seen_shared_framework: set[str] = set()
    unique_framework_entries = []
    for framework in framework_entries:
        if framework.id == "no-framework":
            if framework.id in seen_shared_framework:
                continue
            seen_shared_framework.add(framework.id)
        unique_framework_entries.append(framework)
    frameworks = _unique(unique_framework_entries, "frameworks")

    modes = _unique(technologies.frontend.rendering_modes, "rendering_modes")
    frontend = _unique(technologies.frontend.technologies, "frontend_technologies")
    data_models = _unique(technologies.databases.data_models, "data_models")
    primary = _unique(technologies.databases.primary, "primary_databases")
    auxiliary = _unique(technologies.databases.auxiliary, "auxiliary_databases")
    del runtimes, modes, frameworks
    for model in technologies.databases.data_models:
        if model.selection_kind == "selection_sentinel":
            if (
                model.concrete_databases
                or model.skill_references
                or not model.auto_select
            ):
                raise CatalogValidationError(
                    f"Invalid no-selection data model {model.id!r}"
                )
        for database_id in model.concrete_databases:
            if database_id not in primary:
                raise CatalogValidationError(
                    f"Unknown database reference {database_id!r} "
                    f"in data model {model.id!r}"
                )
    for store in technologies.databases.auxiliary:
        if store.selection_kind == "selection_sentinel" and (
            store.supported_roles or store.skill_references
        ):
            raise CatalogValidationError(
                f"Invalid auxiliary selection sentinel {store.id!r}"
            )
    for database in technologies.databases.primary:
        if database.category not in data_models:
            raise CatalogValidationError(
                f"Unknown data-model reference {database.category!r} "
                f"in database {database.id!r}"
            )
    for mode in technologies.frontend.rendering_modes:
        for technology_id in mode.technology_ids:
            if technology_id not in frontend:
                raise CatalogValidationError(
                    f"Unknown frontend reference {technology_id!r} "
                    f"in rendering mode {mode.id!r}"
                )
    for question in questions.questions:
        if question.options_source is None:
            continue
        source = question.options_source
        if source == "backend_languages" and not languages:
            raise CatalogValidationError("Question references empty backend_languages")
        if source == "selected_backend_language.frameworks" and not any(
            language.frameworks for language in languages.values()
        ):
            raise CatalogValidationError(
                "Question references selected backend language frameworks"
            )
        if (
            source == "frontend_rendering_modes"
            and not technologies.frontend.rendering_modes
        ):
            raise CatalogValidationError(
                "Question references empty frontend_rendering_modes"
            )
        if source == "frontend_technologies" and not technologies.frontend.technologies:
            raise CatalogValidationError(
                "Question references empty frontend_technologies"
            )
        if source == "database_data_models" and not data_models:
            raise CatalogValidationError(
                "Question references empty database_data_models"
            )
        if source == "selected_database_data_model.concrete_databases" and not any(
            model.concrete_databases for model in data_models.values()
        ):
            raise CatalogValidationError(
                "Question references selected data-model databases"
            )
        if source == "auxiliary_stores" and not auxiliary:
            raise CatalogValidationError("Question references empty auxiliary_stores")
        if source not in {
            "backend_languages",
            "selected_backend_language.frameworks",
            "frontend_rendering_modes",
            "frontend_technologies",
            "database_data_models",
            "selected_database_data_model.concrete_databases",
            "auxiliary_stores",
        }:
            raise CatalogValidationError(f"Unknown question options source {source!r}")


def load_catalog(root: Path | None = None) -> Catalog:
    """Load both approved resources and validate all explicit references."""
    base = root or resource_root()
    questions = load_questions(base / "catalog/stacks/questions.yml")
    technologies = load_technologies(base / "catalog/stacks/technologies.yml")
    _validate_references(questions, technologies)
    return Catalog(questions=questions, technologies=technologies)


def _namespace_entries(catalog: Catalog, namespace: str) -> Sequence[Any]:
    technology = catalog.technologies
    if namespace == "backend_languages":
        return technology.backend_languages
    if namespace == "runtimes":
        return [item.runtime for item in technology.backend_languages]
    if namespace == "frameworks":
        return [
            item
            for language in technology.backend_languages
            for item in language.frameworks
        ]
    if namespace == "rendering_modes":
        return technology.frontend.rendering_modes
    if namespace == "frontend_technologies":
        return technology.frontend.technologies
    if namespace == "data_models":
        return technology.databases.data_models
    if namespace == "primary_databases":
        return technology.databases.primary
    if namespace == "auxiliary_databases":
        return technology.databases.auxiliary
    raise CatalogValidationError(f"Unknown catalog namespace {namespace!r}")


def resolve_alias(catalog: Catalog, namespace: str, alias: str) -> str:
    """Resolve an alias to a canonical ID within one catalog namespace."""
    normalized = normalize_alias(alias)
    if not normalized:
        raise UnknownAliasError(f"Unknown alias {alias!r} in {namespace}")
    matches: set[str] = {
        str(entry.id)
        for entry in _namespace_entries(catalog, namespace)
        if normalize_alias(str(entry.id)) == normalized
        or any(normalize_alias(item) == normalized for item in entry.aliases)
    }
    if not matches:
        raise UnknownAliasError(f"Unknown alias {alias!r} in {namespace}")
    if len(matches) > 1:
        raise AmbiguousAliasError(
            f"Ambiguous alias {alias!r} in {namespace}: {sorted(matches)}"
        )
    return sorted(matches)[0]


def resolve_question_options(
    catalog: Catalog,
    question_id: str,
    *,
    selected_backend_language: str | None = None,
    selected_database_data_model: str | None = None,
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
        return list(catalog.technologies.backend_languages)
    if source == "frontend_rendering_modes":
        return list(catalog.technologies.frontend.rendering_modes)
    if source == "frontend_technologies":
        return list(catalog.technologies.frontend.technologies)
    if source == "database_data_models":
        return list(catalog.technologies.databases.data_models)
    if source == "auxiliary_stores":
        return list(catalog.technologies.databases.auxiliary)
    if source == "selected_backend_language.frameworks":
        if selected_backend_language is None:
            raise CatalogValidationError(
                "selected_backend_language is required for framework options"
            )
        language = next(
            (
                item
                for item in catalog.technologies.backend_languages
                if item.id == selected_backend_language
            ),
            None,
        )
        if language is None:
            raise CatalogValidationError(
                f"Unknown backend language {selected_backend_language!r}"
            )
        return list(language.frameworks)
    if source == "selected_database_data_model.concrete_databases":
        if selected_database_data_model is None:
            raise CatalogValidationError(
                "selected_database_data_model is required for database options"
            )
        model = next(
            (
                item
                for item in catalog.technologies.databases.data_models
                if item.id == selected_database_data_model
            ),
            None,
        )
        if model is None:
            raise CatalogValidationError(
                f"Unknown data model {selected_database_data_model!r}"
            )
        databases = {item.id: item for item in catalog.technologies.databases.primary}
        return [databases[item] for item in model.concrete_databases]
    raise CatalogValidationError(f"Unknown question options source {source!r}")


_CATEGORY_NAMESPACES: dict[str, str] = {
    "framework": "frameworks",
    "database": "primary_databases",
    "auxiliary_store": "auxiliary_databases",
}


def resolve_technology(
    catalog: Catalog, category: TechnologyCategory, name: str
) -> str:
    """Resolve one category-scoped technology name to its canonical ID."""
    if category == "language":
        normalized = normalize_alias(name)
        if not normalized:
            raise UnknownAliasError(f"Unknown alias {name!r} in languages")
        matches: set[str] = set()
        for language in catalog.technologies.backend_languages:
            if (
                normalize_alias(language.id) == normalized
                or any(normalize_alias(item) == normalized for item in language.aliases)
                or normalize_alias(language.runtime.id) == normalized
                or any(
                    normalize_alias(item) == normalized
                    for item in language.runtime.aliases
                )
            ):
                matches.add(language.id)
        if not matches:
            raise UnknownAliasError(f"Unknown alias {name!r} in languages")
        if len(matches) > 1:
            raise AmbiguousAliasError(
                f"Ambiguous alias {name!r} in languages: {sorted(matches)}"
            )
        return sorted(matches)[0]
    namespace = _CATEGORY_NAMESPACES.get(category)
    if namespace is None:
        raise CatalogValidationError(f"Unknown technology category {category!r}")
    return resolve_alias(catalog, namespace, name)


def list_technology_entries(
    catalog: Catalog, category: TechnologyCategory
) -> tuple[tuple[str, str], ...]:
    """Return canonical compatibility entries in validated catalog order."""
    technology = catalog.technologies
    entries: Iterable[Any]
    if category == "language":
        entries = technology.backend_languages
    elif category == "framework":
        entries = [
            f for language in technology.backend_languages for f in language.frameworks
        ]
    elif category == "database":
        entries = technology.databases.primary
    elif category == "auxiliary_store":
        entries = technology.databases.auxiliary
    else:
        raise CatalogValidationError("Unknown technology category")
    result: list[tuple[str, str]] = []
    seen: set[str] = set()
    for entry in entries:
        if entry.id not in seen:
            seen.add(entry.id)
            result.append((entry.id, entry.label))
    return tuple(result)
