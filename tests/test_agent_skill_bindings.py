from pathlib import Path

import pytest
import yaml

from harpia.agents.loader import (
    AgentLoader,
    AgentRegistryError,
    AgentResourceError,
    load_agent_registry,
)
from harpia.agents.planning import resolve_agent_plan
from harpia.permissions import build_effective_permission_plan
from harpia.skills.loader import load_skill_registry

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_ROLE_SKILLS = {
    "adopter": ["project-discovery"],
    "planner": ["project-discovery"],
    "architect": [
        "project-governance",
        "software-architecture",
        "backend-architecture",
        "frontend-architecture",
        "safe-scaffolding",
        "task-authoring",
    ],
    "feasibility-tester": ["project-governance", "concept-testing"],
    "solution-explorer": ["project-governance", "solution-exploration"],
    "screen-explorer": ["project-governance", "visual-exploration"],
    "vibe-coder": ["project-governance", "testing-strategy"],
    "backend-developer": [
        "project-governance",
        "test-driven-development",
        "backend-development",
        "backend-architecture",
        "backend-api-contracts",
        "backend-validation-and-errors",
        "testing-strategy",
    ],
    "frontend-developer": [
        "project-governance",
        "test-driven-development",
        "frontend-development",
        "frontend-architecture",
        "frontend-api-integration",
        "frontend-accessibility",
        "frontend-testing",
        "testing-strategy",
        "frontend-ssr-csr-hybrid",
    ],
    "database-specialist": [
        "project-governance",
        "test-driven-development",
        "persistence-testing",
        "testing-strategy",
        "schema-migrations",
        "transactions-and-concurrency",
    ],
    "design-specialist": [
        "project-governance",
        "design-specialist",
        "frontend-accessibility",
    ],
    "reviewer": ["project-governance", "review-contract"],
    "reviewer-2": ["project-governance", "review-contract"],
    "http-api-reviewer": ["project-governance", "backend-api-contracts"],
    "mcp-protocol-reviewer": [
        "project-governance",
        "mcp-review",
    ],
    "dba-reviewer": [
        "project-governance",
        "database-review",
        "schema-migrations",
    ],
    "screen-design-reviewer": [
        "project-governance",
        "design-review",
        "frontend-accessibility",
    ],
    "system-design-reviewer": [
        "project-governance",
        "software-architecture",
        "backend-architecture",
    ],
    "qa-regression-reviewer": ["project-governance", "qa-gate", "testing-strategy"],
    "auth-and-secrets-reviewer": ["project-governance", "security-review"],
    "cli-reviewer": ["project-governance", "testing-strategy"],
    "performance-reviewer": ["project-governance", "testing-strategy"],
    "concurrency-reviewer": [
        "project-governance",
        "transactions-and-concurrency",
        "backend-architecture",
    ],
    "observability-reviewer": ["project-governance", "security-review"],
    "filesystem-reviewer": [
        "project-governance",
        "safe-scaffolding",
        "security-review",
    ],
    "security-reviewer": ["project-governance", "security-review"],
    "context-reviewer": [
        "project-governance",
        "context-review",
        "context-maintenance",
    ],
}


def _skill_entry(skill_id: str) -> dict[str, object]:
    return {
        "id": skill_id,
        "source": f"{skill_id}/SKILL.md",
        "classification": "identity",
        "activations": ["role"],
        "applies_to": [],
        "references": [],
        "dependencies": [],
        "conflicts": [],
    }


def _write_minimal_resources(
    root: Path,
    *,
    agent_skills: list[str],
    skill_entries: list[dict[str, object]] | None = None,
) -> None:
    agents = root / "libraries" / "agents"
    skills = root / "libraries" / "skills"
    agents.mkdir(parents=True)
    skills.mkdir(parents=True)
    (agents / "registry.yml").write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "agents": [
                    {
                        "id": "sample-agent",
                        "source": "sample-agent.md",
                        "exposure": "delegated",
                        "role": "backend-developer",
                        "permission_profile": "implementation",
                        "skills": agent_skills,
                    }
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (agents / "sample-agent.md").write_text(
        "---\n"
        "id: sample-agent\n"
        "description: Sample agent.\n"
        "exposure: delegated\n"
        "role: backend-developer\n"
        "permission_profile: implementation\n"
        f"skills: {agent_skills!r}\n"
        "---\n\n# Sample agent\n",
        encoding="utf-8",
    )
    entries = skill_entries or [_skill_entry(skill_id) for skill_id in agent_skills]
    (skills / "registry.yml").write_text(
        yaml.safe_dump({"schema_version": 2, "skills": entries}, sort_keys=False),
        encoding="utf-8",
    )
    for entry in entries:
        skill_id = str(entry["id"])
        path = skills / skill_id / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\nname: {skill_id}\ndescription: Sample skill.\n---\n\n# {skill_id}\n",
            encoding="utf-8",
        )


