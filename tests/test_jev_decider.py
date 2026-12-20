from __future__ import annotations

from typing import Any

import httpx
import pytest

from harpia.config.global_config import DeciderSettings
from harpia.decider.contracts import (
    ChoiceDecision,
    DecisionFailure,
    DecisionFailureCategory,
    NoulDecision,
    ScoreDecision,
)
from harpia.decider.jev_client import JEV_ENDPOINT, JevClient, JevConfig
from harpia.decider.service import DecisionQuestion


class Response:
    def __init__(
        self,
        payload: Any,
        status_code: int = 200,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.payload = payload
        self.status_code = status_code
        self.headers = headers or {}

    def json(self) -> Any:
        return self.payload


class Transport:
    def __init__(self, *responses: Response) -> None:
        self.responses = list(responses)
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def get(self, url: str, *, headers: dict[str, str], timeout: float) -> Response:
        self.calls.append(("GET", {"url": url, "headers": headers, "timeout": timeout}))
        return self.responses.pop(0)

    def post(
        self, url: str, *, json: dict[str, Any], headers: dict[str, str], timeout: float
    ) -> Response:
        self.calls.append(
            ("POST", {"url": url, "json": json, "headers": headers, "timeout": timeout})
        )
        return self.responses.pop(0)


def test_jev_settings_are_fixed_endpoint_configured_model_and_reference() -> None:
    base = {
        "provider": "jev",
        "endpoint_url": JEV_ENDPOINT,
        "model": "jev-latest",
        "auth_reference": "account-main",
        "connect_timeout_seconds": 5,
        "request_timeout_seconds": 20,
        "keep_alive": None,
        "compute_target": "remote",
    }
    settings = DeciderSettings.model_validate(base)
    assert settings.model == "jev-latest"
    assert settings.auth_reference == "account-main"

    for changed in (
        {"endpoint_url": "https://other.example"},
        {"model": None},
        {"auth_reference": ""},
    ):
        with pytest.raises(ValueError):
            DeciderSettings.model_validate({**base, **changed})


def test_jev_discovery_and_single_typed_results_use_authenticated_wire_calls() -> None:
    transport = Transport(
        Response({"models": [{"name": "jev-1.14.0"}]}),
        Response(
            {
                "model": "jev-1.14.0",
                "answers": {
                    "decision": {
                        "type": "choice",
                        "value": "stable-id",
                        "probabilities": {"stable-id": 0.9, "other": 0.1},
                        "confidence": 0.8,
                    }
                },
                "usage": {"input_tokens": 11, "output_tokens": 3},
            }
        ),
    )
    client = JevClient(JevConfig("jev-latest", "synthetic-secret", 7), transport)
    assert client.list_models() == [{"name": "jev-1.14.0"}]
    result = client.decide(
        question="Pick one",
        response_type="choice",
        options=[{"id": "stable-id", "label": "Shown", "description": "Meaning"}],
        state="prior state",
    )
    assert isinstance(result, ChoiceDecision)
    assert result.choice == "stable-id" and result.model == "jev-1.14.0"
    assert result.confidence == 0.8
    assert result.prompt_tokens == 11 and result.output_tokens == 3
    discovery, decision = transport.calls
    assert discovery[0] == "GET"
    assert discovery[1]["url"] == JEV_ENDPOINT + "/v1/models"
    assert decision[0] == "POST"
    assert decision[1]["url"] == JEV_ENDPOINT + "/v1/systemone"
    assert decision[1]["headers"]["Authorization"] == "Bearer synthetic-secret"
    wire = decision[1]["json"]["questions"]["decision"]
    assert wire["criteria"] == {"stable-id": "Meaning"}
    assert decision[1]["json"]["state"] == "prior state"


def test_jev_score_noul_and_batched_answers_share_typed_contract() -> None:
    transport = Transport(
        Response(
            {
                "model": "jev-effective",
                "answers": {
                    "decision": {
                        "type": "score",
                        "value": 0.6,
                        "probabilities": {"0": 0.3, "1": 0.7},
                        "legend": {"0": "low", "1": "high"},
                        "confidence": 0.75,
                    }
                },
                "usage": {"input_tokens": 13, "output_tokens": 4},
            }
        ),
        Response(
            {
                "model": "jev-effective",
                "answers": {
                    "decision": {
                        "type": "noul",
                        "value": 0.8,
                    }
                },
                "usage": {"input_tokens": 9, "output_tokens": 2},
            }
        ),
        Response(
            {
                "model": "jev-effective",
                "answers": {
                    "a": {
                        "type": "choice",
                        "value": "yes-id",
                        "probabilities": {"yes-id": 1.0},
                        "confidence": 0.9,
                    },
                    "b": {
                        "type": "choice",
                        "value": "no-id",
                        "probabilities": {"no-id": 1.0},
                        "confidence": 0.85,
                    },
                },
                "usage": {"input_tokens": 20, "output_tokens": 5},
            }
        ),
    )
    client = JevClient(JevConfig("alias", "synthetic-secret", 7), transport)
    score = client.decide(
        question="Rate",
        response_type="score",
        options=[
            {"id": "low", "label": "Low", "description": "low"},
            {"id": "high", "label": "High", "description": "high"},
        ],
        state="",
    )
    noul = client.decide(
        question="Certain?", response_type="noul", options=[], state=""
    )
    batch = client.decide_many(
        questions={"a": "A?", "b": "B?"},
        options=[{"id": "yes-id", "label": "Yes", "description": "yes"},
                 {"id": "no-id", "label": "No", "description": "no"}],
        state="",
    )
    assert isinstance(score, ScoreDecision) and score.score == 0.6
    assert score.legend == {"0": "low", "1": "high"}
    assert score.confidence == 0.75
    assert score.prompt_tokens == 13 and score.output_tokens == 4
    assert transport.calls[0][1]["json"]["questions"]["decision"]["criteria"] == [
        "low",
        "high",
    ]
    assert isinstance(noul, NoulDecision) and noul.noul == 0.8
    assert noul.probabilities == {}
    assert noul.prompt_tokens == 9 and noul.output_tokens == 2
    assert batch.answers["a"].choice == "yes-id"
    assert batch.answers["b"].choice == "no-id"
    assert batch.prompt_tokens == 20 and batch.output_tokens == 5


def test_jev_validates_required_usage_and_optional_confidence_fields() -> None:
    answer = {
        "type": "choice",
        "value": "ok",
        "probabilities": {"ok": 1.0},
        "confidence": 0.9,
    }
    bad_responses = [
        {"model": "effective", "answers": {"decision": answer}},
        {
            "model": "effective",
            "answers": {
                "decision": {**answer, "confidence": 1.1},
            },
            "usage": {"input_tokens": 1, "output_tokens": 1},
        },
        {
            "model": "effective",
            "answers": {
                "decision": {
                    "type": "score",
                    "value": 0.5,
                    "probabilities": {"0": 1.0},
                    "legend": ["invalid"],
                },
            },
            "usage": {"input_tokens": 1, "output_tokens": 1},
        },
    ]
    for payload in bad_responses:
        client = JevClient(
            JevConfig("alias", "synthetic-secret", 7), Transport(Response(payload))
        )
        with pytest.raises(DecisionFailure):
            client.decide(
                question="q",
                response_type=payload["answers"]["decision"]["type"],
                options=[{"id": "ok", "label": "OK", "description": "okay"}]
                if payload["answers"]["decision"]["type"] == "choice"
                else [],
                state="",
            )


def test_jev_http_failures_are_neutral_and_do_not_expose_provider_text() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(Response({"error": "secret=synthetic-secret"}, 401)),
    )
    with pytest.raises(DecisionFailure) as caught:
        client.list_models()
    assert caught.value.category is DecisionFailureCategory.AUTHENTICATION
    assert "synthetic-secret" not in str(caught.value)


