import importlib
from dataclasses import replace
from pathlib import Path

import pytest
from typer.testing import CliRunner

from harpia import __version__
from harpia.adapters.cli.app import app


def test_uninstall_apply_command_is_registered(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config_home = tmp_path / "config"
    home = tmp_path / "home"

    monkeypatch.setenv("XDG_CONFIG_HOME", str(config_home))
    monkeypatch.setenv("HOME", str(home))

    result = CliRunner().invoke(app, ["uninstall", "--apply"])

    assert result.exit_code == 0
    assert "No Harpia ownership manifest" in result.stdout
    assert not config_home.exists() or not any(config_home.rglob("*"))


def test_version_command_prints_package_version() -> None:
    result = CliRunner().invoke(app, ["--version"])

    assert result.exit_code == 0
    assert result.stdout.strip() == __version__


def test_help_inventory_preserved() -> None:
    runner = CliRunner()

    for args in (
        ["--help"],
        ["dev", "--help"],
        ["dev", "setup", "--help"],
        ["init", "--help"],
        ["update", "--help"],
        ["uninstall", "--help"],
        ["worktree", "--help"],
        ["reconcile", "--help"],
        ["models", "--help"],
        ["models", "show", "--help"],
        ["models", "set", "--help"],
        ["models", "clear", "--help"],
    ):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, args

    version_result = runner.invoke(app, ["--version"])
    assert version_result.exit_code == 0
    assert version_result.stdout.strip() == __version__

    for args in (
        [],
        ["uninstall"],
        ["worktree"],
        ["no-such-command"],
    ):
        result = runner.invoke(app, args)
        assert result.exit_code == 2, args

    root_help = runner.invoke(app, ["--help"]).stdout
    for name in (
        "--version",
        "dev",
        "init",
        "update",
        "uninstall",
        "worktree",
        "reconcile",
        "models",
    ):
        assert name in root_help

    uninstall_help = runner.invoke(app, ["uninstall", "--help"]).stdout
    assert "--apply" in uninstall_help

    worktree_help = runner.invoke(app, ["worktree", "--help"]).stdout
    for name in ("--branch", "--mode", "--source", "--path", "--prepare"):
        assert name in worktree_help

    reconcile_help = runner.invoke(app, ["reconcile", "--help"]).stdout
    assert "--check" in reconcile_help
    assert "directory" in reconcile_help


GLOBAL_CONFIG = """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: decider:model
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  name: OpenCode
  model_preferences:
    - agent:model
"""


def test_init_cli_presents_complete_policy_and_rejects_before_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "durable" / "coordination-index.yml"
    global_config = tmp_path / "global.yml"
    global_config.write_text(GLOBAL_CONFIG, encoding="utf-8")

    cli_module = importlib.import_module(
        "harpia.adapters.cli.commands.project_lifecycle.init"
    )
    initialization_module = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    dispatch = cli_module.dispatch

    def dispatch_with_test_config(request):
        return dispatch(replace(request, global_config_path=global_config))

    monkeypatch.setattr(cli_module, "dispatch", dispatch_with_test_config)
    monkeypatch.setattr(
        initialization_module, "coordination_index_path", lambda: index_path
    )
    monkeypatch.chdir(target)

    result = CliRunner().invoke(
        app,
        ["init"],
        input="demo\napprove\napprove\napprove\ndeny\napprove\nallow\napprove\nn\n",
    )

    assert result.exit_code == 1
    for field, value in (
        ("preset", "free-with-git-restrictions"),
        ("filesystem_outside_read", "approve"),
        ("filesystem_outside_write", "approve"),
        ("shell", "allow"),
        ("git.inspection", "allow"),
        ("git.local_mutations", "approve"),
        ("git.remote_writes", "deny"),
        ("git.destructive", "approve"),
        ("git.worktree", "allow"),
        ("docker.inspection", "allow"),
        ("docker.builds_and_runs", "approve"),
        ("docker.privileged", "deny"),
        ("docker.host_mounts", "approve"),
        ("docker.destructive", "approve"),
        ("network", "approve"),
        ("secrets", "allow"),
        ("direct_agent_installation_access", "deny"),
        ("harness_mcp_startup", "allow"),
        ("subagent_spawning", "allow"),
        ("mcp_access", "allow"),
        ("unknown_operations", "approve"),
    ):
        assert f"- {field}: {value}" in result.stdout
    assert (
        "- direct_agent_installation_access: deny — direct agent installation access"
        in result.stdout
    )
    assert not (target / ".harpia").exists()
    assert not index_path.exists()
    assert not (managed / "runtime" / "projects.yml").exists()


def test_cli_start_logs_command_and_process_without_arguments(tmp_path, monkeypatch):
    import logging

    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path)
    monkeypatch.setattr(
        "harpia.logging.process_provenance",
        lambda: {"pid": 101, "ppid": 100, "parent": "shell"},
    )
    result = CliRunner().invoke(app, ["--version"])
    assert result.exit_code == 0
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    assert "command=version" in text
    assert "pid=101" in text and "ppid=100" in text and "parent=shell" in text
    assert "SECRET_ARGUMENT" not in text


