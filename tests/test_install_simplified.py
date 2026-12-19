from __future__ import annotations

from pathlib import Path

import pytest

from harpia.config.global_config import load_global_config, save_global_config
from harpia.install.cli import main
from harpia.install.continuation_state import ContinuationState
from harpia.install.contracts import InstallRequest
from harpia.install.finalization import finalize_local_installation
from harpia.install.flow import DryRunRequest, InstallerFlow


@pytest.fixture(autouse=True)
def isolate_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


def test_dry_run_help_describes_simplified_preview(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    output = capsys.readouterr().out
    assert "onboarding" not in output.lower()
    assert "undecided" in output


def test_preview_describes_simplified_installation(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["--dry-run"]) == 0
    output = capsys.readouterr().out
    assert "undecided" in output
    assert "Ollaya onboarding" not in output
    assert "model preferences" not in output


@pytest.mark.parametrize(
    "option", ["--endpoint", "--model", "--harness", "--preference"]
)
def test_preview_rejects_obsolete_options(option: str) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--dry-run", option, "example"])
    assert exc.value.code == 2


def test_install_request_rejects_obsolete_model_preferences(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        InstallRequest(tmp_path, tmp_path / "managed", model_preferences=())


def test_legacy_planner_does_not_claim_to_preview_installation() -> None:
    request = DryRunRequest(
        endpoint_url=None, model=None, harness="Codex", provider="none"
    )
    plan = InstallerFlow(system_name="Linux").plan(request, object())
    assert all("selected harness" not in action.lower() for action in plan.actions)
    assert all("installation path" not in action.lower() for action in plan.actions)
    assert any("not an installation preview" in action for action in plan.actions)


def test_fresh_finalization_uses_undecided(tmp_path: Path) -> None:
    state = ContinuationState(
        managed_root=tmp_path,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex",),
        compatible_harnesses=("Codex",),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="undecided",
    )
    finalize_local_installation(state, staging=True)
    config = load_global_config(tmp_path / "config.yml")
    assert config.decider.provider == "undecided"
    assert config.decider.endpoint_url is None
    assert config.decider.model is None


def test_finalization_preserves_existing_decider_and_preferences(
    tmp_path: Path,
) -> None:
    document = {
        "schema_version": 1,
        "decider": {
            "provider": "jev",
            "endpoint_url": "https://api.typesafe.ai",
            "model": "existing-model",
            "auth_reference": "custom-reference",
            "connect_timeout_seconds": 9,
            "request_timeout_seconds": 77,
            "keep_alive": "10m",
            "compute_target": "remote",
        },
        "harness": {
            "detected": ["Codex"],
            "compatible": ["Codex"],
            "registered": ["Codex"],
            "model_preferences": ["existing-reviewer"],
        },
    }
    save_global_config(document, tmp_path / "config.yml")
    state = ContinuationState(
        managed_root=tmp_path, endpoint_url=None, model=None,
        detected_harnesses=("OpenCode",), compatible_harnesses=("OpenCode",),
        model_preferences=(), compute_target="unknown", authorize_config=True,
        provider="undecided",
    )
    finalize_local_installation(state, staging=True)
    config = load_global_config(tmp_path / "config.yml")
    assert config.decider.model_dump() == load_global_config_from_document(document)
    assert config.harness.model_preferences == ["existing-reviewer"]
    assert config.harness.detected == ["OpenCode"]


def test_invalid_existing_configuration_is_not_replaced(tmp_path: Path) -> None:
    config = tmp_path / "config.yml"
    original = b"invalid: configuration\n"
    config.write_bytes(original)
    state = ContinuationState(
        managed_root=tmp_path,
        endpoint_url=None,
        model=None,
        detected_harnesses=("Codex",),
        compatible_harnesses=("Codex",),
        model_preferences=(),
        compute_target="unknown",
        authorize_config=True,
        provider="undecided",
    )
    with pytest.raises(ValueError):
        finalize_local_installation(state, staging=True)
    assert config.read_bytes() == original


def load_global_config_from_document(document: dict) -> dict:
    from harpia.config.global_config import GlobalConfig

    return GlobalConfig.model_validate(document).decider.model_dump()
