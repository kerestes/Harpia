from __future__ import annotations

import io
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import pytest

from harpia.install.contracts import CommandResult
from harpia.install.updater import UpdateError, Updater


@dataclass
class FakeRunner:
    fail_on: str | None = None
    calls: list[tuple[str, ...]] | None = None
    invocations: list[
        tuple[tuple[str, ...], Path | None, dict[str, str] | None]
    ] | None = None

    def __post_init__(self) -> None:
        if self.calls is None:
            self.calls = []
        if self.invocations is None:
            self.invocations = []

    def run(
        self,
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        command = tuple(args)
        assert self.calls is not None
        assert self.invocations is not None
        self.calls.append(command)
        self.invocations.append((command, cwd, env))
        if "wheel" in command:
            source = Path(command[-1])
            assert not (source / "build").exists()
            assert not (source / "dist").exists()
            assert not (source / "sample.egg-info").exists()
            assert not (source / ".venv").exists()
            wheel_dir = Path(command[command.index("--wheel-dir") + 1])
            wheel_dir.mkdir(parents=True, exist_ok=True)
            (wheel_dir / "harpia-test.whl").write_bytes(b"wheel")
        if self.fail_on is not None and any(
            self.fail_on in item for item in command
        ):
            return CommandResult(returncode=1, stderr=f"failed {self.fail_on}")
        return CommandResult(returncode=0)

    def run_shell(self, command: str) -> CommandResult:
        raise AssertionError(f"shell execution is not allowed: {command}")


class FakeVenvBuilder:
    def __init__(self) -> None:
        self.paths: list[Path] = []

    def create(self, path: Path) -> None:
        self.paths.append(path)
        (path / "bin").mkdir(parents=True)
        interpreter = path / "bin" / "python"
        interpreter.write_text("python", encoding="utf-8")
        interpreter.chmod(0o755)


def make_checkout(tmp_path: Path) -> Path:
    checkout = tmp_path / "checkout"
    (checkout / "src" / "harpia").mkdir(parents=True)
    (checkout / ".git").mkdir()
    (checkout / "libraries" / "agents").mkdir(parents=True)
    (checkout / "libraries" / "skills").mkdir(parents=True)
    (checkout / "libraries" / "agents" / "registry.yml").write_text(
        "schema_version: 1\n", encoding="utf-8"
    )
    (checkout / "libraries" / "skills" / "registry.yml").write_text(
        "schema_version: 1\n", encoding="utf-8"
    )
    (checkout / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'harpia-framework'\n"
        "version = '0.1.0'\n"
        "[project.scripts]\n"
        "harpia = 'harpia.adapters.cli.app:main'\n"
        "harpia-mcp = 'harpia.adapters.mcp.server:main'\n",
        encoding="utf-8",
    )
    (checkout / "src" / "harpia" / "__init__.py").write_text("", encoding="utf-8")
    return checkout


def make_active_installation(tmp_path: Path) -> Path:
    managed = tmp_path / "managed"
    (managed / ".venv" / "bin").mkdir(parents=True)
    interpreter = managed / ".venv" / "bin" / "python"
    interpreter.write_text("old", encoding="utf-8")
    interpreter.chmod(0o755)
    (managed / "config.yml").write_text("keep: true\n", encoding="utf-8")
    return managed


def make_updater(runner: FakeRunner | None = None) -> tuple[Updater, FakeRunner]:
    actual = runner or FakeRunner()
    return Updater(runner=actual, venv_builder=FakeVenvBuilder()), actual


def test_builder_failure_reports_one_prefix_and_preserves_active(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import updater as updater_module

    class BrokenBuilder:
        def create(self, path: Path) -> None:
            path.mkdir()
            raise RuntimeError("base Python unavailable")

    managed = make_active_installation(tmp_path)
    instance = Updater(runner=FakeRunner(), venv_builder=BrokenBuilder())
    monkeypatch.setattr(updater_module, "build_production_updater", lambda: instance)
    assert updater_module.main(make_checkout(tmp_path), managed) == 1
    assert capsys.readouterr().err.count("Harpia update failed:") == 1
    assert (managed / ".venv/bin/python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))


def test_successful_update_suggests_dev_setup_without_running_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.install import updater as updater_module

    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, _ = make_updater()
    monkeypatch.setattr(updater_module, "build_production_updater", lambda: updater)

    assert updater_module.main(checkout, managed) == 0

    output = capsys.readouterr().out
    assert "Next step: run harpia dev setup" in output
    assert not (checkout / ".harpia").exists()
    assert not (checkout / ".opencode").exists()


def test_terminal_update_displays_lifecycle_stages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys

    from harpia.install import updater as updater_module

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    output = Terminal()
    monkeypatch.setattr(sys, "stdout", output)
    instance, _ = make_updater()
    monkeypatch.setattr(updater_module, "build_production_updater", lambda: instance)
    assert (
        updater_module.main(make_checkout(tmp_path), make_active_installation(tmp_path))
        == 0
    )
    assert output.getvalue().count("██╗  ██╗") == 1
    assert "Creating candidate virtual environment" in output.getvalue()
    assert "Running final verification after promotion" in output.getvalue()


@pytest.mark.parametrize("width", [30, 80])
def test_update_survives_ascii_terminal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, width: int
) -> None:
    import os
    import sys

    from harpia.install import updater as updater_module

    class AsciiTerminal(io.TextIOWrapper):
        def isatty(self) -> bool:
            return True

        def fileno(self) -> int:
            return 1

    raw = io.BytesIO()
    output = AsciiTerminal(raw, encoding="ascii", errors="strict", write_through=True)
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(
        os, "get_terminal_size", lambda fd: os.terminal_size((width, 24))
    )
    instance, _ = make_updater()
    monkeypatch.setattr(updater_module, "build_production_updater", lambda: instance)
    managed = make_active_installation(tmp_path)
    assert updater_module.main(make_checkout(tmp_path), managed) == 0
    assert b"HARPIA" in raw.getvalue()
    assert b"Running final verification after promotion" in raw.getvalue()
    assert (managed / ".venv" / "bin" / "python").read_text() == "python"


def test_update_entrypoint_interrupt_stops_activity_and_restores_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys
    import threading

    from harpia.install import updater as updater_module

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    output = Terminal()
    monkeypatch.setattr(sys, "stdout", output)
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    original_run = runner.run
    checks = 0

    def interrupt(args, *, cwd=None, env=None):
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                assert "Running final verification after promotion" in output.getvalue()
                raise KeyboardInterrupt
        return original_run(args, cwd=cwd, env=env)

    runner.run = interrupt  # type: ignore[method-assign]
    instance, _ = make_updater(runner)
    monkeypatch.setattr(updater_module, "build_production_updater", lambda: instance)
    before = set(threading.enumerate())
    with pytest.raises(KeyboardInterrupt):
        updater_module.main(checkout, managed)
    assert set(threading.enumerate()) <= before
    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))


