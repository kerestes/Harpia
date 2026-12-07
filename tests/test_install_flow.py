from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from harpia.config.global_config import global_config_path
from harpia.install.flow import (
    DecisionVerification,
    DryRunRequest,
    InstallCancelledError,
    InstallerFlow,
    ModelNotFoundError,
    ModelPreferenceError,
    ModelSelectionError,
    NoModelsAvailableError,
    OllayaEndpoint,
    OllayaResponseError,
    OllayaTransportError,
    OllayaUnavailableError,
    TagsResponse,
    UnsupportedHarnessError,
)


@dataclass
class FakeOllaya:
    tags: TagsResponse | object
    verification: DecisionVerification | object
    tags_error: Exception | None = None
    verification_error: Exception | None = None
    calls: list[str] | None = None

    def __post_init__(self) -> None:
        self.calls = []

    def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
        if self.tags_error is not None:
            raise self.tags_error
        if not isinstance(self.tags, TagsResponse):
            raise TypeError("fake returned malformed tags")
        return self.tags

    def verify_model(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        assert self.calls is not None
        self.calls.append(model)
        if model == "harpia-installer-nonexistent-model":
            raise ModelNotFoundError("MODEL_NOT_FOUND")
        if self.verification_error is not None:
            raise self.verification_error
        if not isinstance(self.verification, DecisionVerification):
            raise TypeError("fake returned malformed decision")
        return self.verification


def valid_request() -> DryRunRequest:
    return DryRunRequest(
        endpoint_url="https://ollaya.example.test",
        model="winnow:e4b",
        harness="OpenCode",
        model_preferences=("primary-model", "fallback-model"),
    )


def valid_client() -> FakeOllaya:
    return FakeOllaya(
        tags=TagsResponse(models=("winnow:e4b", "pplx-decider:flash")),
        verification=DecisionVerification(
            answer_type="choice",
            answer="ready",
            probabilities={"ready": 0.99, "unavailable": 0.01},
            total_duration=12,
            eval_duration=4,
        ),
    )


def test_successful_plan_describes_ollaya_flow_without_filesystem_effects() -> None:
    client = valid_client()

    plan = InstallerFlow().plan(valid_request(), client)

    assert plan.endpoint.tags_url == "https://ollaya.example.test/api/tags"
    assert plan.endpoint.decide_url == "https://ollaya.example.test/api/decide"
    assert plan.endpoint.ps_url == "https://ollaya.example.test/api/ps"
    assert plan.models == ("winnow:e4b", "pplx-decider:flash")
    assert plan.model == "winnow:e4b"
    assert plan.harness == "OpenCode"
    assert plan.model_preferences == ("primary-model", "fallback-model")
    assert plan.verification.answer == "ready"
    assert plan.verification.probabilities["ready"] == 0.99
    assert plan.verification.total_duration == 12
    assert plan.verification.eval_duration == 4
    assert all("Ollama" not in action for action in plan.actions)
    assert all("write" not in action.lower() for action in plan.actions)


def test_none_provider_plan_skips_gateway_and_verification() -> None:
    class NoGateway:
        def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
            raise AssertionError("disabled provider must not discover models")

        def verify_model(
            self, endpoint: OllayaEndpoint, model: str
        ) -> DecisionVerification:
            raise AssertionError("disabled provider must not verify a model")

    request = DryRunRequest(
        endpoint_url=None,
        model=None,
        harness="Codex",
        provider="none",
    )

    plan = InstallerFlow().plan(request, NoGateway())

    assert plan.provider == "none"
    assert plan.endpoint is None
    assert plan.models == ()
    assert plan.model is None
    assert plan.verification is None
    assert any("without System One" in action for action in plan.actions)


def test_successful_plan_describes_platformdirs_managed_venv_and_direct_interpreter(
) -> None:
    plan = InstallerFlow().plan(valid_request(), valid_client())

    expected_venv = global_config_path().parent / ".venv"
    assert plan.virtual_environment_path == expected_venv
    assert any(str(expected_venv) in action for action in plan.actions)
    assert any("invoke that interpreter directly" in action for action in plan.actions)
    assert plan.filesystem_effects == ()


def test_unavailable_ollaya_is_reported() -> None:
    client = valid_client()
    client.tags_error = OllayaUnavailableError("Ollaya is unavailable")

    with pytest.raises(OllayaUnavailableError, match="Ollaya is unavailable"):
        InstallerFlow().plan(valid_request(), client)


def test_empty_model_list_is_reported() -> None:
    client = valid_client()
    client.tags = TagsResponse(models=())

    with pytest.raises(NoModelsAvailableError, match="No Ollaya models are available"):
        InstallerFlow().plan(valid_request(), client)


def test_invalid_model_selection_is_reported() -> None:
    client = valid_client()
    request = valid_request()
    request = DryRunRequest(
        endpoint_url=request.endpoint_url,
        model="missing:model",
        harness=request.harness,
        model_preferences=request.model_preferences,
    )

    with pytest.raises(ModelSelectionError, match="missing:model"):
        InstallerFlow().plan(request, client)


def test_unsupported_harness_is_reported() -> None:
    client = valid_client()
    request = DryRunRequest(
        endpoint_url="https://ollaya.example.test",
        model="winnow:e4b",
        harness="Unknown Harness",
        model_preferences=(),
    )

    with pytest.raises(UnsupportedHarnessError, match="Unknown Harness"):
        InstallerFlow().plan(request, client)


def test_cancellation_stops_before_external_calls() -> None:
    client = valid_client()
    request = DryRunRequest(
        endpoint_url="https://ollaya.example.test",
        model="winnow:e4b",
        harness="Codex",
        model_preferences=(),
        cancelled=True,
    )

    with pytest.raises(InstallCancelledError, match="cancelled"):
        InstallerFlow().plan(request, client)


def test_malformed_decision_is_reported_without_text_generation_fallback() -> None:
    client = valid_client()
    client.verification_error = OllayaResponseError(
        "Malformed Ollaya /api/decide response"
    )

    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        InstallerFlow().plan(valid_request(), client)


def test_repeated_plans_are_equal_and_have_no_filesystem_effects() -> None:
    client = valid_client()
    flow = InstallerFlow()

    first = flow.plan(valid_request(), client)
    second = flow.plan(valid_request(), client)

    assert first == second
    assert first.filesystem_effects == ()


def test_payload_parser_rejects_boolean_probabilities() -> None:
    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        DecisionVerification.from_payload(
            {
                "answer": {"type": "boolean", "value": True},
                "probabilities": {"true": True, "false": 0.0},
                "total_duration": 1,
                "eval_duration": 1,
            }
        )


def test_typed_dataclasses_reject_malformed_contents() -> None:
    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        TagsResponse(models=("   ",))
    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        DecisionVerification(
            answer_type="choice",
            answer=object(),
            probabilities={"choice": 1.0},
            total_duration=1,
            eval_duration=1,
        )


def test_decision_parser_rejects_unknown_answer_type_and_invalid_duration() -> None:
    payload = {
        "answer": {"type": "unknown", "value": "x"},
        "probabilities": {"x": 1.0},
        "total_duration": 1,
        "eval_duration": 1,
    }
    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        DecisionVerification.from_payload(payload)

    payload["answer"] = {"type": "choice", "value": "x"}
    payload["eval_duration"] = True
    with pytest.raises(OllayaResponseError, match="Malformed Ollaya"):
        DecisionVerification.from_payload(payload)


def test_transport_failures_are_normalized() -> None:
    client = valid_client()
    client.tags_error = OllayaTransportError("connection failed")

    with pytest.raises(OllayaUnavailableError, match="Ollaya is unavailable"):
        InstallerFlow().plan(valid_request(), client)


def test_flow_rejects_blank_and_malformed_model_preferences() -> None:
    request = valid_request()
    for preferences in (("",), ("model with spaces",), ("a", "b", "c", "d")):
        invalid = DryRunRequest(
            endpoint_url=request.endpoint_url,
            model=request.model,
            harness=request.harness,
            model_preferences=preferences,
        )
        with pytest.raises(ModelPreferenceError):
            InstallerFlow().plan(invalid, valid_client())


def test_typed_probe_accepts_unavailable_choice_after_negative_control() -> None:
    client = valid_client()
    client.verification = DecisionVerification(
        answer_type="choice",
        answer="unavailable",
        probabilities={"ready": 0.0, "unavailable": 1.0},
        total_duration=1,
        eval_duration=1,
    )

    plan = InstallerFlow().plan(valid_request(), client)

    assert plan.verification.answer == "unavailable"
    assert client.calls == ["harpia-installer-nonexistent-model", "winnow:e4b"]


def test_gateway_backed_plan_uses_selected_endpoint_and_never_applies_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = valid_client()
    calls: list[tuple[str, str]] = []
    discover = client.discover_models
    verify = client.verify_model

    def track_discovery(endpoint: OllayaEndpoint) -> TagsResponse:
        calls.append(("discover", endpoint.base_url))
        return discover(endpoint)

    def track_verification(
        endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        calls.append(("verify", endpoint.base_url))
        return verify(endpoint, model)

    client.discover_models = track_discovery
    client.verify_model = track_verification
    monkeypatch.setattr(
        "harpia.config.paths.virtual_environment_path",
        lambda: tmp_path / ".venv",
    )
    request = DryRunRequest(
        endpoint_url="https://chosen.example.test/custom",
        model="winnow:e4b",
        harness="OpenCode",
    )

    plan = InstallerFlow().plan(request, client)

    assert calls == [
        ("discover", "https://chosen.example.test/custom"),
        ("verify", "https://chosen.example.test/custom"),
        ("verify", "https://chosen.example.test/custom"),
    ]
    assert plan.endpoint.base_url == "https://chosen.example.test/custom"
    assert plan.filesystem_effects == ()
    assert not (tmp_path / ".venv").exists()
