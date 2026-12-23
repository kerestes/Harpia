"""Apply approved project-file plans with safe, local rollback."""

from __future__ import annotations

import os
import stat
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path


@dataclass(frozen=True)
class ProjectFile:
    """One project file and optional replacement precondition."""

    path: Path
    content: str
    replace_existing: bool = False
    expected_bytes: bytes | None = None
    retain_on_rollback_failure: bool = False


@dataclass(frozen=True)
class ProjectBinaryFile:
    """A byte-exact project backup, created without overwriting."""

    path: Path
    content: bytes
    replace_existing: bool = False
    expected_bytes: bytes | None = None
    retain_on_rollback_failure: bool = True


@dataclass(frozen=True)
class ProjectWritePlan:
    """The bounded set of new files a project write may create."""

    root: Path
    files: tuple[ProjectFile | ProjectBinaryFile, ...]


class ProjectWriteError(RuntimeError):
    """Raised when a project write fails, including rollback recovery paths."""

    def __init__(
        self,
        message: str,
        *,
        created_paths: Iterable[Path] = (),
        recovery_paths: Iterable[Path] = (),
    ) -> None:
        self.created_paths = tuple(created_paths)
        self.recovery_paths = tuple(recovery_paths)
        if self.recovery_paths:
            message = (
                f"{message} Recovery paths: "
                + ", ".join(str(path) for path in self.recovery_paths)
                + "."
            )
        else:
            message = f"{message} Generated project files were rolled back."
        super().__init__(message)


class ProjectWriteInterrupted(KeyboardInterrupt):
    """An interrupted write with paths the bounded rollback could not clear."""

    def __init__(self, recovery_paths: tuple[Path, ...]) -> None:
        super().__init__()
        self.recovery_paths = recovery_paths


@dataclass
class ProjectWriteTransaction:
    """Tracks only paths created by one project-file write attempt."""

    _created_files: list[Path] = field(default_factory=list)
    _created_directories: list[Path] = field(default_factory=list)
    _replaced_files: dict[Path, tuple[bytes, int]] = field(default_factory=dict)
    _recovery_files: set[Path] = field(default_factory=set)
    _pending_link: tuple[Path, Path] | None = None

    @property
    def created_files(self) -> tuple[Path, ...]:
        return tuple(self._created_files)

    @property
    def created_directories(self) -> tuple[Path, ...]:
        return tuple(self._created_directories)

    @property
    def created_paths(self) -> tuple[Path, ...]:
        return tuple(self._created_files + self._created_directories)

    def _record_file(self, path: Path) -> None:
        # This is deliberately called immediately after the file is created.
        self._created_files.append(path)

    def _record_directory(self, path: Path) -> None:
        # This is deliberately called immediately after the directory is made.
        self._created_directories.append(path)

    def _forget_file(self, path: Path) -> None:
        try:
            self._created_files.remove(path)
        except ValueError:
            pass

    def rollback(self) -> tuple[Path, ...]:
        """Remove this attempt's files and empty directories, reporting failures."""

        failures: list[Path] = []
        for path, (content, mode) in reversed(tuple(self._replaced_files.items())):
            try:
                _restore_file(path, content, mode)
            except OSError:
                failures.append(path)
        for path in reversed(self._created_files):
            if failures and path in self._recovery_files:
                failures.append(path)
                continue
            try:
                _remove_created_file(path)
            except OSError:
                failures.append(path)
        for path in reversed(self._created_directories):
            try:
                _remove_created_directory(path)
            except OSError:
                failures.append(path)
        return tuple(sorted(set(failures), key=str))

    def _recover_interrupted_link(self) -> tuple[Path, ...]:
        if self._pending_link is None:
            return ()
        temporary, target = self._pending_link
        # os.link may have published the file before Python delivered Ctrl-C.
        # Only claim it if it is still the same inode as our staged file.
        try:
            published = os.path.samestat(temporary.lstat(), target.lstat())
        except FileNotFoundError:
            return ()
        except OSError:
            return (target,)
        if published and target not in self._created_files:
            self._record_file(target)
        return ()


def _remove_created_file(path: Path) -> None:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return
    # Never recursively remove a path that no longer has the type we created.
    if not (stat.S_ISREG(mode) or stat.S_ISLNK(mode)):
        raise OSError(f"Created file is no longer a removable file: {path}")
    path.unlink()


