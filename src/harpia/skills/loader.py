"""Fail-closed repository and installed-resource skill loader."""

from __future__ import annotations

import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from harpia.config.resources import resource_root

from .models import (
    SkillActivation,
    SkillApplicabilitySelector,
    SkillClassification,
    SkillEntry,
    SkillMetadata,
    SkillRegistry,
)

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
class SkillPackageFile:
    """One contained file of a loaded skill package (body or reference)."""

    relative_path: str
    source: Path
    content: str


@dataclass(frozen=True)
class SkillSummary:
    """Internal all-metadata projection of one skill, without its body."""

    id: str
    name: str
    description: str
    classification: SkillClassification
    activations: tuple[SkillActivation, ...]
    compatible_roles: tuple[str, ...]
    applies_to: tuple[SkillApplicabilitySelector, ...]
    dependencies: tuple[str, ...]
    conflicts: tuple[str, ...]


@dataclass(frozen=True)
class Skill:
    """One selected skill and its validated registry metadata."""

    metadata: SkillMetadata
    body: str
    source: Path
    entry: SkillEntry
    source_root: Path | None = None
    package_files: tuple[SkillPackageFile, ...] = ()

    @property
    def package_root(self) -> Path:
        """Return the package root derived from the registered source."""

        return self.source.parent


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


def _read_package_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise SkillResourceError(f"Invalid skill package file: {path}") from exc


def _collect_reference_files(
    package_root: Path, references_dir: Path
) -> list[tuple[str, Path]]:
    """Enumerate regular files under references/ in deterministic order.

    Symlinks (files or directories) and non-regular entries are rejected;
    every collected file must resolve inside the package root.
    """

    collected: list[tuple[str, Path]] = []

    def walk(directory: Path, parts: tuple[str, ...]) -> None:
        try:
            entries = sorted(directory.iterdir(), key=lambda item: item.name)
        except OSError as exc:
            raise SkillResourceError(
                f"Cannot read skill package references: {directory}"
            ) from exc
        for entry_path in entries:
            try:
                mode = entry_path.lstat().st_mode
            except OSError as exc:
                raise SkillResourceError(
                    f"Cannot inspect skill package file: {entry_path}"
                ) from exc
            if stat.S_ISLNK(mode):
                raise SkillResourceError(
                    f"Skill package reference is an unsafe symlink and escapes "
                    f"package containment: {entry_path}"
                )
            relative_parts = (*parts, entry_path.name)
            if stat.S_ISDIR(mode):
                walk(entry_path, relative_parts)
            elif stat.S_ISREG(mode):
                resolved = entry_path.resolve()
                try:
                    resolved.relative_to(package_root)
                except ValueError as exc:
                    raise SkillResourceError(
                        f"Skill package reference escapes package root: {entry_path}"
                    ) from exc
                collected.append(("/".join(relative_parts), resolved))
            else:
                raise SkillResourceError(
                    f"Skill package reference is not a regular file: {entry_path}"
                )

    walk(references_dir, ("references",))
    collected.sort(key=lambda item: item[0])
    return collected


def _load_package_files(
    skills_root: Path, entry: SkillEntry, source: Path
) -> tuple[SkillPackageFile, ...]:
    """Load the SKILL.md body file plus any contained references/ files."""

    package_root = source.parent.resolve()
    try:
        package_root.relative_to(skills_root.resolve())
    except ValueError as exc:
        raise SkillResourceError(
            f"Skill source escapes library root: {entry.source}"
        ) from exc
    files: list[SkillPackageFile] = [
        SkillPackageFile(Path(entry.source).name, source, _read_package_text(source))
    ]
    references_dir = package_root / "references"
    try:
        references_mode = references_dir.lstat().st_mode
    except FileNotFoundError:
        return tuple(files)
    except OSError as exc:
        raise SkillResourceError(
            f"Cannot inspect skill package references: {references_dir}"
        ) from exc
    if stat.S_ISLNK(references_mode) or not stat.S_ISDIR(references_mode):
        raise SkillResourceError(
            f"Skill package references is an unsafe symlink or non-directory "
            f"and escapes package containment: {references_dir}"
        )
    for relative_path, resolved in _collect_reference_files(
        package_root, references_dir
    ):
        files.append(
            SkillPackageFile(relative_path, resolved, _read_package_text(resolved))
        )
    return tuple(files)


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

    def list_all_metadata(self) -> tuple[SkillSummary, ...]:
        """Project every registered skill's metadata, without any bodies."""

        results: list[SkillSummary] = []
        for entry in self.registry.skills:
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
            results.append(
                SkillSummary(
                    id=entry.id,
                    name=metadata.name,
                    description=metadata.description,
                    classification=entry.classification,
                    activations=tuple(entry.activations),
                    compatible_roles=tuple(entry.compatible_roles),
                    applies_to=tuple(entry.applies_to),
                    dependencies=tuple(entry.dependencies),
                    conflicts=tuple(entry.conflicts),
                )
            )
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
            package_files=_load_package_files(self.skills_root, entry, source),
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
    "SkillPackageFile",
    "SkillSummary",
    "SkillEntry",
    "SkillLoader",
    "SkillRegistry",
    "SkillRegistryError",
    "SkillResourceError",
    "load_skill",
    "load_skill_registry",
    "load_skills",
]
