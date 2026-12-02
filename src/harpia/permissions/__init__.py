"""Typed permission boundaries and effective-plan resolution."""

from .models import Capability, HarnessCapabilities, PermissionBoundary, PermissionError
from .resolver import (
    PermissionPlan,
    PermissionProfile,
    baseline_profile,
    build_effective_permission_plan,
    permission_profile,
    resolve_permissions,
)

__all__ = [
    "Capability",
    "HarnessCapabilities",
    "PermissionBoundary",
    "PermissionError",
    "PermissionPlan",
    "PermissionProfile",
    "baseline_profile",
    "build_effective_permission_plan",
    "permission_profile",
    "resolve_permissions",
]
