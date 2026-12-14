from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
import harpia.adapters.mcp.status_catalog as status_catalog
from harpia.decider.factory import DecisionUnavailableError
from harpia.engine import dispatcher
from harpia.engine.use_cases.decide_stack import TechnologyProposal


def fake_result() -> SimpleNamespace:
    return SimpleNamespace(
        backend_languages=(TechnologyProposal("python", "Python", "technology", 0.9),),
        backend_frameworks=(),
        frontend_modes=(),
        frontend_technologies=(),
        data_models=(
            TechnologyProposal(
                "no-primary-database", "None", "selection_sentinel", 0.8
            ),
        ),
        primary_databases=(),
        auxiliary_stores=(),
        evidence=(),
        missing_information=("auxiliary store",),
        assumptions=("No primary database was explicitly selected.",),
        next_questions=(),
    )


@pytest.mark.asyncio
async def test_decide_stack_returns_structured_result_and_only_translates_inputs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[object] = []

    def dispatch(request: object, **kwargs: object) -> object:
        del kwargs
        seen.append(request)
        return fake_result()

    monkeypatch.setattr(dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "decide_stack",
            {"description": "A web application"},
        )

    request = seen[0]
    assert request.description == "A web application"
    assert not hasattr(request, "project_directory")
    assert "origin" not in result.data
    assert result.data["data_models"][0]["selection_kind"] == "selection_sentinel"
    assert result.data["missing_information"] == ["auxiliary store"]


@pytest.mark.asyncio
async def test_decide_stack_rejects_blank_description(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        dispatcher, "dispatch", lambda _, **kwargs: fake_result()
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid decide_stack arguments"):
            await client.call_tool("decide_stack", {"description": "  "})


@pytest.mark.asyncio
async def test_decide_stack_maps_domain_failure_without_raw_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise ValueError("secret")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Unable to decide stack") as error:
            await client.call_tool("decide_stack", {"description": "A web app"})
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
async def test_decide_stack_maps_missing_provider_to_approved_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise DecisionUnavailableError("internal detail")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("decide_stack", {"description": "A web app"})
    assert str(error.value) == (
        "Function unavailable: no System One provider is configured."
    )
    assert "internal detail" not in str(error.value)
    assert "Traceback" not in str(error.value)


@pytest.mark.asyncio
async def test_decide_stack_absent_global_config_yields_absence_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.decider import runtime

    config_home = tmp_path / "config-home"
    config_home.mkdir()
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config_home))
    runtime.clear_decision_service_cache()
    try:
        async with Client(server.mcp) as client:
            with pytest.raises(Exception) as error:
                await client.call_tool(
                    "decide_stack", {"description": "A web app"}
                )
    finally:
        runtime.clear_decision_service_cache()
    assert str(error.value) == (
        "Function unavailable: no System One provider is configured."
    )
    assert "supplied description" not in str(error.value)


@pytest.mark.asyncio
async def test_decide_stack_keeps_generic_message_for_configured_provider_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise OSError("network detail")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("decide_stack", {"description": "A web app"})
    assert str(error.value) == "Stack decision is temporarily unavailable"
    assert "network detail" not in str(error.value)

@pytest.mark.asyncio
async def test_decide_stack_rejects_invalid_schema_without_echoing_value() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("decide_stack", {"description": 12345})
    message = str(error.value)
    assert message == "Invalid decide_stack arguments"
    assert "12345" not in message
    assert "validation" not in message.lower()


@pytest.mark.asyncio
async def test_decide_stack_rejects_directory_argument(
    tmp_path: Path,
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid decide_stack arguments") as error:
            await client.call_tool(
                "decide_stack",
                {"directory": str(tmp_path), "description": "A web app"},
            )
    assert str(tmp_path) not in str(error.value)

@pytest.mark.asyncio
async def test_decide_stack_sanitizes_result_serialization_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        dispatcher, "dispatch", lambda _, **kwargs: fake_result()
    )
    monkeypatch.setattr(
        status_catalog,
        "result_payload",
        lambda _: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Unable to present the stack decision"
        ) as error:
            await client.call_tool("decide_stack", {"description": "A web app"})
    assert "secret" not in str(error.value)
