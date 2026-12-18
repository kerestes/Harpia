"""Shared installer/Ollaya data contracts and pure validation."""

from __future__ import annotations

import ipaddress
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Protocol, cast
from urllib.parse import urlsplit, urlunsplit

DEFAULT_OLLAYA_ENDPOINT: Final[str] = "http://127.0.0.1:11435"
JEV_AUTH_REFERENCE: Final = "jev"
JEV_ENDPOINT_URL: Final = "https://api.typesafe.ai"

SUPPORTED_HARNESSES: Final[frozenset[str]] = frozenset(
    {"OpenCode", "Claude Code", "Codex"}
)
MAX_MODEL_PREFERENCES: Final[int] = 3
CONFIG_FILENAME: Final[str] = "config.yml"
OPENCODE_MINIMUM_VERSION: Final[tuple[int, int, int]] = (2, 1, 0)
OPENCODE_PROTOCOL: Final[str] = "2026-07-28"
_SUPPORTED_ANSWER_TYPES: Final[frozenset[str]] = frozenset(
    {"boolean", "choice", "noul"}
)


@dataclass(frozen=True)
class CommandResult:
    """Captured result of an installer command invocation."""

    returncode: int
    stdout: str = ""
    stderr: str = ""


class CommandRunner(Protocol):
    """Injected command execution boundary shared by installer components."""

    def run(
        self,
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        """Run an argv command without invoking a shell."""

    def run_shell(self, command: str) -> CommandResult:
        """Run an explicitly authorized shell command."""


class VenvBuilder(Protocol):
    """Injected virtual-environment creation boundary."""

    def create(self, path: Path) -> None:
        """Create a virtual environment at path."""


class InstallError(ValueError):
    """Base error for deterministic installer-flow failures."""


class RealInstallError(InstallError):
    """Raised when an installation cannot be completed safely."""


class ModelNotFoundError(InstallError):
    """Raised only for Ollaya's explicit MODEL_NOT_FOUND response."""


class OllayaResponseError(InstallError):
    """Raised when an Ollaya response is not a typed response."""


class OpenCodeCompatibilityError(InstallError):
    """Raised when the local OpenCode executable is unavailable or too old."""


class UnsupportedHarnessError(InstallError):
    """Raised when a harness is outside the approved initial set."""


class ModelPreferenceError(InstallError):
    """Raised when model preference preparation is invalid."""


def _malformed_response() -> OllayaResponseError:
    return OllayaResponseError("Malformed Ollaya response")


def validate_model_identifier(value: object, *, field_name: str = "model") -> str:
    """Validate one model identifier shared by adapters and the flow."""

    if not isinstance(value, str):
        raise ModelPreferenceError(f"{field_name} must be a non-empty identifier")
    if not value or value != value.strip() or any(char.isspace() for char in value):
        raise ModelPreferenceError(f"{field_name} must be a non-empty identifier")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise ModelPreferenceError(f"{field_name} must be a non-empty identifier")
    return value


def validate_model_preferences(values: object) -> tuple[str, ...]:
    """Validate and return the bounded model-preference sequence."""

    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise ModelPreferenceError("Harness model preferences must be a sequence")
    if len(values) > MAX_MODEL_PREFERENCES:
        raise ModelPreferenceError(
            "At most three harness model preferences are supported"
        )
    return tuple(
        validate_model_identifier(value, field_name="Harness model preference")
        for value in values
    )


def validate_harness(value: object) -> str:
    """Validate one harness identifier shared by adapters and the flow."""

    if not isinstance(value, str) or value not in SUPPORTED_HARNESSES:
        raise UnsupportedHarnessError(f"Unsupported harness: {value}")
    return value


@dataclass(frozen=True)
class InstallRequest:
    repository_root: Path
    managed_root: Path
    endpoint_url: str | None = None
    decider_model: str | None = None
    harness: str | None = None
    model_preferences: tuple[str, ...] | None = None
    compute_target: str | None = None
    authorize_ollaya_install: bool | None = None
    authorize_model: bool | None = None
    authorize_model_download: bool | None = None
    authorize_config: bool | None = None
    provider: str | None = None

    def __post_init__(self) -> None:
        if self.harness is not None:
            raise InstallError("Installer harness selection is no longer supported")


@dataclass(frozen=True)
class OllayaEndpoint:
    """An Ollaya base endpoint and its typed API routes."""

    base_url: str

    @classmethod
    def from_url(cls, value: str) -> OllayaEndpoint:
        """Validate and normalize an Ollaya endpoint without contacting it."""

        if not isinstance(value, str):
            raise InstallError("Ollaya endpoint must be an absolute http or https URL")
        candidate = value.strip().rstrip("/")
        parsed = urlsplit(candidate)
        if parsed.scheme not in {"http", "https"} and "://" in candidate:
            raise InstallError("Ollaya endpoint must be an absolute http or https URL")
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            address, separator, port = candidate.partition(":")
            if separator:
                if (
                    not port.isascii()
                    or not port.isdigit()
                    or not 1 <= int(port) <= 65535
                ):
                    raise InstallError("Ollaya endpoint has an invalid port")
            else:
                port = "11435"
            try:
                address = str(ipaddress.IPv4Address(address))
            except ipaddress.AddressValueError as exc:
                raise InstallError(
                    "Ollaya endpoint must be an IPv4 address or absolute "
                    "http or https URL"
                ) from exc
            candidate = f"http://{address}:{port}"
            parsed = urlsplit(candidate)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise InstallError(
                "Ollaya endpoint must be an IPv4 address or absolute http or https URL"
            )
        authority = parsed.netloc.rsplit("@", 1)[-1]
        if not authority.startswith("[") and authority.count(":") > 1:
            raise InstallError("IPv6 Ollaya endpoints are not supported")
        if parsed.hostname is not None and ":" in parsed.hostname:
            raise InstallError("IPv6 Ollaya endpoints are not supported")
        if parsed.username or parsed.password:
            raise InstallError("Ollaya endpoint credentials are not supported")
        if parsed.query or parsed.fragment:
            raise InstallError("Ollaya endpoint must not contain a query or fragment")
        base = urlunsplit(
            (parsed.scheme, parsed.netloc, parsed.path.rstrip("/"), "", "")
        )
        return cls(base_url=base)

    @property
    def root_url(self) -> str:
        """Return Ollaya's liveness route."""

        return f"{self.base_url}/"

    @property
    def tags_url(self) -> str:
        return f"{self.base_url}/api/tags"

    @property
    def decide_url(self) -> str:
        return f"{self.base_url}/api/decide"

    @property
    def ps_url(self) -> str:
        return f"{self.base_url}/api/ps"


@dataclass(frozen=True)
class TagsResponse:
    """The model names returned by Ollaya ``/api/tags``."""

    models: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.models, tuple):
            raise _malformed_response()
        for model in self.models:
            try:
                validate_model_identifier(model, field_name="Ollaya model")
            except ModelPreferenceError as exc:
                raise _malformed_response() from exc

    @classmethod
    def from_payload(cls, payload: object) -> TagsResponse:
        if not isinstance(payload, Mapping):
            raise _malformed_response()
        raw_models = payload.get("models")
        if not isinstance(raw_models, Sequence) or isinstance(raw_models, (str, bytes)):
            raise _malformed_response()

        names: list[str] = []
        for raw_model in raw_models:
            if not isinstance(raw_model, Mapping) or not isinstance(
                raw_model.get("name"), str
            ):
                raise _malformed_response()
            name = raw_model["name"]
            try:
                validate_model_identifier(name, field_name="Ollaya model")
            except ModelPreferenceError as exc:
                raise _malformed_response() from exc
            names.append(name)
        try:
            return cls(models=tuple(names))
        except OllayaResponseError:
            raise


