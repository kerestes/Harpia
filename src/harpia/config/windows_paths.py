"""Windows path implementation."""

import ctypes
import uuid
from pathlib import Path


def _local_app_data() -> Path:
    """Query FOLDERID_LocalAppData without relying on process environment."""
    try:
        shell32 = ctypes.WinDLL(  # type: ignore[attr-defined]
            "shell32", use_last_error=True
        )
        ole32 = ctypes.WinDLL("ole32")  # type: ignore[attr-defined]
        folder_id = (ctypes.c_ubyte * 16).from_buffer_copy(
            uuid.UUID("F1B32785-6FBA-4FCF-9D55-7B8E7F157091").bytes_le
        )
        result = ctypes.c_void_p()
        query = shell32.SHGetKnownFolderPath
        query.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_void_p),
        ]
        query.restype = ctypes.c_long
        free = ole32.CoTaskMemFree
        free.argtypes = [ctypes.c_void_p]
        free.restype = None
        status = query(ctypes.byref(folder_id), 0, None, ctypes.byref(result))
        try:
            if status != 0 or not result.value:
                raise RuntimeError("Windows Local AppData location is unavailable")
            value = ctypes.wstring_at(result.value)
        finally:
            free(result)
        if not value or not Path(value).is_absolute():
            raise RuntimeError("Windows Local AppData location is invalid")
        return Path(value)
    except (AttributeError, OSError, ValueError) as exc:
        raise RuntimeError("Windows Local AppData location is unavailable") from exc


class WindowsPaths:
    def managed_root(self) -> Path:
        return _local_app_data() / "Programs" / "Harpia"

    def data_root(self) -> Path:
        return _local_app_data() / "Harpia"

    def coordination_index(self, data_root: Path | None = None) -> Path:
        root = self.data_root() if data_root is None else data_root
        return root / "coordination-index.yml"

    def config(self, root: Path) -> Path:
        return root / "config.yml"

    def launcher(self, root: Path, name: str) -> Path:
        raise NotImplementedError("Windows launcher paths are not implemented")

    def external_launcher(self, name: str) -> Path:
        raise NotImplementedError("Windows launcher paths are not implemented")

    def environment(self, root: Path) -> Path:
        return root / ".venv"

    def interpreter(self, environment: Path) -> Path:
        return environment / "Scripts" / "python.exe"
