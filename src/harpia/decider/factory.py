"""Central construction and availability contract for decision providers."""

from __future__ import annotations

from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.decider.ollaya_client import OllayaClient, OllayaConfig
from harpia.decider.service import DecisionService


class DecisionUnavailableError(ValueError):
    """Raised when no configured decision provider is available."""


def create_decision_service(
    config: GlobalConfig | None = None,
) -> DecisionService:
    """Build the configured provider service or report explicit unavailability."""
    loaded_config = config or load_global_config()
    settings = loaded_config.decider
    if settings.provider == "none":
        raise DecisionUnavailableError("no System One provider is configured")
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
