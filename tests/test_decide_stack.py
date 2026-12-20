from pathlib import Path
from typing import Any

import pytest

from harpia.catalog.loader import load_catalog
from harpia.config.global_config import GlobalConfig
from harpia.decider.factory import DecisionUnavailableError
from harpia.decider.ollaya_client import ChoiceDecision, Decision
from harpia.decider.service import DecisionService
from harpia.engine.requests import DecideStackRequest
from harpia.engine.use_cases.decide_stack import decide_stack


def test_decide_stack_request_carries_no_project_directory() -> None:
    from dataclasses import fields

    assert [field.name for field in fields(DecideStackRequest)] == ["description"]


class FakeService:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def decide(self, **kwargs: Any) -> Decision:
        self.calls.append(kwargs)
        if kwargs["response_type"] == "score":
            from harpia.decider.ollaya_client import ScoreDecision

            return ScoreDecision(model="fake", probabilities={"fit": 1.0}, score=0.5)
        return ChoiceDecision(
            model="fake", probabilities={"fit": 1.0}, choice=kwargs["options"][0]["id"]
        )


def test_decide_stack_preserves_catalog_candidates_without_writes(
    tmp_path: Path,
) -> None:
    fake = FakeService()
    result = decide_stack(
        DecideStackRequest("a project description"),
        catalog=load_catalog(),
        service=DecisionService(fake),
    )
    assert not hasattr(result, "instance")
    assert not hasattr(result, "origin")
    assert len(result.backend_languages) > 1
    score_calls = [call for call in fake.calls if call["response_type"] == "score"]
    assert len(score_calls) >= len(result.backend_languages)
    assert all(
        [option["id"] for option in call["options"]] == ["poor-fit", "strong-fit"]
        for call in score_calls
    )
    assert all("Candidate:" in call["question"] for call in score_calls)

    def _score_candidate_id(call: dict[str, Any]) -> str:
        candidate_line = call["question"].splitlines()[1]
        return candidate_line.rsplit("(", 1)[1].rstrip(")")

    language_candidate_ids = [
        _score_candidate_id(call)
        for call in score_calls
        if call["question"].startswith(
            "Which backend language candidates fit the application?"
        )
    ]
    framework_candidate_ids = [
        _score_candidate_id(call)
        for call in score_calls
        if call["question"].startswith(
            "Which backend framework candidates fit the selected language?"
        )
    ]
    expected_framework_segments = [
        ("java", ["spring-boot"]),
        ("kotlin", ["spring-boot", "ktor"]),
        ("csharp", ["aspnet-core-mvc"]),
        ("python", ["django", "fastapi"]),
        ("javascript", ["express"]),
        ("typescript", ["express"]),
        ("php", ["symfony", "laravel"]),
        ("go", []),
        ("rust", ["axum"]),
    ]
    assert language_candidate_ids == [
        language for language, _ in expected_framework_segments
    ]
    offset = 0
    for language, expected_ids in expected_framework_segments:
        segment = framework_candidate_ids[offset : offset + len(expected_ids)]
        assert segment == expected_ids, f"frameworks scored for {language}"
        offset += len(expected_ids)
    assert offset == len(framework_candidate_ids)
    assert {
        answer.candidate_id for answer in result.evidence if answer.candidate_id
    } >= {item.id for item in result.backend_languages}
    assert result.evidence
    assert len(result.storage_technologies) > 1
    assert {item.id for item in result.storage_technologies} == {
        "postgresql",
        "sqlite",
        "mongodb",
        "mysql",
        "redis",
    }
    assert not hasattr(result, "data_models")
    assert not hasattr(result, "assumptions")
    assert all(
        not hasattr(item, "selection_kind")
        for item in result.backend_languages + result.storage_technologies
    )
    assert all(
        answer.question_id != "primary_database_model"
        for answer in result.evidence
    )
    assert {item.id for item in result.backend_frameworks} <= {
        "spring-boot",
        "ktor",
        "aspnet-core-mvc",
        "django",
        "fastapi",
        "axum",
        "express",
        "symfony",
        "laravel",
    }
    assert not hasattr(result, "frontend_modes")
    assert list(tmp_path.iterdir()) == []


def test_noul_decisions_are_explicitly_unresolved(tmp_path: Path) -> None:
    from harpia.decider.ollaya_client import NoulDecision

    class NoulService:
        def decide(self, **_: Any) -> Decision:
            return NoulDecision(model="fake", probabilities={}, noul=0.5)

    result = decide_stack(
        DecideStackRequest("a project description"),
        catalog=load_catalog(),
        service=DecisionService(NoulService()),
    )
    assert result.missing_information == (
        "backend language",
        "frontend technology",
        "storage",
    )
    assert result.next_questions
    assert any("unresolved" in question for question in result.next_questions)


def test_unresolved_storage_scoring_is_reported_missing() -> None:
    from harpia.decider.ollaya_client import NoulDecision

    class PrimaryDatabaseNoulService(FakeService):
        def decide(self, **kwargs: Any) -> Decision:
            if kwargs["response_type"] == "score" and kwargs["question"].startswith(
                "Which storage technology candidates fit the application?"
            ):
                return NoulDecision(model="fake", probabilities={}, noul=0.5)
            return super().decide(**kwargs)

    result = decide_stack(
        DecideStackRequest("a project description"),
        catalog=load_catalog(),
        service=DecisionService(PrimaryDatabaseNoulService()),
    )

    assert result.storage_technologies == ()
    assert "storage" in result.missing_information


def test_catalog_failure_propagates_from_use_case(
    tmp_path: Path, monkeypatch: Any
) -> None:
    import harpia.engine.use_cases.decide_stack as use_case
    from harpia.catalog.loader import CatalogValidationError

    monkeypatch.setattr(
        use_case, "load_catalog", lambda: (_ for _ in ()).throw(
            CatalogValidationError("catalog unavailable")
        )
    )
    with pytest.raises(CatalogValidationError, match="catalog unavailable"):
        decide_stack(DecideStackRequest("description"))


def test_decider_failure_propagates_from_use_case(tmp_path: Path) -> None:
    class FailingService:
        def decide(self, **_: Any) -> Decision:
            raise RuntimeError("decider unavailable")

    with pytest.raises(RuntimeError, match="decider unavailable"):
        decide_stack(
            DecideStackRequest("description"),
            catalog=load_catalog(),
            service=DecisionService(FailingService()),
        )


def test_decide_stack_fails_with_typed_unavailable_when_provider_is_none(
    tmp_path: Path,
) -> None:
    config = GlobalConfig(
        schema_version=1,
        decider={
            "provider": "none",
            "endpoint_url": None,
            "model": None,
            "connect_timeout_seconds": 5,
            "request_timeout_seconds": 120,
            "keep_alive": None,
            "compute_target": "unknown",
        },
        harness={"detected": ["OpenCode"], "compatible": ["OpenCode"],
                 "registered": ["OpenCode"], "model_preferences": []},
    )
    with pytest.raises(DecisionUnavailableError):
        decide_stack(
            DecideStackRequest("description"),
            catalog=load_catalog(),
            global_config=config,
        )
