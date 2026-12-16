from __future__ import annotations

from pathlib import Path

import pytest

from harpia.install.paths import external_launcher_path
from harpia.install.uninstaller import apply_uninstall, build_uninstall_plan


@pytest.fixture(autouse=True)
def isolate_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))


def test_disposable_root_plan_is_side_effect_free(tmp_path: Path) -> None:
    root = tmp_path / "managed"
    (root / ".venv").mkdir(parents=True)
    (root / "config.yml").write_text("config", encoding="utf-8")
    before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))

    plan = build_uninstall_plan(root)

    assert plan.root_present
    assert plan.removable[0].target == root
    assert sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*")) == before


@pytest.mark.parametrize("root_state", ["present", "absent", "unsafe"])
def test_preview_never_lists_preserved_or_inapplicable_launchers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    root_state: str,
) -> None:
    import harpia.install.uninstaller as uninstaller
    from harpia.install.paths import launcher_content

    root = tmp_path / "managed"
    if root_state == "present":
        root.mkdir()
    elif root_state == "unsafe":
        outside = tmp_path / "outside"
        outside.mkdir()
        root.symlink_to(outside, target_is_directory=True)
    home = tmp_path / "home"
    for key, path in (
        ("HOME", home),
        ("XDG_CONFIG_HOME", tmp_path / "config"),
        ("XDG_DATA_HOME", tmp_path / "data"),
        ("XDG_CACHE_HOME", tmp_path / "cache"),
        ("XDG_STATE_HOME", tmp_path / "state"),
    ):
        monkeypatch.setenv(key, str(path))
    launcher = home / ".local/bin/harpia"
    mcp = home / ".local/bin/harpia-mcp"
    launcher.parent.mkdir(parents=True)
    launcher.write_bytes(b"unrelated launcher")
    recognized = launcher_content(
        root / ".venv/bin/python", "harpia.adapters.mcp.server", "harpia-mcp"
    )
    mcp.write_bytes(recognized)
    monkeypatch.setattr(uninstaller, "managed_installation_path", lambda: root)
    monkeypatch.setattr(uninstaller.platform, "system", lambda: "Linux")
    result = uninstaller.main(["--dry-run"])
    output = capsys.readouterr().out
    assert result == (1 if root_state == "unsafe" else 0)
    assert f"Would remove: {launcher}\n" not in output
    if root_state == "present":
        assert f"Preserved: {launcher}" in output
        assert f"Would remove: {mcp}" in output
    else:
        assert f"Would remove: {mcp}" not in output
    assert launcher.read_bytes() == b"unrelated launcher"
    assert mcp.read_bytes() == recognized


def test_uninstall_requires_explicit_authorization(tmp_path: Path) -> None:
    root = tmp_path / "managed"
    root.mkdir()
    (root / "config.yml").write_text("config", encoding="utf-8")

    result = apply_uninstall(root, authorized=False)

    assert not result.applied
    assert root.exists()


def test_uninstall_removes_everything_inside_root(tmp_path: Path) -> None:
    root = tmp_path / "managed"
    (root / ".harpia" / "project.yml").mkdir(parents=True)
    (root / ".harpia" / "project.yml" / "data").write_text("data", encoding="utf-8")
    (root / "config.yml").write_text("config", encoding="utf-8")

    result = apply_uninstall(root, authorized=True)

    assert result.applied and result.root_removed
    assert not root.exists()


def test_uninstall_preserves_durable_secret_outside_managed_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.secret_store as secret_store

    root = tmp_path / "managed"
    secret_directory = tmp_path / "data" / "harpia" / "secrets"
    monkeypatch.setattr(
        secret_store, "secret_directory_path", lambda: secret_directory
    )
    secret_store.create_secret_store().store("jev", "synthetic-secret")

    result = apply_uninstall(root, authorized=True)

    assert result.applied
    assert (secret_directory / "jev").read_text(encoding="utf-8") == (
        "synthetic-secret"
    )


def test_uninstall_rejects_a_colliding_durable_secret_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.uninstaller as uninstaller

    root = tmp_path / "managed"
    secret_directory = root / "secrets"
    secret_directory.mkdir(parents=True)
    credential = secret_directory / "jev"
    credential.write_text("synthetic-secret", encoding="utf-8")
    monkeypatch.setattr(
        uninstaller, "secret_directory_path", lambda: secret_directory
    )

    result = apply_uninstall(root, authorized=True)

    assert not result.applied
    assert not result.plan.root_safe
    assert credential.read_text(encoding="utf-8") == "synthetic-secret"


def test_uninstall_rejects_symlinked_root_or_parent(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    root = tmp_path / "managed"
    root.symlink_to(outside, target_is_directory=True)

    plan = build_uninstall_plan(root)
    result = apply_uninstall(root, authorized=True)

    assert not plan.root_safe
    assert not result.applied
    assert outside.exists()


def test_uninstall_preserves_unrelated_external_launcher(tmp_path: Path) -> None:
    root = tmp_path / "managed"
    root.mkdir()
    launcher = external_launcher_path()
    launcher.parent.mkdir(parents=True)
    launcher.write_text("user launcher", encoding="utf-8")

    result = apply_uninstall(root, authorized=True)

    assert result.applied
    assert launcher.read_text(encoding="utf-8") == "user launcher"


def test_uninstall_removes_exact_external_launcher(tmp_path: Path) -> None:
    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    (root / ".venv" / "bin" / "python").write_text("python", encoding="utf-8")
    launcher = external_launcher_path()
    launcher.parent.mkdir(parents=True)
    launcher.write_text(
        "#!/bin/sh\n"
        f"exec {root / '.venv' / 'bin' / 'python'} -c "
        "'from harpia.adapters.cli.app import main; main()' harpia \"$@\"\n",
        encoding="utf-8",
    )

    result = apply_uninstall(root, authorized=True)

    assert result.applied
    assert not launcher.exists()


def test_external_launcher_cleanup_failure_keeps_managed_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.install.paths import launcher_content

    root = tmp_path / "managed"
    interpreter = root / ".venv" / "bin" / "python"
    interpreter.parent.mkdir(parents=True)
    interpreter.write_text("python", encoding="utf-8")
    launcher = external_launcher_path()
    launcher.parent.mkdir(parents=True)
    launcher.write_bytes(
        launcher_content(interpreter, "harpia.adapters.cli.app", "harpia")
    )

    original_unlink = Path.unlink

    def fail_launcher(self: Path, *args, **kwargs) -> None:
        if self == launcher:
            raise OSError("injected launcher cleanup failure")
        original_unlink(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", fail_launcher)
    result = apply_uninstall(root, authorized=True)

    assert not result.applied
    assert root.exists()
    assert launcher.exists()


def test_uninstaller_logging_does_not_recreate_removed_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.uninstaller as uninstaller

    root = tmp_path / "home" / ".config" / "harpia"
    root.mkdir(parents=True)
    (root / "config.yml").write_text("config", encoding="utf-8")
    monkeypatch.setattr(uninstaller, "managed_installation_path", lambda: root)
    monkeypatch.setattr(uninstaller.platform, "system", lambda: "Linux")
    monkeypatch.setattr(uninstaller, "_confirm", lambda _: True)
    monkeypatch.setattr(uninstaller, "supported_adapters", lambda **_: {})

    assert uninstaller.main(["--apply"]) == 0
    assert not root.exists()
