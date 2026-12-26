import tomllib
from pathlib import Path

import pytest
import yaml

from harpia.agents.materialization import plan_reviewer_materialization


@pytest.fixture(autouse=True)
def isolate_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HARPIA_DATA_DIR", raising=False)
    for name in (
        "HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME",
    ):
        monkeypatch.setenv(name, str(tmp_path / name))


@pytest.mark.parametrize("harness", ["OpenCode", "Codex", "Claude Code"])
def test_native_reviewer_definitions_do_not_embed_configured_models(
    tmp_path: Path, harness: str
) -> None:
    configured = plan_reviewer_materialization(
        tmp_path, harness, ("first", "second"), ("global",)
    )
    empty = plan_reviewer_materialization(tmp_path, harness)
    assert [item.content for item in configured.files] == [
        item.content for item in empty.files
    ]
    for item in configured.files:
        metadata = (
            tomllib.loads(item.content)
            if harness == "Codex"
            else yaml.safe_load(item.content.split("---", 2)[1])
        )
        assert "model" not in metadata


def test_developer_setup_asks_for_both_optional_reviewer_models(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalDevSetupInteraction,
    )

    answers = iter(("local-one", "local-two"))
    prompts = []

    def prompt(label: str, **kwargs: object) -> str:
        prompts.append(label)
        return next(answers)

    monkeypatch.setattr("typer.prompt", prompt)
    monkeypatch.setattr("typer.confirm", lambda *args, **kwargs: False)
    selected = TerminalDevSetupInteraction().choose_agents(
        "OpenCode", ["global-one"]
    )
    assert prompts == ["First reviewer model", "Second reviewer model"]
    assert [item.model for item in selected] == ["local-one", "local-two"]
    output = capsys.readouterr().out
    assert "local-one" in output and "local-two" in output
    assert "reviewer: local-one" in output
    assert "reviewer-2: local-two" in output
    assert "independent" not in output.lower()


