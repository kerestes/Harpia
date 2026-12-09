from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.decider.factory import DecisionUnavailableError
from harpia.engine.use_cases.decide_stack import TechnologyProposal


def fake_result() -> SimpleNamespace:
    return SimpleNamespace(
        instance=SimpleNamespace(
            directory=Path("/tmp/project"),
            identity=SimpleNamespace(
                family_id="fam_0123456789abcdef0123456789abcdef",
                instance_id="inst_0123456789abcdef0123456789abcdef",
            ),
        ),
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

    monkeypatch.setattr(server.dispatcher, "dispatch", dispatch)
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "decide_stack",
            {"directory": "~/project", "description": "A web application"},
        )

    request = seen[0]
    assert request.project_directory == Path("~/project").expanduser()
    assert request.project_description == "A web application"
    assert result.data["origin"] == {
        "directory": "/tmp/project",
        "family_id": "fam_0123456789abcdef0123456789abcdef",
        "instance_id": "inst_0123456789abcdef0123456789abcdef",
    }
    assert result.data["data_models"][0]["selection_kind"] == "selection_sentinel"
    assert result.data["missing_information"] == ["auxiliary store"]


@pytest.mark.asyncio
async def test_decide_stack_rejects_blank_description(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        server.dispatcher, "dispatch", lambda _, **kwargs: fake_result()
    )
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid decide_stack arguments"):
            await client.call_tool(
                "decide_stack", {"directory": "/tmp/project", "description": "  "}
            )


@pytest.mark.asyncio
async def test_decide_stack_maps_domain_failure_without_raw_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise ValueError("secret")

    monkeypatch.setattr(server.dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Unable to decide stack") as error:
            await client.call_tool(
                "decide_stack",
                {"directory": "/tmp/project", "description": "A web app"},
            )
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
async def test_decide_stack_maps_missing_provider_to_approved_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise DecisionUnavailableError("internal detail")

    monkeypatch.setattr(server.dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "decide_stack",
                {"directory": "/tmp/project", "description": "A web app"},
            )
    assert str(error.value) == (
        "Function unavailable: no System One provider is configured."
    )
    assert "internal detail" not in str(error.value)
    assert "Traceback" not in str(error.value)


@pytest.mark.asyncio
async def test_decide_stack_keeps_generic_message_for_configured_provider_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: object, **kwargs: object) -> object:
        del kwargs
        raise OSError("network detail")

    monkeypatch.setattr(server.dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "decide_stack",
                {"directory": "/tmp/project", "description": "A web app"},
            )
    assert str(error.value) == "Stack decision is temporarily unavailable"
    assert "network detail" not in str(error.value)

@pytest.mark.asyncio
async def test_decide_stack_rejects_invalid_schema_without_echoing_value() -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "decide_stack", {"directory": 12345, "description": "x"}
            )
    message = str(error.value)
    assert message == "Invalid decide_stack arguments"
    assert "12345" not in message
    assert "validation" not in message.lower()


@pytest.mark.asyncio
async def test_decide_stack_reports_actual_missing_local_instance(
    tmp_path: Path,
) -> None:
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Unable to decide stack") as error:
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
        server.dispatcher, "dispatch", lambda _, **kwargs: fake_result()
    )
    monkeypatch.setattr(
        server,
        "result_payload",
        lambda _: (_ for _ in ()).throw(RuntimeError("secret")),
    )
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Unable to present the stack decision"
        ) as error:
            await client.call_tool(
                "decide_stack",
                {"directory": "/tmp/project", "description": "A web app"},
            )
    assert "secret" not in str(error.value)
