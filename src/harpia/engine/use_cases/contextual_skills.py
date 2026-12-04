"""Explicit discovery and loading of contextual skills."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.engine.requests import LoadSkillRequest, SearchSkillsRequest
from harpia.skills.loader import SkillLoader


@dataclass(frozen=True)
class SkillSearchItem:
    id: str
    name: str
    description: str


@dataclass(frozen=True)
class SearchSkillsResult:
    skills: tuple[SkillSearchItem, ...]


@dataclass(frozen=True)
class LoadSkillResult:
    id: str
    name: str
    description: str
    classification: str
    activations: tuple[str, ...]
    body: str


def search_skills(
    request: SearchSkillsRequest, *, root: Path | None = None
) -> SearchSkillsResult:
    """Search contextual skill descriptions without loading skill bodies."""
    if any(not isinstance(keyword, str) for keyword in request.keywords):
        raise ValueError("keywords must be strings")
    metadata = SkillLoader(root).list_contextual_metadata(request.keywords)
    return SearchSkillsResult(
        tuple(
            SkillSearchItem(
                id=item.id,
                name=item.metadata.name,
                description=item.metadata.description,
            )
            for item in metadata
        )
    )


def load_skill(
    request: LoadSkillRequest, *, root: Path | None = None
) -> LoadSkillResult:
    """Load a selected contextual skill, rejecting other registry classes."""
    if not isinstance(request.skill_id, str) or not request.skill_id.strip():
        raise ValueError("skill_id must not be blank")
    skill = SkillLoader(root).load_contextual(request.skill_id)
    return LoadSkillResult(
        id=skill.entry.id,
        name=skill.metadata.name,
        description=skill.metadata.description,
        classification=skill.entry.classification,
        activations=tuple(skill.entry.activations),
        body=skill.body,
    )
