import importlib
import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.config.coordination_index import (
    load_coordination_index,
    register_or_reconcile_local_instance,
)
from harpia.config.project_origin import resolve_local_instance
from harpia.engine.dispatcher import dispatch
from harpia.engine.requests import ReconcileInstancesRequest

FAMILY_A = "fam_" + "a" * 32
FAMILY_B = "fam_" + "b" * 32
INST_A = "inst_" + "a" * 32
INST_B = "inst_" + "b" * 32
INST_C = "inst_" + "c" * 32
ABSENT_PARENT = "inst_" + "9" * 32
CREATED_AT = "2026-01-01T12:00:00Z"
CREATED_AT_2 = "2026-01-02T12:00:00Z"


def _write_project(
    root: Path,
    *,
    family_id: str = FAMILY_A,
    family_name: str = "Example",
    instance_id: str = INST_A,
    created_at: str = CREATED_AT,
    derived_from: str | None = None,
) -> Path:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    derived_yaml = "null" if derived_from is None else derived_from
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {family_id}
  family_name: {family_name}
  instance_id: {instance_id}
  created_at: "{created_at}"
  derived_from_instance_id: {derived_yaml}
project:
  name: Example
stack: {{id: null, catalog_version: null}}
harnesses: [Codex]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )
    return marker


def _local(root: Path) -> Any:
    return resolve_local_instance(root)


def _index_path(tmp_path: Path) -> Path:
    return tmp_path / "durable" / "coordination-index.yml"


def _isolate_index(monkeypatch: pytest.MonkeyPatch, path: Path) -> None:
    module = importlib.import_module(
        "harpia.engine.use_cases.reconcile_instances"
    )
    monkeypatch.setattr(module, "coordination_index_path", lambda: path)


def _register(path: Path, root: Path, **kwargs: Any) -> Any:
    _write_project(root, **kwargs)
    local = _local(root)
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "registered"
    return local


