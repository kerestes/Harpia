"""Dependency-light canonical installer paths."""

from __future__ import annotations

import shlex
from pathlib import Path

from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths


def external_launcher_path() -> Path:
    return LinuxPaths().external_launcher("harpia")


def external_mcp_launcher_path() -> Path:
    return LinuxPaths().external_launcher("harpia-mcp")


def launcher_content(interpreter: Path, module: str, name: str) -> bytes:
    """Render one direct POSIX launcher without importing runtime dependencies."""
    return (
        "#!/bin/sh\n"
        f"exec {shlex.quote(str(interpreter))} -c "
        f"'from {module} import main; main()' \"$@\"\n"
    ).encode()


def _launcher_tokens(content: bytes) -> list[str] | None:
    try:
        lines = content.decode("utf-8").splitlines()
        return shlex.split(lines[1], posix=True) if len(lines) == 2 else None
    except (UnicodeDecodeError, ValueError):
        return None


def is_launcher_content(content: bytes, module: str, name: str) -> bool:
    """Recognize the exact argv shape emitted by :func:`launcher_content`."""
    tokens = _launcher_tokens(content)
    if tokens is None:
        return False
    try:
        shebang = content.decode("utf-8").splitlines()[0]
    except (UnicodeDecodeError, IndexError):
        return False
    return (
        len(tokens) >= 5
        and shebang == "#!/bin/sh"
        and tokens[0] == "exec"
        and tokens[2] == "-c"
        and tokens[3] == f"from {module} import main; main()"
        and (
            (len(tokens) == 5 and tokens[4] == "$@")
            or (len(tokens) == 6 and tokens[4] == name and tokens[5] == "$@")
        )
    )


def is_launcher_for_interpreter(
    content: bytes, interpreter: Path, module: str, name: str
) -> bool:
    """Recognize a Harpia launcher bound to one exact managed interpreter."""
    tokens = _launcher_tokens(content)
    return (
        tokens is not None
        and len(tokens) > 1
        and is_launcher_content(content, module, name)
        and tokens[1] == str(interpreter)
    )
