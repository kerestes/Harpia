"""Validation for the version-one Harpia ownership manifest."""

from __future__ import annotations

import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import yaml

_SHA256 = re.compile(r"\A[0-9a-fA-F]{64}\Z")
_ALLOWED_MANIFEST_KEYS = {
    "schema_version",
    "owned_paths",
    "external_paths",
    "registrations",
}
_ALLOWED_ENTRY_KEYS = {"path", "kind", "sha256"}
_ALLOWED_REGISTRATION_KEYS = {"harness", "scope", "name", "definition", "sha256"}


class ManifestError(ValueError):
    """Raised when an ownership manifest violates its version-one contract."""


class ManifestNotFoundError(ManifestError):
    """Raised when the requested ownership manifest does not exist."""


@dataclass(frozen=True)
class OwnedPath:
    """One validated path declared as owned by Harpia."""

    path: str
    kind: str
    sha256: str | None = None


@dataclass(frozen=True)
class ExternalOwnedPath:
    """A bounded user-local path Harpia may own outside its root."""

    path: str
    kind: str
    sha256: str


@dataclass(frozen=True)
class OwnedRegistration:
    """Validated proof that Harpia created one global MCP registration."""

    harness: str
    scope: str
    name: str
    definition: dict[str, object]
    sha256: str


@dataclass(frozen=True)
class OwnershipManifest:
    """A validated version-one ownership manifest."""

    schema_version: int
    owned_paths: tuple[OwnedPath, ...]
    external_paths: tuple[ExternalOwnedPath, ...] = ()
    registrations: tuple[OwnedRegistration, ...] = ()


@dataclass(frozen=True)
class RejectedManifestEntry:
    """A manifest entry that was safely excluded from an uninstall plan."""

    path: str
    description: str


@dataclass(frozen=True)
class ManifestInspection:
    """Validated entries plus entry-level validation failures for planning."""

    manifest: OwnershipManifest | None
    rejected: tuple[RejectedManifestEntry, ...]


def _read_document(manifest_path: Path) -> object:
    try:
        text = manifest_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ManifestNotFoundError(
            f"Ownership manifest was not found: {manifest_path}"
        ) from exc
    except OSError as exc:
        raise ManifestError(f"Cannot read ownership manifest: {manifest_path}") from exc
    except UnicodeError as exc:
        raise ManifestError(
            f"Ownership manifest is not valid UTF-8: {manifest_path}"
        ) from exc
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ManifestError(
            f"Invalid YAML in ownership manifest: {manifest_path}"
        ) from exc


def _validate_path(value: object, *, managed_root: Path) -> str:
    if not isinstance(value, str) or not value:
        raise ManifestError("owned path must be a non-empty relative path")
    if "\x00" in value:
        raise ManifestError(f"Unsafe owned path: {value!r}")
    candidate = Path(value)
    if candidate.is_absolute() or candidate.as_posix() != value:
        raise ManifestError(f"Owned path is not normalized and relative: {value!r}")
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ManifestError(f"Owned path is not normalized and relative: {value!r}")
    try:
        (managed_root / candidate).relative_to(managed_root)
    except ValueError as exc:
        raise ManifestError(f"Owned path escapes the managed root: {value!r}") from exc
    return value


def external_mcp_launcher_path() -> Path:
    """Return the bounded external path for the MCP launcher."""

    return Path(os.path.abspath(os.path.expanduser("~/.local/bin/harpia-mcp")))


def external_launcher_path() -> Path:
    """Return the only external path that the installer may own."""

    return Path(os.path.abspath(os.path.expanduser("~/.local/bin/harpia")))


def _parse_external_entry(
    raw_entry: object,
    *,
    seen_paths: set[str],
) -> ExternalOwnedPath:
    if not isinstance(raw_entry, Mapping):
        raise ManifestError("Each external_paths entry must be a mapping")
    if set(raw_entry) - _ALLOWED_ENTRY_KEYS:
        raise ManifestError("External path entries contain unsupported fields")
    value = raw_entry.get("path")
    expected_paths = {
        external_launcher_path().as_posix(),
        external_mcp_launcher_path().as_posix(),
    }
    if not isinstance(value, str) or value not in expected_paths:
        raise ManifestError(
            "External ownership is limited to the exact user-local launcher paths: "
            f"{', '.join(sorted(expected_paths))}"
        )
    if value in seen_paths:
        raise ManifestError(f"Duplicate external owned path: {value}")
    seen_paths.add(value)
    kind = raw_entry.get("kind")
    if kind != "file":
        raise ManifestError(f"External owned path must be a file: {value}")
    raw_digest = raw_entry.get("sha256")
    if not isinstance(raw_digest, str) or not _SHA256.fullmatch(raw_digest):
        raise ManifestError(f"Invalid SHA-256 digest for {value}")
    return ExternalOwnedPath(path=value, kind="file", sha256=raw_digest.lower())


