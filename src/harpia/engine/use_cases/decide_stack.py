"""Catalog-backed, read-only stack decision use case."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from harpia.catalog.loader import load_catalog
from harpia.catalog.models import Catalog
from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.config.project_origin import ProjectOrigin, resolve_project_origin
from harpia.decider.ollaya_client import (
    ChoiceDecision,
    Decision,
    NoulDecision,
    OllayaClient,
    OllayaConfig,
    ScoreDecision,
)
from harpia.decider.sequential import (
    ContextualSelections,
    SequentialAnswer,
    SequentialExecutor,
)
from harpia.decider.service import DecisionService
from harpia.engine.requests import DecideStackRequest


@dataclass(frozen=True)
class TechnologyProposal:
    id: str
    label: str
    selection_kind: str = "technology"
    score: float | None = None


@dataclass(frozen=True)
class DecideStackResult:
    origin: ProjectOrigin
    backend_languages: tuple[TechnologyProposal, ...] = ()
    backend_frameworks: tuple[TechnologyProposal, ...] = ()
    frontend_modes: tuple[TechnologyProposal, ...] = ()
    frontend_technologies: tuple[TechnologyProposal, ...] = ()
    data_models: tuple[TechnologyProposal, ...] = ()
    primary_databases: tuple[TechnologyProposal, ...] = ()
    auxiliary_stores: tuple[TechnologyProposal, ...] = ()
    evidence: tuple[SequentialAnswer, ...] = ()
    missing_information: tuple[str, ...] = ()
    assumptions: tuple[str, ...] = ()
    next_questions: tuple[str, ...] = ()


class DecideStackError(ValueError):
    """The decision cannot be completed with the available trusted inputs."""


def _proposal(item: Any, score: float | None = None) -> TechnologyProposal:
    return TechnologyProposal(
        item.id, item.label, getattr(item, "selection_kind", "technology"), score
    )


def _options(items: list[Any], decision: Decision) -> tuple[TechnologyProposal, ...]:
    if isinstance(decision, ChoiceDecision):
        selected = [item for item in items if item.id == decision.choice]
        return tuple(_proposal(item) for item in selected)
    if isinstance(decision, ScoreDecision):
        return tuple(_proposal(item, decision.score) for item in items)
    return ()


def _service(
    global_config: GlobalConfig | None, service: DecisionService | None
) -> DecisionService:
    if service is not None:
        return service
    if global_config is None:
        raise DecideStackError("Global decider configuration is required")
    settings = global_config.decider
    return DecisionService(
        OllayaClient(
            OllayaConfig(
                settings.endpoint_url, settings.model, settings.request_timeout_seconds
            )
        )
    )


def decide_stack(
    request: DecideStackRequest,
    *,
    catalog: Catalog | None = None,
    origin: ProjectOrigin | None = None,
    global_config: GlobalConfig | None = None,
    service: DecisionService | None = None,
) -> DecideStackResult:
    if not request.project_description.strip():
        raise DecideStackError("Project description must not be blank")
    resolved_origin = origin or resolve_project_origin(request.project_directory)
    loaded_catalog = catalog or load_catalog()
    config = (
        global_config
        if global_config is not None or service is not None
        else load_global_config()
    )
    executor = SequentialExecutor(loaded_catalog, _service(config, service))
    answers: tuple[SequentialAnswer, ...] = ()
    missing: list[str] = []
    assumptions: list[str] = []
    next_questions: list[str] = []

    def record_unresolved(items: tuple[SequentialAnswer, ...]) -> None:
        for answer in items:
            if isinstance(answer.decision, NoulDecision):
                question = answer.question_id.replace("_", " ")
                prompt = f"Clarify the unresolved decision for {question}."
                if prompt not in next_questions:
                    next_questions.append(prompt)
    facts = {
        "project_domain",
        "primary_interface",
        "application_shape",
        "processing_profile",
    }
    result = executor.run_questions(request.project_description, facts, answers)
    answers = result.answers
    record_unresolved(answers)

    def run(
        ids: set[str], *, language: str | None = None, model: str | None = None
    ) -> tuple[SequentialAnswer, ...]:
        nonlocal answers
        contextual = SequentialExecutor(
            loaded_catalog,
            _service(config, service),
            ContextualSelections(language, model),
        )
        before = len(answers)
        answers = (
            answers
            + contextual.run_questions(
                request.project_description, ids, answers
            ).answers[before:]
        )
        record_unresolved(answers[before:])
        return answers

    def score(
        question_id: str,
        candidates: list[Any],
        *,
        language: str | None = None,
        model: str | None = None,
    ) -> tuple[SequentialAnswer, ...]:
        nonlocal answers
        contextual = SequentialExecutor(
            loaded_catalog,
            _service(config, service),
            ContextualSelections(language, model),
        )
        before = len(answers)
        result = contextual.score_candidates(
            request.project_description, question_id, candidates, answers
        )
        answers = result.answers
        record_unresolved(answers[before:])
        return answers

    language_items = loaded_catalog.technologies.backend_languages
    score("backend_language", list(language_items))
    backend_languages = tuple(
        _proposal(
            item,
            answer.decision.score
            if isinstance(answer.decision, ScoreDecision)
            else None,
        )
        for answer in answers[-len(language_items) :]
        for item in language_items
        if answer.candidate_id == item.id and isinstance(answer.decision, ScoreDecision)
    )
    if not backend_languages:
        missing.append("backend language")
    framework_answers: list[SequentialAnswer] = []
    for language in backend_languages:
        before = len(answers)
        score(
            "backend_framework",
            list(
                next(
                    item for item in language_items if item.id == language.id
                ).frameworks
            ),
            language=language.id,
        )
        framework_answers.extend(answers[before:])
    framework_items = {
        f.id: f for language in language_items for f in language.frameworks
    }
    backend_frameworks = tuple(
        _proposal(framework_items[answer.candidate_id], answer.decision.score)
        for answer in framework_answers
        if answer.candidate_id in framework_items
        and isinstance(answer.decision, ScoreDecision)
    )

    run({"frontend_rendering_mode", "frontend_technology"})
    frontend_modes = _options(
        loaded_catalog.technologies.frontend.rendering_modes, answers[-2].decision
    )
    frontend_technologies = _options(
        loaded_catalog.technologies.frontend.technologies, answers[-1].decision
    )
    if not frontend_modes:
        missing.append("frontend rendering mode")
    if not frontend_technologies:
        missing.append("frontend technology")
    model_items = loaded_catalog.technologies.databases.data_models
    before_models = len(answers)
    score("primary_database_model", list(model_items))
    model_answers = answers[before_models:]
    data_models = tuple(
        _proposal(item, answer.decision.score)
        for answer in model_answers
        for item in model_items
        if answer.candidate_id == item.id and isinstance(answer.decision, ScoreDecision)
    )
    if not data_models:
        missing.append("primary data model")
    databases: list[TechnologyProposal] = []
    for model in data_models:
        if model.selection_kind == "selection_sentinel":
            continue
        concrete = next(
            (
                m
                for m in loaded_catalog.technologies.databases.data_models
                if m.id == model.id
            ),
            None,
        )
        if concrete and concrete.auto_select and len(concrete.concrete_databases) == 1:
            databases.extend(
                _proposal(db)
                for db in loaded_catalog.technologies.databases.primary
                if db.id in concrete.concrete_databases
            )
        else:
            database_items = [
                db
                for db in loaded_catalog.technologies.databases.primary
                if db.category == model.id
            ]
            before_databases = len(answers)
            score("primary_database", database_items, model=model.id)
            databases.extend(
                _proposal(item, answer.decision.score)
                for answer in answers[before_databases:]
                for item in database_items
                if answer.candidate_id == item.id
                and isinstance(answer.decision, ScoreDecision)
            )
    if any(m.id == "no-primary-database" for m in data_models):
        assumptions.append("No primary database was explicitly selected.")
    run({"auxiliary_store"})
    auxiliary = _options(
        loaded_catalog.technologies.databases.auxiliary, answers[-1].decision
    )
    if not auxiliary:
        missing.append("auxiliary store")
    return DecideStackResult(
        resolved_origin,
        backend_languages,
        backend_frameworks,
        frontend_modes,
        frontend_technologies,
        tuple(data_models),
        tuple(databases),
        auxiliary,
        answers,
        tuple(sorted(set(missing))),
        tuple(assumptions),
        tuple(next_questions),
    )