def _restore_file(path: Path, content: bytes, mode: int) -> None:
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".restore", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def _remove_created_directory(path: Path) -> None:
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return
    if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
        raise OSError(f"Created directory is no longer a directory: {path}")
    path.rmdir()


def _validated_files(
    plan: ProjectWritePlan,
) -> tuple[Path, tuple[ProjectFile | ProjectBinaryFile, ...]]:
    root = plan.root.expanduser().resolve()
    try:
        root_mode = root.lstat().st_mode
    except OSError as exc:
        raise ProjectWriteError(f"Project write root is unavailable: {root}") from exc
    if not stat.S_ISDIR(root_mode):
        raise ProjectWriteError(f"Project write root is not a directory: {root}")

    resolved: list[ProjectFile | ProjectBinaryFile] = []
    seen: set[Path] = set()
    for planned in plan.files:
        candidate = planned.path if planned.path.is_absolute() else root / planned.path
        candidate = candidate.expanduser()
        try:
            lexical_relative = candidate.relative_to(root)
        except ValueError as exc:
            raise ProjectWriteError(
                f"Project write path escapes the project root: {planned.path}"
            ) from exc

        # Inspect the original lexical parents before resolving them: resolving
        # first would hide an in-project symlink by exposing only its destination.
        lexical_parent = root
        for part in lexical_relative.parts[:-1]:
            if part == "..":
                if lexical_parent == root:
                    raise ProjectWriteError(
                        f"Project write path escapes the project root: {planned.path}"
                    )
                lexical_parent = lexical_parent.parent
                continue
            lexical_parent /= part
            try:
                mode = lexical_parent.lstat().st_mode
            except FileNotFoundError:
                continue
            except OSError as exc:
                raise ProjectWriteError(
                    f"Project write path is unavailable: {lexical_parent}"
                ) from exc
            if stat.S_ISLNK(mode):
                raise ProjectWriteError(
                    f"Project write path contains a symlink: {lexical_parent}"
                )
            if not stat.S_ISDIR(mode):
                raise ProjectWriteError(
                    f"Project write parent is not a directory: {lexical_parent}"
                )

        target = candidate.parent.resolve(strict=False) / candidate.name
        try:
            relative = target.relative_to(root)
        except ValueError as exc:
            raise ProjectWriteError(
                f"Project write path escapes the project root: {planned.path}"
            ) from exc
        if not relative.parts:
            raise ProjectWriteError(
                f"Project write target is the project root: {target}"
            )
        if target in seen:
            raise ProjectWriteError(f"Project write target is duplicated: {target}")
        seen.add(target)

        # Reject symlinked components rather than following them during writes.
        current = root
        for part in relative.parts[:-1]:
            current /= part
            try:
                mode = current.lstat().st_mode
            except FileNotFoundError:
                continue
            except OSError as exc:
                raise ProjectWriteError(
                    f"Project write path is unavailable: {current}"
                ) from exc
            if stat.S_ISLNK(mode):
                raise ProjectWriteError(
                    f"Project write path contains a symlink: {current}"
                )
            if not stat.S_ISDIR(mode):
                raise ProjectWriteError(
                    f"Project write parent is not a directory: {current}"
                )
        if planned.replace_existing:
            try:
                existing_mode = target.lstat().st_mode
            except FileNotFoundError as exc:
                raise ProjectWriteError(
                    f"Replacement target does not exist: {target}"
                ) from exc
            if not stat.S_ISREG(existing_mode):
                raise ProjectWriteError(
                    f"Replacement target is not a regular file: {target}"
                )
        resolved.append(replace(planned, path=target))
    return root, tuple(resolved)


def _ensure_parent(transaction: ProjectWriteTransaction, parent: Path) -> None:
    missing: list[Path] = []
    current = parent
    while True:
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            missing.append(current)
            current = current.parent
            continue
        except OSError:
            raise
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise NotADirectoryError(current)
        break

    for directory in reversed(missing):
        os.mkdir(directory)
        transaction._record_directory(directory)


