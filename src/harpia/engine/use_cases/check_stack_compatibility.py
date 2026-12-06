"""Catalog-backed, project-independent technology support lookup."""

from __future__ import annotations

from dataclasses import dataclass

from harpia.catalog.loader import (
    AmbiguousAliasError,
    UnknownAliasError,
    list_technology_entries,
    load_catalog,
    resolve_technology,
)
from harpia.catalog.models import Catalog
from harpia.engine.requests import CheckStackCompatibilityRequest


@dataclass(frozen=True)
class CheckStackCompatibilityResult:
    """Result for exactly one category-scoped catalog technology lookup."""

    category: str
    name: str
    supported: bool
    canonical_id: str | None = None
    reason: str | None = None
    available_ids: tuple[str, ...] = ()


def check_stack_compatibility(
    request: CheckStackCompatibilityRequest,
    *,
    catalog: Catalog | None = None,
) -> CheckStackCompatibilityResult:
    """Report support without evaluating combinations, versions, or project state."""
    loaded = catalog or load_catalog()
    available_ids = tuple(
        item_id for item_id, _ in list_technology_entries(loaded, request.category)
    )
    try:
        canonical_id = resolve_technology(loaded, request.category, request.name)
    except UnknownAliasError:
        return CheckStackCompatibilityResult(
            category=request.category,
            name=request.name,
            supported=False,
            reason="Technology is not supported in the requested category.",
            available_ids=available_ids,
        )
    except AmbiguousAliasError:
        return CheckStackCompatibilityResult(
            category=request.category,
            name=request.name,
            supported=False,
            reason="Technology alias is ambiguous in the requested category.",
            available_ids=available_ids,
        )
    return CheckStackCompatibilityResult(
        category=request.category,
        name=request.name,
        supported=True,
        canonical_id=canonical_id,
    )
