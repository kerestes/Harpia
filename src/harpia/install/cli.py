"""Command-line presentation for the non-destructive installer prototype."""

from __future__ import annotations

import argparse
import platform
import sys

from harpia.config.paths import virtual_environment_path
from harpia.config.platform_paths import legacy_platform_paths as LinuxPaths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install.sh",
        description=(
            "Preview Harpia's simplified Linux-only installer (System One "
            "left undecided on a fresh install)."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        required=True,
        help="show the non-destructive installation plan",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    from harpia.logging import configure_logging

    configure_logging(file_logging=False).info("Starting installer dry-run")
    if platform.system() != "Linux":
        print(
            "Harpia install.sh is Linux only; no action was taken.",
            file=sys.stderr,
        )
        return 1
    parser = build_parser()
    parser.parse_args(argv)

    print("Harpia Linux installer dry-run prototype")
    print(
        "A fresh installation leaves System One undecided; existing valid "
        "settings are preserved on reinstall."
    )
    print(
        "No installation will be performed and no external service will be contacted."
    )
    print("Installation detects supported harnesses and registers compatible ones.")
    environment_path = virtual_environment_path()
    interpreter_path = LinuxPaths().interpreter(environment_path)
    print(
        "Plan an isolated Python virtual environment named .venv at "
        f"{environment_path} under the platformdirs-managed Harpia "
        "installation path"
    )
    print(
        "The future Harpia command will invoke that interpreter directly: "
        f"{interpreter_path}"
    )
    print("The dry-run will not create the .venv or install packages.")
    print(
        "No files, packages, services, shell files, global configuration, "
        "or harness agents will be changed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
