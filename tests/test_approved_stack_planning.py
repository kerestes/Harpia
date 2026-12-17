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
from harpia.skills.planning import StackDependencyError

ROOT = Path(__file__).resolve().parents[1]


def test_valid_explicit_plan_resolves_only_selected_definition_skills() -> None:
    plan = ApprovedStackPlan(
        technology_ids=("java", "spring-boot", "postgresql", "redis"),
    )

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == (
        "java",
        "spring-boot",
        "relational-data-modeling",
        "postgresql",
        "redis",
    )
    assert all(skill.entry.classification == "definition" for skill in resolved.skills)
    assert "react" not in resolved.plan.technology_ids


def test_unresolved_optional_selections_are_preserved_without_inference() -> None:
    plan = ApprovedStackPlan(technology_ids=("python",))

    resolved = resolve_approved_stack_plan(plan, resource_root=ROOT)

    assert resolved.skill_ids == ("python",)
    assert resolved.plan.technology_ids == ("python",)


def test_missing_unknown_and_mismatched_selections_fail_closed() -> None:
    with pytest.raises(ValidationError):
        ApprovedStackPlan()  # type: ignore[call-arg]

    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("not-a-language",)), resource_root=ROOT
        )

    with pytest.raises(ApprovedStackPlanError, match="requires"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("java", "nodejs")),
            resource_root=ROOT,
        )

    with pytest.raises(ApprovedStackPlanError, match="requires"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("java", "django")),
            resource_root=ROOT,
        )


def test_unknown_applies_to_selectors_fail_closed_against_the_catalog(
    tmp_path: Path,
) -> None:
    import yaml

    shutil.copytree(ROOT / "libraries/skills", tmp_path / "libraries/skills")
    registry_path = tmp_path / "libraries/skills/registry.yml"
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    entries = {entry["id"]: entry for entry in registry["skills"]}

    entries["python"]["applies_to"] = [{"entity": "missing-entity"}]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )
    with pytest.raises(ApprovedStackPlanError, match="unknown entity"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("python",)),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )

    entries["python"]["applies_to"] = [{"category": "missing-category"}]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )
    with pytest.raises(ApprovedStackPlanError, match="unknown category"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("python",)),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )

    entries["python"]["applies_to"] = [{"entity": "python"}]
    entries["relational-data-modeling"]["applies_to"] = [
        {"category": "storage", "data_category": "missing-tag"}
    ]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )
    with pytest.raises(ApprovedStackPlanError, match="unknown data_category"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("python", "postgresql")),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )

    entries["relational-data-modeling"]["applies_to"] = [
        {"category": "storage", "data_category": "relational"}
    ]
    entries["python"]["applies_to"] = [{"entity": "nodejs"}]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )
    with pytest.raises(ApprovedStackPlanError, match="runtime"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("javascript", "nodejs")),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )

    entries["python"]["applies_to"] = [{"category": "runtime"}]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )
    with pytest.raises(ApprovedStackPlanError, match="runtime"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("javascript", "nodejs")),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )


def test_selected_resources_are_validated_and_missing_resources_fail_closed(
    tmp_path: Path,
) -> None:
    shutil.copytree(ROOT / "libraries", tmp_path / "libraries")
    (tmp_path / "libraries/skills/java/SKILL.md").unlink()
    with pytest.raises(ApprovedStackPlanError, match="resource"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("java",)),
            catalog=load_catalog(ROOT),
            resource_root=tmp_path,
        )


def test_sentinel_selections_fail_closed_as_unknown_entities() -> None:
    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("python", "no-primary-database")
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("python", "no-auxiliary-store")
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("python", "no-framework")),
            resource_root=ROOT,
        )
    with pytest.raises(ValidationError):
        ApprovedStackPlan(
            technology_ids=("python",),
            primary_database_model="relational_sql",  # type: ignore[call-arg]
        )


def test_free_form_text_and_aliases_cannot_select_skills() -> None:
    with pytest.raises(ValidationError):
        ApprovedStackPlan(technology_ids=("Use Java for the backend",))
    with pytest.raises(ValidationError):
        ApprovedStackPlan(technology_ids=("java", "Spring Boot"))
    with pytest.raises(ValidationError):
        ApprovedStackPlan(
            technology_ids=("java",),
            description="choose the most suitable framework",  # type: ignore[call-arg]
        )

    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("java", "spring")),
            resource_root=ROOT,
        )


def test_concrete_database_resolves_by_presence_without_any_model() -> None:
    relational = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("python", "postgresql"),
        ),
        resource_root=ROOT,
    )
    assert relational.skill_ids == (
        "python",
        "relational-data-modeling",
        "postgresql",
    )

    document = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("python", "mongodb"),
        ),
        resource_root=ROOT,
    )
    assert document.skill_ids == (
        "python",
        "document-data-modeling",
        "mongodb",
    )

    with pytest.raises(ApprovedStackPlanError, match="Unknown"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("python", "missing-db")
            ),
            resource_root=ROOT,
        )


