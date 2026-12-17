"""Focused tests for one-technology catalog support lookup."""

from pathlib import Path

import pytest

from harpia.catalog.loader import AmbiguousAliasError, load_catalog, resolve_technology
from harpia.engine.requests import CheckStackCompatibilityRequest
from harpia.engine.use_cases.check_stack_compatibility import (
    check_stack_compatibility,
)

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize("name", ["javascript", "node", "nodejs", "NodeJs", "node.js"])
def test_javascript_language_aliases_are_supported(name: str) -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="language", name=name),
        catalog=load_catalog(ROOT),
    )

    assert result.supported is True
    assert result.canonical_id == "javascript"
    assert result.reason is None


def test_kotlin_ktor_typescript_and_angular_resolve() -> None:
    catalog = load_catalog(ROOT)

    for category, name, canonical_id in (
        ("language", "kotlin", "kotlin"),
        ("language", "kotlin language", "kotlin"),
        ("language", "typescript", "typescript"),
        ("language", "ts", "typescript"),
        ("language", "node", "javascript"),
        ("framework", "ktor", "ktor"),
        ("framework", "spring", "spring-boot"),
        ("framework", "spring-boot", "spring-boot"),
        ("frontend_technology", "angular", "angular"),
        ("language", "go", "go"),
        ("language", "golang", "go"),
        ("framework", "fastapi", "fastapi"),
        ("language", "rust", "rust"),
        ("framework", "axum", "axum"),
        ("frontend_technology", "vue", "vue"),
    ):
        result = check_stack_compatibility(
            CheckStackCompatibilityRequest(category=category, name=name),  # type: ignore[arg-type]
            catalog=catalog,
        )
        assert result.supported is True, (category, name)
        assert result.canonical_id == canonical_id, (category, name)

    for category, name in (
        ("frontend_technology", "angularjs"),
        ("language", "jvm"),
    ):
        result = check_stack_compatibility(
            CheckStackCompatibilityRequest(category=category, name=name),  # type: ignore[arg-type]
            catalog=catalog,
        )
        assert result.supported is False, (category, name)
        assert result.canonical_id is None, (category, name)


def test_supported_framework_database_and_auxiliary_store_are_catalog_backed() -> None:
    catalog = load_catalog(ROOT)

    assert (
        check_stack_compatibility(
            CheckStackCompatibilityRequest(category="framework", name="Spring-Boot"),
            catalog=catalog,
        ).canonical_id
        == "spring-boot"
    )
    assert (
        check_stack_compatibility(
            CheckStackCompatibilityRequest(category="storage", name="postgres sql"),
            catalog=catalog,
        ).canonical_id
        == "postgresql"
    )
    assert (
        check_stack_compatibility(
            CheckStackCompatibilityRequest(category="storage", name="Redis"),
            catalog=catalog,
        ).canonical_id
        == "redis"
    )
    assert (
        check_stack_compatibility(
            CheckStackCompatibilityRequest(
                category="frontend_technology", name="react.js"
            ),
            catalog=catalog,
        ).canonical_id
        == "react"
    )


def test_unknown_name_is_unsupported_without_a_catalog_fallback() -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="framework", name="not-a-framework"),
        catalog=load_catalog(ROOT),
    )

    assert result == result.__class__(
        category="framework",
        name="not-a-framework",
        supported=False,
        canonical_id=None,
        reason="Technology is not supported in the requested category.",
        available_ids=(
            "spring-boot",
            "ktor",
            "aspnet-core-mvc",
            "django",
            "fastapi",
            "axum",
            "express",
            "symfony",
            "laravel",
        ),
    )


def test_ambiguous_alias_never_selects_an_entry() -> None:
    catalog = load_catalog(ROOT)
    frameworks = [
        item for item in catalog.technologies.entities if item.category == "framework"
    ]
    frameworks[0].aliases.append("shared")
    frameworks[1].aliases.append("shared")

    with pytest.raises(AmbiguousAliasError):
        resolve_technology(catalog, "framework", "shared")

    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="framework", name="shared"),
        catalog=catalog,
    )
    assert result.supported is False
    assert result.canonical_id is None
    assert result.reason == "Technology alias is ambiguous in the requested category."


def test_request_rejects_invalid_categories_and_blank_names() -> None:
    with pytest.raises(ValueError, match="category"):
        CheckStackCompatibilityRequest(category="frontend", name="react")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="name"):
        CheckStackCompatibilityRequest(category="language", name="  ")


@pytest.mark.parametrize("category", ["database", "auxiliary_store", "invalid", None])
def test_invalid_category_diagnostic_uses_current_categories(category: object) -> None:
    from harpia.catalog.models import COMPATIBILITY_CATEGORIES

    with pytest.raises(ValueError) as error:
        CheckStackCompatibilityRequest(category=category, name="x")  # type: ignore[arg-type]
    assert str(error.value) == "category must be one of " + ", ".join(
        COMPATIBILITY_CATEGORIES
    )


def test_unknown_name_exposes_deterministic_available_ids() -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="framework", name="missing"),
        catalog=load_catalog(ROOT),
    )
    assert result.supported is False
    assert result.available_ids == (
        "spring-boot",
        "ktor",
        "aspnet-core-mvc",
        "django",
        "fastapi",
        "axum",
        "express",
        "symfony",
        "laravel",
    )


@pytest.mark.parametrize(
    "category,name",
    [
        ("frontend_technology", "server-rendered"),
        ("frontend_technology", "client-rendered"),
        ("frontend_technology", "hybrid"),
        ("frontend_technology", "ssr"),
        ("frontend_technology", "angularjs"),
        ("framework", "no framework"),
        ("framework", "no-framework"),
        ("storage", "no-primary-database"),
        ("storage", "no-auxiliary-store"),
        ("language", "jvm"),
        ("language", "java virtual machine"),
        ("language", "dotnet"),
        ("language", "cpython"),
        ("language", "php-runtime"),
        ("language", "php interpreter"),
    ],
)
def test_removed_names_are_unsupported_in_their_categories(
    category: str, name: str
) -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category=category, name=name),  # type: ignore[arg-type]
        catalog=load_catalog(ROOT),
    )
    assert result.supported is False
    assert result.canonical_id is None
    assert result.reason == "Technology is not supported in the requested category."


def test_frontend_technology_unknown_exposes_new_available_ids() -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="frontend_technology", name="missing"),
        catalog=load_catalog(ROOT),
    )
    assert result.supported is False
    assert result.available_ids == ("vanilla-web", "react", "nextjs", "angular", "vue")
