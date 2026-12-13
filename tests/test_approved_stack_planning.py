"""Tests for the explicit approved-stack skill boundary."""

import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.catalog import load_catalog
from harpia.skills import (
    ApprovedStackPlan,
    ApprovedStackPlanError,
    resolve_approved_stack_plan,
)

ROOT = Path(__file__).resolve().parents[1]


def test_valid_explicit_plan_resolves_only_selected_definition_skills() -> None:
    plan = ApprovedStackPlan(
        backend_language="java",
        framework="spring-boot",
        frontend_rendering_mode="server-rendered",
        primary_database="postgresql",
        auxiliary_store="redis",
    )

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == (
        "java",
        "spring-boot",
        "postgresql",
        "redis",
    )
    assert all(skill.entry.classification == "definition" for skill in resolved.skills)
    assert resolved.plan.frontend_technology is None


def test_unresolved_optional_selections_are_preserved_without_inference() -> None:
    plan = ApprovedStackPlan(backend_language="python")

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == ("python",)
    assert resolved.plan.runtime is None
    assert resolved.plan.framework is None
    assert resolved.plan.primary_database is None
    assert resolved.plan.auxiliary_store is None


def test_missing_unknown_and_mismatched_selections_fail_closed() -> None:
    with pytest.raises(ValidationError):
        ApprovedStackPlan()  # type: ignore[call-arg]

    with pytest.raises(ApprovedStackPlanError, match="Unknown backend language"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="not-a-language"), resource_root=ROOT
        )

    with pytest.raises(ApprovedStackPlanError, match="does not belong"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java", runtime="nodejs"),
            resource_root=ROOT,
        )

    with pytest.raises(ApprovedStackPlanError, match="Unknown framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java", framework="django"),
            resource_root=ROOT,
        )


def test_catalog_skill_references_and_selected_resources_are_validated(
    tmp_path: Path,
) -> None:
    catalog = load_catalog(ROOT)
    java = next(
        item for item in catalog.technologies.entities if item.id == "java"
    )
    java.skill_references.append("missing-skill")
    with pytest.raises(ApprovedStackPlanError, match="unknown skill reference"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java"),
            catalog=catalog,
            resource_root=ROOT,
        )

    shutil.copytree(ROOT / "libraries", tmp_path / "libraries")
    (tmp_path / "libraries/skills/java/SKILL.md").unlink()
    with pytest.raises(ApprovedStackPlanError, match="resource"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java"),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )


def test_sentinel_selections_fail_closed_as_unknown_entities() -> None:
    with pytest.raises(ApprovedStackPlanError, match="Unknown primary database"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                backend_language="python", primary_database="no-primary-database"
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="Unknown auxiliary store"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                backend_language="python", auxiliary_store="no-auxiliary-store"
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="Unknown framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="python", framework="no-framework"),
            resource_root=ROOT,
        )
    with pytest.raises(ValidationError):
        ApprovedStackPlan(
            backend_language="python",
            primary_database_model="relational_sql",  # type: ignore[call-arg]
        )


def test_free_form_text_and_aliases_cannot_select_skills() -> None:
    with pytest.raises(ValidationError):
        ApprovedStackPlan(backend_language="Use Java for the backend")
    with pytest.raises(ValidationError):
        ApprovedStackPlan(backend_language="java", framework="Spring Boot")
    with pytest.raises(ValidationError):
        ApprovedStackPlan(
            backend_language="java",
            description="choose the most suitable framework",  # type: ignore[call-arg]
        )

    with pytest.raises(ApprovedStackPlanError, match="Unknown framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java", framework="spring"),
            resource_root=ROOT,
        )


def test_concrete_database_resolves_by_presence_without_any_model() -> None:
    relational = resolve_approved_stack_plan(
        ApprovedStackPlan(
            backend_language="python",
            primary_database="postgresql",
        ),
        resource_root=ROOT,
    )
    assert relational.skill_ids == ("python", "postgresql")

    document = resolve_approved_stack_plan(
        ApprovedStackPlan(
            backend_language="python",
            primary_database="mongodb",
        ),
        resource_root=ROOT,
    )
    assert document.skill_ids == ("python", "mongodb")

    with pytest.raises(ApprovedStackPlanError, match="Unknown primary database"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                backend_language="python", primary_database="missing-db"
            ),
            resource_root=ROOT,
        )


def test_only_selectable_runtime_edge_is_valid_and_never_selects_a_skill() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(backend_language="javascript", runtime="nodejs"),
        resource_root=ROOT,
    )
    assert resolved.plan.runtime == "nodejs"
    assert resolved.skill_ids == ("javascript",)

    for language_id, runtime_id in (
        ("csharp", "dotnet"),
        ("python", "cpython"),
        ("php", "php-runtime"),
        ("java", "jvm"),
    ):
        with pytest.raises(ApprovedStackPlanError, match="does not belong"):
            resolve_approved_stack_plan(
                ApprovedStackPlan(backend_language=language_id, runtime=runtime_id),
                resource_root=ROOT,
            )


def test_frontend_only_plan_is_valid_and_empty_plan_is_rejected() -> None:
    with pytest.raises(ValidationError, match="backend language or frontend"):
        ApprovedStackPlan()

    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            frontend_rendering_mode="client-rendered", frontend_technology="react"
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("react",)


def test_runtime_and_framework_without_backend_have_specific_errors() -> None:
    with pytest.raises(ApprovedStackPlanError, match="requires a backend language"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                frontend_rendering_mode="client-rendered", runtime="nodejs"
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="requires a backend language"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                frontend_rendering_mode="client-rendered", framework="django"
            ),
            resource_root=ROOT,
        )


def test_rendering_mode_is_plan_context_without_validation_or_skills() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(frontend_rendering_mode="server-rendered"),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ()

    with_framework = resolve_approved_stack_plan(
        ApprovedStackPlan(
            backend_language="java",
            framework="spring-boot",
            frontend_rendering_mode="server-rendered",
        ),
        resource_root=ROOT,
    )
    assert with_framework.skill_ids == ("java", "spring-boot")

    with pytest.raises(ValidationError):
        ApprovedStackPlan(frontend_rendering_mode="ssr")  # type: ignore[arg-type]


def test_storage_only_selection_diagnostic_names_required_components() -> None:
    with pytest.raises(ValidationError, match="backend language or frontend"):
        ApprovedStackPlan(primary_database="postgresql")


def test_frontend_technology_without_rendering_mode_is_rejected() -> None:
    with pytest.raises(ValidationError, match="requires a rendering mode"):
        ApprovedStackPlan(backend_language="python", frontend_technology="react")


def test_hybrid_frontend_only_plan_is_valid() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            frontend_rendering_mode="hybrid", frontend_technology="react"
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("react",)
    assert resolved.plan.backend_language is None