def test_invalid_checkout_fails_before_managed_mutation(tmp_path: Path) -> None:
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    builder = FakeVenvBuilder()
    updater = Updater(runner=runner, venv_builder=builder)

    with pytest.raises(UpdateError, match="valid Harpia source checkout"):
        updater.update(
            repository_root=tmp_path / "not-a-checkout", managed_root=managed
        )

    assert builder.paths == []
    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))


def test_update_builds_clean_candidate_and_preserves_unrelated_files(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    for name in ("build", "dist", "sample.egg-info", ".venv"):
        (checkout / name).mkdir()
        (checkout / name / "generated").write_text("ignore", encoding="utf-8")
    managed = make_active_installation(tmp_path)
    updater, runner = make_updater()

    result = updater.update(repository_root=checkout, managed_root=managed)

    assert result.virtual_environment == managed / ".venv"
    assert (managed / ".venv" / "bin" / "python").read_text() == "python"
    assert (managed / "config.yml").read_text() == "keep: true\n"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))
    assert any("pip" in call and "check" in call for call in runner.calls or [])
    assert any(
        "harpia.adapters.cli.app" in " ".join(call)
        for call in runner.calls or []
    )
    assert any(
        "harpia.adapters.mcp.server" in " ".join(call)
        for call in runner.calls or []
    )


