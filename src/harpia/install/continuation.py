"""Managed-interpreter finalization for the Linux installer."""

from __future__ import annotations

import argparse
import json
import stat
from pathlib import Path

from harpia.adapters.harness import McpServerDefinition, supported_adapters
from harpia.config.global_config import load_global_config

from .continuation_state import ContinuationState
from .paths import is_launcher_content, launcher_content


def _yaml_dump(document: dict[str, object]) -> bytes:
    import yaml

    return yaml.safe_dump(document, sort_keys=False).encode("utf-8")


def _write_launcher(
    path: Path,
    content: bytes,
    *,
    previous_content: bytes | None = None,
    migrate_harpia_launcher: bool = False,
    module: str | None = None,
    name: str | None = None,
) -> bool:
    """Write a launcher, migrating only an exact previous Harpia launcher."""

    if path.is_symlink():
        return False
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        mode = None
    if mode is not None:
        if not stat.S_ISREG(mode):
            return False
        existing = path.read_bytes()
        exact_previous = previous_content is not None and existing == previous_content
        generated_previous = (
            migrate_harpia_launcher
            and module is not None
            and name is not None
            and is_launcher_content(existing, module, name)
        )
        if existing != content and not exact_previous and not generated_previous:
            return False
        if existing != content:
            path.write_bytes(content)
        path.chmod(0o755)
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    path.chmod(0o755)
    return True


def _snapshot_targets() -> dict[Path, bytes | None]:
    """Capture supported harness files before the reserved entry is changed."""

    snapshots: dict[Path, bytes | None] = {}
    for adapter in supported_adapters(home=Path.home()).values():
        target = adapter.target
        try:
            if target.is_symlink():
                raise OSError("harness configuration path is symlinked")
            snapshots[target] = target.read_bytes() if target.is_file() else None
        except OSError:
            snapshots[target] = None
    return snapshots


def _restore_targets(snapshots: dict[Path, bytes | None]) -> None:
    for target, content in snapshots.items():
        if content is None:
            try:
                if target.is_file() and not target.is_symlink():
                    target.unlink()
            except FileNotFoundError:
                pass
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)


def _required_artifacts(root: Path, *, staging: bool = False) -> tuple[Path, ...]:
    artifacts = [root / ".venv" / "bin" / "python", root / "config.yml"]
    if not staging:
        artifacts.extend((root / "bin" / "harpia", root / "bin" / "harpia-mcp"))
    return tuple(artifacts)


def finalize_installation(
    state: ContinuationState,
    *,
    register: bool = True,
    staging: bool = False,
    previous_root: Path | None = None,
) -> tuple[str, ...]:
    """Validate config and finish installation under the managed interpreter."""

    root = state.managed_root
    interpreter = root / ".venv" / "bin" / "python"
    command = root / "bin" / "harpia"
    mcp_command = root / "bin" / "harpia-mcp"
    command_content = launcher_content(interpreter, "harpia.adapters.cli.app", "harpia")
    mcp_content = launcher_content(
        interpreter, "harpia.adapters.mcp.server", "harpia-mcp"
    )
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
    if not staging:
        command.parent.mkdir(parents=True, exist_ok=True)
        if not _write_launcher(command, command_content):
            raise RuntimeError(f"Managed launcher conflict: {command}")
        if not _write_launcher(mcp_command, mcp_content):
            raise RuntimeError(f"Managed launcher conflict: {mcp_command}")

    config_path = root / "config.yml"
    config = {
        "schema_version": 1,
        "decider": {
            "endpoint_url": state.endpoint_url,
            "provider": "ollaya",
            "model": state.model,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 100,
            "keep_alive": None,
            "compute_target": state.compute_target,
        },
        "harness": {
            "name": state.harness,
            "model_preferences": list(state.model_preferences),
        },
    }
    # This is deliberately the first canonical validation of the generated or
    # existing global configuration. It therefore runs with managed packages.
    if config_path.exists():
        load_global_config(config_path)
    elif not state.authorize_config:
        raise RuntimeError("Writing Harpia global configuration was not authorized")
    config_path.write_bytes(_yaml_dump(config))
    load_global_config(config_path)

    if not register:
        return ()

    # Registration is the final fallible phase. Restore every touched harness
    # file if one adapter fails so a caller never has to delete a referenced
    # runtime during continuation recovery.
    snapshots = _snapshot_targets()
    warnings: list[str] = []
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
            if not _write_launcher(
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
            if registration.status == "failed":
                raise RuntimeError(
                    f"{harness} MCP registration failed: "
                    f"{registration.message or registration.status}"
                )
            if registration.status in {"preserved", "skipped"}:
                warnings.append(
                    f"{harness} MCP registration: "
                    f"{registration.message or registration.status}"
                )
        return tuple(warnings)
    except Exception:
        try:
            _restore_targets(snapshots)
        except OSError as restore_error:
            raise RuntimeError(
                f"MCP registration rollback failed: {restore_error}"
            ) from restore_error
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harpia.install.continuation")
    parser.add_argument("--state", required=True)
    parser.add_argument("--staging", action="store_true")
    parser.add_argument("--previous-root", type=Path)
    args = parser.parse_args(argv)
    try:
        raw = json.loads(args.state)
        state = ContinuationState.from_mapping(raw)
        warnings = finalize_installation(
            state,
            register=not args.staging,
            staging=args.staging,
            previous_root=args.previous_root,
        )
        missing = tuple(
            str(path)
            for path in _required_artifacts(state.managed_root, staging=args.staging)
            if not path.is_file()
        )
        if missing:
            raise RuntimeError(
                "Managed continuation did not create required artifacts: "
                + ", ".join(missing)
            )
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        import sys

        print(f"Harpia managed continuation failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "completed", "warnings": list(warnings)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
