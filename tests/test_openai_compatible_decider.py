from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from harpia.config.global_config import DeciderSettings, GlobalConfig
from harpia.decider.contracts import (
    ChoiceDecision,
    DecisionFailure,
    DecisionFailureCategory,
    MultiChoiceDecision,
    NoulDecision,
    ScoreDecision,
)
from harpia.decider.factory import create_decision_service
from harpia.decider.openai_compatible_client import (
    OpenAICompatibleClient,
    OpenAICompatibleConfig,
)


class Response:
    def __init__(self, content: str, status_code: int = 200) -> None:
        self.status_code = status_code
        self.content = content
        self.headers: dict[str, str] = {}

    def json(self) -> dict[str, Any]:
        return {
            "model": "model-x",
            "choices": [{"message": {"content": self.content}}],
            "usage": {"prompt_tokens": 11, "completion_tokens": 3},
        }


class Transport:
    def __init__(self, *responses: object) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def post(self, url: str, **kwargs: Any) -> Any:
        self.calls.append({"url": url, **kwargs})
        response = self.responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        return response


def _client(
    *responses: object, sleeps: list[float] | None = None
) -> tuple[OpenAICompatibleClient, Transport]:
    transport = Transport(*responses)
    client = OpenAICompatibleClient(
        OpenAICompatibleConfig("https://service.example/v1", "model-x", "secret"),
        transport,
        sleep=(sleeps if sleeps is not None else []).append,
    )
    return client, transport


def _system_prompt(call: dict[str, Any]) -> str:
    messages = call["json"]["messages"]
    assert messages[0]["role"] == "system"
    prompt: str = messages[0]["content"]
    return prompt


def test_client_posts_json_authenticates_and_returns_typed_choice() -> None:
    transport = Transport(
        Response(
            json.dumps(
                {
                    "choice": "yes",
                    "probabilities": {"yes": 0.8, "no": 0.2},
                    "confidence": 0.7,
                }
            )
        )
    )
    secret = "synthetic-secret"
    client = OpenAICompatibleClient(
        OpenAICompatibleConfig("https://service.example/v1", "model-x", secret),
        transport,
    )
    result = client.decide(
        question="Choose",
        response_type="choice",
        options=[
            {"id": "yes", "description": "affirm"},
            {"id": "no", "description": "decline"},
        ],
        state="context",
    )
    assert isinstance(result, ChoiceDecision)
    assert result.choice == "yes"
    request = transport.calls[0]
    assert request["url"] == "https://service.example/v1/chat/completions"
    assert request["headers"]["Authorization"] == f"Bearer {secret}"
    assert secret not in repr(client.config)
    assert request["json"]["model"] == "model-x"
    assert '"choice":"<option id>"' in _system_prompt(request)
    assert '"probabilities"' in _system_prompt(request)
    assert '"confidence":<number from 0 to 1>' in _system_prompt(request)


def test_decide_many_parses_independent_answers() -> None:
    content = {
        "answers": {
            "one": {"choice": "a", "probabilities": {"a": 1}, "confidence": 0.9},
            "two": {"choice": "b", "probabilities": {"b": 1}, "confidence": 0.8},
        }
    }
    client, transport = _client(Response(json.dumps(content)))
    result = client.decide_many(
        questions={"one": "first", "two": "second"},
        options={"one": [{"id": "a"}], "two": [{"id": "b"}]},
        state="context",
    )
    assert isinstance(result, MultiChoiceDecision)
    assert result.answers["two"].choice == "b"
    assert result.prompt_tokens == 11 and result.output_tokens == 3
    assert result.client_latency_ms is not None
    assert '"answers":{"<question key>"' in _system_prompt(transport.calls[0])
    assert "Each choice must be a supplied option id" in _system_prompt(
        transport.calls[0]
    )
    user_prompt = json.loads(transport.calls[0]["json"]["messages"][1]["content"])
    assert user_prompt["required_response_shape"] == (
        '{"answers":{"<question key>":{"choice":"<option id>",'
        '"probabilities":{"<option id>":<number from 0 to 1>},'
        '"confidence":<number from 0 to 1>}}}'
    )
    assert user_prompt["questions"] == {"one": "first", "two": "second"}
    assert user_prompt["options"] == {"one": [{"id": "a"}], "two": [{"id": "b"}]}


