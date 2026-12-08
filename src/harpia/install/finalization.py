"""Local configuration and managed-launcher finalization."""

from __future__ import annotations

import stat
from pathlib import Path

from harpia.config.global_config import load_global_config

from .continuation_state import ContinuationState
from .contracts import JEV_AUTH_REFERENCE
from .paths import is_launcher_content, launcher_content


def _yaml_dump(document: dict[str, object]) -> bytes:
    import yaml

    return yaml.safe_dump(document, sort_keys=False).encode("utf-8")


def write_launcher(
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


def finalize_local_installation(
    state: ContinuationState,
    *,
    staging: bool = False,
) -> tuple[bytes, bytes]:
    """Validate/write global config and finalize managed launchers."""

    root = state.managed_root
    interpreter = root / ".venv" / "bin" / "python"
    command = root / "bin" / "harpia"
    mcp_command = root / "bin" / "harpia-mcp"
    command_content = launcher_content(interpreter, "harpia.adapters.cli.app", "harpia")
    mcp_content = launcher_content(
        interpreter, "harpia.adapters.mcp.server", "harpia-mcp"
    )
    if not staging:
        command.parent.mkdir(parents=True, exist_ok=True)
        if not write_launcher(command, command_content):
            raise RuntimeError(f"Managed launcher conflict: {command}")
        if not write_launcher(mcp_command, mcp_content):
            raise RuntimeError(f"Managed launcher conflict: {mcp_command}")

    config_path = root / "config.yml"
    config = {
        "schema_version": 1,
        "decider": {
            "endpoint_url": state.endpoint_url,
            "provider": state.provider,
            "model": state.model,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 100,
            "keep_alive": None,
            "compute_target": state.compute_target,
            **(
                {"auth_reference": JEV_AUTH_REFERENCE}
                if state.provider == "jev" else {}
            ),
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
    return command_content, mcp_content
