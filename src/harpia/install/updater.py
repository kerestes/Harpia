"""Fail-safe updates of the managed Harpia virtual environment."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import stat
import sys
import tarfile
import tempfile
import threading
import tomllib
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from urllib.parse import urljoin, urlsplit

import httpx

from harpia.adapters.harness.base import _safe_diagnostic
from harpia.config.paths import managed_installation_path
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths
from harpia.config.project_origin import resolve_local_instance
from harpia.git_worktree import GitWorktreeCommandError, git_output

from .contracts import CommandResult, CommandRunner, InstallError, VenvBuilder
from .installer import LocalVenvBuilder, SubprocessRunner
from .terminal_progress import TerminalProgress, safe_print

_NEUTRAL_CWD = Path(tempfile.gettempdir())
_IMPORT_PATH_OVERRIDES = ("PYTHONHOME", "PYTHONPATH", "PYTHONSTARTUP")
_STABLE_TAG = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")
_RELEASE_API_URL = "https://api.github.com/repos/kerestes/Harpia/releases/latest"


@dataclass(frozen=True)
class StableRelease:
    tag: str
    artifact: Path


_MAX_ARTIFACT = 3_567_815
_MAX_EXTRACTED = 13_546_703
_MAX_REDIRECTS = 5


@contextmanager
def _quiet_http_logs() -> Iterator[None]:
    """Keep HTTP library request diagnostics from exposing signed asset URLs."""
    thread_id = threading.get_ident()

    class OtherThreads(logging.Filter):
        def filter(self, record: logging.LogRecord) -> bool:
            return record.thread != thread_id

    guard = OtherThreads()
    loggers = [
        logging.getLogger(name)
        for name in (
            "httpx",
            "httpcore.connection",
            "httpcore.connection_pool",
            "httpcore.http11",
            "httpcore.http2",
            "httpcore.proxy",
            "httpcore.http_proxy",
            "httpcore.socks_proxy",
        )
    ]
    for logger in loggers:
        logger.addFilter(guard)
    try:
        yield
    finally:
        for logger in loggers:
            logger.removeFilter(guard)


def _validate_asset_url(url: str, expected_path: str | None = None) -> None:
    try:
        parsed = urlsplit(url)
        valid = (
            parsed.scheme == "https"
            and parsed.hostname
            in {"github.com", "release-assets.githubusercontent.com"}
            and parsed.username is None
            and parsed.password is None
            and parsed.port is None
            and not parsed.fragment
            and parsed.netloc
            in {
                "github.com",
                "release-assets.githubusercontent.com",
            }
        )
        if expected_path is not None:
            valid = (
                valid
                and parsed.netloc == "github.com"
                and parsed.path == expected_path
                and "?" not in url
                and "#" not in url
            )
        if not valid:
            raise UpdateError("Stable release asset URL is invalid")
    except UpdateError:
        raise
    except ValueError as exc:
        raise UpdateError("Stable release asset URL is invalid") from exc


def _download(
    client: httpx.Client, url: str, destination: Path, limit: int, *, asset: bool = True
) -> str:
    digest = hashlib.sha256()
    visited: set[str] = set()
    try:
        with destination.open("wb") as output:
            for _ in range(_MAX_REDIRECTS + 1):
                if url in visited:
                    raise UpdateError("Stable release redirect loop")
                visited.add(url)
                if asset:
                    _validate_asset_url(url)
                with (
                    _quiet_http_logs(),
                    client.stream(
                        "GET",
                        url,
                        follow_redirects=False,
                        headers={"Accept-Encoding": "identity"},
                    ) as response,
                ):
                    if response.status_code in {301, 302, 303, 307, 308}:
                        location = response.headers.get("location")
                        if not asset or not location:
                            raise UpdateError("Stable release redirect is invalid")
                        url = urljoin(url, location)
                        _validate_asset_url(url)
                        continue
                    if response.status_code != 200:
                        raise UpdateError("Stable release request failed")
                    if (
                        response.headers.get("content-encoding", "identity")
                        != "identity"
                    ):
                        raise UpdateError("Stable release encoding is invalid")
                    total = 0
                    for chunk in response.iter_bytes():
                        total += len(chunk)
                        if total > limit:
                            raise UpdateError(
                                "Stable release download exceeds size limit"
                            )
                        digest.update(chunk)
                        output.write(chunk)
                    return digest.hexdigest()
            raise UpdateError("Stable release redirect limit exceeded")
    except UpdateError:
        raise
    except (httpx.HTTPError, OSError, ValueError) as exc:
        raise UpdateError("Stable release request failed") from exc


def resolve_latest_stable_release(
    directory: Path, *, client: httpx.Client
) -> StableRelease:
    """Resolve and verify exactly one latest stable release and its two assets."""
    metadata_file = directory / "metadata.json"
    _download(client, _RELEASE_API_URL, metadata_file, 1_048_576, asset=False)
    try:
        metadata = json.loads(metadata_file.read_bytes())
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, TypeError) as exc:
        raise UpdateError("Latest stable release metadata is invalid") from exc
    if (
        not isinstance(metadata, dict)
        or metadata.get("draft") is not False
        or metadata.get("prerelease") is not False
        or not isinstance(metadata.get("tag_name"), str)
        or not _STABLE_TAG.fullmatch(metadata["tag_name"])
        or not isinstance(metadata.get("assets"), list)
    ):
        raise UpdateError("Latest stable release metadata is invalid")
    tag = metadata["tag_name"]
    expected_names = {f"harpia-framework-{tag}.tar.gz", "SHA256SUMS"}
    assets = metadata["assets"]
    if len(assets) != 2 or any(not isinstance(asset, dict) for asset in assets):
        raise UpdateError("Latest stable release assets are invalid")
    by_name: dict[str, str] = {}
    for asset in assets:
        name = asset.get("name")
        url = asset.get("browser_download_url")
        if (
            not isinstance(name, str)
            or name in by_name
            or not isinstance(url, str)
            or name not in expected_names
        ):
            raise UpdateError("Latest stable release assets are invalid")
        _validate_asset_url(url, f"/kerestes/Harpia/releases/download/{tag}/{name}")
        by_name[name] = url
    if set(by_name) != expected_names:
        raise UpdateError("Latest stable release assets are invalid")
    artifact_name = f"harpia-framework-{tag}.tar.gz"
    checksum_file = directory / "SHA256SUMS"
    _download(client, by_name["SHA256SUMS"], checksum_file, 4096)
    try:
        lines = [
            line
            for line in checksum_file.read_bytes().decode("ascii").splitlines()
            if line.strip()
        ]
    except (OSError, UnicodeDecodeError) as exc:
        raise UpdateError("Stable release checksum metadata is invalid") from exc
    match = (
        re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", lines[0])
        if len(lines) == 1
        else None
    )
    if match is None or match.group(2) != artifact_name:
        raise UpdateError("Stable release checksum metadata is invalid")
    artifact = directory / "release.tar.gz"
    digest = _download(client, by_name[artifact_name], artifact, _MAX_ARTIFACT)
    if digest.lower() != match.group(1).lower():
        raise UpdateError("Stable release checksum verification failed")
    return StableRelease(tag=tag, artifact=artifact)


class UpdateError(InstallError):
    """Raised when a Harpia update cannot be completed safely."""


@dataclass(frozen=True)
class UpdateResult:
    """The stable paths affected by a successful update."""

    managed_root: Path
    virtual_environment: Path
    warnings: tuple[str, ...] = ()
    release_tag: str | None = None


def _extract_release(archive_path: Path, destination: Path, tag: str) -> Path:
    """Validate all archive members before writing their contents."""
    root_name = f"harpia-framework-{tag}"
    try:
        with tarfile.open(archive_path, "r:gz") as archive:
            members = archive.getmembers()
            if not members:
                raise UpdateError("Stable release archive is empty")
            paths: dict[tuple[str, ...], bool] = {}
            total = 0
            for member in members:
                raw_parts = member.name.split("/")
                parts = tuple(part for part in raw_parts if part not in {"", "."})
                if (
                    member.name.startswith("/")
                    or ".." in raw_parts
                    or not parts
                    or parts[0] != root_name
                    or not (member.isdir() or member.isfile())
                    or parts in paths
                    or (len(parts) == 1 and not member.isdir())
                ):
                    raise UpdateError(
                        "Stable release archive contains an unsafe member"
                    )
                paths[parts] = member.isdir()
                if member.isfile():
                    total += member.size
                    if member.size < 0 or total > _MAX_EXTRACTED:
                        raise UpdateError("Stable release archive exceeds size limit")
            for parts in paths:
                if any(paths.get(parts[:n]) is False for n in range(1, len(parts))):
                    raise UpdateError(
                        "Stable release archive contains an unsafe member"
                    )
            copied = 0
            for member in members:
                parts = tuple(
                    part for part in member.name.split("/") if part not in {"", "."}
                )
                target = destination.joinpath(*parts)
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                source = archive.extractfile(member)
                if source is None:
                    raise UpdateError("Stable release archive could not be extracted")
                with source, target.open("xb") as output:
                    while chunk := source.read(65536):
                        copied += len(chunk)
                        if copied > _MAX_EXTRACTED:
                            raise UpdateError(
                                "Stable release archive exceeds size limit"
                            )
                        output.write(chunk)
                target.chmod(0o755 if member.mode & 0o111 else 0o644)
        return destination / root_name
    except UpdateError:
        raise
    except (tarfile.TarError, OSError, EOFError, ValueError) as exc:
        raise UpdateError("Stable release archive could not be extracted") from exc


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
        release_client: httpx.Client | None = None,
    ) -> None:
        self._runner = runner
        self._venv_builder = venv_builder
        self._progress = progress or (lambda message: None)
        self._release_client = release_client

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
    def _validate_source(repository: Path, *, require_git: bool = True) -> Path:
        source = repository.expanduser().resolve()
        metadata_path = source / "pyproject.toml"
        try:
            metadata = tomllib.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
            metadata = {}
        project = metadata.get("project")
        canonical = (
            isinstance(project, dict) and project.get("name") == "harpia-framework"
        )
        markers = source.is_dir() and (
            not require_git or (source / ".git").is_dir() or (source / ".git").is_file()
        )
        canonical = (
            canonical
            and markers
            and (
                (source / "src" / "harpia").is_dir()
                and (source / "src" / "harpia" / "__init__.py").is_file()
                and (source / "libraries" / "agents" / "registry.yml").is_file()
                and (source / "libraries" / "skills" / "registry.yml").is_file()
            )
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
        environment = LinuxPaths().environment(root)
        interpreter = LinuxPaths().interpreter(environment)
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

    def _update_source(
        self,
        repository_root: Path,
        managed_root: Path,
        *,
        mode: Literal["stable", "dev"],
    ) -> UpdateResult:
        """Update only ``managed_root/.venv`` from the supplied current checkout."""

        source = self._validate_source(repository_root, require_git=mode == "dev")
        managed_path = _reject_symlinked_components(managed_root)
        self._validate_no_overlap(source, managed_path)
        root, active = self._validate_active_environment(managed_path)
        self._validate_active_interpreter(LinuxPaths().interpreter(active))
        candidate = root / f".venv.update-{uuid.uuid4().hex}"
        backup = root / f".venv.backup-{uuid.uuid4().hex}"
        old_root_moved = False
        warnings: list[str] = []

        try:
            self._progress("Creating candidate virtual environment")
            self._venv_builder.create(candidate)
            candidate_interpreter = LinuxPaths().interpreter(candidate)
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
            self._verify_environment(LinuxPaths().interpreter(active), stage="Final")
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
                    cleanup_detail = "; ".join(str(error) for error in cleanup_errors)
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
                f"Previous virtual environment backup retained: {cleanup_error}"
            )
        return UpdateResult(
            managed_root=root, virtual_environment=active, warnings=tuple(warnings)
        )

    def update(self, repository_root: Path, managed_root: Path) -> UpdateResult:
        """Update from a validated local checkout (the legacy direct API)."""
        source = self._validate_source(repository_root, require_git=True)
        return self._update_source(source, managed_root, mode="dev")

    def update_stable(self, managed_root: Path) -> UpdateResult:
        """Resolve, extract, validate, and update from the latest stable release."""
        try:
            self._progress("Resolving and downloading stable release")
            with tempfile.TemporaryDirectory(
                prefix="harpia-update-release-"
            ) as temporary:
                temporary_root = Path(temporary)
                if self._release_client is None:
                    with httpx.Client(timeout=30, trust_env=False) as client:
                        release = resolve_latest_stable_release(
                            temporary_root, client=client
                        )
                else:
                    release = resolve_latest_stable_release(
                        temporary_root, client=self._release_client
                    )
                extract_root = temporary_root / "source"
                extract_root.mkdir()
                source = _extract_release(release.artifact, extract_root, release.tag)
                result = self._update_source(source, managed_root, mode="stable")
                return UpdateResult(
                    managed_root=result.managed_root,
                    virtual_environment=result.virtual_environment,
                    warnings=result.warnings,
                    release_tag=release.tag,
                )
        except OSError as exc:
            raise UpdateError("Stable release could not be prepared") from exc


def build_production_updater() -> Updater:
    """Build the updater used by the installed CLI."""

    return Updater(runner=SubprocessRunner(), venv_builder=LocalVenvBuilder())


def _validate_dev_checkout() -> Path:
    current = Path.cwd()
    try:
        git_root = Path(git_output(current, "rev-parse", "--show-toplevel")).resolve()
    except (GitWorktreeCommandError, OSError) as exc:
        raise UpdateError(
            "Development update requires the current directory to be a Git root"
        ) from exc
    if git_root != current.resolve():
        raise UpdateError(
            "Development update requires the current directory to be the exact Git root"
        )
    source = Updater._validate_source(current, require_git=True)
    try:
        instance = resolve_local_instance(current)
    except Exception as exc:
        raise UpdateError(
            "Development update requires a valid Harpia local project base"
        ) from exc
    if instance.directory.resolve() != current.resolve():
        raise UpdateError(
            "Development update requires the current directory to be "
            "the Harpia project base"
        )
    return source


def main(
    repository_root: Path | None = None,
    managed_root: Path | None = None,
    *,
    dev: bool = False,
) -> int:
    """Run the CLI update operation and present its bounded result."""

    root = managed_root or managed_installation_path()
    try:
        with TerminalProgress(sys.stdout) as progress:
            updater = build_production_updater()
            if isinstance(updater, Updater) and sys.stdout.isatty():
                updater._progress = progress.stage
            progress.stage("Preparing update")
            if dev:
                source = _validate_dev_checkout()
                result = updater.update(repository_root=source, managed_root=root)
            elif repository_root is not None:
                result = updater.update(
                    repository_root=repository_root, managed_root=root
                )
            else:
                result = updater.update_stable(managed_root=root)
    except (UpdateError, OSError, AttributeError) as exc:
        safe_print(f"Harpia update failed: {exc}", file=sys.stderr)
        return 1
    safe_print(
        "Harpia updated its managed virtual environment at "
        f"{result.virtual_environment}"
    )
    for warning in result.warnings:
        safe_print(f"Warning: {warning}")
    if result.release_tag is not None:
        safe_print(f"Stable release: {result.release_tag}")
    else:
        safe_print("Next step: run harpia dev setup in this checkout.")
    return 0


__all__ = [
    "UpdateError",
    "UpdateResult",
    "StableRelease",
    "Updater",
    "build_production_updater",
    "main",
    "resolve_latest_stable_release",
]
