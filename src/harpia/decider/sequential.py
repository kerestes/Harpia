"""Reusable sequential execution over the declarative question catalog."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from harpia.catalog.loader import resolve_question_options
from harpia.catalog.models import Catalog

from .ollaya_client import ChoiceDecision, Decision, NoulDecision, ScoreDecision
from .service import DecisionQuestion, DecisionService


@dataclass(frozen=True)
class ContextualSelections:
    selected_backend_language: str | None = None
    selected_database_data_model: str | None = None


@dataclass(frozen=True)
class SequentialAnswer:
    question_id: str
    decision: Decision
    candidate_id: str | None = None

    def state_value(self) -> dict[str, Any]:
        if isinstance(self.decision, ChoiceDecision):
            value: Any = {"type": "choice", "choice": self.decision.choice}
        elif isinstance(self.decision, ScoreDecision):
            value = {"type": "score", "score": self.decision.score}
        elif isinstance(self.decision, NoulDecision):
            value = {"type": "noul", "noul": self.decision.noul}
        else:
            raise TypeError("unknown decision type")
        result: dict[str, Any] = {"question_id": self.question_id, "answer": value}
        if self.candidate_id is not None:
            result["candidate_id"] = self.candidate_id
        return result


@dataclass(frozen=True)
class SequentialResult:
    answers: tuple[SequentialAnswer, ...]


@dataclass
class SequentialExecutor:
    catalog: Catalog
    service: DecisionService
    contextual: ContextualSelections = field(default_factory=ContextualSelections)

    def run(self, project_description: str) -> SequentialResult:
        return self.run_questions(project_description)

    def run_questions(
        self,
        project_description: str,
        question_ids: set[str] | None = None,
        prior_answers: tuple[SequentialAnswer, ...] = (),
    ) -> SequentialResult:
        # The description is sent to the classifier only as the initial context;
        # prior state contains structured answers and never raw responses.
        answers: list[SequentialAnswer] = list(prior_answers)
        for question in sorted(
            (
                item
                for item in self.catalog.questions.questions
                if question_ids is None or item.id in question_ids
            ),
            key=lambda item: item.order,
        ):
            options = resolve_question_options(
                self.catalog,
                question.id,
                selected_backend_language=self.contextual.selected_backend_language,
                selected_database_data_model=self.contextual.selected_database_data_model,
            )
            rendered = [self._option(option) for option in options]
            decision = self.service.answer(
                DecisionQuestion(
                    prompt=question.prompt, response=question.response, options=rendered
                ),
                json.dumps(
                    {
                        "project_description": project_description,
                        "prior_answers": [answer.state_value() for answer in answers],
                    },
                    separators=(",", ":"),
                ),
            )
            item = SequentialAnswer(question.id, decision)
            answers.append(item)
        return SequentialResult(tuple(answers))

    def score_candidates(
        self,
        project_description: str,
        question_id: str,
        candidates: list[Any],
        prior_answers: tuple[SequentialAnswer, ...] = (),
    ) -> SequentialResult:
        """Score each catalog candidate in its own semantic score request."""
        question = next(
            (
                item
                for item in self.catalog.questions.questions
                if item.id == question_id
            ),
            None,
        )
        if question is None:
            raise ValueError(f"Unknown question {question_id!r}")
        answers = list(prior_answers)
        for candidate in candidates:
            rendered = self._option(candidate)
            options = [
                {
                    "id": "poor-fit",
                    "label": "Poor fit",
                    "description": "The candidate is a poor fit for this project.",
                },
                {
                    "id": "strong-fit",
                    "label": "Strong fit",
                    "description": "The candidate is a strong fit for this project.",
                },
            ]
            prompt = (
                f"{question.prompt}\nCandidate: {rendered['label']} "
                f"({rendered['id']})\n{rendered['description']}"
            )
            decision = self.service.answer(
                DecisionQuestion(prompt=prompt, response="score", options=options),
                json.dumps(
                    {
                        "project_description": project_description,
                        "prior_answers": [answer.state_value() for answer in answers],
                    },
                    separators=(",", ":"),
                ),
            )
            item = SequentialAnswer(question_id, decision, rendered["id"])
            answers.append(item)
        return SequentialResult(tuple(answers))

    @staticmethod
    def _option(option: Any) -> dict[str, str]:
        identifier = getattr(option, "id", None)
        label = getattr(option, "label", None)
        description = getattr(option, "description", None)
        if not isinstance(identifier, str) or not isinstance(label, str):
            raise TypeError("catalog option lacks id and label")
        if not isinstance(description, str):
            description = label
        return {"id": identifier, "label": label, "description": description}
