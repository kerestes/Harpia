"""Focused tests for the status/doctor CLI presentation (card 002)."""

import io
import json
import os
import re
import shlex
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.adapters.cli.commands.diagnostics import render_diagnostics
from harpia.adapters.cli.shared import presentation
from harpia.config.coordination_index import register_or_reconcile_local_instance
from harpia.config.project_origin import resolve_local_instance
from harpia.engine.requests import DiagnosticsRequest
from harpia.engine.use_cases.diagnostics import diagnostics

ANSI_ESCAPE = re.compile(r"\x1b\[")
ANSI_SEQUENCE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

SECTIONS = (
    "Version",
    "Installation",
    "Global configuration",
    "Project",
    "Coordination index",
    "Reviewers",
    "Reconciliation",
    "Findings",
)
DEBUG_HINT = (
    "Debug logging: set HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr."
)


@pytest.fixture(autouse=True)
def _deterministic_terminal_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Control the environment variables rich uses for terminal detection."""
    monkeypatch.setenv("TERM", "xterm")
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)


@pytest.fixture
def roots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Isolated HOME/XDG roots for one test."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    return tmp_path


def _write_config(root: Path, model: str = "provider/model#opaque") -> None:
    path = root / "config/harpia/config.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "schema_version: 1\n"
        "decider:\n  provider: none\n  endpoint_url: null\n  model: null\n"
        "  connect_timeout_seconds: 5\n  request_timeout_seconds: 30\n"
        "  compute_target: unknown\n"
        "harness:\n  detected: [Codex]\n  compatible: [Codex]\n"
        f"  registered: [Codex]\n  model_preferences: ['{model}']\n"
    )


def _write_project(root: Path) -> Path:
    path = root / ".harpia/project.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "schema_version: 2\nidentity:\n"
        f"  family_id: fam_{'a' * 32}\n  family_name: Example\n"
        f"  instance_id: inst_{'a' * 32}\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\nproject:\n  name: Example\n"
        "stack: {id: null, catalog_version: null}\nharnesses: [Codex]\n"
        "libraries: {agents_version: null, skills_version: null}\n"
    )
    return path


def _styled_console() -> Any:
    return presentation.build_console(
        file=io.StringIO(), force_terminal=True, no_color=False
    )


def _full_payload(*, doctor: bool) -> dict[str, Any]:
    """A complete engine-shaped payload with every section populated."""
    payload: dict[str, Any] = {
        "version": "9.9.9",
        "installation": {
            "path": "/managed/harpia",
            "present": True,
            "venv_path": "/managed/harpia/.venv",
            "venv_present": False,
        },
        "global_config": {
            "path": "/config/harpia/config.yml",
            "state": "valid",
            "harness": {
                "detected": ["Codex"],
                "compatible": ["Codex", "OpenCode"],
                "registered": [],
                "model_preferences": ["provider/model#opaque"],
            },
            "decider": {
                "provider": "none",
                "endpoint": None,
                "model": "provider/model#opaque",
                "compute_target": "unknown",
            },
        },
        "project": {
            "state": "valid",
            "root": "/project",
            "family_id": "fam_" + "a" * 32,
            "instance_id": "inst_" + "b" * 32,
            "derived_from_instance_id": None,
            "harnesses": ["Codex"],
        },
        "index": {
            "path": "/data/harpia/coordination-index.yml",
            "state": "ok",
            "diagnostic": None,
        },
        "reviewers": {
            "state": "checked",
            "semantics": "shared",
            "materialized_drift": False,
            "slots": [
                {
                    "agent_id": "reviewer",
                    "model": "provider/model#opaque",
                    "source": "installation",
                    "materialized_model": "provider/model#opaque",
                    "materialized_status": "matched",
                },
                {
                    "agent_id": "reviewer-2",
                    "model": None,
                    "source": "installation",
                    "materialized_model": None,
                    "materialized_status": "absent",
                },
            ],
        },
        "reconciliation": {
            "state": "ok",
            "diagnostic": None,
            "entries": [
                {
                    "category": "matched",
                    "instance_id": "inst_" + "c" * 32,
                    "family_id": "fam_" + "a" * 32,
                },
                {
                    "category": "stale",
                    "instance_id": "inst_" + "d" * 32,
                    "family_id": "fam_" + "a" * 32,
                },
            ],
            "families": [],
            "anomalies": [{"kind": "orphan_edge"}],
        },
        "findings": [
            {"code": "info_late", "severity": "info", "remedy": "late info remedy"},
            {"code": "warn_1", "severity": "warning", "remedy": "first warning"},
            {"code": "err_1", "severity": "error", "remedy": "the error remedy"},
            {"code": "warn_2", "severity": "warning", "remedy": "second warning"},
        ],
    }
    if doctor:
        payload["developer_setup"] = {
            "root": "/checkout",
            "classification": "valid",
            "diagnostic": None,
        }
    return payload


def _degraded_payload() -> dict[str, Any]:
    """A minimal engine-shaped payload with warning and neutral states."""
    return {
        "version": "9.9.9",
        "installation": {
            "path": "/managed/harpia",
            "present": False,
            "venv_path": "/managed/harpia/.venv",
            "venv_present": False,
        },
        "global_config": {"path": "/config/harpia/config.yml", "state": "missing"},
        "project": {"state": "absent"},
        "index": {
            "path": "/data/harpia/coordination-index.yml",
            "state": "unavailable",
            "diagnostic": "index_corrupt",
        },
        "reviewers": {"state": "not_checked"},
        "reconciliation": {"state": "not_checked"},
        "findings": [],
    }


def _plain_lines(value: str) -> list[str]:
    return [ANSI_SEQUENCE.sub("", line) for line in value.splitlines()]


def test_doctor_remedy_targets_selected_project_in_text_and_json(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    cwd = tmp_path / "caller"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    project = tmp_path / "project space;$(echo bad)"
    marker = project / ".harpia/project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_text(
        "schema_version: 2\nidentity:\n"
        f"  family_id: fam_{'a' * 32}\n  family_name: Example\n"
        f"  instance_id: inst_{'a' * 32}\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\nproject:\n  name: Example\n"
        "stack: {id: null, catalog_version: null}\nharnesses: [Codex]\n"
        "libraries: {agents_version: null, skills_version: null}\n"
    )
    runner = CliRunner()
    args = ["doctor", "--directory", str(project)]
    machine = runner.invoke(app, [*args, "--json"])
    text = runner.invoke(app, args)
    parsed = json.loads(machine.stdout)
    # The human path renders the finding code and its remedy verbatim.
    assert "instance_pending" in text.stdout
    assert "harpia reconcile --check" in text.stdout
    remedy = next(
        finding["remedy"]
        for finding in parsed["findings"]
        if finding["code"] == "instance_pending"
    )
    command = remedy.removeprefix("Inspect the family with ")
    assert shlex.split(command) == [
        "harpia",
        "reconcile",
        "--check",
        str(project.resolve()),
    ]


def test_missing_global_config_is_informative_for_status_and_fails_doctor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    for command, code in (("status", 0), ("doctor", 1)):
        result = CliRunner().invoke(
            app, [command, "--directory", str(tmp_path), "--json"]
        )
        assert result.exit_code == code, result.output
        assert json.loads(result.stdout)["global_config"]["state"] == "missing"


def test_nonexistent_directory_is_an_error(tmp_path: Path) -> None:
    for command in ("status", "doctor"):
        result = CliRunner().invoke(
            app, [command, "--directory", str(tmp_path / "missing")]
        )
        assert result.exit_code == 1
        assert "Unable to run diagnostics" in result.output
        assert "missing" not in result.output


def test_human_and_json_paths_render_and_network_is_not_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("network is forbidden")

    monkeypatch.setattr(socket.socket, "connect", forbidden)
    runner = CliRunner()
    for command in ("status", "doctor"):
        arguments = [command, "--directory", str(tmp_path)]
        machine = runner.invoke(app, [*arguments, "--json"])
        text = runner.invoke(app, arguments)
        assert machine.exit_code == text.exit_code
        assert json.loads(machine.stdout)["global_config"]["state"] == "missing"
        # The human path renders the approved sections in order, unstyled.
        assert not ANSI_ESCAPE.search(text.stdout)
        positions = [text.stdout.index(title) for title in SECTIONS]
        assert positions == sorted(positions)
        assert ("Debug logging" in text.stdout) == (command == "doctor")
    assert list(tmp_path.iterdir()) == []


def test_entrypoint_logging_is_the_only_filesystem_write(tmp_path: Path) -> None:
    env = os.environ.copy()
    env.update(
        HOME=str(tmp_path),
        XDG_CONFIG_HOME=str(tmp_path / "config"),
        XDG_DATA_HOME=str(tmp_path / "data"),
    )
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from harpia.adapters.cli.app import main; main()",
            "status",
            "--directory",
            str(tmp_path),
            "--json",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert result.returncode == 0
    assert json.loads(result.stdout)["global_config"]["state"] == "missing"
    files = [
        p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()
    ]
    assert files == ["config/harpia/runtime/logs/harpia.log"]


@pytest.mark.parametrize(
    ("command", "doctor", "exit_code"),
    [("status", False, 0), ("doctor", True, 1)],
)
def test_json_output_is_byte_identical_to_engine_payload(
    roots: Path, command: str, doctor: bool, exit_code: int
) -> None:
    expected = diagnostics(DiagnosticsRequest(roots, doctor))
    result = CliRunner().invoke(app, [command, "--directory", str(roots), "--json"])
    assert result.exit_code == exit_code
    assert result.stdout == json.dumps(expected) + "\n"


def test_status_reports_findings_and_exits_zero(roots: Path) -> None:
    result = CliRunner().invoke(app, ["status", "--directory", str(roots)])
    assert result.exit_code == 0
    assert "installation_missing" in result.stdout
    assert "global_config_missing" in result.stdout


def test_doctor_exits_one_on_error_findings(roots: Path) -> None:
    result = CliRunner().invoke(app, ["doctor", "--directory", str(roots)])
    assert result.exit_code == 1
    assert "global_config_missing" in result.stdout


def test_doctor_exits_zero_without_error_findings(roots: Path) -> None:
    _write_config(roots)
    (roots / "config" / "harpia" / ".venv").mkdir(parents=True)
    project = roots / "project"
    _write_project(project)
    register_or_reconcile_local_instance(
        roots / "data/harpia/coordination-index.yml", resolve_local_instance(project)
    )
    result = CliRunner().invoke(app, ["doctor", "--directory", str(project)])
    assert result.exit_code == 0
    # The single configured preference is shared by both reviewers: the
    # informational reviewers_shared finding renders but still exits zero.
    assert "reviewers_shared" in result.stdout
    assert "Entries: 1 — 1 matched" in result.stdout


def test_reviewers_shared_finding_renders_in_human_and_json(roots: Path) -> None:
    # One installation preference resolves to installation_only shared
    # semantics; the informational finding renders in both paths.
    _write_config(roots)
    machine = CliRunner().invoke(app, ["status", "--directory", str(roots), "--json"])
    assert machine.exit_code == 0
    parsed = json.loads(machine.stdout)
    assert parsed["reviewers"]["semantics"] == "shared"
    finding = next(
        item for item in parsed["findings"] if item["code"] == "reviewers_shared"
    )
    assert finding["severity"] == "info"
    text = CliRunner().invoke(app, ["status", "--directory", str(roots)])
    assert text.exit_code == 0
    assert "reviewers_shared" in text.stdout


def test_reviewers_without_slots_render_no_table(roots: Path) -> None:
    result = CliRunner().invoke(app, ["status", "--directory", str(roots)])
    assert "State: not_checked" in result.stdout
    assert "Materialized status" not in result.stdout


def test_reconciliation_summary_counts_without_entry_table(roots: Path) -> None:
    _write_config(roots)
    project = roots / "project"
    _write_project(project)
    index = roots / "data/harpia/coordination-index.yml"
    register_or_reconcile_local_instance(index, resolve_local_instance(project))
    result = CliRunner().invoke(app, ["doctor", "--directory", str(project)])
    assert "State: ok" in result.stdout
    assert "Entries: 1 — 1 matched" in result.stdout
    assert "Anomalies: 0" in result.stdout

    data = yaml.safe_load(index.read_text())
    stale = dict(data["families"][0]["instances"][0])
    stale["instance_id"] = "inst_" + "b" * 32
    stale["locator"] = str(roots / "missing")
    data["families"][0]["instances"].append(stale)
    index.write_text(yaml.safe_dump(data))
    result = CliRunner().invoke(app, ["doctor", "--directory", str(project)])
    assert "Entries: 2 — 1 matched, 1 stale" in result.stdout
    # The full entry table never renders: the stale instance ID exists only
    # in the index, not in the human output.
    assert "inst_" + "b" * 32 not in result.stdout


def test_developer_setup_section_is_doctor_only(roots: Path) -> None:
    checkout = roots / "checkout"
    (checkout / ".git").mkdir(parents=True)
    (checkout / "pyproject.toml").write_text('[project]\nname = "checkout"\n')
    (checkout / "src" / "harpia").mkdir(parents=True)
    (checkout / "libraries" / "agents").mkdir(parents=True)
    (checkout / "libraries" / "agents" / "registry.yml").write_text("{}\n")
    (checkout / "libraries" / "skills").mkdir(parents=True)
    (checkout / "libraries" / "skills" / "registry.yml").write_text("{}\n")
    _write_project(checkout)
    doctor_result = CliRunner().invoke(app, ["doctor", "--directory", str(checkout)])
    status_result = CliRunner().invoke(app, ["status", "--directory", str(checkout)])
    assert "Developer setup" in doctor_result.stdout
    assert "Classification: valid" in doctor_result.stdout
    assert "Developer setup" not in status_result.stdout


def test_human_output_preserves_engine_redaction(roots: Path) -> None:
    _write_config(roots, "https://user:secret@example.com/model")
    result = CliRunner().invoke(app, ["status", "--directory", str(roots)])
    assert result.exit_code == 0
    assert "https://example.com/[redacted]" in result.stdout
    assert "secret" not in result.stdout
    # The installation_only reviewer state renders label rows and the table.
    assert "State: installation_only" in result.stdout
    assert "Semantics: shared" in result.stdout
    assert "Materialized drift: none" in result.stdout
    assert "Materialized status" in result.stdout


def test_debug_hint_is_doctor_human_path_only(roots: Path) -> None:
    runner = CliRunner()
    doctor_text = runner.invoke(app, ["doctor", "--directory", str(roots)])
    status_text = runner.invoke(app, ["status", "--directory", str(roots)])
    doctor_json = runner.invoke(app, ["doctor", "--directory", str(roots), "--json"])
    status_json = runner.invoke(app, ["status", "--directory", str(roots), "--json"])
    assert DEBUG_HINT in doctor_text.stdout
    assert DEBUG_HINT not in status_text.stdout
    assert DEBUG_HINT not in doctor_json.stdout
    assert DEBUG_HINT not in status_json.stdout


def test_undecided_decider_hint_survives_human_wrapping(roots: Path) -> None:
    _write_config(roots)
    config_path = roots / "config/harpia/config.yml"
    config_path.write_text(
        config_path.read_text().replace("provider: none", "provider: undecided")
    )
    result = CliRunner().invoke(app, ["status", "--directory", str(roots)])
    assert result.exit_code == 0
    assert "Decider provider: undecided" in result.stdout
    # The hint phrase must stay intact for consumers of the human output.
    assert "run harpia systemone set" in result.stdout
    assert "System One selection is pending" in result.stdout
    assert "decider_undecided" in result.stdout


def test_styled_tty_renders_sections_in_approved_order() -> None:
    console = _styled_console()
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    plain = _plain_lines(console.file.getvalue())
    titles = [line for line in plain if line in (*SECTIONS, "Developer setup")]
    assert titles == [*SECTIONS, "Developer setup"]


def test_styled_tty_state_words_use_the_local_mapping() -> None:
    console = _styled_console()
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    raw = console.file.getvalue().splitlines()
    plain = [ANSI_SEQUENCE.sub("", line) for line in raw]

    def raw_lines(prefix: str) -> list[str]:
        return [
            line
            for line, text in zip(raw, plain, strict=True)
            if text.startswith(prefix)
        ]

    # valid/checked/ok map to green (32); the label half stays dim (2).
    for prefix in (
        "State: valid",
        "State: ok",
        "State: checked",
        "Classification: valid",
    ):
        lines = raw_lines(prefix)
        assert lines, prefix
        for line in lines:
            assert "\x1b[32m" in line, (prefix, line)
            assert "\x1b[2m" in line, (prefix, line)
    # Boolean words render plain in dim rows (no palette color).
    for line in raw_lines("Venv present: missing"):
        assert "\x1b[33m" not in line
        assert "\x1b[2m" in line


def test_styled_tty_degraded_states_colors_and_empty_findings() -> None:
    console = _styled_console()
    render_diagnostics(console, _degraded_payload(), doctor=False)
    raw = console.file.getvalue().splitlines()
    plain = [ANSI_SEQUENCE.sub("", line) for line in raw]

    def raw_lines(prefix: str) -> list[str]:
        return [
            line
            for line, text in zip(raw, plain, strict=True)
            if text.startswith(prefix)
        ]

    for line in raw_lines("State: missing"):
        assert "\x1b[33m" in line  # warning: yellow
    for line in raw_lines("State: absent"):
        assert "\x1b[34m" in line  # info: blue
    for line in raw_lines("State: unavailable"):
        assert "\x1b[33m" in line
    not_checked = raw_lines("State: not_checked")
    assert len(not_checked) == 2  # reviewers + reconciliation
    for line in not_checked:
        assert "\x1b[34m" in line

    value = console.file.getvalue()
    # No reviewer slots: no empty table.
    assert "Materialized status" not in value
    # No full reconciliation report: no summary rows.
    assert "Entries:" not in value
    # Empty findings render a None row; status renders no debug hint.
    assert "None" in plain
    assert "Debug logging" not in value
    assert "Developer setup" not in value
    assert "Diagnostic: index_corrupt" in value
    for line in raw_lines("Present: missing"):
        assert "\x1b[33m" not in line


def test_styled_tty_findings_render_severity_ordered_and_colored() -> None:
    console = _styled_console()
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    raw = console.file.getvalue().splitlines()
    plain = [ANSI_SEQUENCE.sub("", line) for line in raw]

    def index_for(remedy: str) -> int:
        return next(i for i, line in enumerate(plain) if line.endswith(remedy))

    positions = [
        index_for(remedy)
        for remedy in (
            "the error remedy",
            "first warning",
            "second warning",
            "late info remedy",
        )
    ]
    assert positions == sorted(positions)
    assert "\x1b[31m" in raw[positions[0]]
    assert "\x1b[33m" in raw[positions[1]]
    assert "\x1b[33m" in raw[positions[2]]
    assert "\x1b[34m" in raw[positions[3]]


def test_styled_tty_reviewer_label_rows_and_slot_table() -> None:
    console = presentation.build_console(file=io.StringIO(), no_color=True)
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    value = console.file.getvalue()
    assert "Semantics: shared" in value
    assert "Materialized drift: missing" in value
    lines = value.splitlines()
    header = next(line for line in lines if "Materialized status" in line)
    cells = [cell.strip() for cell in header.split("┃") if cell.strip()]
    assert cells == ["Agent", "Model", "Source", "Materialized status"]
    body_rows = [
        [cell.strip() for cell in line.split("│")[1:-1]]
        for line in lines
        if line.startswith("│")
    ]
    assert body_rows == [
        ["reviewer", "provider/model#opaque", "installation", "matched"],
        ["reviewer-2", "", "installation", "absent"],
    ]


def test_styled_tty_renders_detail_rows_for_valid_payload() -> None:
    console = _styled_console()
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    plain = _plain_lines(console.file.getvalue())
    assert "Version: 9.9.9" in plain
    assert "Path: /managed/harpia" in plain
    assert "Present: present" in plain
    assert "Venv present: missing" in plain
    assert "Detected harnesses: Codex" in plain
    assert "Compatible harnesses: Codex, OpenCode" in plain
    assert "Registered harnesses: none" in plain
    assert "Model preferences: provider/model#opaque" in plain
    assert "Decider provider: none" in plain
    assert "Decider endpoint: none" in plain
    assert "Decider model: provider/model#opaque" in plain
    assert "Decider compute target: unknown" in plain
    assert "Family ID: fam_" + "a" * 32 in plain
    assert "Instance ID: inst_" + "b" * 32 in plain
    assert "Derived from instance ID: none" in plain
    assert "Harnesses: Codex" in plain
    assert "Entries: 2 — 1 matched, 1 stale" in plain
    assert "Anomalies: 1" in plain
    assert "Diagnostic: none" in plain
    assert "Root: /checkout" in plain
    assert "Classification: valid" in plain


def test_non_tty_rendering_is_plain_even_with_force_color(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("FORCE_COLOR", "1")
    console = presentation.build_console(file=io.StringIO())
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    value = console.file.getvalue()
    assert not ANSI_ESCAPE.search(value)
    assert "State: valid" in value
    assert DEBUG_HINT in value


def test_no_color_suppresses_state_colors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NO_COLOR", "1")
    console = presentation.build_console(file=io.StringIO(), force_terminal=True)
    render_diagnostics(console, _full_payload(doctor=True), doctor=True)
    value = console.file.getvalue()
    # rich's native NO_COLOR removes colors; dim/bold attributes remain.
    assert "\x1b[3" not in value
    assert "\x1b[9" not in value
    plain = ANSI_SEQUENCE.sub("", value)
    assert "State: valid" in plain
    assert DEBUG_HINT in plain
