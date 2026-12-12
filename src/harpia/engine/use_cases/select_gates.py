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
# parity) are kept as-is; only labelling and question wording are
# descriptive. Labels and scopes are the stage 5-7 tested wordings for the
# specific-13 palette (task 013): neutral suffix, D-pruned scopes for
# observability/concurrency/filesystem, broad retained security scope.
_GATE_LABELS: dict[str, str] = {
    "http-api-reviewer": "HTTP API transport",
    "mcp-protocol-reviewer": "MCP protocol",
    "dba-reviewer": "database administration",
    "screen-design-reviewer": "screen design",
    "system-design-reviewer": "system design",
    "qa-regression-reviewer": "QA regression",
    "auth-and-secrets-reviewer": "authentication and secrets",
    "cli-reviewer": "CLI experience",
    "performance-reviewer": "performance",
    "concurrency-reviewer": "concurrency",
    "observability-reviewer": "observability",
    "filesystem-reviewer": "filesystem and paths",
    "security-reviewer": "security threat and unsafe side effect",
}

# Per-gate enriched scope wording, derived from the canonical descriptions
# and focus sections in ``libraries/agents/*.md``. ``AgentEntry`` carries no
# description, so this data lives in the use case.
_GATE_QUESTION_SCOPES: dict[str, str] = {
    "http-api-reviewer": (
        "This gate assesses HTTP APIs: endpoints, methods, status codes, "
        "headers, content negotiation, pagination, versioning, transport "
        "errors and HTTP authentication flows. MCP over stdio and purely "
        "internal interfaces are not HTTP."
    ),
    "mcp-protocol-reviewer": (
        "This gate assesses the MCP protocol: tool/resource/prompt schemas, "
        "stdio or other framed transports, adapter translation into typed "
        "engine requests, serialization, protocol errors and malformed "
        "inputs, including backend submission, persistence and resume "
        "behavior exposed through an MCP tool."
    ),
    "dba-reviewer": (
        "This gate assesses database administration: schema and migrations, "
        "indexes, constraints, transactions, isolation, query plans, "
        "rollback, backup/recovery and data integrity in operation. A YAML "
        "configuration schema or data-model document alone is not database "
        "administration."
    ),
    "screen-design-reviewer": (
        "This gate assesses rendered screen design: visual hierarchy, "
        "layout, responsive behavior, accessibility, keyboard operation and "
        "interaction states, judged from rendered screens or screenshots. "
        "Backend-only, text-report, architecture and data-model work are "
        "not screen design."
    ),
    "system-design-reviewer": (
        "This gate assesses system design: component and service "
        "boundaries, interaction patterns, scaling, consistency, resilience "
        "and architectural trade-offs. Rendered visual presentation belongs "
        "elsewhere, and a single-module implementation detail is not system "
        "design."
    ),
    "qa-regression-reviewer": (
        "This gate assesses QA and regression risk: acceptance criteria, "
        "observable behavior, repeated-operation idempotency, failure "
        "handling and recovery, and deterministic behavioral test evidence."
    ),
    "auth-and-secrets-reviewer": (
        "This gate assesses authentication, authorization, privilege "
        "boundaries, credential and secret handling, token/session safety "
        "and data exposure."
    ),
    "cli-reviewer": (
        "This gate assesses command-line interfaces: argument and flag "
        "parsing, prompts, help text, exit codes, automation-friendliness "
        "and terminal workflows."
    ),
    "performance-reviewer": (
        "This gate assesses performance: latency, throughput, resource "
        "usage, algorithmic hot paths, caching, profiling and benchmark "
        "evidence."
    ),
    "concurrency-reviewer": (
        "This gate assesses concurrency: asynchronous execution, threads "
        "and worker pools, race conditions, locking, cancellation, ordering "
        "and deadlock risks. Database transaction isolation owned by the "
        "dba reviewer is not concurrency here unless application threading "
        "or async execution itself changes."
    ),
    "observability-reviewer": (
        "This gate assesses observability: logging, metrics, tracing, "
        "diagnostics, alerting and the evidence available during incidents, "
        "including sensitive-data redaction in telemetry. Backup, migration "
        "recovery and ordinary error handling without telemetry are not "
        "observability."
    ),
    "filesystem-reviewer": (
        "This gate assesses filesystem work: path containment and "
        "validation, symlinks, atomic writes, permissions, file "
        "synchronization and safe local storage. Merely writing output "
        "files as a side effect is not filesystem review unless path "
        "safety, containment, atomicity or synchronization is the subject."
    ),
    "security-reviewer": (
        "This gate examines authorization and privilege boundaries, path "
        "validation, secret handling and data exposure, subprocess "
        "construction and execution, network boundaries, unsafe filesystem "
        "effects, injection and parsing risks, and failure behavior that "
        "can leave dangerous partial state. Ordinary logic with no "
        "security-sensitive surface does not by itself require this gate."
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