def _raw_index(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _instances_by_id(path: Path) -> dict[str, dict[str, Any]]:
    raw = _raw_index(path)
    return {
        str(instance["instance_id"]): instance
        for family in raw["families"]
        for instance in family["instances"]
    }


def _invoke(*args: str) -> Any:
    return CliRunner().invoke(app, ["reconcile", *args])


def _short(instance_id: str) -> str:
    return instance_id[:12] + "..."


def test_moved_generic_project_folder_is_healed_end_to_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "generic-project-old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "generic-project"
    shutil.move(str(old_root), str(new_root))
    assert not (new_root / ".git").exists()

    result = _invoke(str(new_root))

    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[0] == "Reconcile applied"
    assert _short(INST_A) in result.stdout
    assert "matched" in result.stdout
    assert (
        f"locator healed: {old_root.resolve()} -> {new_root.resolve()}"
        in result.stdout
    )
    instance = _instances_by_id(path)[INST_A]
    assert instance["locator"] == str(new_root.resolve())
    assert instance["instance_id"] == INST_A
    assert not (new_root / ".git").exists()

    again = _invoke(str(new_root), "--check")
    assert again.exit_code == 0, again.output


def test_check_mode_is_read_only_and_exits_1_for_moved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(new_root), "--check")

    assert result.exit_code == 1
    assert result.stdout.splitlines()[0] == (
        "Reconcile check (no changes written)"
    )
    assert "moved" in result.stdout
    assert str(old_root.resolve()) in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_matched_project_check_and_apply_are_noops(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "project"
    _register(path, root, instance_id=INST_A)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    checked = _invoke(str(root), "--check")
    assert checked.exit_code == 0, checked.output
    assert "matched" in checked.stdout

    applied = _invoke(str(root))
    assert applied.exit_code == 0, applied.output
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_duplicate_copy_is_reported_and_never_rewritten(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    original = tmp_path / "original"
    _register(path, original, instance_id=INST_A)
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(copy_root))

    assert result.exit_code == 1
    assert "duplicate" in result.stdout
    assert "left unchanged — resolve copies manually" in result.stdout
    assert str(original.resolve()) in result.stdout
    assert str(copy_root.resolve()) in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode
    assert _instances_by_id(path)[INST_A]["locator"] == str(original.resolve())


def test_stale_instance_is_reported_and_not_deleted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    gone = tmp_path / "gone"
    _register(path, gone, instance_id=INST_A)
    survivor = tmp_path / "survivor"
    _register(
        path,
        survivor,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    shutil.rmtree(gone)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(survivor))

    assert result.exit_code == 1
    assert "stale" in result.stdout
    assert "entry retained, not deleted" in result.stdout
    assert _short(INST_A) in result.stdout
    assert str(gone.resolve()) in result.stdout
    assert not gone.exists()
    # The stale entry is reported, never deleted (and nothing healed).
    assert INST_A in _instances_by_id(path)
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_pending_instance_is_reported_and_not_registered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    pending_root = tmp_path / "pending"
    _write_project(
        pending_root,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(pending_root))

    assert result.exit_code == 1
    assert "pending" in result.stdout
    assert "not registered automatically" in result.stdout
    assert _short(INST_B) in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode
    assert set(_instances_by_id(path)) == {INST_A}


def test_edge_divergence_check_note_then_healed_with_values(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    root_b = tmp_path / "b"
    _register(
        path,
        root_b,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    _write_project(root_b, instance_id=INST_B, derived_from=None)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    checked = _invoke(str(root_b), "--check")
    assert checked.exit_code == 1
    assert "edge divergent" in checked.stdout
    assert f"indexed parent {INST_A} -> local parent none" in checked.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode

    applied = _invoke(str(root_b))
    assert applied.exit_code == 0, applied.output
    assert f"parent healed: {INST_A} -> none" in applied.stdout
    instance = _instances_by_id(path)[INST_B]
    assert instance["derived_from_instance_id"] is None
    assert instance["locator"] == str(root_b.resolve())


def test_moved_and_edge_divergent_both_healed_via_cli(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    old_root = tmp_path / "old-b"
    _register(
        path,
        old_root,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    new_root = tmp_path / "new-b"
    shutil.move(str(old_root), str(new_root))
    _write_project(new_root, instance_id=INST_B, derived_from=INST_C)

    result = _invoke(str(new_root))

    assert result.exit_code == 0, result.output
    assert (
        f"locator healed: {old_root.resolve()} -> {new_root.resolve()}"
        in result.stdout
    )
    assert f"parent healed: {INST_A} -> {INST_C}" in result.stdout
    instance = _instances_by_id(path)[INST_B]
    assert instance["locator"] == str(new_root.resolve())
    assert instance["derived_from_instance_id"] == INST_C


def test_subfolder_invocation_resolves_to_instance_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    subfolder = new_root / "sub" / "deep"
    subfolder.mkdir(parents=True)

    result = _invoke(str(subfolder))

    assert result.exit_code == 0, result.output
    assert _instances_by_id(path)[INST_A]["locator"] == str(new_root.resolve())
    assert (
        f"locator healed: {old_root.resolve()} -> {new_root.resolve()}"
        in result.stdout
    )


def test_default_directory_is_invocation_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    monkeypatch.chdir(new_root)

    result = _invoke()

    assert result.exit_code == 0, result.output
    assert _instances_by_id(path)[INST_A]["locator"] == str(new_root.resolve())


def test_missing_instance_directory_exits_1_with_diagnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)

    result = _invoke(str(tmp_path / "does-not-exist"))

    assert result.exit_code == 1
    assert "does not exist" in result.output
    assert not path.exists()


def test_directory_without_instance_metadata_exits_1_with_diagnostic(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    plain = tmp_path / "plain"
    plain.mkdir()

    result = _invoke(str(plain))

    assert result.exit_code == 1
    assert "No Harpia local instance metadata found" in result.output
    assert not path.exists()


def test_unavailable_index_surfaces_diagnostic_and_heals_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 2\nfamilies: [broken\n"
    path.write_text(content, encoding="utf-8")
    root = tmp_path / "project"
    _write_project(root, instance_id=INST_A)

    checked = _invoke(str(root), "--check")
    assert checked.exit_code == 1
    assert "unavailable" in checked.stdout
    assert "index_corrupt" in checked.stdout
    assert (
        "Next step: repair or remove the coordination index"
        in checked.stdout
    )
    assert path.read_text(encoding="utf-8") == content

    applied = _invoke(str(root))
    assert applied.exit_code == 1
    assert "unavailable" in applied.stdout
    assert "index_corrupt" in applied.stdout
    assert "nothing can be healed" in applied.stdout
    assert (
        "Next step: repair or remove the coordination index"
        in applied.stdout
    )
    assert path.read_text(encoding="utf-8") == content


def test_missing_index_reports_pending_and_creates_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "project"
    _write_project(root, instance_id=INST_A)

    result = _invoke(str(root))

    assert result.exit_code == 1
    assert "missing" in result.stdout
    assert "pending" in result.stdout
    assert not path.exists()


def test_family_mismatch_copy_elsewhere_is_exposed_and_never_healed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "indexed", instance_id=INST_A)
    mismatched_root = tmp_path / "mismatched"
    _write_project(mismatched_root, family_id=FAMILY_B, instance_id=INST_A)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(mismatched_root))

    assert result.exit_code == 1
    # Both family IDs reach the CLI: the indexed family from the
    # cross-family index entry and the local copy's family.
    assert "family mismatch" in result.stdout
    assert FAMILY_A in result.stdout
    assert FAMILY_B in result.stdout
    assert "duplicate" in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode
    assert _instances_by_id(path)[INST_A]["locator"] == str(
        (tmp_path / "indexed").resolve()
    )


def test_reconcile_is_scoped_to_the_presented_family(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    gone_b = tmp_path / "gone-b"
    _register(
        path,
        gone_b,
        family_id=FAMILY_B,
        instance_id=INST_B,
        family_name="Other",
    )
    shutil.rmtree(gone_b)
    assert load_coordination_index(path).state == "ok"
    assert _local(tmp_path / "a").identity.instance_id == INST_A
    assert local_a.identity.family_id == FAMILY_A

    result = _invoke(str(tmp_path / "a"), "--check")

    # The other family's stale entry is not part of this family's
    # report and does not affect this invocation's outcome.
    assert result.exit_code == 0, result.output
    assert _short(INST_B) not in result.stdout
    assert "stale" not in result.stdout


def test_engine_dispatch_check_writes_nothing_and_reports_moved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = dispatch(
        ReconcileInstancesRequest(directory=new_root, apply=False)
    )

    assert result.applied is False
    assert result.applied_healings == ()
    assert result.failed_healings == ()
    assert result.local.identity.instance_id == INST_A
    assert result.report.state == "ok"
    assert [entry.category for entry in result.report.entries] == ["moved"]
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_mode_header_distinguishes_check_and_applied(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "project"
    _register(path, root, instance_id=INST_A)

    checked = _invoke(str(root), "--check")
    assert checked.exit_code == 0, checked.output
    assert checked.stdout.splitlines()[0] == (
        "Reconcile check (no changes written)"
    )

    applied = _invoke(str(root))
    assert applied.exit_code == 0, applied.output
    assert applied.stdout.splitlines()[0] == "Reconcile applied"


def test_family_mismatch_same_locator_is_exposed_and_never_healed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "project"
    _register(
        path,
        root,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    _write_project(
        root,
        family_id=FAMILY_B,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(root))

    assert result.exit_code == 1
    assert "family mismatch" in result.stdout
    assert FAMILY_A in result.stdout
    assert FAMILY_B in result.stdout
    assert "pending" in result.stdout
    assert "not registered automatically" in result.stdout
    assert str(root.resolve()) in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_engine_dispatch_family_mismatch_exposes_indexed_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "project"
    _register(path, root, instance_id=INST_A, derived_from=INST_B)
    _write_project(
        root,
        family_id=FAMILY_B,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = dispatch(
        ReconcileInstancesRequest(directory=root, apply=True)
    )

    assert result.applied_healings == ()
    assert result.failed_healings == ()
    [entry] = result.report.entries
    assert entry.instance_id == INST_A
    assert entry.category == "pending"
    assert entry.indexed_family_id == FAMILY_A
    assert entry.local_family_ids == (FAMILY_B,)
    assert entry.indexed_locator == str(root.resolve())
    assert entry.edge_status == "matched"
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_duplicate_divergent_prints_per_locator_parents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    original = tmp_path / "original-b"
    _register(
        path,
        original,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    copy_root = tmp_path / "copy-b"
    shutil.copytree(original, copy_root)
    _write_project(
        copy_root,
        instance_id=INST_B,
        derived_from=INST_C,
        created_at=CREATED_AT_2,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(copy_root))

    assert result.exit_code == 1
    assert "duplicate" in result.stdout
    assert "left unchanged — resolve copies manually" in result.stdout
    assert (
        f"edge divergent: {copy_root.resolve()} local parent {INST_C}"
        in result.stdout
    )
    assert (
        f"edge divergent: {original.resolve()} local parent {INST_A}"
        in result.stdout
    )
    assert "parent healed:" not in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def _fail_index_replaces(
    monkeypatch: pytest.MonkeyPatch, path: Path, *, fail_first_only: bool
) -> dict[str, int]:
    original_replace = Path.replace
    attempts = {"count": 0}

    def flaky_replace(self: Path, target: Path) -> Path:
        if self.parent == path.parent and self.name.startswith("."):
            attempts["count"] += 1
            if not fail_first_only or attempts["count"] == 1:
                raise OSError("injected replace failure")
        return original_replace(self, target)

    monkeypatch.setattr(Path, "replace", flaky_replace)
    return attempts


def test_cycle_forming_edge_heal_failure_is_surfaced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root_a = tmp_path / "a"
    root_b = tmp_path / "b"
    _register(path, root_a, instance_id=INST_A)
    _register(
        path,
        root_b,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    _write_project(root_a, instance_id=INST_A, derived_from=INST_B)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(root_a))

    assert result.exit_code == 1
    assert "healing failed [index_write_failed]" in result.stdout
    assert "anomaly cycle (informational):" in result.stdout
    assert "parent healed:" not in result.stdout
    assert "locator healed:" not in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode

    engine_result = dispatch(
        ReconcileInstancesRequest(directory=root_a, apply=True)
    )
    assert engine_result.applied_healings == ()
    assert len(engine_result.failed_healings) == 1
    failure = engine_result.failed_healings[0]
    assert failure.instance_id == INST_A
    assert failure.outcome == "coordination_unavailable"
    assert failure.diagnostic == "index_write_failed"
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_unwritable_index_moved_heal_failure_is_surfaced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino
    _fail_index_replaces(monkeypatch, path, fail_first_only=False)

    result = _invoke(str(new_root))

    assert result.exit_code == 1
    assert "healing failed [index_write_failed]" in result.stdout
    assert "locator healed:" not in result.stdout
    assert "moved" in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_partial_heal_one_persists_one_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a-parent", instance_id=INST_A)
    root_b = tmp_path / "b"
    _register(
        path,
        root_b,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    # A now moves (its heal is attempted first and fails); B's edge
    # diverges at its live indexed locator (its heal persists).
    old_a = tmp_path / "a-parent"
    new_a = tmp_path / "a-moved"
    shutil.move(str(old_a), str(new_a))
    _write_project(root_b, instance_id=INST_B, derived_from=None)
    _fail_index_replaces(monkeypatch, path, fail_first_only=True)

    result = _invoke(str(new_a))

    assert result.exit_code == 1
    assert "healing failed [index_write_failed]" in result.stdout
    assert "locator healed:" not in result.stdout
    assert f"parent healed: {INST_A} -> none" in result.stdout
    instances = _instances_by_id(path)
    assert instances[INST_A]["locator"] == str(old_a.resolve())
    assert instances[INST_B]["derived_from_instance_id"] is None
    assert instances[INST_B]["locator"] == str(root_b.resolve())


def test_apply_does_not_touch_foreign_family_divergent_or_stale(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    foreign_live = tmp_path / "foreign-live"
    _register(
        path,
        foreign_live,
        family_id=FAMILY_B,
        instance_id=INST_B,
        family_name="Other",
    )
    foreign_gone = tmp_path / "foreign-gone"
    _register(
        path,
        foreign_gone,
        family_id=FAMILY_B,
        instance_id=INST_C,
        derived_from=INST_B,
        family_name="Other",
        created_at=CREATED_AT_2,
    )
    shutil.rmtree(foreign_gone)
    _write_project(
        foreign_live,
        family_id=FAMILY_B,
        instance_id=INST_B,
        family_name="Other",
        derived_from=INST_A,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(tmp_path / "a"))

    assert result.exit_code == 0, result.output
    assert _short(INST_B) not in result.stdout
    assert _short(INST_C) not in result.stdout
    assert _short(FAMILY_B) not in result.stdout
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode
    instances = _instances_by_id(path)
    assert instances[INST_B]["derived_from_instance_id"] is None
    assert instances[INST_C]["locator"] == str(foreign_gone.resolve())


def test_sibling_edge_healed_from_matched_invocation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root_a = tmp_path / "a"
    _register(path, root_a, instance_id=INST_A)
    root_b = tmp_path / "b"
    _register(
        path,
        root_b,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    _write_project(root_b, instance_id=INST_B, derived_from=None)

    result = _invoke(str(root_a))

    assert result.exit_code == 0, result.output
    assert f"parent healed: {INST_A} -> none" in result.stdout
    assert _instances_by_id(path)[INST_B]["derived_from_instance_id"] is None
    assert _instances_by_id(path)[INST_A]["locator"] == str(root_a.resolve())


def test_orphan_only_check_exits_zero_with_informational_anomaly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    root = tmp_path / "orphan"
    _register(
        path,
        root,
        instance_id=INST_B,
        derived_from=ABSENT_PARENT,
        created_at=CREATED_AT_2,
    )

    result = _invoke(str(root), "--check")

    assert result.exit_code == 0, result.output
    assert "matched" in result.stdout
    assert "anomaly orphan (informational):" in result.stdout
    assert _short(INST_B) in result.stdout
    assert ABSENT_PARENT in result.stdout


def test_invalid_nearest_marker_via_cli_exits_1_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    outer = tmp_path / "outer"
    _register(path, outer, instance_id=INST_A)
    inner = outer / "inner"
    invalid_marker = inner / ".harpia" / "project.yml"
    invalid_marker.parent.mkdir(parents=True)
    invalid_marker.write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    result = _invoke(str(inner))

    assert result.exit_code == 1
    assert "Reconciliation failed:" in result.output
    assert "Invalid YAML in Harpia project config" in result.output
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_unsupported_schema_apply_leaves_inode_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    _isolate_index(monkeypatch, path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 3\nfamilies: []\n"
    path.write_text(content, encoding="utf-8")
    before_inode = path.stat().st_ino
    root = tmp_path / "project"
    _write_project(root, instance_id=INST_A)

    result = _invoke(str(root))

    assert result.exit_code == 1
    assert "unavailable" in result.stdout
    assert "unsupported_schema_version" in result.stdout
    assert (
        "Next step: repair or remove the coordination index"
        in result.stdout
    )
    assert path.read_text(encoding="utf-8") == content
    assert path.stat().st_ino == before_inode
