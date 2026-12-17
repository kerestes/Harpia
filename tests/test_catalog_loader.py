"""Focused tests for the typed catalog boundary."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from harpia.catalog.loader import (
    AmbiguousAliasError,
    CatalogValidationError,
    UnknownAliasError,
    _validate_references,
    entities_by_category,
    incoming_entities,
    list_technology_entries,
    load_catalog,
    normalize_alias,
    outgoing_entities,
    resolve_question_options,
    resolve_technology,
)
from harpia.catalog.models import (
    Question,
    QuestionChoice,
    Relation,
    TechnologyEntity,
)

ROOT = Path(__file__).parents[1]

EXPECTED_IDS = [
    "java",
    "kotlin",
    "csharp",
    "python",
    "javascript",
    "typescript",
    "php",
    "go",
    "rust",
    "spring-boot",
    "ktor",
    "aspnet-core-mvc",
    "django",
    "fastapi",
    "axum",
    "express",
    "symfony",
    "laravel",
    "nodejs",
    "vanilla-web",
    "react",
    "nextjs",
    "angular",
    "vue",
    "postgresql",
    "sqlite",
    "mongodb",
    "mysql",
    "redis",
]


def _entity(catalog: object, entity_id: str) -> TechnologyEntity:
    return next(item for item in catalog.technologies.entities if item.id == entity_id)  # type: ignore[attr-defined]


def test_loads_schema_v2_approved_catalog() -> None:
    catalog = load_catalog(ROOT)
    assert catalog.questions.schema_version == 2
    assert catalog.technologies.schema_version == 2
    assert [item.id for item in catalog.technologies.entities] == EXPECTED_IDS
    assert len(catalog.technologies.entities) == 29
    assert len(catalog.technologies.relations) == 12
    assert [item.id for item in entities_by_category(catalog, "language")] == [
        "java",
        "kotlin",
        "csharp",
        "python",
        "javascript",
        "typescript",
        "php",
        "go",
        "rust",
    ]
    assert [item.id for item in entities_by_category(catalog, "framework")] == [
        "spring-boot",
        "ktor",
        "aspnet-core-mvc",
        "django",
        "fastapi",
        "axum",
        "express",
        "symfony",
        "laravel",
    ]
    assert [item.id for item in entities_by_category(catalog, "runtime")] == ["nodejs"]
    assert [
        item.id for item in entities_by_category(catalog, "frontend_technology")
    ] == ["vanilla-web", "react", "nextjs", "angular", "vue"]


def test_no_sentinel_substrate_or_rendering_entities_remain() -> None:
    catalog = load_catalog(ROOT)
    ids = {item.id for item in catalog.technologies.entities}
    assert ids.isdisjoint(
        {
            "no-framework",
            "no-primary-database",
            "no-auxiliary-store",
            "relational_sql",
            "document_oriented",
            "jvm",
            "dotnet",
            "cpython",
            "php-runtime",
            "server-rendered",
            "client-rendered",
            "hybrid",
        }
    )
    assert "supported_roles" not in TechnologyEntity.model_fields
    assert "server_rendering" not in TechnologyEntity.model_fields
    assert "selection_kind" not in TechnologyEntity.model_fields
    assert set(TechnologyEntity.model_fields) == {
        "id",
        "category",
        "label",
        "aliases",
        "data_category",
    }


def test_resolve_technology_over_graph_and_runtime_aliases() -> None:
    catalog = load_catalog(ROOT)
    assert resolve_technology(catalog, "language", "Node.JS") == "javascript"
    assert resolve_technology(catalog, "language", "node") == "javascript"
    assert resolve_technology(catalog, "language", "javascript") == "javascript"
    assert resolve_technology(catalog, "framework", "spring boot") == "spring-boot"
    assert resolve_technology(catalog, "storage", "mongo") == "mongodb"
    assert resolve_technology(catalog, "storage", "postgres sql") == "postgresql"
    assert resolve_technology(catalog, "frontend_technology", "react.js") == "react"
    assert resolve_technology(catalog, "storage", "Redis") == "redis"
    assert normalize_alias("Spring-Boot") == normalize_alias("spring boot")


@pytest.mark.parametrize(
    "name",
    [
        "jvm",
        "java virtual machine",
        "dotnet",
        "cpython",
        "php-runtime",
        "php interpreter",
    ],
)
def test_substrate_runtime_names_are_not_language_aliases(name: str) -> None:
    catalog = load_catalog(ROOT)
    with pytest.raises(UnknownAliasError):
        resolve_technology(catalog, "language", name)


def test_ambiguous_language_alias_is_rejected() -> None:
    catalog = load_catalog(ROOT)
    _entity(catalog, "java").aliases.append("shared language")
    _entity(catalog, "csharp").aliases.append("shared language")
    with pytest.raises(AmbiguousAliasError):
        resolve_technology(catalog, "language", "shared-language")


def test_adjacency_helpers_follow_relation_order() -> None:
    catalog = load_catalog(ROOT)
    assert [
        item.id for item in outgoing_entities(catalog, "javascript", "runs_on")
    ] == ["nodejs"]
    assert [
        item.id
        for item in incoming_entities(catalog, "php", "implemented_under")
    ] == ["symfony", "laravel"]
    assert [
        item.id
        for item in incoming_entities(catalog, "java", "implemented_under")
    ] == ["spring-boot"]
    assert [
        item.id
        for item in incoming_entities(catalog, "kotlin", "implemented_under")
    ] == ["spring-boot", "ktor"]
    assert [
        item.id
        for item in incoming_entities(catalog, "typescript", "implemented_under")
    ] == ["express"]
    assert [
        item.id
        for item in outgoing_entities(catalog, "spring-boot", "implemented_under")
    ] == ["java", "kotlin"]
    assert outgoing_entities(catalog, "java", "runs_on") == ()
    assert incoming_entities(catalog, "go", "implemented_under") == ()
    assert [
        item.id
        for item in incoming_entities(catalog, "rust", "implemented_under")
    ] == ["axum"]
    assert [
        item.id
        for item in outgoing_entities(catalog, "axum", "implemented_under")
    ] == ["rust"]
    assert [
        item.id
        for item in incoming_entities(catalog, "python", "implemented_under")
    ] == ["django", "fastapi"]
    assert [
        item.id
        for item in outgoing_entities(catalog, "fastapi", "implemented_under")
    ] == ["python"]


def test_duplicate_entity_ids_are_rejected() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.entities.append(
        catalog.technologies.entities[0].model_copy(deep=True)
    )
    with pytest.raises(CatalogValidationError, match="Duplicate canonical id"):
        _validate_references(catalog.questions, catalog.technologies)


def test_alias_hygiene_violations_are_rejected() -> None:
    catalog = load_catalog(ROOT)
    _entity(catalog, "spring-boot").aliases.append("Spring Boot")
    with pytest.raises(CatalogValidationError, match="alias"):
        _validate_references(catalog.questions, catalog.technologies)

    catalog = load_catalog(ROOT)
    _entity(catalog, "java").aliases.append("Java Language")
    with pytest.raises(CatalogValidationError, match="alias"):
        _validate_references(catalog.questions, catalog.technologies)


def test_relation_validation_fails_closed() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(
        Relation(type="runs_on", source="javascript", target="missing-runtime")
    )
    with pytest.raises(CatalogValidationError, match="Unknown relation endpoint"):
        _validate_references(catalog.questions, catalog.technologies)

    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(
        Relation(type="implemented_under", source="java", target="spring-boot")
    )
    with pytest.raises(CatalogValidationError, match="category"):
        _validate_references(catalog.questions, catalog.technologies)

    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(catalog.technologies.relations[0].model_copy(deep=True))
    with pytest.raises(CatalogValidationError, match="Duplicate relation"):
        _validate_references(catalog.questions, catalog.technologies)


def test_framework_and_runtime_cardinality_are_validated() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.relations = [
        relation
        for relation in catalog.technologies.relations
        if not (
            relation.type == "implemented_under" and relation.source == "spring-boot"
        )
    ]
    with pytest.raises(CatalogValidationError, match="implemented_under"):
        _validate_references(catalog.questions, catalog.technologies)

    catalog = load_catalog(ROOT)
    catalog.technologies.relations = [
        relation
        for relation in catalog.technologies.relations
        if relation.type != "runs_on"
    ]
    with pytest.raises(CatalogValidationError, match="runs_on"):
        _validate_references(catalog.questions, catalog.technologies)


def test_data_category_iff_primary_database() -> None:
    with pytest.raises(ValidationError):
        TechnologyEntity(
            id="example-db",
            category="primary_database",
            label="Example DB",
            aliases=[],
        )
    with pytest.raises(ValidationError):
        TechnologyEntity(
            id="java",
            category="language",
            label="Java",
            aliases=[],
            data_category="relational",  # type: ignore[arg-type]
        )
    catalog = load_catalog(ROOT)
    assert {
        item.id: item.data_category
        for item in entities_by_category(catalog, "storage")
    } == {
        "postgresql": "relational",
        "sqlite": "relational",
        "mongodb": "document",
        "mysql": "relational",
        "redis": None,
    }
    assert all(
        item.data_category is None
        for item in catalog.technologies.entities
        if item.category != "storage"
    )


def test_non_v2_schema_version_fails_closed(tmp_path: Path) -> None:
    for name in ("questions.yml", "technologies.yml"):
        source = ROOT / "catalog/stacks" / name
        text = source.read_text(encoding="utf-8").replace(
            "schema_version: 2", "schema_version: 1", 1
        )
        target = tmp_path / "catalog/stacks" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    with pytest.raises(CatalogValidationError, match="schema_version"):
        load_catalog(tmp_path)


def test_question_options_sources_are_closed_and_nonempty() -> None:
    catalog = load_catalog(ROOT)
    question = next(
        item for item in catalog.questions.questions if item.id == "backend_framework"
    )
    question.options_source = "not-a-source"
    with pytest.raises(CatalogValidationError, match="Unknown question options source"):
        _validate_references(catalog.questions, catalog.technologies)



@pytest.mark.parametrize(
    "source,expected_message",
    [
        ("backend_languages", "Question references empty backend_languages"),
        (
            "selected_backend_language.frameworks",
            "Question references selected backend language frameworks",
        ),
        ("frontend_technologies", "Question references empty frontend_technologies"),
        ("storage_technologies", "Question references empty storage_technologies"),
    ],
)
def test_question_options_source_empty_categories_fail_closed(
    source: str, expected_message: str
) -> None:
    catalog = load_catalog(ROOT)
    if source == "backend_languages":
        # Languages plus the frameworks/runtimes whose earlier validation
        # would otherwise mask the empty-source check.
        catalog.technologies.entities = [
            item
            for item in catalog.technologies.entities
            if item.category not in {"language", "framework", "runtime"}
        ]
        catalog.technologies.relations = []
    elif source == "selected_backend_language.frameworks":
        catalog.technologies.entities = [
            item
            for item in catalog.technologies.entities
            if item.category != "framework"
        ]
        catalog.technologies.relations = [
            relation
            for relation in catalog.technologies.relations
            if relation.type != "implemented_under"
        ]
    elif source == "frontend_technologies":
        catalog.technologies.entities = [
            item
            for item in catalog.technologies.entities
            if item.category != "frontend_technology"
        ]
    elif source == "storage_technologies":
        catalog.technologies.entities = [
            item
            for item in catalog.technologies.entities
            if item.category != "storage"
        ]
    with pytest.raises(CatalogValidationError, match=expected_message):
        _validate_references(catalog.questions, catalog.technologies)


@pytest.mark.parametrize("filename", ["questions.yml", "technologies.yml"])
@pytest.mark.parametrize("value_token", ["2.0", '"2"', "true"])
def test_non_integer_schema_versions_fail_closed(
    tmp_path: Path, filename: str, value_token: str
) -> None:
    for name in ("questions.yml", "technologies.yml"):
        text = (ROOT / "catalog/stacks" / name).read_text(encoding="utf-8")
        if name == filename:
            text = text.replace(
                "schema_version: 2", f"schema_version: {value_token}", 1
            )
        target = tmp_path / "catalog/stacks" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    with pytest.raises(CatalogValidationError, match="schema_version"):
        load_catalog(tmp_path)


def test_adjacency_helpers_fail_closed_on_unknown_relation_endpoint() -> None:
    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(
        Relation(type="runs_on", source="javascript", target="missing-runtime")
    )
    with pytest.raises(CatalogValidationError, match="Unknown relation endpoint"):
        outgoing_entities(catalog, "javascript", "runs_on")

    catalog = load_catalog(ROOT)
    catalog.technologies.relations.append(
        Relation(type="runs_on", source="missing-language", target="nodejs")
    )
    with pytest.raises(CatalogValidationError, match="Unknown relation endpoint"):
        incoming_entities(catalog, "nodejs", "runs_on")


def test_question_choices_and_source_are_exclusive() -> None:
    with pytest.raises(ValidationError):
        Question(
            id="example",
            prompt="Pick one?",
            options_source="backend_languages",
            choices=[QuestionChoice(id="java", label="Java", description="Java")],
        )

    catalog = load_catalog(ROOT)
    question = next(
        item for item in catalog.questions.questions if item.id == "backend_language"
    )
    question.choices = [QuestionChoice(id="java", label="Java", description="Java")]
    with pytest.raises(CatalogValidationError, match="both"):
        _validate_references(catalog.questions, catalog.technologies)


def test_question_options_resolve_over_graph() -> None:
    catalog = load_catalog(ROOT)
    assert [item.id for item in catalog.questions.questions] == [
        "project_domain",
        "primary_interface",
        "application_shape",
        "processing_profile",
        "backend_language",
        "backend_framework",
        "frontend_technology",
        "storage",
    ]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="php"
        )
    ] == ["symfony", "laravel"]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="python"
        )
    ] == ["django", "fastapi"]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="go"
        )
    ] == []
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="rust"
        )
    ] == ["axum"]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="kotlin"
        )
    ] == ["spring-boot", "ktor"]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="typescript"
        )
    ] == ["express"]
    assert [
        item.id
        for item in resolve_question_options(
            catalog, "backend_framework", selected_backend_language="java"
        )
    ] == ["spring-boot"]
    assert [
        item.id for item in resolve_question_options(catalog, "storage")
    ] == ["postgresql", "sqlite", "mongodb", "mysql", "redis"]
    with pytest.raises(CatalogValidationError):
        resolve_question_options(catalog, "backend_framework")
    with pytest.raises(CatalogValidationError, match="Unknown backend language"):
        resolve_question_options(
            catalog, "backend_framework", selected_backend_language="unknown"
        )


def test_source_backed_questions_do_not_expose_static_choices() -> None:
    catalog = load_catalog(ROOT)
    for question in catalog.questions.questions:
        if question.options_source is not None:
            assert question.choices is None
        else:
            assert question.choices


def test_entity_model_is_strict() -> None:
    with pytest.raises(ValidationError, match="runtime"):
        TechnologyEntity(
            id="java",
            category="language",
            label="Java",
            aliases=[],
            runtime="jvm",  # type: ignore[call-arg]
        )


def test_compatibility_catalog_entries_follow_file_order_without_sentinels() -> None:
    catalog = load_catalog(ROOT)
    assert [
        entry_id for entry_id, _ in list_technology_entries(catalog, "framework")
    ] == [
        "spring-boot",
        "ktor",
        "aspnet-core-mvc",
        "django",
        "fastapi",
        "axum",
        "express",
        "symfony",
        "laravel",
    ]
    assert [
        entry_id
        for entry_id, _ in list_technology_entries(catalog, "frontend_technology")
    ] == ["vanilla-web", "react", "nextjs", "angular", "vue"]
    assert [
        entry_id for entry_id, _ in list_technology_entries(catalog, "storage")
    ] == [
        "postgresql",
        "sqlite",
        "mongodb",
        "mysql",
        "redis",
    ]
