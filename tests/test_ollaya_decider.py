from typing import Any

import httpx
import pytest

from harpia.decider.contracts import DecisionFailure, DecisionFailureCategory
from harpia.decider.ollaya_client import (
    ChoiceDecision,
    NoulDecision,
    OllayaClient,
    OllayaConfig,
    OllayaHTTPError,
    OllayaModelError,
    OllayaResponseError,
    OllayaStateTruncatedError,
    ScoreDecision,
)


class Response:
    status_code = 200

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


class FakeTransport:
    def __init__(self, response: Response) -> None:
        self.response = response
        self.calls: list[tuple[str, dict[str, Any], float]] = []

    def post(self, url: str, *, json: dict[str, Any], timeout: float) -> Response:
        self.calls.append((url, json, timeout))
        return self.response


def client(payload: Any, status: int = 200) -> tuple[OllayaClient, FakeTransport]:
    transport = FakeTransport(Response(payload, status))
    return OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5), transport
    ), transport


def payload(answer: dict[str, Any], **extra: Any) -> dict[str, Any]:
    return {
        "model": "model-x",
        "answers": {"decision": answer},
        "probabilities": {"yes": 0.8, "no": 0.2},
        "total_duration": 12,
        "eval_duration": 8,
        **extra,
    }


def test_typed_answers_and_configured_endpoint() -> None:
    c, transport = client(payload({"type": "choice", "choice": "yes"}))
    result = c.decide(question="q", response_type="choice", options=[], state={})
    assert isinstance(result, ChoiceDecision)
    assert result.choice == "yes"
    assert transport.calls[0][0] == "https://configured.example/api/decide"
    assert transport.calls[0][2] == 2.5
    assert transport.calls[0][1]["questions"]["decision"] == {
        "type": "choice",
        "instructions": "q",
        "criteria": [],
    }
    assert result.total_duration == 12 and result.eval_duration == 8

    c, _ = client(
        payload(
            {"type": "score", "score": 0.4},
            legend={0: "poor-fit", 1: "strong-fit"},
            confidence=0.7,
        )
    )
    result = c.decide(question="q", response_type="score", options=[], state={})
    assert isinstance(result, ScoreDecision)
    assert (
        result.score == 0.4
        and result.legend == {0: "poor-fit", 1: "strong-fit"}
        and result.confidence == 0.7
    )

    c, transport = client(
        {"model": "model-x", "answers": {"decision": {"type": "noul", "noul": 0.25}}}
    )
    result = c.decide(question="q", response_type="noul", options=[], state={})
    assert isinstance(result, NoulDecision) and result.noul == 0.25
    assert not isinstance(result.noul, bool)
    assert "criteria" not in transport.calls[0][1]["questions"]["decision"]


def test_effective_model_and_optional_metadata_are_normalized() -> None:
    response = payload(
        {"type": "choice", "choice": "stable-id"},
        model="responding-model",
        total_duration=None,
        eval_duration=None,
    )
    response.pop("prompt_eval_count", None)
    response.pop("eval_count", None)
    c, _ = client(response)
    result = c.decide(
        question="q",
        response_type="choice",
        options=[{"id": "stable-id", "label": "Shown", "description": "Meaning"}],
        state="{}",
    )
    assert result.model == "responding-model"
    assert result.choice == "stable-id"
    assert result.prompt_tokens is None and result.output_tokens is None
    assert result.total_duration is None and result.eval_duration is None


def test_option_ids_and_score_order_are_preserved_on_wire() -> None:
    options = [
        {"id": "second", "label": "Second", "description": "Second level"},
        {"id": "first", "label": "First", "description": "First level"},
    ]
    c, transport = client(
        payload({"type": "score", "score": 0.25, "legend": {0: "second", 1: "first"}})
    )
    result = c.decide(
        question="q", response_type="score", options=options, state="{}"
    )
    assert transport.calls[0][1]["questions"]["decision"]["criteria"] == [
        "second",
        "first",
    ]
    assert result.legend == {0: "second", 1: "first"}


