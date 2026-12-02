"""Installer planning and the real Linux Phase 1 installation use case."""

from typing import TYPE_CHECKING, Any

from .flow import (
    DecisionVerification,
    DryRunPlan,
    DryRunRequest,
    InstallerFlow,
    OllayaEndpoint,
    TagsResponse,
    managed_installation_path,
    virtual_environment_path,
)

if TYPE_CHECKING:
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
    """Load real-installer exports only when the package API is used."""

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
