"""Strict metadata models for canonical general-agent resources."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AgentId = str
Exposure = Literal["user-facing", "delegated", "reviewer", "gate"]
PermissionProfileName = Literal[
    "architect",
    "feasibility_tester",
    "implementation",
    "design",
    "read_only_review",
    "context_review",
    "adopter",
    "express_implementation",
]

# User-facing primary agents. The feasibility profile is shared by the
# single-hypothesis tester and the two bounded explorers; vibe-coder has its
# separate express implementation profile.
USER_FACING_AGENT_IDS = frozenset(
    {
        "architect",
        "feasibility-tester",
        "solution-explorer",
        "screen-explorer",
        "vibe-coder",
    }
)

_IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


class AgentMetadata(BaseModel):
    """Frontmatter contract shared by an agent file and the registry."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1, max_length=64)
    description: str = Field(min_length=1, max_length=300)
    exposure: Exposure
    role: str = Field(min_length=1, max_length=64)
    permission_profile: PermissionProfileName
    skills: list[str]

    @field_validator("id", "role")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        value = value.strip()
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("agent identifiers must be lowercase kebab-case")
        return value

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("agent description must not be blank")
        return value

    @field_validator("skills")
    @classmethod
    def validate_skills(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("duplicate skill bindings are not allowed")
        if any(not _IDENTIFIER.fullmatch(item) for item in value):
            raise ValueError("agent skill bindings must be lowercase kebab-case IDs")
        return value


class AgentEntry(BaseModel):
    """A registry entry including its root-contained source path."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1, max_length=64)
    source: str = Field(min_length=1, max_length=256)
    exposure: Exposure
    role: str = Field(min_length=1, max_length=64)
    permission_profile: PermissionProfileName
    skills: list[str]

    @field_validator("id", "role")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        value = value.strip()
        if not _IDENTIFIER.fullmatch(value):
            raise ValueError("agent identifiers must be lowercase kebab-case")
        return value

    @field_validator("source")
    @classmethod
    def validate_source(cls, value: str) -> str:
        value = value.strip()
        path = value.replace("\\", "/")
        if (
            not path.endswith(".md")
            or path.startswith("/")
            or path.startswith("~")
            or (len(path) >= 2 and path[1] == ":")
            or any(part in {"", ".", ".."} for part in path.split("/"))
        ):
            raise ValueError("agent source must be a safe relative Markdown path")
        return path

    @field_validator("skills")
    @classmethod
    def validate_skills(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("duplicate skill bindings are not allowed")
        if any(not _IDENTIFIER.fullmatch(item) for item in value):
            raise ValueError("agent skill bindings must be lowercase kebab-case IDs")
        return value

    @model_validator(mode="after")
    def validate_role_exposure(self) -> AgentEntry:
        if self.exposure == "user-facing" and self.id not in USER_FACING_AGENT_IDS:
            raise ValueError(
                "only architect, feasibility-tester, solution-explorer, "
                "screen-explorer, and vibe-coder are user-facing"
            )
        if self.id in USER_FACING_AGENT_IDS and self.exposure != "user-facing":
            raise ValueError(f"{self.id} must be user-facing")
        return self
