"""MCP-facing contracts for project decision tools."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DecideStackInput:
    """Validated arguments supplied by the MCP client."""

    directory: str
    description: str


@dataclass(frozen=True)
class CheckStackCompatibilityInput:
    """Validated arguments supplied by the MCP support lookup client."""

    category: str
    name: str


@dataclass(frozen=True)
class SignTaskInput:
    """Validated arguments supplied by the MCP task-signing client."""

    task_id: str
    kind: str
    objective: str
    scope_summary: str
    module: str
    origin_task: str | None = None
    accepted_findings: list[str] | None = None
    keywords: list[str] | None = None
    source_path: str | None = None


@dataclass(frozen=True)
class SelectGatesInput:
    """Available optional gate IDs and local project directory."""

    available_gate_ids: list[str]
    directory: str


@dataclass(frozen=True)
class SearchSkillsInput:
    """Optional contextual skill description keywords from the MCP client."""

    keywords: list[str] | None = None


@dataclass(frozen=True)
class LoadSkillInput:
    """Canonical contextual skill ID supplied by the MCP client."""

    skill_id: str
