"""External launcher and reserved harness registration coordination."""

from __future__ import annotations

import subprocess
from collections.abc import Mapping
from pathlib import Path

from harpia.adapters.harness import (
    McpServerDefinition,
    RegistrationResult,
    supported_adapters,
)
from harpia.adapters.harness.base import FileHarnessAdapter, _safe_diagnostic
from harpia.adapters.harness.codex import CodexTableLocationError
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths
from harpia.logging import log_config_mutation

from .finalization import write_launcher
from .paths import (
    external_launcher_path,
    external_mcp_launcher_path,
    launcher_content,
)


def register_harnesses(
    adapters: Mapping[str, FileHarnessAdapter],
    server: McpServerDefinition,
    *,
    previously_owned: bool = False,
) -> tuple[RegistrationResult, ...]:
    """Attempt each harness, restoring its snapshot after an unsuccessful result."""
    results: list[RegistrationResult] = []
    for name, adapter in adapters.items():
        targets = (
            adapter.snapshot_targets()
            if callable(getattr(adapter, "snapshot_targets", None))
            else (adapter.target,)
        )
        snapshots: dict[Path, bytes | None] = {}
        try:
            for target in targets:
                if any(part.is_symlink() for part in (target, *target.parents)) or (
                    target.exists() and not target.is_file()
                ):
                    raise OSError("Unsafe harness configuration path")
                snapshots[target] = target.read_bytes() if target.exists() else None
        except OSError:
            results.append(
                RegistrationResult(
                    harness=name,
                    scope="user",
                    name=server.name,
                    status="failed",
                    definition=adapter.definition(server),
                    target=adapter.target,
                    message="Harness configuration could not be safely inspected",
                )
            )
            continue
        try:
            result = adapter.register(server, previously_owned=previously_owned)
        except (OSError, subprocess.SubprocessError, CodexTableLocationError):
            _restore_targets(snapshots)
            result = RegistrationResult(
                harness=name,
                scope="user",
                name=server.name,
                status="failed",
                definition=adapter.definition(server),
                target=adapter.target,
                message="Harness registration encountered an operational error",
            )
        except Exception:
            _restore_targets(snapshots)
            raise
        else:
            if result.status != "completed" or not result.owned:
                _restore_targets(snapshots)
        results.append(result)
    return tuple(results)