def test_malformed_probability_model_status_and_truncation_are_errors() -> None:
    c, _ = client(
        payload({"type": "choice", "choice": "yes"}, probabilities={"yes": 2})
    )
    with pytest.raises(OllayaResponseError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client(payload({"type": "choice", "choice": "yes"}, state_truncated=True))
    with pytest.raises(OllayaStateTruncatedError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client({"model": "model-x"})
    with pytest.raises(OllayaResponseError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client({"model": ""})
    with pytest.raises(OllayaModelError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client({}, 500)
    with pytest.raises(OllayaHTTPError):
        c.decide(question="q", response_type="choice", options=[], state={})


def test_expected_transport_exceptions_use_neutral_contract_and_legacy_error() -> None:
    class BrokenTransport:
        def __init__(self) -> None:
            self.calls = 0

        def post(self, url: str, *, json: object, timeout: float) -> object:
            self.calls += 1
            raise TimeoutError("private endpoint detail")

    transport = BrokenTransport()
    c = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5), transport
    )
    with pytest.raises(OllayaHTTPError) as error:
        c.decide(question="q", response_type="choice", options=[], state="{}")
    assert isinstance(error.value, DecisionFailure)
    assert error.value.category is DecisionFailureCategory.TRANSPORT
    assert "private endpoint detail" not in str(error.value)
    assert transport.calls == 1


def test_ollaya_retries_transient_failures_with_bounded_injected_waits() -> None:
    class SequenceTransport:
        def __init__(self) -> None:
            self.responses: list[object] = [
                Response({}, 503),
                Response({}, 503),
                Response(payload({"type": "choice", "choice": "yes"})),
            ]
            self.calls = 0

        def post(self, url: str, *, json: object, timeout: float) -> object:
            del url, json, timeout
            self.calls += 1
            return self.responses.pop(0)

    waits: list[float] = []
    transport = SequenceTransport()
    client = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5),
        transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )

    result = client.decide(
        question="q", response_type="choice", options=[], state="{}"
    )

    assert result.choice == "yes"
    assert transport.calls == 3
    assert waits == [0.5, 1.0]


@pytest.mark.parametrize(
    "terminal_error",
    [
        httpx.ReadTimeout("response not ready"),
        httpx.WriteTimeout("request was not sent"),
        TimeoutError("generic timeout"),
        OSError("unclassified operating-system failure"),
        httpx.WriteError("unclassified write failure"),
    ],
)
def test_ollaya_does_not_retry_ambiguous_or_unclassified_transport_failures(
    terminal_error: BaseException,
) -> None:
    class SequenceTransport:
        def __init__(self, responses: list[object]) -> None:
            self.responses = responses
            self.calls = 0

        def post(self, url: str, *, json: object, timeout: float) -> object:
            del url, json, timeout
            self.calls += 1
            response = (
                self.responses.pop(0)
                if len(self.responses) > 1
                else self.responses[0]
            )
            if isinstance(response, BaseException):
                raise response
            return response

    waits: list[float] = []
    terminal_transport = SequenceTransport([terminal_error])
    terminal_client = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5),
        terminal_transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )
    with pytest.raises(OllayaHTTPError):
        terminal_client.decide(
            question="q", response_type="choice", options=[], state="{}"
        )
    assert terminal_transport.calls == 1
    assert waits == []


