"""Managed-interpreter entrypoint and finalization protocol coordinator."""

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from harpia.adapters.harness import RegistrationResult
from harpia.adapters.harness.base import _safe_diagnostic
from harpia.config.global_config import load_global_config, save_global_config
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths

from .continuation_state import ContinuationState
from .finalization import finalize_local_installation
from .registration import register_installation
from .terminal_progress import safe_print


def _required_artifacts(root: Path, *, staging: bool = False) -> tuple[Path, ...]:
    paths = LinuxPaths()
    artifacts = [paths.interpreter(paths.environment(root)), paths.config(root)]
    if not staging:
        artifacts.extend(
            (paths.launcher(root, "harpia"), paths.launcher(root, "harpia-mcp"))
        )
    return tuple(artifacts)


def verify_managed_runtime(
    root: Path,
    *,
    runner: Callable[..., Any] = subprocess.run,
) -> str:
    """Prove the promoted interpreter and exact managed MCP launcher work."""
    interpreter = Path(sys.executable).resolve()
    launcher = LinuxPaths().launcher(root, "harpia-mcp").resolve()
    try:
        import harpia

        package_path = Path(harpia.__file__).resolve()
    except (AttributeError, ImportError, OSError) as exc:
        detail = _safe_diagnostic(str(exc))
        message = (
            f"Managed runtime smoke failed: interpreter={interpreter} "
            f"launcher={launcher} package=<unresolved> import_error={detail}"
        )
        logging.getLogger("harpia").error(message)
        safe_print(f"Harpia: {message}", file=sys.stderr)
        raise RuntimeError(message) from exc

    if not launcher.is_file():
        message = (
            f"Managed runtime smoke failed: interpreter={interpreter} "
            f"launcher={launcher} package={package_path} "
            "returncode=<not-run> stderr=launcher missing"
        )
        logging.getLogger("harpia").error(message)
        safe_print(f"Harpia: {message}", file=sys.stderr)
        raise RuntimeError(message)

    try:
        completed = runner(
            [str(launcher)],
            cwd=root,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
            timeout=5.0,
        )
        returncode = getattr(completed, "returncode", 1)
        raw_stderr = getattr(completed, "stderr", "") or ""
        stderr = (
            raw_stderr.decode(errors="replace")
            if isinstance(raw_stderr, bytes)
            else str(raw_stderr)
        )
        safe_stderr = _safe_diagnostic(stderr) or "<empty>"
    except subprocess.TimeoutExpired as exc:
        returncode = "timeout"
        raw_stderr = getattr(exc, "stderr", "") or ""
        stderr = (
            raw_stderr.decode(errors="replace")
            if isinstance(raw_stderr, bytes)
            else str(raw_stderr)
        )
        safe_stderr = _safe_diagnostic(stderr) or "<timeout>"
    except OSError as exc:
        returncode = "unavailable"
        safe_stderr = _safe_diagnostic(str(exc)) or "<unavailable>"

    message = (
        f"Managed runtime smoke: interpreter={interpreter} launcher={launcher} "
        f"package={package_path} returncode={returncode} stderr={safe_stderr}"
    )
    logger = logging.getLogger("harpia")
    if returncode != 0:
        logger.error(message)
        safe_print(f"Harpia: {message}", file=sys.stderr)
        raise RuntimeError(message)
    logger.info(message)
    safe_print(f"Harpia: {message}", file=sys.stderr)
    return message


def finalize_installation(
    state: ContinuationState,
    *,
    register: bool = True,
    staging: bool = False,
    previous_root: Path | None = None,
    runtime_check: bool = False,
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    """Finalize local installation state, then coordinate external registration."""

    command_content, mcp_content = finalize_local_installation(state, staging=staging)
    if not register:
        return (), ()
    warnings, registrations = register_installation(
        LinuxPaths().launcher(state.managed_root, "harpia-mcp"),
        command_content,
        mcp_content,
        previous_root=previous_root,
        harnesses=state.compatible_harnesses,
    )
    successful = [
        item.harness
        for item in registrations
        if item.status == "completed" and item.owned
    ]
    if not successful:
        raise RuntimeError("No harness registration succeeded")
    path = LinuxPaths().config(state.managed_root)
    expected = path.read_bytes()
    document = load_global_config(path).model_dump(mode="json")
    document["harness"]["registered"] = successful
    save_global_config(document, path, expected_bytes=expected)
    return warnings, registrations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harpia.install.continuation")
    parser.add_argument("--state", required=True)
    parser.add_argument("--staging", action="store_true")
    parser.add_argument("--previous-root", type=Path)
    args = parser.parse_args(argv)
    try:
        raw = json.loads(args.state)
        state = ContinuationState.from_mapping(raw)
        from harpia.logging import configure_logging

        logger = configure_logging(managed_root=state.managed_root)
        logger.info("Starting managed installation continuation")
        warnings, registrations = finalize_installation(
            state,
            register=not args.staging,
            staging=args.staging,
            previous_root=args.previous_root,
            runtime_check=False,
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

        logging.getLogger("harpia").error(
            "Managed installation continuation failed (cause: %s)", type(exc).__name__
        )
        safe_print(f"Harpia managed continuation failed: {exc}", file=sys.stderr)
        return 1
    logging.getLogger("harpia").info("Managed installation continuation completed")
    safe_print(
        json.dumps(
            {
                "status": "completed",
                "warnings": list(warnings),
                "registrations": [
                    _registration_mapping(item) for item in registrations
                ],
            }
        )
    )
    return 0


def _registration_mapping(result: RegistrationResult) -> dict[str, object]:
    return {
        "harness": result.harness,
        "scope": result.scope,
        "name": result.name,
        "status": result.status,
        "definition": result.definition,
        "target": str(result.target) if result.target is not None else None,
        "message": result.message,
        "owned": result.owned,
    }


if __name__ == "__main__":
    raise SystemExit(main())
