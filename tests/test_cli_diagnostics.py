import json
import os
import shlex
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from harpia.adapters.cli.app import app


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
    text_rows = {
        key: json.loads(value)
        for key, value in (line.split(": ", 1) for line in text.stdout.splitlines())
    }
    assert text_rows == parsed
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
        assert result.exit_code != 0
        assert "missing" not in result.output


def test_text_and_json_correspond_and_network_is_not_used(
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
        parsed_text = {
            key: json.loads(value)
            for key, value in (line.split(": ", 1) for line in text.stdout.splitlines())
        }
        assert parsed_text == json.loads(machine.stdout)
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
