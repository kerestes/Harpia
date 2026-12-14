"""Status, catalog, decision, and compatibility MCP tools."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, cast

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia import __version__
from harpia.config.global_config import GlobalConfigError
from harpia.decider.factory import DecisionUnavailableError
from harpia.engine import dispatcher
from harpia.engine.requests import (
    CheckStackCompatibilityRequest,
    CompatibilityCategory,
    DecideStackRequest,
    ListStackCatalogRequest,
    TechnologySupportCategory,
)
from harpia.engine.use_cases.check_stack_compatibility import (
    CheckStackCompatibilityResult,
)
from harpia.engine.use_cases.decide_stack import DecideStackResult
from harpia.engine.use_cases.list_stack_catalog import ListStackCatalogResult

from .contracts import CheckStackCompatibilityInput, DecideStackInput
from .runtime import _dispatch_decision

_LIST_STACK_CATALOG_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "categories": {
            "type": "object",
            "properties": {
                category: {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "label": {"type": "string"},
                        },
                        "required": ["id", "label"],
                        "additionalProperties": False,
                    },
                }
                for category in (
                    "language",
                    "framework",
                    "database",
                    "auxiliary_store",
                )
            },
            "required": [
                "language",
                "framework",
                "database",
                "auxiliary_store",
            ],
            "additionalProperties": False,
        }
    },
    "required": ["categories"],
    "additionalProperties": False,
}

_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": ["language", "framework", "database", "auxiliary_store"],
        },
        "name": {"type": "string"},
        "supported": {"type": "boolean"},
        "canonical_id": {"type": ["string", "null"]},
        "reason": {"type": ["string", "null"]},
        "available_ids": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "category",
        "name",
        "supported",
        "canonical_id",
        "reason",
        "available_ids",
    ],
    "additionalProperties": False,
}


def to_request(arguments: DecideStackInput) -> DecideStackRequest:
    """Translate MCP arguments into the shared engine request."""

    if not isinstance(arguments.description, str) or not arguments.description.strip():
        raise ValueError("description must not be blank")
    return DecideStackRequest(description=arguments.description)


def to_check_stack_compatibility_request(
    arguments: CheckStackCompatibilityInput,
) -> CheckStackCompatibilityRequest:
    """Translate MCP support lookup arguments into the shared request."""

    if not isinstance(arguments.category, str) or arguments.category not in {
        "language",
        "framework",
        "database",
        "auxiliary_store",
    }:
        raise ValueError("category is invalid")
    if not isinstance(arguments.name, str) or not arguments.name.strip():
        raise ValueError("name must not be blank")
    return CheckStackCompatibilityRequest(
        category=cast(TechnologySupportCategory, arguments.category),
        name=arguments.name,
    )


def _jsonable(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: _jsonable(getattr(value, field.name)) for field in fields(value)
        }
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    return value


def result_payload(result: DecideStackResult) -> dict[str, Any]:
    """Present the typed engine result as protocol-safe structured data."""

    return {
        "backend_languages": _jsonable(result.backend_languages),
        "backend_frameworks": _jsonable(result.backend_frameworks),
        "frontend_modes": _jsonable(result.frontend_modes),
        "frontend_technologies": _jsonable(result.frontend_technologies),
        "data_models": _jsonable(result.data_models),
        "primary_databases": _jsonable(result.primary_databases),
        "auxiliary_stores": _jsonable(result.auxiliary_stores),
        "evidence": _jsonable(result.evidence),
        "missing_information": list(result.missing_information),
        "assumptions": list(result.assumptions),
        "next_questions": list(result.next_questions),
    }


def compatibility_result_payload(
    result: CheckStackCompatibilityResult,
) -> dict[str, Any]:
    """Present a support lookup result as protocol-safe structured data."""

    return {
        "category": result.category,
        "name": result.name,
        "supported": result.supported,
        "canonical_id": result.canonical_id,
        "reason": result.reason,
        "available_ids": list(getattr(result, "available_ids", ())),
    }


def list_stack_catalog_payload(result: ListStackCatalogResult) -> dict[str, Any]:
    """Present only canonical catalog IDs and labels."""
    return {
        "categories": {
            category: [{"id": entry.id, "label": entry.label} for entry in entries]
            for category, entries in result.categories.items()
        }
    }


def get_status() -> dict[str, str]:
    """Return the scaffold status without protocol-specific formatting."""

    return {"name": "harpia", "version": __version__, "status": "scaffold"}

def harpia_status() -> dict[str, str]:
    """Return the installed Harpia version and scaffold status."""

    return get_status()


def decide_stack(description: str) -> dict[str, Any]:
    """Project-independent: propose technologies from a description only.

    No project directory, local Harpia instance, or central registration is
    required or consulted; the catalog and global decider configuration are
    the only inputs.
    """

    try:
        request = to_request(DecideStackInput(description))
    except (TypeError, ValueError):
        raise ToolError("Invalid decide_stack arguments") from None

    try:
        try:
            result = _dispatch_decision(request)
        except DecisionUnavailableError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except GlobalConfigError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except ValueError:
            raise ToolError(
                "Unable to decide stack for the supplied description"
            ) from None
        except Exception:
            raise ToolError("Stack decision is temporarily unavailable") from None
        return result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the stack decision") from None


def list_stack_catalog() -> dict[str, Any]:
    """List canonical IDs and labels in the compatibility catalog."""
    try:
        return list_stack_catalog_payload(
            dispatcher.dispatch(ListStackCatalogRequest())
        )
    except ValueError:
        raise ToolError("Unable to list the stack catalog") from None
    except Exception:
        raise ToolError("Stack catalog is temporarily unavailable") from None


def check_stack_compatibility(
    category: CompatibilityCategory, name: str
) -> dict[str, Any]:
    """Check one catalog technology without project or stack-combination context."""

    try:
        request = to_check_stack_compatibility_request(
            CheckStackCompatibilityInput(category, name)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid check_stack_compatibility arguments") from None

    try:
        try:
            result = dispatcher.dispatch(request)
        except ValueError:
            raise ToolError("Unable to check technology support") from None
        except Exception:
            raise ToolError("Compatibility lookup is temporarily unavailable") from None
        return compatibility_result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the technology support result") from None


def register_status_catalog(mcp: FastMCP) -> None:
    mcp.tool()(harpia_status)
    mcp.tool()(decide_stack)
    mcp.tool(output_schema=_LIST_STACK_CATALOG_OUTPUT_SCHEMA)(list_stack_catalog)
    mcp.tool(output_schema=_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA)(
        check_stack_compatibility
    )
