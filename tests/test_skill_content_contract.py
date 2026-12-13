"""Structural consistency for catalog-linked portable skill resources."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_skill_references_resolve_to_loadable_approved_plan_resources() -> None:
    catalog = yaml.safe_load(
        (ROOT / "catalog/stacks/technologies.yml").read_text(encoding="utf-8")
    )
    entities = catalog["entities"]
    skill_ids: set[str] = set()
    runtime_ids: set[str] = set()

    for entity in entities:
        skill_ids.update(entity.get("skill_references", []))
        if entity["category"] == "runtime":
            runtime_ids.add(entity["id"])

    registry = yaml.safe_load(
        (ROOT / "libraries/skills/registry.yml").read_text(encoding="utf-8")
    )
    entries = {entry["id"]: entry for entry in registry["skills"]}

    assert skill_ids <= entries.keys()
    assert skill_ids.isdisjoint(runtime_ids)
    for skill_id in skill_ids:
        entry = entries[skill_id]
        assert entry["classification"] == "definition"
        assert "approved-plan" in entry["activations"]
        assert entry["source"] == f"{skill_id}/SKILL.md"
        assert (ROOT / "libraries/skills" / entry["source"]).is_file()