def test_jev_explicit_state_truncation_uses_neutral_category() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(
            Response(
                {
                    "model": "effective",
                    "state_truncated": True,
                    "answers": {
                        "decision": {
                            "type": "choice",
                            "value": "ok",
                            "probabilities": {"ok": 1.0},
                        }
                    },
                }
            )
        ),
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="large state",
        )
    assert caught.value.category is DecisionFailureCategory.STATE_TRUNCATED


def test_factory_looks_up_only_configured_jev_reference() -> None:
    from harpia.config.global_config import GlobalConfig
    from harpia.decider.factory import (
        DecisionUnavailableError,
        create_decision_service,
    )

    class Store:
        def __init__(self, value: str | None) -> None:
            self.value = value
            self.references: list[str] = []

        def lookup(self, reference: str) -> str | None:
            self.references.append(reference)
            return self.value

        def has(self, reference: str) -> bool:
            raise AssertionError("factory must only call lookup")

        def store(
            self, reference: str, secret: str, *, confirm_replace: bool = False
        ) -> None:
            raise AssertionError("factory must not store credentials")

    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "jev",
            "endpoint_url": JEV_ENDPOINT,
            "model": "configured-alias",
            "auth_reference": "account-main",
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 9,
            "keep_alive": None,
            "compute_target": "remote",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    store = Store("synthetic-secret")
    response_transport = Transport(
        Response(
            {
                "model": "effective",
                "answers": {
                    "decision": {
                        "type": "choice",
                        "value": "ok",
                        "probabilities": {"ok": 1.0},
                        "confidence": 0.9,
                    }
                },
                "usage": {"input_tokens": 2, "output_tokens": 1},
            }
        )
    )
    service = create_decision_service(
        config, secret_store=store, jev_transport=response_transport
    )
    assert store.references == ["account-main"]
    assert service.answer(
        DecisionQuestion(
            "q", "choice", [{"id": "ok", "label": "OK", "description": "okay"}]
        ),
        "",
    ).model == "effective"
    assert response_transport.calls[0][1]["headers"]["Authorization"] == (
        "Bearer synthetic-secret"
    )
    missing = Store(None)
    with pytest.raises(DecisionUnavailableError):
        create_decision_service(config, secret_store=missing)
    assert missing.references == ["account-main"]