def read_regular_file_bytes(path: Path, *, root: Path) -> bytes:
    """Read one root-contained regular file through a no-follow boundary."""
    root = root.expanduser()
    candidate = path if path.is_absolute() else root / path
    try:
        relative = candidate.relative_to(root)
    except ValueError as exc:
        raise OSError(f"Path escapes the read root: {path}") from exc
    if not relative.parts:
        raise OSError(f"Read target is the root directory: {root}")

    parent_descriptor: int | None = None
    descriptor: int | None = None
    try:
        parent_descriptor = os.open(
            root,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        for component in relative.parts[:-1]:
            next_descriptor = os.open(
                component,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                dir_fd=parent_descriptor,
            )
            os.close(parent_descriptor)
            parent_descriptor = next_descriptor
        descriptor = os.open(
            relative.name,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
            dir_fd=parent_descriptor,
        )
        descriptor_stat = os.fstat(descriptor)
        path_stat = os.stat(
            relative.name, dir_fd=parent_descriptor, follow_symlinks=False
        )
        if not stat.S_ISREG(descriptor_stat.st_mode) or not os.path.samestat(
            descriptor_stat, path_stat
        ):
            raise OSError(f"Read target is not a stable regular file: {path}")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if parent_descriptor is not None:
            os.close(parent_descriptor)


def _write_file(
    transaction: ProjectWriteTransaction,
    target: Path,
    content: str | bytes,
    replace_existing: bool = False,
    expected_bytes: bytes | None = None,
) -> None:
    """Write one file atomically without replacing a changed target."""

    try:
        target_mode = target.lstat().st_mode
    except FileNotFoundError:
        target_mode = None
    if target_mode is None and replace_existing and expected_bytes is not None:
        raise OSError(f"Replacement target changed: {target}")
    if target_mode is not None:
        if not replace_existing:
            raise FileExistsError(target)
        if not stat.S_ISREG(target_mode):
            raise OSError(f"Replacement target is not a regular file: {target}")
        descriptor = os.open(target, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            descriptor_mode = os.fstat(descriptor).st_mode
            if not stat.S_ISREG(descriptor_mode):
                raise OSError(f"Replacement target is not a regular file: {target}")
            if not os.path.samestat(os.fstat(descriptor), target.lstat()):
                raise OSError(f"Replacement target changed: {target}")
            original = b""
            while True:
                chunk = os.read(descriptor, 1024 * 1024)
                if not chunk:
                    break
                original += chunk
        finally:
            os.close(descriptor)
        if expected_bytes is not None and original != expected_bytes:
            raise OSError(f"Replacement target changed: {target}")
        transaction._replaced_files[target] = (
            original,
            stat.S_IMODE(target_mode),
        )

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
    )
    temporary = Path(temporary_name)
    transaction._record_file(temporary)
    try:
        os.close(fd)
        if isinstance(content, bytes):
            temporary.write_bytes(content)
        else:
            temporary.write_text(content, encoding="utf-8")
        if replace_existing and target_mode is not None:
            os.chmod(temporary, stat.S_IMODE(target_mode))
            os.replace(temporary, target)
            transaction._forget_file(temporary)
        else:
            # A hard link is an atomic no-overwrite creation on the same filesystem.
            transaction._pending_link = (temporary, target)
            os.link(temporary, target)
            transaction._record_file(target)
            transaction._pending_link = None
            temporary.unlink()
            transaction._forget_file(temporary)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        raise


def write_project_files(
    plan: ProjectWritePlan, *, rollback_on_interrupt: bool = False
) -> ProjectWriteTransaction:
    """Apply a bounded plan with opt-in rollback on catchable interruption."""

    root, files = _validated_files(plan)
    transaction = ProjectWriteTransaction()
    try:
        for planned in files:
            _ensure_parent(transaction, planned.path.parent)
            if planned.retain_on_rollback_failure:
                transaction._recovery_files.add(planned.path)
            if planned.replace_existing:
                _write_file(
                    transaction,
                    planned.path,
                    planned.content,
                    replace_existing=True,
                    expected_bytes=planned.expected_bytes,
                )
            else:
                _write_file(transaction, planned.path, planned.content)
    except KeyboardInterrupt as exc:
        if not rollback_on_interrupt:
            raise
        uncertain = transaction._recover_interrupted_link()
        recovery_paths = tuple(sorted(set(uncertain + transaction.rollback()), key=str))
        raise ProjectWriteInterrupted(recovery_paths) from exc
    except (OSError, ValueError) as exc:
        recovery_paths = transaction.rollback()
        raise ProjectWriteError(
            f"Project file write failed: {exc}",
            created_paths=transaction.created_paths,
            recovery_paths=recovery_paths,
        ) from exc
    del root
    return transaction


__all__ = [
    "ProjectFile",
    "ProjectBinaryFile",
    "ProjectWriteError",
    "ProjectWriteInterrupted",
    "ProjectWritePlan",
    "ProjectWriteTransaction",
    "read_regular_file_bytes",
    "write_project_files",
]
