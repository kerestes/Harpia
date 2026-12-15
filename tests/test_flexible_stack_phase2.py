"""Focused flexible stack planning and pre-write dependency checks."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from harpia.catalog.loader import load_catalog
from harpia.catalog.models import Relation, TechnologyEntity
from harpia.skills import (
    ApprovedStackPlan,
    ApprovedStackPlanError,
    resolve_approved_stack_plan,
)

ROOT = Path(__file__).parents[1]


def plan(*ids: str) -> ApprovedStackPlan:
    return ApprovedStackPlan(technology_ids=ids)


def test_flexible_selections_and_storage_order() -> None:
    assert resolve_approved_stack_plan(plan("redis"), resource_root=ROOT).skill_ids == (
        "redis",
    )
    assert resolve_approved_stack_plan(plan("react"), resource_root=ROOT).skill_ids == (
        "react",
    )
    resolved = resolve_approved_stack_plan(
        plan("postgresql", "mongodb", "sqlite", "redis", "postgresql"),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == (
        "relational-data-modeling",
        "postgresql",
        "document-data-modeling",
        "mongodb",
        "sqlite",
        "redis",
    )


def test_framework_requires_selected_declared_language_and_exposes_alternatives() -> (
    None
):
    catalog = load_catalog(ROOT)
    catalog.technologies.entities.append(
        TechnologyEntity(id="example-language", category="language", label="Example")
    )
    catalog.technologies.relations.append(
        Relation(
            type="implemented_under", source="spring-boot", target="example-language"
        )
    )
    for selected in (("spring-boot",), ("spring-boot", "python")):
        with pytest.raises(ApprovedStackPlanError) as error:
            resolve_approved_stack_plan(
                plan(*selected), catalog=catalog, resource_root=ROOT
            )
        assert "spring-boot" in str(error.value)
        assert "java" in str(error.value) and "example-language" in str(error.value)
    assert (
        "spring-boot"
        in resolve_approved_stack_plan(
            plan("spring-boot", "example-language"), catalog=catalog, resource_root=ROOT
        ).skill_ids
    )
    assert (
        "spring-boot"
        in resolve_approved_stack_plan(
            plan("java", "spring-boot"), catalog=catalog, resource_root=ROOT
        ).skill_ids
    )


def test_unknown_and_noncanonical_ids_fail_closed() -> None:
    with pytest.raises(ApprovedStackPlanError, match="unknown"):
        resolve_approved_stack_plan(plan("unknown"), resource_root=ROOT)
    with pytest.raises(ValidationError):
        plan("Spring Boot")


def test_multiple_languages_frameworks_and_runtime_relationship() -> None:
    resolved = resolve_approved_stack_plan(
        plan("python", "java", "django", "spring-boot", "javascript", "nodejs"),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == (
        "python",
        "java",
        "django",
        "spring-boot",
        "javascript",
    )
    with pytest.raises(ApprovedStackPlanError, match="javascript"):
        resolve_approved_stack_plan(plan("nodejs", "python"), resource_root=ROOT)


@pytest.mark.parametrize("ids", [("spring-boot",), ("spring-boot", "python")])
def test_unsatisfied_dependency_does_not_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ids: tuple[str, ...]
) -> None:
    import harpia.engine.use_cases.implement_stack as module
    from harpia.engine.requests import ImplementStackRequest

    marker = tmp_path / ".harpia" / "project.yml"
    marker.parent.mkdir()
    marker.write_text(
        "schema_version: 2\nidentity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project: {name: Example}\nstack: {id: null, catalog_version: null}\n"
        "harnesses: [OpenCode]\n"
        "libraries: {agents_version: null, skills_version: null}\n",
        encoding="utf-8",
    )
    before = marker.read_bytes()
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: SimpleNamespace(
            harness=SimpleNamespace(name="OpenCode", model_preferences=[])
        ),
    )
    monkeypatch.setattr(module, "resource_root", lambda: ROOT)
    with pytest.raises(ApprovedStackPlanError, match="java"):
        module.implement_stack(
            ImplementStackRequest(tmp_path, plan(*ids), ("backend-developer",)),
            index_path=tmp_path / "index.yml",
        )
    assert marker.read_bytes() == before
    assert sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*")) == [
        ".harpia",
        ".harpia/project.yml",
    ]