@dataclass(frozen=True)
class DecisionVerification:
    """Structured data returned by the typed Ollaya ``/api/decide`` call."""

    answer_type: str
    answer: object
    probabilities: Mapping[str, float]
    total_duration: int | float
    eval_duration: int | float

    def __post_init__(self) -> None:
        _validate_decision_fields(
            self.answer_type,
            self.answer,
            self.probabilities,
            self.total_duration,
            self.eval_duration,
        )

    @classmethod
    def from_payload(cls, payload: object) -> DecisionVerification:
        if not isinstance(payload, Mapping):
            raise _malformed_response()
        raw_answer = payload.get("answer")
        raw_probabilities = payload.get("probabilities")
        if raw_answer is None:
            raw_answers = payload.get("answers")
            if not isinstance(raw_answers, Mapping) or len(raw_answers) != 1:
                raise _malformed_response()
            raw_answer = next(iter(raw_answers.values()))
            if not isinstance(raw_answer, Mapping):
                raise _malformed_response()
            answer_type = raw_answer.get("type")
            if answer_type == "choice":
                answer = raw_answer.get("choice")
            elif answer_type == "noul":
                answer = raw_answer.get("noul")
            elif answer_type == "score":
                answer = raw_answer.get("score")
            else:
                raise _malformed_response()
            raw_probabilities = raw_answer.get("probabilities")
            if raw_probabilities is None and answer_type == "noul":
                if isinstance(answer, (int, float)) and not isinstance(answer, bool):
                    raw_probabilities = {
                        "true": float(answer),
                        "false": 1.0 - float(answer),
                    }
        else:
            if not isinstance(raw_answer, Mapping):
                raise _malformed_response()
            answer_type = raw_answer.get("type")
            if "value" not in raw_answer:
                raise _malformed_response()
            answer = raw_answer["value"]
        total_duration = payload.get("total_duration")
        eval_duration = payload.get("eval_duration")
        try:
            _validate_decision_fields(
                answer_type,
                answer,
                raw_probabilities,
                total_duration,
                eval_duration,
            )
            return cls(
                answer_type=cast(str, answer_type),
                answer=answer,
                probabilities=cast(Mapping[str, float], raw_probabilities),
                total_duration=cast(int | float, total_duration),
                eval_duration=cast(int | float, eval_duration),
            )
        except (TypeError, ValueError) as exc:
            raise _malformed_response() from exc


