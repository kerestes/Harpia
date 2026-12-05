from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _body(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    return source.split("---", 2)[2].strip()


def test_context_reviewer_supports_bootstrap_without_existing_index() -> None:
    agent = _body(ROOT / "libraries/agents/context-reviewer.md")
    review = (ROOT / "libraries/skills/context-review/SKILL.md").read_text(
        encoding="utf-8"
    )
    maintenance = (
        ROOT / "libraries/skills/context-maintenance/SKILL.md"
    ).read_text(encoding="utf-8")

    assert "Do not require an index to exist" in agent
    assert "Bootstrap mode" in agent
    assert "Bootstrap when maintained context is absent" in review
    assert "create the initial core documents and index" in maintenance
    assert "remove the bootstrap marker" in maintenance
    assert "native harness output is denied by this role" in agent.lower()


def test_onboarding_agents_handoff_and_request_independent_context_reviews() -> None:
    planner = _body(ROOT / "libraries/agents/planner.md")
    adopter = _body(ROOT / "libraries/agents/adopter.md")

    for source in (planner, adopter):
        assert "context-reviewer" in source
        assert "explicit context-bootstrap prompt" in source
        assert "independent" in source.lower()
        assert "read-only" in source.lower()
    assert "architect" in planner
    assert "architect" in adopter
    assert "adopter" not in planner
    assert "planner" not in adopter


def test_adopter_metadata_matches_registry_and_shares_discovery_skill() -> None:
    agent_source = (ROOT / "libraries/agents/adopter.md").read_text(encoding="utf-8")
    registry = yaml.safe_load(
        (ROOT / "libraries/agents/registry.yml").read_text(encoding="utf-8")
    )
    skills = yaml.safe_load(
        (ROOT / "libraries/skills/registry.yml").read_text(encoding="utf-8")
    )
    frontmatter = yaml.safe_load(agent_source.split("---", 2)[1])
    adopter = next(item for item in registry["agents"] if item["id"] == "adopter")
    discovery = next(
        item for item in skills["skills"] if item["id"] == "project-discovery"
    )

    assert adopter["skills"] == ["project-discovery"]
    assert frontmatter["skills"] == adopter["skills"]
    assert adopter["permission_profile"] == "adopter"
    assert discovery["classification"] == "definition"
    assert "role" in discovery["activations"]


def test_initial_context_index_signals_bootstrap() -> None:
    index = (
        ROOT / "templates/project/.harpia/context/index.md"
    ).read_text(encoding="utf-8")
    assert "<!-- harpia-context-bootstrap: pending -->" in index
