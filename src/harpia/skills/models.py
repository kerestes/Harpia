"""Strict typed models for canonical skill resources and registry entries."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SkillClassification = Literal["identity", "definition", "contextual"]
SkillActivation = Literal[
    "role", "approved-plan", "task", "invocation", "verification"
]
RenderingMode = Literal["server-rendered", "client-rendered", "hybrid"]
RENDERING_MODES: tuple[RenderingMode, ...] = (
    "server-rendered",
    "client-rendered",
    "hybrid",
)

_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_CATALOG_IDENTIFIER = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*\Z")


class SkillMetadata(BaseModel):
    """The strict frontmatter contract for one portable skill resource."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    name: str = Field(min_length=1, max_length=64)
    description: str = Field(min_length=1, max_length=300)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("skill names must be lowercase kebab-case")
        return value

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("skill description must not be blank")
        return value


class SkillEntry(BaseModel):
    """A versioned registry entry for one explicitly selectable skill."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    id: str = Field(min_length=1, max_length=64)
    source: str = Field(min_length=1, max_length=256)
    classification: SkillClassification
    activations: list[SkillActivation] = Field(min_length=1)
    compatible_roles: list[str] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str) -> str:
        value = value.strip()
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("skill IDs must be lowercase kebab-case")
        return value

    @field_validator("source")
    @classmethod
    def validate_source(cls, value: str) -> str:
        value = value.strip().replace("\\", "/")
        parts = value.split("/")
        if (
            not value.endswith("/SKILL.md")
            or value.startswith("/")
            or value.startswith("~")
            or (len(value) >= 2 and value[1] == ":")
            or any(part in {"", ".", ".."} for part in parts)
        ):
            raise ValueError("skill source must be a safe relative SKILL.md path")
        return value

    @field_validator("compatible_roles")
    @classmethod
    def validate_compatible_roles(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("compatible roles must not contain duplicates")
        if any(not _IDENTIFIER.fullmatch(item) for item in value):
            raise ValueError("compatible roles must be lowercase kebab-case IDs")
        return value

    @field_validator("references", "dependencies", "conflicts")
    @classmethod
    def validate_references(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("skill references must not contain duplicates")
        for item in value:
            if not isinstance(item, str) or not _IDENTIFIER.fullmatch(item):
                raise ValueError("skill references must be lowercase kebab-case IDs")
        return value

    @field_validator("activations")
    @classmethod
    def validate_activations(
        cls, value: list[SkillActivation]
    ) -> list[SkillActivation]:
        if len(value) != len(set(value)):
            raise ValueError("skill activations must not contain duplicates")
        return value

    @model_validator(mode="after")
    def validate_relationships(self) -> SkillEntry:
        if self.id in {
            *self.references,
            *self.dependencies,
            *self.conflicts,
        }:
            raise ValueError("a skill cannot reference itself")
        if set(self.dependencies) & set(self.conflicts):
            raise ValueError("a skill cannot both depend on and conflict with a skill")
        return self


class SkillRegistry(BaseModel):
    """Strict schema-versioned allowlist for canonical skill resources."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal[1]
    skills: list[SkillEntry]

    @model_validator(mode="after")
    def validate_registry(self) -> SkillRegistry:
        ids = [entry.id for entry in self.skills]
        if len(ids) != len(set(ids)):
            raise ValueError("skill registry contains duplicate IDs")
        sources = [entry.source for entry in self.skills]
        if len(sources) != len(set(sources)):
            raise ValueError("skill registry contains duplicate sources")
        known = set(ids)
        for entry in self.skills:
            for relation in (
                *entry.references,
                *entry.dependencies,
                *entry.conflicts,
            ):
                if relation not in known:
                    raise ValueError(f"unknown skill reference: {relation}")
        return self

    def by_id(self, skill_id: str) -> SkillEntry:
        for entry in self.skills:
            if entry.id == skill_id:
                return entry
        raise KeyError(skill_id)


class ApprovedStackPlan(BaseModel):
    """An explicit, possibly partial selection from the technology catalog.

    Values are canonical catalog IDs.  Descriptions, aliases, and candidate
    lists are deliberately not accepted at this boundary.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    backend_language: str | None = Field(default=None, min_length=1, max_length=64)
    runtime: str | None = Field(default=None, max_length=64)
    framework: str | None = Field(default=None, max_length=64)
    frontend_rendering_mode: RenderingMode | None = None
    frontend_technology: str | None = Field(default=None, max_length=64)
    primary_database: str | None = Field(default=None, max_length=64)
    auxiliary_store: str | None = Field(default=None, max_length=64)

    @field_validator(
        "backend_language",
        "runtime",
        "framework",
        "frontend_technology",
        "primary_database",
        "auxiliary_store",
    )
    @classmethod
    def validate_catalog_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not _CATALOG_IDENTIFIER.fullmatch(value):
            raise ValueError("approved plan selections must be canonical catalog IDs")
        return value

    @model_validator(mode="after")
    def validate_components(self) -> ApprovedStackPlan:
        if (
            self.backend_language is None
            and self.frontend_rendering_mode is None
            and self.frontend_technology is None
        ):
            raise ValueError(
                "a valid stack requires a backend language or frontend selection"
            )
        if (
            self.frontend_technology is not None
            and self.frontend_rendering_mode is None
        ):
            raise ValueError("frontend technology requires a rendering mode")
        return self