def test_jev_rejects_model_list_entries_without_name() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(Response({"models": [{"id": "not-the-contract"}]})),
    )
    with pytest.raises(DecisionFailure):
        client.list_models()


def test_jev_requires_both_usage_counts() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(
            Response(
                {
                    "model": "effective",
                    "answers": {
                        "decision": {
                            "type": "choice",
                            "value": "ok",
                            "probabilities": {"ok": 1.0},
                            "confidence": 0.9,
                        }
                    },
                    "usage": {"input_tokens": 1},
                }
            )
        ),
    )
    with pytest.raises(DecisionFailure):
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="",
        )


def test_jev_requires_choice_confidence() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(
            Response(
                {
                    "model": "effective",
                    "answers": {
                        "decision": {
                            "type": "choice",
                            "value": "ok",
                            "probabilities": {"ok": 1.0},
                        }
                    },
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                }
            )
        ),
    )
    with pytest.raises(DecisionFailure):
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="",
        )


def test_jev_blank_model_identity_uses_model_mismatch_category() -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(
            Response(
                {
                    "model": " ",
                    "answers": {
                        "decision": {
                            "type": "choice",
                            "value": "ok",
                            "probabilities": {"ok": 1.0},
                            "confidence": 0.9,
                        }
                    },
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                }
            )
        ),
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="",
        )
    assert caught.value.category is DecisionFailureCategory.MODEL_MISMATCH


@pytest.mark.parametrize(
    "answer,usage",
    [
        (
            {
                "type": "choice",
                "value": "ok",
                "probabilities": {"ok": 1.1},
                "confidence": 0.9,
            },
            {"input_tokens": 1, "output_tokens": 1},
        ),
        (
            {
                "type": "choice",
                "value": "ok",
                "probabilities": {"ok": 1.0},
                "confidence": 1.1,
            },
            {"input_tokens": 1, "output_tokens": 1},
        ),
        (
            {
                "type": "choice",
                "value": "ok",
                "probabilities": {"ok": 1.0},
                "confidence": 0.9,
            },
            {"input_tokens": -1, "output_tokens": 1},
        ),
        (
            {
                "type": "choice",
                "value": "ok",
                "probabilities": {"ok": 1.0},
                "confidence": 0.9,
            },
            {"input_tokens": 1, "output_tokens": True},
        ),
    ],
)
def test_jev_rejects_out_of_range_choice_and_usage_values(
    answer: dict[str, Any], usage: dict[str, Any]
) -> None:
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(
            Response(
                {
                    "model": "effective",
                    "answers": {"decision": answer},
                    "usage": usage,
                }
            )
        ),
    )
    with pytest.raises(DecisionFailure):
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="",
        )


