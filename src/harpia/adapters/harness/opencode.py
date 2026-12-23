"""OpenCode V2 global MCP registration."""

from __future__ import annotations

import json
import os
import subprocess
import time
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

from harpia.logging import log_config_mutation

from .base import (
    AdapterObservation,
    FileHarnessAdapter,
    _safe_diagnostic,
    parse_named_health_output,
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
        health_runner: Callable[..., Any] | None = None,
        health_sleeper: Callable[[float], None] | None = None,
    ) -> None:
        super().__init__(home=home, health_runner=health_runner)
        self._command_runner = command_runner or subprocess.run
        self._health_sleeper = health_sleeper or time.sleep

    @property
    def health_command(self) -> tuple[str, ...]:
        return (self.executable, "api", "mcp.list")

    def verify_health(
        self,
        *,
        timeout_seconds: float = 30.0,
        location: Path | None = None,
    ) -> tuple[bool, str]:
        """Verify Harpia through OpenCode's structured V2 MCP API."""
        layers, error = self._read_layers("harpia")
        if error:
            return False, f"{self.harness} configuration is unreadable: {error}"
        entries = [entry for _, _, entry in layers if entry is not None]
        if not entries or _layers_have_conflicting_entries(layers):
            return False, (
                f"{self.harness} configuration does not contain exactly one "
                "consistent Harpia entry"
            )
        dict_entries = [entry for entry in entries if isinstance(entry, dict)]
        if len(dict_entries) != len(entries):
            return False, f"{self.harness} Harpia configuration entry is invalid"
        valid, detail = self._validate_harpia_entry(dict_entries[0])
        if not valid:
            return False, detail
        for entry in dict_entries[1:]:
            valid, detail = self._validate_harpia_entry(entry)
            if not valid:
                return False, detail
        directory = Path(location) if location is not None else Path.cwd()
        operation = "mcp.list"
        attempt = 0
        while attempt < 5:
            try:
                completed = self._health_runner(
                    [self.executable, "api", operation, "--param",
                     f"location[directory]={directory}"],
                    env={**dict(os.environ), "HOME": str(self.home),
                         "XDG_CONFIG_HOME": str(self.home / ".config")},
                    capture_output=True, text=True, check=False,
                    timeout=timeout_seconds,
                )
            except (subprocess.TimeoutExpired, OSError):
                return False, f"{self.harness} MCP API health check unavailable"
            except Exception:
                return False, f"{self.harness} MCP API health check failed"
            stdout = getattr(completed, "stdout", "") or ""
            stderr = getattr(completed, "stderr", "") or ""
            if completed.returncode != 0:
                if operation == "mcp.list" and _is_v2_operation_failure(stdout, stderr):
                    operation = "v2.mcp.list"
                    # Compatibility discovery is not a readiness attempt.
                    continue
                return False, f"{self.harness} MCP API health check unavailable"
            state, message = _parse_opencode_mcp_api(stdout)
            if state == "connected":
                return True, ""
            if state in {"empty", "pending"} and attempt < 4:
                self._health_sleeper(2.0)
                attempt += 1
                continue
            return False, f"{self.harness} MCP API health check failed: {message}"
        return False, f"{self.harness} MCP API health check failed: readiness timeout"

    @staticmethod
    def _validate_harpia_entry(entry: dict[str, Any]) -> tuple[bool, str]:
        if entry.get("type") != "local":
            return False, "OpenCode Harpia configuration type is invalid"
        command = entry.get("command")
        if (not isinstance(command, list) or not command or
                not all(isinstance(item, str) for item in command) or
                Path(command[0]).name != "harpia-mcp"):
            return False, "OpenCode Harpia configuration command is invalid"
        protocol = entry.get("protocol")
        if protocol is not None and (
            not isinstance(protocol, str)
            or protocol not in {"legacy", "auto", "2026-07-28"}
        ):
            return False, "OpenCode Harpia configuration protocol is invalid"
        return True, ""

    def snapshot_targets(self) -> tuple[Path, ...]:
        return self._paths()

    def parse_health_output(self, stdout: str, stderr: str) -> tuple[bool, str]:
        layers, error = self._read_layers("harpia")
        if error:
            return False, f"{self.harness} configuration is unreadable: {error}"
        entries = [entry for _, _, entry in layers if entry is not None]
        if not entries:
            return False, f"{self.harness} configuration has no Harpia entry"
        if _layers_have_conflicting_entries(layers):
            return False, f"{self.harness} configuration has conflicting Harpia entries"
        entry = entries[0]
        if not isinstance(entry, dict):
            return False, f"{self.harness} Harpia configuration entry is invalid"
        if entry.get("type") != "local":
            return False, f"{self.harness} Harpia configuration type is invalid"
        command = entry.get("command")
        if (
            not isinstance(command, list)
            or not command
            or not all(isinstance(item, str) for item in command)
            or Path(command[0]).name != "harpia-mcp"
        ):
            return False, f"{self.harness} Harpia configuration command is invalid"
        protocol = entry.get("protocol")
        if protocol is not None and protocol not in {"legacy", "auto", "2026-07-28"}:
            return False, f"{self.harness} Harpia configuration protocol is invalid"
        return parse_named_health_output(
            stdout,
            stderr,
            harness=self.harness,
            expected_type="local",
            expected_command=command,
            expected_protocol=protocol,
        )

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
        if latest_error or latest != layers or latest_contents != expected_contents:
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
                if "protocol" in current and not _valid_protocol(current["protocol"]):
                    raise ValueError("unsupported OpenCode protocol")
                servers[server.name] = migrated_entry
                _write_config(path, updated, "stale-migration", expected_contents[path])
        except (KeyError, OSError, TypeError, ValueError):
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
    ) -> tuple[bool, str, bool]:
        """Run the supported add command and retry only negotiation failures."""

        args = [self.executable, "mcp", "add", server.name, "--global", "--"]
        args.extend(server.command)
        environment = dict(os.environ)
        environment["HOME"] = str(self.home)
        environment["XDG_CONFIG_HOME"] = str(self.home / ".config")

        def run_once() -> Any | None:
            try:
                return self._command_runner(
                    args,
                    env=environment,
                    capture_output=True,
                    text=True,
                    check=False,
                )
            except Exception:
                return None

        def detail(completed: Any | None) -> str:
            if completed is None:
                return "command could not run"
            output = (
                getattr(completed, "stderr", "")
                or getattr(completed, "stdout", "")
                or ""
            ).strip()
            return _safe_command_text(output) or "command returned no diagnostics"

        log_config_mutation("delegated-registration", self.target, "started")
        first = run_once()
        if first is None:
            log_config_mutation("delegated-registration", self.target, "failed")
            return False, "OpenCode command failure: command could not run", False
        if first.returncode == 0:
            log_config_mutation("delegated-registration", self.target, "completed")
            return True, "", False

        first_detail = detail(first)
        if not _is_protocol_negotiation_failure(
            getattr(first, "stdout", "") or "", getattr(first, "stderr", "") or ""
        ):
            log_config_mutation("delegated-registration", self.target, "failed")
            return False, f"OpenCode command failure: {first_detail}", False

        persisted, persist_message = self._persist_modern_protocol(server)
        if not persisted:
            log_config_mutation("delegated-registration", self.target, "failed")
            return (
                False,
                "OpenCode protocol negotiation failed; first attempt: "
                f"{first_detail}; modern protocol could not be persisted: "
                f"{persist_message}",
                True,
            )
        retry = run_once()
        if retry is None:
            log_config_mutation("delegated-registration", self.target, "failed")
            return (
                False,
                "OpenCode protocol negotiation failed; first attempt: "
                f"{first_detail}; modern retry: command could not run",
                True,
            )
        if retry.returncode != 0:
            log_config_mutation("delegated-registration", self.target, "failed")
            return (
                False,
                "OpenCode protocol negotiation failed; first attempt: "
                f"{first_detail}; modern retry: {detail(retry)}",
                True,
            )
        persisted, persist_message = self._persist_modern_protocol(server)
        if not persisted:
            log_config_mutation("delegated-registration", self.target, "failed")
            return (
                False,
                "OpenCode protocol negotiation fallback returned success but "
                f"could not be persisted: {persist_message}",
                True,
            )
        log_config_mutation("delegated-registration", self.target, "completed")
        return (
            True,
            "OpenCode protocol negotiation fallback succeeded; first attempt: "
            f"{first_detail}; modern retry completed",
            True,
        )

    def _persist_modern_protocol(self, server: McpServerDefinition) -> tuple[bool, str]:
        """Guardedly pin every OpenCode layer containing, or creating, Harpia."""

        if not self._paths_safe():
            return False, "OpenCode configuration-read failure: unsafe path"
        layers, error = self._read_layers(server.name)
        if error:
            return (
                False,
                "OpenCode configuration-read failure: configuration unreadable",
            )
        entries = [
            (path, document, entry)
            for path, document, entry in layers
            if entry is not None
        ]
        if entries and _layers_have_conflicting_entries(layers):
            return (
                False,
                "Conflicting or missing Harpia entries exist across OpenCode layers",
            )

        try:
            expected = {path: path.read_bytes() for path, _, _ in layers}
            latest, latest_error = self._read_layers(server.name)
            latest_bytes = {path: path.read_bytes() for path, _, _ in latest}
        except OSError:
            return False, "OpenCode configuration changed before protocol fallback"
        if latest_error or latest != layers or latest_bytes != expected:
            return False, "OpenCode configuration changed before protocol fallback"

        if entries:
            affected = entries
        elif layers:
            # The CLI may report negotiation failure before creating the entry.
            # Persist the managed entry in every existing OpenCode layer before retry.
            affected = [(path, document, None) for path, document, _ in layers]
        else:
            # No layer exists yet; create the normal JSON target with a pinned entry.
            affected = [(self.target, {}, None)]

        try:
            for path, document, current in affected:
                if current is not None and not isinstance(current, dict):
                    return (
                        False,
                        (
                            "OpenCode protocol fallback postcondition is "
                            "missing or invalid"
                        ),
                    )
                updated = deepcopy(document)
                mcp = updated.setdefault("mcp", {})
                if not isinstance(mcp, dict):
                    return (
                        False,
                        (
                            "OpenCode protocol fallback postcondition is "
                            "missing or invalid"
                        ),
                    )
                servers = mcp.setdefault("servers", {})
                if not isinstance(servers, dict):
                    return (
                        False,
                        (
                            "OpenCode protocol fallback postcondition is "
                            "missing or invalid"
                        ),
                    )
                entry = deepcopy(current) if isinstance(current, dict) else {}
                entry["type"] = "local"
                entry["command"] = list(server.command)
                entry["protocol"] = "2026-07-28"
                servers[server.name] = entry
                _write_config(path, updated, "protocol-fallback", expected.get(path))
        except (KeyError, OSError, TypeError, ValueError):
            return False, "OpenCode protocol fallback could not be persisted"
        verified, verify_error, _ = self._persist_and_verify_protocol(
            server, require_protocol="2026-07-28"
        )
        return (True, "") if verified else (False, verify_error)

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
        current_entries = [current for _, _, current in layers if current is not None]
        if current_entries and all(
            isinstance(current, dict)
            and current.get("type") == "local"
            and current.get("command") == list(server.command)
            and (
                current.get("protocol", "auto") is None
                or (
                    isinstance(current.get("protocol", "auto"), str)
                    and current.get("protocol", "auto")
                    in {"legacy", "auto", "2026-07-28"}
                )
            )
            for current in current_entries
        ):
            persisted, message = self._persist_modern_protocol(server)
            stored_definition = (
                self._persist_and_verify_protocol(
                    server, require_protocol="2026-07-28"
                )[2]
                if persisted
                else None
            )
            return result(
                self,
                server,
                status="completed" if persisted else "failed",
                definition=stored_definition or definition,
                message=message,
                owned=persisted,
            )
        if not self._available():
            return result(
                self,
                server,
                status="skipped",
                definition=definition,
                message="OpenCode executable is unavailable",
            )
        completed, message, fallback = self._run_registration_command(server)
        if not completed:
            return result(
                self, server, status="failed", definition=definition, message=message
            )
        # A successful CLI invocation is not itself a registration
        # postcondition.  It must have produced the expected entry before we
        # pin and verify the dated protocol; do not manufacture or overwrite a
        # mismatched entry on the success path.
        post_layers, post_error = self._read_layers(server.name)
        post_entries = [entry for _, _, entry in post_layers if entry is not None]
        if (
            post_error
            or not post_entries
            or any(
                not isinstance(entry, dict)
                or entry.get("type") != "local"
                or entry.get("command") != list(server.command)
                for entry in post_entries
            )
        ):
            return result(
                self,
                server,
                status="failed",
                definition=definition,
                message=(
                    "OpenCode configuration-read failure: postcondition is "
                    "missing or invalid"
                    if post_error
                    else "OpenCode registration postcondition is missing or invalid"
                ),
            )
        persisted_fallback, fallback_message = self._persist_modern_protocol(server)
        if not persisted_fallback:
            return result(
                self,
                server,
                status="failed",
                definition=definition,
                message=f"{message}; {fallback_message}",
            )
        persisted, verify_message, stored_definition = (
            self._persist_and_verify_protocol(server, require_protocol="2026-07-28")
        )
        if verify_message:
            message = f"{message}; {verify_message}" if message else verify_message
        return result(
            self,
            server,
            status="completed" if persisted else "failed",
            definition=stored_definition or definition,
            message=message,
            owned=persisted,
        )

    def _persist_and_verify_protocol(
        self, server: McpServerDefinition, *, require_protocol: str | None = None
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
        entries = [current for _, _, current in layers if current is not None]
        if not entries:
            return (
                False,
                "OpenCode Harpia registration postcondition is missing or invalid",
                None,
            )
        if any(
            not isinstance(entry, dict)
            or entry.get("type") != "local"
            or entry.get("command") != list(server.command)
            or not _valid_protocol(entry.get("protocol"))
            or (
                require_protocol is not None
                and entry.get("protocol") != require_protocol
            )
            for entry in entries
        ):
            return (
                False,
                "OpenCode Harpia registration postcondition is invalid",
                None,
            )
        verified_layers, verify_error = self._read_layers(server.name)
        if verify_error:
            return False, verify_error, None
        if _layers_have_conflicting_entries(verified_layers):
            return (
                False,
                "Conflicting Harpia entries exist across OpenCode layers",
                None,
            )
        verified_entries = [
            current for _, _, current in verified_layers if current is not None
        ]
        if not verified_entries or any(
            not isinstance(entry, dict)
            or entry.get("type") != "local"
            or entry.get("command") != list(server.command)
            or not _valid_protocol(entry.get("protocol", "auto"))
            or (
                require_protocol is not None
                and entry.get("protocol") != require_protocol
            )
            for entry in verified_entries
        ):
            return (
                False,
                "OpenCode Harpia registration postcondition did not verify",
                None,
            )
        first_verified = verified_entries[0]
        if not isinstance(first_verified, dict):
            return (
                False,
                "OpenCode Harpia registration postcondition did not verify",
                None,
            )
        protocol = first_verified.get("protocol")
        canonical = deepcopy(self.definition(server))
        if isinstance(protocol, str):
            canonical["protocol"] = protocol
        return True, "", canonical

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
        if all(current == ownership.definition for current in entries):
            return AdapterObservation("exact", definition=ownership.definition)
        return AdapterObservation(
            "conflicting",
            definition=entries[0] if isinstance(entries[0], dict) else None,
        )

    def observe_for_reconcile(self, server: McpServerDefinition) -> AdapterObservation:
        if not self._paths_safe():
            return AdapterObservation("unreadable")
        layers, error = self._read_layers(server.name)
        if error:
            return AdapterObservation("unreadable")
        entries = [
            document["mcp"]["servers"][server.name]
            for _, document, _ in layers
            if server.name in document.get("mcp", {}).get("servers", {})
        ]
        if not entries:
            return AdapterObservation("missing")
        if all(entry == self.definition(server) for entry in entries):
            return AdapterObservation("exact")
        return AdapterObservation("conflicting")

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


def _opencode_error_diagnostic(error: str) -> str:
    detail = _safe_diagnostic(error)
    if "ModuleNotFoundError" in error or "No module named 'harpia'" in error:
        return f"managed launcher/package import failure: {detail}"
    return detail


def _valid_protocol(value: object) -> bool:
    return value is None or (
        isinstance(value, str) and value in {"legacy", "auto", "2026-07-28"}
    )


def _parse_opencode_mcp_api(text: str) -> tuple[str, str]:
    """Validate the closed V2 ``GET /api/mcp`` response shape."""
    try:
        payload = json.loads(text)
    except (TypeError, ValueError):
        return "malformed", "malformed JSON response"
    if not isinstance(payload, dict) or set(payload) != {"location", "data"}:
        return "malformed", "malformed MCP API response"
    location = payload["location"]
    if not isinstance(location, dict) or not isinstance(location.get("directory"), str):
        return "malformed", "malformed MCP API location"
    records = payload["data"]
    if not isinstance(records, list):
        return "malformed", "malformed MCP API data"
    harpia = [
        item for item in records
        if isinstance(item, dict) and item.get("name") == "harpia"
    ]
    if len(harpia) > 1:
        return "malformed", "duplicate Harpia records"
    if not harpia:
        return "empty", "Harpia record is absent"
    record = harpia[0]
    allowed_fields = {"name", "status", "integrationID", "title", "error"}
    if set(record) - allowed_fields or set(record) < {"name", "status"}:
        return "malformed", "malformed Harpia record"
    if not isinstance(record["name"], str):
        return "malformed", "malformed Harpia name"
    for optional in ("integrationID", "title"):
        if optional in record and not isinstance(record[optional], str):
            return "malformed", f"malformed Harpia {optional}"
    status = record["status"]
    if not isinstance(status, dict) or set(status) - {"status", "error"}:
        return "malformed", "malformed Harpia status"
    if not isinstance(status.get("status"), str):
        return "malformed", "malformed Harpia status"
    value = status["status"]
    if value in {"failed", "needs_auth"}:
        error = status.get("error")
        if not isinstance(error, str):
            return "malformed", f"Harpia {value} status has no error"
        return value, (
            f"Harpia connection is {value}: "
            f"{_opencode_error_diagnostic(error)}"
        )
    if "error" in status:
        return "malformed", "malformed Harpia status error"
    if value == "connected":
        return "connected", ""
    if value == "pending":
        return "pending", "Harpia connection is pending"
    if value == "disabled":
        return value, f"Harpia connection is {value}"
    return "malformed", "unknown Harpia status"


def _is_v2_operation_failure(stdout: str, stderr: str) -> bool:
    text = f"{stdout}\n{stderr}".casefold()
    return any(marker in text for marker in (
        "operation not found", "unknown operation", "mcp.list is not",
        "v2.mcp.list", "404 not found",
    ))


def _is_protocol_negotiation_failure(stdout: str, stderr: str) -> bool:
    """Recognize only explicit OpenCode negotiation failures."""

    for line in f"{stdout}\n{stderr}".splitlines():
        text = line.strip().lower()
        if not text or any(
            word in text
            for word in ("transport", "connection", "import", "module", "process")
        ):
            continue
        if (
            "protocol negotiation failed" in text
            or "unsupported protocol" in text
            or "protocol version mismatch" in text
            or "no compatible protocol" in text
        ):
            return True
    return False


def _safe_command_text(value: str) -> str:
    """Use the shared bounded diagnostic sanitizer for command output."""

    return _safe_diagnostic(value)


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