def _parse_entry(
    raw_entry: object,
    *,
    managed_root: Path,
    seen_paths: set[str],
) -> OwnedPath:
    if not isinstance(raw_entry, Mapping):
        raise ManifestError("Each owned_paths entry must be a mapping")
    if set(raw_entry) - _ALLOWED_ENTRY_KEYS:
        raise ManifestError("Owned path entries contain unsupported fields")
    path = _validate_path(raw_entry.get("path"), managed_root=managed_root)
    if path in seen_paths:
        raise ManifestError(f"Duplicate owned path: {path}")
    seen_paths.add(path)
    kind = raw_entry.get("kind")
    if not isinstance(kind, str) or kind not in {"file", "directory"}:
        raise ManifestError(f"Unsupported owned path kind for {path}: {kind!r}")
    if kind == "file":
        if "sha256" not in raw_entry or raw_entry["sha256"] is None:
            raise ManifestError(f"File entry requires a SHA-256 digest: {path}")
        raw_digest = raw_entry["sha256"]
        if not isinstance(raw_digest, str) or not _SHA256.fullmatch(raw_digest):
            raise ManifestError(f"Invalid SHA-256 digest for {path}")
        digest = raw_digest.lower()
    else:
        if "sha256" in raw_entry:
            raise ManifestError(f"Directory entry cannot have a sha256 digest: {path}")
        digest = None
    return OwnedPath(path=path, kind=kind, sha256=digest)


def _parse_registration(
    raw_entry: object,
    *,
    seen: set[tuple[str, str, str]],
    managed_root: Path,
) -> OwnedRegistration:
    if not isinstance(raw_entry, Mapping):
        raise ManifestError("Each registrations entry must be a mapping")
    if set(raw_entry) - _ALLOWED_REGISTRATION_KEYS:
        raise ManifestError("Registration entries contain unsupported fields")
    harness = raw_entry.get("harness")
    scope = raw_entry.get("scope")
    name = raw_entry.get("name")
    if not all(isinstance(value, str) and value for value in (harness, scope, name)):
        raise ManifestError("Registration harness, scope, and name are required")
    harness_text = cast(str, harness)
    scope_text = cast(str, scope)
    name_text = cast(str, name)
    key = (harness_text, scope_text, name_text)
    if key in seen:
        raise ManifestError(
            f"Duplicate registration: {harness_text}/{scope_text}/{name_text}"
        )
    seen.add(key)
    definition = raw_entry.get("definition")
    if not isinstance(definition, Mapping):
        raise ManifestError("Registration definition must be a mapping")
    from harpia.adapters.harness.registration import json_compatible_definition

    try:
        definition_dict = json_compatible_definition(definition)
    except (TypeError, ValueError) as exc:
        raise ManifestError(
            f"Registration definition is not JSON-compatible for {name_text}"
        ) from exc
    supported_harnesses = {"OpenCode", "Codex", "Claude Code"}
    if harness_text not in supported_harnesses:
        raise ManifestError(f"Unsupported registration harness: {harness_text}")
    if scope_text != "user":
        raise ManifestError("Registration ownership is limited to user scope")
    if name_text != "harpia":
        raise ManifestError("Registration ownership is limited to the harpia server")
    raw_digest = raw_entry.get("sha256")
    if not isinstance(raw_digest, str) or not _SHA256.fullmatch(raw_digest):
        raise ManifestError(f"Invalid registration SHA-256 digest for {name_text}")
    from harpia.adapters.harness.registration import registration_digest

    try:
        digest = registration_digest(definition_dict)
    except (TypeError, ValueError) as exc:
        raise ManifestError(
            f"Registration definition cannot be digested for {name_text}"
        ) from exc
    if digest != raw_digest.lower():
        raise ManifestError(
            f"Registration digest does not match definition for {name_text}"
        )
    from harpia.adapters.harness import McpServerDefinition, supported_adapters

    canonical_server = McpServerDefinition(
        name="harpia", command=(str(managed_root / "bin" / "harpia-mcp"),)
    )
    adapter = supported_adapters().get(harness_text)
    if adapter is None or definition_dict != adapter.definition(canonical_server):
        raise ManifestError(
            f"Registration definition is not the canonical Harpia MCP definition "
            f"for {harness_text}"
        )
    return OwnedRegistration(
        harness=harness_text,
        scope=scope_text,
        name=name_text,
        definition=definition_dict,
        sha256=raw_digest.lower(),
    )


