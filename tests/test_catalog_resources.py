"""Structural checks for the declarative technology catalog."""

from pathlib import Path

import yaml

from harpia.catalog.loader import normalize_alias

ROOT = Path(__file__).parents[1]
CATALOG_PATH = ROOT / "catalog" / "stacks" / "technologies.yml"

EXPECTED_LABELS = {
    "java": "Java",
    "kotlin": "Kotlin",
    "csharp": "C#",
    "python": "Python",
    "javascript": "JavaScript (Node.js)",
    "typescript": "TypeScript",
    "php": "PHP",
    "go": "Go",
    "rust": "Rust",
    "spring-boot": "Spring Boot",
    "ktor": "Ktor",
    "aspnet-core-mvc": "ASP.NET Core MVC",
    "django": "Django",
    "fastapi": "FastAPI",
    "axum": "Axum",
    "express": "Express",
    "symfony": "Symfony",
    "laravel": "Laravel",
    "nodejs": "Node.js",
    "vanilla-web": "Vanilla Web",
    "react": "React",
    "nextjs": "Next.js",
    "angular": "Angular",
    "vue": "Vue",
    "postgresql": "PostgreSQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "mysql": "MySQL",
    "redis": "Redis",
}

EXPECTED_CATEGORIES = [
    (
        [
            "java",
            "kotlin",
            "csharp",
            "python",
            "javascript",
            "typescript",
            "php",
            "go",
            "rust",
        ],
        "language",
    ),
    (
        [
            "spring-boot",
            "ktor",
            "aspnet-core-mvc",
            "django",
            "fastapi",
            "axum",
            "express",
            "symfony",
            "laravel",
        ],
        "framework",
    ),
    (["nodejs"], "runtime"),
    (["vanilla-web", "react", "nextjs", "angular", "vue"], "frontend_technology"),
    (["postgresql", "sqlite", "mongodb", "mysql", "redis"], "storage"),
]


def _load() -> dict[str, object]:
    with CATALOG_PATH.open(encoding="utf-8") as stream:
        catalog = yaml.safe_load(stream)
    assert isinstance(catalog, dict)
    return catalog


def test_catalog_is_flat_schema_v2_with_preserved_inventory() -> None:
    catalog = _load()
    assert catalog["schema_version"] == 2
    assert set(catalog) == {"schema_version", "entities", "relations"}
    entities = catalog["entities"]
    assert isinstance(entities, list)
    assert [entry["id"] for entry in entities] == [
        entity_id for ids, _ in EXPECTED_CATEGORIES for entity_id in ids
    ]
    position = 0
    for ids, category in EXPECTED_CATEGORIES:
        group = entities[position : position + len(ids)]
        assert [entry["category"] for entry in group] == [category] * len(ids)
        position += len(ids)
    by_id = {entry["id"]: entry for entry in entities}
    assert {
        entry_id: by_id[entry_id]["label"] for entry_id in EXPECTED_LABELS
    } == EXPECTED_LABELS
    assert catalog["relations"] == [
        {"type": "implemented_under", "source": "spring-boot", "target": "java"},
        {"type": "implemented_under", "source": "spring-boot", "target": "kotlin"},
        {"type": "implemented_under", "source": "ktor", "target": "kotlin"},
        {"type": "implemented_under", "source": "aspnet-core-mvc", "target": "csharp"},
        {"type": "implemented_under", "source": "django", "target": "python"},
        {"type": "implemented_under", "source": "fastapi", "target": "python"},
        {"type": "implemented_under", "source": "axum", "target": "rust"},
        {"type": "implemented_under", "source": "express", "target": "javascript"},
        {"type": "implemented_under", "source": "express", "target": "typescript"},
        {"type": "implemented_under", "source": "symfony", "target": "php"},
        {"type": "implemented_under", "source": "laravel", "target": "php"},
        {"type": "runs_on", "source": "javascript", "target": "nodejs"},
    ]
    assert all(
        set(entry) <= {"id", "category", "label", "aliases", "data_category"}
        for entry in entities
    )


def test_removed_catalog_concepts_do_not_remain() -> None:
    text = CATALOG_PATH.read_text(encoding="utf-8")
    for token in (
        "no-framework",
        "no-primary-database",
        "no-auxiliary-store",
        "relational_sql",
        "document_oriented",
        "supported_roles",
        "server_rendering",
        "renderer_references",
        "selection_kind",
        "angularjs",
        "jvm",
        "cpython",
        "dotnet",
        "php-runtime",
    ):
        assert token not in text, token
    entities = _load()["entities"]
    assert isinstance(entities, list)
    for entry in entities:
        assert "role" not in entry
        assert "category" in entry
        if entry["category"] == "storage" and entry["id"] != "redis":
            assert entry["data_category"] in {"relational", "document"}
        else:
            assert "data_category" not in entry


def test_aliases_are_pruned_present_and_unambiguous() -> None:
    catalog = _load()
    entities = catalog["entities"]
    assert isinstance(entities, list)

    required_names = {
        "java spring": "spring-boot",
        "spring": "spring-boot",
        "spring-boot": "spring-boot",
        "kotlin language": "kotlin",
        "ts": "typescript",
        "golang": "go",
        "node": "nodejs",
        "nodejs": "nodejs",
        "node.js": "nodejs",
        "mongo": "mongodb",
        "mongodb": "mongodb",
        "postgres sql": "postgresql",
    }
    by_id = {entry["id"]: entry for entry in entities}
    for alias, canonical_id in required_names.items():
        entry = by_id[canonical_id]
        forms = {normalize_alias(entry["id"])} | {
            normalize_alias(item) for item in entry["aliases"]
        }
        assert normalize_alias(alias) in forms, (
            f"missing name {alias!r} for {canonical_id!r}"
        )

    for entry in entities:
        aliases = entry.get("aliases")
        assert isinstance(aliases, list), f"{entry['id']} lacks aliases"
        normalized = [normalize_alias(alias) for alias in aliases]
        assert all(normalized)
        assert len(normalized) == len(set(normalized)), entry["id"]
        assert normalize_alias(entry["id"]) not in normalized, entry["id"]


def test_catalog_entities_carry_exactly_the_shallow_fields() -> None:
    catalog = _load()
    entities = catalog["entities"]
    assert isinstance(entities, list)
    for entry in entities:
        expected_keys = {"id", "category", "label", "aliases"}
        if entry["category"] == "storage" and entry["id"] != "redis":
            expected_keys.add("data_category")
        assert set(entry) == expected_keys


def test_frontend_rendering_mode_is_not_a_catalog_question() -> None:
    questions_path = ROOT / "catalog" / "stacks" / "questions.yml"
    questions = yaml.safe_load(questions_path.read_text(encoding="utf-8"))
    assert "frontend_rendering_mode" not in {
        item["id"] for item in questions["questions"]
    }
