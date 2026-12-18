"""Focused integration contracts for the flexible stack facade."""

import pytest
from fastmcp import Client

import harpia.adapters.mcp.runtime as runtime
import harpia.adapters.mcp.server as server
from harpia.adapters.mcp.contracts import ImplementStackInput
from harpia.adapters.mcp.implement_stack import to_implement_stack_request
from harpia.decider.contracts import ChoiceDecision, ScoreDecision
from harpia.decider.service import DecisionService
from harpia.engine.requests import CheckStackCompatibilityRequest, DecideStackRequest
from harpia.engine.use_cases.check_stack_compatibility import check_stack_compatibility
from harpia.engine.use_cases.decide_stack import decide_stack
from harpia.engine.use_cases.list_stack_catalog import list_stack_catalog


def test_catalog_facade_lists_and_resolves_unified_storage() -> None:
    categories = list_stack_catalog().categories
    assert tuple(categories) == (
        "language",
        "framework",
        "storage",
        "frontend_technology",
    )
    assert [entry.id for entry in categories["storage"]] == [
        "postgresql",
        "sqlite",
        "mongodb",
        "mysql",
        "redis",
    ]
    result = check_stack_compatibility(
        CheckStackCompatibilityRequest("storage", "Redis")
    )
    assert result.supported and result.canonical_id == "redis"


def test_implement_translation_preserves_explicit_technologies_and_agents() -> None:
    request = to_implement_stack_request(
        ImplementStackInput(
            "/tmp/example",
            ["javascript", "nodejs", "mongodb"],
            ["backend-developer", "database-specialist"],
        )
    )
    assert request.plan.technology_ids == ("javascript", "nodejs", "mongodb")
    assert request.component_agent_ids == ("backend-developer", "database-specialist")


@pytest.mark.asyncio
async def test_mcp_publishes_flexible_stack_input() -> None:
    async with Client(server.mcp) as client:
        tool = next(
            item for item in await client.list_tools() if item.name == "implement_stack"
        )
    assert set(tool.inputSchema["properties"]) == {
        "directory",
        "technology_ids",
        "component_agent_ids",
    }
    assert set(tool.inputSchema["required"]) == {
        "directory",
        "technology_ids",
        "component_agent_ids",
    }


@pytest.mark.asyncio
async def test_mcp_catalog_schema_exposes_only_unified_storage() -> None:
    async with Client(server.mcp) as client:
        tool = next(
            item
            for item in await client.list_tools()
            if item.name == "list_stack_catalog"
        )
    categories = tool.outputSchema["properties"]["categories"]
    assert set(categories["required"]) == {
        "language",
        "framework",
        "storage",
        "frontend_technology",
    }


@pytest.mark.asyncio
async def test_mcp_stack_outputs_are_closed() -> None:
    async with Client(server.mcp) as client:
        tools = {item.name: item for item in await client.list_tools()}
    for name in ("decide_stack", "implement_stack"):
        schema = tools[name].output_schema
        assert schema is not None
        assert schema["additionalProperties"] is False
        assert set(schema["required"]) == set(schema["properties"])


@pytest.mark.asyncio
async def test_mcp_decision_serializes_real_evidence(monkeypatch, tmp_path) -> None:
    class Fake:
        def decide(self, **kwargs):
            if kwargs["response_type"] == "score":
                return ScoreDecision(
                    model="fake", probabilities={"fit": 1.0}, score=0.5
                )
            return ChoiceDecision(
                model="fake",
                probabilities={"fit": 1.0},
                choice=kwargs["options"][0]["id"],
            )

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runtime, "_decision_service", lambda: DecisionService(Fake()))
    async with Client(server.mcp) as client:
        result = await client.call_tool("decide_stack", {"description": "API"})
    assert {
        item["id"] for item in result.structured_content["storage_technologies"]
    } >= {"redis", "mongodb"}
    assert result.structured_content["evidence"]
    assert list(tmp_path.iterdir()) == []


