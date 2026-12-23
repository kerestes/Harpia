import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from harpia import __version__
from harpia.adapters.cli.app import app
from harpia.agents.materialization import plan_inventory_agent
from harpia.config.project_config import create_project_identity, load_project_config
from harpia.engine.requests import MaterializeAgentRequest
from harpia.engine.use_cases.materialize_agent import materialize_agent

COMMAND = ["project", "agents", "update"]


def _configure_installation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str
) -> None:
    for env in (
        "HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME",
    ):
        monkeypatch.setenv(env, str(tmp_path / env))
    global_file = tmp_path / "XDG_CONFIG_HOME/harpia/config.yml"
    global_file.parent.mkdir(parents=True)
    global_file.write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 30\n"
        "  compute_target: unknown\n"
        f"harness:\n  detected: [{harness}]\n  compatible: [{harness}]\n"
        f"  registered: [{harness}]\n  model_preferences: []\n"
    )


@pytest.fixture
def local_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    _configure_installation(tmp_path, monkeypatch, "Codex")
    root = tmp_path / "project"
    marker = root / ".harpia/project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_text(yaml.safe_dump({
        "schema_version": 2,
        "identity": create_project_identity("example").model_dump(mode="json"),
        "project": {"name": "example"},
        "harnesses": ["OpenCode"],
        "stack": {},
        "libraries": {},
    }))
    for agent_id in ("cli-reviewer", "planner"):
        materialize_agent(MaterializeAgentRequest(root, agent_id))
    subdirectory = root / "docs"
    subdirectory.mkdir()
    monkeypatch.chdir(subdirectory)
    return root


def _snapshot(root: Path) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _file_identities(root: Path) -> dict[Path, tuple[int, int, int]]:
    entries = ((path, path.lstat()) for path in root.rglob("*"))
    return {
        path: (info.st_ino, info.st_mode, info.st_mtime_ns) for path, info in entries
    }


def _entrypoint(
    *args: str, input_bytes: bytes = b""
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [str(Path(sys.executable).with_name("harpia")), *args],
        capture_output=True,
        input=input_bytes,
        timeout=30,
        check=False,
    )


@pytest.mark.parametrize("mode", [
    ["--check"], [], ["--check", "--apply"], ["--unknown"], ["--help"],
])
def test_entrypoint_update_never_opens_managed_log_in_project(
    local_project: Path, monkeypatch: pytest.MonkeyPatch, mode: list[str]
) -> None:
    config = Path(os.environ["XDG_CONFIG_HOME"]) / "harpia/config.yml"
    managed = local_project / "harpia"
    managed.mkdir()
    config.rename(managed / "config.yml")
    log = managed / "runtime/logs/harpia.log"
    if mode in (["--check"], ["--check", "--apply"]):
        log.parent.mkdir(parents=True)
        log.write_text("existing log\n")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(local_project))
    monkeypatch.setenv("HARPIA_LOG_LEVEL", "DEBUG")
    before = _snapshot(local_project)
    stats = _file_identities(local_project)

    result = _entrypoint("--", *COMMAND, *mode)

    assert result.returncode == (0 if mode in (["--check"], ["--help"]) else 2), result
    assert _file_identities(local_project) == stats
    assert _snapshot(local_project) == before

    other = _entrypoint("version")
    assert other.returncode == 0
    assert other.stdout.strip().decode() == __version__
    assert "command=version" in log.read_text()
    assert b"command=version" in other.stderr


