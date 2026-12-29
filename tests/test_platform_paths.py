import sys
from pathlib import Path

import pytest


def test_linux_paths_keep_explicit_installation_and_environment_roots(
    tmp_path: Path,
) -> None:
    from harpia.config.platform_paths import select_platform_paths

    paths = select_platform_paths("linux")
    for name in ("active", "staging", "prior"):
        root = tmp_path / name
        assert paths.environment(root) == root / ".venv"
        assert paths.interpreter(paths.environment(root)) == root / ".venv/bin/python"
        assert paths.config(root) == root / "config.yml"
        assert paths.launcher(root, "harpia-mcp") == root / "bin/harpia-mcp"
    candidate = tmp_path / "candidate"
    assert paths.interpreter(candidate) == candidate / "bin/python"
    assert list(tmp_path.iterdir()) == []


def test_selector_rejects_unimplemented_platform() -> None:
    from harpia.config.platform_paths import select_platform_paths

    with pytest.raises(NotImplementedError):
        select_platform_paths("darwin")


def test_staging_and_continuation_use_shared_root_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.platform_paths import LinuxPaths
    from harpia.install import continuation, staging

    monkeypatch.setattr(LinuxPaths, "config", lambda self, root: root / "selected.yml")
    root = tmp_path / "stage"
    assert root / "selected.yml" in staging._continuation_artifacts(root, staging=True)
    assert root / "selected.yml" in continuation._required_artifacts(root, staging=True)


def test_linux_roots_and_legacy_functions_agree_without_platformdirs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import paths as legacy
    from harpia.config.platform_paths import LinuxPaths
    from harpia.install import paths as installer_paths

    monkeypatch.setitem(sys.modules, "platformdirs", None)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    paths = LinuxPaths()
    assert (
        paths.managed_root()
        == legacy.managed_installation_path()
        == tmp_path / "config/harpia"
    )
    assert paths.data_root() == legacy.user_data_path() == tmp_path / "data/harpia"
    assert paths.secrets() == legacy.secret_directory_path()
    assert paths.coordination_index() == legacy.coordination_index_path()
    assert paths.external_launcher("harpia") == installer_paths.external_launcher_path()
    assert not any(tmp_path.iterdir())


def test_legacy_resolution_uses_selector_on_linux_and_retains_non_linux_behavior(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.config import platform_paths

    sentinel = platform_paths.LinuxPaths()
    monkeypatch.setattr(platform_paths.sys, "platform", "linux")
    monkeypatch.setattr(platform_paths, "select_platform_paths", lambda: sentinel)
    assert platform_paths.legacy_platform_paths() is sentinel
    monkeypatch.setattr(platform_paths.sys, "platform", "darwin")
    assert isinstance(platform_paths.legacy_platform_paths(), platform_paths.LinuxPaths)


def test_global_config_uses_shared_managed_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.global_config import global_config_path
    from harpia.config.platform_paths import LinuxPaths

    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    root = tmp_path / "managed"
    monkeypatch.setattr(LinuxPaths, "managed_root", lambda self: root)
    assert global_config_path() == root / "config.yml"
    assert not root.exists()


def test_global_config_uses_windows_managed_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import platform_paths, windows_paths
    from harpia.config.global_config import global_config_path

    local = tmp_path / "local"
    monkeypatch.setattr(windows_paths, "_local_app_data", lambda: local)
    monkeypatch.setattr(platform_paths.sys, "platform", "win32")
    assert global_config_path() == local / "Programs" / "Harpia" / "config.yml"
    assert not local.exists()


@pytest.mark.parametrize(
    ("function_name", "leaf"),
    [
        ("secret_directory_path", "secrets"),
        ("coordination_index_path", "coordination-index.yml"),
    ],
)
def test_durable_paths_use_public_data_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, function_name: str, leaf: str
) -> None:
    from harpia.config import paths

    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    data_root = tmp_path / "durable"
    monkeypatch.setattr(paths, "user_data_path", lambda: data_root)
    assert getattr(paths, function_name)() == data_root / leaf
    assert not data_root.exists()


def test_durable_paths_pass_substituted_root_to_platform_boundary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import paths
    from harpia.config.platform_paths import LinuxPaths

    data_root = tmp_path / "durable"
    monkeypatch.setattr(paths, "user_data_path", lambda: data_root)
    monkeypatch.setattr(LinuxPaths, "secrets", lambda self, root: root / "credentials")
    monkeypatch.setattr(
        LinuxPaths, "coordination_index", lambda self, root: root / "index"
    )
    assert paths.secret_directory_path() == data_root / "credentials"
    assert paths.coordination_index_path() == data_root / "index"
    assert not data_root.exists()


