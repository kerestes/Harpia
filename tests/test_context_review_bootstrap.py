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
    discovery = (
        ROOT / "libraries/skills/project-discovery/SKILL.md"
    ).read_text(encoding="utf-8")

    for source in (planner, adopter):
        assert "context-reviewer" in source
        assert "explicit context-bootstrap prompt" in source
        assert "independent" in source.lower()
        assert "read-only" in source.lower()
        # The handoff protocol is single-sourced in the owning skill;
        # neither agent embeds its own copy of the canonical prompt.
        assert "project-discovery" in source
        assert (
            "Bootstrap or refresh the initial Harpia context for project"
            not in source
        )
    assert "Bootstrap or refresh the initial Harpia context for project" in discovery
    assert "Context-reviewer handoff protocol" in discovery
    assert "architect" in planner
    assert "architect" in adopter
    assert "adopter" not in planner
    assert "planner" not in adopter


def test_architect_reviewer_model_launch_contract_clauses() -> None:
    # QA-001 (task 013): every launch-contract clause must stay present in
    # the architect text as a regression guard against contract slimming.
    architect = " ".join(
        _body(ROOT / "libraries/agents/architect.md").split()
    )

    # MCP-first: live resolution is the single launch-time source of truth.
    assert "single launch-time source of truth" in architect
    assert "resolve_reviewer_models" in architect
    assert "immediately before launching" in architect
    # Session reuse / new-session re-resolution.
    assert "reused within the same session" in architect
    assert "a new session resolves again" in architect
    # None-default call with requested/attested recording.
    assert "harness default call (no explicit model)" in architect
    assert "recording requested as none and attested as" in architect
    # Requested-vs-attested discipline and no cross-family claim.
    assert "Record the requested assignment" in architect
    assert "record the attested model only where" in architect
    assert "requested but unattested" in architect
    assert "No cross-family diversity claim may be made from launch" in architect
    # Session-failure procedure: disclose, never fabricate, relaunch or
    # record missing with the operator informed.
    assert "cannot complete its MCP submission" in architect
    assert "never fabricate its submission or attest its model" in architect
    assert "relaunch the same declared participant explicitly" in architect
    assert "record the review as missing with the operator informed" in architect
    # QA013-003: full clause-to-subject binding, not fragments alone. A
    # subject-swapping edit that preserves the fragments above must fail.
    assert (
        "Resolve through that function immediately before launching the pair "
        "in a new session, and pass the resolved model explicitly for each "
        "reviewer instead of relying on the session default or on a "
        "materialized field" in architect
    )
    assert (
        "The resolution may be reused within the same session" in architect
    )
    assert "a new session resolves again before launching" in architect
    assert (
        "launch each reviewer with the harness default call (no explicit "
        "model), recording requested as none and attested as "
        "unattested/default" in architect
    )
    assert (
        "either relaunch the same declared participant explicitly (reusing "
        "the session resolution) or record the review as missing with the "
        "operator informed" in architect
    )


def test_architect_gate_and_explorer_lists_match_registry() -> None:
    # QA013-004: the canonical architect prose lists must stay in lockstep
    # with the registry instead of drifting silently.
    import yaml

    raw = (ROOT / "libraries/agents/architect.md").read_text(encoding="utf-8")
    hierarchy = raw.split("## Agent hierarchy and availability", 1)[1].split(
        "## Optional gates", 1
    )[0]
    optional = raw.split("## Optional gates", 1)[1].split(
        "## Deviation report", 1
    )[0]
    registry = yaml.safe_load(
        (ROOT / "libraries/agents/registry.yml").read_text(encoding="utf-8")
    )
    gate_ids = {
        entry["id"] for entry in registry["agents"] if entry["exposure"] == "gate"
    }
    assert gate_ids
    for gate_id in gate_ids:
        assert f"`{gate_id}`" in optional, gate_id
    for explorer_id in ("feasibility-tester", "solution-explorer", "screen-explorer"):
        assert f"`{explorer_id}`" in hierarchy, explorer_id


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
    # Command-recognition anchors in architect.md must survive future slimming:
    # semantic intent classes for canonical-cycle launch, final open-question
    # analysis, complete-report requests, and direct Harpia MCP calls.
    assert "never an exhaustive whitelist" in architect
    assert "launch the canonical cycle" in architect
    assert "are there any open questions remaining?" in architect
    assert "any open questions left?" in architect
    assert "show me the complete report" in architect
    assert "call Harpia MCP" in architect
    assert "resume_findings" in architect
