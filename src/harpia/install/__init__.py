"""Installer planning and the real Linux Phase 1 installation use case."""

from typing import TYPE_CHECKING, Any

from harpia.config.paths import managed_installation_path, virtual_environment_path

from .contracts import DecisionVerification, OllayaEndpoint, TagsResponse

if TYPE_CHECKING:
    from .flow import DryRunPlan, DryRunRequest, InstallerFlow
    from .installer import (
        OFFICIAL_OLLAYA_INSTALLER_COMMAND,
        GpuInfo,
        Installer,
        InstallRequest,
        InstallResult,
        RealInstallError,
    )

__all__ = [
    "DecisionVerification",
    "DryRunPlan",
    "DryRunRequest",
    "GpuInfo",
    "InstallRequest",
    "InstallResult",
    "Installer",
    "InstallerFlow",
    "OFFICIAL_OLLAYA_INSTALLER_COMMAND",
    "OllayaEndpoint",
    "RealInstallError",
    "TagsResponse",
    "managed_installation_path",
    "virtual_environment_path",
]


def __getattr__(name: str) -> Any:
    """Load planning and real-installer exports only when requested."""

    if name in {"DryRunPlan", "DryRunRequest", "InstallerFlow"}:
        from . import flow

        return getattr(flow, name)
    if name in {
        "GpuInfo",
        "InstallRequest",
        "InstallResult",
        "Installer",
        "OFFICIAL_OLLAYA_INSTALLER_COMMAND",
        "RealInstallError",
    }:
        from . import installer

        return getattr(installer, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
