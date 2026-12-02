"""Harness-neutral MCP registration models and ownership helpers."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

RegistrationStatus = Literal[
    "completed", "skipped", "conflicting", "preserved", "failed"
]


@dataclass(frozen=True)
class McpServerDefinition:
    """The canonical local stdio server before harness translation."""

    name: str
    command: tuple[str, ...]

    def normalized(self) -> dict[str, object]:
        return {"name": self.name, "command": list(self.command), "transport": "stdio"}


@dataclass(frozen=True)
class RegistrationResult:
    """One harness registration disposition."""

    harness: str
    scope: str
    name: str
    status: RegistrationStatus
    definition: dict[str, object]
    target: Path | None = None
    message: str = ""
    owned: bool = False


@dataclass(frozen=True)
class RegistrationOwnership:
    """A manifest proof for one Harpia-created harness entry."""

    harness: str
    scope: str
    name: str
    definition: dict[str, object]
    sha256: str

    @classmethod
    def from_definition(
        cls,
        *,
        harness: str,
        scope: str,
        name: str,
        definition: dict[str, object],
    ) -> RegistrationOwnership:
        return cls(
            harness=harness,
            scope=scope,
            name=name,
            definition=definition,
            sha256=registration_digest(definition),
        )

    def as_mapping(self) -> dict[str, object]:
        return {
            "harness": self.harness,
            "scope": self.scope,
            "name": self.name,
            "definition": self.definition,
            "sha256": self.sha256,
        }


def _json_compatible(value: object, *, path: str = "definition") -> object:
    """Return a JSON-compatible copy or reject unsupported YAML values."""

    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError(f"Unsupported non-finite JSON value at {path}")
        return value
    if isinstance(value, Mapping):
        normalized: dict[str, object] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"JSON object keys must be strings at {path}")
            normalized[key] = _json_compatible(item, path=f"{path}.{key}")
        return normalized
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [
            _json_compatible(item, path=f"{path}[{index}]")
            for index, item in enumerate(value)
        ]
    raise ValueError(f"Unsupported JSON value at {path}: {type(value).__name__}")


def json_compatible_definition(value: object) -> dict[str, object]:
    """Validate and normalize a registration definition mapping."""

    normalized = _json_compatible(value)
    if not isinstance(normalized, dict):
        raise ValueError("Registration definition must be a JSON object")
    return normalized


def registration_digest(definition: dict[str, object]) -> str:
    """Hash the stable JSON representation used by the ownership contract."""

    normalized = json_compatible_definition(definition)
    canonical = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