def test_only_selectable_runtime_edge_is_valid_and_never_selects_a_skill() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("javascript", "nodejs")),
        resource_root=ROOT,
    )
    assert "nodejs" in resolved.plan.technology_ids
    assert resolved.skill_ids == ("javascript",)

    for language_id, runtime_id in (
        ("csharp", "dotnet"),
        ("python", "cpython"),
        ("php", "php-runtime"),
        ("java", "jvm"),
    ):
        with pytest.raises(ApprovedStackPlanError, match="Unknown"):
            resolve_approved_stack_plan(
                ApprovedStackPlan(technology_ids=(language_id, runtime_id)),
                resource_root=ROOT,
            )


def test_frontend_only_plan_is_valid_and_empty_plan_is_rejected() -> None:
    with pytest.raises(ValidationError):
        ApprovedStackPlan()

    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("react",)
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("react",)


def test_runtime_and_framework_without_backend_have_specific_errors() -> None:
    with pytest.raises(ApprovedStackPlanError, match="requires"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("nodejs",)
            ),
            resource_root=ROOT,
        )
    with pytest.raises(ApprovedStackPlanError, match="requires"):
        resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("django",)
            ),
            resource_root=ROOT,
        )


def test_rendering_mode_is_not_plan_context_or_selected_skill() -> None:
    with_framework = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("java", "spring-boot"),
        ),
        resource_root=ROOT,
    )
    assert with_framework.skill_ids == ("java", "spring-boot")

    with pytest.raises(ValidationError):
        ApprovedStackPlan(technology_ids=("java",), frontend_rendering_mode="ssr")  # type: ignore[call-arg]


def test_storage_only_selection_is_valid() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("postgresql",)), resource_root=ROOT
    )
    assert resolved.skill_ids == ("relational-data-modeling", "postgresql")


def test_frontend_technology_without_rendering_mode_is_accepted() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", "react")), resource_root=ROOT
    )
    assert resolved.skill_ids == ("python", "react")


def test_hybrid_frontend_only_plan_is_valid() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("react",)
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("react",)
    assert resolved.plan.technology_ids == ("react",)


def test_parity_matrix_across_plan_shapes() -> None:
    # Pure language: no framework, no database, no data-modeling skill.
    assert resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python",)), resource_root=ROOT
    ).skill_ids == ("python",)

    # Language + framework.
    assert resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", "django")),
        resource_root=ROOT,
    ).skill_ids == ("python", "django")

    # Language + frontend: frontend technology only, rendering mode adds none.
    assert resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("javascript", "react"),
        ),
        resource_root=ROOT,
    ).skill_ids == ("javascript", "react")

    # Relational primaries enter the relational data-modeling skill before
    # the concrete database skill (category anchor before entity anchor).
    for database_id in ("postgresql", "sqlite", "mysql"):
        assert resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("python", database_id)
            ),
            resource_root=ROOT,
        ).skill_ids == ("python", "relational-data-modeling", database_id)

    # Document primary enters only the document data-modeling skill.
    assert resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", "mongodb")),
        resource_root=ROOT,
    ).skill_ids == ("python", "document-data-modeling", "mongodb")

    # No primary database: no data-modeling skill at all.
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("csharp", "aspnet-core-mvc")),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("csharp", "aspnet-core-mvc")
    assert "relational-data-modeling" not in resolved.skill_ids
    assert "document-data-modeling" not in resolved.skill_ids

    # Auxiliary-only storage (Redis): redis skill loads, no data-modeling.
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", "redis")),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == ("python", "redis")
    assert "relational-data-modeling" not in resolved.skill_ids
    assert "document-data-modeling" not in resolved.skill_ids

    # Runtime nodejs selects no skill.
    assert resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("javascript", "nodejs")),
        resource_root=ROOT,
    ).skill_ids == ("javascript",)


def test_each_rendering_mode_selects_no_skill_by_itself() -> None:
    for mode in ("server-rendered", "client-rendered", "hybrid"):
        with pytest.raises(ApprovedStackPlanError, match="Unknown"):
            resolve_approved_stack_plan(
                ApprovedStackPlan(technology_ids=(mode,)), resource_root=ROOT
            )

        with_stack = resolve_approved_stack_plan(
            ApprovedStackPlan(
                technology_ids=("java", "spring-boot"),
            ),
            resource_root=ROOT,
        )
        assert with_stack.skill_ids == ("java", "spring-boot")
        for usage_mode_skill in (
            "server-rendered",
            "client-rendered",
            "hybrid",
            "jsp",
            "razor",
            "django-templates",
            "twig",
            "blade",
        ):
            assert usage_mode_skill not in with_stack.skill_ids


def test_untagged_primary_database_category_selector_matches_any_primary(
    tmp_path: Path,
) -> None:
    import yaml

    shutil.copytree(ROOT / "libraries/skills", tmp_path / "libraries/skills")
    registry_path = tmp_path / "libraries/skills/registry.yml"
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    for entry in registry["skills"]:
        if entry["id"] == "relational-data-modeling":
            entry["applies_to"] = [{"category": "storage"}]
    registry_path.write_text(
        yaml.safe_dump(registry, sort_keys=False), encoding="utf-8"
    )

    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", "mongodb")),
        catalog=load_catalog(ROOT),
        resource_root=tmp_path,
    )

    # Category-anchor matches follow registry order (document-data-modeling
    # is registered before relational-data-modeling).
    assert resolved.skill_ids == (
        "python",
        "document-data-modeling",
        "relational-data-modeling",
        "mongodb",
    )


