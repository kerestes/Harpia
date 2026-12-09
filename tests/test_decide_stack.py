from pathlib import Path
from typing import Any

import pytest

from harpia.catalog.loader import load_catalog
from harpia.config.global_config import GlobalConfig
from harpia.config.project_config import ProjectConfig
from harpia.config.project_origin import LocalInstance
from harpia.decider.factory import DecisionUnavailableError
from harpia.decider.ollaya_client import ChoiceDecision, Decision
from harpia.decider.service import DecisionService
from harpia.engine.requests import DecideStackRequest
from harpia.engine.use_cases.decide_stack import decide_stack


def _instance(tmp_path: Path) -> LocalInstance:
    metadata = ProjectConfig.model_validate(
        {
            "schema_version": 2,
            "identity": {
                "family_id": "fam_0123456789abcdef0123456789abcdef",
                "family_name": "synthetic",
                "instance_id": "inst_0123456789abcdef0123456789abcdef",
                "created_at": "2026-01-01T12:00:00Z",
                "derived_from_instance_id": None,
            },
            "project": {"name": "synthetic"},
            "stack": {"id": None, "catalog_version": None},
            "harnesses": [],
            "libraries": {"agents_version": None, "skills_version": None},
        }
    )
    return LocalInstance(tmp_path, metadata)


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
    instance = _instance(tmp_path)
    fake = FakeService()
    result = decide_stack(
        DecideStackRequest(tmp_path, "a project description"),
        catalog=load_catalog(),
        instance=instance,
        service=DecisionService(fake),
    )
    assert result.instance is instance
    assert result.instance.identity.created_at == "2026-01-01T12:00:00Z"
    assert result.instance.identity.derived_from_instance_id is None
    assert not hasattr(result.instance.identity, "instance_role")
    assert len(result.backend_languages) > 1
    score_calls = [call for call in fake.calls if call["response_type"] == "score"]
    assert len(score_calls) >= len(result.backend_languages)
    assert all(
        [option["id"] for option in call["options"]] == ["poor-fit", "strong-fit"]
        for call in score_calls
    )
    assert all("Candidate:" in call["question"] for call in score_calls)
    assert {
        answer.candidate_id for answer in result.evidence if answer.candidate_id
    } >= {item.id for item in result.backend_languages}
    assert result.evidence
    assert len(result.primary_databases) > 1
    assert list(tmp_path.iterdir()) == []


def test_noul_decisions_are_explicitly_unresolved(tmp_path: Path) -> None:
    from harpia.decider.ollaya_client import NoulDecision

    class NoulService:
        def decide(self, **_: Any) -> Decision:
            return NoulDecision(model="fake", probabilities={}, noul=0.5)

    instance = _instance(tmp_path)
    result = decide_stack(
        DecideStackRequest(tmp_path, "a project description"),
        catalog=load_catalog(),
        instance=instance,
        service=DecisionService(NoulService()),
    )
    assert result.missing_information
    assert result.next_questions
    assert any("unresolved" in question for question in result.next_questions)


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
    instance = _instance(tmp_path)
    with pytest.raises(CatalogValidationError, match="catalog unavailable"):
        decide_stack(
            DecideStackRequest(tmp_path, "description"), instance=instance
        )


def test_decider_failure_propagates_from_use_case(tmp_path: Path) -> None:
    class FailingService:
        def decide(self, **_: Any) -> Decision:
            raise RuntimeError("decider unavailable")

    instance = _instance(tmp_path)
    with pytest.raises(RuntimeError, match="decider unavailable"):
        decide_stack(
            DecideStackRequest(tmp_path, "description"),
            catalog=load_catalog(),
            instance=instance,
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
        harness={"name": "OpenCode", "model_preferences": []},
    )
    instance = _instance(tmp_path)

    with pytest.raises(DecisionUnavailableError):
        decide_stack(
            DecideStackRequest(tmp_path, "description"),
            catalog=load_catalog(),
            instance=instance,
            global_config=config,
        )
