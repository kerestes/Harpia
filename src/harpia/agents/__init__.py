"""Typed general-agent resources and safe loading."""

from .loader import (
    Agent,
    AgentEntry,
    AgentLoader,
    AgentRegistry,
    AgentRegistryError,
    AgentResourceError,
    load_agent,
    load_agent_registry,
    load_agents,
)
from .materialization import (
    DEVELOPER_PROFILE_AGENTS,
    DeveloperProfileMaterialization,
    ReviewerMaterialization,
    load_planner_resources,
    materialize_agent_skills,
    materialize_planner,
    plan_adopter_materialization,
    plan_agent_skill_materialization,
    plan_planner_materialization,
    plan_reviewer_materialization,
    plan_stack_agent_materialization,
)
from .models import AgentMetadata, Exposure, PermissionProfileName
from .planning import ResolvedAgentPlan, resolve_agent_plan

__all__ = [
    "Agent",
    "AgentEntry",
    "AgentLoader",
    "AgentMetadata",
    "AgentRegistry",
    "AgentRegistryError",
    "AgentResourceError",
    "DEVELOPER_PROFILE_AGENTS",
    "DeveloperProfileMaterialization",
    "ReviewerMaterialization",
    "materialize_agent_skills",
    "plan_agent_skill_materialization",
    "plan_reviewer_materialization",
    "plan_stack_agent_materialization",
    "plan_adopter_materialization",
    "plan_planner_materialization",
    "materialize_planner",
    "load_planner_resources",
    "plan_developer_profile_materialization",
    "Exposure",
    "PermissionProfileName",
    "ResolvedAgentPlan",
    "load_agent",
    "load_agent_registry",
    "load_agents",
    "resolve_agent_plan",
]