def register_installation(
    mcp_command: Path,
    command_content: bytes,
    mcp_content: bytes,
    *,
    previous_root: Path | None = None,
    harnesses: tuple[str, ...],
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    """Register Harpia and restore the prior harness snapshot on failure."""

    previous_command_content = (
        launcher_content(
            LinuxPaths().interpreter(LinuxPaths().environment(previous_root)),
            "harpia.adapters.cli.app",
            "harpia",
        )
        if previous_root is not None
        else None
    )
    previous_mcp_content = (
        launcher_content(
            LinuxPaths().interpreter(LinuxPaths().environment(previous_root)),
            "harpia.adapters.mcp.server",
            "harpia-mcp",
        )
        if previous_root is not None
        else None
    )
    snapshots = _snapshot_targets()
    launcher_snapshots = _snapshot_external_launchers()
    warnings: list[str] = []
    registrations: list[RegistrationResult] = []
    try:
        for path, content, previous_content, module, name in (
            (
                external_launcher_path(),
                command_content,
                previous_command_content,
                "harpia.adapters.cli.app",
                "harpia",
            ),
            (
                external_mcp_launcher_path(),
                mcp_content,
                previous_mcp_content,
                "harpia.adapters.mcp.server",
                "harpia-mcp",
            ),
        ):
            if path not in launcher_snapshots:
                warnings.append(f"Preserved unsafe user-local launcher path: {path}")
                continue
            if not write_launcher(
                path,
                content,
                previous_content=previous_content,
                migrate_harpia_launcher=previous_root is not None,
                module=module,
                name=name,
            ):
                launcher_snapshots.pop(path)
                warnings.append(
                    f"Preserved conflicting user-local launcher path: {path}"
                )
        server = McpServerDefinition("harpia", (str(mcp_command),))
        adapters = supported_adapters(home=Path.home())
        if len(set(harnesses)) != len(harnesses) or any(
            name not in adapters for name in harnesses
        ):
            raise ValueError("Invalid compatible harnesses")
        registrations.extend(
            register_harnesses(
                {name: adapters[name] for name in harnesses},
                server,
                previously_owned=previous_root is not None,
            )
        )
        for registration in registrations:
            if registration.status != "completed" or not registration.owned:
                status: str = registration.status
                if status == "completed":
                    status = "not owned"
                warnings.append(
                    f"{registration.harness} MCP registration "
                    f"{status}: "
                    f"{registration.message or registration.status}"
                )
        if not any(item.status == "completed" and item.owned for item in registrations):
            detail = "; ".join(_safe_diagnostic(item) for item in warnings)
            raise RuntimeError(f"No harness registration succeeded: {detail}")
        return tuple(warnings), tuple(registrations)
    except Exception as exc:
        rollback_errors: list[Exception] = []
        try:
            _restore_targets(snapshots)
        except Exception as restore_error:
            rollback_errors.append(restore_error)
        try:
            _restore_external_launchers(launcher_snapshots)
        except Exception as restore_error:
            rollback_errors.append(restore_error)
        if rollback_errors:
            detail = "; ".join(str(error) for error in rollback_errors)
            raise RuntimeError(f"MCP registration rollback failed: {detail}") from exc
        raise


def _snapshot_external_launchers() -> dict[Path, bytes | None]:
    snapshots: dict[Path, bytes | None] = {}
    for path in (external_launcher_path(), external_mcp_launcher_path()):
        try:
            if any(part.is_symlink() for part in (path, *path.parents)):
                continue
            if path.exists() and not path.is_file():
                continue
            snapshots[path] = path.read_bytes() if path.is_file() else None
        except OSError:
            continue
    return snapshots


def _restore_external_launchers(snapshots: dict[Path, bytes | None]) -> None:
    errors: list[str] = []
    for path, content in snapshots.items():
        try:
            if content is None:
                if path.is_file():
                    path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        except Exception as exc:
            errors.append(f"{path}: {exc}")
    for path, content in snapshots.items():
        try:
            actual = path.read_bytes() if path.is_file() else None
        except Exception as exc:
            errors.append(f"{path}: launcher rollback verification failed: {exc}")
            continue
        if actual != content:
            errors.append(f"launcher rollback verification failed: {path}")
    if errors:
        raise OSError("; ".join(errors))


def _snapshot_targets() -> dict[Path, bytes | None]:
    """Capture supported harness files before the reserved entry is changed."""

    snapshots: dict[Path, bytes | None] = {}
    for adapter in supported_adapters(home=Path.home()).values():
        for target in (
            adapter.snapshot_targets()
            if callable(getattr(adapter, "snapshot_targets", None))
            else (adapter.target,)
        ):
            try:
                if any(part.is_symlink() for part in (target, *target.parents)):
                    continue
                snapshots[target] = target.read_bytes() if target.is_file() else None
            except OSError:
                continue
    return snapshots


def _restore_targets(snapshots: dict[Path, bytes | None]) -> None:
    """Restore every target, then verify every target, collecting all failures."""

    errors: list[str] = []
    for target, content in snapshots.items():
        is_opencode = target.parent.name == "opencode" and target.name in {
            "opencode.json",
            "opencode.jsonc",
        }
        if is_opencode:
            log_config_mutation("rollback-restoration", target, "started")
        try:
            if content is None:
                try:
                    if target.is_file() and not target.is_symlink():
                        target.unlink()
                except FileNotFoundError:
                    pass
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        except Exception as exc:
            errors.append(f"{target}: {exc}")
            if is_opencode:
                log_config_mutation("rollback-restoration", target, "failed")
        else:
            if is_opencode:
                log_config_mutation("rollback-restoration", target, "completed")

    for target, content in snapshots.items():
        try:
            if content is None:
                try:
                    target.lstat()
                except FileNotFoundError:
                    continue
                errors.append(f"harness rollback verification failed: {target}")
                continue
            actual = (
                target.read_bytes()
                if target.is_file() and not target.is_symlink()
                else None
            )
        except Exception as exc:
            errors.append(f"{target}: rollback verification failed: {exc}")
            continue
        if actual != content:
            errors.append(f"harness rollback verification failed: {target}")
    if errors:
        raise OSError("; ".join(errors))
