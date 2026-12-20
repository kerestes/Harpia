from pathlib import Path

import pytest

from harpia.agents.loader import (
    AgentRegistryError,
    AgentResourceError,
    load_agent,
    load_agent_registry,
)

ROOT = Path(__file__).resolve().parents[1]


def test_registry_loads_all_general_agents_and_metadata() -> None:
    registry = load_agent_registry(ROOT)

    assert registry.schema_version == 1
    assert {entry.id for entry in registry.agents} == {
        "adopter",
        "planner",
        "architect",
        "feasibility-tester",
        "solution-explorer",
        "screen-explorer",
        "vibe-coder",
        "backend-developer",
        "frontend-developer",
        "database-specialist",
        "design-specialist",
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
        "context-reviewer",
    }
    assert registry.by_id("architect").exposure == "user-facing"
    assert registry.by_id("feasibility-tester").exposure == "user-facing"
    assert registry.by_id("solution-explorer").exposure == "user-facing"
    assert registry.by_id("screen-explorer").exposure == "user-facing"
    assert registry.by_id("vibe-coder").exposure == "user-facing"
    assert registry.by_id("planner").exposure == "delegated"
    assert registry.by_id("planner").permission_profile == "architect"
    assert registry.by_id("reviewer").permission_profile == "read_only_review"
    assert registry.by_id("context-reviewer").permission_profile == "context_review"
    assert all(entry.skills for entry in registry.agents)
    assert registry.by_id("adopter").permission_profile == "adopter"
    assert registry.by_id("adopter").skills == ["project-discovery"]


def test_loader_resolves_only_selected_agent_and_validates_frontmatter(
    tmp_path: Path,
) -> None:
    (tmp_path / "libraries/agents").mkdir(parents=True)
    (tmp_path / "libraries/agents/registry.yml").write_text(
        """schema_version: 1
agents:
  - id: sample-agent
    source: sample-agent.md
    exposure: delegated
    role: backend-developer
    permission_profile: implementation
    skills: []
""",
        encoding="utf-8",
    )
    (tmp_path / "libraries/agents/sample-agent.md").write_text(
        """---
id: sample-agent
description: A sample agent.
exposure: delegated
role: backend-developer
permission_profile: implementation
skills: []
---

# Sample agent
""",
        encoding="utf-8",
    )

    loaded = load_agent("sample-agent", tmp_path)
    assert loaded.metadata.id == "sample-agent"
    assert loaded.body.startswith("# Sample agent")


def test_registry_rejects_unknown_fields_and_unsafe_sources(tmp_path: Path) -> None:
    agents = tmp_path / "libraries/agents"
    agents.mkdir(parents=True)
    (agents / "registry.yml").write_text(
        """schema_version: 1
unexpected: true
agents: []
""",
        encoding="utf-8",
    )
    with pytest.raises(AgentRegistryError):
        load_agent_registry(tmp_path)

    (agents / "registry.yml").write_text(
        """schema_version: 1
agents:
  - id: unsafe
    source: ../outside.md
    exposure: delegated
    role: backend-developer
    permission_profile: implementation
    skills: []
""",
        encoding="utf-8",
    )
    with pytest.raises(AgentRegistryError):
        load_agent_registry(tmp_path)


def test_missing_selected_agent_fails_closed(tmp_path: Path) -> None:
    agents = tmp_path / "libraries/agents"
    agents.mkdir(parents=True)
    (agents / "registry.yml").write_text(
        """schema_version: 1
agents:
  - id: missing
    source: missing.md
    exposure: delegated
    role: backend-developer
    permission_profile: implementation
    skills: []
""",
        encoding="utf-8",
    )
    with pytest.raises(AgentResourceError):
        load_agent("missing", tmp_path)


def test_portable_architect_and_context_catalog_contracts() -> None:
    architect = (ROOT / "libraries/agents/architect.md").read_text(encoding="utf-8")
    reviewer = " ".join(
        (ROOT / "libraries/agents/context-reviewer.md")
        .read_text(encoding="utf-8")
        .split()
    )
    for index_path in (
        ROOT / ".harpia/context/index.md",
        ROOT / "templates/project/.harpia/context/index.md",
    ):
        index = index_path.read_text(encoding="utf-8")
        assert "| Path | Function | Creation condition | Status |" in index
        for candidate in (
            "architecture.md",
            "modules.md",
            "feature_map.md",
            "db.md",
            "data.md",
            "contracts.md",
            "integrations.md",
            "operations.md",
            "security.md",
            "observability.md",
            "testing.md",
            "design.md",
            "configuration.md",
            "workflows.md",
            "performance.md",
            "compatibility.md",
            "migrations.md",
            "glossary.md",
        ):
            assert f"`{candidate}`" in index
    assert "active repository, harness, and operator Git policy" in architect
    assert "On 2026-11-28" not in architect
    assert "may inspect and manage Git state" not in architect
    assert "Bootstrap mode" in reviewer
    assert "Refresh mode" in reviewer
    assert "context-review" in reviewer
    assert "context-maintenance" in reviewer


