"""Phase-one storage catalog and applicability contracts."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.catalog.loader import (
    CatalogValidationError,
    _validate_references,
    entities_by_category,
    load_catalog,
    outgoing_entities,
    resolve_question_options,
)
from harpia.catalog.models import Relation, TechnologyEntity
from harpia.skills import ApprovedStackPlan, resolve_approved_stack_plan
from harpia.skills.loader import SkillLoader
from harpia.skills.models import SkillApplicabilitySelector

ROOT = Path(__file__).parents[1]


def test_storage_catalog_unifies_datastores_and_keeps_model_optional() -> None:
    catalog = load_catalog(ROOT)
    storage = entities_by_category(catalog, "storage")
    assert [(item.id, item.data_category) for item in storage] == [
        ("postgresql", "relational"),
        ("sqlite", "relational"),
        ("mongodb", "document"),
        ("mysql", "relational"),
        ("redis", None),
    ]
    assert (
        TechnologyEntity(
            id="example", category="storage", label="Example"
        ).data_category
        is None
    )
    with pytest.raises(ValidationError):
        TechnologyEntity(
            id="java", category="language", label="Java", data_category="relational"
        )


def test_storage_question_exposes_all_storage_candidates() -> None:
    catalog = load_catalog(ROOT)
    assert [item.id for item in resolve_question_options(catalog, "storage")] == [
        "postgresql", "sqlite", "mongodb", "mysql", "redis"
    ]


def test_skill_registry_loads_both_storage_model_selectors() -> None:
    registry = SkillLoader(ROOT).registry
    assert registry.by_id("document-data-modeling").applies_to == [
        SkillApplicabilitySelector(category="storage", data_category="document")
    ]
    assert registry.by_id("relational-data-modeling").applies_to == [
        SkillApplicabilitySelector(category="storage", data_category="relational")
    ]


def test_storage_tag_selector_is_valid_but_other_tags_are_rejected() -> None:
    selector = SkillApplicabilitySelector(
        category="storage", data_category="relational"
    )
    assert selector.category == "storage"
    with pytest.raises(ValidationError):
        SkillApplicabilitySelector(category="language", data_category="relational")


def test_storage_applicability_deduplicates_across_selected_stores() -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(
            technology_ids=("python", "postgresql", "sqlite")
        ),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == (
        "python", "relational-data-modeling", "postgresql", "sqlite"
    )


@pytest.mark.parametrize(
    ("store", "expected"),
    [
        ("mongodb", ("python", "document-data-modeling", "mongodb")),
        ("redis", ("python", "redis")),
    ],
)
def test_storage_applicability_uses_optional_model_tag(
    store: str, expected: tuple[str, ...]
) -> None:
    resolved = resolve_approved_stack_plan(
        ApprovedStackPlan(technology_ids=("python", store)),
        resource_root=ROOT,
    )
    assert resolved.skill_ids == expected


def test_catalog_preserves_multiple_declared_framework_languages() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.entities.append(
        TechnologyEntity(id="example-language", category="language", label="Example")
    )
    catalog.technologies.relations.append(
        Relation(
            type="implemented_under", source="spring-boot", target="example-language"
        )
    )
    _validate_references(catalog.questions, catalog.technologies)
    assert [
        item.id
        for item in outgoing_entities(catalog, "spring-boot", "implemented_under")
    ] == [
        "java", "kotlin", "example-language"
    ]


def test_catalog_rejects_invalid_framework_dependency() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(
        Relation(type="implemented_under", source="spring-boot", target="redis")
    )
    with pytest.raises(CatalogValidationError, match="category pair"):
        _validate_references(catalog.questions, catalog.technologies)
