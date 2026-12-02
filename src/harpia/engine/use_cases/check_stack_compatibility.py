"""Catalog-backed, project-independent technology support lookup."""

from __future__ import annotations

from dataclasses import dataclass

from harpia.catalog.loader import (
    AmbiguousAliasError,
    UnknownAliasError,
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


def check_stack_compatibility(
    request: CheckStackCompatibilityRequest,
    *,
    catalog: Catalog | None = None,
) -> CheckStackCompatibilityResult:
    """Report support without evaluating combinations, versions, or project state."""
    try:
        canonical_id = resolve_technology(
            catalog or load_catalog(), request.category, request.name
        )
    except UnknownAliasError:
        return CheckStackCompatibilityResult(
            category=request.category,
            name=request.name,
            supported=False,
            reason="Technology is not supported in the requested category.",
        )
    except AmbiguousAliasError:
        return CheckStackCompatibilityResult(
            category=request.category,
            name=request.name,
            supported=False,
            reason="Technology alias is ambiguous in the requested category.",
        )
    return CheckStackCompatibilityResult(
        category=request.category,
        name=request.name,
        supported=True,
        canonical_id=canonical_id,
    )
