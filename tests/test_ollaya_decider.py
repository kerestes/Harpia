from typing import Any

import pytest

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

    def __init__(self, payload: Any, status_code: int = 200) -> None:
        self.payload = payload
        self.status_code = status_code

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


def test_malformed_probability_model_status_and_truncation_are_errors() -> None:
    c, _ = client(
        payload({"type": "choice", "choice": "yes"}, probabilities={"yes": 2})
    )
    with pytest.raises(OllayaResponseError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client(payload({"type": "choice", "choice": "yes"}, state_truncated=True))
    with pytest.raises(OllayaStateTruncatedError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client({"model": "other"})
    with pytest.raises(OllayaModelError):
        c.decide(question="q", response_type="choice", options=[], state={})
    c, _ = client({}, 500)
    with pytest.raises(OllayaHTTPError):
        c.decide(question="q", response_type="choice", options=[], state={})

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
    c, _ = client(
        payload({"type": "choice", "value": "not-allowed"})
    )
    with pytest.raises(OllayaResponseError, match="not one of"):
        c.decide(
            question="q",
            response_type="choice",
            options=[{"id": "allowed", "label": "Allowed", "description": ""}],
            state="{}",
        )
