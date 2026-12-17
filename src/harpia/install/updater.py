"""Fail-safe updates of the managed Harpia virtual environment."""

from __future__ import annotations

import os
import shutil
import stat
import sys
import tempfile
import tomllib
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from harpia.adapters.harness.base import _safe_diagnostic
from harpia.config.paths import managed_installation_path

from .contracts import CommandResult, CommandRunner, InstallError, VenvBuilder
from .installer import LocalVenvBuilder, SubprocessRunner

_NEUTRAL_CWD = Path(tempfile.gettempdir())
_IMPORT_PATH_OVERRIDES = ("PYTHONHOME", "PYTHONPATH", "PYTHONSTARTUP")


class UpdateError(InstallError):
    """Raised when a Harpia update cannot be completed safely."""


@dataclass(frozen=True)
class UpdateResult:
    """The stable paths affected by a successful update."""

    managed_root: Path
    virtual_environment: Path
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class _RecoveryOutcome:
    """The separate restoration and cleanup outcomes of one recovery attempt."""

    restore_errors: tuple[Exception, ...] = ()
    cleanup_warnings: tuple[Exception, ...] = ()
    restored: bool = False


def _clean_source_copy(repository: Path, destination: Path) -> None:
    """Copy only source-controlled inputs needed to build the package."""

    shutil.copytree(
        repository,
        destination,
        ignore=shutil.ignore_patterns("build", "dist", "*.egg-info", ".venv"),
    )


def _diagnostic(result: CommandResult) -> str:
    return _safe_diagnostic(result.stderr.strip() or result.stdout.strip())


def _remove_path(path: Path) -> None:
    """Remove a generated update path without following a symlink directory."""

    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def _absolute_path(path: Path) -> Path:
    return Path(os.path.abspath(os.path.expanduser(str(path))))


def _reject_symlinked_components(path: Path) -> Path:
    """Reject symlinked lexical components before any managed-root operation."""

    absolute = _absolute_path(path)
    current = Path(absolute.anchor)
    for component in absolute.parts[1:]:
        current /= component
        try:
            if current.is_symlink():
                raise UpdateError(
                    "The managed installation path contains a symlinked component: "
                    f"{current}"
                )
        except OSError as exc:
            raise UpdateError(
                f"The managed installation path cannot be inspected: {current}"
            ) from exc
    return absolute


def _verification_environment() -> dict[str, str]:
    """Return an environment that cannot inject checkout import paths."""

    environment = os.environ.copy()
    for name in _IMPORT_PATH_OVERRIDES:
        environment.pop(name, None)
    return environment


def _import_check(module: str) -> str:
    """Build an isolated import check with installed-package provenance checks."""

    return (
        "import importlib, importlib.metadata, pathlib, sys; "
        f"import {module}; "
        f"loaded = importlib.import_module({module!r}); "
        "package_path = pathlib.Path(loaded.__file__).resolve(); "
        "prefix = pathlib.Path(sys.prefix).resolve(); "
        "assert package_path.is_relative_to(prefix); "
        "distribution = importlib.metadata.distribution('harpia-framework'); "
        "installed_package = pathlib.Path("
        "distribution.locate_file('harpia')).resolve(); "
        "assert installed_package.is_relative_to(prefix)"
    )