@pytest.mark.parametrize("succeed", [True, False])
@pytest.mark.parametrize("previous_interpreter", ["previous", "older"])
def test_registration_uses_external_boundary_for_writes_and_rollback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    succeed: bool,
    previous_interpreter: str,
) -> None:
    from harpia.adapters.harness import RegistrationResult
    from harpia.config.platform_paths import LinuxPaths
    from harpia.install import registration
    from harpia.install.paths import launcher_content

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    command = tmp_path / "selected" / "cli" / "command"
    mcp = tmp_path / "selected" / "mcp" / "server"
    selected = {"harpia": command, "harpia-mcp": mcp}
    monkeypatch.setattr(
        LinuxPaths, "external_launcher", lambda self, name: selected[name]
    )

    previous_root = tmp_path / "previous"
    old_interpreter = tmp_path / previous_interpreter / ".venv/bin/python"
    old_command = launcher_content(old_interpreter, "harpia.adapters.cli.app", "harpia")
    old_mcp = launcher_content(
        old_interpreter, "harpia.adapters.mcp.server", "harpia-mcp"
    )
    if previous_interpreter == "older":
        old_command = old_command.replace(b' "$@"', b' harpia "$@"')
        old_mcp = old_mcp.replace(b' "$@"', b' harpia-mcp "$@"')
    for path, content in ((command, old_command), (mcp, old_mcp)):
        path.parent.mkdir(parents=True)
        path.write_bytes(content)
    interpreter = tmp_path / "active/.venv/bin/python"
    new_command = launcher_content(interpreter, "harpia.adapters.cli.app", "harpia")
    new_mcp = launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")

    class Adapter:
        target = tmp_path / "harness" / "config.json"

        def register(self, server, *, previously_owned):
            assert previously_owned
            assert command.read_bytes() == new_command
            assert mcp.read_bytes() == new_mcp
            return RegistrationResult(
                "fake",
                "user",
                server.name,
                "completed" if succeed else "failed",
                {},
                owned=succeed,
            )

    monkeypatch.setattr(
        registration, "supported_adapters", lambda *, home: {"fake": Adapter()}
    )
    if succeed:
        warnings, results = registration.register_installation(
            tmp_path / "managed-mcp",
            new_command,
            new_mcp,
            previous_root=previous_root,
            harnesses=("fake",),
        )
        assert warnings == ()
        assert results[0].owned
        assert command.read_bytes() == new_command
        assert mcp.read_bytes() == new_mcp
    else:
        with pytest.raises(RuntimeError, match="No harness registration succeeded"):
            registration.register_installation(
                tmp_path / "managed-mcp",
                new_command,
                new_mcp,
                previous_root=previous_root,
                harnesses=("fake",),
            )
        assert command.read_bytes() == old_command
        assert mcp.read_bytes() == old_mcp
    assert not (home / ".local").exists()


@pytest.mark.parametrize("succeed", [True, False])
def test_registration_preserves_alternate_conflict_during_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, succeed: bool
) -> None:
    from harpia.adapters.harness import RegistrationResult
    from harpia.config.platform_paths import LinuxPaths
    from harpia.install import registration

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    command = tmp_path / "alternate" / "harpia"
    mcp = tmp_path / "alternate" / "harpia-mcp"
    mcp.parent.mkdir()
    mcp.write_bytes(b"foreign launcher")
    selected = {"harpia": command, "harpia-mcp": mcp}
    monkeypatch.setattr(
        LinuxPaths, "external_launcher", lambda self, name: selected[name]
    )

    class Adapter:
        target = tmp_path / "harness" / "config.json"

        def register(self, server, *, previously_owned):
            assert command.read_bytes() == b"new command"
            assert mcp.read_bytes() == b"foreign launcher"
            return RegistrationResult(
                "fake",
                "user",
                server.name,
                "completed" if succeed else "failed",
                {},
                owned=succeed,
            )

    monkeypatch.setattr(
        registration, "supported_adapters", lambda *, home: {"fake": Adapter()}
    )
    if succeed:
        warnings, _ = registration.register_installation(
            tmp_path / "managed-mcp",
            b"new command",
            b"new mcp",
            harnesses=("fake",),
        )
        assert any(
            "conflicting" in warning and str(mcp) in warning for warning in warnings
        )
        assert command.read_bytes() == b"new command"
    else:
        with pytest.raises(RuntimeError, match="No harness registration succeeded"):
            registration.register_installation(
                tmp_path / "managed-mcp",
                b"new command",
                b"new mcp",
                harnesses=("fake",),
            )
        assert not command.exists()
    assert mcp.read_bytes() == b"foreign launcher"
    assert not (home / ".local").exists()
