import tomllib
from pathlib import Path

import yaml

from harpia.agents.materialization import (
    plan_adopter_materialization,
    plan_reviewer_materialization,
)


def _frontmatter(content: str) -> dict[str, object]:
    return yaml.safe_load(content.split("---", 2)[1])


def test_reviewer_contracts_are_equivalent_but_textually_distinct() -> None:
    resources = [
        Path("libraries/agents/reviewer.md").read_text(encoding="utf-8"),
        Path("libraries/agents/reviewer-2.md").read_text(encoding="utf-8"),
    ]
    required_any = (
        ("active `.harpia/tasks/current.md`", "`.harpia/tasks/current.md`"),
        ("acceptance criteria",),
        ("relevant context", "applicable context"),
        ("read-only",),
        ("objective findings", "objective evidence"),
        (
            "Critical, High, Medium, Low, or Informational",
            "Critical, High, Medium, Low, or Informational.",
        ),
    )
    assert all(
        all(
            any(marker in resource for marker in alternatives)
            for alternatives in required_any
        )
        for resource in resources
    )
    assert resources[0] != resources[1]


def test_reviewer_materialization_uses_native_formats_and_model_order(
    tmp_path: Path,
) -> None:
    for harness, suffix in (
        ("OpenCode", ".md"),
        ("Codex", ".toml"),
        ("Claude Code", ".md"),
    ):
        plan = plan_reviewer_materialization(tmp_path, harness, ("first", "second"))
        assert len(plan.files) == 2
        assert plan.files[0].path.name == f"reviewer{suffix}"
        assert plan.files[1].path.name == f"reviewer-2{suffix}"
        if harness == "Codex":
            first = tomllib.loads(plan.files[0].content)
            second = tomllib.loads(plan.files[1].content)
            assert first["model"] == "first"
            assert second["model"] == "second"
            assert "developer_instructions" in first
            assert "instructions" not in first
        else:
            first = _frontmatter(plan.files[0].content)
            second = _frontmatter(plan.files[1].content)
            assert first["model"] == "first"
            assert second["model"] == "second"
            if harness == "OpenCode":
                assert first["mode"] == "subagent"
                assert "description" in first
            else:
                assert first["name"] == "reviewer"
                assert "description" in first


def test_project_models_take_precedence_over_installation_models(
    tmp_path: Path,
) -> None:
    plan = plan_reviewer_materialization(
        tmp_path, "OpenCode", ("project",), ("installation",)
    )
    assert all(_frontmatter(item.content)["model"] == "project" for item in plan.files)


def test_one_model_is_distributed_to_both_reviewers(tmp_path: Path) -> None:
    plan = plan_reviewer_materialization(tmp_path, "Claude Code", ("one",))
    assert all(_frontmatter(item.content)["model"] == "one" for item in plan.files)


def test_yaml_model_identifiers_remain_strings_in_native_frontmatter(
    tmp_path: Path,
) -> None:
    for harness in ("OpenCode", "Claude Code"):
        for value in ("true", "null", "[foo]", "{foo: bar}"):
            root = tmp_path / harness.replace(" ", "-") / value.replace(" ", "-")
            root.mkdir(parents=True)
            plan = plan_reviewer_materialization(root, harness, (value,))
            assert all(
                _frontmatter(item.content)["model"] == value for item in plan.files
            )


def test_model_is_omitted_from_every_native_format_when_sources_are_empty(
    tmp_path: Path,
) -> None:
    for harness in ("OpenCode", "Codex", "Claude Code"):
        root = tmp_path / harness.replace(" ", "-")
        root.mkdir()
        plan = plan_reviewer_materialization(root, harness)
        for item in plan.files:
            document = (
                tomllib.loads(item.content)
                if harness == "Codex"
                else _frontmatter(item.content)
            )
            assert "model" not in document


def test_existing_reviewer_files_and_symlinks_are_preserved(tmp_path: Path) -> None:
    agents = tmp_path / ".opencode" / "agents"
    agents.mkdir(parents=True)
    existing = agents / "reviewer.md"
    existing.write_text("existing", encoding="utf-8")
    target = tmp_path / "target.md"
    target.write_text("target", encoding="utf-8")
    link = agents / "reviewer-2.md"
    link.symlink_to(target)

    plan = plan_reviewer_materialization(tmp_path, "OpenCode", ("model",))

    assert plan.files == ()
    assert existing.read_text(encoding="utf-8") == "existing"
    assert link.is_symlink()
    assert set(plan.preserved) == {existing, link}


def test_adopter_placeholder_is_selectable_and_parseable_in_all_native_formats(
    tmp_path: Path,
) -> None:
    for harness, suffix in (
        ("OpenCode", ".md"),
        ("Codex", ".toml"),
        ("Claude Code", ".md"),
    ):
        plan = plan_adopter_materialization(tmp_path, harness)
        assert len(plan.files) == 1
        artifact = plan.files[0]
        assert artifact.path.name == f"adopter{suffix}"
        assert "adoption are not implemented" in artifact.content.lower()
        if harness == "Codex":
            native = tomllib.loads(artifact.content)
            assert native["name"] == "adopter"
            assert "scan files" in native["developer_instructions"]
        else:
            metadata = _frontmatter(artifact.content)
            assert metadata.get("name", "adopter") == "adopter"
            assert "does not scan files" in artifact.content
