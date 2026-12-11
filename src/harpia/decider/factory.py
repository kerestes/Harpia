"""Central construction and availability contract for decision providers."""

from __future__ import annotations

import os

from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.decider.jev_client import JevClient, JevConfig, JevTransport
from harpia.decider.ollaya_client import OllayaClient, OllayaConfig
from harpia.decider.openai_compatible_client import (
    OpenAICompatibleClient,
    OpenAICompatibleConfig,
    OpenAICompatibleTransport,
)
from harpia.decider.service import DecisionService
from harpia.secret_store import SecretStore, create_secret_store


class DecisionUnavailableError(ValueError):
    """Raised when no configured decision provider is available."""


def create_decision_service(
    config: GlobalConfig | None = None,
    *,
    secret_store: SecretStore | None = None,
    jev_transport: JevTransport | None = None,
    openai_compatible_transport: OpenAICompatibleTransport | None = None,
) -> DecisionService:
    """Build the configured provider service or report explicit unavailability."""
    loaded_config = config or load_global_config()
    settings = loaded_config.decider
    if settings.provider == "none":
        raise DecisionUnavailableError("no System One provider is configured")
    if settings.provider == "jev":
        if settings.model is None or settings.auth_reference is None:
            raise DecisionUnavailableError("Jev provider configuration is incomplete")
        try:
            store = secret_store if secret_store is not None else create_secret_store()
            credential = store.lookup(settings.auth_reference)
        except Exception:
            raise DecisionUnavailableError(
                "Jev credential storage is unavailable"
            ) from None
        if not credential:
            raise DecisionUnavailableError("Jev credential is unavailable")
        return DecisionService(
            JevClient(
                JevConfig(
                    settings.model,
                    credential,
                    settings.request_timeout_seconds,
                    settings.connect_timeout_seconds,
                ),
                transport=jev_transport,
            )
        )
    if settings.provider == "openai_compatible":
        if (
            settings.endpoint_url is None
            or settings.model is None
            or settings.auth_reference is None
        ):
            raise DecisionUnavailableError(
                "OpenAI-compatible provider configuration is incomplete"
            )
        openai_credential: str | None = None
        try:
            store = secret_store if secret_store is not None else create_secret_store()
            openai_credential = store.lookup(settings.auth_reference)
        except Exception:
            openai_credential = None
        openai_credential = openai_credential or os.environ.get(
            "HARPIA_DECIDER_API_KEY"
        )
        if not openai_credential:
            raise DecisionUnavailableError(
                "OpenAI-compatible provider credential is unavailable"
            )
        return DecisionService(
            OpenAICompatibleClient(
                OpenAICompatibleConfig(
                    settings.endpoint_url,
                    settings.model,
                    openai_credential,
                    settings.request_timeout_seconds,
                    settings.connect_timeout_seconds,
                ),
                transport=openai_compatible_transport,
            )
        )
    if settings.endpoint_url is None or settings.model is None:
        raise ValueError("configured Ollaya settings are incomplete")
    client = OllayaClient(
        OllayaConfig(
            settings.endpoint_url,
            settings.model,
            settings.request_timeout_seconds,
        )
    )
    return DecisionService(client)