def test_developer_assignment_uses_reviewer_section_and_redacts_credentials(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.dev_setup import (
        _echo_reviewer_assignment,
    )
    from harpia.agents.reviewer_models import resolve_reviewer_model_assignment

    _echo_reviewer_assignment(resolve_reviewer_model_assignment(
        ("https://user:secret@example.test/private",), ()
    ))
    output = capsys.readouterr().out
    assert "Reviewers" in output
    assert "reviewer:" in output and "reviewer-2:" in output
    assert "secret" not in output


@pytest.fixture
def isolated_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for name in ("HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME",
                 "XDG_STATE_HOME"):
        monkeypatch.setenv(name, str(tmp_path / name))
    config = tmp_path / "XDG_CONFIG_HOME/harpia/config.yml"
    config.parent.mkdir(parents=True)
    config.write_text(yaml.safe_dump({
        "schema_version": 1,
        "decider": {
            "provider": "none", "endpoint_url": None, "model": None,
            "compute_target": "unknown", "connect_timeout_seconds": 5,
            "request_timeout_seconds": 30,
        },
        "harness": {
            "detected": ["OpenCode"], "compatible": ["OpenCode"],
            "registered": ["OpenCode"], "model_preferences": ["global"],
        },
    }))
    root = tmp_path / "project"
    root.mkdir()
    monkeypatch.chdir(root)
    return root


def _make_checkout(root: Path) -> None:
    for directory in (".git", "src/harpia", "libraries/agents", "libraries/skills"):
        (root / directory).mkdir(parents=True)
    (root / "pyproject.toml").write_text('name = "harpia-framework"\n')
    for library in ("agents", "skills"):
        (root / f"libraries/{library}/registry.yml").write_text("schema_version: 1\n")


@pytest.mark.parametrize("workflow", ["init", "dev"])
def test_model_change_does_not_conflict_but_real_modification_does(
    isolated_project: Path, workflow: str,
) -> None:
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app
    from harpia.engine.requests import (
        ImplementStackRequest,
        ResolveReviewerModelsRequest,
    )
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.engine.use_cases.resolve_reviewer_models import resolve_reviewer_models
    from harpia.skills import ApprovedStackPlan

    root = isolated_project
    runner = CliRunner()
    if workflow == "dev":
        _make_checkout(root)
        command = ["dev", "setup"]
        answers = "local-one\nlocal-two\n"
    else:
        command = ["init"]
        answers = "\n".join(["demo", *[""] * 7, "y", "local-one", "local-two", ""])
    setup = runner.invoke(app, command, input=answers)
    assert setup.exit_code == 0, setup.output
    reviewer = root / ".opencode/agents/reviewer.md"
    before = reviewer.read_bytes()
    change = runner.invoke(app, ["models", "set", "--local", "new-one", "new-two"])
    assert change.exit_code == 0, change.output
    live = resolve_reviewer_models(ResolveReviewerModelsRequest(root))
    assert [slot.model for slot in live.slots] == ["new-one", "new-two"]
    assert not live.materialized_drift
    request = ImplementStackRequest(
        root, ApprovedStackPlan(technology_ids=("python",)), ("backend-developer",)
    )
    implement_stack(request)
    assert reviewer.read_bytes() == before
    repeated = implement_stack(request)
    assert reviewer in repeated.preserved_files
    reviewer.write_text("custom reviewer\n")
    metadata = (root / ".harpia/project.yml").read_bytes()
    with pytest.raises(ValueError, match="conflict"):
        implement_stack(request)
    assert reviewer.read_text() == "custom reviewer\n"
    assert (root / ".harpia/project.yml").read_bytes() == metadata


def test_repeated_developer_setup_reports_actual_global_fallback(
    isolated_project: Path,
) -> None:
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app

    root = isolated_project
    _make_checkout(root)
    runner = CliRunner()
    initial = runner.invoke(app, ["dev", "setup"], input="old-one\nold-two\n")
    assert initial.exit_code == 0, initial.output
    repeated = runner.invoke(app, ["dev", "setup"], input="\n\n")
    assert repeated.exit_code == 0, repeated.output
    after = repeated.output.split("Second reviewer model:", 1)[1]
    assert '["global", "global"]' in after
    assert '["old-one", "old-two"]' not in after
    assert "reviewer: global (source: installation)" in after


def test_custom_developer_interaction_still_receives_existing_local_suggestions(
    isolated_project: Path,
) -> None:
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app
    from harpia.config.project_config import AgentModelDeclaration
    from harpia.engine.requests import DevSetupRequest
    from harpia.engine.use_cases.dev_setup import dev_setup

    _make_checkout(isolated_project)
    result = CliRunner().invoke(
        app, ["dev", "setup"], input="old-one\nold-two\n"
    )
    assert result.exit_code == 0, result.output

    class Interaction:
        suggestions: list[str] = []

        def choose_agents(
            self, harness: str, configured_models: list[str]
        ) -> list[AgentModelDeclaration]:
            self.suggestions = configured_models
            return [
                AgentModelDeclaration(agent=harness, model=model)
                for model in configured_models
            ]

        def inform(self, message: str) -> None:
            pass

    interaction = Interaction()
    dev_setup(DevSetupRequest(isolated_project, interaction=interaction))  # type: ignore[arg-type]
    assert interaction.suggestions == ["old-one", "old-two"]
    metadata = yaml.safe_load(
        (isolated_project / ".harpia/project.yml").read_text()
    )
    assert [item["model"] for item in metadata["agents"]] == ["old-one", "old-two"]


@pytest.mark.parametrize(
    ("global_models", "answers", "local", "resolved"),
    [
        ([], "\n\n", [], [None, None]),
        (["g1", "g2"], "\n\n", [], ["g1", "g2"]),
        (["g1", "g2"], "a\n\n", ["a"], ["a", "a"]),
        (["g1"], "\nb\n", ["b"], ["b", "b"]),
        (["g1"], "a\nb\n", ["a", "b"], ["a", "b"]),
    ],
)
def test_developer_setup_model_matrix(
    isolated_project: Path, global_models: list[str], answers: str,
    local: list[str], resolved: list[str | None],
) -> None:
    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app
    from harpia.engine.requests import ResolveReviewerModelsRequest
    from harpia.engine.use_cases.resolve_reviewer_models import resolve_reviewer_models

    root = isolated_project
    config = root.parent / "XDG_CONFIG_HOME/harpia/config.yml"
    global_config = yaml.safe_load(config.read_text())
    global_config["harness"]["model_preferences"] = global_models
    config.write_text(yaml.safe_dump(global_config))
    global_before = config.read_bytes()
    _make_checkout(root)
    result = CliRunner().invoke(app, ["dev", "setup"], input=answers)
    assert result.exit_code == 0, result.output
    assert "Developer setup" in result.output
    assert "First reviewer model:" in result.output
    assert "Second reviewer model:" in result.output
    assert [item["model"] for item in yaml.safe_load(
        (root / ".harpia/project.yml").read_text()
    )["agents"]] == local
    live = resolve_reviewer_models(ResolveReviewerModelsRequest(root))
    assert [slot.model for slot in live.slots] == resolved
    for index, slot in enumerate(live.slots):
        assert f"{slot.agent_id}: {resolved[index] or 'none'} " in result.output
    assert config.read_bytes() == global_before


def test_developer_preview_has_standard_heading_and_json_stays_machine_readable(
    isolated_project: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    import json

    from typer.testing import CliRunner

    from harpia.adapters.cli.app import app

    root = isolated_project
    _make_checkout(root)
    monkeypatch.setenv("FORCE_COLOR", "1")
    runner = CliRunner()
    human = runner.invoke(app, ["dev", "setup", "--check"])
    machine = runner.invoke(app, ["dev", "setup", "--check", "--json"])
    assert human.exit_code == 0, human.output
    assert machine.exit_code == 0, machine.output
    assert "Developer setup" in human.output
    assert "\x1b[" not in human.output
    assert json.loads(machine.stdout)["classification"] == "absent"
    assert not (root / ".harpia").exists()


def test_init_policy_summary_has_standard_heading_without_empty_value(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )
    from harpia.config.project_config import ProjectPolicy

    monkeypatch.setattr("typer.confirm", lambda *args, **kwargs: True)
    assert TerminalInitInteraction().confirm_policy(
        ProjectPolicy.free_with_git_restrictions()
    )
    output = capsys.readouterr().out
    assert "Project" in output
    assert "Selected repository policy:" not in output
    assert "filesystem_outside_read:" in output