@pytest.mark.parametrize(("harness", "reviewer_path", "adoption"), [
    ("OpenCode", ".opencode/agents/reviewer.md", False),
    ("OpenCode", ".opencode/agents/reviewer.md", True),
    ("Codex", ".codex/agents/reviewer.toml", False),
    ("Claude Code", ".claude/agents/reviewer.md", False),
])
def test_update_round_trip_from_init(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str,
    reviewer_path: str, adoption: bool,
) -> None:
    _configure_installation(tmp_path, monkeypatch, harness)
    root = tmp_path / "project"
    root.mkdir()
    if adoption:
        (root / "main.py").write_text("print('owned')\n", encoding="utf-8")
    monkeypatch.chdir(root)
    runner = CliRunner()
    responses = ["demo", *[""] * 7, "y", "", ""]
    if harness != "OpenCode":
        responses.append("y")  # Accept the explicit best-effort permission disclosure.
    init = runner.invoke(app, ["init"], input="\n".join([*responses, ""]))
    assert init.exit_code == 0, init.output
    before = _snapshot(root)

    check = runner.invoke(app, [*COMMAND, "--check"])

    assert "Blocked agents: 0" in check.output, check.output
    assert check.exit_code == 0, check.output
    assert "Eligible differing agents: 0" in check.output
    assert "Eligible missing agents: 0" in check.output
    assert "- reviewer: equal" in check.output
    assert "- reviewer-2: equal" in check.output
    assert "Differences do not establish prior version, origin, or customization." in (
        check.output
    )
    assert _snapshot(root) == before

    first = root / reviewer_path
    second = first.with_name("reviewer-2" + first.suffix)
    first.write_text("local notes\n")
    second.unlink()
    apply = runner.invoke(app, [*COMMAND, "--apply"], input="y\ny\n")
    assert apply.exit_code == 0, apply.output
    assert "-local notes" in apply.output
    assert "Applied: reviewer " in apply.output
    assert "Applied: reviewer-2 " in apply.output
    assert "Writes are independent" in apply.output
    assert "not a serialized compare-and-swap" in apply.output
    assert "Rollback is bounded, not durable crash recovery" in apply.output
    assert "Restart the harness" in apply.output
    assert _snapshot(root) == before
    restored_times = {path: path.stat().st_mtime_ns for path in before}

    repeat = runner.invoke(app, [*COMMAND, "--apply"])

    assert repeat.exit_code == 0, repeat.output
    assert "Eligible differing agents: 0" in repeat.output
    assert "Eligible missing agents: 0" in repeat.output
    assert "Applied:" not in repeat.output
    assert "[y/N]" not in repeat.output
    assert "Restart the harness" not in repeat.output
    assert _snapshot(root) == before
    assert {path: path.stat().st_mtime_ns for path in before} == restored_times


def test_update_restores_distinct_developer_permission_recipe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _configure_installation(tmp_path, monkeypatch, "OpenCode")
    root = tmp_path / "checkout"
    for directory in (".git", "src/harpia", "libraries/agents", "libraries/skills"):
        (root / directory).mkdir(parents=True)
    (root / "pyproject.toml").write_text('name = "harpia-framework"\n')
    for library in ("agents", "skills"):
        (root / f"libraries/{library}/registry.yml").write_text("schema_version: 1\n")
    monkeypatch.chdir(root)
    runner = CliRunner()
    setup = runner.invoke(app, ["dev", "setup"], input="synthetic-reviewer\nn\n")
    assert setup.exit_code == 0, setup.output
    metadata = load_project_config(root / ".harpia/project.yml")
    entry = next(item for item in metadata.agent_inventory
                 if item.agent_id == "backend-developer")
    assert entry.generation_profile == "developer"
    developer, developer_plan = plan_inventory_agent(
        root, "OpenCode", metadata, entry, ()
    )
    standard_entry = entry.model_copy(update={"generation_profile": "standard"})
    standard, standard_plan = plan_inventory_agent(
        root, "OpenCode", metadata, standard_entry, (),
    )
    assert developer_plan.permissions.can_write("src/example.py")
    assert not standard_plan.permissions.can_write("src/example.py")
    target = root / ".opencode/agents/backend-developer.md"
    before = _snapshot(root)
    assert before[target] == developer.content.encode()
    assert before[target] != standard.content.encode()

    check = runner.invoke(app, [*COMMAND, "--check"])
    assert check.exit_code == 0, check.output
    assert "Eligible differing agents: 0" in check.output
    assert "Eligible missing agents: 0" in check.output
    assert "- backend-developer: equal" in check.output
    assert _snapshot(root) == before

    target.unlink()
    apply = runner.invoke(app, [*COMMAND, "--apply"], input="y\n")
    assert apply.exit_code == 0, apply.output
    assert "Applied: backend-developer" in apply.output
    assert "Restart the harness" in apply.output
    assert _snapshot(root) == before

    repeat = runner.invoke(app, [*COMMAND, "--apply"])
    assert repeat.exit_code == 0, repeat.output
    assert "[y/N]" not in repeat.output
    assert "Restart the harness" not in repeat.output
    assert _snapshot(root) == before


