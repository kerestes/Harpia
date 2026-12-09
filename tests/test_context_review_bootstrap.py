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


def test_objectives_is_a_core_document_in_bootstrap_contracts() -> None:
    agent = _body(ROOT / "libraries/agents/context-reviewer.md")
    maintenance = (
        ROOT / "libraries/skills/context-maintenance/SKILL.md"
    ).read_text(encoding="utf-8")
    review = (ROOT / "libraries/skills/context-review/SKILL.md").read_text(
        encoding="utf-8"
    )
    index = (
        ROOT / "templates/project/.harpia/context/index.md"
    ).read_text(encoding="utf-8")
    objectives = (
        ROOT / "templates/project/.harpia/context/objectives.md"
    ).read_text(encoding="utf-8")

    for source in (agent, maintenance, review):
        assert "objectives.md" in source
    assert "preserve `objectives.md` as operator intent" in agent.lower()
    assert "preserve `objectives.md` as operator intent" in maintenance.lower()
    assert "never invent" in agent.lower()
    assert "never invent" in maintenance.lower()
    objective_rows = [
        line for line in index.splitlines() if line.startswith("| `objectives.md` |")
    ]
    assert len(objective_rows) == 2
    assert sum("Core" in row for row in objective_rows) == 1
    assert index.index(objective_rows[0]) < index.index("## Conditional")
    assert "unverified starter" in objectives.lower()
    assert "secret" in objectives.lower()
    assert "`objectives.md`, a core document, from the confirmed brief" in " ".join(
        agent.split()
    )
    assert (
        "`objectives.md` as a core document filled from the confirmed brief"
        in " ".join(maintenance.split())
    )
    architect = " ".join(
        _body(ROOT / "libraries/agents/architect.md").split()
    )
    assert (
        "pass the resolved model explicitly for each reviewer "
        "instead of relying on the session default" in architect
    )
    assert (
        "disclose that limitation rather than claiming cross-family diversity"
        in architect
    )