def test_score_prompt_uses_real_option_ids_and_scale() -> None:
    options = [
        {
            "id": "poor-fit",
            "label": "Poor fit",
            "description": "The candidate is a poor fit for this project.",
        },
        {
            "id": "strong-fit",
            "label": "Strong fit",
            "description": "The candidate is a strong fit for this project.",
        },
    ]
    client, transport = _client(
        Response(
            json.dumps(
                {
                    "choice": 0.6,
                    "probabilities": {"poor-fit": 0.3, "strong-fit": 0.7},
                    "confidence": 0.75,
                }
            )
        )
    )
    result = client.decide(
        question="Rate", response_type="score", options=options, state=""
    )
    assert isinstance(result, ScoreDecision) and result.score == 0.6
    assert result.legend == {item["id"]: item["description"] for item in options}
    assert result.probabilities == {"poor-fit": 0.3, "strong-fit": 0.7}
    assert result.confidence == 0.75
    prompt = _system_prompt(transport.calls[0])
    assert "poor-fit" in prompt and "strong-fit" in prompt
    assert "0 fully matches the first option" in prompt
    assert "1 fully matches the last option" in prompt


@pytest.mark.parametrize(
    "content",
    [
        json.dumps(
            {
                "choice": 0.5,
                "probabilities": {"Poor fit": 0.3, "Strong fit": 0.7},
                "confidence": 0.8,
            }
        ),
        json.dumps(
            {
                "choice": 1.1,
                "probabilities": {"poor-fit": 0.3, "strong-fit": 0.7},
                "confidence": 0.8,
            }
        ),
    ],
)
def test_score_rejects_label_probability_keys_and_out_of_range_score(
    content: str,
) -> None:
    client, _ = _client(Response(content))
    options = [
        {"id": "poor-fit", "label": "Poor fit", "description": "poor"},
        {"id": "strong-fit", "label": "Strong fit", "description": "strong"},
    ]
    with pytest.raises(DecisionFailure) as error:
        client.decide(question="Rate", response_type="score", options=options, state="")
    assert error.value.category == DecisionFailureCategory.MALFORMED_RESPONSE


def test_noul_prompt_requires_number_between_zero_and_one_without_options() -> None:
    client, transport = _client(Response(json.dumps({"choice": 0.8})))
    result = client.decide(
        question="Certain?", response_type="noul", options=[], state=""
    )
    assert isinstance(result, NoulDecision) and result.noul == 0.8
    assert result.probabilities == {}
    assert result.confidence is None
    prompt = _system_prompt(transport.calls[0])
    assert '"choice":<number from 0 to 1>' in prompt
    assert "no options or probabilities are required" in prompt


def test_json_fence_is_accepted() -> None:
    content = "```json\n" + json.dumps({"choice": 0.4}) + "\n```"
    client, _ = _client(Response(content))
    result = client.decide(question="q", response_type="noul", options=[], state="")
    assert isinstance(result, NoulDecision) and result.noul == 0.4


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        json.dumps({"choice": "bad", "probabilities": {"yes": 1}, "confidence": 1}),
        json.dumps({"choice": "yes", "probabilities": {"yes": 1}, "confidence": 2}),
    ],
)
def test_invalid_model_response_fails_closed(content: str) -> None:
    client, _ = _client(Response(content))
    with pytest.raises(DecisionFailure) as error:
        client.decide(
            question="q", response_type="choice", options=[{"id": "yes"}], state="s"
        )
    assert error.value.category == DecisionFailureCategory.MALFORMED_RESPONSE