def test_candidate_verification_failure_leaves_active_environment_unchanged(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, _ = make_updater(FakeRunner(fail_on="check"))

    with pytest.raises(UpdateError, match="pip check failed"):
        updater.update(repository_root=checkout, managed_root=managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))


def test_final_verification_failure_restores_previous_environment(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    original_run = runner.run
    checks = 0

    def fail_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                return CommandResult(returncode=1, stderr="final import failed")
        return original_run(args, cwd=cwd, env=env)

    runner.run = fail_final_import  # type: ignore[method-assign]
    updater, _ = make_updater(runner)

    with pytest.raises(UpdateError, match="previous environment restored"):
        updater.update(repository_root=checkout, managed_root=managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert (managed / "config.yml").read_text() == "keep: true\n"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))


def test_invalid_active_environment_fails_before_candidate_creation(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = tmp_path / "managed"
    managed.mkdir()
    builder = FakeVenvBuilder()
    runner = FakeRunner()
    updater = Updater(runner=runner, venv_builder=builder)

    with pytest.raises(UpdateError, match="active Harpia managed installation"):
        updater.update(checkout, managed)

    assert builder.paths == []
    assert runner.calls == []


def test_candidate_import_failure_keeps_active_environment(tmp_path: Path) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, _ = make_updater(
        FakeRunner(fail_on="import harpia.adapters.cli.app")
    )

    with pytest.raises(UpdateError, match="CLI import verification failed"):
        updater.update(checkout, managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))


def test_rollback_failure_reports_recovery_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    original_run = runner.run
    checks = 0

    def fail_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                return CommandResult(returncode=1, stderr="final import failed")
        return original_run(args, cwd=cwd, env=env)

    runner.run = fail_final_import  # type: ignore[method-assign]
    updater, _ = make_updater(runner)
    monkeypatch.setattr(
        updater,
        "_restore_previous",
        lambda **kwargs: [OSError("restore unavailable")],
    )

    with pytest.raises(UpdateError, match="final import failed; recovery failed"):
        updater.update(checkout, managed)