def test_ollaya_honors_retry_after_cap_and_retries_safe_connection_failure() -> None:
    class SequenceTransport:
        def __init__(self, responses: list[object]) -> None:
            self.responses = responses
            self.calls = 0

        def post(self, url: str, *, json: object, timeout: float) -> object:
            del url, json, timeout
            self.calls += 1
            response = self.responses.pop(0)
            if isinstance(response, BaseException):
                raise response
            return response

    waits: list[float] = []
    retry_transport = SequenceTransport(
        [
            Response({}, 429, {"Retry-After": "9"}),
            Response(payload({"type": "choice", "choice": "yes"})),
        ]
    )
    retry_client = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5),
        retry_transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )
    assert retry_client.decide(
        question="q", response_type="choice", options=[], state="{}"
    ).choice == "yes"
    assert waits == [5.0]

    connection_transport = SequenceTransport(
        [
            httpx.ConnectTimeout("connection was not established"),
            Response(payload({"type": "choice", "choice": "yes"})),
        ]
    )
    connection_client = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5),
        connection_transport,  # type: ignore[arg-type]
        sleep=waits.append,
    )
    assert connection_client.decide(
        question="q", response_type="choice", options=[], state="{}"
    ).choice == "yes"
    assert connection_transport.calls == 2
    assert waits == [5.0, 0.5]

    invalid_metadata_transport = SequenceTransport(
        [
            Response({}, 503, {"Retry-After": "not-a-delay"}),
            Response(payload({"type": "choice", "choice": "yes"})),
        ]
    )
    invalid_metadata_waits: list[float] = []
    invalid_metadata_client = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5),
        invalid_metadata_transport,  # type: ignore[arg-type]
        sleep=invalid_metadata_waits.append,
    )
    assert invalid_metadata_client.decide(
        question="q", response_type="choice", options=[], state="{}"
    ).choice == "yes"
    assert invalid_metadata_waits == [0.5]


@pytest.mark.parametrize("duration_field", ["total_duration", "eval_duration"])
def test_negative_durations_are_rejected(duration_field: str) -> None:
    c, _ = client(payload({"type": "choice", "choice": "yes"}, **{duration_field: -1}))
    with pytest.raises(OllayaResponseError):
        c.decide(question="q", response_type="choice", options=[], state="{}")


def test_malformed_nested_answer_shapes_are_rejected() -> None:
    malformed = [
        {"model": "model-x", "answers": {"decision": []}},
        {
            "model": "model-x",
            "answers": {"decision": {"type": "choice", "value": 3}},
        },
        {
            "model": "model-x",
            "answers": {"decision": {"type": "score", "value": "high"}},
        },
    ]
    for response in malformed:
        c, _ = client(response)
        with pytest.raises(OllayaResponseError):
            c.decide(question="q", response_type="choice", options=[], state="{}")


def test_invalid_nested_choice_is_rejected() -> None:
    c, _ = client(payload({"type": "choice", "value": "not-allowed"}))
    with pytest.raises(OllayaResponseError, match="not one of"):
        c.decide(
            question="q",
            response_type="choice",
            options=[{"id": "allowed", "label": "Allowed", "description": ""}],
            state="{}",
        )


def test_multi_choice_decision_validates_exact_answer_set() -> None:
    answers = ("yes", "no", "unclear")
    answer_probabilities = {"yes": 0.8, "no": 0.1, "unclear": 0.1}
    transport = FakeTransport(
        Response(
            {
                "model": "model-x",
                "state_truncated": False,
                "answers": {
                    "qa-regression-reviewer": {
                        "type": "choice",
                        "choice": "yes",
                        "probabilities": answer_probabilities,
                    },
                    "mcp-protocol-reviewer": {
                        "type": "choice",
                        "choice": "unclear",
                        "probabilities": answer_probabilities,
                    },
                },
            }
        )
    )
    c = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5), transport
    )
    result = c.decide_many(
        questions={
            "qa-regression-reviewer": "Need QA?",
            "mcp-protocol-reviewer": "Need MCP?",
        },
        options=[
            {"id": answer, "label": answer, "description": answer} for answer in answers
        ],
        state="signed-header",
    )
    assert {key: item.choice for key, item in result.answers.items()} == {
        "qa-regression-reviewer": "yes",
        "mcp-protocol-reviewer": "unclear",
    }
    assert transport.calls[0][1]["state"] == "signed-header"
    assert transport.calls[0][0] == "https://configured.example/api/decide"
    assert transport.calls[0][2] == 2.5
    assert transport.calls[0][1]["model"] == "model-x"
    assert set(transport.calls[0][1]["questions"]) == {
        "qa-regression-reviewer",
        "mcp-protocol-reviewer",
    }


