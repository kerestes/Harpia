"""Claude Code user-scope MCP registration."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from .base import (
    AdapterObservation,
    FileHarnessAdapter,
    json_file_data,
    parse_named_health_output,
    result,
    write_json,
)
from .registration import McpServerDefinition, RegistrationOwnership, RegistrationResult


class ClaudeCodeAdapter(FileHarnessAdapter):
    harness = "Claude Code"
    executable = "claude"

    def parse_health_output(self, stdout: str, stderr: str) -> tuple[bool, str]:
        document, entry, error = self._read_entry("harpia")
        if error:
            return False, f"{self.harness} configuration is unreadable: {error}"
        if document is None or entry is None:
            return False, f"{self.harness} configuration has no Harpia entry"
        if not isinstance(entry, dict):
            return False, f"{self.harness} Harpia configuration entry is invalid"
        if entry.get("type") != "stdio":
            return False, f"{self.harness} Harpia configuration type is invalid"
        command = entry.get("command")
        args = entry.get("args", [])
        if (
            not isinstance(command, str)
            or Path(command).name != "harpia-mcp"
            or not isinstance(args, list)
            or not all(isinstance(item, str) for item in args)
        ):
            return False, f"{self.harness} Harpia configuration command is invalid"
        return parse_named_health_output(
            stdout,
            stderr,
            harness=self.harness,
            expected_type="stdio",
            expected_command=[command, *args],
        )

    @property
    def health_command(self) -> tuple[str, ...]:
        return (self.executable, "mcp", "get", "harpia")

    @property
    def target(self) -> Path:
        return self.home / ".claude.json"

    def definition(self, server: McpServerDefinition) -> dict[str, object]:
        command = server.command[0] if server.command else ""
        return {"type": "stdio", "command": command, "args": list(server.command[1:])}

    def _read_entry(
        self, name: str
    ) -> tuple[dict[str, Any] | None, object, str | None]:
        document, error = json_file_data(self.target)
        if error:
            return None, None, error
        assert document is not None
        servers = document.get("mcpServers", {})
        if not isinstance(servers, dict):
            return (
                document,
                None,
                "Claude Code mcpServers configuration is not an object",
            )
        return document, servers.get(name), None

    def register(
        self, server: McpServerDefinition, *, previously_owned: bool = False
    ) -> RegistrationResult:
        definition = self.definition(server)
        if not self._target_safe():
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message="Claude Code configuration path is unsafe",
            )
        document, current, error = self._read_entry(server.name)
        if error:
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message=error,
            )
        assert document is not None
        before = deepcopy(document)
        servers = document.setdefault("mcpServers", {})
        if not isinstance(servers, dict):
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message="Claude Code mcpServers configuration is not an object",
            )
        migrating = _is_stale_harpia_entry(current, definition)
        if migrating:
            servers[server.name] = definition
        elif not self._available():
            return result(
                self,
                server,
                status="skipped",
                definition=definition,
                message="Claude Code executable is unavailable",
            )
        else:
            servers[server.name] = definition
        latest_document, latest_current, latest_error = self._read_entry(server.name)
        if latest_error or latest_document != before or latest_current != current:
            return result(
                self,
                server,
                status="preserved",
                definition=definition,
                message="Claude Code configuration changed during registration",
            )
        try:
            write_json(self.target, document)
        except OSError as exc:
            return result(
                self, server, status="failed", definition=definition, message=str(exc)
            )
        return result(
            self,
            server,
            status="completed",
            definition=definition,
            owned=True,
            message="Migrated stale Harpia registration" if migrating else "",
        )

    def observe(self, ownership: RegistrationOwnership) -> AdapterObservation:
        if not self._target_safe():
            return AdapterObservation(
                "unreadable", message="Claude Code configuration path is unsafe"
            )
        document, current, error = self._read_entry(ownership.name)
        if error:
            return AdapterObservation("unreadable", message=error)
        if document is None or current is None:
            return AdapterObservation("missing")
        if current == ownership.definition:
            return AdapterObservation("exact", definition=current)
        return AdapterObservation(
            "conflicting", definition=current if isinstance(current, dict) else None
        )

    def observe_for_reconcile(self, server: McpServerDefinition) -> AdapterObservation:
        if not self._target_safe():
            return AdapterObservation("unreadable")
        document, current, error = self._read_entry(server.name)
        if error or document is None:
            return AdapterObservation("unreadable")
        servers = document.get("mcpServers", {})
        if server.name not in servers:
            return AdapterObservation("missing")
        if current == self.definition(server):
            return AdapterObservation("exact")
        return AdapterObservation("conflicting")

    def observe_reserved(self, name: str) -> AdapterObservation:
        if not self._target_safe():
            return AdapterObservation(
                "unreadable", message="Claude Code configuration path is unsafe"
            )
        document, current, error = self._read_entry(name)
        if error or document is None:
            return AdapterObservation(
                "unreadable", message=error or "Claude Code configuration is unreadable"
            )
        if current is None:
            return AdapterObservation("missing")
        return AdapterObservation(
            "present", definition=current if isinstance(current, dict) else None
        )

    def remove(self, ownership: RegistrationOwnership) -> RegistrationResult:
        server = McpServerDefinition(ownership.name, tuple())
        if not self._target_safe():
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message="Claude Code configuration path is unsafe",
            )
        document, current, error = self._read_entry(ownership.name)
        if error or document is None:
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message=error or "Claude Code configuration is unreadable",
            )
        if current is None:
            return result(
                self,
                server,
                status="skipped",
                definition=ownership.definition,
                message="Claude Code entry is already absent",
            )
        servers = document.get("mcpServers")
        if not isinstance(servers, dict):
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message="Claude Code mcpServers configuration is not an object",
            )
        del servers[ownership.name]
        try:
            latest_document, latest_current, latest_error = self._read_entry(
                ownership.name
            )
            if latest_error or latest_document is None or latest_current != current:
                return result(
                    self,
                    server,
                    status="preserved",
                    definition=ownership.definition,
                    message="Claude Code configuration changed during removal",
                )
            write_json(self.target, document)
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
    command = current.get("command")
    return (
        current.get("type") == "stdio"
        and isinstance(command, str)
        and Path(command).name == "harpia-mcp"
    )