def test_lookalike_checkout_fails_canonical_metadata_validation(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "lookalike"
    (checkout / "src" / "harpia").mkdir(parents=True)
    (checkout / "src" / "harpia" / "__init__.py").write_text("", encoding="utf-8")
    (checkout / "pyproject.toml").write_text(
        "[project]\nname = 'harpia-framework'\nversion = '0.1.0'\n",
        encoding="utf-8",
    )
    managed = make_active_installation(tmp_path)
    builder = FakeVenvBuilder()

    with pytest.raises(UpdateError, match="canonical Harpia source checkout"):
        Updater(runner=FakeRunner(), venv_builder=builder).update(checkout, managed)

    assert builder.paths == []
    assert (managed / ".venv" / "bin" / "python").read_text() == "old"


def test_invalid_utf8_metadata_uses_bounded_cli_failure_path(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    checkout = make_checkout(tmp_path)
    (checkout / "pyproject.toml").write_bytes(b"[project]\nname = '\xff'\n")
    managed = make_active_installation(tmp_path)

    from harpia.install import updater as updater_module

    assert updater_module.main(checkout, managed) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("Harpia update failed:")
    assert "Traceback" not in captured.err
    assert (managed / ".venv" / "bin" / "python").read_text() == "old"


@pytest.mark.parametrize("managed_factory", ["same", "inside"])
def test_source_and_managed_root_overlap_fails_before_candidate_creation(
    tmp_path: Path, managed_factory: str
) -> None:
    checkout = make_checkout(tmp_path)
    managed = checkout if managed_factory == "same" else checkout / "managed"
    if managed_factory == "inside":
        (managed / ".venv" / "bin").mkdir(parents=True)
        interpreter = managed / ".venv" / "bin" / "python"
        interpreter.write_text("old", encoding="utf-8")
        interpreter.chmod(0o755)
    builder = FakeVenvBuilder()

    with pytest.raises(UpdateError, match="overlaps"):
        Updater(runner=FakeRunner(), venv_builder=builder).update(
            checkout, managed
        )

    assert builder.paths == []


def test_source_inside_managed_root_fails_before_candidate_creation(
    tmp_path: Path,
) -> None:
    managed = tmp_path / "managed"
    checkout = make_checkout(managed)
    (managed / ".venv" / "bin").mkdir(parents=True)
    interpreter = managed / ".venv" / "bin" / "python"
    interpreter.write_text("old", encoding="utf-8")
    interpreter.chmod(0o755)
    builder = FakeVenvBuilder()

    with pytest.raises(UpdateError, match="overlaps"):
        Updater(runner=FakeRunner(), venv_builder=builder).update(checkout, managed)

    assert builder.paths == []


def test_symlinked_managed_ancestor_fails_before_candidate_creation(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    actual_parent = tmp_path / "actual-parent"
    managed = actual_parent / "managed"
    (managed / ".venv" / "bin").mkdir(parents=True)
    interpreter = managed / ".venv" / "bin" / "python"
    interpreter.write_text("old", encoding="utf-8")
    interpreter.chmod(0o755)
    link_parent = tmp_path / "linked-parent"
    link_parent.symlink_to(actual_parent, target_is_directory=True)
    builder = FakeVenvBuilder()

    with pytest.raises(UpdateError, match="symlink"):
        Updater(runner=FakeRunner(), venv_builder=builder).update(
            checkout, link_parent / "managed"
        )

    assert builder.paths == []


def test_active_interpreter_must_be_executable_and_functional(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    (managed / ".venv" / "bin" / "python").chmod(0o644)
    builder = FakeVenvBuilder()
    runner = FakeRunner(fail_on="--version")

    with pytest.raises(UpdateError, match="active Harpia interpreter"):
        Updater(runner=runner, venv_builder=builder).update(checkout, managed)

    assert builder.paths == []


def test_active_interpreter_must_be_functional_before_candidate_creation(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner(fail_on="--version")
    builder = FakeVenvBuilder()

    with pytest.raises(UpdateError, match="active Harpia interpreter"):
        Updater(runner=runner, venv_builder=builder).update(checkout, managed)

    assert builder.paths == []
    assert len(runner.calls or []) == 1


def test_verification_is_neutral_and_removes_import_path_overrides(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    monkeypatch.setenv("PYTHONPATH", str(checkout))
    monkeypatch.setenv("PYTHONHOME", str(tmp_path / "not-python"))
    updater, runner = make_updater()

    updater.update(checkout, managed)

    checks = [
        (command, cwd, env)
        for command, cwd, env in runner.invocations or []
        if "-c" in command or ("-m" in command and "check" in command)
    ]
    assert checks
    for command, cwd, env in checks:
        assert cwd != checkout
        assert cwd == Path(tempfile.gettempdir())
        assert env is not None
        assert "PYTHONPATH" not in env
        assert "PYTHONHOME" not in env
        assert "-I" in command


def test_package_commands_are_neutral_and_sanitized(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    monkeypatch.setenv("PYTHONPATH", str(checkout))
    monkeypatch.setenv("PYTHONHOME", str(tmp_path / "not-python"))
    monkeypatch.setenv("PYTHONSTARTUP", str(checkout / "startup.py"))
    updater, runner = make_updater()

    updater.update(checkout, managed)

    package_commands = [
        (command, cwd, env)
        for command, cwd, env in runner.invocations or []
        if "-m" in command and "pip" in command
        and ("wheel" in command or "install" in command)
    ]
    assert len(package_commands) == 2
    for command, cwd, env in package_commands:
        assert cwd == Path(tempfile.gettempdir())
        assert env is not None
        assert "PYTHONPATH" not in env
        assert "PYTHONHOME" not in env
        assert "PYTHONSTARTUP" not in env
        assert "-I" in command
        assert Path(command[-1]).is_absolute()
        assert Path(command[-1]) != cwd


def test_interruption_during_final_verification_restores_previous_environment(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    original_run = runner.run
    final_checks = 0

    def interrupt_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal final_checks
        if "-c" in args:
            final_checks += 1
            if final_checks == 3:
                raise KeyboardInterrupt()
        return original_run(args, cwd=cwd, env=env)

    runner.run = interrupt_final_import  # type: ignore[method-assign]

    with pytest.raises(KeyboardInterrupt):
        make_updater(runner)[0].update(checkout, managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))


def test_interruption_after_active_to_backup_rename_restores_previous_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, _ = make_updater()

    original_rename = Path.rename

    def interrupt_after_active_rename(self: Path, target: Path) -> Path:
        result = original_rename(self, target)
        if self == managed / ".venv" and target.parent == managed:
            raise KeyboardInterrupt()
        return result

    monkeypatch.setattr(Path, "rename", interrupt_after_active_rename)

    with pytest.raises(KeyboardInterrupt):
        updater.update(checkout, managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "old"
    assert not list(managed.glob(".venv.update-*"))
    assert not list(managed.glob(".venv.backup-*"))


def test_backup_is_validated_before_promoted_environment_is_moved(
    tmp_path: Path,
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    runner = FakeRunner()
    original_run = runner.run
    removed = False

    def remove_backup_before_final_check(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal removed
        if "-c" in args and not removed:
            removed = True
            for backup in managed.glob(".venv.backup-*"):
                backup.rename(backup.with_name(backup.name + "-gone"))
        return original_run(args, cwd=cwd, env=env)

    runner.run = remove_backup_before_final_check  # type: ignore[method-assign]
    checks = 0

    def fail_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                remove_backup_before_final_check(args, cwd=cwd, env=env)
                return CommandResult(
                    returncode=1, stderr="final import failed"
                )
        return original_run(args, cwd=cwd, env=env)

    runner.run = fail_final_import  # type: ignore[method-assign]

    with pytest.raises(UpdateError, match="recovery failed"):
        make_updater(runner)[0].update(checkout, managed)

    assert (managed / ".venv" / "bin" / "python").read_text() == "python"


def test_restore_success_with_cleanup_warning_is_distinguished(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, runner = make_updater(FakeRunner())
    original_run = runner.run
    checks = 0

    def fail_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                return CommandResult(
                    returncode=1, stderr="final import failed"
                )
        return original_run(args, cwd=cwd, env=env)

    runner.run = fail_final_import  # type: ignore[method-assign]
    from harpia.install import updater as updater_module

    original_remove = updater_module._remove_path

    def warn_on_failed_path(path: Path) -> None:
        if "failed-" in path.name:
            raise OSError("failed cleanup")
        original_remove(path)

    monkeypatch.setattr(updater_module, "_remove_path", warn_on_failed_path)

    with pytest.raises(UpdateError) as error:
        updater.update(checkout, managed)

    assert "previous environment restored" in str(error.value)
    assert "cleanup warning" in str(error.value)
    assert "recovery failed" not in str(error.value)


def test_restore_and_cleanup_failures_report_both_diagnostics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = make_checkout(tmp_path)
    managed = make_active_installation(tmp_path)
    updater, runner = make_updater()
    original_run = runner.run
    checks = 0

    def fail_final_import(
        args: Sequence[str],
        *,
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> CommandResult:
        nonlocal checks
        if "-c" in args:
            checks += 1
            if checks == 3:
                return CommandResult(returncode=1, stderr="final import failed")
        return original_run(args, cwd=cwd, env=env)

    runner.run = fail_final_import  # type: ignore[method-assign]
    from harpia.install import updater as updater_module

    monkeypatch.setattr(
        updater,
        "_restore_previous",
        lambda **kwargs: updater_module._RecoveryOutcome(
            restore_errors=(OSError("restore unavailable"),),
            cleanup_warnings=(OSError("restore cleanup unavailable"),),
        ),
    )

    with pytest.raises(UpdateError) as error:
        updater.update(checkout, managed)

    message = str(error.value)
    assert "recovery failed: restore unavailable" in message
    assert "cleanup warning: restore cleanup unavailable" in message
