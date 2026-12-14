"""Project-independent body-free canonical skill discovery."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.engine.requests import ListSkillsRequest
from harpia.skills.loader import SkillLoader, SkillSummary


@dataclass(frozen=True)
class SkillListItem:
    id: str
    name: str
    description: str
    classification: str
    activations: tuple[str, ...]
    compatible_roles: tuple[str, ...]
    applicability: tuple[dict[str, str], ...]
    dependencies: tuple[str, ...]
    conflicts: tuple[str, ...]


@dataclass(frozen=True)
class ListSkillsResult:
    skills: tuple[SkillListItem, ...]


def _applicability(summary: SkillSummary) -> tuple[dict[str, str], ...]:
    return tuple(
        {
            key: value
            for key, value in (
                ("entity", selector.entity),
                ("category", selector.category),
                ("data_category", selector.data_category),
            )
            if value is not None
        }
        for selector in summary.applies_to
    )


def list_skills(
    request: ListSkillsRequest, *, root: Path | None = None
) -> ListSkillsResult:
    """Return all registered skill metadata without loading any bodies."""
    if not isinstance(request, ListSkillsRequest):
        raise ValueError("list_skills requires a typed request")
    return ListSkillsResult(
        tuple(
            SkillListItem(
                id=summary.id,
                name=summary.name,
                description=summary.description,
                classification=summary.classification,
                activations=summary.activations,
                compatible_roles=summary.compatible_roles,
                applicability=_applicability(summary),
                dependencies=summary.dependencies,
                conflicts=summary.conflicts,
            )
            for summary in SkillLoader(root).list_all_metadata()
        )
    )


__all__ = ["ListSkillsResult", "SkillListItem", "list_skills"]
