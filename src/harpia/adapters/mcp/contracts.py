"""MCP-facing contracts for project decision tools."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class DecideStackInput:
    """Validated arguments supplied by the MCP client."""

    description: str


@dataclass(frozen=True)
class CheckStackCompatibilityInput:
    """Validated arguments supplied by the MCP support lookup client."""

    category: str
    name: str


@dataclass(frozen=True)
class ImplementStackInput:
    """Explicit catalog IDs supplied for stack implementation."""

    directory: str
    technology_ids: list[str]
    component_agent_ids: list[str]


@dataclass(frozen=True)
class ListAgentsInput:
    """Optional exact project directory for materialization evidence."""

    directory: str | None = None


@dataclass(frozen=True)
class MaterializeAgentInput:
    """One registered agent and the exact project instance to update."""

    directory: str
    agent_id: str


@dataclass(frozen=True)
class SignTaskInput:
    """Validated arguments supplied by the MCP task-signing client."""

    directory: str
    task_id: str
    kind: str
    objective: str
    scope_summary: str
    module: str
    origin_task: str | None = None
    accepted_findings: list[str] | None = None
    keywords: list[str] | None = None
    source_path: str | None = None
    overwrite: bool = False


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


@dataclass(frozen=True)
class ListSkillsInput:
    """No-argument body-free canonical skill listing."""


@dataclass(frozen=True)
class BindSkillsInput:
    """Confirmed target-agent skill binding for one local project."""

    directory: str
    agent_id: str
    skill_ids: list[str]


@dataclass(frozen=True)
class ReviewFindingsInput:
    """Project directory and untrusted finding records supplied to review.

    ``participant_id`` absent means advisory analysis; present means one
    declared participant batch submission with strict mandatory fields.
    """

    directory: str
    findings: list[object]
    participant_id: str | None = None


@dataclass(frozen=True)
class ResolveReviewerModelsInput:
    """Project directory whose reviewer models are resolved live."""

    directory: str


@dataclass(frozen=True)
class ResumeFindingsInput:
    """Project directory whose stored participant reports are resumed."""

    directory: str


@dataclass(frozen=True)
class SearchPastTasksInput:
    """Instance directory, standalone question, and required keywords."""

    directory: str
    question: str
    keywords: list[str]
    limit: int = 10
    offset: int = 0


@dataclass(frozen=True)
class PromoteTaskInput:
    """Declared finalization and optional lookup supplied to promote_task."""

    directory: str
    status: str
    result_summary: str
    verification_summary: str
    replacement_task: str | None = None
    task_id: str | None = None


@dataclass(frozen=True)
class CreateWorktreeInput:
    """Explicit MCP request for creating one worktree."""

    source_directory: str
    branch_name: str
    branch_mode: Literal["new", "existing"]
    target_path: str
    preparation: Literal["none", "recreate", "copy"] = "none"
