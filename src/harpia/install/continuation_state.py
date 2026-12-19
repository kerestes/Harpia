"""Typed, non-secret state for the managed installer continuation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .contracts import (
    JEV_ENDPOINT_URL,
    OllayaEndpoint,
    validate_harness,
    validate_model_identifier,
    validate_model_preferences,
)


@dataclass(frozen=True)
class ContinuationState:
    """Non-secret facts carried across the host/managed interpreter boundary."""

    managed_root: Path
    endpoint_url: str | None
    model: str | None
    detected_harnesses: tuple[str, ...]
    compatible_harnesses: tuple[str, ...]
    model_preferences: tuple[str, ...]
    compute_target: str
    authorize_config: bool
    provider: str = "ollaya"

    def __post_init__(self) -> None:
        if not isinstance(self.managed_root, Path):
            raise TypeError("managed_root must be a path")
        if not isinstance(self.authorize_config, bool):
            raise TypeError("authorize_config must be a boolean")
        if not isinstance(self.provider, str) or self.provider not in {
            "ollaya",
            "jev",
            "none",
            "undecided",
        }:
            raise ValueError("provider must be ollaya, jev, none, or undecided")
        if self.provider in {"none", "undecided"}:
            if (
                self.endpoint_url is not None
                or self.model is not None
                or self.compute_target != "unknown"
            ):
                raise ValueError(
                    "provider none requires null endpoint/model and unknown compute"
                )
        elif self.provider == "jev":
            if self.endpoint_url != JEV_ENDPOINT_URL or self.compute_target != "remote":
                raise ValueError("Jev requires its fixed remote endpoint")
            validate_model_identifier(self.model)
        else:
            if self.endpoint_url is None or self.model is None:
                raise ValueError("provider ollaya requires endpoint and model")
            OllayaEndpoint.from_url(self.endpoint_url)
            validate_model_identifier(self.model)
        for name in (*self.detected_harnesses, *self.compatible_harnesses):
            validate_harness(name)
        if (
            len(set(self.detected_harnesses)) != len(self.detected_harnesses)
            or len(set(self.compatible_harnesses)) != len(self.compatible_harnesses)
            or not set(self.compatible_harnesses).issubset(self.detected_harnesses)
        ):
            raise ValueError("Invalid harness detection state")
        validate_model_preferences(self.model_preferences)
        if self.compute_target not in {"cpu", "gpu", "remote", "unknown"}:
            raise ValueError("compute_target must be cpu, gpu, remote, or unknown")

    def as_mapping(self) -> dict[str, object]:
        return {
            "managed_root": str(self.managed_root),
            "endpoint_url": self.endpoint_url,
            "model": self.model,
            "detected_harnesses": list(self.detected_harnesses),
            "compatible_harnesses": list(self.compatible_harnesses),
            "model_preferences": list(self.model_preferences),
            "compute_target": self.compute_target,
            "authorize_config": self.authorize_config,
            "provider": self.provider,
        }

    def as_json(self) -> str:
        return json.dumps(self.as_mapping(), separators=(",", ":"), sort_keys=True)

    @classmethod
    def from_mapping(cls, value: object) -> ContinuationState:
        if not isinstance(value, dict):
            raise ValueError("Continuation state must be an object")
        allowed = {
            "managed_root",
            "endpoint_url",
            "model",
            "detected_harnesses",
            "compatible_harnesses",
            "model_preferences",
            "compute_target",
            "authorize_config",
            "provider",
        }
        if set(value) != allowed:
            raise ValueError("Continuation state contains unsupported fields")
        root = value["managed_root"]
        preferences = value["model_preferences"]
        if not isinstance(root, str) or not isinstance(preferences, list):
            raise ValueError("Continuation state has invalid path or preferences")
        scalar_names = ("compute_target", "provider")
        if any(not isinstance(value[name], str) for name in scalar_names):
            raise ValueError("Continuation state has invalid text fields")
        if value["endpoint_url"] is not None and not isinstance(
            value["endpoint_url"], str
        ):
            raise ValueError("Continuation state has invalid endpoint")
        if value["model"] is not None and not isinstance(value["model"], str):
            raise ValueError("Continuation state has invalid model")
        if not isinstance(value["authorize_config"], bool):
            raise ValueError("Continuation state has invalid authorization")
        if any(not isinstance(item, str) for item in preferences):
            raise ValueError("Continuation preferences must be strings")
        detected = value["detected_harnesses"]
        compatible = value["compatible_harnesses"]
        if not isinstance(detected, list) or not isinstance(compatible, list):
            raise ValueError("Continuation harnesses must be lists")
        return cls(
            managed_root=Path(root),
            endpoint_url=value["endpoint_url"],
            model=value["model"],
            detected_harnesses=tuple(detected),
            compatible_harnesses=tuple(compatible),
            model_preferences=tuple(preferences),
            compute_target=value["compute_target"],
            authorize_config=value["authorize_config"],
            provider=value["provider"],
        )