def test_multi_choice_rejects_malformed_answers_and_truncated_state() -> None:
    options = [
        {"id": value, "label": value, "description": value}
        for value in ("yes", "no", "unclear")
    ]
    questions = {"qa-regression-reviewer": "Need QA?"}
    responses = [
        {"model": "model-x", "state_truncated": False, "answers": {}},
        {
            "model": "model-x",
            "state_truncated": False,
            "answers": {
                "qa-regression-reviewer": {
                    "type": "choice",
                    "choice": "other",
                    "probabilities": {"yes": 1.0},
                }
            },
        },
        {
            "model": "model-x",
            "state_truncated": True,
            "answers": {
                "qa-regression-reviewer": {
                    "type": "choice",
                    "choice": "yes",
                    "probabilities": {"yes": 1.0},
                }
            },
        },
        {
            "model": "model-x",
            "state_truncated": "false",
            "answers": {
                "qa-regression-reviewer": {
                    "type": "choice",
                    "choice": "yes",
                    "probabilities": {"yes": 1.0},
                }
            },
        },
    ]
    for payload_value in responses:
        c, _ = client(payload_value)
        with pytest.raises(OllayaResponseError):
            c.decide_many(questions=questions, options=options, state="header")


def test_multi_choice_supports_distinct_option_sets() -> None:
    transport = FakeTransport(
        Response(
            {
                "model": "model-x",
                "state_truncated": False,
                "answers": {
                    "evidence": {
                        "type": "choice",
                        "choice": "aligned",
                        "probabilities": {"aligned": 0.9, "unclear": 0.1},
                    },
                    "scope": {
                        "type": "choice",
                        "choice": "within",
                        "probabilities": {"within": 0.9, "outside": 0.1},
                    },
                },
            }
        )
    )
    c = OllayaClient(
        OllayaConfig("https://configured.example", "model-x", 2.5), transport
    )
    result = c.decide_many(
        questions={"evidence": "Evidence?", "scope": "Scope?"},
        options={
            "evidence": [
                {"id": "aligned", "label": "aligned", "description": ""},
                {"id": "unclear", "label": "unclear", "description": ""},
            ],
            "scope": [
                {"id": "within", "label": "within", "description": ""},
                {"id": "outside", "label": "outside", "description": ""},
            ],
        },
        state="{}",
    )
    wire = transport.calls[0][1]["questions"]
    assert wire["evidence"]["criteria"] == ["aligned", "unclear"]
    assert wire["scope"]["criteria"] == ["within", "outside"]
    assert result.answers["scope"].choice == "within"


def test_multi_choice_accepts_missing_optional_metadata_and_effective_model() -> None:
    c, _ = client(
        {
            "model": "responding-model",
            "answers": {
                "gate": {
                    "type": "choice",
                    "value": "stable-id",
                    "probabilities": {"stable-id": 1.0},
                }
            },
        }
    )
    result = c.decide_many(
        questions={"gate": "Need this?"},
        options=[{"id": "stable-id", "label": "Stable", "description": "Meaning"}],
        state="{}",
    )
    assert result.model == "responding-model"
    assert result.answers["gate"].model == "responding-model"
    assert result.answers["gate"].choice == "stable-id"
    assert result.prompt_tokens is None and result.output_tokens is None
    assert result.total_duration is None and result.eval_duration is None


def test_disabled_provider_fails_before_constructing_http_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import harpia.decider.factory as factory
    from harpia.config.global_config import GlobalConfig
    from harpia.decider.factory import DecisionUnavailableError

    def unexpected_client(*args: object, **kwargs: object) -> object:
        raise AssertionError("disabled provider must not create an HTTP client")

    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "none",
            "endpoint_url": None,
            "model": None,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 120,
            "keep_alive": None,
            "compute_target": "unknown",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    monkeypatch.setattr(factory, "OllayaClient", unexpected_client)

    with pytest.raises(DecisionUnavailableError):
        factory.create_decision_service(config)
