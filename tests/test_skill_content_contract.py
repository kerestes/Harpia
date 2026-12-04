"""Structural consistency for catalog-linked portable skill resources."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_skill_references_resolve_to_loadable_approved_plan_resources() -> None:
    catalog = yaml.safe_load(
        (ROOT / "catalog/stacks/technologies.yml").read_text(encoding="utf-8")
    )
    skill_ids: set[str] = set()
    runtime_ids: set[str] = set()

    for language in catalog["backend_languages"]:
        skill_ids.update(language.get("skill_references", []))
        runtime = language.get("runtime")
        if runtime is not None:
            runtime_ids.add(runtime["id"])
        for framework in language["frameworks"]:
            skill_ids.update(framework.get("skill_references", []))
            rendering = framework.get("server_rendering")
            if rendering:
                skill_ids.update(rendering.get("renderer_references", []))

    for section in (
        catalog["frontend"]["rendering_modes"],
        catalog["frontend"]["technologies"],
        catalog["databases"]["data_models"],
        catalog["databases"]["primary"],
        catalog["databases"]["auxiliary"],
    ):
        for item in section:
            skill_ids.update(item.get("skill_references", []))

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