def test_decide_stack_scores_all_storage_without_project_writes(
    tmp_path, monkeypatch
) -> None:
    class Fake:
        def decide(self, **kwargs):
            if kwargs["response_type"] == "score":
                return ScoreDecision(
                    model="fake", probabilities={"fit": 1.0}, score=0.5
                )
            return ChoiceDecision(
                model="fake",
                probabilities={"fit": 1.0},
                choice=kwargs["options"][0]["id"],
            )

    monkeypatch.chdir(tmp_path)
    result = decide_stack(DecideStackRequest("API"), service=DecisionService(Fake()))
    assert {item.id for item in result.storage_technologies} == {
        "postgresql",
        "sqlite",
        "mongodb",
        "mysql",
        "redis",
    }
    assert list(tmp_path.iterdir()) == []
    assert all(
        answer.question_id != "frontend_rendering_mode" for answer in result.evidence
    )
    assert "frontend rendering mode" not in result.missing_information
    assert not hasattr(result, "frontend_modes")


def test_selectable_component_agents_are_registered_and_documented() -> None:
    from pathlib import Path

    from harpia.agents.loader import AgentLoader
    from harpia.engine.use_cases.implement_stack import COMPONENT_AGENT_IDS

    root = Path(__file__).parents[1]
    ids = {
        "backend-developer",
        "frontend-developer",
        "database-specialist",
        "design-specialist",
    }
    registry = AgentLoader(root).registry
    assert ids == COMPONENT_AGENT_IDS
    for agent_id in ids:
        assert registry.by_id(agent_id)
    for name in ("planner", "adopter"):
        text = (root / "libraries" / "agents" / f"{name}.md").read_text()
        assert all(f"`{agent_id}`" in text for agent_id in ids)


@pytest.mark.asyncio
@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
@pytest.mark.skip(reason="No global harness; reconciliation restores safety checks")
async def test_mcp_real_init_stack_bind_lifecycle(
    tmp_path, monkeypatch, harness
) -> None:
    import importlib

    import yaml
    from test_init import GLOBAL, Interaction

    from harpia.config.global_config import load_global_config
    from harpia.engine.requests import InitializeProjectRequest

    initialization = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    implementation = importlib.import_module("harpia.engine.use_cases.implement_stack")
    binding = importlib.import_module("harpia.engine.use_cases.bind_skills")
    root = tmp_path / "project"
    root.mkdir()
    config_path = tmp_path / "global.yml"
    config_path.write_text(GLOBAL.replace("[OpenCode]", f"[{harness}]"))
    config = load_global_config(config_path)
    monkeypatch.setattr(
        initialization, "coordination_index_path", lambda: tmp_path / "index"
    )
    monkeypatch.setattr(
        implementation, "coordination_index_path", lambda: tmp_path / "index"
    )
    monkeypatch.setattr(implementation, "load_global_config", lambda: config)
    monkeypatch.setattr(binding, "load_global_config", lambda: config)
    initialization.initialize_project(
        InitializeProjectRequest(
            project_root=root, global_config_path=config_path, interaction=Interaction()
        )
    )
    args = {
        "directory": str(root),
        "technology_ids": ["javascript", "nodejs", "mongodb"],
        "component_agent_ids": ["backend-developer", "database-specialist"],
    }
    async with Client(server.mcp) as client:
        before = {
            path.relative_to(root): path.read_bytes()
            for path in root.rglob("*")
            if path.is_file()
        }
        with pytest.raises(Exception, match="Unable to implement the supplied stack"):
            await client.call_tool(
                "implement_stack",
                {
                    "directory": str(root),
                    "technology_ids": ["spring-boot"],
                    "component_agent_ids": ["backend-developer"],
                },
            )
        assert before == {
            path.relative_to(root): path.read_bytes()
            for path in root.rglob("*")
            if path.is_file()
        }
        stack = await client.call_tool("implement_stack", args)
        assert "frontend-developer" not in stack.structured_content["agents"]
        binding_result = await client.call_tool(
            "bind_skills",
            {
                "directory": str(root),
                "agent_id": "backend-developer",
                "skill_ids": ["fastmcp-development"],
            },
        )
        assert binding_result.structured_content["agent_id"] == "backend-developer"
        with pytest.raises(Exception, match="Unable to implement the supplied stack"):
            await client.call_tool("implement_stack", args)
    inventory = yaml.safe_load((root / ".harpia/project.yml").read_text())
    required = next(
        item["required_skill_ids"]
        for item in inventory["agent_inventory"]
        if item["agent_id"] == "backend-developer"
    )
    assert required.index("javascript") < required.index("fastmcp-development")
