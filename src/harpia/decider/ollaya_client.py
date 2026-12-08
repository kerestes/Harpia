"""Typed HTTP adapter for the configured Ollaya ``/api/decide`` endpoint."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any, Protocol

import httpx

from .contracts import (
    ChoiceDecision,
    Decision,
    DecisionFailure,
    DecisionFailureCategory,
    MultiChoiceDecision,
    NoulDecision,
    ScoreDecision,
)

_MAX_ATTEMPTS = 3
_LAST_ATTEMPT = _MAX_ATTEMPTS - 1


class OllayaError(DecisionFailure, ValueError):
    """Base error for an unusable Ollaya decision."""

    category = DecisionFailureCategory.MALFORMED_RESPONSE

    def __init__(self, message: str) -> None:
        DecisionFailure.__init__(self, self.category, message)


class OllayaHTTPError(OllayaError):
    """The decision endpoint did not return success."""

    category = DecisionFailureCategory.TRANSPORT


class OllayaResponseError(OllayaError):
    """The endpoint returned a malformed or incomplete decision."""


class OllayaModelError(OllayaResponseError):
    """The response was produced by an unexpected model."""

    category = DecisionFailureCategory.MODEL_MISMATCH


class OllayaStateTruncatedError(OllayaResponseError):
    """Ollaya discarded part of the supplied state."""

    category = DecisionFailureCategory.STATE_TRUNCATED


@dataclass(frozen=True)
class OllayaConfig:
    endpoint_url: str
    model: str
    timeout_seconds: float


class DecisionTransport(Protocol):
    def post(self, url: str, *, json: Mapping[str, Any], timeout: float) -> Any:
        """Post a JSON request and return a response-like object."""


class HttpxDecisionTransport:
    def post(
        self, url: str, *, json: Mapping[str, Any], timeout: float
    ) -> httpx.Response:
        return httpx.post(url, json=json, timeout=timeout)


def _number(
    value: object, *, probability: bool = False, duration: bool = False
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise OllayaResponseError("numeric Ollaya field is malformed")
    number = float(value)
    if (
        not math.isfinite(number)
        or (probability and not 0 <= number <= 1)
        or (duration and number < 0)
    ):
        raise OllayaResponseError("numeric Ollaya field is out of range")
    return number


def _probabilities(value: object) -> dict[str, float]:
    if not isinstance(value, Mapping) or not value:
        raise OllayaResponseError("probabilities are required")
    result: dict[str, float] = {}
    for key, probability in value.items():
        if not isinstance(key, str) or not key.strip():
            raise OllayaResponseError("probability labels are malformed")
        result[key] = _number(probability, probability=True)
    return result


def _optional_number(value: object, *, duration: bool = False) -> int | float | None:
    if value is None:
        return None
    return _number(value, duration=duration)


def _optional_count(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise OllayaResponseError("token count is malformed")
    return value


class OllayaClient:
    """Call Ollaya with injected transport and validate its typed result."""

    def __init__(
        self,
        config: OllayaConfig,
        transport: DecisionTransport | None = None,
        *,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self._transport = transport or HttpxDecisionTransport()
        self._sleep = sleep

    def _post(self, url: str, payload: Mapping[str, Any]) -> Any:
        for attempt in range(_MAX_ATTEMPTS):
            try:
                response = self._transport.post(
                    url, json=payload, timeout=self.config.timeout_seconds
                )
            except (
                httpx.HTTPError,
                OSError,
                TimeoutError,
                ConnectionError,
            ) as exc:
                if attempt < _LAST_ATTEMPT and _retryable_exception(exc):
                    self._sleep(_retry_delay(None, attempt))
                    continue
                raise OllayaHTTPError("Ollaya decision transport failed") from None
            status = getattr(response, "status_code", None)
            if status in {408, 429} or (
                isinstance(status, int) and 500 <= status < 600
            ):
                if attempt < _LAST_ATTEMPT:
                    self._sleep(_retry_delay(response, attempt))
                    continue
            return response
        raise AssertionError("retry loop exhausted without a response")

    def decide(
        self,
        *,
        question: str,
        response_type: str,
        options: Sequence[Mapping[str, str]],
        state: str,
    ) -> Decision:
        if response_type not in {"choice", "score", "noul"}:
            raise ValueError(f"unsupported response type: {response_type}")
        url = self.config.endpoint_url.rstrip("/") + "/api/decide"
        wire_decision: dict[str, Any] = {
            "type": response_type,
            "instructions": self._instructions(question, options),
        }
        if response_type in {"choice", "score"}:
            wire_decision["criteria"] = [option["id"] for option in options]
        payload = {
            "model": self.config.model,
            "state": state,
            "questions": {"decision": wire_decision},
        }
        response = self._post(url, payload)
        status = getattr(response, "status_code", None)
        if not isinstance(status, int) or not 200 <= status < 300:
            raise OllayaHTTPError(f"Ollaya /api/decide returned HTTP {status}")
        try:
            raw = response.json()
        except Exception as exc:  # transport-specific JSON errors are normalized
            raise OllayaResponseError("Ollaya response is not JSON") from exc
        parsed_decision = self._parse(raw, response_type)
        if isinstance(parsed_decision, ChoiceDecision):
            allowed = {option.get("id") for option in options}
            if allowed and parsed_decision.choice not in allowed:
                raise OllayaResponseError(
                    "choice answer is not one of the supplied options"
                )
        return parsed_decision

    def decide_many(
        self,
        *,
        questions: Mapping[str, str],
        state: str,
        options: Sequence[Mapping[str, str]]
        | Mapping[str, Sequence[Mapping[str, str]]],
    ) -> MultiChoiceDecision:
        """Ask independently keyed choice questions and validate every answer."""
        if not questions or any(
            not key or not prompt for key, prompt in questions.items()
        ):
            raise ValueError("questions must contain non-empty keys and prompts")

        def option_set(key: str) -> Sequence[Mapping[str, str]]:
            if isinstance(options, Mapping):
                selected = options.get(key)
                if selected is None:
                    raise ValueError(f"options are missing for question {key!r}")
                return selected
            return options

        wire_questions = {
            key: {
                "type": "choice",
                "instructions": self._instructions(prompt, option_set(key)),
                "criteria": [option["id"] for option in option_set(key)],
            }
            for key, prompt in questions.items()
        }
        started = time.monotonic()
        response = self._post(
            self.config.endpoint_url.rstrip("/") + "/api/decide",
            {
                "model": self.config.model,
                "state": state,
                "questions": wire_questions,
            },
        )
        client_latency_ms = (time.monotonic() - started) * 1000
        status = getattr(response, "status_code", None)
        if not isinstance(status, int) or not 200 <= status < 300:
            raise OllayaHTTPError(f"Ollaya /api/decide returned HTTP {status}")
        try:
            raw = response.json()
        except Exception as exc:
            raise OllayaResponseError("Ollaya response is not JSON") from exc
        if not isinstance(raw, Mapping):
            raise OllayaResponseError("Ollaya response must be an object")
        responding_model = self._model(raw.get("model"))
        truncated = raw.get("state_truncated")
        if truncated is not None and not isinstance(truncated, bool):
            raise OllayaResponseError("Ollaya truncation flag is malformed")
        if truncated:
            raise OllayaStateTruncatedError("Ollaya state was truncated")
        raw_answers = raw.get("answers")
        if not isinstance(raw_answers, Mapping) or set(raw_answers) != set(questions):
            raise OllayaResponseError("Ollaya answers do not match requested questions")
        parsed: dict[str, ChoiceDecision] = {}
        for key in questions:
            answer = raw_answers[key]
            if not isinstance(answer, Mapping):
                raise OllayaResponseError("Ollaya answer is missing")
            parsed_answer = self._parse(
                {
                    "model": responding_model,
                    "answer": answer,
                    "total_duration": raw.get("total_duration"),
                    "eval_duration": raw.get("eval_duration"),
                    "prompt_eval_count": raw.get("prompt_eval_count"),
                    "eval_count": raw.get("eval_count"),
                },
                "choice",
            )
            if not isinstance(parsed_answer, ChoiceDecision):
                raise OllayaResponseError("Ollaya choice answer is malformed")
            if parsed_answer.choice not in {
                option.get("id") for option in option_set(key)
            }:
                raise OllayaResponseError(
                    "choice answer is not one of the supplied options"
                )
            parsed[key] = parsed_answer
        return MultiChoiceDecision(
            responding_model,
            parsed,
            total_duration=_optional_number(raw.get("total_duration"), duration=True),
            eval_duration=_optional_number(raw.get("eval_duration"), duration=True),
            prompt_tokens=_optional_count(raw.get("prompt_eval_count")),
            output_tokens=_optional_count(raw.get("eval_count")),
            client_latency_ms=client_latency_ms,
        )

    @staticmethod
    def _instructions(question: str, options: Sequence[Mapping[str, str]]) -> str:
        rendered = "\n".join(
            f"- {option['id']}: {option['label']} — {option['description']}"
            for option in options
        )
        return f"{question}\nOptions:\n{rendered}" if rendered else question

    def _parse(self, raw: object, expected_type: str) -> Decision:
        if not isinstance(raw, Mapping):
            raise OllayaResponseError("Ollaya response must be an object")
        model = raw.get("model")
        model = self._model(model)
        truncated = raw.get("state_truncated")
        if truncated is not None and not isinstance(truncated, bool):
            raise OllayaResponseError("Ollaya truncation flag is malformed")
        if truncated is True:
            raise OllayaStateTruncatedError("Ollaya state was truncated")
        answer = raw.get("answer")
        if (
            answer is None
            and isinstance(raw.get("answers"), Mapping)
            and len(raw["answers"]) == 1
        ):
            answer = next(iter(raw["answers"].values()))
        if not isinstance(answer, Mapping):
            raise OllayaResponseError("Ollaya answer is missing")
        answer_type = answer.get("type", expected_type)
        if answer_type != expected_type:
            raise OllayaResponseError("Ollaya answer type does not match the question")
        raw_probabilities = answer.get("probabilities", raw.get("probabilities"))
        probabilities = (
            {}
            if expected_type == "noul" and raw_probabilities is None
            else _probabilities(raw_probabilities)
        )
        total_duration = raw.get("total_duration")
        eval_duration = raw.get("eval_duration")
        for duration_value in (total_duration, eval_duration):
            if duration_value is not None:
                _number(duration_value, duration=True)
        confidence = answer.get("confidence", raw.get("confidence"))
        if confidence is not None:
            confidence = _number(confidence, probability=True)
        legend = answer.get("legend", raw.get("legend"))
        if legend is not None:
            if not isinstance(legend, Mapping) or any(
                not isinstance(value, str) for value in legend.values()
            ):
                raise OllayaResponseError("legend is malformed")
        common = dict(
            model=model,
            probabilities=probabilities,
            duration=total_duration,
            total_duration=total_duration,
            eval_duration=eval_duration,
            prompt_tokens=_optional_count(raw.get("prompt_eval_count")),
            output_tokens=_optional_count(raw.get("eval_count")),
            confidence=confidence,
            legend=legend,
        )
        value = answer.get("value", answer.get(expected_type))
        if expected_type == "choice":
            if not isinstance(value, str) or not value.strip():
                raise OllayaResponseError("choice answer is malformed")
            return ChoiceDecision(choice=value, **common)
        number = _number(value)
        if expected_type == "score":
            return ScoreDecision(score=number, **common)
        return NoulDecision(noul=number, **common)

    @staticmethod
    def _model(value: object) -> str:
        if not isinstance(value, str) or not value.strip():
            raise OllayaModelError("Ollaya response model is missing or malformed")
        return value


def _retry_delay(response: object | None, attempt: int) -> float:
    """Return a bounded wait after retry number ``attempt`` (zero-based)."""
    retry_after = _retry_after_seconds(response)
    if retry_after is not None:
        return min(retry_after, 5.0)
    return 0.5 if attempt == 0 else 1.0


def _retry_after_seconds(response: object | None) -> float | None:
    if response is None:
        return None
    headers = getattr(response, "headers", None)
    if not isinstance(headers, Mapping):
        return None
    value: object = None
    for key, candidate in headers.items():
        if isinstance(key, str) and key.lower() == "retry-after":
            value = candidate
            break
    if not isinstance(value, str):
        return None
    value = value.strip()
    if value.isdigit():
        seconds = float(value)
    else:
        try:
            date = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
        if date.tzinfo is None:
            date = date.replace(tzinfo=UTC)
        seconds = (date - datetime.now(UTC)).total_seconds()
    if not math.isfinite(seconds) or seconds < 0:
        return None
    return seconds


def _retryable_exception(error: BaseException) -> bool:
    """Return whether the transport proves the request was not transmitted."""
    return isinstance(error, (httpx.ConnectError, httpx.ConnectTimeout))
