"""Fail-closed repository and installed-resource skill loader."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from harpia.config.resources import resource_root

from .models import SkillEntry, SkillMetadata, SkillRegistry

REGISTRY_FILENAME = "registry.yml"


class SkillRegistryError(ValueError):
    """Raised when the explicit skill allowlist is invalid."""


class SkillResourceError(SkillRegistryError):
    """Raised when a selected skill resource is unavailable or inconsistent."""


@dataclass(frozen=True)
class ContextualSkillMetadata:
    """Validated header metadata for a contextual skill, without its body."""

    id: str
    metadata: SkillMetadata
    entry: SkillEntry


@dataclass(frozen=True)
class Skill:
    """One selected skill and its validated registry metadata."""

    metadata: SkillMetadata
    body: str
    source: Path
    entry: SkillEntry
    source_root: Path | None = None


def _skills_root(root: Path | None) -> Path:
    base = (root or resource_root()).expanduser().resolve()
    # Accept either a Harpia resource root or the skill library itself for tests
    # and callers that already resolved the library boundary.
    if base.name == "skills" and base.is_dir():
        return base
    return base / "libraries" / "skills"


def _read_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise SkillRegistryError(f"Cannot read skill registry: {path}") from exc


def _parse_registry(raw: Any, path: Path) -> SkillRegistry:
    try:
        return SkillRegistry.model_validate(raw)
    except ValidationError as exc:
        raise SkillRegistryError(f"Invalid skill registry: {path}: {exc}") from exc


def _resolved_source(skills_root: Path, entry: SkillEntry) -> Path:
    source = (skills_root / entry.source).resolve()
    try:
        source.relative_to(skills_root.resolve())
    except ValueError as exc:
        raise SkillRegistryError(
            f"Skill source escapes library root: {entry.source}"
        ) from exc
    return source


def load_skill_registry(root: Path | None = None) -> SkillRegistry:
    """Load and validate the explicit registry without scanning skill bodies."""

    skills_root = _skills_root(root)
    path = skills_root / REGISTRY_FILENAME
    registry = _parse_registry(_read_yaml(path), path)
    # The registry validates lexical source safety. Resolve symlinks only when
    # an explicitly selected resource is loaded so unselected resources are not
    # scanned or opened.
    for entry in registry.skills:
        candidate = skills_root / entry.source
        try:
            candidate.relative_to(skills_root)
        except ValueError as exc:
            raise SkillRegistryError(
                f"Skill source escapes library root: {entry.source}"
            ) from exc
    return registry


def _parse_skill(path: Path) -> tuple[SkillMetadata, str]:
    try:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines(keepends=True)
        if not lines or lines[0].strip() != "---":
            raise ValueError("missing frontmatter")
        closing = next(
            (
                index
                for index, line in enumerate(lines[1:], start=1)
                if line.strip() == "---"
            ),
            None,
        )
        if closing is None:
            raise ValueError("unterminated frontmatter")
        metadata = SkillMetadata.model_validate(
            yaml.safe_load("".join(lines[1:closing]))
        )
        body = "".join(lines[closing + 1 :]).lstrip("\n")
    except (OSError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise SkillResourceError(f"Invalid skill resource: {path}") from exc
    if not body.strip():
        raise SkillResourceError(f"Skill resource has no instructions: {path}")
    return metadata, body


def _parse_skill_metadata(path: Path) -> SkillMetadata:
    """Read and validate only the YAML frontmatter of a skill resource."""
    try:
        with path.open(encoding="utf-8") as source:
            if source.readline().strip() != "---":
                raise ValueError("missing frontmatter")
            lines: list[str] = []
            for line in source:
                if line.strip() == "---":
                    return SkillMetadata.model_validate(yaml.safe_load("".join(lines)))
                lines.append(line)
            raise ValueError("unterminated frontmatter")
    except (OSError, UnicodeError, ValueError, yaml.YAMLError, ValidationError) as exc:
        raise SkillResourceError(f"Invalid skill resource: {path}") from exc


class SkillLoader:
    """Resolve explicitly selected skill IDs from one repository/installed root."""

    def __init__(self, root: Path | None = None) -> None:
        self.skills_root = _skills_root(root)
        self.registry = load_skill_registry(root)

    def list_contextual_metadata(
        self, keywords: tuple[str, ...] | list[str] = ()
    ) -> tuple[ContextualSkillMetadata, ...]:
        """List contextual metadata, optionally matching any keyword in description."""
        normalized = tuple(keyword.casefold() for keyword in keywords)
        results: list[ContextualSkillMetadata] = []
        for entry in self.registry.skills:
            if entry.classification != "contextual":
                continue
            try:
                source = _resolved_source(self.skills_root, entry)
            except SkillRegistryError as exc:
                raise SkillResourceError(str(exc)) from exc
            if not source.is_file():
                raise SkillResourceError(f"Missing registered skill resource: {source}")
            metadata = _parse_skill_metadata(source)
            if metadata.name != entry.id:
                raise SkillResourceError(
                    f"Skill metadata does not match registry: {source}"
                )
            if not normalized or any(
                keyword in metadata.description.casefold() for keyword in normalized
            ):
                results.append(ContextualSkillMetadata(entry.id, metadata, entry))
        return tuple(results)

    def load_contextual(self, skill_id: str) -> Skill:
        try:
            entry = self.registry.by_id(skill_id)
        except KeyError as exc:
            raise SkillResourceError(f"Unknown skill ID: {skill_id}") from exc
        if entry.classification != "contextual":
            raise SkillResourceError("Skill ID is not contextual")
        return self.load(skill_id)

    def load(self, skill_id: str) -> Skill:
        try:
            entry = self.registry.by_id(skill_id)
        except KeyError as exc:
            raise SkillResourceError(f"Unknown skill ID: {skill_id}") from exc
        try:
            source = _resolved_source(self.skills_root, entry)
        except SkillRegistryError as exc:
            raise SkillResourceError(str(exc)) from exc
        if not source.is_file():
            raise SkillResourceError(f"Missing registered skill resource: {source}")
        metadata, body = _parse_skill(source)
        if metadata.name != entry.id:
            raise SkillResourceError(
                f"Skill metadata does not match registry: {source}"
            )
        return Skill(
            metadata=metadata,
            body=body,
            source=source,
            entry=entry,
            source_root=self.skills_root.resolve(),
        )

    def load_many(self, skill_ids: list[str] | tuple[str, ...]) -> tuple[Skill, ...]:
        if len(set(skill_ids)) != len(skill_ids):
            raise SkillResourceError("Skill selection contains duplicate IDs")
        return tuple(self.load(skill_id) for skill_id in skill_ids)


def load_skill(skill_id: str, root: Path | None = None) -> Skill:
    return SkillLoader(root).load(skill_id)


def load_skills(
    skill_ids: list[str] | tuple[str, ...], root: Path | None = None
) -> tuple[Skill, ...]:
    return SkillLoader(root).load_many(skill_ids)


__all__ = [
    "REGISTRY_FILENAME",
    "ContextualSkillMetadata",
    "Skill",
    "SkillEntry",
    "SkillLoader",
    "SkillRegistry",
    "SkillRegistryError",
    "SkillResourceError",
    "load_skill",
    "load_skill_registry",
    "load_skills",
]
