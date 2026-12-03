"""Ollaya-assisted selection of applicable optional review gates."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, cast

from harpia.agents.loader import load_agent_registry
from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.config.project_origin import ProjectOrigin, resolve_project_origin
from harpia.decider.ollaya_client import OllayaClient, OllayaConfig
from harpia.decider.service import DecisionService
from harpia.engine.requests import SelectGatesRequest
from harpia.tasks.gate_selection import TaskHeaderError, load_current_task_header


@dataclass(frozen=True)
class GateSelectionResult:
    status: Literal["selected", "pending"]
    answers: dict[str, Literal["yes", "no", "unclear"]]
    suggested_gates: tuple[str, ...]
    unclear_gates: tuple[str, ...]
    operator_confirmation_required: bool


class GateSelectionError(ValueError):
    """Gate selection cannot proceed with the trusted supplied project."""


def select_gates(
    request: SelectGatesRequest,
    *,
    origin: ProjectOrigin | None = None,
    global_config: GlobalConfig | None = None,
    service: DecisionService | None = None,
    registry_root: Path | None = None,
) -> GateSelectionResult:
    """Classify only supplied, canonically registered optional gate IDs."""
    resolved_origin = origin or resolve_project_origin(request.project_directory)
    try:
        header = load_current_task_header(resolved_origin.directory)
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
            return GateSelectionResult("pending", {}, (), (), False)
        return GateSelectionResult("selected", {}, (), (), False)
    if service is None:
        try:
            config = global_config or load_global_config()
            settings = config.decider
            service = DecisionService(
                OllayaClient(
                    OllayaConfig(
                        settings.endpoint_url,
                        settings.model,
                        settings.request_timeout_seconds,
                    )
                )
            )
        except Exception:
            return GateSelectionResult("pending", {}, (), (), False)
    questions = {
        gate_id: (
            f"For the current task, should the optional {allowed[gate_id].role} "
            f"review gate be launched? Judge only the relevance of this role's "
            "specialized review to the task objective and scope."
        )
        for gate_id in candidates
    }
    try:
        response = service.answer_many(
            questions,
            [
                {"id": answer, "label": answer, "description": answer}
                for answer in ("yes", "no", "unclear")
            ],
            header,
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
        return GateSelectionResult("pending", {}, (), (), False)
    unclear = tuple(key for key in candidates if answers[key] == "unclear")
    selected = tuple(key for key in candidates if answers[key] in {"yes", "unclear"})
    return GateSelectionResult("selected", answers, selected, unclear, bool(unclear))
