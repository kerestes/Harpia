import json
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app


@pytest.fixture
def init_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> tuple[Path, Path]:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    root = tmp_path / "project"
    root.mkdir()
    monkeypatch.chdir(root)
    config = tmp_path / "config/harpia/config.yml"
    config.parent.mkdir(parents=True)
    config.write_text(yaml.safe_dump({
        "schema_version": 1,
        "decider": {"provider": "none", "endpoint_url": None, "model": None,
                    "compute_target": "unknown", "connect_timeout_seconds": 5,
                    "request_timeout_seconds": 120, "keep_alive": None},
        "harness": {"detected": ["OpenCode"], "compatible": ["OpenCode"],
                    "registered": ["OpenCode"], "model_preferences": ["global/model"]},
    }))
    return root, config


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [("", "", []), ("one", "", ["one"]), ("", "two", ["two"]),
     ("one", "two", ["one", "two"])],
)
def test_init_optional_models(
    init_environment: tuple[Path, Path], first: str, second: str, expected: list[str],
) -> None:
    root, config = init_environment
    before = config.read_bytes()
    answers = "\n".join(["demo", *[""] * 7, "y", first, second, ""])
    result = CliRunner().invoke(app, ["init"], input=answers)
    assert result.exit_code == 0, result.output
    data = yaml.safe_load((root / ".harpia/project.yml").read_text())
    assert [item["model"] for item in data["agents"]] == expected
    assert config.read_bytes() == before
    show = CliRunner().invoke(app, ["models", "show", "--json"])
    assert show.exit_code == 0, show.output
    slots = json.loads(show.stdout)["reviewers"]
    effective = expected or ["global/model"]
    assert [s["model"] for s in slots] == [effective[0], effective[-1]]
    assert "harness default" in result.output
    assert "shared by both reviewers" in result.output


def test_no_global_models_invalid_retry_and_non_tty(
    init_environment: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch,
) -> None:
    root, config = init_environment
    document = yaml.safe_load(config.read_text())
    document["harness"]["model_preferences"] = []
    config.write_text(yaml.safe_dump(document))
    before = config.read_bytes()
    monkeypatch.setenv("FORCE_COLOR", "1")
    result = CliRunner().invoke(
        app, ["init"], color=True,
        input="\n".join(["demo", *[""] * 7, "y", "bad model", "", "", ""]),
    )
    assert result.exit_code == 0, result.output
    assert "Invalid project-local model" in result.output
    assert "\x1b[" not in result.output
    assert config.read_bytes() == before
    assert yaml.safe_load((root / ".harpia/project.yml").read_text())["agents"] == []
    for name in ("reviewer", "reviewer-2"):
        assert "model:" not in (root / f".opencode/agents/{name}.md").read_text()
    show = CliRunner().invoke(app, ["models", "show", "--json"])
    assert show.exit_code == 0, show.output
    assert [slot["model"] for slot in json.loads(show.stdout)["reviewers"]] == [
        None, None
    ]


def test_model_prompt_cancellation_writes_no_project(
    init_environment: tuple[Path, Path],
) -> None:
    root, config = init_environment
    before = config.read_bytes()
    result = CliRunner().invoke(
        app, ["init"], input="\n".join(["demo", *[""] * 7, "y", ""])
    )
    assert result.exit_code != 0
    assert not (root / ".harpia").exists()
    assert config.read_bytes() == before


@pytest.mark.parametrize(
    ("suggestions", "first", "second", "summary"),
    [
        ([], "", "", "harness default"),
        (["global/one"], "", "", "global preferences"),
        (["global/one", "global/two"], "", "", "global preferences"),
        (["global/one"], "local/one", "", "shared by both reviewers"),
        (["global/one"], "", "local/one", "shared by both reviewers"),
        (["global/one", "global/two"], "local/one", "local/two", "assigned in order"),
        (["global/one"], "local/one", "local/one", "shared by both reviewers"),
    ],
)
def test_suggestions_and_choice_summary(
    init_environment: tuple[Path, Path], suggestions: list[str],
    first: str, second: str, summary: str,
) -> None:
    root, config = init_environment
    document = yaml.safe_load(config.read_text())
    document["harness"]["model_preferences"] = suggestions
    config.write_text(yaml.safe_dump(document))
    before = config.read_bytes()
    result = CliRunner().invoke(
        app, ["init"], input="\n".join(["demo", *[""] * 7, "y", first, second, ""])
    )
    assert result.exit_code == 0, result.output
    before_prompts, after_prompts = result.output.split("Second reviewer model:", 1)
    assert "Global suggestions" in before_prompts
    if not suggestions:
        assert "Global suggestions (informational only): []" in before_prompts
    for suggestion in suggestions:
        assert suggestion in before_prompts
    assert "Local reviewer choice:" in after_prompts
    assert summary in after_prompts
    for model in (first, second):
        if model:
            assert model in after_prompts
    assert [item["model"] for item in yaml.safe_load(
        (root / ".harpia/project.yml").read_text()
    )["agents"]] == [value for value in (first, second) if value]
    assert config.read_bytes() == before


def test_global_suggestion_url_is_redacted(
    init_environment: tuple[Path, Path],
) -> None:
    _, config = init_environment
    document = yaml.safe_load(config.read_text())
    document["harness"]["model_preferences"] = [
        "https://user:synthetic-secret@example.test/private?token=hidden"
    ]
    config.write_text(yaml.safe_dump(document))
    before = config.read_bytes()
    result = CliRunner().invoke(
        app, ["init"], input="\n".join(["demo", *[""] * 7, "y", "", "", ""])
    )
    assert result.exit_code == 0, result.output
    assert "https://example.test/[redacted]" in result.output
    assert (
        "synthetic-secret" not in result.output and "token=hidden" not in result.output
    )
    assert config.read_bytes() == before