def test_context_reviewer_can_read_evidence_but_only_edit_context() -> None:
    reviewer = " ".join(
        (ROOT / "libraries/agents/context-reviewer.md")
        .read_text(encoding="utf-8")
        .split()
    )

    assert "Do not require an index to exist" in reviewer
    assert "inspect the repository read-only" in reviewer
    assert "evidence" in reviewer
    assert "Do not modify application code, tests" in reviewer
    assert "You may read relevant files in those areas as evidence." in reviewer
    assert "Do not review or modify application code" not in reviewer


def test_developer_resources_define_portable_tdd_and_scope_contracts() -> None:
    frontend = (ROOT / "libraries/agents/frontend-developer.md").read_text(
        encoding="utf-8"
    )
    backend = (ROOT / "libraries/agents/backend-developer.md").read_text(
        encoding="utf-8"
    )

    for resource in (frontend, backend):
        assert "active, authorized task" in resource
        assert "RED" in resource
        assert "GREEN" in resource
        assert "REFACTOR" in resource
        assert "blocker" in resource
        assert "terminal response" in resource
        assert "report file" in resource
        assert "Do not create or promote tasks" in resource
        assert "Do not invoke other agents" in resource
        assert "Do not commit, push, or deploy" in resource
        assert "Do not claim gates or checks that were not run" in resource

    assert "visual direction" in frontend
    for mechanism in (
        "HTTP",
        "signals",
        "services",
        "facades",
        "database",
        "migrations",
        "queues",
    ):
        assert mechanism in frontend + backend


def test_database_specialist_is_skill_ready_and_bounded() -> None:
    resource = (ROOT / "libraries/agents/database-specialist.md").read_text(
        encoding="utf-8"
    )
    for fragment in (
        "active `.harpia/tasks/current.md`",
        "storage family and concrete technology",
        "relational SQL",
        "document-oriented storage",
        "key-value/cache",
        "approved skill",
        "Stop and report a blocker",
        "schema and data-model changes",
        "migrations",
        "constraints",
        "consistency",
        "transactions",
        "concurrency",
        "indexes",
        "idempotency",
        "focused persistence tests",
        "RED",
        "GREEN",
        "REFACTOR",
        "test data isolated",
        "destructive operations",
        "dba-reviewer",
        "read-only gate",
        "schema-migrations",
        "transactions-and-concurrency",
        "rollback",
        "idempotent",
    ):
        assert fragment in resource
    assert "database-structured-specialist" not in resource
    assert "database-non-structured-specialist" not in resource


SPECIFIC_GATE_IDS = (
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
)


def test_portable_governance_gates_are_scoped_read_only_contracts() -> None:
    gate_ids = SPECIFIC_GATE_IDS
    registry = load_agent_registry(ROOT)
    assert registry.by_id("database-specialist").exposure == "delegated"
    assert registry.by_id("database-specialist").permission_profile == "implementation"
    for gate_id in gate_ids:
        entry = registry.by_id(gate_id)
        assert entry.exposure == "gate"
        assert entry.permission_profile == "read_only_review"
    assert {
        entry.id for entry in registry.agents if entry.exposure == "gate"
    } == set(SPECIFIC_GATE_IDS)
    assert "catalog-curator" not in {entry.id for entry in registry.agents}
    assert not (ROOT / "libraries/agents/catalog-curator.md").exists()
    for superseded in (
        "qa-engineer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    ):
        assert superseded not in {entry.id for entry in registry.agents}
    assert not (ROOT / "libraries/agents/data-reviewer.md").exists()
    assert not (ROOT / "libraries/agents/big-data-reviewer.md").exists()


def test_gate_roles_remain_ids_and_descriptions_are_descriptive() -> None:
    # Specific-13 palette (task 013): canonical gate IDs and the
    # identity-like registry ``role`` (== id, consumed by selection prefix
    # fallback, skill-plan role matching, and registry/frontmatter parity)
    # are kept for all thirteen gates. Descriptive labelling lives in the
    # agent ``description`` frontmatter and in select_gates question wording.
    expected_fragments = {
        "http-api-reviewer": "HTTP API gate",
        "mcp-protocol-reviewer": "MCP protocol gate",
        "dba-reviewer": "database administration gate",
        "screen-design-reviewer": "screen design gate",
        "system-design-reviewer": "system design gate",
        "qa-regression-reviewer": "QA regression gate",
        "auth-and-secrets-reviewer": "authentication and secrets gate",
        "cli-reviewer": "CLI gate",
        "performance-reviewer": "performance gate",
        "concurrency-reviewer": "concurrency gate",
        "observability-reviewer": "observability gate",
        "filesystem-reviewer": "filesystem gate",
        "security-reviewer": "security gate",
    }
    registry = load_agent_registry(ROOT)
    for gate_id, fragment in expected_fragments.items():
        entry = registry.by_id(gate_id)
        assert entry.role == entry.id
        agent = load_agent(gate_id, ROOT)
        assert agent.metadata.role == gate_id
        assert fragment in agent.metadata.description
    assert "HTTP" not in load_agent("mcp-protocol-reviewer", ROOT).metadata.description
