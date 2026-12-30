import os
import subprocess
import sys
from pathlib import Path

import pytest


def test_windows_selector_resolves_explicit_environment_roots(tmp_path: Path) -> None:
    from harpia.config.platform_paths import select_platform_paths

    paths = select_platform_paths("win32")
    for name in ("active", "staging", "prior"):
        root = tmp_path / name
        assert paths.environment(root) == root / ".venv"
        assert paths.interpreter(paths.environment(root)) == (
            root / ".venv" / "Scripts" / "python.exe"
        )
    candidate = tmp_path / "candidate"
    assert paths.interpreter(candidate) == candidate / "Scripts" / "python.exe"
    assert list(tmp_path.iterdir()) == []


def test_windows_roots_and_deferred_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import windows_paths
    from harpia.config.platform_paths import select_platform_paths

    local = tmp_path / "local"
    monkeypatch.setattr(windows_paths, "_local_app_data", lambda: local, raising=False)
    paths = select_platform_paths("win32")
    managed = local / "Programs" / "Harpia"
    data = local / "Harpia"
    assert paths.managed_root() == managed
    assert paths.data_root() == data
    assert paths.config(managed) == managed / "config.yml"
    assert paths.coordination_index() == data / "coordination-index.yml"
    assert paths.coordination_index(tmp_path / "override") == (
        tmp_path / "override" / "coordination-index.yml"
    )
    with pytest.raises(NotImplementedError):
        paths.launcher(managed, "harpia")
    with pytest.raises(NotImplementedError):
        paths.external_launcher("harpia")
    assert list(tmp_path.iterdir()) == []


def test_public_paths_use_windows_selection_and_reject_secrets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import paths, platform_paths, windows_paths

    local = tmp_path / "local"
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setattr(windows_paths, "_local_app_data", lambda: local)
    monkeypatch.setattr(platform_paths.sys, "platform", "win32")
    assert paths.managed_installation_path() == local / "Programs" / "Harpia"
    assert paths.user_data_path() == local / "Harpia"
    assert paths.coordination_index_path() == (
        local / "Harpia" / "coordination-index.yml"
    )
    with pytest.raises(NotImplementedError):
        paths.secret_directory_path()
    assert not local.exists()


def test_known_folder_failure_never_falls_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config import windows_paths

    def unavailable(*args: object, **kwargs: object) -> None:
        raise OSError("unavailable")

    monkeypatch.setattr(windows_paths.ctypes, "WinDLL", unavailable, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "misleading"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    with pytest.raises(RuntimeError, match="Local AppData"):
        windows_paths.WindowsPaths().managed_root()
    with pytest.raises(RuntimeError, match="Local AppData"):
        windows_paths.WindowsPaths().data_root()
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("kind", ["status", "null", "relative"])
def test_invalid_known_folder_result_fails_closed(
    kind: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import ctypes

    from harpia.config import windows_paths

    buffer = ctypes.create_unicode_buffer("relative")

    class Function:
        def __init__(self, func):
            self.func = func

        def __call__(self, *args):
            return self.func(*args)

    def query(folder, flags, token, output):
        if kind == "relative":
            ctypes.cast(output, ctypes.POINTER(ctypes.c_void_p))[0] = ctypes.addressof(
                buffer
            )
        return -1 if kind == "status" else 0

    class Library:
        SHGetKnownFolderPath = Function(query)
        CoTaskMemFree = Function(lambda pointer: None)

    monkeypatch.setattr(
        windows_paths.ctypes, "WinDLL", lambda *args, **kwargs: Library(), raising=False
    )
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "misleading"))
    with pytest.raises(RuntimeError, match="Local AppData"):
        windows_paths.WindowsPaths().data_root()
    assert list(tmp_path.iterdir()) == []


@pytest.mark.skipif(sys.platform != "win32", reason="requires native Windows")
def test_native_known_folder_and_dependency_light_bootstrap(tmp_path: Path) -> None:
    from harpia.config import paths
    from harpia.config.platform_paths import select_platform_paths

    selected = select_platform_paths()
    managed = selected.managed_root()
    data = selected.data_root()
    assert managed.is_absolute() and data.is_absolute()
    assert managed == data.parent / "Programs" / "Harpia"
    assert data.name == "Harpia"
    assert not managed.is_relative_to(data)
    assert not data.is_relative_to(managed)
    assert paths.managed_installation_path() == managed
    assert paths.user_data_path() == data
    assert paths.coordination_index_path() == data / "coordination-index.yml"
    with pytest.raises(NotImplementedError):
        paths.secret_directory_path()
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-S",
            "-c",
            "from harpia.config.paths import "
            "managed_installation_path, user_data_path; "
            "print(managed_installation_path()); print(user_data_path())",
        ],
        cwd=tmp_path,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(managed), str(data)]
    assert list(tmp_path.iterdir()) == []