def test_diff_distinguishes_literal_backslash_and_tab(
    local_project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.use_cases import project_agents_update

    root = local_project.rename(local_project.with_name("project\tname"))
    target = root / ".opencode/agents/cli-reviewer.md"
    target.write_text("label\tvalue\ufe0f\n")
    real_plan = project_agents_update.plan_inventory_agent

    def render(root, harness, metadata, entry, models):
        native, resolved = real_plan(root, harness, metadata, entry, models)
        if entry.agent_id == "cli-reviewer":
            native = replace(native, content="label\\tvalue\\ufe0f\n")
        return native, resolved

    monkeypatch.setattr(project_agents_update, "plan_inventory_agent", render)
    before = _snapshot(root)

    result = CliRunner().invoke(app, [*COMMAND, "--check"])

    assert result.exit_code == 0, result.output
    assert r"project\tname (OpenCode)" in result.output
    assert r"-label\tvalue\ufe0f" in result.output.splitlines()
    assert r"+label\\tvalue\\ufe0f" in result.output.splitlines()
    assert "\t" not in result.output and "\ufe0f" not in result.output
    assert _snapshot(root) == before


@pytest.mark.parametrize("populated", [False, True])
def test_unsupported_project_harness_has_safe_controlled_diagnostic(
    local_project: Path, populated: bool
) -> None:
    marker = local_project / ".harpia/project.yml"
    data = yaml.safe_load(marker.read_bytes())
    data["harnesses"] = ["Example\tHarness"]
    if not populated:
        data["agent_inventory"] = []
    marker.write_text(yaml.safe_dump(data))
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--apply"])

    assert result.exit_code == 1, result.output
    assert "Unsupported project harness" in result.stderr
    assert r"Example\tHarness" in result.stderr
    assert all(value in result.stderr for value in ("OpenCode", "Codex", "Claude Code"))
    assert "\t" not in result.output
    assert "Project:" not in result.stdout
    assert _snapshot(local_project) == before


def test_entrypoint_refuses_nonregular_project_metadata_without_waiting(
    local_project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(local_project))
    marker = local_project / ".harpia/project.yml"
    marker.unlink()
    os.mkfifo(marker)
    paths = set(local_project.rglob("*"))
    before = _snapshot(local_project)

    result = _entrypoint(*COMMAND, "--check")

    assert result.returncode == 1, result
    assert b"Cannot inspect project agents" in result.stderr
    assert set(local_project.rglob("*")) == paths
    assert _snapshot(local_project) == before


@pytest.mark.parametrize("flags", ([], ["--check", "--apply"]))
def test_update_rejects_missing_or_ambiguous_mode(
    local_project: Path, flags: list[str]
) -> None:
    before = _snapshot(local_project)
    result = CliRunner().invoke(app, [*COMMAND, *flags])
    assert result.exit_code == 2, result.output
    assert "exactly one" in result.output
    assert _snapshot(local_project) == before


def test_check_shows_count_diff_and_missing_without_writes(local_project: Path) -> None:
    files = local_project / ".opencode/agents"
    (files / "cli-reviewer.md").write_text("local notes\n")
    (files / "planner.md").unlink()
    before = _snapshot(local_project)

    check = CliRunner().invoke(app, [*COMMAND, "--check"])

    assert check.exit_code == 0, check.output
    assert str(local_project) in check.output
    assert "Eligible differing agents: 1" in check.output
    assert "Eligible missing agents: 1" in check.output
    assert "-local notes" in check.output
    assert ".opencode/agents/cli-reviewer.md" in check.output
    assert "/dev/null" in check.output
    assert _snapshot(local_project) == before


def test_apply_confirms_each_item_and_can_restore_independently(
    local_project: Path
) -> None:
    files = local_project / ".opencode/agents"
    different = files / "cli-reviewer.md"
    missing = files / "planner.md"
    expected = missing.read_bytes()
    different.write_text("local notes\n")
    missing.unlink()
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--apply"], input="\ny\n")

    assert result.exit_code == 0, result.output
    assert f"installed Harpia {__version__}" in result.output
    assert "Recreate missing agent planner" in result.output
    assert "Applied: planner" in result.output
    assert "Preserved: cli-reviewer" in result.output
    assert "Restart the harness" in result.output
    assert _snapshot(local_project) == {**before, missing: expected}


def test_eof_does_not_authorize_later_items(local_project: Path) -> None:
    files = local_project / ".opencode/agents"
    first = files / "cli-reviewer.md"
    second = files / "planner.md"
    expected = first.read_bytes()
    first.write_text("local notes\n")
    second.unlink()
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--apply"], input="y\n")

    assert result.exit_code == 1, result.output
    assert "Applied: cli-reviewer" in result.output
    assert "Preserved: planner" in result.output
    assert _snapshot(local_project) == {**before, first: expected}


@pytest.mark.parametrize("malformed", [b"maybe", b"\xff"])
def test_malformed_confirmation_keeps_prior_apply_but_stops(
    local_project: Path, monkeypatch: pytest.MonkeyPatch, malformed: bytes
) -> None:
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8:strict")
    materialize_agent(MaterializeAgentRequest(local_project, "security-reviewer"))
    files = local_project / ".opencode/agents"
    first = files / "cli-reviewer.md"
    expected = first.read_bytes()
    first.write_text("local notes\n")
    (files / "planner.md").unlink()
    (files / "security-reviewer.md").unlink()
    before = _snapshot(local_project)

    # A strict text stream may decode multiple piped responses at once, so the
    # invalid-byte case tests rejection at the first prompt.
    earlier = b"y\n" if malformed == b"maybe" else b""
    result = _entrypoint(
        *COMMAND, "--apply", input_bytes=earlier + malformed + b"\ny\ny\n"
    )

    assert result.returncode == 1, result
    assert (b"Applied: cli-reviewer" in result.stdout) == bool(earlier)
    assert b"Confirmation input is invalid" in result.stderr
    assert b"Traceback" not in result.stderr
    assert b"no further agents will be written" in result.stderr
    assert b"Recreate missing agent security-reviewer" not in result.stdout
    assert (b"Restart the harness" in result.stdout) == bool(earlier)
    expected_tree = {**before, first: expected} if earlier else before
    assert _snapshot(local_project) == expected_tree


@pytest.mark.parametrize("incomplete", [False, True])
def test_interrupted_creation_reports_actual_bounded_recovery(
    local_project: Path, monkeypatch: pytest.MonkeyPatch, incomplete: bool
) -> None:
    from harpia.scaffolding import writer

    materialize_agent(MaterializeAgentRequest(local_project, "security-reviewer"))
    files = local_project / ".opencode/agents"
    first, target = files / "cli-reviewer.md", files / "planner.md"
    expected_first = first.read_bytes()
    expected_target = target.read_bytes()
    first.write_text("local notes\n")
    target.unlink()
    (files / "security-reviewer.md").unlink()
    before = _snapshot(local_project)
    paths = set(local_project.rglob("*"))
    real_link = os.link
    real_remove = writer._remove_created_file
    observed = []

    def interrupt_after_link(source: Path, destination: Path) -> None:
        real_link(source, destination)
        if destination == target:
            observed.append((source, destination.read_bytes()))
            raise KeyboardInterrupt

    def remove(path: Path) -> None:
        if incomplete and path == target:
            raise OSError("synthetic cleanup failure")
        real_remove(path)

    with monkeypatch.context() as fault:
        fault.setattr(writer.os, "link", interrupt_after_link)
        fault.setattr(writer, "_remove_created_file", remove)
        result = CliRunner().invoke(app, [*COMMAND, "--apply"], input="y\ny\ny\n")

    assert len(observed) == 1
    staged, published = observed[0]
    assert published == expected_target
    assert result.exit_code == 1, result.output
    assert "Applied: cli-reviewer" in result.stdout
    assert "Interrupted: planner" in result.stderr
    assert "Current result is uncertain" in result.stderr
    assert "no further agents will be written" in result.stderr.lower()
    assert "Recreate missing agent security-reviewer" not in result.stdout
    assert "Restart the harness" in result.stdout
    assert not staged.exists()
    assert (f"Manual recovery: {target}" in result.stderr) is incomplete
    expected = {**before, first: expected_first}
    if incomplete:
        expected[target] = expected_target
        paths.add(target)
    assert set(local_project.rglob("*")) == paths
    assert _snapshot(local_project) == expected

    retry = CliRunner().invoke(app, [*COMMAND, "--apply"], input="y\ny\n")
    assert retry.exit_code == 0, retry.output
    assert target.read_bytes() == expected_target


@pytest.mark.parametrize(
    "invalid", ["missing", "unsupported", "wrong-agent", "unknown-id"]
)
def test_invalid_inventory_refuses_entire_apply(
    local_project: Path, invalid: str
) -> None:
    marker = local_project / ".harpia/project.yml"
    data = yaml.safe_load(marker.read_bytes())
    entry = data["agent_inventory"][1]
    if invalid == "missing":
        del entry["generation_profile"]
    elif invalid == "unsupported":
        entry["generation_profile"] = "unexpected"
    elif invalid == "wrong-agent":
        entry["generation_profile"] = "developer"
    else:
        entry["agent_id"] = "nonexistent"
    marker.write_text(yaml.safe_dump(data))
    (local_project / ".opencode/agents/cli-reviewer.md").unlink()
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--apply"], input="y\ny\n")

    assert result.exit_code == 1, result.output
    assert "profile" in result.output
    assert "no migration" in result.output.lower()
    assert _snapshot(local_project) == before


def test_nearest_invalid_marker_does_not_fall_back(local_project: Path) -> None:
    marker = Path.cwd() / ".harpia/project.yml"
    marker.parent.mkdir()
    marker.write_text("not a project")
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--check"])

    assert result.exit_code == 1, result.output
    assert str(marker) in result.output
    assert _snapshot(local_project) == before


def test_missing_skill_blocks_only_affected_agent(local_project: Path) -> None:
    files = local_project / ".opencode/agents"
    first, second = files / "cli-reviewer.md", files / "planner.md"
    expected = first.read_bytes()
    first.unlink()
    second.write_text("local notes\n")
    skill = local_project / ".opencode/skills/project-discovery/SKILL.md"
    skill.unlink()
    before = _snapshot(local_project)

    result = CliRunner().invoke(app, [*COMMAND, "--apply"], input="y\ny\n")

    assert result.exit_code == 1, result.output
    assert "Blocked agents: 1" in result.output
    assert "Skill artifact incomplete" in result.output
    assert _snapshot(local_project) == {**before, first: expected}


def test_help_explains_no_file_logging_and_separate_confirmation() -> None:
    result = CliRunner().invoke(app, [*COMMAND, "--help"])
    text = " ".join(result.output.split())
    assert result.exit_code == 0
    assert "does not update the Harpia installation" in text
    assert "does not write a managed log" in text
    assert "separate affirmative confirmation" in text
