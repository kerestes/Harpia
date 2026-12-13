"""User-global Harpia settings, resolved with platformdirs."""

from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from platformdirs import user_config_path
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from harpia.install.contracts import OllayaEndpoint, validate_model_identifier


class DeciderSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    endpoint_url: str | None
    model: str | None
    provider: Literal["ollaya", "jev", "openai_compatible", "none"]
    auth_reference: str | None = None
    connect_timeout_seconds: float = Field(gt=0)
    request_timeout_seconds: float = Field(gt=0)
    keep_alive: int | str | None = None
    compute_target: Literal["cpu", "gpu", "remote", "unknown"]

    @model_validator(mode="after")
    def validate_provider_settings(self) -> DeciderSettings:
        if self.provider == "none":
            if (
                self.endpoint_url is not None
                or self.model is not None
                or self.auth_reference is not None
            ):
                raise ValueError(
                    "disabled decider requires null endpoint_url, model, "
                    "and auth_reference"
                )
            return self

        if self.provider == "jev":
            if self.endpoint_url != "https://api.typesafe.ai":
                raise ValueError("Jev endpoint must be https://api.typesafe.ai")
            if self.model is None:
                raise ValueError("Jev requires a configured model")
            validate_model_identifier(self.model, field_name="Jev model")
            if (
                not isinstance(self.auth_reference, str)
                or not self.auth_reference
                or self.auth_reference != self.auth_reference.strip()
                or any(
                    ord(char) < 32 or ord(char) == 127
                    for char in self.auth_reference
                )
            ):
                raise ValueError("Jev requires a non-empty auth_reference")
            return self

        if self.provider == "openai_compatible":
            if (
                not isinstance(self.auth_reference, str)
                or not self.auth_reference
                or self.auth_reference != self.auth_reference.strip()
                or any(
                    ord(char) < 32 or ord(char) == 127
                    for char in self.auth_reference
                )
            ):
                raise ValueError(
                    "OpenAI-compatible provider requires a non-empty auth_reference"
                )
            if self.endpoint_url is None or self.model is None:
                raise ValueError(
                    "OpenAI-compatible provider requires endpoint_url and model"
                )
            parsed = urlsplit(self.endpoint_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError(
                    "OpenAI-compatible endpoint must be an absolute HTTP(S) URL"
                )
            validate_model_identifier(self.model, field_name="OpenAI-compatible model")
            return self

        if self.auth_reference is not None:
            raise ValueError("auth_reference is only valid for Jev")
        if self.endpoint_url is None or self.model is None:
            raise ValueError("Ollaya requires endpoint_url and model")

        parsed = urlsplit(self.endpoint_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Ollaya endpoint must be an absolute HTTP(S) URL")
        OllayaEndpoint.from_url(self.endpoint_url)
        validate_model_identifier(self.model, field_name="Ollaya model")
        return self


HarnessName = Literal["OpenCode", "Claude Code", "Codex"]


class HarnessSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: HarnessName
    model_preferences: list[str] = Field(max_length=3)

    @field_validator("model_preferences")
    @classmethod
    def validate_model_preferences(cls, value: list[str]) -> list[str]:
        for model in value:
            if (
                not isinstance(model, str)
                or not model
                or model != model.strip()
                or any(char.isspace() for char in model)
                or any(ord(char) < 32 or ord(char) == 127 for char in model)
            ):
                raise ValueError("model preferences must be non-empty identifiers")
        return value


class GlobalConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[1]
    decider: DeciderSettings
    harness: HarnessSettings


class GlobalConfigError(ValueError):
    """Raised when user-global Harpia configuration is invalid."""


def global_config_path() -> Path:
    """Return the user-level config path without creating it."""

    return user_config_path("harpia", appauthor=False) / "config.yml"


def load_global_config(path: Path | None = None) -> GlobalConfig:
    """Load global settings from an explicit or platform-default path."""

    config_path = path or global_config_path()
    try:
        raw_data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except OSError as exc:
        message = f"Cannot read Harpia global config: {config_path}"
        raise GlobalConfigError(message) from exc
    except yaml.YAMLError as exc:
        message = f"Invalid YAML in Harpia global config: {config_path}"
        raise GlobalConfigError(message) from exc

    try:
        return GlobalConfig.model_validate(raw_data)
    except ValidationError as exc:
        raise GlobalConfigError(f"Invalid Harpia global config: {config_path}") from exc
