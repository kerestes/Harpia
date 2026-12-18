"""Secret storage and hidden credential input boundaries."""

from __future__ import annotations

import getpass
import os
import stat
import warnings
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from harpia.config import paths as config_paths
from harpia.config.paths import secret_directory_path


class SecretStoreError(RuntimeError):
    """A credential-store operation could not be completed safely."""


class CredentialAlreadyStoredError(SecretStoreError):
    """A credential exists and replacement was not explicitly confirmed."""


class SecretStore(Protocol):
    """Stable Harpia-owned contract for credential access."""

    def lookup(self, reference: str) -> str | None: ...

    def has(self, reference: str) -> bool: ...

    def store(
        self, reference: str, secret: str, *, confirm_replace: bool = False
    ) -> None: ...


@dataclass
class SecretCommit:
    """A validated secret publication deferred until an install commits."""

    _store: _LocalFileSecretStore
    _reference: str
    _secret: str = field(repr=False)
    _previous: str | None = field(repr=False)
    _had_previous: bool
    _published: bool = False

    def commit(self) -> None:
        self._published = True
        self._store._store_now(
            self._reference, self._secret, confirm_replace=self._had_previous
        )

    def rollback(self) -> None:
        if not self._published:
            return
        self._store._restore(
            self._reference, self._previous, had_previous=self._had_previous
        )
        self._published = False


@dataclass
class _DeferredPersistence:
    commit: SecretCommit | None = None


_deferred_persistence: ContextVar[_DeferredPersistence | None] = ContextVar(
    "harpia_deferred_secret_persistence", default=None
)


@contextmanager
def defer_secret_persistence() -> Iterator[_DeferredPersistence]:
    """Defer installer enrollment writes until its lifecycle commits."""

    state = _DeferredPersistence()
    token = _deferred_persistence.set(state)
    try:
        yield state
    finally:
        _deferred_persistence.reset(token)


