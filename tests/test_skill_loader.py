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
    applies_to: list[dict[str, object]] | None = None,
    references: list[str] | None = None,
    dependencies: list[str] | None = None,
    conflicts: list[str] | None = None,
    provenance: dict[str, object] | None = None,
) -> dict[str, object]:
    entry: dict[str, object] = {
        "id": skill_id,
        "source": source or f"{skill_id}/SKILL.md",
        "classification": classification,
        "activations": activations or ["task"],
        "applies_to": applies_to if applies_to is not None else [],
        "references": references or [],
        "dependencies": dependencies or [],
        "conflicts": conflicts or [],
    }
    if provenance is not None:
        entry["provenance"] = provenance
    return entry


def _write_registry(
    root: Path,
    entries: list[dict[str, object]],
    *,
    schema_version: object = 2,
    **extra: object,
) -> Path:
    skills_root = root / "libraries" / "skills"
    skills_root.mkdir(parents=True, exist_ok=True)
    document: dict[str, object] = {"schema_version": schema_version, "skills": entries}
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

    assert registry.schema_version == 2
    assert type(registry.schema_version) is int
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
        "task-authoring",
        "vue-ssr",
    }
    for entry in registry.skills:
        if entry.id not in updated_skill_ids:
            continue
        skill = load_skill(entry.id, ROOT)
        assert readme_rows[entry.id] == (
            entry.classification,
            skill.metadata.description,
        )
    # Technology definition rows carry curated descriptions rather than
    # the frontmatter text, so only their classification column is pinned.
    for definition_id in ("go", "fastapi", "vue", "rust", "axum"):
        assert readme_rows[definition_id][0] == "definition"

    count = len(registry.skills)
    assert f"exactly {count} schema-version-2 resources" in readme
    assert f"a registry of {count} portable" in (ROOT / "README.md").read_text(
        encoding="utf-8"
    )
    assert f"um registro com {count} skills" in (
        ROOT / "README.pt-BR.md"
    ).read_text(encoding="utf-8")
    assert f"un registre de {count} skills" in (ROOT / "README.fr.md").read_text(
        encoding="utf-8"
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


def test_registry_requires_exact_integer_schema_version_2(tmp_path: Path) -> None:
    for schema_version in (1, "2", 2.0, True):
        _write_registry(tmp_path, [_entry("sample")], schema_version=schema_version)
        with pytest.raises(SkillRegistryError, match="Invalid skill registry"):
            load_skill_registry(tmp_path)


def test_registry_requires_explicit_applies_to_on_every_entry(tmp_path: Path) -> None:
    entry = _entry("sample")
    del entry["applies_to"]
    _write_registry(tmp_path, [entry])

    with pytest.raises(SkillRegistryError, match="Invalid skill registry"):
        load_skill_registry(tmp_path)


def test_selector_model_rejects_ambiguous_and_misplaced_fields(
    tmp_path: Path,
) -> None:
    invalid_selectors: list[list[dict[str, object]]] = [
        # both entity and category
        [{"entity": "python", "category": "language"}],
        # neither entity nor category
        [{}],
        # data_category with a concrete entity
        [{"entity": "postgresql", "data_category": "relational"}],
        # data_category outside storage
        [{"category": "language", "data_category": "relational"}],
        # unknown selector field
        [{"entity": "python", "rendering_mode": "server-rendered"}],
        # duplicate selectors within one entry
        [{"entity": "python"}, {"entity": "python"}],
        # blank / malformed entity identifier
        [{"entity": "Python 3"}],
    ]
    for applies_to in invalid_selectors:
        _write_registry(tmp_path, [_entry("sample", applies_to=applies_to)])
        with pytest.raises(SkillRegistryError, match="Invalid skill registry"):
            load_skill_registry(tmp_path)


def test_selector_model_accepts_entity_and_tagged_category(tmp_path: Path) -> None:
    _write_registry(
        tmp_path,
        [
            _entry(
                "concrete",
                classification="definition",
                activations=["approved-plan"],
                applies_to=[{"entity": "python"}],
            ),
            _entry(
                "tagged",
                classification="definition",
                activations=["approved-plan"],
                applies_to=[
                    {"category": "storage", "data_category": "relational"}
                ],
            ),
            _entry(
                "untagged",
                classification="definition",
                activations=["approved-plan"],
                applies_to=[{"category": "storage"}],
            ),
        ],
    )

    registry = load_skill_registry(tmp_path)

    assert registry.by_id("concrete").applies_to[0].entity == "python"
    assert registry.by_id("concrete").applies_to[0].category is None
    tagged = registry.by_id("tagged").applies_to[0]
    assert tagged.category == "storage"
    assert tagged.data_category == "relational"
    assert registry.by_id("untagged").applies_to[0].data_category is None


def test_registry_rejects_duplicate_sources(tmp_path: Path) -> None:
    _write_registry(
        tmp_path,
        [
            _entry("one", source="shared/SKILL.md"),
            _entry("two", source="shared/SKILL.md"),
        ],
    )

    with pytest.raises(SkillRegistryError, match="duplicate sources"):
        load_skill_registry(tmp_path)


def test_provenance_is_all_or_nothing(tmp_path: Path) -> None:
    valid = {
        "source": "https://example.org/source",
        "license": "MIT",
        "adaptation_note": "Rewritten in Harpia own words; no verbatim text copied.",
    }
    _write_registry(tmp_path, [_entry("derived", provenance=valid)])
    registry = load_skill_registry(tmp_path)
    provenance = registry.by_id("derived").provenance
    assert provenance is not None
    assert provenance.source == valid["source"]
    assert provenance.license == "MIT"

    for broken in (
        {"source": "https://example.org/source", "license": "MIT"},
        {"source": "   ", "license": "MIT", "adaptation_note": "Note."},
        {**valid, "unexpected": "extra"},
        {"license": "MIT", "adaptation_note": "Note."},
    ):
        _write_registry(tmp_path, [_entry("derived", provenance=broken)])
        with pytest.raises(SkillRegistryError, match="Invalid skill registry"):
            load_skill_registry(tmp_path)

    _write_registry(tmp_path, [_entry("own-work")])
    assert load_skill_registry(tmp_path).by_id("own-work").provenance is None


def test_package_files_enumerate_references_deterministically(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("packed")])
    _write_skill(
        skills_root,
        "packed",
        "---\nname: packed\ndescription: Packed skill.\n---\n\n# Packed\n",
    )
    references = skills_root / "packed" / "references"
    (references / "sub").mkdir(parents=True)
    (references / "b.md").write_text("B reference.\n", encoding="utf-8")
    (references / "a.md").write_text("A reference.\n", encoding="utf-8")
    (references / "sub" / "c.md").write_text("C reference.\n", encoding="utf-8")

    skill = load_skill("packed", tmp_path)

    assert [item.relative_path for item in skill.package_files] == [
        "SKILL.md",
        "references/a.md",
        "references/b.md",
        "references/sub/c.md",
    ]
    assert skill.package_files[0].content == skill.source.read_text(encoding="utf-8")
    assert skill.package_files[1].content == "A reference.\n"
    assert skill.package_files[3].content == "C reference.\n"
    assert skill.package_root == skill.source.parent
    assert skill.package_root.name == "packed"


