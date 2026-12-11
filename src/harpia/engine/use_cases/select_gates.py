"""Ollaya-assisted selection of applicable optional review gates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, cast

from harpia.agents.loader import load_agent_registry
from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.config.project_origin import resolve_local_instance
from harpia.decider.factory import create_decision_service
from harpia.decider.service import DecisionService
from harpia.engine.requests import SelectGatesRequest
from harpia.tasks.gate_selection import (
    TaskHeaderError,
    load_current_task_header,
    load_objectives_excerpt,
)


@dataclass(frozen=True)
class GateSelectionResult:
    status: Literal["selected", "pending"]
    answers: dict[str, Literal["yes", "no", "unclear"]]
    suggested_gates: tuple[str, ...]
    unclear_gates: tuple[str, ...]
    operator_confirmation_required: bool
    family_id: str
    instance_id: str
    resolved_root: Path


class GateSelectionError(ValueError):
    """Gate selection cannot proceed with the trusted supplied project."""


# Descriptive per-gate labels for the decider-facing question prefix.
# Canonical gate IDs (and the identity-like registry ``role``, which equals
# the ID and is consumed by skill-plan role matching and registry/frontmatter
# parity) are kept unchanged; only labelling and question wording are
# descriptive. The visual gate is labelled visual/screen design and the MCP
# gate is labelled MCP protocol.
_GATE_LABELS: dict[str, str] = {
    "qa-engineer": "QA acceptance and regression",
    "security-reviewer": "security threat and unsafe side effect",
    "mcp-specialist": "MCP protocol",
    "database-reviewer": "database integrity and persistence",
    "design-reviewer": "visual/screen design",
}

# Per-gate enriched scope and guardrail wording, derived from the canonical
# descriptions and focus sections in ``libraries/agents/*.md``. ``AgentEntry``
# carries no description, so this data lives in the use case.
_GATE_QUESTION_SCOPES: dict[str, str] = {
    "qa-engineer": (
        "This gate assesses acceptance criteria, regression risk in "
        "observable behavior, repeated-operation idempotency, failure "
        "handling and recovery, and deterministic behavioral test coverage. "
        "Documentation-only or purely internal changes with no observable "
        "behavior, repeatability, or recovery concern do not by themselves "
        "require this gate."
    ),
    "security-reviewer": (
        "This gate examines authorization and privilege boundaries, path "
        "validation, secret handling and data exposure, subprocess "
        "construction and execution, network boundaries, unsafe filesystem "
        "effects, injection and parsing risks, and failure behavior that can "
        "leave dangerous partial state. Ordinary logic with no "
        "security-sensitive surface does not by itself require this gate."
    ),
    "mcp-specialist": (
        "This gate assesses the MCP protocol: request and response schemas, "
        "adapter translation into shared typed requests, output "
        "serialization, protocol transport behavior such as stdio framing, "
        "protocol error boundaries, and malformed-input handling. A change "
        "with no MCP protocol surface does not by itself require this gate, "
        "and MCP protocol scope is not limited to any single transport."
    ),
    "database-reviewer": (
        "This gate assesses schema correctness, migrations and rollback, data "
        "integrity, transaction boundaries, concurrency, query safety, "
        "indexes, isolation, persistence failure handling, and their tests. "
        "Architecture, data-model design, or a YAML configuration schema "
        "change alone is not a database change and does not by itself require "
        "this gate."
    ),
    "design-reviewer": (
        "This gate assesses visual/screen design evidence for hierarchy, "
        "clarity, accessibility, keyboard and assistive-technology behavior, "
        "responsive behavior, and content and interaction states. It "
        "requires rendered visual or screen evidence: non-visual MCP, "
        "documentation, architecture, or data-model work, and changes with "
        "no rendered screen, visual artifact, or user-interface "
        "presentation, do not by themselves require this gate."
    ),
}


def select_gates(
    request: SelectGatesRequest,
    *,
    global_config: GlobalConfig | None = None,
    service: DecisionService | None = None,
    registry_root: Path | None = None,
) -> GateSelectionResult:
    """Classify only supplied, canonically registered optional gate IDs.

    The supplied directory is resolved solely through
    ``resolve_local_instance`` before the canonical registry or any decider
    is consulted; an invalid nearest marker fails closed there. Central
    registration is not required.
    """
    resolved_instance = resolve_local_instance(request.project_directory)

    def _result(
        status: Literal["selected", "pending"],
        answers: dict[str, Literal["yes", "no", "unclear"]],
        suggested_gates: tuple[str, ...],
        unclear_gates: tuple[str, ...],
        operator_confirmation_required: bool,
    ) -> GateSelectionResult:
        return GateSelectionResult(
            status,
            answers,
            suggested_gates,
            unclear_gates,
            operator_confirmation_required,
            resolved_instance.family_id,
            resolved_instance.instance_id,
            resolved_instance.directory,
        )
    try:
        header = load_current_task_header(resolved_instance.directory)
    except TaskHeaderError as exc:
        raise GateSelectionError("Current task metadata is unusable") from exc
    registry = load_agent_registry(registry_root)
    allowed = {entry.id: entry for entry in registry.agents if entry.exposure == "gate"}
    candidates = tuple(
        dict.fromkeys(
            gate_id
            for gate_id in request.available_gate_ids
            if isinstance(gate_id, str) and gate_id in allowed
        )
    )
    if not candidates:
        if request.available_gate_ids:
            return _result("pending", {}, (), (), False)
        return _result("selected", {}, (), (), False)
    if service is None:
        try:
            config = global_config or load_global_config()
            service = create_decision_service(config)
        except Exception:
            return _result("pending", {}, (), (), False)
    questions: dict[str, str] = {}
    for gate_id in candidates:
        label = _GATE_LABELS.get(gate_id, allowed[gate_id].role)
        prefix = (
            f"For the current task, should the optional {label} "
            f"review gate ({gate_id}) be launched? "
        )
        suffix = (
            "Judge only the relevance of this role's specialized review to the "
            "task objective and scope."
        )
        scope = _GATE_QUESTION_SCOPES.get(gate_id)
        questions[gate_id] = (
            f"{prefix}{scope} {suffix}" if scope else f"{prefix}{suffix}"
        )
    objectives_excerpt = load_objectives_excerpt(resolved_instance.directory)
    if objectives_excerpt:
        separator = "" if header.endswith("\n") else "\n"
        state = f"{header}{separator}{objectives_excerpt}"
    else:
        state = header
    try:
        response = service.answer_many(
            questions,
            [
                {"id": answer, "label": answer, "description": answer}
                for answer in ("yes", "no", "unclear")
            ],
            state,
        )
        answers = {
            key: cast(Literal["yes", "no", "unclear"], value.choice)
            for key, value in response.answers.items()
        }
        if set(answers) != set(candidates) or any(
            value not in {"yes", "no", "unclear"} for value in answers.values()
        ):
            raise ValueError("unexpected gate answer set")
    except Exception:
        return _result("pending", {}, (), (), False)
    unclear = tuple(key for key in candidates if answers[key] == "unclear")
    selected = tuple(key for key in candidates if answers[key] in {"yes", "unclear"})
    return _result("selected", answers, selected, unclear, bool(unclear))
