"""Typed service boundary for one decider question."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol

from .ollaya_client import Decision


@dataclass(frozen=True)
class DecisionQuestion:
    prompt: str
    response: str
    options: Sequence[Mapping[str, str]]


class DecisionClient(Protocol):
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