def _validate_decision_fields(
    answer_type: object,
    answer: object,
    probabilities: object,
    total_duration: object,
    eval_duration: object,
) -> None:
    if not isinstance(answer_type, str) or answer_type not in _SUPPORTED_ANSWER_TYPES:
        raise _malformed_response()
    if answer_type == "boolean" and not isinstance(answer, bool):
        raise _malformed_response()
    if answer_type == "choice" and (not isinstance(answer, str) or not answer.strip()):
        raise _malformed_response()
    if answer_type == "noul" and (
        isinstance(answer, bool)
        or not isinstance(answer, (int, float))
        or not math.isfinite(float(answer))
    ):
        raise _malformed_response()

    if not isinstance(probabilities, Mapping) or not probabilities:
        raise _malformed_response()
    for key, value in probabilities.items():
        if (
            not isinstance(key, str)
            or not key.strip()
            or isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):
            raise _malformed_response()
        probability = float(value)
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise _malformed_response()

    _duration(total_duration)
    _duration(eval_duration)


def _duration(value: object) -> int | float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _malformed_response()
    if not math.isfinite(float(value)) or value < 0:
        raise _malformed_response()
    return value


class OllayaGateway(Protocol):
    """Injected service boundary for deterministic or future Ollaya adapters."""

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        """Return whether the endpoint liveness route responds."""

    def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
        """Return the typed result of Ollaya ``/api/tags``."""

    def verify_model(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        """Return the typed result of Ollaya ``/api/decide``."""
