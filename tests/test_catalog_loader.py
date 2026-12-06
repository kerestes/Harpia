"""Focused tests for the typed catalog boundary."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.catalog.loader import (
    AmbiguousAliasError,
    CatalogValidationError,
    UnknownAliasError,
    _validate_references,
    load_catalog,
    normalize_alias,
    resolve_alias,
    resolve_question_options,
)

ROOT = Path(__file__).parents[1]


def test_loads_and_resolves_approved_catalog() -> None:
    catalog = load_catalog(ROOT)
    assert resolve_alias(catalog, "runtimes", "Node.JS") == "nodejs"
    assert [
        language.runtime.id for language in catalog.technologies.backend_languages
    ] == ["jvm", "dotnet", "cpython", "nodejs", "php-runtime"]
    assert resolve_alias(catalog, "frameworks", "spring boot") == "spring-boot"
    assert resolve_alias(catalog, "primary_databases", "mongo") == "mongodb"
    assert normalize_alias("Spring-Boot") == normalize_alias("spring boot")


def test_aliases_are_namespace_scoped_and_unknown_aliases_fail() -> None:
    catalog = load_catalog(ROOT)
    with pytest.raises(UnknownAliasError):
        resolve_alias(catalog, "runtimes", "spring")
    with pytest.raises(CatalogValidationError):
        resolve_alias(catalog, "not-a-namespace", "spring")


def test_ambiguous_alias_is_rejected() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.backend_languages[0].runtime.aliases.append("shared runtime")
    catalog.technologies.backend_languages[1].runtime.aliases.append("shared runtime")
    with pytest.raises(AmbiguousAliasError):
        resolve_alias(catalog, "runtimes", "shared-runtime")


def test_duplicate_framework_ids_are_rejected() -> None:
    catalog = load_catalog(ROOT)
    duplicate = (
        catalog.technologies.backend_languages[0].frameworks[1].model_copy(deep=True)
    )
    catalog.technologies.backend_languages[1].frameworks.append(duplicate)
    with pytest.raises(CatalogValidationError, match="Duplicate canonical id"):
        _validate_references(catalog.questions, catalog.technologies)


def test_database_sentinels_are_explicit_and_unknown_is_not_a_selection() -> None:
    catalog = load_catalog(ROOT)
    data_models = resolve_question_options(catalog, "primary_database_model")
    no_primary = next(item for item in data_models if item.id == "no-primary-database")
    assert no_primary.selection_kind == "selection_sentinel"
    assert no_primary.concrete_databases == []
    assert no_primary.auto_select is True
    assert no_primary.skill_references == []
    assert all(
        item.id != "no-primary-database"
        for item in catalog.technologies.databases.primary
    )
    with pytest.raises(CatalogValidationError, match="Unknown data model"):
        resolve_question_options(
            catalog,
            "primary_database",
            selected_database_data_model="unknown",
        )


def test_database_branches_and_auxiliary_sentinel_resolve_from_catalog() -> None:
    catalog = load_catalog(ROOT)
    relational = resolve_question_options(
        catalog,
        "primary_database",
        selected_database_data_model="relational_sql",
    )
    assert [item.id for item in relational] == ["postgresql", "sqlite", "mysql"]
    document = resolve_question_options(
        catalog,
        "primary_database",
        selected_database_data_model="document_oriented",
    )
    assert [item.id for item in document] == ["mongodb"]
    document_model = next(
        item
        for item in catalog.technologies.databases.data_models
        if item.id == "document_oriented"
    )
    assert document_model.auto_select is True
    auxiliary = resolve_question_options(catalog, "auxiliary_store")
    assert [item.id for item in auxiliary] == ["no-auxiliary-store", "redis"]
    no_auxiliary = auxiliary[0]
    assert no_auxiliary.selection_kind == "selection_sentinel"
    assert no_auxiliary.skill_references == []
    assert catalog.technologies.databases.auxiliary[1].supported_roles == [
        "cache",
        "session",
        "queue",
    ]


def test_source_backed_questions_do_not_expose_static_choices() -> None:
    catalog = load_catalog(ROOT)
    for question in catalog.questions.questions:
        if question.options_source is not None:
            assert question.choices is None


def test_runtime_descriptor_rejects_skill_selection_field() -> None:
    from harpia.catalog.models import Runtime

    with pytest.raises(ValidationError, match="skill_references"):
        Runtime(
            id="cpython",
            label="CPython",
            aliases=["cpython"],
            skill_references=["cpython"],  # type: ignore[call-arg]
        )


def test_compatibility_catalog_entries_are_deduplicated_and_ordered() -> None:
    from harpia.catalog.loader import list_technology_entries

    catalog = load_catalog(ROOT)
    frameworks = list_technology_entries(catalog, "framework")
    assert [entry_id for entry_id, _ in frameworks].count("no-framework") == 1
    assert frameworks[0] == ("no-framework", "No framework")
    assert all(
        entry_id != "no-primary-database"
        for entry_id, _ in list_technology_entries(catalog, "database")
    )
    assert any(
        entry_id == "no-auxiliary-store"
        for entry_id, _ in list_technology_entries(catalog, "auxiliary_store")
    )
