"""Small shared boundaries for file-backed harness adapters."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unicodedata
from collections.abc import Callable, Mapping, Sequence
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

    def __init__(
        self,
        *,
        home: Path | None = None,
        health_runner: Callable[..., Any] | None = None,
    ) -> None:
        self.home = home or Path.home()
        self._health_runner = health_runner or subprocess.run

    @property
    def target(self) -> Path:
        raise NotImplementedError

    def definition(self, server: McpServerDefinition) -> dict[str, object]:
        raise NotImplementedError

    def available(self) -> bool:
        """Report whether the adapter executable is available on PATH."""
        return self._available()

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

    def observe_for_reconcile(self, server: McpServerDefinition) -> AdapterObservation:
        """Observe the exact managed definition without changing configuration."""
        ownership = RegistrationOwnership.from_definition(
            harness=self.harness,
            scope=self.scope,
            name=server.name,
            definition=self.definition(server),
        )
        return self.observe(ownership)

    def remove(self, ownership: RegistrationOwnership) -> RegistrationResult:
        raise NotImplementedError

    def observe_reserved(self, name: str) -> AdapterObservation:
        raise NotImplementedError

    def snapshot_targets(self) -> tuple[Path, ...]:
        """Return every configuration layer this adapter may mutate."""

        return (self.target,)

    def parse_health_output(self, stdout: str, stderr: str) -> tuple[bool, str]:
        """Parse native health output; adapters must prove their own entry."""

        del stdout, stderr
        return False, "native health output did not confirm Harpia"

    @property
    def health_command(self) -> tuple[str, ...]:
        """Return the approved native command used for selected-harness health."""

        raise NotImplementedError

    def reload_configuration(self) -> bool:
        """Reload configuration when this harness exposes an approved operation.

        The initial supported harnesses do not expose a separate reload command.
        Subclasses may opt in only when the harness contract provides one.
        """

        return False

    def verify_health(self, *, timeout_seconds: float = 30.0) -> tuple[bool, str]:
        """Run the selected harness's native MCP health command fail-closed."""

        attempts = 0
        while True:
            try:
                completed = self._health_runner(
                    list(self.health_command),
                    env={
                        **dict(os.environ),
                        "HOME": str(self.home),
                        "XDG_CONFIG_HOME": str(self.home / ".config"),
                    },
                    capture_output=True,
                    text=True,
                    check=False,
                    timeout=timeout_seconds,
                )
            except subprocess.TimeoutExpired:
                message = f"{self.harness} MCP health check timed out"
            except OSError:
                message = f"{self.harness} MCP health check could not run"
            except Exception:
                message = f"{self.harness} MCP health check failed"
            else:
                stdout = getattr(completed, "stdout", "") or ""
                stderr = getattr(completed, "stderr", "") or ""
                if completed.returncode == 0:
                    valid, detail = self.parse_health_output(stdout, stderr)
                    if valid:
                        return True, ""
                    message = (
                        f"{self.harness} MCP health check did not confirm Harpia: "
                        f"{detail}; output: {_safe_health_text(stdout or stderr)}"
                    )
                else:
                    message = f"{self.harness} MCP health check returned non-zero"
                    detail = _safe_health_text(stderr or stdout)
                    if detail:
                        message += f": {detail}"

            if attempts == 0 and self.reload_configuration():
                attempts += 1
                continue
            return False, message

    # Keep a descriptive alias for callers that use the adapter contract name.
    health_check = verify_health
    check_health = verify_health


_HEALTH_POSITIVE = {"connected", "ready", "running", "enabled", "healthy", "ok"}
_HEALTH_NEGATIVE = {
    "disconnected",
    "not connected",
    "failed",
    "failure",
    "broken",
    "unsupported",
    "error",
    "unhealthy",
    "stopped",
    "unavailable",
    "disabled",
}


def parse_named_health_output(
    stdout: str,
    stderr: str,
    *,
    harness: str,
    expected_type: str | None = None,
    expected_command: str | Sequence[str] | None = None,
    expected_protocol: str | None = None,
) -> tuple[bool, str]:
    """Prove exactly one positive ``harpia`` record in native output."""
    text = "\n".join(
        stream.strip() for stream in (stdout, stderr) if stream and stream.strip()
    )
    if not text:
        return False, f"{harness} output was empty"
    try:
        payload = json.loads(text)
    except (TypeError, ValueError):
        records = _text_health_records(text)
    else:
        records = _json_health_records(payload)
    if len(records) != 1:
        return False, f"{harness} output did not contain exactly one harpia record"
    record = records[0]
    if record.get("name") != "harpia":
        return False, f"{harness} output did not identify harpia"
    if (
        expected_type is not None
        and "type" in record
        and record.get("type") != expected_type
    ):
        return False, f"{harness} harpia record has an unexpected type"
    if "command" in record or "args" in record:
        command = _health_record_command(record)
        if command is None or os.path.basename(command[0]) != "harpia-mcp":
            return False, f"{harness} harpia record has an unexpected command"
        if expected_command is not None:
            expected = (
                [expected_command]
                if isinstance(expected_command, str)
                else list(expected_command)
            )
            if command != expected:
                return False, f"{harness} harpia record command does not match"
    if "protocol" in record and record.get("protocol") not in {
        "legacy",
        "auto",
        "2026-07-28",
    }:
        return False, f"{harness} harpia record has an unsupported protocol"
    if (
        expected_protocol is not None
        and "protocol" in record
        and record.get("protocol") != expected_protocol
    ):
        return False, f"{harness} harpia record protocol does not match"
    raw_status = record.get("status")
    if not isinstance(raw_status, str):
        return False, f"{harness} harpia record has no status"
    status = " ".join(raw_status.casefold().split())
    if status in _HEALTH_NEGATIVE:
        return False, f"{harness} harpia record is {status}"
    if status not in _HEALTH_POSITIVE:
        return False, f"{harness} harpia record has ambiguous status"
    return True, ""