def test_kotlin_ktor_typescript_angular_plan_matrix() -> None:
    def resolved_ids(*technology_ids: str) -> tuple[str, ...]:
        return resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=technology_ids), resource_root=ROOT
        ).skill_ids

    # Pure Kotlin validates by framework absence.
    assert resolved_ids("kotlin") == ("kotlin",)
    assert resolved_ids("kotlin", "ktor") == ("kotlin", "ktor")
    assert resolved_ids("kotlin", "spring-boot") == ("kotlin", "spring-boot")
    # Java + Spring Boot is unchanged.
    assert resolved_ids("java", "spring-boot") == ("java", "spring-boot")
    assert resolved_ids("typescript", "express") == ("typescript", "express")
    # JavaScript + Express is unchanged.
    assert resolved_ids("javascript", "express") == ("javascript", "express")
    # Angular alone, and TypeScript + Angular in plan order.
    assert resolved_ids("angular") == ("angular",)
    assert resolved_ids("typescript", "angular") == ("typescript", "angular")
    assert resolved_ids("angular", "typescript") == ("angular", "typescript")


def test_kotlin_angular_mismatched_plans_rejected_with_alternatives() -> None:
    with pytest.raises(StackDependencyError) as java_ktor:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("java", "ktor")), resource_root=ROOT
        )
    assert java_ktor.value.alternatives == ("kotlin",)
    assert "available alternatives: kotlin" in str(java_ktor.value)

    with pytest.raises(StackDependencyError) as typescript_django:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("typescript", "django")),
            resource_root=ROOT,
        )
    assert typescript_django.value.alternatives == ("python",)
    assert "available alternatives: python" in str(typescript_django.value)

    with pytest.raises(StackDependencyError) as spring_boot_alone:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("spring-boot",)), resource_root=ROOT
        )
    assert spring_boot_alone.value.alternatives == ("java", "kotlin")
    assert "available alternatives: java, kotlin" in str(spring_boot_alone.value)

    with pytest.raises(StackDependencyError) as ktor_alone:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("ktor",)), resource_root=ROOT
        )
    assert ktor_alone.value.alternatives == ("kotlin",)


def test_go_fastapi_vue_plan_matrix() -> None:
    def resolved_ids(*technology_ids: str) -> tuple[str, ...]:
        return resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=technology_ids), resource_root=ROOT
        ).skill_ids

    # Pure Go validates by framework absence.
    assert resolved_ids("go") == ("go",)
    assert resolved_ids("python", "fastapi") == ("python", "fastapi")
    # Python + Django is unchanged.
    assert resolved_ids("python", "django") == ("python", "django")
    # JavaScript + Express is unchanged.
    assert resolved_ids("javascript", "express") == ("javascript", "express")
    assert resolved_ids("typescript", "vue") == ("typescript", "vue")
    assert resolved_ids("javascript", "vue") == ("javascript", "vue")
    # The contextual vue-ssr skill never appears in approved-plan resolution.
    assert "vue-ssr" not in resolved_ids("typescript", "vue")
    assert "vue-ssr" not in resolved_ids("javascript", "vue")
    assert "vue-ssr" not in resolved_ids("go")


def test_go_fastapi_mismatched_plans_rejected_with_alternatives() -> None:
    with pytest.raises(StackDependencyError) as go_django:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("go", "django")), resource_root=ROOT
        )
    assert go_django.value.alternatives == ("python",)
    assert "available alternatives: python" in str(go_django.value)

    with pytest.raises(StackDependencyError) as fastapi_alone:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("fastapi",)), resource_root=ROOT
        )
    assert fastapi_alone.value.alternatives == ("python",)
    assert "available alternatives: python" in str(fastapi_alone.value)


def test_rust_axum_plan_matrix() -> None:
    def resolved_ids(*technology_ids: str) -> tuple[str, ...]:
        return resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=technology_ids), resource_root=ROOT
        ).skill_ids

    # Pure Rust validates by framework absence.
    assert resolved_ids("rust") == ("rust",)
    assert resolved_ids("rust", "axum") == ("rust", "axum")


def test_rust_axum_mismatched_plans_rejected_with_alternatives() -> None:
    with pytest.raises(StackDependencyError) as axum_alone:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("axum",)), resource_root=ROOT
        )
    assert axum_alone.value.alternatives == ("rust",)
    assert "available alternatives: rust" in str(axum_alone.value)

    with pytest.raises(StackDependencyError) as rust_django:
        resolve_approved_stack_plan(
            ApprovedStackPlan(technology_ids=("rust", "django")), resource_root=ROOT
        )
    assert rust_django.value.alternatives == ("python",)
    assert "available alternatives: python" in str(rust_django.value)
