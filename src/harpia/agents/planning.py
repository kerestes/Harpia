"""Resolve one explicitly selected agent and its effective permissions."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.catalog.models import Catalog
from harpia.permissions import (
    HarnessCapabilities,
    PermissionBoundary,
    PermissionPlan,
    build_effective_permission_plan,
)
from harpia.skills import (
    ApprovedStackPlan,
    BoundSkillSelection,
    ContextualSkillSelection,
    InvocationSkillSelection,
    ResolvedSkillPlan,
    Skill,
    VerificationSkillSelection,
    resolve_skill_plan,
)

from .loader import Agent, AgentLoader


@dataclass(frozen=True)
class ResolvedAgentPlan:
    agent: Agent
    permissions: PermissionPlan
    skill_plan: ResolvedSkillPlan

    @property
    def skills(self) -> tuple[Skill, ...]:
        """Expose the composed resources without duplicating the plan."""

        return self.skill_plan.skills


def bounded_materialization_scopes(
    agent_id: str,
) -> tuple[PermissionBoundary | None, PermissionBoundary | None]:
    """Project the approved bounded implementation scope for materialization.

    Additive, developer-pack, and stack materializers use this same
    projection for the user-facing implementation agent. Systemic guards
    remain owned by ``build_effective_permission_plan``.
    """
    if agent_id != "vibe-coder":
        return None, None
    return (
        PermissionBoundary(write_paths=(".",), name="vibe_coder_task"),
        PermissionBoundary(write_paths=(".",), name="vibe_coder_component"),
    )


def resolve_agent_plan(
    agent_id: str,
    *,
    resource_root: Path | None = None,
    project_policy: object | None = None,
    task_scope: PermissionBoundary | None = None,
    component_scope: PermissionBoundary | None = None,
    invocation_scope: PermissionBoundary | None = None,
    harness: HarnessCapabilities | str | None = None,
    project_root: Path | None = None,
    installed_harpia_root: Path | None = None,
    approved_stack_plan: ApprovedStackPlan | None = None,
    approved_stack_skill_ids: tuple[str, ...] | None = None,
    bound_selection: BoundSkillSelection | None = None,
    contextual_selection: ContextualSkillSelection | None = None,
    invocation_selection: InvocationSkillSelection | None = None,
    verification_selection: VerificationSkillSelection | None = None,
    catalog: Catalog | None = None,
) -> ResolvedAgentPlan:
    agent = AgentLoader(resource_root).load(agent_id)
    permissions = build_effective_permission_plan(
        agent.metadata.permission_profile,
        project_policy=project_policy,
        task_scope=task_scope,
        component_scope=component_scope,
        invocation_scope=invocation_scope,
        harness=harness,
        project_root=project_root,
        installed_harpia_root=installed_harpia_root,
    )
    skill_plan = resolve_skill_plan(
        agent.metadata.role,
        agent.skills,
        approved_stack_plan=approved_stack_plan,
        approved_stack_skill_ids=approved_stack_skill_ids,
        bound_selection=bound_selection,
        contextual_selection=contextual_selection,
        invocation_selection=invocation_selection,
        verification_selection=verification_selection,
        resource_root=resource_root,
        catalog=catalog,
    )
    return ResolvedAgentPlan(
        agent=agent, permissions=permissions, skill_plan=skill_plan
    )


__all__ = [
    "ResolvedAgentPlan",
    "bounded_materialization_scopes",
    "resolve_agent_plan",
]
