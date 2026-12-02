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
        "architect",
        "concept-tester",
        "backend-developer",
        "frontend-developer",
        "database-specialist",
        "design-specialist",
        "reviewer",
        "reviewer-2",
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
        "context-reviewer",
    }
    assert registry.by_id("architect").exposure == "user-facing"
    assert registry.by_id("concept-tester").exposure == "user-facing"
    assert registry.by_id("reviewer").permission_profile == "read_only_review"
    assert registry.by_id("context-reviewer").permission_profile == "context_review"
    assert all(entry.skills for entry in registry.agents)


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
    assert "execute the two registered skills in this order" in reviewer
    assert "1. **Review:**" in reviewer
    assert "2. **Maintenance:**" in reviewer
    assert "No separate" in reviewer


def test_context_reviewer_can_read_evidence_but_only_edit_context() -> None:
    reviewer = " ".join(
        (ROOT / "libraries/agents/context-reviewer.md")
        .read_text(encoding="utf-8")
        .split()
    )

    assert "Read `AGENTS.md`, the active task" in reviewer
    assert "relevant implementation and tests" in reviewer
    assert "Do not modify application code, tests" in reviewer
    assert "You may read relevant files in those areas as evidence." in reviewer
    assert "Do not review or modify application code" not in reviewer


def test_developer_resources_define_portable_tdd_and_scope_contracts() -> None:
    frontend = (
        ROOT / "libraries/agents/frontend-developer.md"
    ).read_text(encoding="utf-8")
    backend = (
        ROOT / "libraries/agents/backend-developer.md"
    ).read_text(encoding="utf-8")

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
        "database-reviewer",
        "read-only gate",
    ):
        assert fragment in resource
    assert "database-structured-specialist" not in resource
    assert "database-non-structured-specialist" not in resource


def test_portable_governance_gates_are_scoped_read_only_contracts() -> None:
    gate_ids = (
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    )
    required = (
        "active `.harpia/tasks/current.md`",
        "acceptance criteria",
        "relevant `.harpia/context/` documents",
        "active diff",
        "fresh verification evidence",
        "read-only gate",
        "objective evidence",
        "file and line references",
        "violated criterion",
        "possible solution",
        "disposition",
        "Informational",
        "Low",
        "Medium",
        "High",
        "Critical",
    )
    registry = load_agent_registry(ROOT)
    assert registry.by_id("database-specialist").exposure == "delegated"
    assert registry.by_id("database-specialist").permission_profile == "implementation"
    for gate_id in gate_ids:
        entry = registry.by_id(gate_id)
        assert entry.exposure == "gate"
        assert entry.permission_profile == "read_only_review"
        resource = (ROOT / "libraries/agents" / entry.source).read_text(
            encoding="utf-8"
        )
        assert all(fragment in resource for fragment in required)
        assert "Do not change the repository" in resource
    assert "catalog-curator" not in {entry.id for entry in registry.agents}
    assert not (ROOT / "libraries/agents/catalog-curator.md").exists()
    assert not (ROOT / "libraries/agents/data-reviewer.md").exists()
    assert not (ROOT / "libraries/agents/big-data-reviewer.md").exists()


def test_architect_requires_role_availability_before_delegation() -> None:
    architect = (ROOT / "libraries/agents/architect.md").read_text(encoding="utf-8")
    for fragment in (
        "User-facing",
        "Delegated implementation",
        "General-review roles",
        "Specialized-gate roles",
        "Final-context-review role",
        "available registered roles",
        "project's configured roles",
        "selected harness's available agents",
        "Never assume that a hierarchy entry exists",
        "frontend-developer",
        "backend-only project",
    ):
        assert fragment in architect
