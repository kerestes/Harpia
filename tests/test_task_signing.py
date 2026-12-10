"""Focused tests for deterministic task-signature metadata."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest
import yaml

from harpia.config.coordination_index import load_coordination_index
from harpia.config.project_origin import LocalInstanceInvalidError
from harpia.engine.requests import SignTaskRequest
from harpia.engine.use_cases.sign_task import SignTaskError
from harpia.engine.use_cases.sign_task import sign_task as create_task
from harpia.tasks.signing import (
    TaskDraft,
    finalize_task,
    serialize_header,
    sign_task,
)


def draft(**overrides: object) -> TaskDraft:
    values: dict[str, object] = {
        "task_id": "TASK-001",
        "kind": "standard",
        "objective": "  Build the signing contract. ",
        "scope_summary": " engine and MCP ",
        "module": "engine",
    }
    values.update(overrides)
    return TaskDraft(**values)  # type: ignore[arg-type]


def test_signing_normalizes_metadata_and_serializes_compact_header() -> None:
    result = sign_task(draft(keywords=["MCP", " mcp ", "Engine"]))

    assert result.task_id == "TASK-001"
    assert result.kind == "standard"
    assert result.status == "active"
    assert result.signature_version == 2
    assert result.objective == "Build the signing contract."
    assert result.scope_summary == "engine and MCP"
    assert result.keywords == ("engine", "mcp")
    assert result.result_summary is None
    assert result.verification_summary is None
    assert "corrective_loop_subject" not in result.metadata()
    header = yaml.safe_load(serialize_header(result).split("---", 2)[1])
    assert header["task_id"] == "TASK-001"
    assert header["signature_version"] == 2
    assert "corrective_loop_subject" not in header


def test_signing_is_repeatable_except_for_date() -> None:
    assert sign_task(draft()).metadata() == sign_task(draft()).metadata()


@pytest.mark.parametrize("kind", ["bad", "", 1])
def test_invalid_kind_is_rejected(kind: object) -> None:
    with pytest.raises(ValueError, match="kind"):
        sign_task(draft(kind=kind))


def test_lineage_rules_are_explicit() -> None:
    with pytest.raises(ValueError, match="origin_task"):
        sign_task(draft(kind="corrective", accepted_findings=["F-1"]))
    with pytest.raises(ValueError, match="accepted_findings"):
        sign_task(draft(kind="corrective", origin_task="OLD"))
    with pytest.raises(ValueError, match="corrective"):
        sign_task(
            draft(kind="continuation", origin_task="OLD", accepted_findings=["F-1"])
        )


def test_finalize_preserves_identity_and_updates_completion_metadata() -> None:
    signed = sign_task(draft())
    finalized = finalize_task(
        signed,
        result_summary="Implemented.",
        verification_summary="Focused tests passed.",
        status="promoted",
        replacement_task="TASK-002",
    )

    assert finalized.task_id == signed.task_id
    assert finalized.origin_task == signed.origin_task
    assert finalized.status == "promoted"
    assert finalized.result_summary == "Implemented."
    assert finalized.verification_summary == "Focused tests passed."
    assert finalized.replacement_task == "TASK-002"


def test_keyword_fallback_is_compact_and_deterministic() -> None:
    result = sign_task(
        draft(keywords=None, objective="Build API", scope_summary="MCP adapter")
    )
    assert result.keywords == ("adapter", "api", "build", "mcp")


def test_explicit_keywords_are_bounded_and_length_validated() -> None:
    with pytest.raises(ValueError, match="at most 15 keywords"):
        sign_task(draft(keywords=[f"keyword-{index}" for index in range(16)]))
    with pytest.raises(ValueError, match="64 characters"):
        sign_task(draft(keywords=["x" * 65]))


def test_fallback_keywords_are_deterministically_limited_to_fifteen() -> None:
    result = sign_task(
        draft(
            keywords=None,
            objective=" ".join(f"word{index}" for index in range(20)),
            scope_summary="scope",
        )
    )

    expected = tuple(sorted({*(f"word{index}" for index in range(20)), "scope"})[:15])
    assert result.keywords == expected


def test_serialized_header_rejects_more_than_4096_utf8_bytes() -> None:
    result = sign_task(draft(keywords=["stable"], objective="é" * 3000))

    with pytest.raises(ValueError, match="4096 UTF-8 bytes"):
        serialize_header(result)


def test_serialized_header_accepts_the_4096_byte_boundary() -> None:
    for length in range(1, 4096):
        result = sign_task(draft(keywords=["stable"], objective="x" * length))
        if len(serialize_header(result).encode("utf-8")) == 4096:
            return
    pytest.fail("no exact 4096-byte serialized header boundary found")


# --- Controlled creation use case (engine) ---------------------------------
#
# The pure signing core above stays side-effect free; the cases below cover
# the engine ``sign_task`` use case that resolves an exact local instance
# and creates ``current.md`` through the bounded writer.

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"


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


def _new_draft(**overrides: object) -> TaskDraft:
    values: dict[str, object] = {
        "task_id": "TASK-NEW",
        "kind": "standard",
        "objective": "Build the controlled creation flow",
        "scope_summary": "engine signing",
        "module": "engine",
        "keywords": ["signing"],
    }
    values.update(overrides)
    return TaskDraft(**values)  # type: ignore[arg-type]


def _request(
    directory: Path, *, overwrite: bool = False, **draft_overrides: object
) -> SignTaskRequest:
    return SignTaskRequest(
        directory=directory,
        draft=_new_draft(**draft_overrides),
        overwrite=overwrite,
    )


def _index(tmp_path: Path) -> Path:
    return tmp_path / "coordination" / "index.yml"


def _tree(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


def _predecessor(task_id: str = "TASK-OLD", date_value: str = "2026-01-02") -> str:
    old = sign_task(
        draft(task_id=task_id, objective="Old objective", scope_summary="old scope")
    )
    header = re.sub(r"date: .*", f"date: '{date_value}'", serialize_header(old))
    return header + "# Old body\n\nSome old body text.\n"


def test_sign_task_request_carries_no_task_body() -> None:
    from dataclasses import fields

    assert [field.name for field in fields(SignTaskRequest)] == [
        "directory",
        "draft",
        "overwrite",
    ]


def test_sign_task_creates_only_serialized_header_when_absent(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    index = _index(tmp_path)

    result = create_task(_request(root), index_path=index)

    target = root / ".harpia/tasks/current.md"
    content = target.read_text(encoding="utf-8")
    assert result.outcome == "created"
    assert result.task_id == "TASK-NEW"
    assert result.header == content
    assert content.startswith("---\n")
    assert content.rstrip().endswith("---")
    assert "\n## " not in content
    assert result.path == target.resolve()
    assert result.resolved_root == root.resolve()
    assert result.family_id == FAMILY_ID
    assert result.instance_id == INSTANCE_ID
    assert result.header_sha256 == hashlib.sha256(content.encode()).hexdigest()
    assert result.coordination == "registered"
    assert result.coordination_diagnostic is None
    assert result.previous_task_id is None
    assert result.archived_path is None
    loaded = load_coordination_index(index)
    assert loaded.state == "ok"
    assert loaded.index.families[0].instances[0].instance_id == INSTANCE_ID
    assert "TASK-NEW" not in index.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "placeholder",
    ["", "   \n\n", "no task\n", "a\nb\nc\nd\ne\n", "a\nb\nc\nd\ne"],
)
def test_sign_task_replaces_up_to_five_line_placeholder_without_flag(
    tmp_path: Path, placeholder: str
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    target.write_text(placeholder, encoding="utf-8")

    result = create_task(_request(root), index_path=_index(tmp_path))

    assert result.outcome == "replaced_empty"
    assert target.read_text(encoding="utf-8") == result.header


def test_sign_task_identical_retry_is_idempotent_even_with_overwrite(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    index = _index(tmp_path)
    first = create_task(_request(root), index_path=index)
    target = root / ".harpia/tasks/current.md"
    created_bytes = target.read_bytes()

    second = create_task(_request(root, overwrite=True), index_path=index)

    assert second.outcome == "identical"
    assert second.header == first.header
    assert second.header_sha256 == first.header_sha256
    assert target.read_bytes() == created_bytes
    assert not (root / ".harpia/tasks/past").exists()


def test_sign_task_refuses_more_than_five_lines_without_overwrite(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    target.write_text(_predecessor(), encoding="utf-8")
    before = _tree(root)
    index = _index(tmp_path)

    with pytest.raises(SignTaskError):
        create_task(_request(root), index_path=index)

    assert _tree(root) == before
    assert not index.exists()


def test_sign_task_overwrite_archives_predecessor_verbatim(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    predecessor = _predecessor()
    target.write_text(predecessor, encoding="utf-8")

    result = create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    archive = root / ".harpia/tasks/past/2026-01-02-TASK-OLD.md"
    assert result.outcome == "overwritten"
    assert result.previous_task_id == "TASK-OLD"
    assert result.previous_header_sha256 == hashlib.sha256(
        predecessor.encode()
    ).hexdigest()
    assert result.archived_path == archive.resolve()
    assert archive.read_text(encoding="utf-8") == predecessor
    assert target.read_text(encoding="utf-8") == result.header


@pytest.mark.parametrize(
    "yaml_date", ["2026-01-02", "2026-01-02T03:04:05Z"]
)
def test_sign_task_overwrite_archives_unquoted_yaml_date_predecessor(
    tmp_path: Path, yaml_date: str
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    predecessor = _predecessor().replace("date: '2026-01-02'", f"date: {yaml_date}")
    target.write_text(predecessor, encoding="utf-8")

    result = create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    archive = root / ".harpia/tasks/past/2026-01-02-TASK-OLD.md"
    assert result.previous_task_id == "TASK-OLD"
    assert result.archived_path == archive.resolve()
    assert archive.read_text(encoding="utf-8") == predecessor


def test_sign_task_overwrite_archives_bom_predecessor_verbatim(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    raw = b"\xef\xbb\xbf" + _predecessor().encode("utf-8")
    target.write_bytes(raw)

    result = create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    archive = root / ".harpia/tasks/past/2026-01-02-TASK-OLD.md"
    assert result.previous_task_id == "TASK-OLD"
    assert result.previous_header_sha256 == hashlib.sha256(raw).hexdigest()
    assert result.archived_path == archive.resolve()
    assert archive.read_bytes() == raw


@pytest.mark.parametrize("bad_id", ["../../evil", "A" * 200])
def test_sign_task_overwrite_receipt_id_is_bounded_archive_token(
    tmp_path: Path, bad_id: str
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    predecessor = _predecessor(task_id=bad_id)
    target.write_text(predecessor, encoding="utf-8")
    digest = hashlib.sha256(predecessor.encode()).hexdigest()

    result = create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    assert result.previous_task_id == f"unknown-{digest[:12]}"
    assert result.archived_path is not None
    assert result.archived_path.name == f"2026-01-02-unknown-{digest[:12]}.md"
    assert result.archived_path.read_text(encoding="utf-8") == predecessor


def test_sign_task_overwrite_unparseable_predecessor_uses_unknown_archive(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    predecessor = "one\ntwo\nthree\nfour\nfive\nsix\n"
    target.write_text(predecessor, encoding="utf-8")
    digest = hashlib.sha256(predecessor.encode()).hexdigest()

    result = create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    assert result.outcome == "overwritten"
    assert result.previous_task_id == f"unknown-{digest[:12]}"
    assert result.previous_header_sha256 == digest
    assert result.archived_path is not None
    assert result.archived_path.name == (
        f"{sign_task(_new_draft()).date}-unknown-{digest[:12]}.md"
    )
    assert result.archived_path.read_text(encoding="utf-8") == predecessor


def test_sign_task_archive_collision_aborts_whole_transaction(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    target.write_text(_predecessor(), encoding="utf-8")
    archive = root / ".harpia/tasks/past/2026-01-02-TASK-OLD.md"
    archive.parent.mkdir(parents=True)
    archive.write_text("sentinel archive\n", encoding="utf-8")
    before = _tree(root)

    with pytest.raises(SignTaskError):
        create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    assert _tree(root) == before


@pytest.mark.parametrize("kind", ["directory", "symlink", "non_utf8"])
def test_sign_task_refuses_non_regular_targets_even_with_overwrite(
    tmp_path: Path, kind: str
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    outside = tmp_path / "outside.md"
    if kind == "directory":
        target.mkdir()
    elif kind == "symlink":
        outside.write_text(_predecessor(), encoding="utf-8")
        target.symlink_to(outside)
    else:
        target.write_bytes(b"\xff\xfe not utf-8")

    with pytest.raises(SignTaskError):
        create_task(_request(root, overwrite=True), index_path=_index(tmp_path))

    if kind == "symlink":
        assert outside.read_text(encoding="utf-8") == _predecessor()
        assert target.is_symlink()
    elif kind == "non_utf8":
        assert target.read_bytes() == b"\xff\xfe not utf-8"
    else:
        assert target.is_dir()


def test_sign_task_refuses_unreadable_target_even_with_overwrite(
    tmp_path: Path,
) -> None:
    import os

    if hasattr(os, "geteuid") and os.geteuid() == 0:
        pytest.skip("root can read files regardless of mode bits")
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    target.write_text(_predecessor(), encoding="utf-8")
    target.chmod(0o000)
    try:
        with pytest.raises(SignTaskError):
            create_task(_request(root, overwrite=True), index_path=_index(tmp_path))
    finally:
        target.chmod(0o600)
    assert target.read_text(encoding="utf-8") == _predecessor()


def test_sign_task_resolves_subdirectory_to_owning_instance(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    deep = root / "src" / "deep"
    deep.mkdir(parents=True)

    result = create_task(_request(deep), index_path=_index(tmp_path))

    assert result.resolved_root == root.resolve()
    assert (root / ".harpia/tasks/current.md").is_file()


def test_sign_task_invalid_nearest_marker_writes_nothing(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    before = _tree(root)

    with pytest.raises(LocalInstanceInvalidError):
        create_task(_request(nested), index_path=_index(tmp_path))

    assert _tree(root) == before


def test_sign_task_coordination_failure_never_rolls_back_local_creation(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    index = _index(tmp_path)
    index.parent.mkdir(parents=True)
    index.write_bytes(b"\xff\xfe corrupt")

    result = create_task(_request(root), index_path=index)

    assert result.outcome == "created"
    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    assert (root / ".harpia/tasks/current.md").is_file()
    assert index.read_bytes() == b"\xff\xfe corrupt"


def test_sign_task_invalid_draft_writes_nothing(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    before = _tree(root)

    with pytest.raises(ValueError):
        create_task(
            _request(root, kind="standard", origin_task="OLD"),
            index_path=_index(tmp_path),
        )

    assert _tree(root) == before
