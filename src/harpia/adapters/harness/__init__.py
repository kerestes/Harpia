"""Global MCP registration adapters for supported harnesses."""

from pathlib import Path

from .base import FileHarnessAdapter
from .claude_code import ClaudeCodeAdapter
from .codex import CodexAdapter
from .opencode import OpenCodeAdapter
from .registration import (
    McpServerDefinition,
    RegistrationOwnership,
    RegistrationResult,
    registration_digest,
)

__all__ = [
    "ClaudeCodeAdapter",
    "CodexAdapter",
    "McpServerDefinition",
    "OpenCodeAdapter",
    "RegistrationOwnership",
    "RegistrationResult",
    "registration_digest",
    "supported_adapters",
]


def supported_adapters(home: Path | None = None) -> dict[str, FileHarnessAdapter]:
    """Return the approved global adapters in deterministic registration order."""

    return {
        "OpenCode": OpenCodeAdapter(home=home),
        "Codex": CodexAdapter(home=home),
        "Claude Code": ClaudeCodeAdapter(home=home),
    }