class Updater:
    """Build, verify, promote, and recover a managed Harpia virtual environment."""

    def __init__(
        self,
        *,
        runner: CommandRunner,
        venv_builder: VenvBuilder,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        self._runner = runner
        self._venv_builder = venv_builder
        self._progress = progress or (lambda message: None)

    def _run(
        self,
        args: tuple[str, ...],
        *,
        cwd: Path,
        failure: str,
        env: dict[str, str] | None = None,
    ) -> None:
        result = self._runner.run(args, cwd=cwd, env=env)
        if result.returncode != 0:
            detail = _diagnostic(result)
            message = f"{failure}: {detail}" if detail else failure
            raise UpdateError(message)

    @staticmethod
    def _validate_source(repository: Path) -> Path:
        source = repository.expanduser().resolve()
        metadata_path = source / "pyproject.toml"
        try:
            metadata = tomllib.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
            metadata = {}
        project = metadata.get("project")
        canonical = (
            isinstance(project, dict)
            and project.get("name") == "harpia-framework"
        )
        markers = (
            source.is_dir()
            and (source / ".git").is_dir() or (source / ".git").is_file()
        )
        canonical = canonical and markers and (
            (source / "src" / "harpia").is_dir()
            and (source / "src" / "harpia" / "__init__.py").is_file()
            and (source / "libraries" / "agents" / "registry.yml").is_file()
            and (source / "libraries" / "skills" / "registry.yml").is_file()
        )
        if not canonical:
            raise UpdateError(
                "Update requires the current directory to be a valid Harpia source "
                "checkout; canonical Harpia source checkout metadata is required"
            )
        return source

    @staticmethod
    def _validate_no_overlap(source: Path, managed_root: Path) -> None:
        managed = managed_root.resolve()
        if (
            source == managed
            or source.is_relative_to(managed)
            or managed.is_relative_to(source)
        ):
            raise UpdateError(
                "The Harpia source checkout and managed installation overlaps"
            )

    @staticmethod
    def _validate_active_environment(managed_root: Path) -> tuple[Path, Path]:
        root = _reject_symlinked_components(managed_root)
        environment = root / ".venv"
        interpreter = environment / "bin" / "python"
        if (
            not root.is_dir()
            or environment.is_symlink()
            or not environment.is_dir()
            or interpreter.is_symlink()
            or not interpreter.is_file()
            or not stat.S_ISREG(interpreter.stat().st_mode)
            or not interpreter.stat().st_mode & 0o111
        ):
            raise UpdateError(
                "The active Harpia managed installation or active Harpia interpreter "
                "is invalid"
            )
        return root, environment

    def _validate_active_interpreter(self, interpreter: Path) -> None:
        self._run(
            (str(interpreter), "--version"),
            cwd=_NEUTRAL_CWD,
            env=_verification_environment(),
            failure="The active Harpia interpreter is not functional",
        )

    def _verify_environment(self, interpreter: Path, *, stage: str) -> None:
        environment = _verification_environment()
        self._run(
            (str(interpreter), "-I", "-m", "pip", "check"),
            cwd=_NEUTRAL_CWD,
            env=environment,
            failure=f"{stage} pip check failed",
        )
        for module, label in (
            ("harpia.adapters.cli.app", "CLI"),
            ("harpia.adapters.mcp.server", "MCP"),
        ):
            self._run(
                (str(interpreter), "-I", "-c", _import_check(module)),
                cwd=_NEUTRAL_CWD,
                env=environment,
                failure=f"{stage} {label} import verification failed",
            )

    def _restore_previous(
        self,
        *,
        active: Path,
        backup: Path,
        old_root_moved: bool,
    ) -> _RecoveryOutcome:
        # Reconcile the filesystem as well as the in-memory flag. An interruption
        # can arrive after active.rename(backup) has completed but before the
        # assignment recording that move, leaving the stable path absent.
        promotion_observed = old_root_moved or backup.exists() or backup.is_symlink()
        if not promotion_observed:
            return _RecoveryOutcome()

        # Validate the backup before moving the promoted environment aside. This
        # keeps the stable path populated when recovery prerequisites disappeared.
        if backup.is_symlink() or not backup.is_dir():
            return _RecoveryOutcome(
                restore_errors=(
                    OSError(f"previous environment backup is unavailable: {backup}"),
                )
            )

        failed = active.parent / f".{active.name}.failed-{uuid.uuid4().hex}"
        try:
            if active.exists() or active.is_symlink():
                active.rename(failed)
            backup.rename(active)
        except Exception as exc:
            return _RecoveryOutcome(restore_errors=(exc,))

        try:
            if failed.exists() or failed.is_symlink():
                _remove_path(failed)
        except Exception as exc:
            return _RecoveryOutcome(
                cleanup_warnings=(exc,),
                restored=True,
            )
        return _RecoveryOutcome(restored=True)

    def update(self, repository_root: Path, managed_root: Path) -> UpdateResult:
        """Update only ``managed_root/.venv`` from the supplied current checkout."""

        source = self._validate_source(repository_root)
        managed_path = _reject_symlinked_components(managed_root)
        self._validate_no_overlap(source, managed_path)
        root, active = self._validate_active_environment(managed_path)
        self._validate_active_interpreter(active / "bin" / "python")
        candidate = root / f".venv.update-{uuid.uuid4().hex}"
        backup = root / f".venv.backup-{uuid.uuid4().hex}"
        old_root_moved = False
        warnings: list[str] = []

        try:
            self._progress("Creating candidate virtual environment")
            self._venv_builder.create(candidate)
            candidate_interpreter = candidate / "bin" / "python"
            if (
                candidate_interpreter.is_symlink()
                or not candidate_interpreter.is_file()
                or not candidate_interpreter.stat().st_mode & 0o111
            ):
                raise UpdateError(
                    "Candidate virtual environment has no executable interpreter: "
                    f"{candidate_interpreter}"
                )

            self._progress("Building Harpia wheel from a clean source copy")
            with tempfile.TemporaryDirectory(
                prefix="harpia-update-build-"
            ) as temporary:
                temporary_root = Path(temporary)
                source_copy = temporary_root / "source"
                wheel_directory = temporary_root / "wheel"
                wheel_directory.mkdir()
                _clean_source_copy(source, source_copy)
                package_environment = _verification_environment()
                self._run(
                    (
                        str(candidate_interpreter),
                        "-I",
                        "-m",
                        "pip",
                        "wheel",
                        "--no-deps",
                        "--no-cache-dir",
                        "--wheel-dir",
                        str(wheel_directory),
                        str(source_copy),
                    ),
                    cwd=_NEUTRAL_CWD,
                    env=package_environment,
                    failure="Harpia update wheel build failed",
                )
                wheels = tuple(wheel_directory.glob("*.whl"))
                if len(wheels) != 1:
                    raise UpdateError(
                        "Harpia update wheel build did not produce exactly one wheel"
                    )
                self._progress("Installing Harpia and its declared dependencies")
                self._run(
                    (
                        str(candidate_interpreter),
                        "-I",
                        "-m",
                        "pip",
                        "install",
                        "--no-cache-dir",
                        str(wheels[0]),
                    ),
                    cwd=_NEUTRAL_CWD,
                    env=package_environment,
                    failure="Harpia update package installation failed",
                )

            self._progress("Verifying candidate dependencies and imports")
            self._verify_environment(candidate_interpreter, stage="Candidate")

            self._progress("Promoting the verified candidate virtual environment")
            active.rename(backup)
            old_root_moved = True
            candidate.rename(active)

            self._progress("Running final verification after promotion")
            self._verify_environment(active / "bin" / "python", stage="Final")
        except BaseException as exc:
            recovery = self._restore_previous(
                active=active, backup=backup, old_root_moved=old_root_moved
            )
            if isinstance(recovery, _RecoveryOutcome):
                restore_errors = list(recovery.restore_errors)
                cleanup_errors = list(recovery.cleanup_warnings)
                restored = recovery.restored
            else:
                # Preserve compatibility with injected test doubles from the
                # original updater contract.
                restore_errors = list(recovery)
                cleanup_errors = []
                restored = old_root_moved and not restore_errors
            try:
                if candidate.exists() or candidate.is_symlink():
                    _remove_path(candidate)
            except Exception as cleanup_error:
                cleanup_errors.append(cleanup_error)
            if restore_errors:
                detail = "; ".join(str(error) for error in restore_errors)
                message = f"{exc}; recovery failed: {detail}"
                if cleanup_errors:
                    cleanup_detail = "; ".join(
                        str(error) for error in cleanup_errors
                    )
                    message += f"; cleanup warning: {cleanup_detail}"
                raise UpdateError(message) from exc
            if cleanup_errors:
                detail = "; ".join(str(error) for error in cleanup_errors)
                if restored:
                    raise UpdateError(
                        f"{exc}; previous environment restored; cleanup warning: "
                        f"{detail}"
                    ) from exc
                raise UpdateError(f"{exc}; cleanup warning: {detail}") from exc
            if restored:
                if not isinstance(exc, Exception):
                    raise
                raise UpdateError(f"{exc}; previous environment restored") from exc
            if isinstance(exc, UpdateError):
                raise
            if isinstance(exc, Exception):
                raise UpdateError(f"Harpia update failed: {exc}") from exc
            raise

        try:
            if backup.exists() or backup.is_symlink():
                _remove_path(backup)
        except Exception as cleanup_error:
            warnings.append(
                "Previous virtual environment backup retained: "
                f"{cleanup_error}"
            )
        return UpdateResult(
            managed_root=root, virtual_environment=active, warnings=tuple(warnings)
        )


def build_production_updater() -> Updater:
    """Build the updater used by the installed CLI."""

    return Updater(runner=SubprocessRunner(), venv_builder=LocalVenvBuilder())


def main(
    repository_root: Path | None = None,
    managed_root: Path | None = None,
) -> int:
    """Run the CLI update operation and present its bounded result."""

    source = repository_root or Path.cwd()
    root = managed_root or managed_installation_path()
    try:
        result = build_production_updater().update(
            repository_root=source, managed_root=root
        )
    except (UpdateError, OSError) as exc:
        print(f"Harpia update failed: {exc}", file=sys.stderr)
        return 1
    print(
        "Harpia updated its managed virtual environment at "
        f"{result.virtual_environment}"
    )
    for warning in result.warnings:
        print(f"Warning: {warning}")
    print("Next step: run harpia dev setup in this checkout.")
    return 0


__all__ = [
    "UpdateError",
    "UpdateResult",
    "Updater",
    "build_production_updater",
    "main",
]
