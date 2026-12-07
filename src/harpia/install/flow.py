"""Gateway-backed planning for the Linux installer prototype.

The flow performs Ollaya discovery and typed readiness through an injected
gateway, but does not apply filesystem changes. The shell ``--dry-run`` CLI is
a separate network-free input-validation and presentation path.
"""

from __future__ import annotations

import platform
from dataclasses import dataclass
from pathlib import Path
from urllib.error import URLError

from harpia.config.paths import (
    managed_installation_path as managed_installation_path,
)
from harpia.config.paths import (
    virtual_environment_path as virtual_environment_path,
)

from .contracts import (
    MAX_MODEL_PREFERENCES as MAX_MODEL_PREFERENCES,
)
from .contracts import (
    SUPPORTED_HARNESSES as SUPPORTED_HARNESSES,
)
from .contracts import (
    DecisionVerification as DecisionVerification,
)
from .contracts import (
    InstallError as InstallError,
)
from .contracts import (
    ModelNotFoundError as ModelNotFoundError,
)
from .contracts import (
    ModelPreferenceError as ModelPreferenceError,
)
from .contracts import (
    OllayaEndpoint as OllayaEndpoint,
)
from .contracts import (
    OllayaGateway as OllayaGateway,
)
from .contracts import (
    OllayaResponseError as OllayaResponseError,
)
from .contracts import (
    TagsResponse as TagsResponse,
)
from .contracts import (
    UnsupportedHarnessError as UnsupportedHarnessError,
)
from .contracts import (
    validate_harness as validate_harness,
)
from .contracts import (
    validate_model_identifier as validate_model_identifier,
)
from .contracts import (
    validate_model_preferences as validate_model_preferences,
)


class PlatformNotSupportedError(InstallError):
    """Raised when the Linux-only prototype is run elsewhere."""


class OllayaUnavailableError(InstallError):
    """Raised when the injected Ollaya gateway cannot be reached."""


class OllayaTransportError(Exception):
    """A gateway transport failure that the installer can normalize."""


class NoModelsAvailableError(InstallError):
    """Raised when Ollaya reports no selectable models."""


class ModelSelectionError(InstallError):
    """Raised when the requested model is absent from model discovery."""


class InstallCancelledError(InstallError):
    """Raised when the operator cancels before planning starts."""


@dataclass(frozen=True)
class DryRunRequest:
    """Inputs collected by an installer adapter before planning."""

    endpoint_url: str | None
    model: str | None
    harness: str
    model_preferences: tuple[str, ...] = ()
    cancelled: bool = False
    provider: str = "ollaya"


@dataclass(frozen=True)
class DryRunPlan:
    """A complete, side-effect-free description of the onboarding plan."""

    endpoint: OllayaEndpoint | None
    models: tuple[str, ...]
    model: str | None
    verification: DecisionVerification | None
    harness: str
    model_preferences: tuple[str, ...]
    virtual_environment_path: Path
    actions: tuple[str, ...]
    filesystem_effects: tuple[str, ...] = ()
    provider: str = "ollaya"


class InstallerFlow:
    """Validate onboarding facts through the gateway without applying changes."""

    def __init__(self, system_name: str | None = None) -> None:
        self._system_name = system_name or platform.system()

    def plan(self, request: DryRunRequest, gateway: OllayaGateway) -> DryRunPlan:
        if request.cancelled:
            raise InstallCancelledError("Installer dry-run was cancelled")
        if self._system_name != "Linux":
            raise PlatformNotSupportedError(
                "The Harpia installer prototype is Linux only"
            )
        if not isinstance(request.provider, str) or request.provider not in {
            "ollaya",
            "none",
        }:
            raise InstallError("provider must be ollaya or none")
        harness = validate_harness(request.harness)
        model_preferences = validate_model_preferences(request.model_preferences)

        environment_path = virtual_environment_path()
        interpreter_path = environment_path / "bin" / "python"
        if request.provider == "none":
            if request.endpoint_url is not None or request.model is not None:
                raise InstallError(
                    "provider none requires null endpoint and model"
                )
            endpoint = None
            model = None
            models: tuple[str, ...] = ()
            verification = None
            onboarding_actions: tuple[str, ...] = (
                "Install without System One (no decider)",
                "Do not discover or verify Ollaya models",
            )
        else:
            if request.endpoint_url is None or request.model is None:
                raise InstallError("provider ollaya requires endpoint and model")
            endpoint = OllayaEndpoint.from_url(request.endpoint_url)
            model = validate_model_identifier(request.model)
            tags = _discover_models(gateway, endpoint)
            if not tags.models:
                raise NoModelsAvailableError("No Ollaya models are available")
            if model not in tags.models:
                raise ModelSelectionError(
                    f"Selected Ollaya model is not available: {model}"
                )
            verification = _verify_model(gateway, endpoint, model)
            models = tags.models
            onboarding_actions = (
                "Configure the Ollaya endpoint for this preview",
                "Discover Ollaya models through /api/tags",
                f"Select the Ollaya decider model: {model}",
                "Verify the selected model through typed Ollaya /api/decide data",
            )
        actions = (
            "Validate Linux-only dry-run execution",
            *onboarding_actions,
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
            models=models,
            model=model,
            verification=verification,
            harness=harness,
            model_preferences=model_preferences,
            virtual_environment_path=environment_path,
            actions=actions,
            provider=request.provider,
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
        gateway.verify_model(endpoint, "harpia-installer-nonexistent-model")
    except ModelNotFoundError:
        pass
    except _transport_error_types() as exc:
        raise OllayaUnavailableError("Ollaya is unavailable") from exc
    except OllayaResponseError:
        raise
    else:
        raise OllayaResponseError(
            "Ollaya negative control did not return MODEL_NOT_FOUND"
        )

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
    return result