def test_http_failure_maps_to_neutral_decision_failure() -> None:
    client, _ = _client(Response("{}", 401))
    with pytest.raises(DecisionFailure) as error:
        client.decide(
            question="q", response_type="choice", options=[{"id": "x"}], state="s"
        )
    assert error.value.category == DecisionFailureCategory.AUTHENTICATION


@pytest.mark.parametrize(
    "status,category",
    [
        (400, DecisionFailureCategory.INVALID_REQUEST),
        (401, DecisionFailureCategory.AUTHENTICATION),
        (404, DecisionFailureCategory.UNKNOWN_MODEL),
        (429, DecisionFailureCategory.RATE_LIMITED),
    ],
)
def test_http_status_failures_map_to_neutral_categories(
    status: int, category: DecisionFailureCategory
) -> None:
    responses: list[object] = [Response("{}", status)]
    if status == 429:
        responses *= 3
    client, _ = _client(*responses)
    with pytest.raises(DecisionFailure) as error:
        client.decide(
            question="q", response_type="choice", options=[{"id": "x"}], state="s"
        )
    assert error.value.category is category


def test_retryable_status_and_connect_errors_retry_then_succeed() -> None:
    sleeps: list[float] = []
    client, transport = _client(
        httpx.ConnectError("private host"),
        Response("{}", 503),
        Response(json.dumps({"choice": 0.5})),
        sleeps=sleeps,
    )
    result = client.decide(question="q", response_type="noul", options=[], state="")
    assert isinstance(result, NoulDecision) and result.noul == 0.5
    assert transport.calls and len(transport.calls) == 3
    assert sleeps == [0.5, 1.0]


def test_retries_are_bounded_to_three_attempts() -> None:
    client, transport = _client(
        Response("{}", 500), Response("{}", 500), Response("{}", 500)
    )
    with pytest.raises(DecisionFailure) as error:
        client.decide(question="q", response_type="noul", options=[], state="")
    assert error.value.category is DecisionFailureCategory.TRANSPORT
    assert len(transport.calls) == 3


def test_factory_uses_secret_store_then_environment_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = {
        "provider": "openai_compatible",
        "endpoint_url": "https://service.example/v1",
        "model": "model-x",
        "auth_reference": "account",
        "connect_timeout_seconds": 5,
        "request_timeout_seconds": 12,
        "keep_alive": None,
        "compute_target": "remote",
    }
    config = GlobalConfig.model_validate(
        {
            "schema_version": 1,
            "decider": data,
            "harness": {"name": "OpenCode", "model_preferences": []},
        }
    )

    class Store:
        def lookup(self, reference: str) -> str | None:
            assert reference == "account"
            return None

        def has(self, reference: str) -> bool:
            return False

        def store(
            self, reference: str, secret: str, *, confirm_replace: bool = False
        ) -> None:
            raise AssertionError

    monkeypatch.setenv("HARPIA_DECIDER_API_KEY", "environment-secret")
    service = create_decision_service(config, secret_store=Store())
    assert isinstance(service.client, OpenAICompatibleClient)
    assert service.client.config.credential == "environment-secret"


def test_openai_compatible_settings_require_http_endpoint_and_reference() -> None:
    base = {
        "provider": "openai_compatible",
        "endpoint_url": "https://service.example/v1",
        "model": "model-x",
        "auth_reference": "account",
        "connect_timeout_seconds": 5,
        "request_timeout_seconds": 12,
        "keep_alive": None,
        "compute_target": "remote",
    }
    assert DeciderSettings.model_validate(base).provider == "openai_compatible"
    for changes in (
        {"endpoint_url": "ftp://service.example/v1"},
        {"auth_reference": None},
        {"model": None},
    ):
        with pytest.raises(ValueError):
            DeciderSettings.model_validate({**base, **changes})
