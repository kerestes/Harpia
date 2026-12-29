"""Disposable canonical managed-root removal."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import stat
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from harpia.adapters.harness import RegistrationOwnership, supported_adapters
from harpia.config.paths import (
    managed_installation_path,
    paths_overlap,
    secret_directory_path,
)
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths

from .paths import (
    external_launcher_path,
    external_mcp_launcher_path,
    is_launcher_for_interpreter,
    launcher_content,
)

MANIFEST_FILENAME = "manifest.yml"  # retained only as a display-path sentinel
GLOBAL_CONFIG_FILENAME = "config.yml"


@dataclass(frozen=True)
class DisposablePath:
    path: str
    kind: str = "directory"


@dataclass(frozen=True)
class PlannedEntry:
    entry: Any
    target: Path
    description: str


@dataclass(frozen=True)
class PlannedRegistration:
    ownership: RegistrationOwnership
    target: Path
    description: str


@dataclass(frozen=True)
class RejectedEntry:
    entry: Any

    @property
    def path(self) -> str:
        return str(getattr(self.entry, "path", self.entry))

    @property
    def description(self) -> str:
        return str(getattr(self.entry, "description", "Rejected target"))


@dataclass(frozen=True)
class UninstallPlan:
    managed_root: Path
    manifest_path: Path
    manifest_present: bool = False
    root_safe: bool = True
    root_present: bool = False
    removable: tuple[PlannedEntry, ...] = ()
    preserved: tuple[PlannedEntry, ...] = ()
    rejected: tuple[RejectedEntry, ...] = ()
    missing: tuple[PlannedEntry, ...] = ()
    registration_removable: tuple[PlannedRegistration, ...] = ()
    registration_preserved: tuple[PlannedRegistration, ...] = ()
    registration_missing: tuple[PlannedRegistration, ...] = ()

    @property
    def filesystem_effects(self) -> tuple[str, ...]:
        return ()


@dataclass(frozen=True)
class UninstallResult:
    plan: UninstallPlan
    applied: bool
    removed: tuple[Path, ...] = ()
    failed: tuple[Path, ...] = ()
    remaining: tuple[Path, ...] = ()
    manifest_removed: bool = False
    root_removed: bool = False
    removed_registrations: tuple[str, ...] = ()
    failed_registrations: tuple[str, ...] = ()
    remaining_registrations: tuple[str, ...] = ()


def _lexical_path(path: Path) -> Path:
    return Path(os.path.abspath(os.path.expanduser(os.fspath(path))))


def _has_symlink_component(path: Path) -> bool:
    lexical = _lexical_path(path)
    current = Path(lexical.anchor)
    for component in lexical.parts[1:]:
        current /= component
        if current.is_symlink():
            return True
    return False


def _registration_key(item: PlannedRegistration) -> str:
    ownership = item.ownership
    return f"{ownership.harness}/{ownership.scope}/{ownership.name}"


def _reserved_registration(adapter: Any) -> PlannedRegistration | None:
    observation = adapter.observe_reserved("harpia")
    if observation.state != "present":
        return None
    definition = (
        observation.definition if isinstance(observation.definition, dict) else {}
    )
    ownership = RegistrationOwnership.from_definition(
        harness=adapter.harness, scope="user", name="harpia", definition=definition
    )
    return PlannedRegistration(
        ownership, adapter.target, "Reserved Harpia entry can be removed"
    )


def _external_plan(
    root: Path,
) -> tuple[list[PlannedEntry], list[PlannedEntry], list[RejectedEntry]]:
    removable: list[PlannedEntry] = []
    preserved: list[PlannedEntry] = []
    rejected: list[RejectedEntry] = []
    interpreter = LinuxPaths().interpreter(LinuxPaths().environment(root))
    for path, module, name in (
        (
            external_launcher_path(),
            "harpia.adapters.cli.app",
            "harpia",
        ),
        (
            external_mcp_launcher_path(),
            "harpia.adapters.mcp.server",
            "harpia-mcp",
        ),
    ):
        if _has_symlink_component(path):
            preserved.append(
                PlannedEntry(path, path, "External launcher path is unsafe")
            )
            continue
        if not path.exists():
            continue
        try:
            mode = path.lstat().st_mode
            content = path.read_bytes() if stat.S_ISREG(mode) else None
        except OSError:
            content = None
        expected = launcher_content(interpreter, module, name)
        if content == expected or (
            content is not None
            and is_launcher_for_interpreter(content, interpreter, module, name)
        ):
            removable.append(
                PlannedEntry(path, path, "Exact Harpia launcher can be removed")
            )
        else:
            preserved.append(
                PlannedEntry(path, path, "External launcher is occupied or unrelated")
            )
    return removable, preserved, rejected


def build_uninstall_plan(
    managed_root: Path | None = None, *, manifest_path: Path | None = None
) -> UninstallPlan:
    root = _lexical_path(managed_root or managed_installation_path())
    if (
        manifest_path is not None
        and _lexical_path(manifest_path) != root / MANIFEST_FILENAME
    ):
        return UninstallPlan(
            managed_root=root,
            manifest_path=_lexical_path(manifest_path),
            root_safe=False,
            rejected=(RejectedEntry("alternate manifest paths are unsupported"),),
        )
    if _has_symlink_component(root):
        return UninstallPlan(
            managed_root=root,
            manifest_path=root / MANIFEST_FILENAME,
            root_safe=False,
            rejected=(
                RejectedEntry("managed root contains a symlinked path component"),
            ),
        )
    if paths_overlap(root, secret_directory_path()):
        return UninstallPlan(
            managed_root=root,
            manifest_path=root / MANIFEST_FILENAME,
            root_safe=False,
            rejected=(
                RejectedEntry(
                    "managed root overlaps durable credential storage"
                ),
            ),
        )
    if root.exists() and not root.is_dir():
        return UninstallPlan(
            managed_root=root,
            manifest_path=root / MANIFEST_FILENAME,
            root_safe=False,
            rejected=(RejectedEntry("managed root is not a directory"),),
        )
    removable, preserved, rejected = _external_plan(root)
    root_present = root.exists()
    missing: tuple[PlannedEntry, ...] = ()
    if root_present:
        removable.insert(
            0,
            PlannedEntry(
                DisposablePath("."), root, "Canonical Harpia root is disposable"
            ),
        )
    else:
        missing = (
            PlannedEntry(DisposablePath("."), root, "Canonical Harpia root is absent"),
        )
    registration_removable: list[PlannedRegistration] = []
    registration_preserved: list[PlannedRegistration] = []
    registration_missing: list[PlannedRegistration] = []
    for adapter in supported_adapters(home=Path.home()).values():
        try:
            item = _reserved_registration(adapter)
        except Exception as exc:
            registration_preserved.append(
                PlannedRegistration(
                    RegistrationOwnership.from_definition(
                        harness=adapter.harness,
                        scope="user",
                        name="harpia",
                        definition={},
                    ),
                    adapter.target,
                    f"Registration could not be inspected: {exc}",
                )
            )
            continue
        if item is None:
            registration_missing.append(
                PlannedRegistration(
                    RegistrationOwnership.from_definition(
                        harness=adapter.harness,
                        scope="user",
                        name="harpia",
                        definition={},
                    ),
                    adapter.target,
                    "Reserved Harpia entry is absent",
                )
            )
        else:
            registration_removable.append(item)
    return UninstallPlan(
        managed_root=root,
        manifest_path=root / MANIFEST_FILENAME,
        root_present=root_present,
        removable=tuple(removable),
        preserved=tuple(preserved),
        rejected=tuple(rejected),
        missing=missing,
        registration_removable=tuple(registration_removable),
        registration_preserved=tuple(registration_preserved),
        registration_missing=tuple(registration_missing),
    )


def apply_uninstall(
    managed_root: Path | None = None, *, authorized: bool
) -> UninstallResult:
    plan = build_uninstall_plan(managed_root)
    if not plan.root_safe or not authorized:
        return UninstallResult(plan=plan, applied=False)
    current = build_uninstall_plan(plan.managed_root)
    if current != plan:
        return UninstallResult(plan=current, applied=False)

    removed_registrations: list[str] = []
    if current.registration_preserved:
        return UninstallResult(
            plan=current, applied=False, remaining=(current.managed_root,)
        )
    for registration_item in current.registration_removable:
        adapter = supported_adapters(home=Path.home()).get(
            registration_item.ownership.harness
        )
        if adapter is None:
            return UninstallResult(plan=current, applied=False)
        outcome = adapter.remove(registration_item.ownership)
        key = _registration_key(registration_item)
        if outcome.status not in {"completed", "skipped"}:
            return UninstallResult(
                plan=current,
                applied=False,
                removed_registrations=tuple(removed_registrations),
                failed_registrations=(key,),
                remaining_registrations=tuple(
                    _registration_key(candidate)
                    for candidate in current.registration_removable
                ),
                remaining=(current.managed_root,),
            )
        removed_registrations.append(key)

    removed: list[Path] = []
    # Registration removal precedes bounded launcher removal. A launcher
    # cleanup failure therefore leaves the managed runtime available.
    for external_item in current.removable:
        if external_item.target == current.managed_root:
            continue
        try:
            external_item.target.unlink()
            removed.append(external_item.target)
        except OSError:
            return UninstallResult(
                plan=current,
                applied=False,
                removed=tuple(removed),
                failed=(external_item.target,),
                remaining=(external_item.target, current.managed_root),
                removed_registrations=tuple(removed_registrations),
            )

    if current.root_present:
        try:
            if _has_symlink_component(current.managed_root):
                return UninstallResult(
                    plan=build_uninstall_plan(current.managed_root), applied=False
                )
            shutil.rmtree(current.managed_root)
        except OSError:
            return UninstallResult(
                plan=current,
                applied=False,
                failed=(current.managed_root,),
                remaining=(current.managed_root,),
                removed=tuple(removed),
                removed_registrations=tuple(removed_registrations),
            )
        removed.append(current.managed_root)
    return UninstallResult(
        plan=current,
        applied=True,
        removed=tuple(removed),
        root_removed=current.root_present,
        removed_registrations=tuple(removed_registrations),
        manifest_removed=False,
    )


def _print_plan(plan: UninstallPlan, *, dry_run: bool) -> None:
    if dry_run:
        print("Harpia Linux disposable uninstall dry-run")
        print("No files were removed and no host configuration was changed.")
    if not plan.root_safe:
        for item in plan.rejected:
            print(f"Rejected: {item.path} ({item.description})")
        return
    if not plan.root_present:
        print(
            "No Harpia ownership manifest is used; no Harpia managed root found "
            f"at {plan.managed_root}."
        )
        return
    print(f"{'Would remove' if dry_run else 'Disposable root'}: {plan.managed_root}")
    for removable_item in plan.removable:
        if removable_item.target != plan.managed_root:
            print(
                f"{'Would remove' if dry_run else 'External launcher'}: "
                f"{removable_item.target}"
            )
    for preserved_item in plan.preserved:
        print(f"Preserved: {preserved_item.target} ({preserved_item.description})")
    for registration_item in plan.registration_removable:
        print(
            f"{'Would remove' if dry_run else 'Reserved registration'}: "
            f"{registration_item.target}"
        )
    print("Unrelated external files and harness settings are preserved.")


def _confirm(plan: UninstallPlan) -> bool:
    answer = input(
        f"Remove the canonical Harpia managed directory {plan.managed_root}? [y/N] "
    )
    return answer.strip().lower() in {"y", "yes"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uninstall.sh",
        description="Remove Harpia's disposable managed installation.",
    )
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--apply", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    from harpia.logging import configure_logging

    logger = configure_logging(file_logging=False)
    logger.info("Starting Harpia uninstaller")
    if platform.system() != "Linux":
        print(
            "Harpia uninstall.sh is Linux only; no action was taken.", file=sys.stderr
        )
        return 1
    args = build_parser().parse_args(argv)
    plan = build_uninstall_plan()
    _print_plan(plan, dry_run=args.dry_run)
    if not plan.root_safe or args.dry_run or not plan.root_present:
        return 0 if plan.root_safe else 1
    if not _confirm(plan):
        print("Uninstall was not authorized; no files were removed.")
        return 1
    logger.info("Applying Harpia uninstall")
    result = apply_uninstall(authorized=True)
    if not result.applied:
        print(
            "Uninstall did not complete; no complete installation claim was made.",
            file=sys.stderr,
        )
        return 1
    for path in result.removed:
        print(f"Removed: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
