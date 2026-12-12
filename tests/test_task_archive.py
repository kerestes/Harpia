"""Focused tests for promote_task archival of the signed current task."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
import yaml

from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.engine.requests import PromoteTaskRequest
from harpia.engine.use_cases.promote_task import (
    PromoteTaskError,
    promote_task,
)

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"

HEADER = """---
signature_version: 2
task_id: TASK-1
kind: standard
status: active
date: '2026-12-05'
module: archive
objective: Archive the completed task
scope_summary: Promotion of the signed task and findings
keywords: [archive]
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
"""

BODY = "# Task body\r\n\r\nVerifier sentinel body.\r\n- [x] Done.\r\n"


def _write_instance(root: Path) -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {FAMILY_ID}
  family_name: Example
  instance_id: {INSTANCE_ID}
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: null
project:
  name: Example
stack: {{id: null, catalog_version: null}}
harnesses: [Codex]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )


def _write_current(root: Path, *, header: str = HEADER, body: str = BODY) -> Path:
    target = root / ".harpia" / "tasks" / "current.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((header + body).encode("utf-8"))
    return target


def _request(root: Path, **overrides: object) -> PromoteTaskRequest:
    values: dict[str, object] = {
        "directory": root,
        "status": "promoted",
        "result_summary": "Archived the task.",
        "verification_summary": "Focused tests passed.",
    }
    values.update(overrides)
    return PromoteTaskRequest(**values)  # type: ignore[arg-type]


def _tree(root: Path) -> tuple[dict[str, bytes], set[str]]:
    files: dict[str, bytes] = {}
    dirs: set[str] = set()
    for path in sorted(root.rglob("*")):
        relative = str(path.relative_to(root))
        if path.is_symlink():
            files[relative] = b"\x00symlink\x00" + str(path.readlink()).encode()
        elif path.is_dir():
            dirs.add(relative)
        elif path.is_file():
            files[relative] = path.read_bytes()
    return files, dirs


def _finalized_header_bytes(archived: bytes) -> bytes:
    lines = archived.splitlines(keepends=True)
    closing = next(
        index
        for index, line in enumerate(lines[1:], 1)
        if line.rstrip(b"\r\n") == b"---"
    )
    return b"".join(lines[: closing + 1])


def test_promote_archives_finalized_task_and_bundle_verbatim(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    current = _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    reviewer_bytes = b"---\nnot valid front matter at all\n\xff\xfe binary body\n"
    (bundle / "reviewer.md").write_bytes(reviewer_bytes)
    (bundle / "qa-regression-reviewer.md").write_text("qa report\n", encoding="utf-8")
    (bundle / "notes.txt").write_text("not a participant\n", encoding="utf-8")
    index = tmp_path / "coordination" / "index.yml"
    index.parent.mkdir(parents=True)
    index.write_bytes(b"sentinel coordination index\n")
    objectives = root / ".harpia/context/objectives.md"
    objectives.parent.mkdir(parents=True)
    objectives.write_text("sentinel objectives\n", encoding="utf-8")

    result = promote_task(_request(root))

    archived = root / ".harpia/tasks/past/2026-12-05-TASK-1.md"
    archived_bytes = archived.read_bytes()
    assert result.outcome == "created"
    assert result.task_id == "TASK-1"
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.resolved_root == root.resolve()
    assert result.archived_task_path == archived.resolve()
    assert result.findings_bundle_path == (
        root / ".harpia/tasks/past/findings/TASK-1"
    ).resolve()
    assert result.status == "promoted"
    assert result.archive_date == "2026-12-05"
    assert result.participants == ("qa-regression-reviewer", "reviewer")
    header_bytes = _finalized_header_bytes(archived_bytes)
    assert result.header_sha256 == hashlib.sha256(header_bytes).hexdigest()
    assert result.archived_task_sha256 == hashlib.sha256(archived_bytes).hexdigest()
    metadata = yaml.safe_load(header_bytes.decode("utf-8").split("---", 2)[1])
    assert metadata["task_id"] == "TASK-1"
    assert metadata["status"] == "promoted"
    assert metadata["date"] == "2026-12-05"
    assert metadata["result_summary"] == "Archived the task."
    assert metadata["verification_summary"] == "Focused tests passed."
    assert archived_bytes[len(header_bytes) :] == BODY.encode("utf-8")
    dest_bundle = root / ".harpia/tasks/past/findings/TASK-1"
    assert (dest_bundle / "reviewer.md").read_bytes() == reviewer_bytes
    assert (dest_bundle / "qa-regression-reviewer.md").read_bytes() == b"qa report\n"
    assert (dest_bundle / "notes.txt").read_bytes() == b"not a participant\n"
    assert not current.exists()
    assert not bundle.exists()
    assert index.read_bytes() == b"sentinel coordination index\n"
    assert objectives.read_text(encoding="utf-8") == "sentinel objectives\n"


def test_promote_without_bundle_archives_task_alone(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    index = tmp_path / "coordination" / "index.yml"

    result = promote_task(_request(root))

    assert result.outcome == "created"
    assert result.findings_bundle_path is None
    assert result.participants == ()
    assert (root / ".harpia/tasks/past/2026-12-05-TASK-1.md").is_file()
    assert not (root / ".harpia/tasks/current.md").exists()
    assert not index.exists()


def test_promote_with_empty_bundle_archives_empty_bundle(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    (root / ".harpia/tasks/findings/TASK-1").mkdir(parents=True)

    result = promote_task(_request(root))

    dest_bundle = root / ".harpia/tasks/past/findings/TASK-1"
    assert result.findings_bundle_path == dest_bundle.resolve()
    assert result.participants == ()
    assert dest_bundle.is_dir()
    assert list(dest_bundle.iterdir()) == []
    assert not (root / ".harpia/tasks/findings/TASK-1").exists()


def test_promote_deprecated_with_replacement_archives_deprecated(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)

    result = promote_task(
        _request(root, status="deprecated", replacement_task="TASK-2")
    )

    archived = root / ".harpia/tasks/past/2026-12-05-TASK-1.md"
    metadata = yaml.safe_load(
        archived.read_text(encoding="utf-8").split("---", 2)[1]
    )
    assert result.status == "deprecated"
    assert metadata["status"] == "deprecated"
    assert metadata["replacement_task"] == "TASK-2"


def test_promote_deprecated_without_replacement_writes_nothing(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root, status="deprecated"))

    assert _tree(root) == before


@pytest.mark.parametrize("status", ["active", "under-review", "bogus", ""])
@pytest.mark.parametrize(
    "field,value",
    [
        ("result_summary", "   "),
        ("verification_summary", ""),
        ("result_summary", None),
    ],
)
def test_promote_invalid_finalization_writes_nothing(
    tmp_path: Path, status: str, field: str, value: object
) -> None:
    # The field/value combinations exercise blank declared finalization;
    # status also varies so an invalid status cannot hide behind summaries.
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    before = _tree(root)
    overrides: dict[str, object] = {"status": status, field: value}
    if field == "result_summary" and status == "bogus":
        overrides["status"] = "promoted"

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root, **overrides))

    assert _tree(root) == before


def test_promote_invalid_signed_header_writes_nothing(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(
        root,
        header=HEADER.replace("signature_version: 2", "signature_version: 1"),
    )
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root))

    assert _tree(root) == before


def test_promote_unresolved_instance_writes_nothing(tmp_path: Path) -> None:
    root = tmp_path / "bare"
    root.mkdir()

    with pytest.raises(LocalInstanceNotFoundError):
        promote_task(_request(root))

    assert _tree(root) == ({}, set())


def test_promote_invalid_nearest_marker_writes_nothing(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia/project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    before = _tree(root)

    with pytest.raises(LocalInstanceInvalidError):
        promote_task(_request(nested))

    assert _tree(root) == before


def test_promote_identical_retry_with_source_present_is_idempotent(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    current = _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    first = promote_task(_request(root))
    archived = root / ".harpia/tasks/past/2026-12-05-TASK-1.md"
    archived_bytes = archived.read_bytes()
    dest_report = root / ".harpia/tasks/past/findings/TASK-1/reviewer.md"
    dest_report_bytes = dest_report.read_bytes()

    # Recreate the sources exactly as after a partial move that had already
    # verified both destinations but had not removed the sources.
    _write_current(root)
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    second = promote_task(_request(root))

    assert first.outcome == "created"
    assert second.outcome == "identical"
    assert second.header_sha256 == first.header_sha256
    assert second.archived_task_sha256 == first.archived_task_sha256
    assert archived.read_bytes() == archived_bytes
    assert dest_report.read_bytes() == dest_report_bytes
    assert not current.exists()
    assert not bundle.exists()


def test_promote_divergent_task_destination_rejected_without_writes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    archived = root / ".harpia/tasks/past/2026-12-05-TASK-1.md"
    archived.parent.mkdir(parents=True)
    archived.write_text("sentinel divergent archive\n", encoding="utf-8")
    before = _tree(root)

    with pytest.raises(PromoteTaskError) as error:
        promote_task(_request(root))

    assert archived.resolve() in error.value.conflicting_paths
    assert error.value.resumable is False
    assert _tree(root) == before


def test_promote_divergent_bundle_file_fails_before_any_write(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    dest_report = root / ".harpia/tasks/past/findings/TASK-1/reviewer.md"
    dest_report.parent.mkdir(parents=True)
    dest_report.write_text("sentinel divergent report\n", encoding="utf-8")
    before = _tree(root)

    with pytest.raises(PromoteTaskError) as error:
        promote_task(_request(root))

    assert dest_report.resolve() in error.value.conflicting_paths
    assert not (root / ".harpia/tasks/past/2026-12-05-TASK-1.md").exists()
    assert _tree(root) == before


def test_promote_partial_removal_failure_reports_surviving_and_resumes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "qa-regression-reviewer.md").write_text("qa\n", encoding="utf-8")
    (bundle / "reviewer.md").write_text("reviewer\n", encoding="utf-8")
    original_unlink = Path.unlink
    blocked = bundle / "reviewer.md"

    def flaky_unlink(self: Path, missing_ok: bool = False) -> None:
        if self == blocked:
            raise OSError("simulated removal failure")
        return original_unlink(self, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", flaky_unlink)
    with pytest.raises(PromoteTaskError) as error:
        promote_task(_request(root))

    archived = (root / ".harpia/tasks/past/2026-12-05-TASK-1.md").resolve()
    dest_bundle = root / ".harpia/tasks/past/findings/TASK-1"
    assert error.value.resumable is True
    assert archived in error.value.surviving_paths
    assert (dest_bundle / "reviewer.md").resolve() in error.value.surviving_paths
    assert (root / ".harpia/tasks/current.md").resolve() in (
        error.value.surviving_paths
    )
    assert "resum" in str(error.value).lower()

    monkeypatch.undo()
    result = promote_task(_request(root))

    assert result.outcome == "identical"
    assert not (root / ".harpia/tasks/current.md").exists()
    assert not bundle.exists()
    assert (dest_bundle / "qa-regression-reviewer.md").read_bytes() == b"qa\n"
    assert (dest_bundle / "reviewer.md").read_bytes() == b"reviewer\n"


def test_post_success_retry_with_task_id_returns_receipt_without_writes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")
    first = promote_task(_request(root))
    before = _tree(root)

    second = promote_task(_request(root, task_id="TASK-1"))

    assert second.outcome == "identical"
    assert second.task_id == first.task_id
    assert second.archived_task_path == first.archived_task_path
    assert second.findings_bundle_path == first.findings_bundle_path
    assert second.header_sha256 == first.header_sha256
    assert second.archived_task_sha256 == first.archived_task_sha256
    assert second.participants == first.participants == ("reviewer",)
    assert second.status == first.status == "promoted"
    assert _tree(root) == before


def test_absent_source_without_task_id_fails_without_writes(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    promote_task(_request(root))
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root))

    assert _tree(root) == before


def test_absent_source_with_unknown_task_id_fails_without_writes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root, task_id="TASK-MISSING"))

    assert _tree(root) == before


def test_supplied_task_id_mismatch_with_present_source_fails_before_writes(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root, task_id="TASK-OTHER"))

    assert _tree(root) == before


@pytest.mark.parametrize("task_id", ["../evil", "TASK/../evil", "TASK 1", ""])
def test_invalid_lookup_task_id_fails_without_writes(
    tmp_path: Path, task_id: str
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root, task_id=task_id))

    assert _tree(root) == before


def test_promote_refuses_symlinked_current_task(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    outside = tmp_path / "outside.md"
    outside.write_bytes((HEADER + BODY).encode("utf-8"))
    current = root / ".harpia/tasks/current.md"
    current.parent.mkdir(parents=True)
    current.symlink_to(outside)
    before_outside = outside.read_bytes()

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root))

    assert outside.read_bytes() == before_outside
    assert current.is_symlink()
    assert not (root / ".harpia/tasks/past").exists()


def test_promote_refuses_symlinked_past_chain(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    outside_dir = tmp_path / "outside-past"
    outside_dir.mkdir()
    (root / ".harpia/tasks/past").symlink_to(outside_dir, target_is_directory=True)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root))

    assert (root / ".harpia/tasks/current.md").is_file()
    assert list(outside_dir.iterdir()) == []


def test_promote_refuses_bundle_subdirectory_before_writes(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    bundle = root / ".harpia/tasks/findings/TASK-1"
    (bundle / "nested").mkdir(parents=True)
    before = _tree(root)

    with pytest.raises(PromoteTaskError):
        promote_task(_request(root))

    assert _tree(root) == before


def test_promote_resolves_subdirectory_to_exact_instance(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)
    deep = root / "src" / "deep"
    deep.mkdir(parents=True)

    result = promote_task(_request(deep))

    assert result.resolved_root == root.resolve()
    assert (root / ".harpia/tasks/past/2026-12-05-TASK-1.md").is_file()
    assert not (root / ".harpia/tasks/current.md").exists()


def test_promote_task_dispatches_through_engine(tmp_path: Path) -> None:
    from harpia.engine.dispatcher import dispatch

    root = tmp_path / "project"
    _write_instance(root)
    _write_current(root)

    result = dispatch(_request(root))

    assert result.task_id == "TASK-1"
    assert result.outcome == "created"


def test_no_caller_path_or_completion_fields_are_accepted() -> None:
    from dataclasses import fields

    assert [field.name for field in fields(PromoteTaskRequest)] == [
        "directory",
        "status",
        "result_summary",
        "verification_summary",
        "replacement_task",
        "task_id",
    ]


def test_architect_documentation_describes_promote_task_and_playbook() -> None:
    document = (
        Path(__file__).resolve().parent.parent / "libraries/agents/architect.md"
    ).read_text(encoding="utf-8")

    assert "promote_task" in document
    assert "only" in document and "receipt" in document
    assert "validates no participants" in document
    assert "never approves" in document
    assert "nothing moved" in document
    assert "reconsult the operator" in document
    assert "never overwrite" in document or "without overwriting" in document
    assert "surviving paths" in document
    assert "task_id" in document and "lookup" in document
    assert "never edit `past/` by hand" in document
    assert "never delete findings" in document
    assert "never recreate `current.md`" in document
