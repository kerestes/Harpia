"""Locate Harpia's packaged content libraries, catalog, and templates."""

from __future__ import annotations

import os
import sysconfig
from pathlib import Path


def resource_root() -> Path:
    """Return installed resources, or the repository root during development."""

    configured_root = os.environ.get("HARPIA_DATA_DIR")
    if configured_root:
        root = Path(configured_root).expanduser().resolve()
        if (root / "libraries").is_dir():
            return root
        raise FileNotFoundError(
            f"HARPIA_DATA_DIR does not contain Harpia resources: {root}"
        )

    candidates = [
        Path(sysconfig.get_path("data")) / "share" / "harpia",
    ]
    user_scheme = sysconfig.get_preferred_scheme("user")
    candidates.append(
        Path(sysconfig.get_path("data", scheme=user_scheme)) / "share" / "harpia"
    )

    for candidate in candidates:
        if (candidate / "libraries").is_dir():
            return candidate

    repository_root = Path(__file__).resolve().parents[3]
    if (repository_root / "libraries").is_dir():
        return repository_root

    raise FileNotFoundError("Harpia libraries and templates could not be located.")