def test_single_file_skill_loads_with_only_the_body_file(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("plain")])
    _write_skill(
        skills_root,
        "plain",
        "---\nname: plain\ndescription: Plain skill.\n---\n\n# Plain\n",
    )

    skill = load_skill("plain", tmp_path)

    assert [item.relative_path for item in skill.package_files] == ["SKILL.md"]


def test_package_rejects_symlink_escapes_and_non_regular_references(
    tmp_path: Path,
) -> None:
    skills_root = _write_registry(tmp_path, [_entry("packed")])
    _write_skill(
        skills_root,
        "packed",
        "---\nname: packed\ndescription: Packed skill.\n---\n\n# Packed\n",
    )
    outside = tmp_path / "outside.md"
    outside.write_text("outside\n", encoding="utf-8")
    references = skills_root / "packed" / "references"
    references.mkdir(parents=True)
    (references / "escape.md").symlink_to(outside)

    with pytest.raises(SkillResourceError, match="escapes|symlink|unsafe"):
        load_skill("packed", tmp_path)

    (references / "escape.md").unlink()
    (references / "inside.md").write_text("inside\n", encoding="utf-8")
    (references / "alias.md").symlink_to(references / "inside.md")
    with pytest.raises(SkillResourceError, match="escapes|symlink|unsafe"):
        load_skill("packed", tmp_path)


