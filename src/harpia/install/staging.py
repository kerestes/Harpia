"""Disposable managed-root staging, promotion, and recovery lifecycle."""

from __future__ import annotations

import json
import logging
import os
import shutil
import tempfile
import uuid
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import cast

from harpia.adapters.harness import RegistrationResult
from harpia.adapters.harness.base import _safe_diagnostic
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
    result: CommandResult,
    root: Path,
    *,
    staging: bool,
    selected_harness: str | None = None,
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        safe_detail = _safe_diagnostic(detail)
        raise RealInstallError(
            f"Managed installation continuation failed: {safe_detail}"
            if safe_detail
            else "Managed installation continuation failed"
        )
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
        expected_definition = expected_definitions[harness]
        if harness == "OpenCode":
            valid_opencode = (
                isinstance(definition, dict)
                and definition.get("type") == "local"
                and definition.get("command") == [expected_command]
                and set(definition).issubset({"type", "command", "protocol"})
                and definition.get("protocol") == "2026-07-28"
            )
            if not valid_opencode:
                raise RealInstallError(
                    "Managed installation continuation returned "
                    "incoherent registrations"
                )
        elif definition != expected_definition:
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
    if not staging and selected_harness is not None:
        selected = [
            item
            for item in registrations
            if item.harness == selected_harness and item.name == "harpia"
        ]
        if (
            len(selected) != 1
            or selected[0].status != "completed"
            or not selected[0].owned
        ):
            raise RealInstallError(
                "Managed installation continuation did not provide a completed, "
                "owned registration for the selected harness"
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
    """Return bounded protocol text without terminal controls or credentials."""

    return _safe_diagnostic(value)


def _clean_source_copy(repository: Path, destination: Path) -> None:
    """Copy source while excluding generated artifacts from the checkout."""

    ignored = shutil.ignore_patterns("build", "dist", "*.egg-info", ".venv")
    shutil.copytree(repository, destination, ignore=ignored)


def _run_package_command(
    runner: CommandRunner, args: tuple[str, ...], *, cwd: Path, failure: str
) -> None:
    result = runner.run(args, cwd=cwd, env=_managed_environment())
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        safe_detail = _safe_diagnostic(detail)
        raise RealInstallError(f"{failure}: {safe_detail}" if safe_detail else failure)


def _print_managed_package_check(
    runner: CommandRunner,
    interpreter: Path,
    *,
    checkpoint: str,
    cwd: Path,
) -> None:
    """Print a temporary package-presence checkpoint for direct debugging."""

    result = runner.run(
        (
            str(interpreter),
            "-c",
            (
                "import importlib.util, pathlib, sysconfig; "
                "spec=importlib.util.find_spec('harpia'); "
                "purelib=pathlib.Path(sysconfig.get_paths()['purelib']).resolve(); "
                "origin=(pathlib.Path(spec.origin).resolve() if spec and spec.origin "
                "else None); "
                "inside=bool(origin and origin.is_relative_to(purelib)); "
                "print(('PACKAGE_PRESENT_IN_VENV:' + str(origin)) if inside else "
                "(('PACKAGE_PRESENT_OUTSIDE_VENV:' + str(origin) + "
                "' expected=' + str(purelib)) if origin else 'PACKAGE_NOT_PRESENT'))"
            ),
        ),
        cwd=cwd,
        env=_managed_environment(),
    )
    output = _safe_diagnostic(
        (result.stdout or result.stderr).strip().replace("\n", " ")
    )
    if result.returncode == 0 and "PACKAGE_PRESENT_IN_VENV:" in output:
        print(f"Harpia: package check {checkpoint}: package is here: {output}")
    else:
        detail = output or f"child exit code {result.returncode}"
        print(f"Harpia: package check {checkpoint}: package is not here: {detail}")


def _managed_environment() -> dict[str, str]:
    """Run managed-interpreter commands without checkout import overrides."""

    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment.pop("PYTHONHOME", None)
    environment["PYTHONNOUSERSITE"] = "1"
    return environment



def _verify_selected_harness(harness: str) -> None:
    """Compatibility placeholder; installer health verification is retired."""
    del harness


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
        commit_secret: Callable[[], None] | None = None,
        restore_secret: Callable[[], None] | None = None,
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
            result = self._runner.run(
                tuple(args), cwd=repository, env=_managed_environment()
            )
            continuation_warnings, continuation_registrations = _read_continuation(
                result,
                continuation_root,
                staging=staging,
                selected_harness=None if staging else continuation.harness,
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
            self._progress("Building Harpia wheel from a clean source copy")
            with tempfile.TemporaryDirectory(prefix="harpia-build-") as temporary:
                temporary_root = Path(temporary)
                source_copy = temporary_root / "source"
                wheel_directory = temporary_root / "wheel"
                wheel_directory.mkdir()
                _clean_source_copy(repository, source_copy)
                _run_package_command(
                    self._runner,
                    (
                        str(interpreter),
                        "-m",
                        "pip",
                        "wheel",
                        "--no-deps",
                        "--no-cache-dir",
                        "--wheel-dir",
                        str(wheel_directory),
                        str(source_copy),
                    ),
                    cwd=source_copy,
                    failure="Harpia wheel build failed",
                )
                wheels = tuple(wheel_directory.glob("*.whl"))
                if len(wheels) != 1:
                    raise RealInstallError(
                        "Harpia wheel build did not produce exactly one wheel"
                    )
                self._progress("Installing Harpia wheel")
                _run_package_command(
                    self._runner,
                    (
                        str(interpreter),
                        "-m",
                        "pip",
                        "install",
                        "--no-cache-dir",
                        str(wheels[0]),
                    ),
                    cwd=source_copy,
                    failure="Harpia wheel installation failed",
                )
                _print_managed_package_check(
                    self._runner,
                    interpreter,
                    checkpoint="1 after wheel installation",
                    cwd=source_copy,
                )
                self._progress("Checking the managed MCP import")
                _run_package_command(
                    self._runner,
                    (
                        str(interpreter),
                        "-c",
                        "import harpia.adapters.mcp.server",
                    ),
                    cwd=source_copy,
                    failure="Managed MCP import smoke test failed",
                )
            self._progress("Preparing under the managed interpreter")
            run_continuation(stage, staging=True)
            _print_managed_package_check(
                self._runner,
                interpreter,
                checkpoint="2 after staging continuation",
                cwd=stage,
            )

            if old_present:
                root.rename(backup)
                old_root_moved = True
            stage.rename(root)
            swapped = True
            _print_managed_package_check(
                self._runner,
                root / ".venv" / "bin" / "python",
                checkpoint="3 after promotion",
                cwd=root,
            )
            from harpia.logging import configure_logging

            configure_logging(managed_root=root)
            logging.getLogger("harpia").info("Installer staging root promoted")
            self._progress("Finalizing under the managed interpreter")
            run_continuation(
                root, staging=False, previous_root=root if old_present else None
            )
            _print_managed_package_check(
                self._runner,
                root / ".venv" / "bin" / "python",
                checkpoint="4 after final continuation",
                cwd=root,
            )
            if commit_secret is not None:
                self._progress("Persisting the validated Jev credential")
                try:
                    commit_secret()
                except Exception as exc:
                    raise RealInstallError(
                        "Durable Jev credential persistence failed"
                    ) from exc
        except (InstallError, OSError) as exc:
            rollback_errors: list[Exception] = []
            # Every restoration class is attempted independently.  A harness
            # verification error must not strand launchers or the old root.
            if swapped:
                try:
                    restore_references()
                except Exception as restore_exc:
                    rollback_errors.append(restore_exc)
            if commit_secret is not None and restore_secret is not None:
                try:
                    restore_secret()
                except Exception as restore_exc:
                    rollback_errors.append(restore_exc)
            try:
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
            except Exception as restore_exc:
                rollback_errors.append(restore_exc)
            try:
                if stage.exists() and not stage.is_symlink():
                    shutil.rmtree(stage)
            except Exception as cleanup_exc:
                rollback_errors.append(cleanup_exc)
            if rollback_errors:
                detail = "; ".join(str(item) for item in rollback_errors)
                raise RealInstallError(
                    f"{exc}; safe lifecycle rollback failed: {detail}; "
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
