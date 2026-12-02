"""Public registry API for canonical general-agent resources."""

from .loader import (
    REGISTRY_FILENAME,
    AgentEntry,
    AgentLoader,
    AgentRegistry,
    AgentRegistryError,
    AgentResourceError,
    load_agent_registry,
)

__all__ = [
    "REGISTRY_FILENAME",
    "AgentEntry",
    "AgentLoader",
    "AgentRegistry",
    "AgentRegistryError",
    "AgentResourceError",
    "load_agent_registry",
]
