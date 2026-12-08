"""Provider-neutral System One decision result contracts."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum


class DecisionFailureCategory(StrEnum):
    """Provider-neutral expected failure categories from a decision service."""

    TRANSPORT = "transport"
    MALFORMED_RESPONSE = "malformed_response"
    MODEL_MISMATCH = "model_mismatch"
    STATE_TRUNCATED = "state_truncated"
    AUTHENTICATION = "authentication"
    UNKNOWN_MODEL = "unknown_model"
    INVALID_REQUEST = "invalid_request"
    RATE_LIMITED = "rate_limited"


class DecisionFailure(Exception):
    """An expected decider failure, classified without provider details."""

    def __init__(self, category: DecisionFailureCategory, message: str = "") -> None:
        super().__init__(message)
        self.category = category


@dataclass(frozen=True)
class Decision:
    model: str
    probabilities: dict[str, float]
    duration: int | float | None = None
    confidence: float | None = None
    legend: Mapping[object, str] | None = None
    total_duration: int | float | None = None
    eval_duration: int | float | None = None
    prompt_tokens: int | None = None
    output_tokens: int | None = None


@dataclass(frozen=True)
class ChoiceDecision(Decision):
    choice: str = ""


@dataclass(frozen=True)
class ScoreDecision(Decision):
    score: float = 0.0


@dataclass(frozen=True)
class NoulDecision(Decision):
    noul: float = 0.0


@dataclass(frozen=True)
class MultiChoiceDecision:
    """Validated categorical answers from one batched decision request."""

    model: str
    answers: dict[str, ChoiceDecision]
    total_duration: int | float | None = None
    eval_duration: int | float | None = None
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    client_latency_ms: float | None = None
