"""Managed-interpreter entrypoint and finalization protocol coordinator."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from harpia.adapters.harness import RegistrationResult

from .continuation_state import ContinuationState
from .finalization import finalize_local_installation
from .registration import register_installation


def _required_artifacts(root: Path, *, staging: bool = False) -> tuple[Path, ...]:
    artifacts = [root / ".venv" / "bin" / "python", root / "config.yml"]
    if not staging:
        artifacts.extend((root / "bin" / "harpia", root / "bin" / "harpia-mcp"))
    return tuple(artifacts)


def finalize_installation(
    state: ContinuationState,
    *,
    register: bool = True,
    staging: bool = False,
    previous_root: Path | None = None,
) -> tuple[tuple[str, ...], tuple[RegistrationResult, ...]]:
    """Finalize local installation state, then coordinate external registration."""

    command_content, mcp_content = finalize_local_installation(state, staging=staging)
    if not register:
        return (), ()
    return register_installation(
        state.managed_root / "bin" / "harpia-mcp",
        command_content,
        mcp_content,
        previous_root=previous_root,
        selected_harness=state.harness,
    )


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
        print(f"Harpia managed continuation failed: {exc}", file=sys.stderr)
        return 1
    logging.getLogger("harpia").info("Managed installation continuation completed")
    print(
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
