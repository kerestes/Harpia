"""OpenAI-compatible chat-completions decision adapter.

Returned probabilities and confidence are model-provided estimates, not
statistical guarantees.
"""

from __future__ import annotations

import json
import math
import re
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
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
_FENCE = re.compile(r"^```(?:json)?\s*\n?(.*?)\n?```$", re.DOTALL | re.IGNORECASE)


class OpenAICompatibleTransport(Protocol):
    def post(
        self,
        url: str,
        *,
        json: Mapping[str, Any],
        headers: Mapping[str, str],
        timeout: float,
    ) -> Any: ...


class HttpxOpenAICompatibleTransport:
    def __init__(self, connect_timeout_seconds: float = 5) -> None:
        self.connect_timeout_seconds = connect_timeout_seconds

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
            timeout=httpx.Timeout(timeout, connect=self.connect_timeout_seconds),
        )


@dataclass(frozen=True)
class OpenAICompatibleConfig:
    endpoint_url: str
    model: str
    credential: str = field(repr=False)
    timeout_seconds: float = 30
    connect_timeout_seconds: float = 5


class OpenAICompatibleClient:
    """Translate typed decision requests to chat completions."""

    def __init__(
        self,
        config: OpenAICompatibleConfig,
        transport: OpenAICompatibleTransport | None = None,
        *,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self._transport = transport or HttpxOpenAICompatibleTransport(
            config.connect_timeout_seconds
        )
        self._sleep = sleep

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.config.credential}",
            "Content-Type": "application/json",
        }

    @property
    def _url(self) -> str:
        return self.config.endpoint_url.rstrip("/") + "/chat/completions"

    @staticmethod
    def _instructions(response_type: str, options: Sequence[Mapping[str, str]]) -> str:
        option_ids = [item.get("id", "") for item in options]
        if response_type == "choice":
            shape = (
                '{"choice":"<option id>","probabilities":'
                '{"<option id>":<number from 0 to 1>},'
                '"confidence":<number from 0 to 1>}'
            )
            detail = (
                f"choice must be one of {option_ids!r} and probabilities must "
                "map every option id to a number from 0 to 1."
            )
        elif response_type == "score":
            shape = (
                '{"choice":<number from 0 to 1>,"probabilities":'
                '{"<option id>":<number from 0 to 1>},'
                '"confidence":<number from 0 to 1>}'
            )
            detail = (
                f"choice is a score from 0 to 1, where 0 fully matches the "
                f"first option and 1 fully matches the last option. Options "
                f"are ordered as supplied. Probabilities must use exactly "
                f"these option ids: {option_ids!r}."
            )
        else:
            shape = '{"choice":<number from 0 to 1>}'
            detail = (
                "choice is the numeric noul value from 0 to 1; no options or "
                "probabilities are required."
            )
        return (
            "Return only a JSON object with exactly this response shape: "
            f"{shape} {detail} Probabilities and confidence are estimates "
            "provided by the model, not calibrated guarantees."
        )

    def _request(
        self,
        prompt: str,
        response_type: str,
        options: Sequence[Mapping[str, str]],
        *,
        instructions: str | None = None,
    ) -> tuple[Mapping[str, Any], str, int | None, int | None, float]:
        started = time.monotonic()
        if instructions is None:
            instructions = self._instructions(response_type, options)
        for attempt in range(_MAX_ATTEMPTS):
            try:
                response = self._transport.post(
                    self._url,
                    json={
                        "model": self.config.model,
                        "messages": [
                            {"role": "system", "content": instructions},
                            {"role": "user", "content": prompt},
                        ],
                        "response_format": {"type": "json_object"},
                    },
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
                    DecisionFailureCategory.TRANSPORT,
                    "Decision request failed",
                ) from None
            status = getattr(response, "status_code", None)
            if _retryable_status(status) and attempt < _LAST_ATTEMPT:
                self._sleep(_retry_delay(response, attempt))
                continue
            break
        else:
            raise AssertionError("retry loop exhausted without a response")

        status = getattr(response, "status_code", None)
        if not isinstance(status, int):
            raise DecisionFailure(
                DecisionFailureCategory.TRANSPORT, "Decision request failed"
            )
        if not 200 <= status < 300:
            category = {
                400: DecisionFailureCategory.INVALID_REQUEST,
                401: DecisionFailureCategory.AUTHENTICATION,
                403: DecisionFailureCategory.AUTHENTICATION,
                404: DecisionFailureCategory.UNKNOWN_MODEL,
                422: DecisionFailureCategory.INVALID_REQUEST,
                429: DecisionFailureCategory.RATE_LIMITED,
            }.get(status, DecisionFailureCategory.TRANSPORT)
            raise DecisionFailure(category, "Decision request failed")
        try:
            raw = response.json()
            content = raw["choices"][0]["message"]["content"]
            if not isinstance(content, str):
                raise ValueError
            match = _FENCE.fullmatch(content.strip())
            parsed = json.loads(match.group(1) if match else content)
        except Exception:
            raise _malformed() from None
        if not isinstance(parsed, Mapping):
            raise _malformed()
        usage = raw.get("usage")
        prompt_tokens = _token_count(usage, "prompt_tokens")
        output_tokens = _token_count(usage, "completion_tokens")
        model = raw.get("model")
        if not isinstance(model, str) or not model.strip():
            model = self.config.model
        latency = (time.monotonic() - started) * 1000
        return parsed, model, prompt_tokens, output_tokens, latency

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
        ids = [item.get("id", "") for item in options]
        prompt = json.dumps(
            {
                "question": question,
                "response_type": response_type,
                "options": list(options),
                "state": state,
            },
            ensure_ascii=True,
        )
        payload, model, prompt_tokens, output_tokens, latency = self._request(
            prompt, response_type, options
        )
        probabilities = (
            {}
            if response_type == "noul"
            else _probabilities(payload.get("probabilities"), ids)
        )
        confidence = payload.get("confidence")
        parsed_confidence = (
            None
            if confidence is None and response_type == "noul"
            else _number(confidence, probability=True)
        )
        value = payload.get("choice")
        if response_type == "choice":
            if not isinstance(value, str) or value not in ids:
                raise _malformed()
            return ChoiceDecision(
                model=model,
                probabilities=probabilities,
                confidence=parsed_confidence,
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
                duration=latency,
                choice=value,
            )
        number = _number(value, probability=response_type in {"score", "noul"})
        if response_type == "score":
            legend: dict[object, str] = {
                option.get("id", ""): option.get("description", "")
                for option in options
            }
            return ScoreDecision(
                model=model,
                probabilities=probabilities,
                confidence=parsed_confidence,
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
                duration=latency,
                score=number,
                legend=legend,
            )
        return NoulDecision(
            model=model,
            probabilities=probabilities,
            confidence=parsed_confidence,
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
            duration=latency,
            noul=number,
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
        options_by_key: dict[str, Sequence[Mapping[str, str]]] = {}
        for key in questions:
            selected = options.get(key) if isinstance(options, Mapping) else options
            if selected is None:
                raise ValueError(f"options are missing for question {key!r}")
            options_by_key[key] = selected
        batch_shape = (
            '{"answers":{"<question key>":{"choice":"<option id>",'
            '"probabilities":{"<option id>":<number from 0 to 1>},'
            '"confidence":<number from 0 to 1>}}}'
        )
        prompt = json.dumps(
            {
                "required_response_shape": batch_shape,
                "questions": dict(questions),
                "options": {key: list(value) for key, value in options_by_key.items()},
                "state": state,
            },
            ensure_ascii=True,
        )
        batch_instructions = (
            "Return only a JSON object with exactly this shape: "
            f"{batch_shape} The answers object must contain each requested "
            "question key exactly once. Each choice must be a supplied option "
            "id, probabilities must map every option id to a number from 0 to "
            "1, and confidence must be a number from 0 to 1. These values are "
            "model-provided estimates, not calibrated guarantees."
        )
        payload, model, prompt_tokens, output_tokens, latency = self._request(
            prompt, "choice", [], instructions=batch_instructions
        )
        answers = payload.get("answers")
        if not isinstance(answers, Mapping) or set(answers) != set(questions):
            raise _malformed()
        result: dict[str, ChoiceDecision] = {}
        for key in questions:
            answer = answers[key]
            if not isinstance(answer, Mapping):
                raise _malformed()
            ids = [item.get("id", "") for item in options_by_key[key]]
            probabilities = _probabilities(answer.get("probabilities"), ids)
            confidence = _number(answer.get("confidence"), probability=True)
            choice = answer.get("choice")
            if not isinstance(choice, str) or choice not in ids:
                raise _malformed()
            result[key] = ChoiceDecision(
                model=model,
                probabilities=probabilities,
                confidence=confidence,
                prompt_tokens=prompt_tokens,
                output_tokens=output_tokens,
                duration=latency,
                choice=choice,
            )
        return MultiChoiceDecision(
            model,
            result,
            prompt_tokens=prompt_tokens,
            output_tokens=output_tokens,
            client_latency_ms=latency,
        )


def _number(value: object, *, probability: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _malformed()
    try:
        number = float(value)
    except OverflowError:
        raise _malformed() from None
    if not math.isfinite(number) or (probability and not 0 <= number <= 1):
        raise _malformed()
    return number


def _probabilities(value: object, ids: Sequence[str]) -> dict[str, float]:
    if not isinstance(value, Mapping) or set(value) != set(ids) or not ids:
        raise _malformed()
    return {key: _number(value[key], probability=True) for key in ids}


def _token_count(value: object, key: str) -> int | None:
    if value is None:
        return None
    if not isinstance(value, Mapping):
        raise _malformed()
    count = value.get(key)
    if count is None:
        return None
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise _malformed()
    return count


def _retryable_status(status: object) -> bool:
    return status in {408, 429} or (isinstance(status, int) and 500 <= status < 600)


def _retry_delay(response: object | None, attempt: int) -> float:
    retry_after = _retry_after_seconds(response)
    if retry_after is not None:
        return min(retry_after, 5.0)
    return 0.5 if attempt == 0 else 1.0


def _retry_after_seconds(response: object | None) -> float | None:
    headers = getattr(response, "headers", None) if response is not None else None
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


def _malformed() -> DecisionFailure:
    return DecisionFailure(
        DecisionFailureCategory.MALFORMED_RESPONSE,
        "Decision response is malformed",
    )
