"""Disposable managed-root staging, promotion, and recovery lifecycle."""

from __future__ import annotations

import json
import logging
import shutil
import unicodedata
import uuid
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import cast

from harpia.adapters.harness import RegistrationResult
from harpia.adapters.harness.registration import (
    RegistrationStatus,
    json_compatible_definition,
)

from .continuation_state import ContinuationState
from .contracts import (
    CONFIG_FILENAME,
    CommandResult,
    CommandRunner,
    InstallError,
    RealInstallError,
    VenvBuilder,
)


def _continuation_artifacts(root: Path, *, staging: bool) -> tuple[Path, ...]:
    artifacts = [root / ".venv" / "bin" / "python", root / CONFIG_FILENAME]
    if not staging:
        artifacts.extend((root / "bin" / "harpia", root / "bin" / "harpia-mcp"))
    return tuple(artifacts)


def _read_continuation(
    result: CommandResult, root: Path, *, staging: bool
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise RealInstallError(f"Managed installation continuation failed: {detail}")
    try:
        payload = json.loads(result.stdout.strip())
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RealInstallError(
            "Managed installation continuation returned malformed protocol output"
        ) from exc
    if not isinstance(payload, dict) or payload.get("status") != "completed":
        raise RealInstallError(
            "Managed installation continuation did not report status: completed"
        )
    warnings = payload.get("warnings", [])
    if not isinstance(warnings, list) or any(
        not isinstance(item, str) for item in warnings
    ):
        raise RealInstallError(
            "Managed installation continuation returned invalid warnings"
        )
    raw_registrations = payload.get("registrations")
    if not isinstance(raw_registrations, list):
        raise RealInstallError(
            "Managed installation continuation returned invalid registrations"
        )
    registrations: list[RegistrationResult] = []
    seen_harnesses: set[str] = set()
    allowed_statuses = {"completed", "skipped", "conflicting", "preserved", "failed"}
    expected_command = str(root / "bin" / "harpia-mcp")
    expected_definitions = {
        "OpenCode": {
            "type": "local",
            "command": [expected_command],
            "protocol": "2026-07-28",
        },
        "Codex": {"command": expected_command, "args": []},
        "Claude Code": {"type": "stdio", "command": expected_command, "args": []},
    }
    expected_targets = {
        "OpenCode": {"opencode.json", "opencode.jsonc"},
        "Codex": {"config.toml"},
        "Claude Code": {".claude.json"},
    }
    for item in raw_registrations:
        if not isinstance(item, dict) or set(item) != {
            "harness",
            "scope",
            "name",
            "status",
            "definition",
            "target",
            "message",
            "owned",
        }:
            raise RealInstallError(
                "Managed installation continuation returned invalid registrations"
            )
        if (
            not isinstance(item["harness"], str)
            or not isinstance(item["scope"], str)
            or not isinstance(item["name"], str)
            or not isinstance(item["status"], str)
            or item["status"] not in allowed_statuses
            or not isinstance(item["message"], str)
            or not isinstance(item["owned"], bool)
            or (item["target"] is not None and not isinstance(item["target"], str))
        ):
            raise RealInstallError(
                "Managed installation continuation returned invalid registrations"
            )
        harness = item["harness"]
        target_text = item["target"]
        if (
            harness not in expected_definitions
            or item["scope"] != "user"
            or item["name"] != "harpia"
            or harness in seen_harnesses
            or item["status"] == "failed"
            or (item["status"] == "completed" and not item["owned"])
            or not isinstance(target_text, str)
            or not Path(target_text).is_absolute()
            or Path(target_text).name not in expected_targets[harness]
        ):
            raise RealInstallError(
                "Managed installation continuation returned incoherent registrations"
            )
        try:
            definition = json_compatible_definition(item["definition"])
        except ValueError as exc:
            raise RealInstallError(
                "Managed installation continuation returned invalid registrations"
            ) from exc
        if definition != expected_definitions[harness]:
            raise RealInstallError(
                "Managed installation continuation returned incoherent registrations"
            )
        seen_harnesses.add(harness)
        registrations.append(
            RegistrationResult(
                harness=item["harness"],
                scope=item["scope"],
                name=item["name"],
                status=cast(RegistrationStatus, item["status"]),
                definition=definition,
                target=Path(item["target"]) if item["target"] is not None else None,
                message=_terminal_safe_text(item["message"]),
                owned=item["owned"],
            )
        )
    missing = tuple(
        str(path)
        for path in _continuation_artifacts(root, staging=staging)
        if not path.is_file()
    )
    if missing:
        raise RealInstallError(
            "Managed installation continuation did not create required artifacts: "
            + ", ".join(missing)
        )
    return tuple(_terminal_safe_text(item) for item in warnings), tuple(registrations)


def _terminal_safe_text(value: str) -> str:
    """Prevent protocol text from injecting terminal control characters."""

    return "".join(
        " " if unicodedata.category(char).startswith("C") else char for char in value
    )


class StagingLifecycle:
    """Build and commit a disposable managed root, recovering failures safely."""

    def __init__(
        self,
        *,
        runner: CommandRunner,
        venv_builder: VenvBuilder,
        progress: Callable[[str], None],
    ) -> None:
        self._runner = runner
        self._venv_builder = venv_builder
        self._progress = progress

    def install(
        self,
        *,
        root: Path,
        repository: Path,
        continuation: ContinuationState,
        restore_references: Callable[[], None],
    ) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
        stage = root.parent / f".{root.name}.staging-{uuid.uuid4().hex}"
        backup = root.parent / f".{root.name}.backup-{uuid.uuid4().hex}"
        old_present = root.exists()
        warnings: list[str] = []
        registrations: list[RegistrationResult] = []
        old_root_moved = False
        swapped = False

        def run_continuation(
            continuation_root: Path,
            *,
            staging: bool,
            previous_root: Path | None = None,
        ) -> None:
            state = replace(continuation, managed_root=continuation_root)
            args = [
                str(continuation_root / ".venv" / "bin" / "python"),
                "-m",
                "harpia.install.continuation",
                "--state",
                state.as_json(),
            ]
            if staging:
                args.append("--staging")
            elif previous_root is not None:
                args.extend(("--previous-root", str(previous_root)))
            result = self._runner.run(tuple(args), cwd=repository)
            continuation_warnings, continuation_registrations = _read_continuation(
                result, continuation_root, staging=staging
            )
            warnings.extend(continuation_warnings)
            registrations.extend(continuation_registrations)

        try:
            stage.mkdir()
            from harpia.logging import configure_logging

            configure_logging(managed_root=stage)
            logging.getLogger("harpia").info("Installer staging root created")
            self._progress("Creating managed virtual environment")
            self._venv_builder.create(stage / ".venv")
            interpreter = stage / ".venv" / "bin" / "python"
            if not interpreter.is_file():
                raise RealInstallError(
                    f"Managed venv has no interpreter: {interpreter}"
                )
            self._progress("Installing Harpia package")
            install_result = self._runner.run(
                (str(interpreter), "-m", "pip", "install", "."), cwd=repository
            )
            if install_result.returncode != 0:
                detail = install_result.stderr.strip() or install_result.stdout.strip()
                raise RealInstallError(f"Harpia package installation failed: {detail}")
            self._progress("Preparing under the managed interpreter")
            run_continuation(stage, staging=True)

            if old_present:
                root.rename(backup)
                old_root_moved = True
            stage.rename(root)
            swapped = True
            from harpia.logging import configure_logging

            configure_logging(managed_root=root)
            logging.getLogger("harpia").info("Installer staging root promoted")
            self._progress("Finalizing under the managed interpreter")
            run_continuation(
                root, staging=False, previous_root=root if old_present else None
            )
        except (InstallError, OSError) as exc:
            rollback_error: Exception | None = None
            try:
                # Restore references while both roots still exist; only then
                # displace/remove the replacement and recover the old root.
                if swapped:
                    restore_references()
                if old_root_moved:
                    if not backup.exists() or backup.is_symlink():
                        raise OSError(
                            f"old managed root backup is unavailable: {backup}"
                        )
                    displaced = root.parent / f".{root.name}.failed-{uuid.uuid4().hex}"
                    if root.exists():
                        root.rename(displaced)
                    try:
                        backup.rename(root)
                    except OSError:
                        if displaced.exists() and not root.exists():
                            displaced.rename(root)
                        raise
                    if displaced.exists():
                        shutil.rmtree(displaced)
                elif swapped and root.exists() and not root.is_symlink():
                    shutil.rmtree(root)
                if stage.exists() and not stage.is_symlink():
                    shutil.rmtree(stage)
            except (OSError, RealInstallError) as restore_exc:
                rollback_error = restore_exc
            if rollback_error is not None:
                raise RealInstallError(
                    f"{exc}; safe lifecycle rollback failed: {rollback_error}; "
                    f"retaining managed root {root}"
                ) from exc
            raise

        # Backup removal is post-commit housekeeping and must not undo success.
        if backup.exists():
            try:
                shutil.rmtree(backup)
            except OSError as cleanup_error:
                warnings.append(
                    "Retained previous managed-root backup after cleanup failure: "
                    f"{backup}: {cleanup_error}"
                )
        return tuple(warnings), tuple(registrations)
