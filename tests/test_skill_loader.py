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


def test_skills_readme_matches_registry_and_canonical_frontmatter() -> None:
    registry = load_skill_registry(ROOT)
    readme = (ROOT / "libraries/skills/README.md").read_text(encoding="utf-8")
    readme_rows: dict[str, tuple[str, str]] = {}
    for line in readme.splitlines():
        if not line.startswith("| `"):
            continue
        columns = [column.strip() for column in line.strip("|").split("|")]
        readme_rows[columns[0].strip("`")] = (columns[1], columns[2])

    assert set(readme_rows) == {entry.id for entry in registry.skills}
    updated_skill_ids = {
        "api-service-development",
        "background-worker-development",
        "cli-application-development",
        "cli-cross-platform",
        "context-maintenance",
        "context-review",
        "performance-investigation",
        "project-discovery",
        "queue-processing",
        "safe-scaffolding",
        "security-sensitive-change",
    }
    for entry in registry.skills:
        if entry.id not in updated_skill_ids:
            continue
        skill = load_skill(entry.id, ROOT)
        assert readme_rows[entry.id] == (
            entry.classification,
            skill.metadata.description,
        )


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


def test_metadata_listing_reads_only_frontmatter_of_contextual_skills(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    skills_root = _write_registry(
        tmp_path,
        [
            _entry("context-one"),
            _entry("identity", classification="identity"),
            _entry("context-two"),
        ],
    )
    _write_skill(
        skills_root,
        "context-one",
        "---\nname: context-one\ndescription: Python workflows.\n---\n\nBODY SECRET\n",
    )
    _write_skill(
        skills_root,
        "identity",
        "---\nname: identity\ndescription: Identity.\n---\n\nIdentity body.\n",
    )
    _write_skill(
        skills_root,
        "context-two",
        "---\nname: context-two\ndescription: Web testing.\n---\n\nWeb body.\n",
    )

    from harpia.skills.loader import SkillLoader

    loader = SkillLoader(tmp_path)
    read_paths: list[Path] = []
    original = Path.open

    def tracked_open(path: Path, *args: object, **kwargs: object):
        read_paths.append(path)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", tracked_open)
    metadata = loader.list_contextual_metadata(["PYTHON"])

    assert [(item.id, item.metadata.description) for item in metadata] == [
        ("context-one", "Python workflows.")
    ]
    assert all("BODY SECRET" not in repr(item) for item in metadata)
    assert skills_root / "context-one" / "SKILL.md" in read_paths
    assert skills_root / "context-two" / "SKILL.md" in read_paths
    assert skills_root / "identity" / "SKILL.md" not in read_paths


def test_contextual_load_rejects_unknown_and_non_contextual_ids(tmp_path: Path) -> None:
    from harpia.skills.loader import SkillLoader

    skills_root = _write_registry(
        tmp_path,
        [_entry("context"), _entry("identity", classification="identity")],
    )
    _write_skill(
        skills_root,
        "context",
        "---\nname: context\ndescription: Context.\n---\n\nFull body.\n",
    )
    _write_skill(
        skills_root,
        "identity",
        "---\nname: identity\ndescription: Identity.\n---\n\nFull body.\n",
    )
    loader = SkillLoader(tmp_path)

    assert loader.load_contextual("context").body == "Full body.\n"
    with pytest.raises(SkillResourceError, match="Unknown skill ID"):
        loader.load_contextual("missing")
    with pytest.raises(SkillResourceError, match="not contextual"):
        loader.load_contextual("identity")


def test_contextual_metadata_without_keywords_returns_only_contextual_skills(
    tmp_path: Path,
) -> None:
    from harpia.skills.loader import SkillLoader

    skills_root = _write_registry(
        tmp_path,
        [_entry("context-a"), _entry("definition", classification="definition")],
    )
    _write_skill(
        skills_root,
        "context-a",
        "---\nname: context-a\ndescription: Any description.\n---\n\nBody.\n",
    )
    _write_skill(
        skills_root,
        "definition",
        "---\nname: definition\ndescription: Definition description.\n---\n\nBody.\n",
    )

    result = SkillLoader(tmp_path).list_contextual_metadata()

    assert [item.id for item in result] == ["context-a"]


def test_contextual_metadata_keyword_search_uses_or_semantics(tmp_path: Path) -> None:
    from harpia.skills.loader import SkillLoader

    skills_root = _write_registry(tmp_path, [_entry("python"), _entry("web")])
    _write_skill(
        skills_root,
        "python",
        "---\nname: python\ndescription: Python workflows.\n---\n\nBody.\n",
    )
    _write_skill(
        skills_root,
        "web",
        "---\nname: web\ndescription: Web testing.\n---\n\nBody.\n",
    )
    loader = SkillLoader(tmp_path)

    one_keyword_matches = loader.list_contextual_metadata(("absent", "PYTHON"))
    no_keywords_match = loader.list_contextual_metadata(("absent", "missing"))

    assert [item.id for item in one_keyword_matches] == ["python"]
    assert no_keywords_match == ()
