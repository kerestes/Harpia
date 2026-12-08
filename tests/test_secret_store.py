from __future__ import annotations

import getpass
import shutil
import stat
import warnings
from pathlib import Path

import pytest

import harpia.secret_store as secret_store
from harpia.config import paths
from harpia.secret_store import (
    CredentialAlreadyStoredError,
    SecretStoreError,
    create_secret_store,
    read_secret_input,
)


def _store_root(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    root = tmp_path / "data" / "harpia" / "secrets"
    monkeypatch.setattr(secret_store, "secret_directory_path", lambda: root)
    return root


def test_secret_store_writes_protected_file_without_disclosing_secret(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    root = _store_root(monkeypatch, tmp_path)
    store = create_secret_store()
    secret = "synthetic-secret-never-print"

    store.store("jev", secret)

    path = root / "jev"
    assert store.has("jev") is True
    assert store.lookup("jev") == secret
    assert stat.S_IMODE(root.stat().st_mode) == 0o700
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert path.read_text(encoding="utf-8") == secret
    assert secret not in caplog.text


def test_replacing_secret_requires_explicit_confirmation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _store_root(monkeypatch, tmp_path)
    store = create_secret_store()
    store.store("jev", "synthetic-old-secret")

    with pytest.raises(CredentialAlreadyStoredError):
        store.store("jev", "synthetic-new-secret")

    assert store.lookup("jev") == "synthetic-old-secret"
    store.store("jev", "synthetic-new-secret", confirm_replace=True)
    assert store.lookup("jev") == "synthetic-new-secret"


@pytest.mark.parametrize("kind", ["symlink", "directory", "permissive"])
def test_unsafe_secret_paths_fail_closed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, kind: str
) -> None:
    root = _store_root(monkeypatch, tmp_path)
    secrets = root / "secrets"
    secrets.mkdir(parents=True)
    secrets.chmod(0o700)
    path = secrets / "jev"
    if kind == "symlink":
        target = tmp_path / "outside"
        target.write_text("synthetic-secret", encoding="utf-8")
        path.symlink_to(target)
    elif kind == "directory":
        path.mkdir()
        path.chmod(0o700)
    else:
        path.write_text("synthetic-secret", encoding="utf-8")
        path.chmod(0o644)

    store = create_secret_store()
    with pytest.raises(SecretStoreError):
        store.lookup("jev")
    with pytest.raises(SecretStoreError):
        store.store("jev", "new-secret", confirm_replace=True)


def test_secret_store_rejects_reference_path_escape(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _store_root(monkeypatch, tmp_path)
    store = create_secret_store()

    with pytest.raises(ValueError):
        store.lookup("../outside")


def test_secret_store_is_outside_the_disposable_managed_root(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    managed = tmp_path / "managed"
    secret_directory = _store_root(monkeypatch, tmp_path)
    store = create_secret_store()

    store.store("jev", "synthetic-secret")

    assert secret_directory != managed / "secrets"
    assert (secret_directory / "jev").is_file()
    shutil.rmtree(managed, ignore_errors=True)
    assert (secret_directory / "jev").read_text(encoding="utf-8") == (
        "synthetic-secret"
    )


def test_secret_store_rejects_symlinked_ancestor(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    data = tmp_path / "data"
    redirected = tmp_path / "redirected"
    redirected.mkdir()
    data.symlink_to(redirected, target_is_directory=True)
    monkeypatch.setattr(
        secret_store, "secret_directory_path", lambda: data / "harpia" / "secrets"
    )

    with pytest.raises(SecretStoreError):
        create_secret_store().store("jev", "synthetic-secret")


@pytest.mark.parametrize(
    ("managed_root", "secret_directory"),
    [
        ("same", "same"),
        ("managed", "managed/secrets"),
        ("secret/managed", "secret"),
    ],
)
def test_secret_store_rejects_managed_secret_path_collisions_before_creation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    managed_root: str,
    secret_directory: str,
) -> None:
    managed = tmp_path / managed_root
    secret = tmp_path / secret_directory

    monkeypatch.setattr(paths, "managed_installation_path", lambda: managed)
    monkeypatch.setattr(secret_store, "secret_directory_path", lambda: secret)

    with pytest.raises(SecretStoreError) as error:
        create_secret_store().store("jev", "synthetic-secret")

    assert str(error.value) == "Credential storage is unavailable."
    assert not secret.exists()
    assert not (secret / "jev").exists()


def test_secret_store_allows_distinct_managed_and_secret_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    managed = tmp_path / "managed"
    secret = tmp_path / "data" / "harpia" / "secrets"
    monkeypatch.setattr(paths, "managed_installation_path", lambda: managed)
    monkeypatch.setattr(secret_store, "secret_directory_path", lambda: secret)

    create_secret_store().store("jev", "synthetic-secret")

    assert (secret / "jev").read_text(encoding="utf-8") == "synthetic-secret"
    assert not managed.exists()


def test_secret_store_fails_closed_when_current_user_cannot_be_verified(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _store_root(monkeypatch, tmp_path)
    monkeypatch.setattr(
        secret_store.os, "getuid", lambda: (_ for _ in ()).throw(OSError)
    )

    with pytest.raises(SecretStoreError):
        create_secret_store().store("jev", "synthetic-secret")


def test_secret_store_rejects_a_foreign_owner(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    directory = _store_root(monkeypatch, tmp_path)
    directory.mkdir(parents=True)
    directory.chmod(0o700)
    owner = directory.stat().st_uid
    monkeypatch.setattr(secret_store.os, "getuid", lambda: owner + 1)

    with pytest.raises(SecretStoreError):
        create_secret_store().lookup("jev")


def test_secret_commit_is_deferred_and_can_rollback_a_new_secret(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    directory = _store_root(monkeypatch, tmp_path)
    store = create_secret_store()

    with secret_store.defer_secret_persistence() as persistence:
        store.store("jev", "synthetic-secret")
        assert not (directory / "jev").exists()
        assert persistence.commit is not None
        persistence.commit.commit()
        assert (directory / "jev").read_text(encoding="utf-8") == "synthetic-secret"
        persistence.commit.rollback()

    assert not (directory / "jev").exists()


def test_secret_commit_restores_previous_secret_on_rollback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    directory = _store_root(monkeypatch, tmp_path)
    store = create_secret_store()
    store.store("jev", "synthetic-old-secret")

    with secret_store.defer_secret_persistence() as persistence:
        store.store("jev", "synthetic-new-secret", confirm_replace=True)
        assert persistence.commit is not None
        persistence.commit.commit()
        persistence.commit.rollback()

    assert (directory / "jev").read_text(encoding="utf-8") == "synthetic-old-secret"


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
