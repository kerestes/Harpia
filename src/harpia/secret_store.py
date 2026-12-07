"""Secret storage and hidden credential input boundaries."""

from __future__ import annotations

import getpass
import os
import sys
import warnings
from collections.abc import Callable, Mapping
from typing import Protocol, cast

_KEYRING_SERVICE = "harpia"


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


class KeyringBackend(Protocol):
    """Minimal backend operations needed by the adapter."""

    def get_password(self, service: str, username: str) -> str | None: ...

    def set_password(self, service: str, username: str, password: str) -> None: ...


class _SecretServiceBackend(KeyringBackend, Protocol):
    @property
    def priority(self) -> int: ...


class _KeyringSecretStore:
    """Adapt a keyring backend to Harpia's secret-store contract."""

    def __init__(self, backend: KeyringBackend) -> None:
        self._backend = backend

    def lookup(self, reference: str) -> str | None:
        _validate_reference(reference)
        try:
            return self._backend.get_password(_KEYRING_SERVICE, reference)
        except Exception:
            raise SecretStoreError("Credential storage is unavailable.") from None

    def has(self, reference: str) -> bool:
        return self.lookup(reference) is not None

    def store(
        self, reference: str, secret: str, *, confirm_replace: bool = False
    ) -> None:
        _validate_reference(reference)
        if not isinstance(secret, str) or not secret:
            raise ValueError("A non-empty credential is required.")
        if self.has(reference) and not confirm_replace:
            raise CredentialAlreadyStoredError(
                "A credential is already stored; replacement requires confirmation."
            )
        try:
            self._backend.set_password(_KEYRING_SERVICE, reference, secret)
        except Exception:
            raise SecretStoreError("Credential storage is unavailable.") from None


def create_secret_store() -> SecretStore:
    """Create a store using only the explicitly approved Linux Secret Service."""

    if not sys.platform.startswith("linux"):
        raise SecretStoreError("Linux Secret Service credential storage is required.")
    try:
        from keyring.backends.SecretService import Keyring

        backend_factory = cast(Callable[[], _SecretServiceBackend], Keyring)
        backend = backend_factory()
        if backend.priority <= 0:
            raise SecretStoreError(
                "Linux Secret Service credential storage is unavailable."
            )
        return _KeyringSecretStore(backend)
    except SecretStoreError:
        raise
    except Exception:
        raise SecretStoreError(
            "Linux Secret Service credential storage is unavailable."
        ) from None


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


def read_jev_api_override(
    environment: Mapping[str, str] | None = None,
) -> str | None:
    """Read temporary JEV_API input without persisting or logging it."""

    if environment is None:
        environment = os.environ
    value = environment.get("JEV_API")
    return value if value else None


def _validate_reference(reference: str) -> None:
    if (
        not isinstance(reference, str)
        or not reference
        or reference != reference.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in reference)
    ):
        raise ValueError("Credential reference must be a non-empty identifier.")