def test_permission_choices_retry_invalid_input_and_map_shortcuts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )

    answers = iter(("x", "A", "B", "c", "A", "Deny"))
    prompts: list[str] = []
    messages: list[str] = []

    def prompt(text: str, *, default: str) -> str:
        prompts.append(text)
        return next(answers)

    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.prompt",
        prompt,
    )
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.echo",
        messages.append,
    )

    interaction = TerminalInitInteraction()
    git = interaction.choose_git_policy()
    network = interaction.choose_network_policy()

    assert git.local_mutations == "allow"
    assert git.remote_writes == "approve"
    assert git.destructive == "deny"
    assert git.worktree == "allow"
    assert network == "deny"
    assert prompts == [
        "Git local mutations policy",
        "Git local mutations policy",
        "Git remote writes policy",
        "Git destructive operations policy",
        "Git worktree operations policy",
        "Network access covers outbound network operations policy",
    ]
    assert any(
        "Valid choices" in message and "allow (a)" in message for message in messages
    )


def test_fixed_permission_choices_show_only_available_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )

    messages: list[str] = []
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.prompt",
        lambda *a, **k: "allow",
    )
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.echo",
        messages.append,
    )

    interaction = TerminalInitInteraction()
    interaction.choose_filesystem_outside_read_policy()
    interaction.choose_filesystem_outside_write_policy()
    rendered = "\n".join(messages)
    assert rendered.count("allow (a), approve (b), deny (c)") == 2


def test_permission_empty_answers_preserve_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )

    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.prompt",
        lambda *a, **k: "",
    )
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.echo",
        lambda *a, **k: None,
    )

    interaction = TerminalInitInteraction()
    assert interaction.choose_filesystem_outside_read_policy() == "approve"
    assert interaction.choose_filesystem_outside_write_policy() == "approve"
    assert interaction.choose_git_policy().local_mutations == "allow"
    assert interaction.choose_git_policy().remote_writes == "deny"
    assert interaction.choose_docker_policy().builds_and_runs == "approve"
    assert interaction.choose_network_policy() == "allow"
    assert interaction.choose_secrets_policy() == "allow"


def test_update_command_is_registered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("harpia.install.updater.main", lambda: 0)

    result = CliRunner().invoke(app, ["update"])

    assert result.exit_code == 0
    help_result = CliRunner().invoke(app, ["--help"])
    assert help_result.exit_code == 0
    assert "update" in help_result.stdout



def test_update_failure_is_presented_on_stderr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.install.updater import UpdateError

    class FailingUpdater:
        def update(self, **kwargs: object) -> object:
            raise UpdateError("synthetic update failure")

    monkeypatch.setattr(
        "harpia.install.updater.build_production_updater",
        lambda: FailingUpdater(),
    )

    result = CliRunner().invoke(app, ["update"])

    assert result.exit_code == 1
    assert "Harpia update failed: synthetic update failure" in result.stderr
    assert "Harpia update failed: synthetic update failure" not in result.stdout


