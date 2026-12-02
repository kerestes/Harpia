"""OpenCode V2 global MCP registration."""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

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
        return {"type": "local", "command": list(server.command)}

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
        latest, latest_error = self._read_layers(server.name)
        if latest_error or latest != layers:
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
                servers[server.name] = definition
                write_json(path, updated)
        except (KeyError, OSError, TypeError) as exc:
            return result(
                self,
                server,
                status="failed",
                definition=definition,
                message=f"OpenCode stale registration could not be migrated: {exc}",
            )
        return result(
            self,
            server,
            status="completed",
            definition=definition,
            owned=True,
            message="Migrated stale Harpia registration",
        )

    def _run_registration_command(
        self, server: McpServerDefinition
    ) -> tuple[bool, str]:
        args = [self.executable, "mcp", "add", server.name, "--global", "--"]
        args.extend(server.command)
        environment = dict(os.environ)
        environment["HOME"] = str(self.home)
        environment["XDG_CONFIG_HOME"] = str(self.home / ".config")
        try:
            completed = self._command_runner(
                args,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            return False, f"OpenCode registration command could not run: {exc}"
        if completed.returncode != 0:
            diagnostics = (completed.stderr or completed.stdout or "").strip()
            detail = f": {diagnostics}" if diagnostics else ""
            return False, f"OpenCode registration command failed{detail}"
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
                message="OpenCode configuration path is unsafe",
            )
        layers, error = self._read_layers(server.name)
        if error:
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message=error,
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
        return result(
            self,
            server,
            status="completed" if completed else "failed",
            definition=definition,
            message=message,
            owned=completed,
        )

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
                write_json(path, document)
        except (OSError, KeyError, TypeError) as exc:
            return result(
                self,
                server,
                status="failed",
                definition=ownership.definition,
                message=str(exc),
            )
        return result(self, server, status="completed", definition=ownership.definition)


def _is_stale_harpia_entry(current: object, desired: dict[str, object]) -> bool:
    if not isinstance(current, dict) or current == desired:
        return False
    if current.get("type") != "local":
        return False
    command = current.get("command")
    return (
        isinstance(command, list)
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
        document = json.loads(_strip_jsonc(text))
    except (TypeError, ValueError) as exc:
        return None, f"Configuration is not valid OpenCode JSONC: {exc}"
    if not isinstance(document, dict):
        return None, "Configuration root must be a JSON object"
    return document, None


def _strip_jsonc(text: str) -> str:
    """Handle only OpenCode comments and trailing commas before JSON decoding."""
    output: list[str] = []
    in_string = False
    escaped = False
    index = 0
    while index < len(text):
        char = text[index]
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
        elif char == "/" and index + 1 < len(text) and text[index + 1] == "/":
            index += 2
            while index < len(text) and text[index] not in "\r\n":
                index += 1
        elif char == "/" and index + 1 < len(text) and text[index + 1] == "*":
            index += 2
            while index + 1 < len(text) and text[index : index + 2] != "*/":
                index += 1
            index = min(index + 2, len(text))
        else:
            output.append(char)
            index += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(output))
