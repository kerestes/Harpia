"""Strict typed models for Harpia's declarative catalog resources."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# Category constants live here once; engine requests import/re-export the
# public facade instead of duplicating it.
EntityCategory = Literal[
    "language",
    "framework",
    "runtime",
    "frontend_technology",
    "primary_database",
    "auxiliary_store",
]
DataCategory = Literal["relational", "document"]

RelationType = Literal["implemented_under", "runs_on"]
CompatibilityCategory = Literal[
    "language",
    "framework",
    "database",
    "auxiliary_store",
    "frontend_technology",
]
# Single source for the five-value public facade.
COMPATIBILITY_CATEGORIES: tuple[CompatibilityCategory, ...] = (
    "language",
    "framework",
    "database",
    "auxiliary_store",
    "frontend_technology",
)


class CatalogModel(BaseModel):
    """Base model used by catalog resources; schema drift is an error."""

    model_config = ConfigDict(extra="forbid", strict=True)


class TechnologyEntity(CatalogModel):
    """One shallow stack entity; ``data_category`` exists only on databases."""

    id: str
    category: EntityCategory
    label: str
    aliases: list[str] = Field(default_factory=list)
    skill_references: list[str] = Field(default_factory=list)
    data_category: DataCategory | None = None

    @model_validator(mode="after")
    def validate_data_category(self) -> TechnologyEntity:
        if self.category == "primary_database":
            if self.data_category is None:
                raise ValueError(
                    "primary_database entities require data_category"
                )
        elif self.data_category is not None:
            raise ValueError(
                "data_category is only allowed on primary_database entities"
            )
        return self


class Relation(CatalogModel):
    """One directed, typed edge between two catalog entities."""

    type: RelationType
    source: str
    target: str


class QuestionChoice(CatalogModel):
    id: str
    label: str
    description: str | None = None


class Question(CatalogModel):
    id: str
    prompt: str
    response: Literal["choice", "score"] = "choice"
    options_source: str | None = None
    choices: list[QuestionChoice] | None = None

    @model_validator(mode="after")
    def validate_options_xor(self) -> Question:
        if self.options_source is not None and self.choices is not None:
            raise ValueError(
                "question must not set both options_source and choices"
            )
        if self.options_source is None and not self.choices:
            raise ValueError(
                "question requires exactly one of options_source or choices"
            )
        return self


def _exact_int_schema_version(value: object) -> object:
    # Exact-integer policy: only int 2 loads. `type(...) is int` rejects
    # 2.0, "2", and True (bool is an int subclass, so isinstance would
    # not be strict enough despite True != 2 here).
    if type(value) is not int or value != 2:
        raise ValueError("schema_version must be the integer 2")
    return value


class QuestionsCatalog(CatalogModel):
    schema_version: Literal[2]
    questions: list[Question]

    @field_validator("schema_version", mode="before")
    @classmethod
    def validate_schema_version(cls, value: object) -> object:
        return _exact_int_schema_version(value)


class TechnologyCatalog(CatalogModel):
    schema_version: Literal[2]
    entities: list[TechnologyEntity]
    relations: list[Relation]

    @field_validator("schema_version", mode="before")
    @classmethod
    def validate_schema_version(cls, value: object) -> object:
        return _exact_int_schema_version(value)


class Catalog(CatalogModel):
    """The validated pair of approved catalog resources."""

    questions: QuestionsCatalog
    technologies: TechnologyCatalog
