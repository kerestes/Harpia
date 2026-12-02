"""Strict typed models for Harpia's declarative catalog resources."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SelectionKind = Literal["technology", "selection_sentinel"]


class CatalogModel(BaseModel):
    """Base model used by catalog resources; schema drift is an error."""

    model_config = ConfigDict(extra="forbid", strict=True)


class SkillReferences(CatalogModel):
    skill_references: list[str] = Field(default_factory=list)


class ServerRendering(CatalogModel):
    supported: bool
    renderer_references: list[str] = Field(default_factory=list)


class Framework(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    server_rendering: ServerRendering | None = None


class Runtime(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)


class BackendLanguage(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    runtime: Runtime
    frameworks: list[Framework]


class RenderingMode(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    technology_ids: list[str]


class FrontendTechnology(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)


class Frontend(CatalogModel):
    rendering_modes: list[RenderingMode]
    technologies: list[FrontendTechnology]


class DataModel(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    concrete_databases: list[str]
    auto_select: bool = False
    selection_kind: SelectionKind = "technology"


class PrimaryDatabase(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    role: Literal["primary"]
    category: str
    supported_roles: list[str] = Field(default_factory=list)


class AuxiliaryStore(SkillReferences):
    id: str
    label: str
    aliases: list[str] = Field(default_factory=list)
    role: Literal["auxiliary"]
    supported_roles: list[str]
    selection_kind: SelectionKind = "technology"


class Databases(CatalogModel):
    data_models: list[DataModel]
    primary: list[PrimaryDatabase]
    auxiliary: list[AuxiliaryStore]


class QuestionChoice(CatalogModel):
    id: str
    label: str
    description: str


class Question(CatalogModel):
    id: str
    order: int
    category: Literal["project_fact", "technology_affinity"]
    prompt: str
    response: Literal["choice", "score"] = "choice"
    selection: Literal["single", "multiple"] = "single"
    options_source: str | None = None
    choices: list[QuestionChoice] | None = None


class QuestionsCatalog(CatalogModel):
    schema_version: Literal[1]
    questions: list[Question]


class TechnologyCatalog(CatalogModel):
    schema_version: Literal[1]
    backend_languages: list[BackendLanguage]
    frontend: Frontend
    databases: Databases


class Catalog(CatalogModel):
    """The validated pair of approved catalog resources."""

    questions: QuestionsCatalog
    technologies: TechnologyCatalog
