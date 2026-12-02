"""Pure planning for the Linux installer dry-run prototype.

The flow describes the Ollaya onboarding contract but deliberately has no HTTP
or filesystem implementation. A caller supplies an Ollaya gateway, which keeps
real service access outside this prototype and makes the flow deterministic in
tests.
"""

from __future__ import annotations

import math
import os
import platform
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Protocol, cast
from urllib.error import URLError
from urllib.parse import urlsplit, urlunsplit

SUPPORTED_HARNESSES: Final[frozenset[str]] = frozenset(
    {"OpenCode", "Claude Code", "Codex"}
)
MAX_MODEL_PREFERENCES: Final[int] = 3
_SUPPORTED_ANSWER_TYPES: Final[frozenset[str]] = frozenset(
    {"boolean", "choice", "noul"}
)


class InstallError(ValueError):
    """Base error for deterministic installer-flow failures."""


class PlatformNotSupportedError(InstallError):
    """Raised when the Linux-only prototype is run elsewhere."""


class OllayaUnavailableError(InstallError):
    """Raised when the injected Ollaya gateway cannot be reached."""


class OllayaResponseError(InstallError):
    """Raised when an Ollaya response is not a typed response."""


class OllayaTransportError(Exception):
    """A gateway transport failure that the installer can normalize."""


class NoModelsAvailableError(InstallError):
    """Raised when Ollaya reports no selectable models."""


class ModelSelectionError(InstallError):
    """Raised when the requested model is absent from model discovery."""


class UnsupportedHarnessError(InstallError):
    """Raised when a harness is outside the approved initial set."""


class ModelPreferenceError(InstallError):
    """Raised when model preference preparation is invalid."""


class InstallCancelledError(InstallError):
    """Raised when the operator cancels before planning starts."""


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


def _fallback_managed_installation_path() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME")
    if config_home:
        return Path(config_home).expanduser() / "harpia"
    return Path.home() / ".config" / "harpia"


def managed_installation_path() -> Path:
    """Return Harpia's managed installation directory under platformdirs."""

    # The shell bootstrap must be usable before Harpia dependencies are
    # installed. The fallback mirrors platformdirs' Linux user-config policy;
    # an installed platformdirs remains authoritative whenever available.
    try:
        from platformdirs import user_config_path
    except ModuleNotFoundError:
        return _fallback_managed_installation_path()
    return Path(user_config_path("harpia", appauthor=False))


def virtual_environment_path() -> Path:
    """Return the future isolated Python environment path."""

    return managed_installation_path() / ".venv"


@dataclass(frozen=True)
class OllayaEndpoint:
    """An Ollaya base endpoint and its typed API routes."""

    base_url: str

    @classmethod
    def from_url(cls, value: str) -> OllayaEndpoint:
        """Validate and normalize an Ollaya endpoint without contacting it."""

        if not isinstance(value, str):
            raise InstallError(
                "Ollaya endpoint must be an absolute http or https URL"
            )
        candidate = value.strip().rstrip("/")
        parsed = urlsplit(candidate)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise InstallError(
                "Ollaya endpoint must be an absolute http or https URL"
            )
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
    if answer_type == "choice" and (
        not isinstance(answer, str) or not answer.strip()
    ):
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


@dataclass(frozen=True)
class DryRunRequest:
    """Inputs collected by an installer adapter before planning."""

    endpoint_url: str
    model: str
    harness: str
    model_preferences: tuple[str, ...] = ()
    cancelled: bool = False


@dataclass(frozen=True)
class DryRunPlan:
    """A complete, side-effect-free description of the onboarding plan."""

    endpoint: OllayaEndpoint
    models: tuple[str, ...]
    model: str
    verification: DecisionVerification
    harness: str
    model_preferences: tuple[str, ...]
    virtual_environment_path: Path
    actions: tuple[str, ...]
    filesystem_effects: tuple[str, ...] = ()


class InstallerFlow:
    """Validate onboarding facts and return a plan without applying changes."""

    def __init__(self, system_name: str | None = None) -> None:
        self._system_name = system_name or platform.system()

    def plan(self, request: DryRunRequest, gateway: OllayaGateway) -> DryRunPlan:
        if request.cancelled:
            raise InstallCancelledError("Installer dry-run was cancelled")
        if self._system_name != "Linux":
            raise PlatformNotSupportedError(
                "The Harpia installer prototype is Linux only"
            )
        endpoint = OllayaEndpoint.from_url(request.endpoint_url)
        model = validate_model_identifier(request.model)
        harness = validate_harness(request.harness)
        model_preferences = validate_model_preferences(request.model_preferences)

        tags = _discover_models(gateway, endpoint)
        if not tags.models:
            raise NoModelsAvailableError("No Ollaya models are available")
        if model not in tags.models:
            raise ModelSelectionError(
                f"Selected Ollaya model is not available: {model}"
            )
        verification = _verify_model(gateway, endpoint, model)

        environment_path = virtual_environment_path()
        interpreter_path = environment_path / "bin" / "python"
        actions = (
            "Validate Linux-only dry-run execution",
            "Configure the Ollaya endpoint for this preview",
            "Discover Ollaya models through /api/tags",
            f"Select the Ollaya decider model: {model}",
            "Verify the selected model through typed Ollaya /api/decide data",
            f"Record the selected harness: {harness}",
            "Prepare up to three harness model preference identifiers",
            (
                "Plan an isolated Python virtual environment named .venv at "
                f"{environment_path} under the platformdirs-managed Harpia "
                "installation path"
            ),
            (
                "The future Harpia command will invoke that interpreter "
                f"directly: {interpreter_path}"
            ),
            "Do not create the .venv or install packages during this dry-run",
        )
        return DryRunPlan(
            endpoint=endpoint,
            models=tags.models,
            model=model,
            verification=verification,
            harness=harness,
            model_preferences=model_preferences,
            virtual_environment_path=environment_path,
            actions=actions,
        )


def _transport_error_types() -> tuple[type[BaseException], ...]:
    errors: list[type[BaseException]] = [
        ConnectionError,
        OSError,
        TimeoutError,
        URLError,
        OllayaTransportError,
    ]
    try:
        import httpx
    except ModuleNotFoundError:
        pass
    else:
        errors.append(httpx.HTTPError)
    return tuple(errors)


def _discover_models(gateway: OllayaGateway, endpoint: OllayaEndpoint) -> TagsResponse:
    try:
        result = gateway.discover_models(endpoint)
    except _transport_error_types() as exc:
        raise OllayaUnavailableError("Ollaya is unavailable") from exc
    except OllayaResponseError:
        raise
    except TypeError as exc:
        raise OllayaResponseError("Malformed Ollaya /api/tags response") from exc
    if not isinstance(result, TagsResponse):
        raise OllayaResponseError("Malformed Ollaya /api/tags response")
    return result


def _verify_model(
    gateway: OllayaGateway, endpoint: OllayaEndpoint, model: str
) -> DecisionVerification:
    try:
        result = gateway.verify_model(endpoint, model)
    except _transport_error_types() as exc:
        raise OllayaUnavailableError("Ollaya is unavailable") from exc
    except OllayaResponseError:
        raise
    except TypeError as exc:
        raise OllayaResponseError("Malformed Ollaya /api/decide response") from exc
    if not isinstance(result, DecisionVerification):
        raise OllayaResponseError("Malformed Ollaya /api/decide response")
    if result.answer_type != "choice" or result.answer != "ready":
        raise OllayaResponseError(
            "Ollaya /api/decide verification requires typed choice: ready"
        )
    return result
