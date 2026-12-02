from typing import Any

from harpia.catalog.loader import load_catalog
from harpia.decider.ollaya_client import ChoiceDecision
from harpia.decider.sequential import ContextualSelections, SequentialExecutor
from harpia.decider.service import DecisionService


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def decide(self, **kwargs: Any) -> ChoiceDecision:
        self.calls.append(kwargs)
        return ChoiceDecision(
            model="fake", choice=kwargs["options"][0]["id"], probabilities={"x": 1.0}
        )


def test_sequential_executor_renders_catalog_and_structured_prior_answers() -> None:
    fake = FakeClient()
    result = SequentialExecutor(
        load_catalog(),
        DecisionService(fake),
        ContextualSelections("python", "relational_sql"),
    ).run("a private project description")
    assert result.answers
    import json

    first_state = json.loads(fake.calls[0]["state"])
    assert first_state == {
        "project_description": "a private project description",
        "prior_answers": [],
    }
    for call in fake.calls:
        assert (
            json.loads(call["state"])["project_description"]
            == "a private project description"
        )
    assert (
        json.loads(fake.calls[1]["state"])["prior_answers"][0]["question_id"]
        == "project_domain"
    )
    framework_call = next(
        call
        for call in fake.calls
        if call["question"]
        == "Which backend framework candidates fit the selected language?"
    )
    assert {item["id"] for item in framework_call["options"]} >= {
        "django",
        "no-framework",
    }
    assert all(
        "question_id" in entry
        for call in fake.calls
        for entry in json.loads(call["state"])["prior_answers"]
    )
