"""Codex user-scope MCP registration in ``config.toml``."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

from .base import (
    AdapterObservation,
    FileHarnessAdapter,
    parse_named_health_output,
    result,
    write_text_atomic,
)
from .registration import McpServerDefinition, RegistrationOwnership, RegistrationResult

_TABLE = re.compile(r"^\s*(\[\[.*\]\]|\[.*\])\s*(?:#.*)?\s*$")


class CodexTableLocationError(ValueError):
    """The reserved Codex table cannot be safely located for editing."""


class CodexAdapter(FileHarnessAdapter):
    harness = "Codex"
    executable = "codex"

    def parse_health_output(self, stdout: str, stderr: str) -> tuple[bool, str]:
        document, error, _ = self._read()
        if error:
            return False, f"{self.harness} configuration is unreadable: {error}"
        if not document:
            return False, f"{self.harness} configuration has no Harpia entry"
        servers = document.get("mcp_servers")
        entry = servers.get("harpia") if isinstance(servers, dict) else None
        if not isinstance(entry, dict):
            return False, f"{self.harness} configuration has no Harpia entry"
        command = entry.get("command")
        args = entry.get("args", [])
        if (
            not isinstance(command, str)
            or not command
            or Path(command).name != "harpia-mcp"
            or not isinstance(args, list)
            or not all(isinstance(item, str) for item in args)
        ):
            return False, f"{self.harness} Harpia configuration command is invalid"
        return parse_named_health_output(
            stdout,
            stderr,
            harness=self.harness,
            expected_command=[command, *args],
        )

    @property
    def health_command(self) -> tuple[str, ...]:
        return (self.executable, "mcp", "list")

    @property
    def target(self) -> Path:
        return self.home / ".codex" / "config.toml"

    def definition(self, server: McpServerDefinition) -> dict[str, object]:
        command = server.command[0] if server.command else ""
        return {"command": command, "args": list(server.command[1:])}

    def _read(self) -> tuple[dict[str, Any] | None, str | None, str]:
        try:
            mode = self.target.lstat().st_mode
        except FileNotFoundError:
            return {}, None, ""
        except OSError as exc:
            return None, f"Codex configuration could not be read: {exc}", ""
        import stat

        if not stat.S_ISREG(mode):
            return None, "Codex configuration target is not a regular file", ""
        try:
            text = self.target.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            return None, f"Codex configuration could not be read: {exc}", ""
        try:
            document = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            return None, f"Codex configuration is not valid TOML: {exc}", text
        return document, None, text

    def _entry(self, document: dict[str, Any], name: str) -> object:
        servers = document.get("mcp_servers", {})
        if not isinstance(servers, dict):
            return _Invalid
        return servers.get(name)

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
                message="Codex configuration path is unsafe",
            )
        document, error, text = self._read()
        if error:
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message=error,
            )
        assert document is not None
        current = self._entry(document, server.name)
        if current is _Invalid:
            return result(
                self,
                server,
                status="failed" if previously_owned else "preserved",
                definition=definition,
                message="Codex mcp_servers configuration is not a table",
            )
        migrating = _is_stale_harpia_entry(current, definition)
        updated = text
        if current is None:
            if not self._available():
                return result(
                    self,
                    server,
                    status="skipped",
                    definition=definition,
                    message="Codex executable is unavailable",
                )
            updated = (
                text
                + ("" if not text or text.endswith("\n") else "\n")
                + self._render_table(server.name, definition)
            )
        else:
            updated = _replace_table(text, f"mcp_servers.{server.name}", definition)
            if not migrating and not self._available():
                return result(
                    self,
                    server,
                    status="skipped",
                    definition=definition,
                    message="Codex executable is unavailable",
                )
        latest_document, latest_error, latest_text = self._read()
        if latest_error or latest_document != document or latest_text != text:
            return result(
                self,
                server,
                status="preserved",
                definition=definition,
                message="Codex configuration changed during registration",
            )
        try:
            write_text_atomic(self.target, updated)
        except (OSError, ValueError) as exc:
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

    @staticmethod
    def _render_table(name: str, definition: dict[str, object]) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise ValueError("Codex server name is not a safe TOML table key")
        return (
            f"[mcp_servers.{name}]\n"
            f"command = {json.dumps(definition['command'])}\n"
            f"args = {json.dumps(definition['args'])}\n"
        )

    def observe(self, ownership: RegistrationOwnership) -> AdapterObservation:
        if not self._target_safe():
            return AdapterObservation(
                "unreadable", message="Codex configuration path is unsafe"
            )
        document, error, _ = self._read()
        if error:
            return AdapterObservation("unreadable", message=error)
        assert document is not None
        current = self._entry(document, ownership.name)
        if current is _Invalid:
            return AdapterObservation(
                "unreadable", message="Codex mcp_servers is not a table"
            )
        if current is None:
            return AdapterObservation("missing")
        if current == ownership.definition:
            return AdapterObservation("exact", definition=current)
        return AdapterObservation(
            "conflicting", definition=current if isinstance(current, dict) else None
        )

    def observe_reserved(self, name: str) -> AdapterObservation:
        if not self._target_safe():
            return AdapterObservation(
                "unreadable", message="Codex configuration path is unsafe"
            )
        document, error, _ = self._read()
        if error or document is None:
            return AdapterObservation(
                "unreadable", message=error or "Codex configuration is unreadable"
            )
        current = self._entry(document, name)
        if current is None:
            return AdapterObservation("missing")
        if current is _Invalid:
            return AdapterObservation(
                "unreadable", message="Codex mcp_servers configuration is not a table"
            )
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
                message="Codex configuration path is unsafe",
            )
        document, error, text = self._read()
        if error or document is None:
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message=error or "Codex configuration is unreadable",
            )
        current = self._entry(document, ownership.name)
        if current is _Invalid:
            return result(
                self,
                server,
                status="preserved",
                definition=ownership.definition,
                message="Codex mcp_servers configuration is not a table",
            )
        if current is None:
            return result(
                self,
                server,
                status="skipped",
                definition=ownership.definition,
                message="Codex entry is already absent",
            )
        try:
            latest_document, latest_error, latest_text = self._read()
            if latest_error or latest_document != document or latest_text != text:
                return result(
                    self,
                    server,
                    status="preserved",
                    definition=ownership.definition,
                    message="Codex configuration changed during removal",
                )
            write_text_atomic(
                self.target, _remove_table(text, f"mcp_servers.{ownership.name}")
            )
        except (OSError, UnicodeError, ValueError) as exc:
            return result(
                self,
                server,
                status="failed",
                definition=ownership.definition,
                message=str(exc),
            )
        return result(self, server, status="completed", definition=ownership.definition)


class _InvalidType:
    pass


_Invalid = _InvalidType()


def _table_header(line: str) -> tuple[str, bool] | None:
    match = _TABLE.match(line)
    if not match:
        return None
    token = match.group(1)
    if token.startswith("[["):
        return token[2:-2], True
    return token[1:-1], False


def _replace_table(text: str, table: str, definition: dict[str, object]) -> str:
    """Replace only one reserved MCP table while retaining every other table."""
    remaining = _remove_table(text, table)
    addition = (
        f"[mcp_servers.{table.rsplit('.', 1)[-1]}]\n"
        f"command = {json.dumps(definition['command'])}\n"
        f"args = {json.dumps(definition['args'])}\n"
    )
    return (
        remaining
        + ("" if not remaining or remaining.endswith("\n") else "\n")
        + addition
    )


def _remove_table(text: str, table: str) -> str:
    lines = text.splitlines(keepends=True)
    starts: list[int] = []
    for index, line in enumerate(lines):
        header = _table_header(line)
        if header is not None and not header[1] and header[0] == table:
            starts.append(index)
    if len(starts) != 1:
        raise CodexTableLocationError(
            "Codex ownership table could not be located uniquely"
        )
    start = starts[0]
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if _table_header(lines[index]) is not None:
            end = index
            break
    between = lines[start + 1 : end]
    comments = [
        line for line in between if not line.strip() or line.lstrip().startswith("#")
    ]
    return "".join(lines[:start] + comments + lines[end:])


def _is_stale_harpia_entry(current: object, desired: dict[str, object]) -> bool:
    if not isinstance(current, dict) or current == desired:
        return False
    command = current.get("command")
    return (
        isinstance(command, str)
        and Path(command).name == "harpia-mcp"
        and current.get("args") == []
    )
