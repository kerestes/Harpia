"""Live launch-time resolution of the reviewer pair's models.

This use case is the single launch-time source of truth for reviewer and
reviewer-2 models. It resolves the exact local instance, filters its model
declarations by the installation-wide global harness name, applies the
shared positional single-source precedence from ``agents.reviewer_models``
(project declarations first; installation preferences sliced to at most two
only when the project declares none for that harness), validates the
selected identifiers with the existing config rules, and reports each
native materialized file as matched, drifted, model_absent, absent, or
unparseable against the live resolution. Materialized ``model:`` fields are
generated evidence only and are never trusted over this live result. The
operation is read-only: it writes nothing and launches no reviewer.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harpia.agents.reviewer_models import (
    REVIEWER_AGENT_IDS,
    MaterializedStatus,
    ReviewerModelSemantics,
    ReviewerModelSource,
    assess_materialized_models,
    resolve_reviewer_model_assignment,
)
from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.config.project_origin import resolve_local_instance
from harpia.engine.requests import ResolveReviewerModelsRequest
from harpia.engine.use_cases.harness_selection import selected_project_harness


class ReviewerModelResolutionError(ValueError):
    """Live reviewer-model resolution cannot proceed safely."""


@dataclass(frozen=True)
class ReviewerModelSlot:
    """One reviewer's live assignment plus its materialized evidence."""

    agent_id: str
    model: str | None
    source: ReviewerModelSource
    materialized_model: str | None
    materialized_status: MaterializedStatus


@dataclass(frozen=True)
class ResolveReviewerModelsResult:
    """Ordered reviewer/reviewer-2 assignment with per-slot provenance.

    ``materialized_drift`` is true only when a parseable native reviewer
    file declares a different model than the live resolution; a parseable
    model-less file reports ``model_absent`` and is not drift. Absent and
    unparseable slots are reported per-slot and are never treated as
    matched evidence.
    """

    harness: str
    semantics: ReviewerModelSemantics
    materialized_drift: bool
    slots: tuple[ReviewerModelSlot, ReviewerModelSlot]
    family_id: str
    instance_id: str
    resolved_root: Path


def _validate_selected_models(models: tuple[str | None, str | None]) -> None:
    """Enforce the existing config identifier rules on selected models.

    Mirrors ``HarnessSettings.model_preferences`` and
    ``AgentModelDeclaration`` validation (non-empty, no surrounding or
    internal whitespace, no control characters). Live configs already pass
    these loaders; this guards injected configurations at the same rules
    without inventing a catalog or normalizing case.
    """
    for model in models:
        if model is None:
            continue
        if (
            not isinstance(model, str)
            or not model
            or model != model.strip()
            or any(character.isspace() for character in model)
            or any(ord(character) < 32 or ord(character) == 127 for character in model)
        ):
            raise ReviewerModelResolutionError(
                "Resolved reviewer model is not a valid model identifier"
            )


def resolve_reviewer_models(
    request: ResolveReviewerModelsRequest,
    *,
    global_config: GlobalConfig | None = None,
    global_config_path: Path | None = None,
) -> ResolveReviewerModelsResult:
    """Resolve the reviewer pair live for the exact local instance.

    Resolution happens before any drift assessment; an invalid nearest
    instance marker fails closed in ``resolve_local_instance``. Central
    registration is not consulted or required.
    """
    instance = resolve_local_instance(request.directory)
    root = instance.directory
    config = global_config
    if config is None:
        config = load_global_config(global_config_path)
    harness = selected_project_harness(instance.metadata.harnesses)
    project_models = tuple(
        declaration.model
        for declaration in instance.metadata.agents
        if declaration.agent == harness
    )
    installation_models = tuple(config.harness.model_preferences)
    try:
        resolution = resolve_reviewer_model_assignment(
            project_models, installation_models
        )
    except ValueError as exc:
        raise ReviewerModelResolutionError(str(exc)) from exc
    _validate_selected_models(resolution.models)
    materialized = assess_materialized_models(root, harness, resolution.models)
    slots = tuple(
        ReviewerModelSlot(
            agent_id=agent_id,
            model=model,
            source=resolution.source,
            materialized_model=evidence.model,
            materialized_status=evidence.status,
        )
        for agent_id, model, evidence in zip(
            REVIEWER_AGENT_IDS, resolution.models, materialized, strict=True
        )
    )
    # slots is exactly two by construction (REVIEWER_AGENT_IDS has two and
    # the strict zip above enforces the two-model resolution tuple).
    return ResolveReviewerModelsResult(
        harness=harness,
        semantics=resolution.semantics,
        materialized_drift=any(slot.materialized_status == "drifted" for slot in slots),
        slots=(slots[0], slots[1]),
        family_id=instance.family_id,
        instance_id=instance.instance_id,
        resolved_root=root,
    )


__all__ = [
    "ResolveReviewerModelsResult",
    "ReviewerModelResolutionError",
    "ReviewerModelSlot",
    "resolve_reviewer_models",
]
