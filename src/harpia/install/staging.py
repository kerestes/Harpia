"""Disposable managed-root staging, promotion, and recovery lifecycle."""

from __future__ import annotations

import json
import logging
import os
import shutil
import stat
import tempfile
import uuid
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast

from harpia.adapters.harness import RegistrationResult
from harpia.adapters.harness.base import _safe_diagnostic
from harpia.adapters.harness.registration import (
    RegistrationStatus,
    json_compatible_definition,
)
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths

from .continuation_state import ContinuationState
from .contracts import CONFIG_FILENAME as CONFIG_FILENAME
from .contracts import (
    CommandResult,
    CommandRunner,
    RealInstallError,
    VenvBuilder,
)
from .terminal_progress import safe_print


def _continuation_artifacts(root: Path, *, staging: bool) -> tuple[Path, ...]:
    paths = LinuxPaths()
    artifacts = [paths.interpreter(paths.environment(root)), paths.config(root)]
    if not staging:
        artifacts.extend(
            (paths.launcher(root, "harpia"), paths.launcher(root, "harpia-mcp"))
        )
    return tuple(artifacts)


def _read_continuation(
    result: CommandResult,
    root: Path,
    *,
    staging: bool,
    compatible_harnesses: tuple[str, ...] | None = None,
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
    expected_command = str(LinuxPaths().launcher(root, "harpia-mcp"))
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
                and (
                    item["status"] != "completed"
                    or definition.get("protocol") == "2026-07-28"
                )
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
    if not staging:
        if compatible_harnesses is None or seen_harnesses != set(compatible_harnesses):
            raise RealInstallError(
                "Managed continuation returned incomplete harness outcomes"
            )
        if not any(item.status == "completed" and item.owned for item in registrations):
            raise RealInstallError("Managed continuation did not register any harness")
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
    """Report the legacy package checkpoint for test-facing compatibility."""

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
        safe_print(f"Harpia: package check {checkpoint}: package is here: {output}")
    else:
        detail = output or f"child exit code {result.returncode}"
        safe_print(f"Harpia: package check {checkpoint}: package is not here: {detail}")


@dataclass(frozen=True)
class PackageOriginCheck:
    """Result of resolving Harpia through the managed interpreter."""

    origin: Path | None
    purelib: Path | None

    @property
    def verified(self) -> bool:
        return (
            self.origin is not None
            and self.purelib is not None
            and self.origin.is_relative_to(self.purelib)
        )


def _check_managed_package_origin(
    runner: CommandRunner,
    interpreter: Path,
    *,
    cwd: Path,
) -> PackageOriginCheck:
    """Resolve the package without allowing checkout imports to satisfy it."""

    try:
        result = runner.run(
            (
                str(interpreter),
                "-c",
                (
                    "import importlib.util, json, pathlib, sysconfig; "
                    "spec=importlib.util.find_spec('harpia'); "
                    "purelib=pathlib.Path("
                    "sysconfig.get_paths()['purelib']).resolve(); "
                    "origin=(pathlib.Path(spec.origin).resolve() "
                    "if spec and spec.origin else None); "
                    "print(json.dumps({'origin': str(origin) if origin else None, "
                    "'purelib': str(purelib)}, sort_keys=True))"
                ),
            ),
            cwd=cwd,
            env=_managed_environment(),
        )
        if result.returncode != 0:
            return PackageOriginCheck(None, None)
        payload = json.loads(result.stdout.strip())
        if not isinstance(payload, dict) or set(payload) != {"origin", "purelib"}:
            return PackageOriginCheck(None, None)
        raw_origin = payload["origin"]
        raw_purelib = payload["purelib"]
        if (
            raw_origin is not None and not isinstance(raw_origin, str)
        ) or not isinstance(raw_purelib, str):
            return PackageOriginCheck(None, None)
        origin = Path(raw_origin).resolve() if raw_origin else None
        purelib = Path(raw_purelib).resolve()
        if not purelib.is_absolute() or (
            origin is not None and not origin.is_absolute()
        ):
            return PackageOriginCheck(None, None)
        return PackageOriginCheck(origin, purelib)
    except (OSError, RuntimeError, TypeError, ValueError):
        return PackageOriginCheck(None, None)


def _require_managed_package_origin(
    runner: CommandRunner,
    interpreter: Path,
    *,
    checkpoint: str,
    cwd: Path,
) -> None:
    check = _check_managed_package_origin(runner, interpreter, cwd=cwd)
    if not check.verified:
        raise RealInstallError("Managed Harpia package origin could not be verified")
    safe_print(f"Harpia: package check {checkpoint}: installed package origin verified")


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


@dataclass(frozen=True)
class PreparedStaging:
    """A validated disposable runtime awaiting lifecycle commit."""

    lifecycle: StagingLifecycle
    managed_root: Path
    repository: Path
    staging_root: Path
    old_present: bool

    def abort(self) -> None:
        """Remove only this incomplete staging root."""

        if self.staging_root.exists() and not self.staging_root.is_symlink():
            shutil.rmtree(self.staging_root)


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

    def prepare(self, *, root: Path, repository: Path) -> PreparedStaging:
        """Create and validate a disposable managed runtime.

        Preparation deliberately stops before continuation/finalization.  This
        gives provider onboarding a managed interpreter without making the
        staging root canonical or writing provider configuration.
        """

        staging_root = root.parent / f".{root.name}.staging-{uuid.uuid4().hex}"
        old_present = root.exists()
        try:
            staging_root.parent.mkdir(parents=True, exist_ok=True)
            staging_root.mkdir()
            from harpia.logging import configure_logging

            configure_logging(managed_root=staging_root)
            logging.getLogger("harpia").info("Installer staging root created")
            self._progress("Creating managed virtual environment")
            self._venv_builder.create(LinuxPaths().environment(staging_root))
            interpreter = LinuxPaths().interpreter(
                LinuxPaths().environment(staging_root)
            )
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
                _require_managed_package_origin(
                    self._runner,
                    interpreter,
                    checkpoint="1 after wheel installation",
                    cwd=wheel_directory,
                )
                self._progress("Checking the managed MCP import")
                _run_package_command(
                    self._runner,
                    (
                        str(interpreter),
                        "-c",
                        "import harpia.adapters.mcp.server",
                    ),
                    cwd=wheel_directory,
                    failure="Managed MCP import smoke test failed",
                )
            return PreparedStaging(
                lifecycle=self,
                managed_root=root,
                repository=repository,
                staging_root=staging_root,
                old_present=old_present,
            )
        except Exception:
            try:
                if staging_root.exists() and not staging_root.is_symlink():
                    shutil.rmtree(staging_root)
            except OSError:
                pass
            raise

    def commit(
        self,
        *,
        prepared: PreparedStaging,
        continuation: ContinuationState,
        restore_references: Callable[[], None],
        commit_secret: Callable[[], None] | None = None,
        restore_secret: Callable[[], None] | None = None,
    ) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
        root = prepared.managed_root
        stage = prepared.staging_root
        interpreter = LinuxPaths().interpreter(LinuxPaths().environment(stage))
        backup = root.parent / f".{root.name}.backup-{uuid.uuid4().hex}"
        old_present = prepared.old_present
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
                str(LinuxPaths().interpreter(LinuxPaths().environment(continuation_root))),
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
                tuple(args), cwd=continuation_root, env=_managed_environment()
            )
            continuation_warnings, continuation_registrations = _read_continuation(
                result,
                continuation_root,
                staging=staging,
                compatible_harnesses=None
                if staging
                else continuation.compatible_harnesses,
            )
            warnings.extend(continuation_warnings)
            registrations.extend(continuation_registrations)

        try:
            previous_config = LinuxPaths().config(root)
            try:
                descriptor = os.open(
                    previous_config, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                )
            except FileNotFoundError:
                descriptor = None
            except OSError as exc:
                raise RealInstallError("Unsafe existing global configuration") from exc
            if descriptor is not None:
                with os.fdopen(descriptor, "rb") as source:
                    source_stat = os.fstat(source.fileno())
                    if not stat.S_ISREG(source_stat.st_mode):
                        raise RealInstallError("Unsafe existing global configuration")
                    source_mode = stat.S_IMODE(source_stat.st_mode)
                    data = source.read()
                staged_path = LinuxPaths().config(stage)
                staged_fd = os.open(
                    staged_path,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    source_mode,
                )
                try:
                    os.fchmod(staged_fd, source_mode)
                    with os.fdopen(staged_fd, "wb") as staged:
                        staged_fd = -1
                        staged.write(data)
                finally:
                    if staged_fd != -1:
                        os.close(staged_fd)
            self._progress("Preparing under the managed interpreter")
            run_continuation(stage, staging=True)
            _require_managed_package_origin(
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
            _require_managed_package_origin(
                self._runner,
                LinuxPaths().interpreter(LinuxPaths().environment(root)),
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
            _require_managed_package_origin(
                self._runner,
                LinuxPaths().interpreter(LinuxPaths().environment(root)),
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
        except Exception as exc:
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
        """Retain the original all-in-one lifecycle for callers/tests."""

        prepared = self.prepare(root=root, repository=repository)
        try:
            return self.commit(
                prepared=prepared,
                continuation=continuation,
                restore_references=restore_references,
                commit_secret=commit_secret,
                restore_secret=restore_secret,
            )
        except Exception:
            # ``commit`` cleans a prepared root on its own failure paths.  This
            # guard covers failures raised before it owns the lifecycle.
            if (
                prepared.staging_root.exists()
                and not prepared.staging_root.is_symlink()
            ):
                shutil.rmtree(prepared.staging_root)
            raise
