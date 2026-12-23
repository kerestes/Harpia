"""Shared, import-safe application logging configuration."""

from __future__ import annotations

import logging
import logging.handlers
import os
import stat
import sys
from pathlib import Path

_LOGGER_NAME = "harpia"
_HANDLER_MARKER = "_harpia_managed_handler"
_MAX_BYTES = 5 * 1024 * 1024
_BACKUP_COUNT = 3
_LOG_NAME = "harpia.log"
_DIRECTORY_FLAGS = (
    os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_CLOEXEC", 0)
)
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)


def _stderr_level() -> int:
    value = os.environ.get("HARPIA_LOG_LEVEL", "INFO").upper()
    level = logging.getLevelName(value)
    if not isinstance(level, int):
        print(
            f"Invalid HARPIA_LOG_LEVEL {value!r}; using INFO.",
            file=sys.stderr,
        )
        return logging.INFO
    return level


def _open_directory(root: Path) -> int:
    """Open/create each path component without traversing a symlink."""

    if (
        not _NOFOLLOW
        or os.open not in os.supports_dir_fd
        or os.mkdir not in os.supports_dir_fd
        or os.rename not in os.supports_dir_fd
    ):
        raise OSError("safe descriptor-relative logging is unavailable")
    root = Path(os.path.abspath(os.fspath(root)))
    descriptor = os.open(root.anchor, _DIRECTORY_FLAGS)
    try:
        for component in root.parts[1:] + ("runtime", "logs"):
            try:
                child = os.open(
                    component, _DIRECTORY_FLAGS | _NOFOLLOW, dir_fd=descriptor
                )
            except FileNotFoundError:
                os.mkdir(component, 0o700, dir_fd=descriptor)
                child = os.open(
                    component, _DIRECTORY_FLAGS | _NOFOLLOW, dir_fd=descriptor
                )
                os.fchmod(child, 0o700)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


class _SafeRotatingFileHandler(logging.handlers.RotatingFileHandler):
    """Rotating log writer anchored to a no-follow-opened directory descriptor."""

    def __init__(self, root: Path) -> None:
        logging.Handler.__init__(self, logging.DEBUG)
        self._directory_fd = _open_directory(root)
        self._stream_fd = self._open_active()
        self.maxBytes = _MAX_BYTES
        self.backupCount = _BACKUP_COUNT

    def _open_active(self) -> int:
        flags = os.O_WRONLY | os.O_APPEND | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        try:
            descriptor = os.open(
                _LOG_NAME,
                flags | os.O_CREAT | os.O_EXCL,
                0o600,
                dir_fd=self._directory_fd,
            )
        except FileExistsError:
            descriptor = os.open(_LOG_NAME, flags, dir_fd=self._directory_fd)
        else:
            os.fchmod(descriptor, 0o600)
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            raise OSError("active log destination is not a regular file")
        return descriptor

    def _check_regular(self, name: str) -> bool:
        try:
            info = os.stat(name, dir_fd=self._directory_fd, follow_symlinks=False)
        except FileNotFoundError:
            return False
        if not stat.S_ISREG(info.st_mode):
            raise OSError("log rotation target is not a regular file")
        return True

    def _rotate(self) -> None:
        os.close(self._stream_fd)
        self._stream_fd = -1
        for index in range(self.backupCount, 0, -1):
            source = _LOG_NAME if index == 1 else f"{_LOG_NAME}.{index - 1}"
            destination = f"{_LOG_NAME}.{index}"
            if not self._check_regular(source):
                continue
            if self._check_regular(destination):
                os.unlink(destination, dir_fd=self._directory_fd)
            os.rename(
                source,
                destination,
                src_dir_fd=self._directory_fd,
                dst_dir_fd=self._directory_fd,
            )
        self._stream_fd = os.open(
            _LOG_NAME,
            os.O_WRONLY
            | os.O_APPEND
            | os.O_CREAT
            | os.O_EXCL
            | _NOFOLLOW
            | getattr(os, "O_CLOEXEC", 0),
            0o600,
            dir_fd=self._directory_fd,
        )
        os.fchmod(self._stream_fd, 0o600)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            data = (self.format(record) + "\n").encode("utf-8")
            if self._stream_fd < 0:
                return
            if os.fstat(self._stream_fd).st_size + len(data) > self.maxBytes:
                self._rotate()
            view = memoryview(data)
            while view:
                written = os.write(self._stream_fd, view)
                view = view[written:]
        except (OSError, NotImplementedError, UnicodeError):
            if self._stream_fd >= 0:
                os.close(self._stream_fd)
                self._stream_fd = -1

    def flush(self) -> None:
        return

    def close(self) -> None:
        if getattr(self, "_stream_fd", -1) >= 0:
            os.close(self._stream_fd)
            self._stream_fd = -1
        if getattr(self, "_directory_fd", -1) >= 0:
            os.close(self._directory_fd)
            self._directory_fd = -1
        logging.Handler.close(self)


