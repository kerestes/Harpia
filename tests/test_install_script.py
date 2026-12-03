from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from harpia.install.cli import main

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "install.sh"


def run_script(
    *args: str,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    process_env = os.environ.copy()
    if env is not None:
        process_env.update(env)
    return subprocess.run(
        [str(SCRIPT), *args],
        cwd=cwd or ROOT,
        env=process_env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_dry_run_is_explicit_and_non_destructive(tmp_path: Path) -> None:
    before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))

    result = run_script("--dry-run", cwd=tmp_path)

    after = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))
    assert result.returncode == 0
    assert "Linux" in result.stdout
    assert "Ollaya" in result.stdout
    assert "/api/tags" in result.stdout
    assert "/api/decide" in result.stdout
    assert "No files" in result.stdout
    assert before == after


def test_dry_run_describes_isolated_managed_venv_and_direct_interpreter() -> None:
    result = run_script("--dry-run")

    assert result.returncode == 0
    assert ".venv" in result.stdout
    assert "platformdirs" in result.stdout
    assert "interpreter directly" in result.stdout
    assert "will not create" in result.stdout
    assert ".env" not in result.stdout


def test_install_requires_the_dry_run_flag() -> None:
    result = run_script()

    assert result.returncode != 0
    assert "--dry-run" in result.stderr


def test_non_linux_is_rejected_before_python_runs(tmp_path: Path) -> None:
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_uname = fake_bin / "uname"
    fake_uname.write_text("#!/bin/sh\nprintf '%s\\n' Darwin\n", encoding="utf-8")
    fake_uname.chmod(0o755)

    result = run_script("--dry-run", cwd=tmp_path, env={"PATH": str(fake_bin)})

    assert result.returncode != 0
    assert "Linux only" in result.stderr


def test_cli_rejects_blank_and_malformed_model_inputs() -> None:
    with pytest.raises(SystemExit):
        main(["--dry-run", "--model", " "])
    with pytest.raises(SystemExit):
        main(["--dry-run", "--preference", "model with spaces"])


def test_shell_dry_run_does_not_invoke_external_ollaya_commands(
    tmp_path: Path,
) -> None:
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    marker = tmp_path / "external-command-called"
    for name in ("curl", "ollaya"):
        executable = fake_bin / name
        executable.write_text(
            f"#!/bin/sh\nprintf '%s' called >> '{marker}'\n",
            encoding="utf-8",
        )
        executable.chmod(0o755)

    result = run_script(
        "--dry-run",
        cwd=tmp_path,
        env={"PATH": f"{fake_bin}{os.pathsep}{os.environ['PATH']}"},
    )

    assert result.returncode == 0, result.stderr
    assert "no external service will be contacted" in result.stdout
    assert not marker.exists()


def test_installer_cli_presents_registration_outcome_once(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    import harpia.install.installer as installer_module
    from harpia.adapters.harness import RegistrationResult

    class FakeInstaller:
        def install(self, request):
            del request
            return installer_module.InstallResult(
                managed_root=tmp_path / "managed",
                virtual_environment=tmp_path / "managed" / ".venv",
                managed_command=tmp_path / "managed" / "bin" / "harpia",
                external_command=tmp_path / "home" / ".local" / "bin" / "harpia",
                managed_mcp_command=tmp_path / "managed" / "bin" / "harpia-mcp",
                external_mcp_command=tmp_path
                / "home"
                / ".local"
                / "bin"
                / "harpia-mcp",
                config_path=tmp_path / "managed" / "config.yml",
                registrations=(
                    RegistrationResult(
                        "OpenCode",
                        "user",
                        "harpia",
                        "completed",
                        {
                            "type": "local",
                            "command": ["harpia-mcp"],
                            "protocol": "2026-07-28",
                        },
                        message="",
                        owned=True,
                    ),
                ),
            )

    monkeypatch.setattr(installer_module, "build_production_installer", FakeInstaller)
    monkeypatch.setattr(
        "harpia.config.paths.managed_installation_path", lambda: tmp_path / "managed"
    )
    assert installer_module.main(["--apply", "--repo-root", str(tmp_path)]) == 0
    output = capsys.readouterr().out
    assert output.count("MCP registration (OpenCode)") == 1
    assert "registration completed" in output
    assert "verified configuration" not in output
    assert "connected" not in output
