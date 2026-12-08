from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

import harpia.adapters.mcp.server as mcp_server
import harpia.decider.runtime as runtime
import harpia.engine.dispatcher as dispatcher
from harpia.engine.requests import (
    DecideStackRequest,
    ListStackCatalogRequest,
    ReviewFinding,
    ReviewFindingsRequest,
    SelectGatesRequest,
)


def test_dispatch_uses_only_an_explicit_decision_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime.clear_decision_service_cache()
    service = object()
    seen: list[object] = []

    def capture(request: object, *, service: object) -> object:
        seen.append(service)
        return SimpleNamespace()

    monkeypatch.setattr(dispatcher, "decide_stack", capture)
    monkeypatch.setattr(dispatcher, "select_gates", capture)
    monkeypatch.setattr(dispatcher, "review_findings", capture)

    dispatcher.dispatch(
        DecideStackRequest(Path("/tmp/project"), "description"), service=service
    )
    dispatcher.dispatch(
        SelectGatesRequest(("qa-engineer",), Path("/tmp/project")), service=service
    )
    dispatcher.dispatch(
        ReviewFindingsRequest(
            Path("/tmp/project"),
            (ReviewFinding("F-1", "test", "synthetic finding"),),
        ),
        service=service,
    )

    assert seen == [service, service, service]
    runtime.clear_decision_service_cache()


def test_generic_dispatch_does_not_create_or_cache_decision_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime.clear_decision_service_cache()
    monkeypatch.setattr(
        runtime,
        "create_decision_service",
        lambda: pytest.fail("non-decision request must not create a service"),
    )
    monkeypatch.setattr(dispatcher, "list_stack_catalog", lambda request: None)

    dispatcher.dispatch(ListStackCatalogRequest())


def test_generic_decision_dispatch_preserves_non_cached_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime.clear_decision_service_cache()
    monkeypatch.setattr(
        runtime,
        "create_decision_service",
        lambda: pytest.fail("generic dispatch must not create the MCP cache"),
    )
    seen: list[object] = []
    monkeypatch.setattr(
        dispatcher,
        "decide_stack",
        lambda request, *, service=None: seen.append(service),
    )

    dispatcher.dispatch(DecideStackRequest(Path("/tmp/project"), "description"))

    assert seen == [None]


def test_mcp_adapter_explicitly_injects_its_process_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service = object()
    calls: list[object] = []
    monkeypatch.setattr(mcp_server.runtime, "get_decision_service", lambda: service)
    monkeypatch.setattr(
        mcp_server.dispatcher,
        "dispatch",
        lambda request, *, service: calls.append(service) or request,
    )

    mcp_server._dispatch_decision(object())
    mcp_server._dispatch_decision(object())

    assert calls == [service, service]
