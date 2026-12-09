"""Best-effort central coordination index (schema version 2).

The index is a reconstructible projection of validated local identities:
it records family/instance relationships and current locators only. It
never acts as an authorization gate, never blocks local resolution, and
stores no branch, policy, agent, task, or finding content. A missing
index derives ``pending`` coordination; a corrupt or unsupported index
is reported as unavailable and preserved untouched.
"""

from __future__ import annotations

import os
import re
import stat
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from .project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)

_FAMILY_ID = re.compile(r"fam_[0-9a-f]{32}\Z")
_INSTANCE_ID = re.compile(r"inst_[0-9a-f]{32}\Z")
_CREATED_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")

LoadState = Literal["ok", "missing", "unavailable"]
LoadDiagnostic = Literal["index_corrupt", "unsupported_schema_version"]
CoordinationState = Literal["registered", "pending", "unavailable"]
RegistrationOutcome = Literal[
    "registered",
    "already_registered",
    "locator_healed",
    "edge_healed",
    "duplicate_copy",
    "conflict",
    "coordination_unavailable",
]
RegistrationDiagnostic = Literal[
    "identity_family_mismatch",
    "edge_updated",
    "index_corrupt",
    "unsupported_schema_version",
    "index_write_failed",
]


class CoordinationInstance(BaseModel):
    """One indexed local instance and its current known locator."""

    model_config = ConfigDict(extra="forbid")

    instance_id: str
    created_at: str
    derived_from_instance_id: str | None
    locator: str = Field(min_length=1)

    @field_validator("instance_id")
    @classmethod
    def validate_instance_id(cls, value: str) -> str:
        if not _INSTANCE_ID.fullmatch(value):
            raise ValueError(
                "instance_id must be inst_ followed by 32 lowercase hex characters."
            )
        return value

    @field_validator("created_at")
    @classmethod
    def validate_created_at(cls, value: str) -> str:
        if not _CREATED_AT.fullmatch(value):
            raise ValueError("created_at must be YYYY-MM-DDTHH:MM:SSZ in UTC.")
        try:
            datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError as exc:
            raise ValueError(
                "created_at must be a real calendar date and time in UTC."
            ) from exc
        return value

    @field_validator("derived_from_instance_id")
    @classmethod
    def validate_derived_from_instance_id(cls, value: str | None) -> str | None:
        if value is not None and not _INSTANCE_ID.fullmatch(value):
            raise ValueError(
                "derived_from_instance_id must be inst_ followed by "
                "32 lowercase hex characters."
            )
        return value

    @model_validator(mode="after")
    def validate_derivation(self) -> CoordinationInstance:
        if self.derived_from_instance_id == self.instance_id:
            raise ValueError("An instance must not derive from itself.")
        return self

    @field_validator("locator")
    @classmethod
    def validate_locator(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("locator must not contain NUL characters.")
        normalized = value.strip()
        if not normalized or not Path(normalized).is_absolute():
            raise ValueError("locator must be a non-blank absolute path.")
        try:
            resolved = Path(normalized).resolve(strict=False)
        except (OSError, RuntimeError) as exc:
            raise ValueError("locator must resolve to an absolute path.") from exc
        return str(resolved)


class CoordinationFamily(BaseModel):
    """One indexed project family with its known instances."""

    model_config = ConfigDict(extra="forbid")

    family_id: str
    family_name: str = Field(min_length=1)
    instances: list[CoordinationInstance]

    @field_validator("family_id")
    @classmethod
    def validate_family_id(cls, value: str) -> str:
        if not _FAMILY_ID.fullmatch(value):
            raise ValueError(
                "family_id must be fam_ followed by 32 lowercase hex characters."
            )
        return value

    @field_validator("family_name")
    @classmethod
    def normalize_family_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Family name must not be blank.")
        return normalized

    @model_validator(mode="after")
    def validate_family_contract(self) -> CoordinationFamily:
        instance_ids = [entry.instance_id for entry in self.instances]
        if len(instance_ids) != len(set(instance_ids)):
            raise ValueError("A family must not contain duplicate instance IDs.")
        return self


class CoordinationIndex(BaseModel):
    """Strict schema-version-2 coordination index."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal[2]
    families: list[CoordinationFamily]

    @field_validator("schema_version", mode="before")
    @classmethod
    def validate_schema_version(cls, value: object) -> object:
        # Exact-integer policy: only int 2 loads. ``type(...) is int``
        # rejects 2.0, "2", and True (bool is an int subclass).
        if type(value) is not int or value != 2:
            raise ValueError("schema_version must be the integer 2.")
        return value

    @model_validator(mode="after")
    def validate_index_contract(self) -> CoordinationIndex:
        family_ids = [family.family_id for family in self.families]
        if len(family_ids) != len(set(family_ids)):
            raise ValueError("Coordination index contains duplicate family IDs.")
        instance_ids = [
            entry.instance_id
            for family in self.families
            for entry in family.instances
        ]
        if len(instance_ids) != len(set(instance_ids)):
            raise ValueError("Coordination index contains duplicate instance IDs.")
        parent_by_instance: dict[str, str | None] = {
            entry.instance_id: entry.derived_from_instance_id
            for family in self.families
            for entry in family.instances
        }
        for start in parent_by_instance:
            seen: set[str] = set()
            node: str | None = start
            while node is not None and node in parent_by_instance:
                if node in seen:
                    raise ValueError(
                        "Coordination index contains a derivation cycle."
                    )
                seen.add(node)
                node = parent_by_instance[node]
        return self


@dataclass(frozen=True, slots=True)
class CoordinationIndexLoadResult:
    """Result of loading the coordination index without raising."""

    state: LoadState
    index: CoordinationIndex
    diagnostic: LoadDiagnostic | None = None


@dataclass(frozen=True, slots=True)
class CoordinationRegistrationResult:
    """Result of a register/reconcile attempt for one local instance.

    ``previous_derived_from_instance_id`` and
    ``new_derived_from_instance_id`` carry the indexed and local
    derivation edges when the diagnostic is ``edge_updated``; either
    value may legitimately be ``None`` (a root edge).
    """

    outcome: RegistrationOutcome
    diagnostic: RegistrationDiagnostic | None = None
    indexed_locator: str | None = None
    attempted_locator: str | None = None
    previous_derived_from_instance_id: str | None = None
    new_derived_from_instance_id: str | None = None


def _empty_index() -> CoordinationIndex:
    return CoordinationIndex(schema_version=2, families=[])


def load_coordination_index(path: Path) -> CoordinationIndexLoadResult:
    """Load the index at ``path``; expected problems never raise.

    A missing file yields ``missing`` with an empty index. A present but
    unreadable, non-regular, undecodable, malformed, or
    invariant-violating file yields ``unavailable`` with diagnostic
    ``index_corrupt``; a non-integer-2 ``schema_version`` yields
    ``unavailable`` with diagnostic ``unsupported_schema_version``.
    """

    try:
        path.lstat()
    except FileNotFoundError:
        return CoordinationIndexLoadResult("missing", _empty_index())
    except OSError:
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )

    try:
        followed = path.stat()
    except OSError:
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )
    if not stat.S_ISREG(followed.st_mode):
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )

    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )

    try:
        raw: object = yaml.safe_load(text)
    except (yaml.YAMLError, ValueError, RecursionError):
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )

    if not isinstance(raw, dict):
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )
    schema_version = raw.get("schema_version")
    if type(schema_version) is not int or schema_version != 2:
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "unsupported_schema_version"
        )

    try:
        index = CoordinationIndex.model_validate(raw)
    except (ValidationError, ValueError, RecursionError):
        return CoordinationIndexLoadResult(
            "unavailable", _empty_index(), "index_corrupt"
        )
    return CoordinationIndexLoadResult("ok", index)


def coordination_state_for(
    local: LocalInstance, load_result: CoordinationIndexLoadResult
) -> CoordinationState:
    """Derive registered/pending/unavailable without any stored flag."""

    if load_result.state == "unavailable":
        return "unavailable"
    for family in load_result.index.families:
        for entry in family.instances:
            if entry.instance_id == local.identity.instance_id:
                return "registered"
    return "pending"


def families_by_display_name(
    index: CoordinationIndex, family_name: str
) -> tuple[CoordinationFamily, ...]:
    """Return every family whose stored name exactly matches the stripped name."""

    stripped = family_name.strip()
    return tuple(
        family for family in index.families if family.family_name == stripped
    )


def find_family_and_instance_by_instance_id(
    index: CoordinationIndex, instance_id: str
) -> tuple[CoordinationFamily, CoordinationInstance] | None:
    """Return the owning family and instance entry for ``instance_id``, if any."""

    for family in index.families:
        for entry in family.instances:
            if entry.instance_id == instance_id:
                return family, entry
    return None


def newest_instance_id(family: CoordinationFamily) -> str:
    """Return the newest known instance of a family with known instances.

    Newest means maximum ``created_at`` (the strict fixed-width format
    sorts chronologically), tie-broken by the greatest ``instance_id``.
    """

    return max(
        family.instances,
        key=lambda entry: (entry.created_at, entry.instance_id),
    ).instance_id


def coordination_outcome(
    registration: CoordinationRegistrationResult,
) -> tuple[CoordinationState, RegistrationDiagnostic | None]:
    """Map one registration result to the reported coordination state."""

    if registration.outcome in (
        "registered",
        "already_registered",
        "locator_healed",
        "edge_healed",
    ):
        return "registered", registration.diagnostic
    if (
        registration.outcome == "coordination_unavailable"
        and registration.diagnostic
        in (
            "index_corrupt",
            "unsupported_schema_version",
        )
    ):
        return "unavailable", registration.diagnostic
    return "pending", registration.diagnostic


def presented_identity_at(locator: str, instance_id: str) -> LocalInstance | None:
    """Return the local instance presented exactly at ``locator``, if any.

    The locator must resolve (through ``resolve_local_instance``, so an
    invalid nearest marker counts as not presenting and never climbs to
    a valid ancestor) to a root equal to the locator itself carrying
    ``instance_id``. Any other outcome returns ``None``.
    """

    try:
        resolved = resolve_local_instance(Path(locator))
        indexed_root = Path(locator).resolve(strict=False)
    except (
        LocalInstanceNotFoundError,
        LocalInstanceInvalidError,
        OSError,
        RuntimeError,
    ):
        return None
    if (
        resolved.directory == indexed_root
        and resolved.identity.instance_id == instance_id
    ):
        return resolved
    return None


def _still_presents_identity(entry: CoordinationInstance) -> bool:
    return presented_identity_at(entry.locator, entry.instance_id) is not None


def register_or_reconcile_local_instance(
    path: Path, local: LocalInstance
) -> CoordinationRegistrationResult:
    """Register or reconcile one validated local instance, best-effort.

    Matching is by ``instance_id`` only. Expected situations (missing,
    corrupt, unsupported, conflict, duplicate copy, write failure)
    return a typed result instead of raising.
    """

    identity = local.identity
    attempted_locator = str(local.directory)

    loaded = load_coordination_index(path)
    if loaded.state == "unavailable":
        return CoordinationRegistrationResult(
            outcome="coordination_unavailable",
            diagnostic=loaded.diagnostic or "index_corrupt",
        )
    index = loaded.index.model_copy(deep=True)

    found_family: CoordinationFamily | None = None
    found_entry: CoordinationInstance | None = None
    for family in index.families:
        for entry in family.instances:
            if entry.instance_id == identity.instance_id:
                found_family = family
                found_entry = entry
                break
        if found_entry is not None:
            break

    if found_family is not None and found_entry is not None:
        if found_family.family_id != identity.family_id:
            return CoordinationRegistrationResult(
                outcome="conflict", diagnostic="identity_family_mismatch"
            )
        edge_diverged = (
            found_entry.derived_from_instance_id
            != identity.derived_from_instance_id
        )
        snapshot_diverged = (
            found_family.family_name != identity.family_name
            or found_entry.created_at != identity.created_at
        )
        locator_same = found_entry.locator == attempted_locator
        if not locator_same and _still_presents_identity(found_entry):
            # Same identity at a new locator: a live old copy wins
            # (reported, never adopted); otherwise the instance has
            # moved and heals from local identity below.
            return CoordinationRegistrationResult(
                outcome="duplicate_copy",
                indexed_locator=found_entry.locator,
                attempted_locator=attempted_locator,
            )
        if locator_same and not edge_diverged and not snapshot_diverged:
            return CoordinationRegistrationResult(outcome="already_registered")

        previous_derived_from = found_entry.derived_from_instance_id
        found_entry.derived_from_instance_id = identity.derived_from_instance_id
        found_entry.created_at = identity.created_at
        found_family.family_name = identity.family_name
        if not locator_same:
            found_entry.locator = attempted_locator
        if not _write_coordination_index(path, index):
            return CoordinationRegistrationResult(
                outcome="coordination_unavailable",
                diagnostic="index_write_failed",
            )
        if edge_diverged:
            return CoordinationRegistrationResult(
                outcome="locator_healed" if not locator_same else "edge_healed",
                diagnostic="edge_updated",
                previous_derived_from_instance_id=previous_derived_from,
                new_derived_from_instance_id=identity.derived_from_instance_id,
            )
        if not locator_same:
            return CoordinationRegistrationResult(outcome="locator_healed")
        return CoordinationRegistrationResult(outcome="already_registered")

    entry = CoordinationInstance(
        instance_id=identity.instance_id,
        created_at=identity.created_at,
        derived_from_instance_id=identity.derived_from_instance_id,
        locator=attempted_locator,
    )
    known_family: CoordinationFamily | None = None
    for family in index.families:
        if family.family_id == identity.family_id:
            known_family = family
            break

    if known_family is None:
        index.families.append(
            CoordinationFamily(
                family_id=identity.family_id,
                family_name=identity.family_name,
                instances=[entry],
            )
        )
    else:
        known_family.family_name = identity.family_name
        known_family.instances.append(entry)

    if not _write_coordination_index(path, index):
        return CoordinationRegistrationResult(
            outcome="coordination_unavailable",
            diagnostic="index_write_failed",
        )
    return CoordinationRegistrationResult(outcome="registered")


def _write_coordination_index(path: Path, index: CoordinationIndex) -> bool:
    """Atomically replace the index via an exclusive temp in the same dir."""

    try:
        validated = CoordinationIndex.model_validate(index.model_dump(mode="json"))
    except ValidationError:
        return False

    temporary: Path | None = None
    file_descriptor = -1
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        file_descriptor, temporary_name = _create_temporary_file(path.parent)
        temporary = Path(temporary_name)
        encoded = yaml.safe_dump(
            validated.model_dump(mode="json"), sort_keys=False
        ).encode("utf-8")
        written = 0
        while written < len(encoded):
            written += os.write(file_descriptor, encoded[written:])
        os.fsync(file_descriptor)
        os.close(file_descriptor)
        file_descriptor = -1
        temporary.replace(path)
        temporary = None
        return True
    except (OSError, ValueError, yaml.YAMLError):
        return False
    finally:
        if file_descriptor >= 0:
            try:
                os.close(file_descriptor)
            except OSError:
                pass
        if temporary is not None:
            try:
                temporary.unlink()
            except OSError:
                pass


def _create_temporary_file(directory: Path) -> tuple[int, str]:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    for counter in range(100):
        candidate = directory / (
            f".coordination-index.{os.getpid()}-{counter}-{uuid.uuid4().hex}.tmp"
        )
        try:
            file_descriptor = os.open(candidate, flags, 0o600)
            return file_descriptor, str(candidate)
        except FileExistsError:
            continue
    raise OSError("Cannot create a unique coordination index temporary file.")
