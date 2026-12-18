"""Command-line presentation for the non-destructive installer prototype."""

from __future__ import annotations

import argparse
import platform
import sys

from harpia.config.paths import virtual_environment_path

from .contracts import (
    OllayaEndpoint,
    validate_harness,
    validate_model_identifier,
    validate_model_preferences,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="install.sh",
        description="Preview Harpia's Linux-only installer onboarding flow.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        required=True,
        help="show the non-destructive installation plan",
    )
    parser.add_argument("--endpoint", help="Ollaya endpoint to preview")
    parser.add_argument("--model", help="Ollaya decider model to preview")
    parser.add_argument("--harness", help="harness identifier to preview")
    parser.add_argument(
        "--preference",
        action="append",
        default=[],
        metavar="MODEL",
        help="harness model preference identifier (up to three)",
    )
    return parser


def _parser_error(parser: argparse.ArgumentParser, message: str) -> None:
    parser.error(message)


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
    args = parser.parse_args(argv)
    if args.endpoint is not None:
        try:
            endpoint = OllayaEndpoint.from_url(args.endpoint)
        except ValueError as exc:
            _parser_error(parser, str(exc))
        endpoint_text = endpoint.base_url
    else:
        endpoint_text = "(selected during onboarding)"
    if args.model is not None:
        try:
            model = validate_model_identifier(args.model)
        except ValueError as exc:
            _parser_error(parser, str(exc))
    else:
        model = None
    try:
        preferences = validate_model_preferences(args.preference)
    except ValueError as exc:
        _parser_error(parser, str(exc))
    if args.harness is not None:
        try:
            harness = validate_harness(args.harness)
        except ValueError as exc:
            _parser_error(parser, str(exc))
    else:
        harness = None

    print("Harpia Linux installer dry-run prototype")
    print(
        "Choose Ollaya, Jev, or installation without System One. Jev uses "
        "secure credential storage and explicit model selection during installation."
    )
    print(
        "No installation will be performed and no external service will be contacted."
    )
    print(f"Ollaya endpoint: {endpoint_text}")
    print("Ollaya onboarding sequence:")
    print("  1. Detect CPU/GPU capability for model recommendations")
    print("  2. Probe http://127.0.0.1:11435/ before asking for another URL")
    print("  3. Discover available Ollaya models through /api/tags")
    print("  4. Select and confirm the Ollaya decider model")
    print("  5. Verify it with typed data from /api/decide")
    print("  6. Detect OpenCode, Codex, and Claude Code during installation")
    print("  7. Prepare up to three model preferences without generating agents")
    if model is not None:
        print(f"Preview decider model: {model}")
    if harness is not None:
        print(f"Preview harness: {harness}")
    if preferences:
        print(f"Preview model preferences: {', '.join(preferences)}")
    environment_path = virtual_environment_path()
    interpreter_path = environment_path / "bin" / "python"
    print(
        "  8. Plan an isolated Python virtual environment named .venv at "
        f"{environment_path} under the platformdirs-managed Harpia "
        "installation path"
    )
    print(
        "  9. The future Harpia command will invoke that interpreter directly: "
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