class _LocalFileSecretStore:
    """Store credentials in protected, user-owned files."""

    def lookup(self, reference: str) -> str | None:
        path = self._path(reference)
        try:
            self._validate_file(os.lstat(path))
        except FileNotFoundError:
            return None
        except OSError:
            raise SecretStoreError("Credential storage is unavailable.") from None

        try:
            file_descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:
            return None
        except OSError:
            raise SecretStoreError("Credential storage is unavailable.") from None

        try:
            self._validate_file(os.fstat(file_descriptor))
            chunks: list[bytes] = []
            while chunk := os.read(file_descriptor, 1024 * 1024):
                chunks.append(chunk)
            return b"".join(chunks).decode("utf-8")
        except SecretStoreError:
            raise
        except (OSError, UnicodeError):
            raise SecretStoreError("Credential storage is unavailable.") from None
        finally:
            os.close(file_descriptor)

    def has(self, reference: str) -> bool:
        return self.lookup(reference) is not None

    def store(
        self, reference: str, secret: str, *, confirm_replace: bool = False
    ) -> None:
        _validate_reference(reference)
        if not isinstance(secret, str) or not secret:
            raise ValueError("A non-empty credential is required.")
        self._directory()

        existing = self.lookup(reference)
        if existing is not None and not confirm_replace:
            raise CredentialAlreadyStoredError(
                "A credential is already stored; replacement requires confirmation."
            )
        deferred = _deferred_persistence.get()
        if deferred is not None:
            if deferred.commit is not None:
                raise SecretStoreError("Credential storage is unavailable.")
            deferred.commit = SecretCommit(
                self, reference, secret, existing, existing is not None
            )
            return
        self._store_now(reference, secret, confirm_replace=existing is not None)

    def _store_now(
        self, reference: str, secret: str, *, confirm_replace: bool
    ) -> None:
        _validate_reference(reference)
        if not isinstance(secret, str) or not secret:
            raise ValueError("A non-empty credential is required.")
        directory = self._directory()
        path = directory / reference

        temporary: Path | None = None
        file_descriptor = -1
        try:
            # Do not replace an unsafe target. In particular, replacing a
            # symlink would hide an unsafe state instead of failing closed.
            if path.is_symlink():
                raise SecretStoreError("Credential storage is unavailable.")
            if path.exists():
                self._validate_file(path.stat())

            file_descriptor, temporary_name = _create_temporary_file(directory)
            temporary = Path(temporary_name)
            encoded = secret.encode("utf-8")
            written = 0
            while written < len(encoded):
                written += os.write(file_descriptor, encoded[written:])
            os.fsync(file_descriptor)
            os.close(file_descriptor)
            file_descriptor = -1

            if path.is_symlink():
                raise SecretStoreError("Credential storage is unavailable.")
            os.replace(temporary, path)
            temporary = None
            self._validate_file(path.stat())
        except CredentialAlreadyStoredError:
            raise
        except SecretStoreError:
            raise
        except (OSError, UnicodeError):
            raise SecretStoreError("Credential storage is unavailable.") from None
        finally:
            if file_descriptor >= 0:
                os.close(file_descriptor)
            if temporary is not None:
                try:
                    temporary.unlink()
                except OSError:
                    pass

    def _restore(
        self, reference: str, previous: str | None, *, had_previous: bool
    ) -> None:
        directory = self._directory()
        path = directory / reference
        try:
            if path.is_symlink():
                raise SecretStoreError("Credential storage is unavailable.")
            if had_previous:
                assert previous is not None
                self._store_now(reference, previous, confirm_replace=True)
            elif path.exists():
                self._validate_file(path.stat())
                path.unlink()
        except SecretStoreError:
            raise
        except OSError:
            raise SecretStoreError("Credential storage is unavailable.") from None

    @staticmethod
    def _validate_file(file_status: os.stat_result) -> None:
        if not stat.S_ISREG(file_status.st_mode):
            raise SecretStoreError("Credential storage is unavailable.")
        if stat.S_IMODE(file_status.st_mode) != 0o600:
            raise SecretStoreError("Credential storage is unavailable.")
        user_id = _current_user_id()
        if file_status.st_uid != user_id:
            raise SecretStoreError("Credential storage is unavailable.")

    @classmethod
    def _directory(cls) -> Path:
        directory = secret_directory_path()
        try:
            if config_paths.paths_overlap(
                directory, config_paths.managed_installation_path()
            ):
                raise SecretStoreError("Credential storage is unavailable.")
            _validate_ancestors(directory)
            directory.mkdir(parents=True, exist_ok=True, mode=0o700)
            _validate_ancestors(directory)
            directory_status = os.lstat(directory)
            if not stat.S_ISDIR(directory_status.st_mode):
                raise SecretStoreError("Credential storage is unavailable.")
            if stat.S_IMODE(directory_status.st_mode) != 0o700:
                raise SecretStoreError("Credential storage is unavailable.")
            user_id = _current_user_id()
            if directory_status.st_uid != user_id:
                raise SecretStoreError("Credential storage is unavailable.")
            return directory
        except SecretStoreError:
            raise
        except OSError:
            raise SecretStoreError("Credential storage is unavailable.") from None

    @classmethod
    def _path(cls, reference: str) -> Path:
        _validate_reference(reference)
        directory = cls._directory()
        return directory / reference


def _create_temporary_file(directory: Path) -> tuple[int, str]:
    counter = 0
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    while counter < 100:
        path = directory / f".{os.getpid()}-{counter}"
        try:
            file_descriptor = os.open(path, flags, 0o600)
            return file_descriptor, str(path)
        except FileExistsError:
            counter += 1
    raise SecretStoreError("Credential storage is unavailable.")


def _current_user_id() -> int:
    try:
        return os.getuid()
    except (AttributeError, OSError):
        raise SecretStoreError("Credential storage is unavailable.") from None


def _validate_ancestors(path: Path) -> None:
    lexical = Path(os.path.abspath(os.fspath(path)))
    current = Path(lexical.anchor)
    for component in lexical.parts[1:]:
        current /= component
        try:
            status = os.lstat(current)
        except FileNotFoundError:
            continue
        except OSError:
            raise SecretStoreError("Credential storage is unavailable.") from None
        if stat.S_ISLNK(status.st_mode) or not stat.S_ISDIR(status.st_mode):
            raise SecretStoreError("Credential storage is unavailable.")


def create_secret_store() -> SecretStore:
    """Create Harpia's protected local-file credential store."""

    return _LocalFileSecretStore()


def read_secret_input(prompt: str) -> str:
    """Read a credential from a terminal without echoing it."""

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            return getpass.getpass(prompt)
    except (EOFError, OSError, getpass.GetPassWarning):
        raise SecretStoreError(
            "Non-echoing credential input is unavailable."
        ) from None


def _validate_reference(reference: str) -> None:
    if (
        not isinstance(reference, str)
        or not reference
        or reference != reference.strip()
        or reference in {".", ".."}
        or Path(reference).name != reference
        or any(ord(char) < 32 or ord(char) == 127 for char in reference)
    ):
        raise ValueError("Credential reference must be a non-empty identifier.")