def test_ollaya_and_none_factory_paths_do_not_access_jev_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import harpia.decider.factory as factory
    from harpia.config.global_config import GlobalConfig
    from harpia.decider.factory import DecisionUnavailableError

    def forbidden(*args: object, **kwargs: object) -> object:
        raise AssertionError("non-Jev providers must not access Jev secrets")

    class OllayaStub:
        def __init__(self, config: object) -> None:
            self.config = config

    class SecretStoreSpy:
        def __init__(self) -> None:
            self.references: list[str] = []

        def lookup(self, reference: str) -> str | None:
            self.references.append(reference)
            raise AssertionError("non-Jev providers must not look up credentials")

        def has(self, reference: str) -> bool:
            raise AssertionError("non-Jev providers must not inspect credentials")

        def store(
            self, reference: str, secret: str, *, confirm_replace: bool = False
        ) -> None:
            raise AssertionError("non-Jev providers must not store credentials")

    monkeypatch.setattr(factory, "create_secret_store", forbidden)
    monkeypatch.setattr(factory, "JevClient", forbidden)
    monkeypatch.setattr(factory, "OllayaClient", OllayaStub)
    ollaya = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "ollaya",
            "endpoint_url": "https://ollaya.example",
            "model": "model-x",
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 9,
            "keep_alive": None,
            "compute_target": "remote",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    none = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "none",
            "endpoint_url": None,
            "model": None,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 9,
            "keep_alive": None,
            "compute_target": "unknown",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    store = SecretStoreSpy()
    assert factory.create_decision_service(ollaya, secret_store=store) is not None
    with pytest.raises(DecisionUnavailableError):
        factory.create_decision_service(none, secret_store=store)
    assert store.references == []


@pytest.mark.parametrize(
    "status,category",
    [
        (400, DecisionFailureCategory.INVALID_REQUEST),
        (422, DecisionFailureCategory.INVALID_REQUEST),
        (404, DecisionFailureCategory.UNKNOWN_MODEL),
        (429, DecisionFailureCategory.RATE_LIMITED),
    ],
)
def test_jev_status_failures_map_to_neutral_categories(
    status: int, category: DecisionFailureCategory
) -> None:
    responses = [Response({"error": "synthetic provider detail"}, status)]
    if status == 429:
        responses *= 3
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        Transport(*responses),
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(
            question="q",
            response_type="choice",
            options=[{"id": "ok", "label": "OK", "description": "okay"}],
            state="",
        )
    assert caught.value.category is category
    assert "synthetic provider detail" not in str(caught.value)


def test_jev_transport_and_malformed_response_failures_are_neutral() -> None:
    class BrokenTransport:
        def __init__(self) -> None:
            self.calls = 0

        def post(
            self,
            url: str,
            *,
            json: dict[str, Any],
            headers: dict[str, str],
            timeout: float,
        ) -> Response:
            self.calls += 1
            raise TimeoutError("synthetic transport detail")

    transport = BrokenTransport()
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7), transport  # type: ignore[arg-type]
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(question="q", response_type="noul", options=[], state="")
    assert caught.value.category is DecisionFailureCategory.TRANSPORT
    assert "synthetic transport detail" not in str(caught.value)
    assert transport.calls == 1

    class InvalidJsonResponse(Response):
        def json(self) -> Any:
            raise ValueError("synthetic json detail")

    for malformed in (
        InvalidJsonResponse({}, 200),
        Response(["not", "an", "object"], 200),
    ):
        malformed_client = JevClient(
            JevConfig("alias", "synthetic-secret", 7), Transport(malformed)
        )
        with pytest.raises(DecisionFailure) as malformed_error:
            malformed_client.decide(
                question="q", response_type="noul", options=[], state=""
            )
        assert malformed_error.value.category is (
            DecisionFailureCategory.MALFORMED_RESPONSE
        )
        assert "synthetic json detail" not in str(malformed_error.value)


