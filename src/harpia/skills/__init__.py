"""Typed canonical skill resources and fail-closed loading."""

from .composition import (
    ResolvedSkillPlan,
    SkillCompositionError,
    resolve_skill_plan,
)
from .contextual import (
    BoundSkillSelection,
    ContextualSkillSelection,
    ContextualSkillSelectionError,
    InvocationSkillSelection,
    ResolvedContextualSkills,
    TaskSkillSelection,
    VerificationSkillSelection,
    resolve_bound_skills,
    resolve_contextual_skills,
    resolve_invocation_skills,
    resolve_verification_skills,
)
from .loader import (
    Skill,
    SkillLoader,
    SkillRegistryError,
    SkillResourceError,
    load_skill,
    load_skill_registry,
    load_skills,
)
from .materialization import (
    SkillMaterialization,
    SkillMaterializationError,
    materialize_skill_plan,
    plan_skill_materialization,
)
from .models import (
    ApprovedStackPlan,
    SkillActivation,
    SkillClassification,
    SkillEntry,
    SkillMetadata,
    SkillRegistry,
)
from .planning import (
    ApprovedStackPlanError,
    ResolvedApprovedStackPlan,
    resolve_approved_stack_plan,
)

__all__ = [
    "Skill",
    "ResolvedSkillPlan",
    "SkillCompositionError",
    "resolve_skill_plan",
    "ApprovedStackPlan",
    "ApprovedStackPlanError",
    "ContextualSkillSelection",
    "BoundSkillSelection",
    "InvocationSkillSelection",
    "TaskSkillSelection",
    "VerificationSkillSelection",
    "ContextualSkillSelectionError",
    "ResolvedContextualSkills",
    "resolve_contextual_skills",
    "resolve_bound_skills",
    "resolve_invocation_skills",
    "resolve_verification_skills",
    "ResolvedApprovedStackPlan",
    "resolve_approved_stack_plan",
    "SkillActivation",
    "SkillClassification",
    "SkillEntry",
    "SkillLoader",
    "SkillMaterialization",
    "SkillMaterializationError",
    "SkillMetadata",
    "SkillRegistry",
    "SkillRegistryError",
    "SkillResourceError",
    "load_skill",
    "load_skill_registry",
    "load_skills",
    "materialize_skill_plan",
    "plan_skill_materialization",
]
