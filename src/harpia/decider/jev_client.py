"""Authenticated TypeSafe System One adapter for Jev."""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any, Protocol, cast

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

JEV_ENDPOINT = "https://api.typesafe.ai"
_MAX_ATTEMPTS = 3
_LAST_ATTEMPT = _MAX_ATTEMPTS - 1


class JevTransport(Protocol):
    def get(self, url: str, *, headers: Mapping[str, str], timeout: float) -> Any: ...

    def post(
        self,
        url: str,
        *,
        json: Mapping[str, Any],
        headers: Mapping[str, str],
        timeout: float,
    ) -> Any: ...


class HttpxJevTransport:
    def __init__(self, connect_timeout_seconds: float = 5) -> None:
        self._connect_timeout_seconds = connect_timeout_seconds

    def get(self, url: str, *, headers: Mapping[str, str], timeout: float) -> Any:
        return httpx.get(
            url,
            headers=headers,
            timeout=httpx.Timeout(timeout, connect=self._connect_timeout_seconds),
        )

    def post(
        self,
        url: str,
        *,
        json: Mapping[str, Any],
        headers: Mapping[str, str],
        timeout: float,
    ) -> Any:
        return httpx.post(
            url,
            json=json,
            headers=headers,
            timeout=httpx.Timeout(timeout, connect=self._connect_timeout_seconds),
        )


@dataclass(frozen=True)
class JevConfig:
    model: str
    credential: str = field(repr=False)
    timeout_seconds: float = 30
    connect_timeout_seconds: float = 5


