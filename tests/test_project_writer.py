from pathlib import Path

import pytest

from harpia.scaffolding import writer
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)


def test_replacement_snapshot_refuses_target_removed_after_plan_validation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "metadata"
    target.write_bytes(b"original")
    ensure_parent = writer._ensure_parent

    def remove_target(transaction, parent):  # type: ignore[no-untyped-def]
        ensure_parent(transaction, parent)
        target.unlink()

    monkeypatch.setattr(writer, "_ensure_parent", remove_target)
    with pytest.raises(ProjectWriteError):
        write_project_files(
            ProjectWritePlan(tmp_path, (ProjectFile(target, "new", True, b"original"),))
        )
    assert not target.exists()


@pytest.mark.parametrize("failure_name", ["second.md", "third.md"])
def test_project_writer_rolls_back_at_each_write_point(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure_name: str
) -> None:
    original = writer._write_file

    def fail_at_target(transaction, target: Path, content: str) -> None:
        if target.name == failure_name:
            raise OSError(f"injected failure for {target.name}")
        original(transaction, target, content)

    monkeypatch.setattr(writer, "_write_file", fail_at_target)
    plan = ProjectWritePlan(
        tmp_path,
        tuple(
            ProjectFile(tmp_path / name, name)
            for name in ("first.md", "second.md", "third.md")
        ),
    )

    with pytest.raises(ProjectWriteError, match="rolled back"):
        write_project_files(plan)

    assert list(tmp_path.iterdir()) == []


def test_project_writer_preserves_existing_files_and_reports_rollback_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    existing_directory = tmp_path / "existing"
    existing_directory.mkdir()
    existing_file = existing_directory / "user.txt"
    existing_file.write_text("owned", encoding="utf-8")
    original_write = writer._write_file

    def fail_on_second(transaction, target: Path, content: str) -> None:
        if target.name == "second.txt":
            raise OSError("injected write failure")
        original_write(transaction, target, content)

    original_remove = writer._remove_created_file

    def fail_rollback(path: Path) -> None:
        if path.name == "first.txt":
            raise OSError("injected rollback failure")
        original_remove(path)

    monkeypatch.setattr(writer, "_write_file", fail_on_second)
    monkeypatch.setattr(writer, "_remove_created_file", fail_rollback)
    plan = ProjectWritePlan(
        tmp_path,
        (
            ProjectFile(existing_directory / "first.txt", "generated"),
            ProjectFile(existing_directory / "second.txt", "generated"),
        ),
    )

    with pytest.raises(ProjectWriteError) as raised:
        write_project_files(plan)

    error = raised.value
    assert error.recovery_paths == (existing_directory / "first.txt",)
    assert str(existing_directory) in str(error)
    assert str(existing_directory / "first.txt") in str(error)
    assert existing_file.read_text(encoding="utf-8") == "owned"


def test_writer_restores_confirmed_replacement_bytes_and_permissions_on_rollback(
    tmp_path: Path,
) -> None:
    target = tmp_path / "owned.md"
    target.write_bytes(b"original\x00bytes")
    target.chmod(0o640)
    original_mode = target.stat().st_mode & 0o777
    plan = ProjectWritePlan(
        tmp_path,
        (
            ProjectFile(target, "replacement", replace_existing=True),
            ProjectFile(tmp_path / "later.md", "later"),
        ),
    )
    transaction = write_project_files(ProjectWritePlan(tmp_path, (plan.files[0],)))

    transaction.rollback()

    assert target.read_bytes() == b"original\x00bytes"
    assert target.stat().st_mode & 0o777 == original_mode


def test_writer_rejects_symlink_and_non_regular_replacement_targets(
    tmp_path: Path,
) -> None:
    destination = tmp_path / "destination"
    destination.write_text("untouched", encoding="utf-8")
    link = tmp_path / "link"
    link.symlink_to(destination)
    directory = tmp_path / "directory"
    directory.mkdir()

    for target in (link, directory):
        plan = ProjectWritePlan(
            tmp_path, (ProjectFile(target, "replacement", replace_existing=True),)
        )
        with pytest.raises(ProjectWriteError):
            write_project_files(plan)
    assert link.is_symlink()
    assert destination.read_text(encoding="utf-8") == "untouched"
    assert directory.is_dir()


@pytest.mark.parametrize("redirect_outside", [False, True])
def test_writer_rejects_symlinked_parent_without_redirecting_writes(
    tmp_path: Path, redirect_outside: bool
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    destination = tmp_path / "outside" if redirect_outside else root / "destination"
    destination.mkdir()
    existing = destination / "existing.txt"
    existing.write_text("untouched", encoding="utf-8")
    link = root / "redirect"
    link.symlink_to(destination, target_is_directory=True)
    planned_target = link / "existing.txt"
    planned_new_file = link / "new.txt"

    with pytest.raises(ProjectWriteError, match="symlink"):
        write_project_files(
            ProjectWritePlan(
                root,
                (
                    ProjectFile(planned_target, "replacement", replace_existing=True),
                    ProjectFile(planned_new_file, "new"),
                ),
            )
        )

    assert existing.read_text(encoding="utf-8") == "untouched"
    assert not planned_new_file.exists()
    assert not (destination / "new.txt").exists()
    expected_root_entries = {"redirect"}
    if not redirect_outside:
        expected_root_entries.add("destination")
    assert {path.name for path in root.iterdir()} == expected_root_entries
