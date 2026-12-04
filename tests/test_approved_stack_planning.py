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
        runtime="jvm",
        framework="spring-boot",
        frontend_rendering_mode="server-rendered",
        primary_database_model="relational_sql",
        primary_database="postgresql",
        auxiliary_store="redis",
    )

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == (
        "java",
        "spring-boot",
        "jsp",
        "server-rendered",
        "relational-data-modeling",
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

    with pytest.raises(ApprovedStackPlanError, match="framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="java", framework="django"),
            resource_root=ROOT,
        )

    with pytest.raises(ApprovedStackPlanError, match="backend framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                backend_language="javascript",
                frontend_rendering_mode="server-rendered",
                frontend_technology="react",
            ),
            resource_root=ROOT,
        )

    with pytest.raises(ApprovedStackPlanError, match="data model"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language="python", primary_database="mongodb"),
            resource_root=ROOT,
        )


def test_catalog_skill_references_and_selected_resources_are_validated(
    tmp_path: Path,
) -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.backend_languages[0].skill_references.append("missing-skill")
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


def test_selection_sentinels_are_preserved_and_never_loaded_as_skills() -> None:
    plan = ApprovedStackPlan(
        backend_language="python",
        primary_database_model="no-primary-database",
        primary_database="no-primary-database",
        auxiliary_store="no-auxiliary-store",
    )

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == ("python",)
    assert resolved.plan.primary_database == "no-primary-database"
    assert resolved.plan.auxiliary_store == "no-auxiliary-store"
    assert "no-primary-database" not in resolved.skill_ids
    assert "no-auxiliary-store" not in resolved.skill_ids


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


def test_database_model_references_load_family_definition_skills() -> None:
    relational = resolve_approved_stack_plan(
        ApprovedStackPlan(
            backend_language="python",
            primary_database_model="relational_sql",
        ),
        resource_root=ROOT,
    )
    assert relational.skill_ids == ("python", "relational-data-modeling")

    document = resolve_approved_stack_plan(
        ApprovedStackPlan(
            backend_language="python",
            primary_database_model="document_oriented",
        ),
        resource_root=ROOT,
    )
    assert document.skill_ids == ("python", "document-data-modeling")


def test_runtime_selection_is_valid_metadata_but_never_selects_a_skill() -> None:
    for language_id, runtime_id, language_skill in (
        ("csharp", "dotnet", "csharp"),
        ("python", "cpython", "python"),
        ("javascript", "nodejs", "javascript"),
        ("php", "php-runtime", "php"),
    ):
        resolved = resolve_approved_stack_plan(
            ApprovedStackPlan(backend_language=language_id, runtime=runtime_id),
            resource_root=ROOT,
        )
        assert resolved.plan.runtime == runtime_id
        assert resolved.skill_ids == (language_skill,)


def test_frontend_only_plan_is_valid_and_empty_plan_is_rejected() -> None:
    with pytest.raises(ValidationError, match="backend language or frontend"):
        ApprovedStackPlan()

    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            frontend_rendering_mode="client-rendered", frontend_technology="react"
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("client-rendered", "react")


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


def test_server_rendered_requires_supported_backend_framework() -> None:
    with pytest.raises(ApprovedStackPlanError, match="requires a backend framework"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(frontend_rendering_mode="server-rendered"),
            resource_root=ROOT,
        )


def test_storage_only_selection_diagnostic_names_required_components() -> None:
    with pytest.raises(ValidationError, match="backend language or frontend"):
        ApprovedStackPlan(primary_database_model="relational_sql")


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
    assert resolved.skill_ids == ("hybrid", "react")
    assert resolved.plan.backend_language is None


def test_server_rendered_rejects_no_framework_sentinel() -> None:
    with pytest.raises(
        ApprovedStackPlanError, match="does not support server rendering"
    ):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                backend_language="python",
                framework="no-framework",
                frontend_rendering_mode="server-rendered",
            ),
            resource_root=ROOT,
        )


def test_server_rendered_requires_explicit_true_catalog_support() -> None:
    from harpia.catalog.models import ServerRendering

    plan = ApprovedStackPlan(
        backend_language="java",
        framework="spring-boot",
        frontend_rendering_mode="server-rendered",
    )
    catalog = load_catalog(ROOT)
    language = next(
        item for item in catalog.technologies.backend_languages if item.id == "java"
    )
    framework = next(item for item in language.frameworks if item.id == "spring-boot")
    framework.server_rendering = None
    with pytest.raises(
        ApprovedStackPlanError, match="does not support server rendering"
    ):
        resolve_approved_stack_plan(plan, catalog=catalog, resource_root=ROOT)

    catalog = load_catalog(ROOT)
    language = next(
        item for item in catalog.technologies.backend_languages if item.id == "java"
    )
    framework = next(item for item in language.frameworks if item.id == "spring-boot")
    framework.server_rendering = ServerRendering(supported=False)
    with pytest.raises(
        ApprovedStackPlanError, match="does not support server rendering"
    ):
        resolve_approved_stack_plan(plan, catalog=catalog, resource_root=ROOT)
