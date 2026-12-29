"""Local configuration and managed-launcher finalization."""

from __future__ import annotations

import stat
from pathlib import Path

from harpia.config.global_config import load_global_config, save_global_config
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths

from .continuation_state import ContinuationState
from .contracts import JEV_AUTH_REFERENCE
from .paths import is_launcher_content, launcher_content

_DEFAULT_CONNECT_TIMEOUT_SECONDS = 5
_OLLAYA_REQUEST_TIMEOUT_SECONDS = 120
_JEV_REQUEST_TIMEOUT_SECONDS = 30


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
    paths = LinuxPaths()
    interpreter = paths.interpreter(paths.environment(root))
    command = paths.launcher(root, "harpia")
    mcp_command = paths.launcher(root, "harpia-mcp")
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

    config_path = paths.config(root)
    if config_path.exists():
        # Validate before deriving the replacement document. Existing explicit
        # timeout choices remain authoritative during re-finalization.
        expected = config_path.read_bytes()
        existing_config = load_global_config(config_path)
        connect_timeout_seconds = existing_config.decider.connect_timeout_seconds
        request_timeout_seconds = existing_config.decider.request_timeout_seconds
    else:
        expected = None
        if not state.authorize_config:
            raise RuntimeError("Writing Harpia global configuration was not authorized")
        connect_timeout_seconds = _DEFAULT_CONNECT_TIMEOUT_SECONDS
        request_timeout_seconds = (
            _JEV_REQUEST_TIMEOUT_SECONDS
            if state.provider == "jev"
            else _OLLAYA_REQUEST_TIMEOUT_SECONDS
        )

    config: dict[str, object] = {
        "schema_version": 1,
        "decider": {
            "endpoint_url": state.endpoint_url,
            "provider": state.provider,
            "model": state.model,
            "connect_timeout_seconds": connect_timeout_seconds,
            "request_timeout_seconds": request_timeout_seconds,
            "keep_alive": None,
            "compute_target": state.compute_target,
            **(
                {"auth_reference": JEV_AUTH_REFERENCE}
                if state.provider == "jev"
                else {}
            ),
        },
        "harness": {
            "detected": list(state.detected_harnesses),
            "compatible": list(state.compatible_harnesses),
            "registered": [],
            "model_preferences": list(state.model_preferences),
        },
    }
    if expected is not None and state.provider == "undecided":
        config["decider"] = existing_config.decider.model_dump(mode="json")
        harness = config["harness"]
        assert isinstance(harness, dict)
        harness["model_preferences"] = existing_config.harness.model_preferences
    save_global_config(config, config_path, expected_bytes=expected)
    return command_content, mcp_content
