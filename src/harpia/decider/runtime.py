"""Process-scoped decision-service lifetime for MCP decision requests."""

from __future__ import annotations

from threading import Lock

from .factory import create_decision_service
from .service import DecisionService

_cache_lock = Lock()
_cached_service: DecisionService | None = None


def get_decision_service() -> DecisionService:
    """Lazily create and reuse one decision service in this process."""

    global _cached_service
    if _cached_service is not None:
        return _cached_service
    with _cache_lock:
        if _cached_service is None:
            _cached_service = create_decision_service()
    return _cached_service


def clear_decision_service_cache() -> None:
    """Clear the process cache for isolated MCP lifecycle tests."""

    global _cached_service
    with _cache_lock:
        _cached_service = None
