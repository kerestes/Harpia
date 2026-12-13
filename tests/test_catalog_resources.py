"""Structural checks for the declarative technology catalog."""

from pathlib import Path

import yaml

from harpia.catalog.loader import normalize_alias
from harpia.skills.models import RENDERING_MODES

ROOT = Path(__file__).parents[1]
CATALOG_PATH = ROOT / "catalog" / "stacks" / "technologies.yml"

EXPECTED_LABELS = {
    "java": "Java",
    "csharp": "C#",
    "python": "Python",
    "javascript": "JavaScript (Node.js)",
    "php": "PHP",
    "spring-boot": "Spring Boot",
    "aspnet-core-mvc": "ASP.NET Core MVC",
    "django": "Django",
    "express": "Express",
    "symfony": "Symfony",
    "laravel": "Laravel",
    "nodejs": "Node.js",
    "vanilla-web": "Vanilla Web",
    "react": "React",
    "nextjs": "Next.js",
    "postgresql": "PostgreSQL",
    "sqlite": "SQLite",
    "mongodb": "MongoDB",
    "mysql": "MySQL",
    "redis": "Redis",
}

EXPECTED_CATEGORIES = [
    (["java", "csharp", "python", "javascript", "php"], "language"),
    (
        ["spring-boot", "aspnet-core-mvc", "django", "express", "symfony", "laravel"],
        "framework",
    ),
    (["nodejs"], "runtime"),
    (["vanilla-web", "react", "nextjs"], "frontend_technology"),
    (["postgresql", "sqlite", "mongodb", "mysql"], "primary_database"),
    (["redis"], "auxiliary_store"),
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
        {"type": "implemented_under", "source": "aspnet-core-mvc", "target": "csharp"},
        {"type": "implemented_under", "source": "django", "target": "python"},
        {"type": "implemented_under", "source": "express", "target": "javascript"},
        {"type": "implemented_under", "source": "symfony", "target": "php"},
        {"type": "implemented_under", "source": "laravel", "target": "php"},
        {"type": "runs_on", "source": "javascript", "target": "nodejs"},
    ]
    assert by_id["nodejs"].get("skill_references", []) == []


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
        if entry["category"] == "primary_database":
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


def test_catalog_skill_references_resolve_in_registry() -> None:
    catalog = _load()
    entities = catalog["entities"]
    assert isinstance(entities, list)
    skill_ids = {
        skill_id
        for entry in entities
        for skill_id in entry.get("skill_references", [])
    }
    registry = yaml.safe_load(
        (ROOT / "libraries/skills/registry.yml").read_text(encoding="utf-8")
    )
    entries = {entry["id"]: entry for entry in registry["skills"]}
    assert skill_ids <= entries.keys()
    for skill_id in skill_ids:
        entry = entries[skill_id]
        assert entry["classification"] == "definition"
        assert "approved-plan" in entry["activations"]
        assert entry["source"] == f"{skill_id}/SKILL.md"
        assert (ROOT / "libraries/skills" / entry["source"]).is_file()


def test_frontend_rendering_mode_choices_equal_rendering_modes_tuple() -> None:
    questions_path = ROOT / "catalog" / "stacks" / "questions.yml"
    questions = yaml.safe_load(questions_path.read_text(encoding="utf-8"))
    question = next(
        item
        for item in questions["questions"]
        if item["id"] == "frontend_rendering_mode"
    )
    assert tuple(choice["id"] for choice in question["choices"]) == RENDERING_MODES
