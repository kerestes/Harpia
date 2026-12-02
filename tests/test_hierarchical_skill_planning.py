"""End-to-end tests for hierarchical skill composition."""

import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.agents import resolve_agent_plan
from harpia.skills import (
    ApprovedStackPlan,
    ContextualSkillSelection,
    InvocationSkillSelection,
    SkillCompositionError,
    VerificationSkillSelection,
)

ROOT = Path(__file__).resolve().parents[1]


def test_backend_stack_and_context_are_composed_in_hierarchy() -> None:
    resolved = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        approved_stack_plan=ApprovedStackPlan(
            backend_language="java",
            runtime="jvm",
            framework="spring-boot",
            primary_database_model="relational_sql",
            primary_database="postgresql",
        ),
        contextual_selection=ContextualSkillSelection(
            role="backend-developer", skill_ids=["api-contract-change"]
        ),
    )

    assert resolved.skill_plan.skill_ids == (
        "project-governance",
        "test-driven-development",
        "backend-development",
        "backend-architecture",
        "backend-api-contracts",
        "backend-validation-and-errors",
        "testing-strategy",
        "java",
        "spring-boot",
        "relational-data-modeling",
        "postgresql",
        "api-contract-change",
    )
    assert resolved.skills == resolved.skill_plan.skills


def test_role_only_resolution_does_not_require_stack_or_context(
    tmp_path: Path,
) -> None:
    shutil.copytree(ROOT / "libraries/agents", tmp_path / "libraries/agents")
    shutil.copytree(ROOT / "libraries/skills", tmp_path / "libraries/skills")
    resolved = resolve_agent_plan("backend-developer", resource_root=tmp_path)

    assert resolved.skill_plan.skill_ids == (
        "project-governance",
        "test-driven-development",
        "backend-development",
        "backend-architecture",
        "backend-api-contracts",
        "backend-validation-and-errors",
        "testing-strategy",
    )


def test_composition_deduplicates_resources_without_reordering() -> None:
    resolved = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        contextual_selection=ContextualSkillSelection(
            role="backend-developer",
            skill_ids=["api-contract-change"],
        ),
    )

    assert resolved.skill_plan.skill_ids[-1] == "api-contract-change"
    assert len(resolved.skill_plan.skill_ids) == len(
        set(resolved.skill_plan.skill_ids)
    )


def test_permission_plan_is_unchanged_by_composition() -> None:
    plain = resolve_agent_plan("backend-developer", resource_root=ROOT)
    composed = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        approved_stack_plan=ApprovedStackPlan(backend_language="java"),
        contextual_selection=ContextualSkillSelection(
            role="backend-developer", skill_ids=["api-contract-change"]
        ),
    )

    assert composed.permissions == plain.permissions


def test_context_role_mismatch_and_free_form_additions_fail_closed() -> None:
    with pytest.raises(SkillCompositionError, match="role"):
        resolve_agent_plan(
            "backend-developer",
            resource_root=ROOT,
            contextual_selection=ContextualSkillSelection(
                role="frontend-developer", skill_ids=["api-contract-change"]
            ),
        )

    with pytest.raises(SkillCompositionError, match="typed"):
        resolve_agent_plan(
            "backend-developer",
            resource_root=ROOT,
            approved_stack_plan={"backend_language": "java"},  # type: ignore[arg-type]
        )

    with pytest.raises(ValidationError):
        ApprovedStackPlan(backend_language="Use Java for this API")


def test_dependencies_and_conflicts_are_checked_across_all_groups(
    tmp_path: Path,
) -> None:
    import yaml

    shutil.copytree(ROOT / "libraries", tmp_path / "libraries")
    registry_path = tmp_path / "libraries/skills/registry.yml"
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    for entry in registry["skills"]:
        if entry["id"] == "backend-api-contracts":
            entry["dependencies"] = ["api-contract-change"]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )

    with pytest.raises(SkillCompositionError, match="unresolved dependency"):
        resolve_agent_plan("backend-developer", resource_root=tmp_path)

    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    for entry in registry["skills"]:
        if entry["id"] == "backend-api-contracts":
            entry["conflicts"] = ["api-contract-change"]
            entry["dependencies"] = []
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )

    with pytest.raises(SkillCompositionError, match="conflict"):
        resolve_agent_plan(
            "backend-developer",
            resource_root=tmp_path,
            contextual_selection=ContextualSkillSelection(
                role="backend-developer", skill_ids=["api-contract-change"]
            ),
        )


def test_stack_overlap_is_deduplicated_and_verification_uses_contextual_order() -> None:
    from harpia.catalog import load_catalog

    catalog = load_catalog(ROOT)
    java = next(
        item
        for item in catalog.technologies.backend_languages
        if item.id == "java"
    )
    java.skill_references.append("backend-architecture")
    resolved = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        catalog=catalog,
        approved_stack_plan=ApprovedStackPlan(backend_language="java"),
        verification_selection=VerificationSkillSelection(
            role="backend-developer", skill_ids=["verification"]
        ),
    )

    assert resolved.skill_plan.skill_ids.count("backend-architecture") == 1
    assert resolved.skill_plan.skill_ids[-1] == "verification"
    assert resolved.skill_plan.contextual_skill_ids == ()
    assert resolved.skill_plan.verification_skill_ids == ("verification",)


def test_invocation_and_verification_groups_are_typed_and_ordered() -> None:
    resolved = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        contextual_selection=ContextualSkillSelection(
            role="backend-developer", skill_ids=["api-contract-change"]
        ),
        invocation_selection=InvocationSkillSelection(
            role="backend-developer", skill_ids=["cross-family-review"]
        ),
        verification_selection=VerificationSkillSelection(
            role="backend-developer", skill_ids=["verification"]
        ),
    )

    assert resolved.skill_plan.contextual_skill_ids[-2:] == (
        "api-contract-change",
        "cross-family-review",
    )
    assert resolved.skill_plan.verification_skill_ids == ("verification",)
    assert resolved.skill_plan.skill_ids[-3:] == (
        "api-contract-change",
        "cross-family-review",
        "verification",
    )


def test_runtime_choice_in_hierarchical_plan_adds_no_runtime_skill() -> None:
    resolved = resolve_agent_plan(
        "backend-developer",
        resource_root=ROOT,
        approved_stack_plan=ApprovedStackPlan(
            backend_language="javascript", runtime="nodejs"
        ),
    )

    assert "javascript" in resolved.skill_plan.skill_ids
    assert "nodejs" not in resolved.skill_plan.skill_ids
    assert resolved.skill_plan.approved_stack_skill_ids == ("javascript",)