class JevClient:
    """Translate neutral decision requests and TypeSafe responses."""

    def __init__(
        self,
        config: JevConfig,
        transport: JevTransport | None = None,
        *,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self._transport = transport or HttpxJevTransport(
            config.connect_timeout_seconds
        )
        self._sleep = sleep

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.config.credential}"}

    def _request(
        self, method: str, path: str, payload: Mapping[str, Any] | None = None
    ) -> Any:
        for attempt in range(_MAX_ATTEMPTS):
            try:
                if method == "GET":
                    response = self._transport.get(
                        JEV_ENDPOINT + path,
                        headers=self._headers,
                        timeout=self.config.timeout_seconds,
                    )
                else:
                    response = self._transport.post(
                        JEV_ENDPOINT + path,
                        json=payload or {},
                        headers=self._headers,
                        timeout=self.config.timeout_seconds,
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
                raise DecisionFailure(
                    DecisionFailureCategory.TRANSPORT, "Jev transport failed"
                ) from None
            status: object = getattr(response, "status_code", None)
            if _retryable_status(status) and attempt < _LAST_ATTEMPT:
                self._sleep(_retry_delay(response, attempt))
                continue
            break
        else:
            raise AssertionError("retry loop exhausted without a response")
        status = getattr(response, "status_code", None)
        if not isinstance(status, int):
            raise DecisionFailure(
                DecisionFailureCategory.TRANSPORT, "Jev request failed"
            )
        if not 200 <= status < 300:
            categories = {
                400: DecisionFailureCategory.INVALID_REQUEST,
                422: DecisionFailureCategory.INVALID_REQUEST,
                401: DecisionFailureCategory.AUTHENTICATION,
                403: DecisionFailureCategory.AUTHENTICATION,
                404: DecisionFailureCategory.UNKNOWN_MODEL,
                429: DecisionFailureCategory.RATE_LIMITED,
            }
            category = categories.get(status, DecisionFailureCategory.TRANSPORT)
            raise DecisionFailure(category, "Jev request failed")
        try:
            return response.json()
        except Exception:
            raise DecisionFailure(
                DecisionFailureCategory.MALFORMED_RESPONSE,
                "Jev response is malformed",
            ) from None

    def list_models(self) -> list[Mapping[str, Any]]:
        raw = self._request("GET", "/v1/models")
        if not isinstance(raw, Mapping) or not isinstance(raw.get("models"), list):
            raise _malformed()
        for model in raw["models"]:
            if (
                not isinstance(model, Mapping)
                or not isinstance(model.get("name"), str)
                or not model["name"].strip()
            ):
                raise _malformed()
        return cast(list[Mapping[str, Any]], raw["models"])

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
        return self._decision(
            self._request(
                "POST",
                "/v1/systemone",
                {
                    "model": self.config.model,
                    "state": state,
                    "questions": {
                        "decision": _wire_question(question, response_type, options)
                    },
                },
            ),
            response_type,
            options,
        )

    def decide_many(
        self,
        *,
        questions: Mapping[str, str],
        options: Sequence[Mapping[str, str]]
        | Mapping[str, Sequence[Mapping[str, str]]],
        state: str,
    ) -> MultiChoiceDecision:
        if not questions or any(
            not key or not prompt for key, prompt in questions.items()
        ):
            raise ValueError("questions must contain non-empty keys and prompts")

        def choices(key: str) -> Sequence[Mapping[str, str]]:
            if isinstance(options, Mapping):
                selected = options.get(key)
                if selected is None:
                    raise ValueError(f"options are missing for question {key!r}")
                return selected
            return options

        started = time.monotonic()
        raw = self._request(
            "POST",
            "/v1/systemone",
            {
                "model": self.config.model,
                "state": state,
                "questions": {
                    key: _wire_question(prompt, "choice", choices(key))
                    for key, prompt in questions.items()
                },
            },
        )
        latency = (time.monotonic() - started) * 1000
        if not isinstance(raw, Mapping) or not isinstance(raw.get("answers"), Mapping):
            raise _malformed()
        _check_truncation(raw)
        usage = _required_usage(raw.get("usage"))
        if set(raw["answers"]) != set(questions):
            raise _malformed()
        model = _model(raw.get("model"))
        parsed: dict[str, ChoiceDecision] = {}
        for key in questions:
            answer = self._parse_answer(
                raw["answers"][key], "choice", choices(key), raw
            )
            if not isinstance(answer, ChoiceDecision):
                raise _malformed()
            parsed[key] = answer
        return MultiChoiceDecision(
            model,
            parsed,
            prompt_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
            client_latency_ms=latency,
        )

    def _decision(
        self, raw: object, expected: str, options: Sequence[Mapping[str, str]]
    ) -> Decision:
        if not isinstance(raw, Mapping) or not isinstance(raw.get("answers"), Mapping):
            raise _malformed()
        _check_truncation(raw)
        _required_usage(raw.get("usage"))
        answers = raw["answers"]
        if set(answers) != {"decision"}:
            raise _malformed()
        return self._parse_answer(answers["decision"], expected, options, raw)

    def _parse_answer(
        self,
        value: object,
        expected: str,
        options: Sequence[Mapping[str, str]],
        parent: Mapping[str, Any] | None = None,
    ) -> Decision:
        if not isinstance(value, Mapping) or value.get("type") != expected:
            raise _malformed()
        parent = parent or {}
        model = _model(parent.get("model", value.get("model")))
        answer = value.get("value", value.get(expected))
        raw_probabilities = value.get("probabilities")
        probabilities = (
            {}
            if expected == "noul" and raw_probabilities is None
            else _probabilities(raw_probabilities)
        )
        usage = parent.get("usage", value.get("usage"))
        confidence_value = value.get("confidence")
        if expected in {"choice", "score"} and confidence_value is None:
            raise _malformed()
        confidence = (
            None
            if confidence_value is None
            else _number(confidence_value, probability=True)
        )
        prompt_tokens = _usage(usage, "input_tokens")
        output_tokens = _usage(usage, "output_tokens")
        if expected == "choice":
            if not isinstance(answer, str) or not answer:
                raise _malformed()
            allowed = {item.get("id") for item in options}
            if answer not in allowed:
                raise _malformed()
            return ChoiceDecision(
                model=model,
                probabilities=probabilities,
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
                confidence=confidence,
                choice=answer,
            )
        number = _number(answer, probability=expected == "noul")
        if expected == "score":
            legend = value.get("legend")
            if (
                not isinstance(legend, Mapping)
                or not legend
                or any(not isinstance(label, str) for label in legend.values())
            ):
                raise _malformed()
            return ScoreDecision(
                model=model,
                probabilities=probabilities,
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
                confidence=confidence,
                score=number,
                legend=legend,
            )
        return NoulDecision(
            model=model,
            probabilities=probabilities,
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
            confidence=confidence,
            noul=number,
        )


def _wire_question(
    prompt: str, response_type: str, options: Sequence[Mapping[str, str]]
) -> dict[str, Any]:
    result: dict[str, Any] = {"type": response_type, "instructions": prompt}
    if response_type == "choice":
        result["criteria"] = {item["id"]: item["description"] for item in options}
    elif response_type == "score":
        result["criteria"] = [item["description"] for item in options]
    return result


def _number(value: object, *, probability: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _malformed()
    try:
        result = float(value)
    except OverflowError:
        raise _malformed() from None
    if not math.isfinite(result) or (probability and not 0 <= result <= 1):
        raise _malformed()
    return result


def _probabilities(value: object) -> dict[str, float]:
    if not isinstance(value, Mapping) or not value:
        raise _malformed()
    if any(not isinstance(key, str) or not key for key in value):
        raise _malformed()
    return {
        key: _number(probability, probability=True)
        for key, probability in value.items()
    }


def _usage(value: object, field_name: str) -> int | None:
    if value is None:
        return None
    if not isinstance(value, Mapping):
        raise _malformed()
    count = value.get(field_name)
    if count is None:
        return None
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise _malformed()
    return count


def _required_usage(value: object) -> dict[str, int | None]:
    if not isinstance(value, Mapping):
        raise _malformed()
    parsed: dict[str, int | None] = {}
    for field_name in ("input_tokens", "output_tokens"):
        parsed[field_name] = _usage(value, field_name)
        if parsed[field_name] is None:
            raise _malformed()
    return parsed


def _model(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DecisionFailure(
            DecisionFailureCategory.MODEL_MISMATCH,
            "Jev response model identity is missing or malformed",
        )
    return value


def _check_truncation(raw: Mapping[str, Any]) -> None:
    truncated = raw.get("state_truncated")
    if truncated is not None and not isinstance(truncated, bool):
        raise _malformed()
    if truncated is True:
        raise DecisionFailure(
            DecisionFailureCategory.STATE_TRUNCATED, "Jev state was truncated"
        )


def _malformed() -> DecisionFailure:
    return DecisionFailure(
        DecisionFailureCategory.MALFORMED_RESPONSE, "Jev response is malformed"
    )


def _retryable_status(status: object) -> bool:
    return status in {408, 429} or (
        isinstance(status, int) and 500 <= status < 600
    )


def _retry_delay(response: object | None, attempt: int) -> float:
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
