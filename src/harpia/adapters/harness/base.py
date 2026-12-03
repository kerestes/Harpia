"""Small shared boundaries for file-backed harness adapters."""

from __future__ import annotations

import os
import shutil
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .registration import McpServerDefinition, RegistrationOwnership, RegistrationResult


@dataclass(frozen=True)
class AdapterObservation:
    """A read-only observation used by uninstall ownership verification."""

    state: str  # exact, missing, conflicting, unreadable
    definition: dict[str, object] | None = None
    message: str = ""


class FileHarnessAdapter:
    harness: str
    executable: str
    scope = "user"

    def __init__(self, *, home: Path | None = None) -> None:
        self.home = home or Path.home()

    @property
    def target(self) -> Path:
        raise NotImplementedError

    def definition(self, server: McpServerDefinition) -> dict[str, object]:
        raise NotImplementedError

    def _available(self) -> bool:
        return shutil.which(self.executable) is not None

    def _target_safe(self) -> bool:
        lexical = Path(os.path.abspath(os.fspath(self.target)))
        current = Path(lexical.anchor)
        for component in lexical.parts[1:]:
            current /= component
            if current.is_symlink():
                return False
        try:
            mode = self.target.lstat().st_mode
        except FileNotFoundError:
            return True
        except OSError:
            return False
        return stat.S_ISREG(mode)

    def register(
        self, server: McpServerDefinition, *, previously_owned: bool = False
    ) -> RegistrationResult:
        raise NotImplementedError

    def observe(self, ownership: RegistrationOwnership) -> AdapterObservation:
        raise NotImplementedError

    def remove(self, ownership: RegistrationOwnership) -> RegistrationResult:
        raise NotImplementedError

    def observe_reserved(self, name: str) -> AdapterObservation:
        raise NotImplementedError


def result(
    adapter: FileHarnessAdapter,
    server: McpServerDefinition,
    *,
    status: str,
    definition: dict[str, object],
    message: str = "",
    owned: bool = False,
) -> RegistrationResult:
    return RegistrationResult(
        harness=adapter.harness,
        scope=adapter.scope,
        name=server.name,
        status=status,  # type: ignore[arg-type]
        definition=definition,
        target=adapter.target,
        message=message,
        owned=owned,
    )


def _contains_json_comments(text: str) -> bool:
    in_string = False
    escaped = False
    index = 0
    while index < len(text):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "/" and index + 1 < len(text) and text[index + 1] in {"/", "*"}:
            return True
        index += 1
    return False


def json_file_data(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    """Read a JSON config, rejecting JSONC rather than risking a rewrite."""

    import json

    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return {}, None
    except OSError as exc:
        return None, f"Configuration could not be read: {exc}"
    if not stat.S_ISREG(mode):
        return None, "Configuration target is not a regular file"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}, None
    except (OSError, UnicodeError) as exc:
        return None, f"Configuration could not be read: {exc}"
    if _contains_json_comments(text):
        return None, "JSONC comments are not safely writable by this adapter"
    try:
        document = json.loads(text)
    except (TypeError, ValueError) as exc:
        return None, f"Configuration is not valid JSON: {exc}"
    if not isinstance(document, dict):
        return None, "Configuration root must be a JSON object"
    return document, None


def write_json(
    path: Path, document: dict[str, Any], *, expected_content: bytes | None = None
) -> None:
    import json

    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(document, indent=2, sort_keys=False) + "\n").encode("utf-8")
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if expected_content is not None:
            try:
                current_content = path.read_bytes()
            except OSError as exc:
                raise OSError(
                    "Configuration changed or became unreadable before replacement: "
                    f"{exc}"
                ) from exc
            if current_content != expected_content:
                raise OSError("Configuration changed before replacement")
        # This compare detects changes observed at the final pre-replace
        # check, but is not an atomic CAS against uncoordinated writers.
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def write_text_atomic(path: Path, text: str) -> None:
    """Atomically replace a regular configuration file in its own directory."""

    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
