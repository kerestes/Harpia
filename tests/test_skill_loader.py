from pathlib import Path

import pytest
import yaml

from harpia.skills.loader import (
    SkillRegistryError,
    SkillResourceError,
    load_skill,
    load_skill_registry,
    load_skills,
)

ROOT = Path(__file__).resolve().parents[1]


def _entry(
    skill_id: str,
    *,
    source: str | None = None,
    classification: str = "contextual",
    activations: list[str] | None = None,
    references: list[str] | None = None,
    dependencies: list[str] | None = None,
    conflicts: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": skill_id,
        "source": source or f"{skill_id}/SKILL.md",
        "classification": classification,
        "activations": activations or ["task"],
        "references": references or [],
        "dependencies": dependencies or [],
        "conflicts": conflicts or [],
    }


def _write_registry(
    root: Path, entries: list[dict[str, object]], **extra: object
) -> Path:
    skills_root = root / "libraries" / "skills"
    skills_root.mkdir(parents=True, exist_ok=True)
    document: dict[str, object] = {"schema_version": 1, "skills": entries}
    document.update(extra)
    path = skills_root / "registry.yml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    return skills_root


def _write_skill(skills_root: Path, skill_id: str, content: str) -> None:
    path = skills_root / skill_id / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_repository_registry_loads_and_selected_skill_has_typed_metadata() -> None:
    registry = load_skill_registry(ROOT)

    assert registry.schema_version == 1
    assert registry.by_id("software-architecture").classification == "identity"
    assert registry.by_id("backend-architecture").classification == "definition"
    assert registry.by_id("api-contract-change").classification == "contextual"

    skill = load_skill("project-discovery", ROOT)
    assert skill.metadata.name == "project-discovery"
    assert skill.body.strip()

    selected = load_skills([entry.id for entry in registry.skills], ROOT)
    assert len(selected) == len(registry.skills)


def test_loader_reads_only_explicitly_selected_skill(tmp_path: Path) -> None:
    skills_root = _write_registry(
        tmp_path,
        [_entry("selected"), _entry("malformed")],
    )
    _write_skill(
        skills_root,
        "selected",
        "---\nname: selected\ndescription: Selected skill.\n---\n\n# Selected\n",
    )
    _write_skill(skills_root, "malformed", "not frontmatter")

    loaded = load_skill("selected", tmp_path)

    assert loaded.metadata.name == "selected"
    assert loaded.body == "# Selected\n"


def test_registry_rejects_unknown_fields_and_duplicate_ids(tmp_path: Path) -> None:
    _write_registry(tmp_path, [], unexpected=True)
    with pytest.raises(SkillRegistryError, match="Invalid skill registry"):
        load_skill_registry(tmp_path)

    _write_registry(tmp_path, [_entry("duplicate"), _entry("duplicate")])
    with pytest.raises(SkillRegistryError, match="duplicate IDs"):
        load_skill_registry(tmp_path)


def test_registry_rejects_unsafe_sources(tmp_path: Path) -> None:
    _write_registry(tmp_path, [_entry("unsafe", source="../outside/SKILL.md")])

    with pytest.raises(SkillRegistryError, match="safe relative"):
        load_skill_registry(tmp_path)


def test_registry_rejects_unknown_dependency_reference_and_conflict(
    tmp_path: Path,
) -> None:
    _write_registry(tmp_path, [_entry("one", dependencies=["missing"])])
    with pytest.raises(SkillRegistryError, match="unknown skill reference"):
        load_skill_registry(tmp_path)

    _write_registry(tmp_path, [_entry("one", conflicts=["one"])])
    with pytest.raises(SkillRegistryError, match="cannot reference itself"):
        load_skill_registry(tmp_path)


def test_missing_selected_skill_fails_closed(tmp_path: Path) -> None:
    _write_registry(tmp_path, [_entry("missing")])

    with pytest.raises(SkillResourceError, match="Missing registered skill resource"):
        load_skill("missing", tmp_path)


def test_malformed_selected_metadata_fails_closed(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("broken")])
    _write_skill(
        skills_root,
        "broken",
        "---\nname: broken\ndescription: Broken.\nunexpected: true\n---\n\n# Broken\n",
    )

    with pytest.raises(SkillResourceError, match="Invalid skill resource"):
        load_skill("broken", tmp_path)


def test_symlinked_selected_skill_cannot_escape_root(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("linked")])
    outside = tmp_path / "outside.md"
    outside.write_text(
        "---\nname: linked\ndescription: Linked.\n---\n\n# Linked\n",
        encoding="utf-8",
    )
    link = skills_root / "linked" / "SKILL.md"
    link.parent.mkdir(parents=True)
    link.symlink_to(outside)

    with pytest.raises(SkillResourceError, match="escapes library root"):
        load_skill("linked", tmp_path)


def test_installed_resource_root_lookup(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("installed")])
    _write_skill(
        skills_root,
        "installed",
        "---\nname: installed\ndescription: Installed skill.\n---\n\n# Installed\n",
    )

    loaded = load_skill("installed", tmp_path)

    assert loaded.source == skills_root / "installed" / "SKILL.md"
    assert loaded.metadata.description == "Installed skill."