def test_terminal_confirm_derived_instance_defaults_to_no_and_names_context(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )

    confirmations: list[tuple[str, bool]] = []
    messages: list[str] = []

    def confirm(text: str, *, default: bool) -> bool:
        confirmations.append((text, default))
        assert any("writes nothing" in message for message in messages)
        assert any("derived instance" in message for message in messages)
        return False

    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.confirm",
        confirm,
    )
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.echo",
        messages.append,
    )

    interaction = TerminalInitInteraction()
    answer = interaction.confirm_derived_instance("demo", "/tmp/parent", 3)

    assert answer is False
    assert confirmations and confirmations[0][1] is False
    assert "derived" in confirmations[0][0].lower()
    rendered = "\n".join(messages)
    assert "demo" in rendered
    assert "/tmp/parent" in rendered
    assert (
        "derived from the newest known instance at /tmp/parent" in rendered
    )
    assert "3" in rendered
    assert "No cancels initialization" in rendered
    assert "writes nothing" in rendered
    assert "Yes creates this folder as a derived instance" in rendered

    messages.clear()
    confirmations.clear()
    answer = interaction.confirm_derived_instance("demo", None, 1)
    assert answer is False
    rendered = "\n".join(messages)
    assert "demo" in rendered
    assert "1" in rendered
    assert "newest instance location is not known" in rendered
    assert "None" not in rendered