def test_every_registered_role_has_the_approved_deterministic_skill_mapping() -> None:
    registry = load_agent_registry(ROOT)

    assert {entry.id for entry in registry.agents} == set(EXPECTED_ROLE_SKILLS)
    for entry in registry.agents:
        assert entry.skills == EXPECTED_ROLE_SKILLS[entry.id]
        loaded = AgentLoader(ROOT).load(entry.id)
        assert [skill.metadata.name for skill in loaded.skills] == entry.skills


def test_role_bindings_use_identity_or_role_definition_skills_only() -> None:
    agents = load_agent_registry(ROOT)
    skills = load_skill_registry(ROOT)

    for agent in agents.agents:
        assert len(agent.skills) == len(set(agent.skills))
        for skill_id in agent.skills:
            skill = skills.by_id(skill_id)
            assert skill.classification in {"identity", "definition"}
            assert "role" in skill.activations
            assert "task" not in skill.activations


def test_context_reviewer_orders_review_before_role_level_maintenance() -> None:
    agents = load_agent_registry(ROOT)
    skills = load_skill_registry(ROOT)
    reviewer = agents.by_id("context-reviewer")

    assert reviewer.skills == [
        "project-governance",
        "context-review",
        "context-maintenance",
    ]
    review = skills.by_id("context-review")
    maintenance = skills.by_id("context-maintenance")
    assert review.classification == "identity"
    assert review.activations == ["role"]
    assert maintenance.classification == "definition"
    assert maintenance.activations == ["role"]



def test_generic_database_role_excludes_mutually_exclusive_storage_families() -> None:
    registry = load_agent_registry(ROOT)
    skills = load_skill_registry(ROOT)
    database_entry = registry.by_id("database-specialist")
    loaded = AgentLoader(ROOT).load("database-specialist")

    storage_families = {"relational-data-modeling", "document-data-modeling"}
    assert storage_families.isdisjoint(database_entry.skills)
    assert storage_families.isdisjoint(
        skill.metadata.name for skill in loaded.skills
    )
    for skill_id in storage_families:
        skill = skills.by_id(skill_id)
        assert skill.classification == "definition"
        assert skill.activations == ["approved-plan"]


def test_agent_frontmatter_matches_registry_skill_bindings() -> None:
    registry = load_agent_registry(ROOT)
    loader = AgentLoader(ROOT)

    for entry in registry.agents:
        loaded = loader.load(entry.id)
        assert loaded.metadata.skills == entry.skills
        assert loaded.metadata.id == entry.id


def test_unknown_agent_skill_reference_fails_closed(tmp_path: Path) -> None:
    _write_minimal_resources(
        tmp_path,
        agent_skills=["missing-skill"],
        skill_entries=[_skill_entry("other-skill")],
    )

    with pytest.raises(AgentRegistryError, match="Unknown agent skill"):
        load_agent_registry(tmp_path)


def test_duplicate_agent_skill_binding_fails_closed(tmp_path: Path) -> None:
    _write_minimal_resources(tmp_path, agent_skills=["sample-skill", "sample-skill"])

    with pytest.raises(AgentRegistryError, match="duplicate skill bindings"):
        load_agent_registry(tmp_path)


def test_contextual_or_non_role_skill_cannot_be_an_agent_binding(
    tmp_path: Path,
) -> None:
    _write_minimal_resources(
        tmp_path,
        agent_skills=["contextual-skill"],
        skill_entries=[
            {
                **_skill_entry("contextual-skill"),
                "classification": "contextual",
                "activations": ["task"],
            }
        ],
    )

    with pytest.raises(AgentRegistryError, match="not compatible with agent role"):
        load_agent_registry(tmp_path)


def test_skill_bindings_do_not_change_effective_permission_plan() -> None:
    registry = load_agent_registry(ROOT)

    for entry in registry.agents:
        resolved = resolve_agent_plan(entry.id, resource_root=ROOT)
        baseline = build_effective_permission_plan(entry.permission_profile)
        assert resolved.permissions == baseline

    for role in (
        "reviewer",
        "reviewer-2",
        "http-api-reviewer",
        "mcp-protocol-reviewer",
        "dba-reviewer",
        "screen-design-reviewer",
        "system-design-reviewer",
        "qa-regression-reviewer",
        "auth-and-secrets-reviewer",
        "cli-reviewer",
        "performance-reviewer",
        "concurrency-reviewer",
        "observability-reviewer",
        "filesystem-reviewer",
        "security-reviewer",
    ):
        plan = resolve_agent_plan(role, resource_root=ROOT).permissions
        assert plan.can_write("src/application.py")


def test_unknown_selected_agent_remains_fail_closed() -> None:
    with pytest.raises(AgentResourceError, match="Unknown agent ID"):
        AgentLoader(ROOT).load("unknown-agent")
