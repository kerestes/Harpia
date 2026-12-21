from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

import pytest

from harpia.logging import configure_logging, log_process_start


def test_logging_configures_stderr_and_debug_rotating_file(
    tmp_path: Path, monkeypatch, capsys
):
    monkeypatch.setenv("HARPIA_LOG_LEVEL", "warning")
    logger = configure_logging(managed_root=tmp_path)

    assert logger.level == logging.DEBUG
    logger.debug("debug detail")
    logger.warning("warning detail")
    for handler in logger.handlers:
        handler.flush()

    output = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    assert "debug detail" in output
    assert "warning detail" in output
    stderr = capsys.readouterr().err
    assert "debug detail" not in stderr
    assert "warning detail" in stderr
    file_handler = next(
        handler
        for handler in logger.handlers
        if isinstance(handler, logging.handlers.RotatingFileHandler)
    )
    assert file_handler.maxBytes == 5 * 1024 * 1024
    assert file_handler.backupCount == 3
    file_handler.maxBytes = 256
    for index in range(10):
        logger.debug("rotation record %s %s", index, "x" * 80)
    file_handler.flush()
    assert (tmp_path / "runtime" / "logs" / "harpia.log.1").exists()


def test_process_start_is_quiet_on_stderr_at_default_level(
    tmp_path: Path, monkeypatch, capsys
):
    monkeypatch.delenv("HARPIA_LOG_LEVEL", raising=False)
    logger = configure_logging(managed_root=tmp_path)

    log_process_start(logger, "CLI", command="version")

    stderr = capsys.readouterr().err
    assert "Starting Harpia CLI" not in stderr
    assert "Starting Harpia CLI" in (
        tmp_path / "runtime" / "logs" / "harpia.log"
    ).read_text()


def test_process_start_is_visible_on_stderr_at_debug_level(
    tmp_path: Path, monkeypatch, capsys
):
    monkeypatch.setenv("HARPIA_LOG_LEVEL", "DEBUG")
    logger = configure_logging(managed_root=tmp_path)

    log_process_start(logger, "MCP server")

    assert "Starting Harpia MCP server" in capsys.readouterr().err


def test_logging_setup_is_idempotent_and_import_has_no_side_effects(tmp_path: Path):
    import importlib

    import harpia.logging as logging_module

    importlib.reload(logging_module)
    assert not (tmp_path / "runtime").exists()
    logger = logging_module.configure_logging(managed_root=tmp_path)
    handlers = tuple(logger.handlers)
    assert logging_module.configure_logging(managed_root=tmp_path) is logger
    assert tuple(logger.handlers) == handlers


def test_logging_file_failure_keeps_stderr_and_warns(
    tmp_path: Path, monkeypatch, capsys
):
    from harpia import logging as logging_module

    def fail(*args, **kwargs):
        raise OSError("unavailable")

    monkeypatch.setattr(logging_module, "_create_file_handler", fail)
    logger = configure_logging(managed_root=tmp_path)
    logger.info("still running")
    stderr = capsys.readouterr().err
    assert "still running" in stderr
    assert "using stderr only" in stderr


def test_invalid_level_warns_and_falls_back_to_info(
    tmp_path: Path, monkeypatch, capsys
):
    monkeypatch.setenv("HARPIA_LOG_LEVEL", "not-a-level")
    logger = configure_logging(managed_root=tmp_path)
    logger.debug("hidden")
    logger.info("visible")
    err = capsys.readouterr().err
    assert "Invalid HARPIA_LOG_LEVEL" in err
    assert "hidden" not in err
    assert "visible" in err


def test_logging_rejects_symlinked_directory_and_active_log_without_touching_target(
    tmp_path: Path,
):
    outside = tmp_path / "outside"
    outside.mkdir()
    root = tmp_path / "managed"
    root.mkdir()
    (root / "runtime").symlink_to(outside, target_is_directory=True)
    logger = configure_logging(managed_root=root)
    logger.info("directory secret")
    assert not list(outside.iterdir())
    outside_log = outside / "logs" / "harpia.log"
    assert not outside_log.exists()


def test_logging_rejects_symlinked_active_file(tmp_path: Path):
    root = tmp_path / "managed"
    log_dir = root / "runtime" / "logs"
    log_dir.mkdir(parents=True)
    outside = tmp_path / "outside.log"
    outside.write_text("untouched")
    (log_dir / "harpia.log").symlink_to(outside)
    logger = configure_logging(managed_root=root)
    logger.info("must not escape")
    assert outside.read_text() == "untouched"
    assert "must not escape" not in outside.read_text()


def test_logging_creates_private_directory_and_log_modes(tmp_path: Path):
    root = tmp_path / "managed"
    logger = configure_logging(managed_root=root)
    for handler in logger.handlers:
        handler.flush()
    assert root.stat().st_mode & 0o777 == 0o700
    assert (root / "runtime").stat().st_mode & 0o777 == 0o700
    assert (root / "runtime" / "logs").stat().st_mode & 0o777 == 0o700
    assert (root / "runtime" / "logs" / "harpia.log").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("component", ["root", "runtime", "logs"])
def test_logging_symlinked_path_component_fails_closed(
    tmp_path: Path, component: str, capsys
):
    root = tmp_path / "managed"
    outside = tmp_path / "outside"
    outside.mkdir()
    if component == "root":
        root.symlink_to(outside, target_is_directory=True)
    else:
        root.mkdir()
        if component == "runtime":
            (root / "runtime").symlink_to(outside, target_is_directory=True)
        else:
            (root / "runtime").mkdir()
            (root / "runtime" / "logs").symlink_to(
                outside, target_is_directory=True
            )

    logger = configure_logging(managed_root=root)
    logger.info("stderr remains available")

    assert not list(outside.iterdir())
    assert "stderr remains available" in capsys.readouterr().err


def test_process_provenance_uses_safe_parent_comm_and_unknown_fallback(
    monkeypatch, tmp_path: Path
) -> None:
    import harpia.logging as logging_module

    monkeypatch.setattr(logging_module.os, "getpid", lambda: 21)
    monkeypatch.setattr(logging_module.os, "getppid", lambda: 9)
    monkeypatch.setattr(logging_module, "_parent_executable", lambda ppid: "parent-app")
    assert logging_module.process_provenance() == {
        "pid": 21,
        "ppid": 9,
        "parent": "parent-app",
    }
    monkeypatch.setattr(logging_module, "_parent_executable", lambda ppid: "unknown")
    assert logging_module.process_provenance()["parent"] == "unknown"