def _validate_document(
    document: object,
    *,
    managed_root: Path,
    collect_entry_errors: bool,
) -> ManifestInspection:
    if not isinstance(document, Mapping):
        raise ManifestError("Ownership manifest must be a mapping")
    if set(document) - _ALLOWED_MANIFEST_KEYS:
        raise ManifestError("Ownership manifest contains unsupported fields")
    schema_version = document.get("schema_version")
    if type(schema_version) is not int or schema_version != 1:
        raise ManifestError("Ownership manifest schema_version must be exactly 1")
    raw_entries = document.get("owned_paths")
    if isinstance(raw_entries, (str, bytes)) or not isinstance(raw_entries, Sequence):
        raise ManifestError("owned_paths must be a non-empty sequence")
    if not raw_entries:
        raise ManifestError("owned_paths must be a non-empty sequence")

    raw_external_entries = document.get("external_paths", ())
    if isinstance(raw_external_entries, (str, bytes)) or not isinstance(
        raw_external_entries, Sequence
    ):
        raise ManifestError("external_paths must be a sequence")

    raw_registrations = document.get("registrations", ())
    if isinstance(raw_registrations, (str, bytes)) or not isinstance(
        raw_registrations, Sequence
    ):
        raise ManifestError("registrations must be a sequence")

    entries: list[OwnedPath] = []
    rejected: list[RejectedManifestEntry] = []
    seen_paths: set[str] = set()
    for raw_entry in raw_entries:
        try:
            entry = _parse_entry(
                raw_entry,
                managed_root=managed_root,
                seen_paths=seen_paths,
            )
        except ManifestError as exc:
            if not collect_entry_errors:
                raise
            raw_path = "<invalid entry>"
            if isinstance(raw_entry, Mapping):
                candidate_path = raw_entry.get("path")
                if isinstance(candidate_path, str):
                    raw_path = candidate_path
            rejected.append(RejectedManifestEntry(path=raw_path, description=str(exc)))
            continue
        entries.append(entry)

    external_entries: list[ExternalOwnedPath] = []
    external_seen: set[str] = set()
    for raw_entry in raw_external_entries:
        try:
            external_entry = _parse_external_entry(raw_entry, seen_paths=external_seen)
        except ManifestError as exc:
            if not collect_entry_errors:
                raise
            raw_path = "<invalid external entry>"
            if isinstance(raw_entry, Mapping):
                candidate_path = raw_entry.get("path")
                if isinstance(candidate_path, str):
                    raw_path = candidate_path
            rejected.append(RejectedManifestEntry(path=raw_path, description=str(exc)))
            continue
        external_entries.append(external_entry)

    registrations: list[OwnedRegistration] = []
    registration_seen: set[tuple[str, str, str]] = set()
    for raw_entry in raw_registrations:
        try:
            registration = _parse_registration(
                raw_entry, seen=registration_seen, managed_root=managed_root
            )
        except ManifestError as exc:
            if not collect_entry_errors:
                raise
            raw_name = "<invalid registration>"
            if isinstance(raw_entry, Mapping) and isinstance(
                raw_entry.get("name"), str
            ):
                raw_name = raw_entry["name"]
            rejected.append(
                RejectedManifestEntry(
                    path=f"registration:{raw_name}", description=str(exc)
                )
            )
            continue
        registrations.append(registration)

    return ManifestInspection(
        manifest=OwnershipManifest(
            schema_version=1,
            owned_paths=tuple(entries),
            external_paths=tuple(external_entries),
            registrations=tuple(registrations),
        ),
        rejected=tuple(rejected),
    )


def parse_manifest(document: object, *, managed_root: Path) -> OwnershipManifest:
    """Validate a decoded version-one manifest and return its typed model."""

    inspection = _validate_document(
        document,
        managed_root=managed_root,
        collect_entry_errors=False,
    )
    assert inspection.manifest is not None
    return inspection.manifest


def load_manifest(manifest_path: Path, *, managed_root: Path) -> OwnershipManifest:
    """Read and strictly validate a version-one ownership manifest."""

    return parse_manifest(_read_document(manifest_path), managed_root=managed_root)


def inspect_manifest(manifest_path: Path, *, managed_root: Path) -> ManifestInspection:
    """Read a manifest while retaining unsafe entries as rejected plan items."""

    return _validate_document(
        _read_document(manifest_path),
        managed_root=managed_root,
        collect_entry_errors=True,
    )
