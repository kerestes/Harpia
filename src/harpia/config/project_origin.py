"""Local resolution of a Harpia project instance by nearest metadata ancestor."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path

from .project_config import (
    ProjectConfig,
    ProjectConfigError,
    ProjectIdentity,
    load_project_config_with_bytes,
)


class LocalInstanceNotFoundError(ValueError):
    """The supplied path does not exist or has no Harpia instance ancestor."""


class LocalInstanceInvalidError(ValueError):
    """The nearest Harpia instance metadata is unreadable or invalid."""


@dataclass(frozen=True)
class LocalInstance:
    directory: Path
    metadata: ProjectConfig
    metadata_bytes: bytes | None = None

    @property
    def identity(self) -> ProjectIdentity:
        return self.metadata.identity

    @property
    def family_id(self) -> str:
        return self.identity.family_id

    @property
    def instance_id(self) -> str:
        return self.identity.instance_id

    @property
    def created_at(self) -> str:
        return self.identity.created_at

    @property
    def derived_from_instance_id(self) -> str | None:
        return self.identity.derived_from_instance_id


def resolve_local_instance(
    directory: Path, *, no_follow_metadata: bool = False
) -> LocalInstance:
    """Resolve the nearest ancestor carrying valid Harpia local metadata.

    Discovery climbs from the supplied path (a file contributes its parent)
    to the nearest `.harpia/project.yml`. Nearest invalid metadata fails
    closed and shadows valid ancestors above it; there is no registry,
    Git, path, or name fallback.
    """

    supplied = directory.expanduser()
    if not supplied.exists():
        raise LocalInstanceNotFoundError(
            f"Local instance path does not exist: {supplied}"
        )
    candidate = supplied.resolve()
    if candidate.is_file():
        candidate = candidate.parent

    for ancestor in (candidate, *candidate.parents):
        harpia_dir = ancestor / ".harpia"
        marker = harpia_dir / "project.yml"
        invalid_message = f"Invalid Harpia local instance metadata: {marker}"

        # Marker presence is lexical: a `.harpia` entry that exists (including
        # a symlink) but is not a directory, or is unreadable, is invalid
        # metadata at this ancestor and must never be climbed past. The binding
        # path requests the stricter no-follow variant so neither the metadata
        # directory nor its marker can redirect a read outside the instance.
        try:
            os.lstat(harpia_dir)
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise LocalInstanceInvalidError(invalid_message) from exc
        try:
            harpia_stat = os.lstat(harpia_dir)
        except OSError as exc:
            raise LocalInstanceInvalidError(invalid_message) from exc
        if no_follow_metadata and stat.S_ISLNK(harpia_stat.st_mode):
            raise LocalInstanceInvalidError(invalid_message)
        if not no_follow_metadata:
            try:
                harpia_stat = os.stat(harpia_dir)
            except OSError as exc:
                raise LocalInstanceInvalidError(invalid_message) from exc
        if not stat.S_ISDIR(harpia_stat.st_mode):
            raise LocalInstanceInvalidError(invalid_message)

        try:
            os.lstat(marker)
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise LocalInstanceInvalidError(invalid_message) from exc
        try:
            marker_stat = os.lstat(marker)
        except OSError as exc:
            raise LocalInstanceInvalidError(invalid_message) from exc
        if no_follow_metadata and stat.S_ISLNK(marker_stat.st_mode):
            raise LocalInstanceInvalidError(invalid_message)
        if not no_follow_metadata:
            try:
                marker_stat = os.stat(marker)
            except OSError as exc:
                raise LocalInstanceInvalidError(invalid_message) from exc
        if not stat.S_ISREG(marker_stat.st_mode):
            raise LocalInstanceInvalidError(invalid_message)

        try:
            metadata, metadata_bytes = load_project_config_with_bytes(
                marker, no_follow=no_follow_metadata
            )
        except ProjectConfigError as exc:
            raise LocalInstanceInvalidError(str(exc)) from exc
        return LocalInstance(ancestor, metadata, metadata_bytes)
    raise LocalInstanceNotFoundError(
        f"No Harpia local instance metadata found for: {supplied}"
    )
