"""Reconcile user-scope harness registrations without reinstalling Harpia."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.adapters.harness import McpServerDefinition, supported_adapters
from harpia.adapters.harness.base import FileHarnessAdapter
from harpia.config.global_config import (
    GlobalConfig,
    _read_regular_bytes,
    global_config_path,
    save_global_config,
)
from harpia.config.paths import managed_installation_path
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths
from harpia.engine.requests import HarnessReconcileRequest
from harpia.install.harness_detection import detect_compatible_harnesses
from harpia.install.installer import SubprocessRunner
from harpia.install.paths import launcher_content
from harpia.install.registration import _restore_targets


@dataclass(frozen=True)
class HarnessReconcileResult:
    exit_code: int
    outcomes: tuple[tuple[str, str], ...]
    diagnostics: tuple[str, ...]
    persisted: bool


def _launcher_is_valid(root: Path) -> bool:
    launcher = LinuxPaths().launcher(root, "harpia-mcp")
    interpreter = LinuxPaths().interpreter(LinuxPaths().environment(root))
    try:
        if any(part.is_symlink() for part in (launcher, *launcher.parents)):
            return False
        mode = launcher.lstat().st_mode
        return (
            stat.S_ISREG(mode)
            and os.access(launcher, os.X_OK)
            and interpreter.is_file()
            and os.access(interpreter, os.X_OK)
            and _read_regular_bytes(launcher)
            == launcher_content(interpreter, "harpia.adapters.mcp.server", "harpia-mcp")
        )
    except OSError:
        return False


def _snapshot(adapter: FileHarnessAdapter) -> dict[Path, bytes | None]:
    snapshots: dict[Path, bytes | None] = {}
    for path in adapter.snapshot_targets():
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise OSError("unsafe target")
        try:
            path.lstat()
        except FileNotFoundError:
            snapshots[path] = None
        else:
            snapshots[path] = _read_regular_bytes(path)
    return snapshots


def _register(
    adapter: FileHarnessAdapter, server: McpServerDefinition
) -> tuple[str, bool]:
    """Attempt a single registration and compensate unsuccessful writes."""
    try:
        snapshots = _snapshot(adapter)
    except (OSError, ValueError):
        return "configuration could not be safely inspected", False
    try:
        # Check again after consent and snapshot: a pre-existing entry is never
        # treated as authorization to replace it.
        if adapter.observe_for_reconcile(server).state != "missing":
            return "configuration changed; preserved", False
        result = adapter.register(server)
        if (
            result.status == "completed"
            and result.owned
            and adapter.observe_for_reconcile(server).state == "exact"
        ):
            return "registered", True
    except (KeyboardInterrupt, EOFError):
        try:
            _restore_targets(snapshots)
        except Exception as exc:
            raise _InterruptedRollback from exc
        raise
    except Exception:
        pass
    try:
        _restore_targets(snapshots)
    except Exception:
        return "registration failed; rollback failed, inspect before retry", False
    return "registration failed; previous configuration restored", False


class _InterruptedRollback(KeyboardInterrupt):
    """An interruption occurred and restoring the current adapter failed."""


def reconcile_harnesses(request: HarnessReconcileRequest) -> HarnessReconcileResult:
    """Observe first, ask individually, and persist the resulting global state once."""
    config_path = global_config_path()
    try:
        expected = _read_regular_bytes(config_path)
        document = yaml.safe_load(expected)
        config = GlobalConfig.model_validate(document)
        if not isinstance(document, dict):
            raise ValueError("invalid configuration")
    except Exception:
        return HarnessReconcileResult(
            1, (), ("Global configuration is unavailable or invalid.",), False
        )

    root = managed_installation_path()
    server = McpServerDefinition(
        "harpia", (str(LinuxPaths().launcher(root, "harpia-mcp")),)
    )
    adapters = supported_adapters(home=Path.home())
    outcomes: list[tuple[str, str]] = []
    diagnostics: list[str] = []
    confirmed: list[str] = []
    failed = False
    interrupted = False
    observation_complete = False
    detected: tuple[str, ...] = ()
    compatible: tuple[str, ...] = ()
    try:
        detection = detect_compatible_harnesses(SubprocessRunner(), home=Path.home())
        detected, compatible = detection.available, detection.compatible
        if "OpenCode" in detected and "OpenCode" not in compatible:
            diagnostics.append(
                "OpenCode is incompatible or its version could not be verified; "
                ">= 2.1.0 is required."
            )
        if not compatible:
            diagnostics.append("No compatible harness was found.")
            failed = True

        missing: list[str] = []
        for name, adapter in adapters.items():
            if name not in detected:
                state = "not detected"
            elif name not in compatible:
                state = "incompatible"
            else:
                try:
                    observed = adapter.observe_for_reconcile(server).state
                except EOFError:
                    raise
                except Exception:
                    observed = "unreadable"
                if observed == "exact":
                    state = "confirmed unchanged"
                    confirmed.append(name)
                elif observed == "missing":
                    state = "not registered"
                    missing.append(name)
                else:
                    state = "conflicting or unverifiable; preserved"
                    failed = True
            outcomes.append((name, state))

        observation_complete = True
        for name, state in outcomes:
            request.interaction.status(name, state)

        for name in missing:
            if not request.interaction.confirm(name):
                outcomes.append((name, "declined"))
                continue
            if not _launcher_is_valid(root):
                outcomes.append((name, "managed launcher unavailable or invalid"))
                failed = True
                continue
            message, success = _register(adapters[name], server)
            outcomes.append((name, message))
            if success:
                confirmed.append(name)
            else:
                failed = True
    except _InterruptedRollback:
        diagnostics.append(
            "Interrupted registration; rollback failed, inspect before retry."
        )
        interrupted = True
    except KeyboardInterrupt:
        diagnostics.append("Interrupted; completed progress will be saved if possible.")
        interrupted = True
    except EOFError:
        diagnostics.append(
            "No terminal input was available; no further registration was authorized."
        )
        failed = True
    except Exception:
        diagnostics.append("Reconciliation failed; completed progress may be partial.")
        failed = True

    if not observation_complete:
        # Preserve the prior snapshot rather than publishing a partial set of
        # confirmations. Its registrations remain unverified in this run.
        detected = tuple(config.harness.detected)
        compatible = tuple(config.harness.compatible)
        confirmed = list(config.harness.registered)
        diagnostics.append(
            "Observation was incomplete; the previous global harness state "
            "was retained and is unverified. Retry reconciliation."
        )
    document["harness"]["detected"] = list(detected)
    document["harness"]["compatible"] = list(compatible)
    document["harness"]["registered"] = [
        name for name in compatible if name in confirmed
    ]
    persisted = False
    try:
        save_global_config(document, config_path, expected_bytes=expected)
        persisted = True
    except KeyboardInterrupt:
        diagnostics.append(
            "Global save was interrupted; its outcome is uncertain and external "
            "registrations may already have changed. Retry to observe current state."
        )
        interrupted = True
    except Exception:
        diagnostics.append(
            "Global configuration could not be saved; external registrations may "
            "already have changed. Retry to observe current state."
        )
        failed = True
    if interrupted:
        return HarnessReconcileResult(
            130, tuple(outcomes), tuple(diagnostics), persisted
        )
    return HarnessReconcileResult(
        1 if failed else 0, tuple(outcomes), tuple(diagnostics), persisted
    )