def test_jev_retries_connectivity_and_retryable_status_with_injected_waits() -> None:
    class SequenceTransport:
        def __init__(self) -> None:
            self.responses: list[object] = [
                httpx.ConnectError("private host"),
                Response({"error": "busy"}, 503, {"Retry-After": "7"}),
                Response(
                    {
                        "model": "effective",
                        "answers": {
                            "decision": {
                                "type": "choice",
                                "value": "ok",
                                "probabilities": {"ok": 1.0},
                                "confidence": 0.9,
                            }
                        },
                        "usage": {"input_tokens": 1, "output_tokens": 1},
                    }
                ),
            ]
            self.calls = 0

        def post(
            self,
            url: str,
            *,
            json: dict[str, Any],
            headers: dict[str, str],
            timeout: float,
        ) -> object:
            del url, json, headers, timeout
            self.calls += 1
            response = self.responses.pop(0)
            if isinstance(response, BaseException):
                raise response
            return response

        def get(
            self, url: str, *, headers: dict[str, str], timeout: float
        ) -> object:
            del url, headers, timeout
            raise AssertionError("discovery is not part of this test")

    waits: list[float] = []
    transport = SequenceTransport()
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )

    result = client.decide(
        question="q",
        response_type="choice",
        options=[{"id": "ok", "label": "OK", "description": "okay"}],
        state="",
    )

    assert result.choice == "ok"
    assert transport.calls == 3
    assert waits == [0.5, 5.0]


def test_jev_read_timeout_is_terminal_and_retry_metadata_is_bounded() -> None:
    class SequenceTransport:
        def __init__(self, responses: list[object]) -> None:
            self.responses = responses
            self.calls = 0

        def post(
            self,
            url: str,
            *,
            json: dict[str, Any],
            headers: dict[str, str],
            timeout: float,
        ) -> object:
            del url, json, headers, timeout
            self.calls += 1
            response = self.responses.pop(0)
            if isinstance(response, BaseException):
                raise response
            return response

        def get(
            self, url: str, *, headers: dict[str, str], timeout: float
        ) -> object:
            del url, headers, timeout
            raise AssertionError("discovery is not part of this test")

    waits: list[float] = []
    transport = SequenceTransport([httpx.ReadTimeout("response not ready")])
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(question="q", response_type="noul", options=[], state="")

    assert caught.value.category is DecisionFailureCategory.TRANSPORT
    assert transport.calls == 1
    assert waits == []


@pytest.mark.parametrize(
    "terminal_error",
    [
        httpx.WriteTimeout("request was not sent"),
        TimeoutError("generic timeout"),
        OSError("unclassified operating-system failure"),
        httpx.WriteError("unclassified write failure"),
    ],
)
def test_jev_does_not_retry_unclassified_or_ambiguous_transport_failures(
    terminal_error: BaseException,
) -> None:
    class SequenceTransport:
        def __init__(self) -> None:
            self.calls = 0

        def post(
            self,
            url: str,
            *,
            json: dict[str, Any],
            headers: dict[str, str],
            timeout: float,
        ) -> object:
            del url, json, headers, timeout
            self.calls += 1
            raise terminal_error

        def get(
            self, url: str, *, headers: dict[str, str], timeout: float
        ) -> object:
            del url, headers, timeout
            raise AssertionError("discovery is not part of this test")

    waits: list[float] = []
    transport = SequenceTransport()
    client = JevClient(
        JevConfig("alias", "synthetic-secret", 7),
        transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )
    with pytest.raises(DecisionFailure) as caught:
        client.decide(question="q", response_type="noul", options=[], state="")

    assert caught.value.category is DecisionFailureCategory.TRANSPORT
    assert transport.calls == 1
    assert waits == []


def test_secret_store_lookup_exception_is_sanitized() -> None:
    from harpia.config.global_config import GlobalConfig
    from harpia.decider.factory import (
        DecisionUnavailableError,
        create_decision_service,
    )

    class BrokenStore:
        def lookup(self, reference: str) -> str | None:
            raise RuntimeError("store failed with synthetic-secret-token")

        def has(self, reference: str) -> bool:
            raise AssertionError

        def store(
            self, reference: str, secret: str, *, confirm_replace: bool = False
        ) -> None:
            raise AssertionError

    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "jev",
            "endpoint_url": JEV_ENDPOINT,
            "model": "alias",
            "auth_reference": "account-main",
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 9,
            "keep_alive": None,
            "compute_target": "remote",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    with pytest.raises(DecisionUnavailableError) as caught:
        create_decision_service(config, secret_store=BrokenStore())
    assert "synthetic-secret-token" not in str(caught.value)
