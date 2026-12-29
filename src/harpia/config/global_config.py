"""User-global Harpia settings, resolved with platformdirs."""

from __future__ import annotations

import os
import stat
import tempfile
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from platformdirs import user_config_path as user_config_path
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths
from harpia.install.contracts import OllayaEndpoint, validate_model_identifier

UNDECIDED_HINT = (
    "System One selection is pending; run harpia systemone set to configure it."
)


class DeciderSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    endpoint_url: str | None
    model: str | None
    provider: Literal["ollaya", "jev", "none", "undecided"]
    auth_reference: str | None = None
    connect_timeout_seconds: float = Field(gt=0)
    request_timeout_seconds: float = Field(gt=0)
    keep_alive: int | str | None = None
    compute_target: Literal["cpu", "gpu", "remote", "unknown"]

    @model_validator(mode="after")
    def validate_provider_settings(self) -> DeciderSettings:
        if self.provider in {"none", "undecided"}:
            if (
                self.endpoint_url is not None
                or self.model is not None
                or self.auth_reference is not None
            ):
                raise ValueError(
                    "disabled decider requires null endpoint_url, model, "
                    "and auth_reference"
                )
            if self.provider == "undecided" and self.compute_target != "unknown":
                raise ValueError("undecided decider requires unknown compute_target")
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
                    ord(char) < 32 or ord(char) == 127 for char in self.auth_reference
                )
            ):
                raise ValueError("Jev requires a non-empty auth_reference")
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

    detected: list[HarnessName]
    compatible: list[HarnessName]
    registered: list[HarnessName]
    model_preferences: list[str] = Field(max_length=3)

    @model_validator(mode="after")
    def validate_harness_outcomes(self) -> HarnessSettings:
        if any(
            len(set(items)) != len(items)
            for items in (self.detected, self.compatible, self.registered)
        ):
            raise ValueError("duplicate harnesses")
        if not set(self.compatible).issubset(self.detected):
            raise ValueError("compatible harnesses must be detected")
        if not set(self.registered).issubset(self.compatible):
            raise ValueError("registered harnesses must be compatible")
        return self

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

    paths = LinuxPaths()
    return paths.config(paths.managed_root())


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


def _read_regular_bytes(path: Path) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise GlobalConfigError("Unsafe global configuration file")
        with os.fdopen(fd, "rb") as stream:
            fd = -1
            return stream.read()
    finally:
        if fd != -1:
            os.close(fd)


def save_global_config(
    document: dict[str, object],
    path: Path | None = None,
    *,
    expected_bytes: bytes | None = None,
    restore_bytes: bytes | None = None,
) -> None:
    """Validate a temporary replacement before atomically replacing a regular file."""
    if restore_bytes is not None:
        try:
            if yaml.safe_load(restore_bytes) != document:
                raise GlobalConfigError(
                    "Restored configuration does not match document"
                )
        except yaml.YAMLError:
            raise GlobalConfigError("Invalid restored configuration") from None
    target = (path or global_config_path()).absolute()
    parent = target.parent
    for component in (parent, *parent.parents):
        if not stat.S_ISDIR(component.stat().st_mode):
            raise GlobalConfigError("Unsafe global configuration directory")
    try:
        mode = target.lstat().st_mode
    except FileNotFoundError:
        mode = None
    if mode is not None and not stat.S_ISREG(mode):
        raise GlobalConfigError("Unsafe global configuration file")
    if expected_bytes is not None and (
        mode is None or _read_regular_bytes(target) != expected_bytes
    ):
        raise GlobalConfigError("Global configuration changed")
    fd, temporary_name = tempfile.mkstemp(prefix=".config-", dir=parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(
                restore_bytes
                if restore_bytes is not None
                else yaml.safe_dump(document, sort_keys=False).encode("utf-8")
            )
        load_global_config(temporary)
        if mode is not None:
            os.chmod(temporary, stat.S_IMODE(mode))
        if expected_bytes is not None and (
            not stat.S_ISREG(target.lstat().st_mode)
            or _read_regular_bytes(target) != expected_bytes
        ):
            raise GlobalConfigError("Global configuration changed")
        if expected_bytes is None:
            try:
                current_mode = target.lstat().st_mode
            except FileNotFoundError:
                current_mode = None
            if (current_mode is None) != (mode is None) or (
                current_mode is not None and not stat.S_ISREG(current_mode)
            ):
                raise GlobalConfigError("Global configuration changed")
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
