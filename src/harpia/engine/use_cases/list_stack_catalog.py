"""Read-only discovery of the supported stack compatibility catalog."""

from __future__ import annotations

from dataclasses import dataclass

from harpia.catalog.loader import list_technology_entries, load_catalog
from harpia.catalog.models import Catalog
from harpia.engine.requests import COMPATIBILITY_CATEGORIES, ListStackCatalogRequest


@dataclass(frozen=True)
class CatalogEntry:
    id: str
    label: str


@dataclass(frozen=True)
class ListStackCatalogResult:
    categories: dict[str, tuple[CatalogEntry, ...]]


def list_stack_catalog(
    request: ListStackCatalogRequest | None = None,
    *,
    catalog: Catalog | None = None,
) -> ListStackCatalogResult:
    """List canonical IDs and labels without exposing catalog internals."""
    del request
    loaded = catalog or load_catalog()
    return ListStackCatalogResult(
        categories={
            category: tuple(
                CatalogEntry(id=entry_id, label=label)
                for entry_id, label in list_technology_entries(loaded, category)  # type: ignore[arg-type]
            )
            for category in COMPATIBILITY_CATEGORIES
        }
    )
