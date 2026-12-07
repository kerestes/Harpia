from __future__ import annotations

import getpass
import sys
import types
import warnings

import pytest

from harpia.secret_store import (
    CredentialAlreadyStoredError,
    SecretStoreError,
    create_secret_store,
    read_jev_api_override,
    read_secret_input,
)


class FakeBackend:
    priority = 1

    def __init__(self) -> None:
        self.values: dict[tuple[str, str], str] = {}

    def get_password(self, service: str, username: str) -> str | None:
        return self.values.get((service, username))

    def set_password(self, service: str, username: str, password: str) -> None:
        self.values[(service, username)] = password


def install_fake_secret_service(
    monkeypatch: pytest.MonkeyPatch, backend: FakeBackend
) -> None:
    backend_module = types.ModuleType("keyring.backends.SecretService")
    backend_module.Keyring = lambda: backend  # type: ignore[attr-defined]
    keyring_module = types.ModuleType("keyring")
    keyring_module.backends = types.SimpleNamespace(SecretService=backend_module)  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "keyring", keyring_module)
    monkeypatch.setitem(sys.modules, "keyring.backends", keyring_module.backends)
    monkeypatch.setitem(sys.modules, "keyring.backends.SecretService", backend_module)


def test_secret_store_writes_looks_up_and_checks_presence_without_disclosing_secret(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    backend = FakeBackend()
    install_fake_secret_service(monkeypatch, backend)
    store = create_secret_store()
    secret = "synthetic-secret-never-print"

    store.store("jev", secret)
    assert store.has("jev") is True
    assert store.lookup("jev") == secret
    assert secret not in caplog.text


def test_replacing_secret_requires_explicit_confirmation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    backend = FakeBackend()
    install_fake_secret_service(monkeypatch, backend)
    store = create_secret_store()
    store.store("jev", "synthetic-old-secret")

    with pytest.raises(CredentialAlreadyStoredError):
        store.store("jev", "synthetic-new-secret")

    assert store.lookup("jev") == "synthetic-old-secret"
    store.store("jev", "synthetic-new-secret", confirm_replace=True)
    assert store.lookup("jev") == "synthetic-new-secret"


def test_keyring_errors_are_sanitized_and_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "synthetic-secret-never-print"

    class UnavailableBackend(FakeBackend):
        def get_password(self, service: str, username: str) -> str | None:
            raise RuntimeError(secret)

    install_fake_secret_service(monkeypatch, UnavailableBackend())
    store = create_secret_store()
    with pytest.raises(SecretStoreError) as error:
        store.lookup("jev")
    assert secret not in str(error.value)
    assert error.value.__suppress_context__ is True


def test_linux_factory_selects_secret_service_not_ambient_backend(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []

    class ApprovedBackend(FakeBackend):
        @property
        def priority(self) -> int:
            return 1

    def create_backend() -> ApprovedBackend:
        calls.append("secret-service")
        return ApprovedBackend()

    backend_module = types.ModuleType("keyring.backends.SecretService")
    backend_module.Keyring = create_backend  # type: ignore[attr-defined]
    keyring_module = types.ModuleType("keyring")
    keyring_module.backends = types.SimpleNamespace(SecretService=backend_module)  # type: ignore[attr-defined]
    keyring_module.get_keyring = lambda: (_ for _ in ()).throw(  # type: ignore[attr-defined]
        AssertionError("ambient backend must not be inspected")
    )
    monkeypatch.setitem(sys.modules, "keyring", keyring_module)
    monkeypatch.setitem(sys.modules, "keyring.backends", keyring_module.backends)
    monkeypatch.setitem(sys.modules, "keyring.backends.SecretService", backend_module)

    store = create_secret_store()

    assert calls == ["secret-service"]
    assert store.has("jev") is False


def test_unavailable_or_unapproved_backend_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class UnavailableBackend(FakeBackend):
        @property
        def priority(self) -> int:
            raise RuntimeError("synthetic backend failure")

    install_fake_secret_service(monkeypatch, UnavailableBackend())

    with pytest.raises(SecretStoreError):
        create_secret_store()


def test_temporary_environment_override_is_read_only() -> None:
    override = read_jev_api_override({"JEV_API": "synthetic-override"})
    assert override == "synthetic-override"


def test_secret_input_uses_non_echoing_reader(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []

    def fake_getpass(prompt: str) -> str:
        captured.append(prompt)
        return "synthetic-entered-secret"

    monkeypatch.setattr("getpass.getpass", fake_getpass)
    assert read_secret_input("Jev API credential") == "synthetic-entered-secret"
    assert captured == ["Jev API credential"]


def test_getpass_warning_blocks_echo_fallback_without_disclosing_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "synthetic-secret-must-not-be-returned"

    def warning_getpass(prompt: str) -> str:
        warnings.warn("echo fallback in use", getpass.GetPassWarning, stacklevel=2)
        return secret

    monkeypatch.setattr("getpass.getpass", warning_getpass)

    with pytest.raises(SecretStoreError) as error:
        read_secret_input("Jev API credential")

    assert secret not in str(error.value)
