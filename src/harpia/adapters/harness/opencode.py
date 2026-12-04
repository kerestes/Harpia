"""OpenCode V2 global MCP registration."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

from harpia.logging import log_config_mutation

from .base import (
    AdapterObservation,
    FileHarnessAdapter,
    result,
    write_json,
)
from .registration import McpServerDefinition, RegistrationOwnership, RegistrationResult


class OpenCodeAdapter(FileHarnessAdapter):
    harness = "OpenCode"
    executable = "opencode"

    def __init__(
        self,
        *,
        home: Path | None = None,
        command_runner: Callable[..., subprocess.CompletedProcess[str]] | None = None,
    ) -> None:
        super().__init__(home=home)
        self._command_runner = command_runner or subprocess.run

    @property
    def target(self) -> Path:
        json_path, jsonc_path = self._paths()
        return (
            json_path if json_path.exists() or not jsonc_path.exists() else jsonc_path
        )

    def _paths(self) -> tuple[Path, Path]:
        directory = self.home / ".config" / "opencode"
        return directory / "opencode.json", directory / "opencode.jsonc"

    def _paths_safe(self) -> bool:
        return all(self._path_safe(path) for path in self._paths())

    @staticmethod
    def _path_safe(path: Path) -> bool:
        current = Path(path.anchor)
        for component in path.absolute().parts[1:]:
            current /= component
            if current.is_symlink():
                return False
        if not path.exists():
            return True
        try:
            return path.is_file() and not path.is_symlink()
        except OSError:
            return False

    def definition(self, server: McpServerDefinition) -> dict[str, object]:
        return {
            "type": "local",
            "command": list(server.command),
            "protocol": "2026-07-28",
        }

    def _read_layers(
        self, name: str
    ) -> tuple[list[tuple[Path, dict[str, Any], object]], str | None]:
        layers: list[tuple[Path, dict[str, Any], object]] = []
        for path in self._paths():
            if not path.exists():
                continue
            document, error = _jsonc_file_data(path)
            if error:
                return [], error
            assert document is not None
            mcp = document.get("mcp", {})
            if not isinstance(mcp, dict):
                return [], "OpenCode mcp configuration is not an object"
            servers = mcp.get("servers", {})
            if not isinstance(servers, dict):
                return [], "OpenCode mcp.servers configuration is not an object"
            layers.append((path, document, servers.get(name)))
        return layers, None

    def _migrate_stale_layers(
        self,
        server: McpServerDefinition,
        definition: dict[str, object],
        layers: list[tuple[Path, dict[str, Any], object]],
    ) -> RegistrationResult | None:
        stale = [
            (path, document)
            for path, document, current in layers
            if _is_stale_harpia_entry(current, definition)
        ]
        if not stale:
            return None
        try:
            expected_contents = {path: path.read_bytes() for path, _ in stale}
        except OSError:
            return result(
                self,
                server,
                status="preserved",
                definition=definition,
                message="OpenCode configuration changed during registration",
            )
        latest, latest_error = self._read_layers(server.name)
        try:
            latest_contents = {path: path.read_bytes() for path, _ in stale}
        except OSError:
            return result(
                self,
                server,
                status="preserved",
                definition=definition,
                message="OpenCode configuration changed during registration",
            )
        if (
            latest_error
            or latest != layers
            or latest_contents != expected_contents
        ):
            return result(
                self,
                server,
                status="preserved",
                definition=definition,
                message="OpenCode configuration changed during registration",
            )
        try:
            for path, document in stale:
                updated = deepcopy(document)
                servers = updated["mcp"]["servers"]
                assert isinstance(servers, dict)
                current = servers[server.name]
                if not isinstance(current, dict):
                    raise TypeError("OpenCode Harpia entry is not an object")
                migrated_entry = deepcopy(current)
                migrated_entry["type"] = "local"
                migrated_entry["command"] = list(server.command)
                migrated_entry["protocol"] = "2026-07-28"
                servers[server.name] = migrated_entry
                _write_config(path, updated, "stale-migration", expected_contents[path])
        except (KeyError, OSError, TypeError):
            return result(
                self,
                server,
                status="failed",
                definition=definition,
                message="OpenCode stale registration could not be migrated",
            )
        verified, message, stored_definition = self._persist_and_verify_protocol(server)
        return result(
            self,
            server,
            status="completed" if verified else "failed",
            definition=stored_definition or definition,
            owned=verified,
            message=message or "Migrated stale Harpia registration",
        )

    def _run_registration_command(
        self, server: McpServerDefinition
    ) -> tuple[bool, str]:
        args = [self.executable, "mcp", "add", server.name, "--global", "--"]
        args.extend(server.command)
        environment = dict(os.environ)
        environment["HOME"] = str(self.home)
        environment["XDG_CONFIG_HOME"] = str(self.home / ".config")
        log_config_mutation("delegated-registration", self.target, "started")
        try:
            completed = self._command_runner(
                args,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            log_config_mutation("delegated-registration", self.target, "failed")
            return False, "OpenCode command failure: registration command could not run"
        if completed.returncode != 0:
            log_config_mutation("delegated-registration", self.target, "failed")
            return (
                False,
                "OpenCode command failure: registration command returned non-zero",
            )
        log_config_mutation("delegated-registration", self.target, "completed")
        return True, ""

    def register(
        self, server: McpServerDefinition, *, previously_owned: bool = False
    ) -> RegistrationResult:
        definition = self.definition(server)
        if not self._paths_safe():
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message=(
                    "OpenCode configuration-read failure: unsafe configuration path"
                ),
            )
        layers, error = self._read_layers(server.name)
        if error:
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message="OpenCode configuration-read failure: configuration unreadable",
            )
        if _layers_have_conflicting_entries(layers):
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message="Conflicting Harpia entries exist across OpenCode layers",
            )
        migrated = self._migrate_stale_layers(server, definition, layers)
        if migrated is not None:
            return migrated
        if not self._available():
            return result(
                self,
                server,
                status="skipped",
                definition=definition,
                message="OpenCode executable is unavailable",
            )
        completed, message = self._run_registration_command(server)
        if not completed:
            return result(
                self, server, status="failed", definition=definition, message=message
            )
        persisted, message, stored_definition = self._persist_and_verify_protocol(
            server
        )
        return result(
            self,
            server,
            status="completed" if persisted else "failed",
            definition=stored_definition or definition,
            message=message,
            owned=persisted,
        )

    def _persist_and_verify_protocol(
        self, server: McpServerDefinition
    ) -> tuple[bool, str, dict[str, Any] | None]:
        if not self._paths_safe():
            return (
                False,
                "OpenCode configuration-read failure: unsafe path after registration",
                None,
            )
        layers, error = self._read_layers(server.name)
        if error:
            return (
                False,
                "OpenCode configuration-read failure: configuration unreadable",
                None,
            )
        if _layers_have_conflicting_entries(layers):
            return (
                False,
                "Conflicting Harpia entries exist across OpenCode layers",
                None,
            )
        target_entry = next(
            (current for path, _, current in layers if path == self.target), None
        )
        if not isinstance(target_entry, dict):
            return (
                False,
                "OpenCode Harpia registration postcondition is missing or invalid",
                None,
            )
        if (
            target_entry.get("type") != "local"
            or target_entry.get("command") != list(server.command)
        ):
            return False, "OpenCode Harpia registration command does not match", None
        if target_entry.get("protocol") != "2026-07-28":
            snapshot = deepcopy(layers)
            try:
                expected_contents = {path: path.read_bytes() for path, _, _ in layers}
            except OSError as exc:
                return (
                    False,
                    f"OpenCode configuration could not be read before write: {exc}",
                    None,
                )
            latest, latest_error = self._read_layers(server.name)
            try:
                latest_contents = {path: path.read_bytes() for path, _, _ in layers}
            except OSError as exc:
                return (
                    False,
                    f"OpenCode configuration changed before write: {exc}",
                    None,
                )
            if (
                latest_error
                or latest != snapshot
                or latest_contents != expected_contents
            ):
                return (
                    False,
                    "OpenCode configuration changed during protocol persistence",
                    None,
                )
            if not layers:
                return (
                    False,
                    "OpenCode Harpia registration postcondition is missing",
                    None,
                )
            updates: list[tuple[Path, dict[str, Any]]] = []
            for path, document, current in layers:
                if current is None:
                    continue
                if not isinstance(current, dict):
                    return False, "OpenCode Harpia entry is not an object", None
                updated = deepcopy(document)
                mcp = updated.get("mcp")
                servers = mcp.get("servers") if isinstance(mcp, dict) else None
                if not isinstance(servers, dict):
                    return (
                        False,
                        "OpenCode mcp.servers configuration is not an object",
                        None,
                    )
                changed_entry = deepcopy(current)
                changed_entry["protocol"] = "2026-07-28"
                servers[server.name] = changed_entry
                updates.append((path, updated))
            try:
                for path, updated in updates:
                    _write_config(
                        path, updated, "protocol-persistence", expected_contents[path]
                    )
            except (OSError, TypeError, ValueError) as exc:
                return False, f"OpenCode protocol could not be persisted: {exc}", None
        verified_layers, verify_error = self._read_layers(server.name)
        if verify_error:
            return False, verify_error, None
        if _layers_have_conflicting_entries(verified_layers):
            return (
                False,
                "Conflicting Harpia entries exist across OpenCode layers",
                None,
            )
        verified_entry = next(
            (
                current
                for path, _, current in verified_layers
                if path == self.target
            ),
            None,
        )
        if (
            not isinstance(verified_entry, dict)
            or verified_entry.get("type") != "local"
            or verified_entry.get("command") != list(server.command)
            or verified_entry.get("protocol") != "2026-07-28"
        ):
            return (
                False,
                "OpenCode Harpia registration postcondition did not verify",
                None,
            )
        # Return the canonical managed definition, not arbitrary preserved
        # user options such as environment values or headers. The file has
        # already been independently reread and verified above.
        return True, "", deepcopy(self.definition(server))

    def observe(self, ownership: RegistrationOwnership) -> AdapterObservation:
        if not self._paths_safe():
            return AdapterObservation(
                "unreadable", message="OpenCode configuration path is unsafe"
            )
        layers, error = self._read_layers(ownership.name)
        if error:
            return AdapterObservation("unreadable", message=error)
        entries = [current for _, _, current in layers if current is not None]
        if not entries:
            return AdapterObservation("missing")
        target_current = next(
            (current for path, _, current in layers if path == self.target), None
        )
        if all(current == ownership.definition for current in entries):
            if target_current == ownership.definition:
                return AdapterObservation("exact", definition=ownership.definition)
            return AdapterObservation(
                "conflicting",
                message=(
                    "OpenCode definition is in a lower-precedence configuration layer"
                ),
                definition=entries[0] if isinstance(entries[0], dict) else None,
            )
        return AdapterObservation(
            "conflicting",
            definition=entries[0] if isinstance(entries[0], dict) else None,
        )

    def observe_reserved(self, name: str) -> AdapterObservation:
        if not self._paths_safe():
            return AdapterObservation(
                "unreadable", message="OpenCode configuration path is unsafe"
            )
        layers, error = self._read_layers(name)
        if error:
            return AdapterObservation("unreadable", message=error)
        entries = [current for _, _, current in layers if current is not None]
        if not entries:
            return AdapterObservation("missing")
        current = entries[0]
        return AdapterObservation(
            "present", definition=current if isinstance(current, dict) else None
        )

    def remove(self, ownership: RegistrationOwnership) -> RegistrationResult:
        server = McpServerDefinition(ownership.name, tuple())
        observation = self.observe(ownership)
        if observation.state == "missing":
            return result(
                self,
                server,
                status="skipped",
                definition=ownership.definition,
                message="OpenCode entry is already absent",
            )
        if observation.state != "exact":
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message=observation.message or "OpenCode entry is not unchanged",
            )
        layers, error = self._read_layers(ownership.name)
        if error:
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message=error,
            )
        latest_layers, latest_error = self._read_layers(ownership.name)
        if latest_error or latest_layers != layers:
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message="OpenCode configuration changed during removal",
            )
        try:
            for path, document, current in layers:
                if current != ownership.definition:
                    continue
                mcp = document.get("mcp")
                if not isinstance(mcp, dict):
                    continue
                servers = mcp.get("servers")
                if not isinstance(servers, dict):
                    continue
                del servers[ownership.name]
                _write_config(path, document, "removal")
        except (OSError, KeyError, TypeError) as exc:
            return result(
                self,
                server,
                status="failed",
                definition=ownership.definition,
                message=str(exc),
            )
        return result(self, server, status="completed", definition=ownership.definition)


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _layers_have_conflicting_entries(
    layers: list[tuple[Path, dict[str, Any], object]],
) -> bool:
    entries = [current for _, _, current in layers if current is not None]
    return bool(entries) and any(current != entries[0] for current in entries[1:])


def _is_stale_harpia_entry(current: object, desired: dict[str, object]) -> bool:
    if not isinstance(current, dict) or current == desired:
        return False
    if current.get("type") != "local":
        return False
    command = current.get("command")
    return (
        isinstance(command, list)
        and command != desired.get("command")
        and len(command) == 1
        and isinstance(command[0], str)
        and Path(command[0]).name == "harpia-mcp"
    )


def _jsonc_file_data(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return None, f"Configuration could not be read: {exc}"
    try:
        document = json.loads(
            _strip_jsonc(text), object_pairs_hook=_reject_duplicate_keys
        )
    except (TypeError, ValueError) as exc:
        return None, f"Configuration is not valid OpenCode JSONC: {exc}"
    if not isinstance(document, dict):
        return None, "Configuration root must be a JSON object"
    return document, None


def _strip_jsonc(text: str) -> str:
    """Remove JSONC comments and trailing commas outside quoted strings."""
    without_comments: list[str] = []
    in_string = False
    escaped = False
    index = 0
    while index < len(text):
        char = text[index]
        if in_string:
            without_comments.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
            without_comments.append(char)
            index += 1
        elif char == "/" and index + 1 < len(text) and text[index + 1] == "/":
            index += 2
            while index < len(text) and text[index] not in "\r\n":
                index += 1
            without_comments.append(" ")
        elif char == "/" and index + 1 < len(text) and text[index + 1] == "*":
            index += 2
            while index + 1 < len(text) and text[index : index + 2] != "*/":
                if text[index] in "\r\n":
                    without_comments.append(text[index])
                index += 1
            if index + 1 >= len(text):
                raise ValueError("Unterminated OpenCode JSONC block comment")
            index += 2
            without_comments.append(" ")
        else:
            without_comments.append(char)
            index += 1

    cleaned = "".join(without_comments)
    output: list[str] = []
    in_string = False
    escaped = False
    index = 0
    while index < len(cleaned):
        char = cleaned[index]
        if in_string:
            output.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
            output.append(char)
            index += 1
        elif char == ",":
            lookahead = index + 1
            while lookahead < len(cleaned) and cleaned[lookahead].isspace():
                lookahead += 1
            if lookahead >= len(cleaned) or cleaned[lookahead] not in "}]":
                output.append(char)
            index += 1
        else:
            output.append(char)
            index += 1
    return "".join(output)


def _write_config(
    path: Path,
    document: dict[str, Any],
    operation: str,
    expected_content: bytes | None = None,
) -> None:
    log_config_mutation(operation, path, "started")
    try:
        write_json(path, document, expected_content=expected_content)
    except Exception:
        log_config_mutation(operation, path, "failed")
        raise
    log_config_mutation(operation, path, "completed")
