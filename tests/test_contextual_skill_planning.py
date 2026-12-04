"""Tests for the explicit contextual task-skill boundary."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from harpia.skills import (
    ContextualSkillSelection,
    ContextualSkillSelectionError,
    InvocationSkillSelection,
    VerificationSkillSelection,
    resolve_contextual_skills,
    resolve_invocation_skills,
    resolve_verification_skills,
)

ROOT = Path(__file__).resolve().parents[1]


def _entry(
    skill_id: str,
    *,
    compatible_roles: list[str] | None = None,
    dependencies: list[str] | None = None,
    conflicts: list[str] | None = None,
    classification: str = "contextual",
    activations: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": skill_id,
        "source": f"{skill_id}/SKILL.md",
        "classification": classification,
        "activations": activations or ["task"],
        "compatible_roles": compatible_roles or [],
        "references": [],
        "dependencies": dependencies or [],
        "conflicts": conflicts or [],
    }


def _write_resources(root: Path, entries: list[dict[str, object]]) -> None:
    skills_root = root / "libraries" / "skills"
    skills_root.mkdir(parents=True)
    (skills_root / "registry.yml").write_text(
        yaml.safe_dump({"schema_version": 1, "skills": entries}, sort_keys=False),
        encoding="utf-8",
    )
    for entry in entries:
        skill_id = str(entry["id"])
        path = skills_root / skill_id / "SKILL.md"
        path.parent.mkdir()
        path.write_text(
            f"---\nname: {skill_id}\n"
            f"description: Contextual skill.\n---\n\n# {skill_id}\n",
            encoding="utf-8",
        )


def test_valid_selection_resolves_only_explicit_contextual_task_skills() -> None:
    selection = ContextualSkillSelection(
        role="backend-developer", skill_ids=["api-contract-change"]
    )

    resolved = resolve_contextual_skills(selection, resource_root=ROOT)

    assert resolved.skill_ids == ("api-contract-change",)
    assert [skill.metadata.name for skill in resolved.skills] == [
        "api-contract-change"
    ]
    assert all(skill.entry.classification == "contextual" for skill in resolved.skills)


def test_database_migration_and_transaction_skills_are_selectable_by_any_role() -> None:
    skill_ids = ["schema-migrations", "schema-migration-change",
                 "transactions-and-concurrency"]

    for role in ("architect", "database-specialist", "backend-developer"):
        resolved = resolve_contextual_skills(
            ContextualSkillSelection(role=role, skill_ids=skill_ids),
            resource_root=ROOT,
        )

        assert resolved.skill_ids == tuple(skill_ids)
        assert [skill.metadata.name for skill in resolved.skills] == skill_ids
        assert all(
            skill.entry.classification == "contextual" for skill in resolved.skills
        )
        assert all(not skill.entry.compatible_roles for skill in resolved.skills)


def test_fastmcp_implementation_skill_is_selectable_by_implementing_roles() -> None:
    for role in ("architect", "backend-developer"):
        resolved = resolve_contextual_skills(
            ContextualSkillSelection(
                role=role, skill_ids=["fastmcp-development"]
            ),
            resource_root=ROOT,
        )

        assert resolved.skill_ids == ("fastmcp-development",)
        assert resolved.skills[0].entry.classification == "contextual"


def test_new_contextual_stubs_and_playwright_have_approved_role_compatibility() -> None:
    for skill_id in (
        "api-service-development",
        "cli-application-development",
        "background-worker-development",
    ):
        resolved = resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer", skill_ids=[skill_id]
            ),
            resource_root=ROOT,
        )
        assert resolved.skill_ids == (skill_id,)

    for role in (
        "frontend-developer",
        "design-specialist",
        "design-reviewer",
        "reviewer",
        "reviewer-2",
    ):
        resolved = resolve_contextual_skills(
            ContextualSkillSelection(
                role=role, skill_ids=["playwright-browser-testing"]
            ),
            resource_root=ROOT,
        )
        assert resolved.skill_ids == ("playwright-browser-testing",)

    with pytest.raises(ContextualSkillSelectionError, match="not compatible"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="security-reviewer", skill_ids=["playwright-browser-testing"]
            ),
            resource_root=ROOT,
        )


def test_empty_compatible_roles_are_universal_and_nonempty_roles_are_explicit(
    tmp_path: Path,
) -> None:
    _write_resources(
        tmp_path,
        [
            _entry("universal"),
            _entry("backend-only", compatible_roles=["backend-developer"]),
        ],
    )

    universal = resolve_contextual_skills(
        ContextualSkillSelection(role="unregistered-role", skill_ids=["universal"]),
        resource_root=tmp_path,
    )
    assert universal.skill_ids == ("universal",)

    with pytest.raises(ContextualSkillSelectionError, match="not compatible"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="frontend-developer", skill_ids=["backend-only"]
            ),
            resource_root=tmp_path,
        )


def test_dependencies_must_be_explicit_and_conflicts_fail_closed(
    tmp_path: Path,
) -> None:
    _write_resources(
        tmp_path,
        [
            _entry("needs-base", dependencies=["base"]),
            _entry("base"),
            _entry("conflicting", conflicts=["base"]),
        ],
    )

    with pytest.raises(ContextualSkillSelectionError, match="unresolved dependency"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer", skill_ids=["needs-base"]
            ),
            resource_root=tmp_path,
        )

    resolved = resolve_contextual_skills(
        ContextualSkillSelection(
            role="backend-developer", skill_ids=["needs-base", "base"]
        ),
        resource_root=tmp_path,
    )
    assert resolved.skill_ids == ("needs-base", "base")

    with pytest.raises(ContextualSkillSelectionError, match="conflict"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer",
                skill_ids=["needs-base", "base", "conflicting"],
            ),
            resource_root=tmp_path,
        )


def test_unresolved_registry_dependency_fails_closed(tmp_path: Path) -> None:
    _write_resources(
        tmp_path,
        [_entry("broken", dependencies=["not-registered"])],
    )

    with pytest.raises(
        ContextualSkillSelectionError, match="Invalid contextual skill registry"
    ):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer", skill_ids=["broken"]
            ),
            resource_root=tmp_path,
        )


def test_free_form_descriptions_candidates_and_aliases_are_rejected() -> None:
    with pytest.raises(ValidationError):
        ContextualSkillSelection(
            role="backend-developer", skill_ids=["Apply API contract changes"]
        )
    with pytest.raises(ValidationError):
        ContextualSkillSelection(
            role="backend-developer",
            skill_ids=["api-contract-change"],
            description="select the suitable skill",  # type: ignore[call-arg]
        )
    with pytest.raises(ValidationError):
        ContextualSkillSelection(
            role="backend-developer",
            skill_ids=["api-contract-change"],
            candidates=["api-contract-change"],  # type: ignore[call-arg]
        )
    with pytest.raises(ContextualSkillSelectionError, match="Unknown skill ID"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer", skill_ids=["api-contract"]
            ),
            resource_root=ROOT,
        )


def test_unknown_identity_definition_and_missing_resources_fail_closed(
    tmp_path: Path,
) -> None:
    _write_resources(
        tmp_path,
        [
            _entry("identity", classification="identity", activations=["role"]),
            _entry(
                "definition", classification="definition", activations=["approved-plan"]
            ),
            _entry("missing"),
        ],
    )
    (tmp_path / "libraries/skills/missing/SKILL.md").unlink()

    for skill_id, message in (
        ("unknown", "Unknown skill ID"),
        ("identity", "not contextual"),
        ("definition", "not contextual"),
        ("missing", "resource"),
    ):
        with pytest.raises(ContextualSkillSelectionError, match=message):
            resolve_contextual_skills(
                ContextualSkillSelection(
                    role="backend-developer", skill_ids=[skill_id]
                ),
                resource_root=tmp_path,
            )


def test_duplicate_contextual_skill_ids_are_rejected() -> None:
    with pytest.raises(ValidationError, match="duplicate"):
        ContextualSkillSelection(
            role="backend-developer",
            skill_ids=["api-contract-change", "api-contract-change"],
        )


def test_activation_boundaries_match_typed_task_invocation_and_verification_selections(
    tmp_path: Path,
) -> None:
    _write_resources(
        tmp_path,
        [
            _entry("task-only"),
            _entry("invocation-only", activations=["invocation"]),
            _entry("verification-only", activations=["verification"]),
        ],
    )

    assert resolve_contextual_skills(
        ContextualSkillSelection(role="backend-developer", skill_ids=["task-only"]),
        resource_root=tmp_path,
    ).skill_ids == ("task-only",)
    assert resolve_invocation_skills(
        InvocationSkillSelection(
            role="backend-developer", skill_ids=["invocation-only"]
        ),
        resource_root=tmp_path,
    ).skill_ids == ("invocation-only",)
    assert resolve_verification_skills(
        VerificationSkillSelection(
            role="backend-developer", skill_ids=["verification-only"]
        ),
        resource_root=tmp_path,
    ).skill_ids == ("verification-only",)

    with pytest.raises(ContextualSkillSelectionError, match="task-activatable"):
        resolve_contextual_skills(
            ContextualSkillSelection(
                role="backend-developer", skill_ids=["invocation-only"]
            ),
            resource_root=tmp_path,
        )
    with pytest.raises(ContextualSkillSelectionError, match="invocation-activatable"):
        resolve_invocation_skills(
            InvocationSkillSelection(
                role="backend-developer", skill_ids=["task-only"]
            ),
            resource_root=tmp_path,
        )
    with pytest.raises(ContextualSkillSelectionError, match="verification-activatable"):
        resolve_verification_skills(
            VerificationSkillSelection(
                role="backend-developer", skill_ids=["task-only"]
            ),
            resource_root=tmp_path,
        )

    with pytest.raises(ContextualSkillSelectionError, match="typed"):
        resolve_contextual_skills(
            InvocationSkillSelection(
                role="backend-developer", skill_ids=["invocation-only"]
            ),
            resource_root=tmp_path,
        )  # type: ignore[arg-type]
