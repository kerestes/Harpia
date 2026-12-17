"""Structural consistency for skill-side applies_to links and packages."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# The 28 concrete catalog technology skills, preserved as skill-side
# entity selectors in schema v2.
EXPECTED_ENTITY_SELECTORS = {
    "java": "java",
    "kotlin": "kotlin",
    "csharp": "csharp",
    "python": "python",
    "javascript": "javascript",
    "typescript": "typescript",
    "php": "php",
    "go": "go",
    "rust": "rust",
    "spring-boot": "spring-boot",
    "ktor": "ktor",
    "aspnet-core-mvc": "aspnet-core-mvc",
    "django": "django",
    "fastapi": "fastapi",
    "axum": "axum",
    "express": "express",
    "symfony": "symfony",
    "laravel": "laravel",
    "vanilla-web": "vanilla-web",
    "react": "react",
    "nextjs": "nextjs",
    "angular": "angular",
    "vue": "vue",
    "postgresql": "postgresql",
    "sqlite": "sqlite",
    "mongodb": "mongodb",
    "mysql": "mysql",
    "redis": "redis",
}

EXPECTED_CATEGORY_SELECTORS = {
    "relational-data-modeling": ("storage", "relational"),
    "document-data-modeling": ("storage", "document"),
}

# Exact recipients pinned for the card-007/008 definition skills.
EXPECTED_STACK_RECIPIENTS = {
    "go": ["backend-developer"],
    "fastapi": ["backend-developer"],
    "vue": ["frontend-developer"],
    "rust": ["backend-developer"],
    "axum": ["backend-developer"],
}


def _registry() -> dict[str, object]:
    registry = yaml.safe_load(
        (ROOT / "libraries/skills/registry.yml").read_text(encoding="utf-8")
    )
    assert isinstance(registry, dict)
    return registry


def test_registry_schema_v2_carries_explicit_applies_to_for_all_86_skills() -> None:
    registry = _registry()
    assert registry["schema_version"] == 2
    assert type(registry["schema_version"]) is int
    entries = registry["skills"]
    assert len(entries) == 86

    for entry in entries:
        assert "applies_to" in entry, entry["id"]
        assert isinstance(entry["applies_to"], list)

    entries_by_id = {entry["id"]: entry for entry in entries}
    for skill_id, recipients in EXPECTED_STACK_RECIPIENTS.items():
        assert entries_by_id[skill_id].get("stack_recipients") == recipients, skill_id

    entity_selectors: dict[str, str] = {}
    category_selectors: dict[str, tuple[str, str | None]] = {}
    for entry in entries:
        for selector in entry["applies_to"]:
            assert isinstance(selector, dict)
            if "entity" in selector:
                assert set(selector) == {"entity"}
                entity_selectors[entry["id"]] = selector["entity"]
            else:
                assert set(selector) <= {"category", "data_category"}
                assert "category" in selector
                category_selectors[entry["id"]] = (
                    selector["category"],
                    selector.get("data_category"),
                )

    assert entity_selectors == EXPECTED_ENTITY_SELECTORS
    assert category_selectors == {
        skill_id: (category, tag)
        for skill_id, (category, tag) in EXPECTED_CATEGORY_SELECTORS.items()
    }

    # The contextual angular-ssr and vue-ssr skills are explicitly not
    # stack-derived.
    for contextual_id in ("angular-ssr", "vue-ssr"):
        contextual = next(entry for entry in entries if entry["id"] == contextual_id)
        assert contextual["applies_to"] == []
        assert contextual["classification"] == "contextual"

    # Everything else is explicitly not stack-derived (identity, contextual,
    # role-bound generics, and rendering/renderer usage-mode skills).
    for entry in entries:
        if entry["id"] in EXPECTED_ENTITY_SELECTORS:
            continue
        if entry["id"] in EXPECTED_CATEGORY_SELECTORS:
            continue
        assert entry["applies_to"] == [], entry["id"]


def test_applies_to_entity_selectors_resolve_to_loadable_resources() -> None:
    catalog = yaml.safe_load(
        (ROOT / "catalog/stacks/technologies.yml").read_text(encoding="utf-8")
    )
    entity_ids = {entity["id"] for entity in catalog["entities"]}
    for entity in catalog["entities"]:
        assert set(entity) <= {"id", "category", "label", "aliases", "data_category"}

    registry = _registry()
    entries = {entry["id"]: entry for entry in registry["skills"]}
    # The selectable nodejs runtime carries no skill selector.
    assert "nodejs" not in EXPECTED_ENTITY_SELECTORS.values()
    for skill_id, entity_id in EXPECTED_ENTITY_SELECTORS.items():
        assert entity_id in entity_ids
        entry = entries[skill_id]
        assert entry["classification"] == "definition"
        assert "approved-plan" in entry["activations"]
        assert entry["source"] == f"{skill_id}/SKILL.md"
        assert (ROOT / "libraries/skills" / entry["source"]).is_file()


def test_production_registry_declares_no_dependencies_conflicts_or_provenance() -> None:
    # Provenance audit (bodies, libraries/skills/README.md, git history):
    # no skill documents derivation from external material, so the
    # conditional provenance object stays absent for every production skill.
    # Reference URLs in bodies are bibliography, not derivation records.
    registry = _registry()
    for entry in registry["skills"]:
        assert entry.get("dependencies", []) == [], entry["id"]
        assert entry.get("conflicts", []) == [], entry["id"]
        assert "provenance" not in entry, entry["id"]


def test_every_registered_skill_has_a_single_body_without_reference_files() -> None:
    registry = _registry()
    skills_root = ROOT / "libraries/skills"
    for entry in registry["skills"]:
        source = skills_root / entry["source"]
        assert source.is_file()
        references_dir = source.parent / "references"
        if references_dir.exists():
            files = [
                path
                for path in references_dir.rglob("*")
                if path.is_file() and not path.is_symlink()
            ]
            assert files == [], f"{entry['id']} unexpectedly ships references: {files}"
