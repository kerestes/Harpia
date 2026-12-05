"""External launcher and reserved harness registration coordination."""

from __future__ import annotations

from pathlib import Path

from harpia.adapters.harness import (
    McpServerDefinition,
    RegistrationResult,
    supported_adapters,
)
from harpia.logging import log_config_mutation

from .finalization import write_launcher
from .paths import (
    external_launcher_path,
    external_mcp_launcher_path,
    launcher_content,
)


def register_installation(
    mcp_command: Path,
    command_content: bytes,
    mcp_content: bytes,
    *,
    previous_root: Path | None = None,
    selected_harness: str,
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    """Register Harpia and restore the prior harness snapshot on failure."""

    previous_command_content = (
        launcher_content(
            previous_root / ".venv" / "bin" / "python",
            "harpia.adapters.cli.app",
            "harpia",
        )
        if previous_root is not None
        else None
    )
    previous_mcp_content = (
        launcher_content(
            previous_root / ".venv" / "bin" / "python",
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
        external = Path.home() / ".local" / "bin"
        for path, content in (
            (external / "harpia", command_content),
            (external / "harpia-mcp", mcp_content),
        ):
            previous_content = (
                previous_command_content
                if path.name == "harpia"
                else previous_mcp_content
            )
            if not write_launcher(
                path,
                content,
                previous_content=previous_content,
                migrate_harpia_launcher=previous_root is not None,
                module=(
                    "harpia.adapters.cli.app"
                    if path.name == "harpia"
                    else "harpia.adapters.mcp.server"
                ),
                name=path.name,
            ):
                warnings.append(
                    f"Preserved conflicting user-local launcher path: {path}"
                )
        server = McpServerDefinition("harpia", (str(mcp_command),))
        for harness, adapter in supported_adapters(home=Path.home()).items():
            registration = adapter.register(
                server, previously_owned=previous_root is not None
            )
            if harness == selected_harness and (
                registration.status != "completed" or not registration.owned
            ):
                raise RuntimeError(
                    f"{harness} MCP registration failed; it must be completed "
                    "and owned: "
                    f"{registration.message or registration.status}"
                )
            if registration.status == "skipped":
                continue
            registrations.append(registration)
            if registration.status == "failed":
                raise RuntimeError(
                    f"{harness} MCP registration failed: "
                    f"{registration.message or registration.status}"
                )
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
            snapshots[path] = path.read_bytes() if path.is_file() else None
        except OSError:
            snapshots[path] = None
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
                if target.is_symlink():
                    raise OSError("harness configuration path is symlinked")
                snapshots[target] = target.read_bytes() if target.is_file() else None
            except OSError:
                snapshots[target] = None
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