def test_package_rejects_symlinked_references_directory(tmp_path: Path) -> None:
    skills_root = _write_registry(tmp_path, [_entry("packed")])
    _write_skill(
        skills_root,
        "packed",
        "---\nname: packed\ndescription: Packed skill.\n---\n\n# Packed\n",
    )
    outside_dir = tmp_path / "outside-references"
    outside_dir.mkdir()
    (outside_dir / "leaked.md").write_text("leaked\n", encoding="utf-8")
    (skills_root / "packed" / "references").symlink_to(
        outside_dir, target_is_directory=True
    )

    with pytest.raises(SkillResourceError, match="escapes|symlink|unsafe"):
        load_skill("packed", tmp_path)


def test_all_metadata_projection_covers_every_skill_without_bodies(
    tmp_path: Path,
) -> None:
    from harpia.skills.loader import SkillLoader

    skills_root = _write_registry(
        tmp_path,
        [
            _entry("identity-skill", classification="identity", activations=["role"]),
            _entry(
                "python-skill",
                classification="definition",
                activations=["approved-plan"],
                applies_to=[{"entity": "python"}],
                dependencies=["identity-skill"],
            ),
        ],
    )
    _write_skill(
        skills_root,
        "identity-skill",
        "---\nname: identity-skill\ndescription: Identity summary.\n"
        "---\n\nSECRET BODY\n",
    )
    _write_skill(
        skills_root,
        "python-skill",
        "---\nname: python-skill\ndescription: Python summary.\n---\n\nSECRET BODY\n",
    )

    summaries = SkillLoader(tmp_path).list_all_metadata()

    assert [item.id for item in summaries] == ["identity-skill", "python-skill"]
    assert summaries[0].name == "identity-skill"
    assert summaries[0].description == "Identity summary."
    assert summaries[0].classification == "identity"
    assert summaries[0].activations == ("role",)
    assert summaries[0].applies_to == ()
    assert summaries[1].classification == "definition"
    assert [selector.entity for selector in summaries[1].applies_to] == ["python"]
    assert summaries[1].dependencies == ("identity-skill",)
    assert summaries[1].conflicts == ()
    assert all("SECRET BODY" not in repr(item) for item in summaries)
    assert not hasattr(summaries[0], "body")


def test_production_registry_metadata_projection_is_complete() -> None:
    from harpia.skills.loader import SkillLoader

    registry = load_skill_registry(ROOT)
    summaries = SkillLoader(ROOT).list_all_metadata()

    assert len(summaries) == len(registry.skills) == 86
    assert [item.id for item in summaries] == [entry.id for entry in registry.skills]
    by_id = {item.id: item for item in summaries}
    assert [s.entity for s in by_id["python"].applies_to] == ["python"]
    relational = by_id["relational-data-modeling"].applies_to[0]
    assert relational.category == "storage"
    assert relational.data_category == "relational"
    assert relational.entity is None
    assert by_id["document-data-modeling"].applies_to[0].data_category == "document"
    assert by_id["server-rendered"].applies_to == ()
    assert by_id["redis"].applies_to[0].entity == "redis"

    contextual_ids = [
        item.id for item in summaries if item.classification == "contextual"
    ]
    assert contextual_ids == [
        "fastmcp-development",
        "api-contract-change",
        "api-service-development",
        "background-worker-development",
        "cli-application-development",
        "parallel-worktree-orchestration",
        "performance-investigation",
        "playwright-browser-testing",
        "angular-ssr",
        "vue-ssr",
        "queue-processing",
        "schema-migration-change",
        "security-sensitive-change",
        "verification",
        "visual-regression-testing",
    ]
    assert len(contextual_ids) == 15
    assert by_id["task-authoring"].classification == "definition"
    assert by_id["angular-ssr"].classification == "contextual"
    assert by_id["angular-ssr"].applies_to == ()
    assert by_id["vue-ssr"].classification == "contextual"
    assert by_id["vue-ssr"].applies_to == ()
    for definition_id in (
        "kotlin",
        "ktor",
        "typescript",
        "angular",
        "go",
        "fastapi",
        "vue",
        "rust",
        "axum",
    ):
        assert by_id[definition_id].classification == "definition"
        assert [s.entity for s in by_id[definition_id].applies_to] == [definition_id]

    searched = SkillLoader(ROOT).list_contextual_metadata(["angular"])
    assert [item.id for item in searched] == ["angular-ssr"]

    searched = SkillLoader(ROOT).list_contextual_metadata(["vue"])
    assert [item.id for item in searched] == ["vue-ssr"]
