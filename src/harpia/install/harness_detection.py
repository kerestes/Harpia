"""Reusable detection of installed supported harness executables."""

import re
from dataclasses import dataclass
from pathlib import Path

from harpia.adapters.harness import supported_adapters
from harpia.adapters.harness.base import _safe_diagnostic

from .contracts import (
    OPENCODE_MINIMUM_VERSION,
    CommandRunner,
    OpenCodeCompatibilityError,
)


def detect_available_harnesses(*, home: Path | None = None) -> tuple[str, ...]:
    """Return available harnesses in the adapters' deterministic order."""
    return tuple(
        name
        for name, adapter in supported_adapters(home=home).items()
        if adapter.available()
    )


_OPENCODE_VERSION_PATTERN = re.compile(
    r"^\s*(?:opencode(?:\s+version)?\s+)?v?(\d+)\.(\d+)\.(\d+)(?:\s+.*)?$",
    re.IGNORECASE,
)


def parse_opencode_version(output: str) -> tuple[int, int, int] | None:
    match = _OPENCODE_VERSION_PATTERN.match(output.strip())
    if match is None:
        return None
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def require_opencode_compatibility(runner: CommandRunner) -> None:
    result = runner.run(("opencode", "--version"))
    detected = _safe_diagnostic((result.stdout or result.stderr).strip())
    version = parse_opencode_version(result.stdout) if result.returncode == 0 else None
    if version is None or version < OPENCODE_MINIMUM_VERSION:
        raise OpenCodeCompatibilityError(
            "OpenCode >= 2.1.0 is required; detected: "
            + (detected or "no version output")
        )


@dataclass(frozen=True)
class HarnessDetection:
    available: tuple[str, ...]
    compatible: tuple[str, ...]
    diagnostics: tuple[str, ...]


def detect_compatible_harnesses(
    runner: CommandRunner, *, home: Path | None = None
) -> HarnessDetection:
    available = detect_available_harnesses(home=home)
    compatible = list(available)
    diagnostics: list[str] = []
    if "OpenCode" in available:
        try:
            require_opencode_compatibility(runner)
        except (OpenCodeCompatibilityError, OSError) as exc:
            compatible.remove("OpenCode")
            diagnostics.append(
                _safe_diagnostic(str(exc)) or "OpenCode compatibility check failed"
            )
    return HarnessDetection(available, tuple(compatible), tuple(diagnostics))


def require_compatible_harnesses(
    runner: CommandRunner, *, home: Path | None = None
) -> HarnessDetection:
    """Detect harnesses and fail with supported-install guidance when none qualify."""
    from .contracts import RealInstallError

    detection = detect_compatible_harnesses(runner, home=home)
    if not detection.compatible:
        detail = "; ".join(detection.diagnostics)
        raise RealInstallError(
            "No compatible harness detected. Supported: OpenCode, Codex, Claude Code."
            + (f" {detail}" if detail else "")
        )
    return detection
