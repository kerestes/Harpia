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
    global_config = tmp_path / "global.yml"
    global_config.write_text(GLOBAL_CONFIG, encoding="utf-8")

    cli_module = importlib.import_module("harpia.adapters.cli.app")
    initialization_module = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    dispatch = cli_module.dispatch

    def dispatch_with_test_config(request):
        return dispatch(replace(request, global_config_path=global_config))

    monkeypatch.setattr(cli_module, "dispatch", dispatch_with_test_config)
    monkeypatch.setattr(
        initialization_module, "managed_installation_path", lambda: managed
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
    from harpia.adapters.cli.app import TerminalInitInteraction

    answers = iter(("x", "A", "B", "c", "A", "Deny"))
    prompts: list[str] = []
    messages: list[str] = []

    def prompt(text: str, *, default: str) -> str:
        prompts.append(text)
        return next(answers)

    monkeypatch.setattr("harpia.adapters.cli.app.typer.prompt", prompt)
    monkeypatch.setattr("harpia.adapters.cli.app.typer.echo", messages.append)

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
    from harpia.adapters.cli.app import TerminalInitInteraction

    messages: list[str] = []
    monkeypatch.setattr("harpia.adapters.cli.app.typer.prompt", lambda *a, **k: "allow")
    monkeypatch.setattr("harpia.adapters.cli.app.typer.echo", messages.append)

    interaction = TerminalInitInteraction()
    interaction.choose_filesystem_outside_read_policy()
    interaction.choose_filesystem_outside_write_policy()
    rendered = "\n".join(messages)
    assert rendered.count("allow (a), approve (b), deny (c)") == 2


def test_permission_empty_answers_preserve_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from harpia.adapters.cli.app import TerminalInitInteraction

    monkeypatch.setattr("harpia.adapters.cli.app.typer.prompt", lambda *a, **k: "")
    monkeypatch.setattr("harpia.adapters.cli.app.typer.echo", lambda *a, **k: None)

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
