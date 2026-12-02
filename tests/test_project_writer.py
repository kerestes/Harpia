from pathlib import Path

import pytest

from harpia.scaffolding import writer
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)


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
