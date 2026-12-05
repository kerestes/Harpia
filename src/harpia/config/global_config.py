"""User-global Harpia settings, resolved with platformdirs."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from platformdirs import user_config_path
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class DeciderSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    endpoint_url: str
    model: str
    provider: Literal["ollaya"]
    connect_timeout_seconds: float = Field(gt=0)
    request_timeout_seconds: float = Field(gt=0)
    keep_alive: int | str | None = None
    compute_target: Literal["cpu", "gpu", "remote", "unknown"]


class HarnessSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Literal["OpenCode", "Claude Code", "Codex"]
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
