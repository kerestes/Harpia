"""Catalog-backed, read-only stack decision use case."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from harpia.catalog.loader import (
    entities_by_category,
    incoming_entities,
    load_catalog,
    resolve_question_options,
)
from harpia.catalog.models import Catalog
from harpia.config.global_config import GlobalConfig, load_global_config
from harpia.decider.contracts import (
    ChoiceDecision,
    Decision,
    NoulDecision,
    ScoreDecision,
)
from harpia.decider.factory import create_decision_service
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
    score: float | None = None


@dataclass(frozen=True)
class DecideStackResult:
    backend_languages: tuple[TechnologyProposal, ...] = ()
    backend_frameworks: tuple[TechnologyProposal, ...] = ()
    frontend_modes: tuple[TechnologyProposal, ...] = ()
    frontend_technologies: tuple[TechnologyProposal, ...] = ()
    primary_databases: tuple[TechnologyProposal, ...] = ()
    auxiliary_stores: tuple[TechnologyProposal, ...] = ()
    evidence: tuple[SequentialAnswer, ...] = ()
    missing_information: tuple[str, ...] = ()
    next_questions: tuple[str, ...] = ()


class DecideStackError(ValueError):
    """The decision cannot be completed with the available trusted inputs."""


def _proposal(item: Any, score: float | None = None) -> TechnologyProposal:
    return TechnologyProposal(item.id, item.label, score)


def _options(items: Any, decision: Decision | None) -> tuple[TechnologyProposal, ...]:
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
    return create_decision_service(global_config)


def _by_question(
    answers: tuple[SequentialAnswer, ...], question_id: str
) -> SequentialAnswer | None:
    return next(
        (answer for answer in answers if answer.question_id == question_id), None
    )


def decide_stack(
    request: DecideStackRequest,
    *,
    catalog: Catalog | None = None,
    global_config: GlobalConfig | None = None,
    service: DecisionService | None = None,
) -> DecideStackResult:
    if not request.description.strip():
        raise DecideStackError("Project description must not be blank")
    loaded_catalog = catalog or load_catalog()
    config = (
        global_config
        if global_config is not None or service is not None
        else load_global_config()
    )
    executor = SequentialExecutor(loaded_catalog, _service(config, service))
    answers: tuple[SequentialAnswer, ...] = ()
    missing: list[str] = []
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
    result = executor.run_questions(request.description, facts, answers)
    answers = result.answers
    record_unresolved(answers)

    def run(ids: set[str]) -> tuple[SequentialAnswer, ...]:
        nonlocal answers
        before = len(answers)
        answers = answers + executor.run_questions(
            request.description, ids, answers
        ).answers[before:]
        segment = answers[before:]
        record_unresolved(segment)
        return segment

    def score(
        question_id: str,
        candidates: list[Any],
        *,
        language: str | None = None,
    ) -> tuple[SequentialAnswer, ...]:
        nonlocal answers
        contextual = SequentialExecutor(
            loaded_catalog,
            _service(config, service),
            ContextualSelections(language),
        )
        before = len(answers)
        result = contextual.score_candidates(
            request.description, question_id, candidates, answers
        )
        answers = result.answers
        segment = answers[before:]
        record_unresolved(segment)
        return segment

    def scored_proposals(
        segment: tuple[SequentialAnswer, ...], candidates: list[Any]
    ) -> tuple[TechnologyProposal, ...]:
        by_id = {item.id: item for item in candidates}
        return tuple(
            _proposal(by_id[answer.candidate_id], answer.decision.score)
            for answer in segment
            if answer.candidate_id in by_id
            and isinstance(answer.decision, ScoreDecision)
        )

    language_items = list(entities_by_category(loaded_catalog, "language"))
    language_segment = score("backend_language", language_items)
    backend_languages = scored_proposals(language_segment, language_items)
    if not backend_languages:
        missing.append("backend language")

    framework_items = list(entities_by_category(loaded_catalog, "framework"))
    framework_candidates = {item.id: item for item in framework_items}
    backend_frameworks: list[TechnologyProposal] = []
    for language in backend_languages:
        candidates = list(
            incoming_entities(loaded_catalog, language.id, "implemented_under")
        )
        segment = score("backend_framework", candidates, language=language.id)
        backend_frameworks.extend(
            _proposal(framework_candidates[answer.candidate_id], answer.decision.score)
            for answer in segment
            if answer.candidate_id in framework_candidates
            and isinstance(answer.decision, ScoreDecision)
        )

    frontend_segment = run({"frontend_rendering_mode", "frontend_technology"})
    mode_answer = _by_question(frontend_segment, "frontend_rendering_mode")
    frontend_modes = _options(
        resolve_question_options(loaded_catalog, "frontend_rendering_mode"),
        mode_answer.decision if mode_answer is not None else None,
    )
    technology_answer = _by_question(frontend_segment, "frontend_technology")
    frontend_technologies = _options(
        entities_by_category(loaded_catalog, "frontend_technology"),
        technology_answer.decision if technology_answer is not None else None,
    )
    if not frontend_modes:
        missing.append("frontend rendering mode")
    if not frontend_technologies:
        missing.append("frontend technology")

    database_items = list(entities_by_category(loaded_catalog, "primary_database"))
    database_segment = score("primary_database", database_items)
    databases = scored_proposals(database_segment, database_items)
    if not databases:
        missing.append("primary database")

    auxiliary_segment = run({"auxiliary_store"})
    auxiliary_answer = _by_question(auxiliary_segment, "auxiliary_store")
    auxiliary = _options(
        entities_by_category(loaded_catalog, "auxiliary_store"),
        auxiliary_answer.decision if auxiliary_answer is not None else None,
    )
    if not auxiliary:
        missing.append("auxiliary store")

    return DecideStackResult(
        backend_languages=backend_languages,
        backend_frameworks=tuple(backend_frameworks),
        frontend_modes=frontend_modes,
        frontend_technologies=frontend_technologies,
        primary_databases=tuple(databases),
        auxiliary_stores=auxiliary,
        evidence=answers,
        missing_information=tuple(sorted(set(missing))),
        next_questions=tuple(next_questions),
    )
