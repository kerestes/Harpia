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
            CheckStackCompatibilityRequest(category="database", name="postgres sql"),
            catalog=catalog,
        ).canonical_id
        == "postgresql"
    )
    assert (
        check_stack_compatibility(
            CheckStackCompatibilityRequest(category="auxiliary_store", name="Redis"),
            catalog=catalog,
        ).canonical_id
        == "redis"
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
            "no-framework",
            "spring-boot",
            "aspnet-core-mvc",
            "django",
            "express",
            "symfony",
            "laravel",
        ),
    )


def test_ambiguous_alias_never_selects_an_entry() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.backend_languages[0].frameworks[1].aliases.append("shared")
    catalog.technologies.backend_languages[1].frameworks[1].aliases.append("shared")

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


def test_unknown_name_exposes_deterministic_available_ids() -> None:
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest(category="framework", name="missing"),
        catalog=load_catalog(ROOT),
    )
    assert result.supported is False
    assert result.available_ids == (
        "no-framework",
        "spring-boot",
        "aspnet-core-mvc",
        "django",
        "express",
        "symfony",
        "laravel",
    )