def _health_record_command(record: Mapping[str, object]) -> list[str] | None:
    command = record.get("command")
    args = record.get("args", [])
    if isinstance(command, str):
        command_parts = [command]
    elif isinstance(command, list) and all(isinstance(item, str) for item in command):
        command_parts = list(command)
    else:
        return None
    if not isinstance(args, list) or not all(isinstance(item, str) for item in args):
        return None
    return command_parts + list(args)


def _json_health_records(payload: object) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    if isinstance(payload, list):
        return [
            dict(item)
            for item in payload
            if isinstance(item, Mapping) and item.get("name") == "harpia"
        ]
    if not isinstance(payload, Mapping):
        return records
    if payload.get("name") == "harpia":
        records.append(dict(payload))
    for key in ("servers", "mcpServers"):
        collection = payload.get(key)
        if isinstance(collection, list):
            records.extend(
                dict(item)
                for item in collection
                if isinstance(item, Mapping) and item.get("name") == "harpia"
            )
        elif isinstance(collection, Mapping):
            item = collection.get("harpia")
            if isinstance(item, Mapping):
                record = dict(item)
                record.setdefault("name", "harpia")
                records.append(record)
    mcp = payload.get("mcp")
    if isinstance(mcp, Mapping):
        records.extend(_json_health_records(mcp))
    named = payload.get("harpia")
    if isinstance(named, Mapping):
        record = dict(named)
        record.setdefault("name", "harpia")
        records.append(record)
    return records


def _text_health_records(text: str) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for line in text.splitlines():
        clean = line.strip(" \t|*-:")
        match = re.match(r"(?i)^harpia(?:\s*[:|]\s*|\s+)(?P<status>.+?)\s*$", clean)
        if not match:
            continue
        remainder = match.group("status")
        status_pattern = (
            r"(?i)(?:not\s+connected|disconnected|connected|failed|failure|"
            r"broken|unsupported|error|unhealthy|stopped|unavailable|disabled|"
            r"ready|running|enabled|healthy|ok)\b"
        )
        status_matches = list(re.finditer(status_pattern, remainder))
        status_match = status_matches[0] if status_matches else None
        status = (
            "ambiguous"
            if len(status_matches) > 1
            else (
                status_match.group(0)
                if status_match is not None
                else re.split(r"\s{2,}|\t|\s*[,|]\s*", remainder, maxsplit=1)[0]
            )
        )
        record: dict[str, object] = {"name": "harpia", "status": status}
        for key, value in re.findall(
            r"(?i)\b(type|command|protocol)\s*[:=]\s*([^\s,|]+)", remainder
        ):
            record[key.casefold()] = value.strip("\"'")
        args_match = re.search(r"(?i)\bargs\s*[:=]\s*([^|]+)", remainder)
        if args_match:
            record["args"] = args_match.group(1).strip().split()
        records.append(record)
    return records


def _safe_health_text(value: str) -> str:
    return _safe_diagnostic(value)


def _safe_diagnostic(value: str, *, limit: int = 512) -> str:
    """Return one bounded diagnostic with credentials and controls removed."""
    value = re.sub(r"(?i)(https?://)[^/\s?#]*@", r"\1[redacted]@", value)
    value = re.sub(
        r"(?i)\"?authorization\"?\s*[:=]\s*"
        r"(?:\"(?:bearer|basic)\s+[^\"]*\"|(?:bearer|basic)\s+[^\s,;]+)",
        "Authorization: [redacted]",
        value,
    )
    value = re.sub(
        r"(?i)\"?(?:authorization|access[_-]?token|api[_-]?key|x-api-key|"
        r"password|secret|token|prompt)\"?\s*[:=]\s*"
        r"(?:\"[^\"]*\"|'[^']*'|[^&\s,;]+)",
        "[redacted]",
        value,
    )
    value = re.sub(
        r"(?i)\bauthorization\s*:\s*(?:bearer|basic)\s+[^\s]+",
        "Authorization: [redacted]",
        value,
    )
    value = re.sub(r"(?i)\b(?:bearer|basic)\s+[^\s,;]+", "[redacted]", value)
    value = re.sub(
        r"(?i)\bprompt\s*[:=]\s*[^\r\n\x00-\x1f]*", "prompt=[redacted]", value
    )
    value = "".join(
        " " if unicodedata.category(char).startswith("C") else char for char in value
    )
    return value[:limit] + ("..." if len(value) > limit else "")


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


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    document: dict[str, Any] = {}
    for key, value in pairs:
        if key in document:
            raise ValueError("Duplicate JSON object key")
        document[key] = value
    return document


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
        document = json.loads(text, object_pairs_hook=_unique_json_object)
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