def _create_file_handler(log_path: Path) -> _SafeRotatingFileHandler:
    return _SafeRotatingFileHandler(log_path.parent.parent.parent)


def configure_logging(
    *, managed_root: Path | None = None, file_logging: bool = True
) -> logging.Logger:
    """Configure stderr diagnostics and optional managed-root file logging."""

    logger = logging.getLogger(_LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    level = _stderr_level()
    root = managed_root
    if file_logging and root is None:
        from harpia.config.paths import managed_installation_path

        root = managed_installation_path()
    log_path = root / "runtime" / "logs" / _LOG_NAME if file_logging and root else None
    current_key = (level, str(log_path))
    if getattr(logger, "_harpia_configuration", None) == current_key:
        return logger

    for handler in tuple(logger.handlers):
        if getattr(handler, _HANDLER_MARKER, False):
            logger.removeHandler(handler)
            handler.close()

    stderr_handler = logging.StreamHandler(sys.stderr)
    setattr(stderr_handler, _HANDLER_MARKER, True)
    stderr_handler.setLevel(level)
    stderr_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(stderr_handler)

    if log_path is not None:
        try:
            file_handler = _create_file_handler(log_path)
        except (OSError, NotImplementedError):
            # File logging is optional; diagnostics continue on stderr only.
            print(
                "Unable to initialize Harpia file logging; using stderr only.",
                file=sys.stderr,
            )
            file_handler = None
        if file_handler is not None:
            setattr(file_handler, _HANDLER_MARKER, True)
            file_handler.setFormatter(
                logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
            )
            logger.addHandler(file_handler)
    logger._harpia_configuration = current_key  # type: ignore[attr-defined]
    return logger


def _parent_executable(ppid: int) -> str:
    """Return a sanitized Linux comm name without reading argv or environment."""

    try:
        name = Path(f"/proc/{ppid}/comm").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return "unknown"
    safe = "".join(char for char in name if char.isalnum() or char in "._-")
    return safe or "unknown"


def process_provenance() -> dict[str, int | str]:
    """Return process IDs and direct-parent comm, with a safe unknown fallback."""

    try:
        pid = os.getpid()
        ppid = os.getppid()
        parent = _parent_executable(ppid)
    except Exception:
        return {"pid": -1, "ppid": -1, "parent": "unknown"}
    return {"pid": pid, "ppid": ppid, "parent": parent}


def log_process_start(
    logger: logging.Logger, role: str, *, command: str | None = None
) -> None:
    """Emit safe process provenance while isolating logging failures."""

    try:
        fields = process_provenance()
        suffix = f" command={command}" if command is not None else ""
        logger.debug(
            "Starting Harpia %s%s pid=%s ppid=%s parent=%s",
            role,
            suffix,
            fields["pid"],
            fields["ppid"],
            fields["parent"],
        )
    except Exception:
        return


def log_config_mutation(operation: str, target: Path, outcome: str) -> None:
    """Emit payload-free OpenCode configuration mutation provenance."""

    try:
        safe_target = (
            "".join(char for char in target.name if char.isalnum() or char in "._-")
            or "unknown"
        )
        logging.getLogger(_LOGGER_NAME).info(
            "OpenCode config mutation %s operation=%s target=%s pid=%s",
            outcome,
            operation,
            safe_target,
            os.getpid(),
        )
    except Exception:
        return
