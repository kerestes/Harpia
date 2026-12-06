"""Typed service boundary for one decider question."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol, cast

from .ollaya_client import Decision, MultiChoiceDecision

ChoiceOptions = Sequence[Mapping[str, str]] | Mapping[str, Sequence[Mapping[str, str]]]


@dataclass(frozen=True)
class DecisionQuestion:
    prompt: str
    response: str
    options: Sequence[Mapping[str, str]]


class DecisionClient(Protocol):
    def decide_many(
        self,
        *,
        questions: Mapping[str, str],
        options: Sequence[Mapping[str, str]]
        | Mapping[str, Sequence[Mapping[str, str]]],
        state: str,
    ) -> MultiChoiceDecision: ...

    def decide(
        self,
        *,
        question: str,
        response_type: str,
        options: Sequence[Mapping[str, str]],
        state: str,
    ) -> Decision: ...


class DecisionService:
    """Keep application question data independent from HTTP translation."""

    def __init__(self, client: DecisionClient) -> None:
        self.client = client

    def answer(self, question: DecisionQuestion, state: str) -> Decision:
        return self.client.decide(
            question=question.prompt,
            response_type=question.response,
            options=question.options,
            state=state,
        )

    def answer_many(
        self,
        questions: Mapping[str, str],
        options: Sequence[Mapping[str, str]]
        | Mapping[str, Sequence[Mapping[str, str]]],
        state: str,
    ) -> MultiChoiceDecision:
        """Answer a set of independently keyed typed choice questions."""
        decide_many = getattr(self.client, "decide_many", None)
        if decide_many is None:
            raise TypeError("decision client does not support batched choices")
        return cast(
            MultiChoiceDecision,
            decide_many(questions=questions, options=options, state=state),
        )