def test_init_cli_success_output_reflects_unavailable_coordination(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    index_path = tmp_path / "durable" / "coordination-index.yml"
    index_path.parent.mkdir(parents=True)
    corrupt = b"schema_version: 2\nfamilies: [broken\n"
    index_path.write_bytes(corrupt)
    global_config = tmp_path / "global.yml"
    global_config.write_text(GLOBAL_CONFIG, encoding="utf-8")

    cli_module = importlib.import_module(
        "harpia.adapters.cli.commands.project_lifecycle.init"
    )
    initialization_module = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    dispatch = cli_module.dispatch

    def dispatch_with_test_config(request):
        return dispatch(replace(request, global_config_path=global_config))

    monkeypatch.setattr(cli_module, "dispatch", dispatch_with_test_config)
    monkeypatch.setattr(
        initialization_module, "coordination_index_path", lambda: index_path
    )
    monkeypatch.chdir(target)

    result = CliRunner().invoke(
        app,
        ["init"],
        input="demo\napprove\napprove\napprove\ndeny\napprove\nallow\napprove\ny\nn\n",
    )

    assert result.exit_code == 0, result.stdout
    assert "unavailable" in result.stdout
    assert "index_corrupt" in result.stdout
    assert "could not be read" in result.stdout
    assert "valid" in result.stdout
    assert "Next step" in result.stdout
    assert "Registered project" not in result.stdout
    assert (target / ".harpia/project.yml").is_file()
    assert index_path.read_bytes() == corrupt


@pytest.mark.parametrize(
    ("diagnostic", "phrase", "next_step_fragment"),
    [
        (
            "index_corrupt",
            "could not be read",
            "repair or remove the coordination index",
        ),
        (
            "unsupported_schema_version",
            "unsupported schema version",
            "repair or remove the coordination index",
        ),
        (
            "index_write_failed",
            "could not be written",
            "will not be registered automatically",
        ),
        (
            "identity_family_mismatch",
            "different family",
            "will not be adopted automatically",
        ),
        (
            None,
            "did not complete",
            "will not be adopted automatically",
        ),
    ],
)
def test_coordination_state_output_is_plain_language_with_next_step(
    monkeypatch: pytest.MonkeyPatch,
    diagnostic: str | None,
    phrase: str,
    next_step_fragment: str,
) -> None:
    from harpia.adapters.cli.shared.coordination_presenter import (
        _echo_coordination_state,
    )

    messages: list[str] = []
    monkeypatch.setattr(
        "harpia.adapters.cli.shared.coordination_presenter.typer.echo",
        messages.append,
    )
    coordination = "unavailable" if diagnostic in (
        "index_corrupt",
        "unsupported_schema_version",
    ) else "pending"

    _echo_coordination_state("registered message", coordination, diagnostic)

    rendered = "\n".join(messages)
    assert coordination in rendered
    if diagnostic is not None:
        assert diagnostic in rendered
    assert phrase in rendered
    assert "valid" in rendered
    assert "Next step" in rendered
    assert next_step_fragment in rendered
    assert "Registered project" not in rendered


_PREVIOUS_PARENT = "inst_" + "a" * 32
_NEW_PARENT = "inst_" + "b" * 32


@pytest.mark.parametrize(
    ("diagnostic", "locator_healed", "previous_parent", "new_parent"),
    [
        ("locator_healed", False, None, None),
        ("locator_healed", True, None, None),
        ("edge_updated", False, _PREVIOUS_PARENT, _NEW_PARENT),
        ("edge_updated", True, _PREVIOUS_PARENT, _NEW_PARENT),
        (None, False, None, None),
    ],
)
def test_coordination_healing_is_surfaced_when_registered(
    monkeypatch: pytest.MonkeyPatch,
    diagnostic: str | None,
    locator_healed: bool,
    previous_parent: str | None,
    new_parent: str | None,
) -> None:
    from harpia.adapters.cli.shared.coordination_presenter import (
        _echo_coordination_state,
    )

    messages: list[str] = []
    monkeypatch.setattr(
        "harpia.adapters.cli.shared.coordination_presenter.typer.echo",
        messages.append,
    )

    _echo_coordination_state(
        "registered message",
        "registered",
        diagnostic,
        locator_healed=locator_healed,
        previous_derived_from_instance_id=previous_parent,
        new_derived_from_instance_id=new_parent,
    )

    rendered = "\n".join(messages)
    assert "registered message" in rendered
    expect_locator_line = locator_healed or diagnostic == "locator_healed"
    expect_edge_line = diagnostic == "edge_updated"
    if not expect_locator_line and not expect_edge_line:
        assert "Coordination healing" not in rendered
        return
    assert "Coordination healing" in rendered
    if expect_locator_line:
        assert "locator_healed" in rendered
        assert "previous location" in rendered
    else:
        assert "locator_healed" not in rendered
    if expect_edge_line:
        assert "edge_updated" in rendered
        assert "different parent instance" in rendered
        assert previous_parent in rendered
        assert new_parent in rendered
        assert f"{previous_parent} -> {new_parent}" in rendered
    else:
        assert "edge_updated" not in rendered


@pytest.mark.parametrize(
    ("coordination", "diagnostic"),
    [
        ("unavailable", "index_corrupt"),
        ("unavailable", "unsupported_schema_version"),
        ("pending", "index_write_failed"),
    ],
)
def test_coordination_retry_promise_is_dev_setup_only(
    monkeypatch: pytest.MonkeyPatch,
    coordination: str,
    diagnostic: str,
) -> None:
    from harpia.adapters.cli.shared.coordination_presenter import (
        _echo_coordination_state,
    )

    messages: list[str] = []
    monkeypatch.setattr(
        "harpia.adapters.cli.shared.coordination_presenter.typer.echo",
        messages.append,
    )

    _echo_coordination_state(
        "registered message", coordination, diagnostic, retry_on_rerun=True
    )
    rendered_dev_setup = "\n".join(messages)
    assert "rerunning dev setup will retry coordination" in rendered_dev_setup

    messages.clear()
    _echo_coordination_state("registered message", coordination, diagnostic)
    rendered_init = "\n".join(messages)
    assert "will retry coordination" not in rendered_init
    assert "will not be registered automatically" in rendered_init
