import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from harpia.config.coordination_index import (
    CoordinationFamily,
    CoordinationIndex,
    CoordinationIndexLoadResult,
    CoordinationInstance,
    load_coordination_index,
    register_or_reconcile_local_instance,
)
from harpia.config.instance_reconciliation import (
    InstanceFamilyView,
    InstanceReconciliationEntry,
    InstanceReconciliationReport,
    reconcile_instances,
)
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    resolve_local_instance,
)

FAMILY_A = "fam_" + "a" * 32
FAMILY_B = "fam_" + "b" * 32
INST_A = "inst_" + "a" * 32
INST_B = "inst_" + "b" * 32
INST_C = "inst_" + "c" * 32
INST_D = "inst_" + "d" * 32
ABSENT_PARENT = "inst_" + "9" * 32
CREATED_AT = "2026-01-01T12:00:00Z"
CREATED_AT_2 = "2026-01-02T12:00:00Z"
CREATED_AT_3 = "2026-01-03T12:00:00Z"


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


def _local(root: Path) -> LocalInstance:
    return resolve_local_instance(root)


def _index_path(tmp_path: Path) -> Path:
    return tmp_path / "durable" / "coordination-index.yml"


def _load_ok(path: Path) -> CoordinationIndexLoadResult:
    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    return loaded


def _register(path: Path, root: Path, **kwargs: Any) -> LocalInstance:
    _write_project(root, **kwargs)
    local = _local(root)
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "registered"
    return local


def _entry(
    report: InstanceReconciliationReport, instance_id: str
) -> InstanceReconciliationEntry:
    matches = [entry for entry in report.entries if entry.instance_id == instance_id]
    assert len(matches) == 1
    return matches[0]


def _family_view(
    report: InstanceReconciliationReport, family_id: str
) -> InstanceFamilyView:
    matches = [family for family in report.families if family.family_id == family_id]
    assert len(matches) == 1
    return matches[0]


def test_multi_root_family_is_legal_and_informational(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    first = _register(path, tmp_path / "first", instance_id=INST_A)
    second = _register(
        path,
        tmp_path / "second",
        instance_id=INST_D,
        created_at=CREATED_AT_2,
    )

    report = reconcile_instances(_load_ok(path), (second, first))

    assert report.state == "ok"
    assert report.diagnostic is None
    assert [(entry.family_id, entry.instance_id) for entry in report.entries] == [
        (FAMILY_A, INST_A),
        (FAMILY_A, INST_D),
    ]
    assert all(entry.category == "matched" for entry in report.entries)
    assert all(entry.edge_status == "matched" for entry in report.entries)
    family = _family_view(report, FAMILY_A)
    assert family.family_name == "Example"
    assert family.instance_ids == (INST_A, INST_D)
    assert family.root_instance_ids == (INST_A, INST_D)
    assert family.children == ()
    assert report.anomalies == ()


def test_chain_family_view_and_categories(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    local_b = _register(
        path,
        tmp_path / "b",
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    local_c = _register(
        path,
        tmp_path / "c",
        instance_id=INST_C,
        derived_from=INST_B,
        created_at=CREATED_AT_3,
    )

    report = reconcile_instances(_load_ok(path), (local_c, local_a, local_b))

    assert [entry.instance_id for entry in report.entries] == [INST_A, INST_B, INST_C]
    assert all(entry.category == "matched" for entry in report.entries)
    assert all(entry.edge_status == "matched" for entry in report.entries)
    assert _entry(report, INST_B).indexed_derived_from_instance_id == INST_A
    assert _entry(report, INST_B).local_derived_from_instance_ids == (INST_A,)
    assert _entry(report, INST_C).local_derived_from_instance_ids == (INST_B,)
    family = _family_view(report, FAMILY_A)
    assert family.instance_ids == (INST_A, INST_B, INST_C)
    assert family.root_instance_ids == (INST_A,)
    assert family.children == ((INST_A, (INST_B,)), (INST_B, (INST_C,)))
    assert report.anomalies == ()


def test_branching_children_adjacency_is_sorted(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    local_d = _register(
        path,
        tmp_path / "d",
        instance_id=INST_D,
        derived_from=INST_A,
        created_at=CREATED_AT_3,
    )
    local_b = _register(
        path,
        tmp_path / "b",
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    local_c = _register(
        path,
        tmp_path / "c",
        instance_id=INST_C,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )

    report = reconcile_instances(_load_ok(path), (local_d, local_c, local_b, local_a))

    family = _family_view(report, FAMILY_A)
    assert family.root_instance_ids == (INST_A,)
    assert family.children == ((INST_A, (INST_B, INST_C, INST_D)),)
    assert all(entry.category == "matched" for entry in report.entries)


def test_moved_instance_reports_indexed_and_local_locators(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    _register(path, old_root, instance_id=INST_A)
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))

    report = reconcile_instances(_load_ok(path), (_local(new_root),))

    entry = _entry(report, INST_A)
    assert entry.category == "moved"
    assert entry.edge_status == "matched"
    assert entry.indexed_locator == str(old_root.resolve())
    assert entry.local_locators == (str(new_root.resolve()),)
    assert entry.presented_locators == entry.local_locators


def test_moved_and_edge_divergent_are_reported_separately(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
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
    _write_project(new_root, instance_id=INST_B, derived_from=None)

    report = reconcile_instances(_load_ok(path), (_local(new_root),))

    entry = _entry(report, INST_B)
    assert entry.category == "moved"
    assert entry.edge_status == "divergent"
    assert entry.indexed_derived_from_instance_id == INST_A
    assert entry.local_derived_from_instance_ids == (None,)
    assert entry.local_derived_from_instance_id is None
    assert entry.indexed_locator == str(old_root.resolve())
    assert entry.local_locators == (str(new_root.resolve()),)


def test_copy_duplicate_presented_locals_list_both_locators(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    original = tmp_path / "original"
    _register(path, original, instance_id=INST_A)
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    before = path.read_bytes()

    report = reconcile_instances(
        _load_ok(path), (_local(original), _local(copy_root))
    )

    entry = _entry(report, INST_A)
    assert len(report.entries) == 1
    assert entry.category == "duplicate"
    assert entry.edge_status == "matched"
    assert entry.indexed_locator == str(original.resolve())
    assert entry.local_locators == tuple(
        sorted([str(original.resolve()), str(copy_root.resolve())])
    )
    assert path.read_bytes() == before


def test_presented_copy_is_duplicate_when_indexed_locator_still_presents(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    original = tmp_path / "original"
    _register(path, original, instance_id=INST_A)
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)

    report = reconcile_instances(_load_ok(path), (_local(copy_root),))

    entry = _entry(report, INST_A)
    # Duplicate takes precedence over moved: the indexed locator is
    # still live, so the presented other folder is a second copy.
    assert entry.category == "duplicate"
    assert entry.indexed_locator == str(original.resolve())
    assert entry.local_locators == tuple(
        sorted([str(original.resolve()), str(copy_root.resolve())])
    )


def test_deleted_indexed_instance_is_stale(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "gone"
    _register(path, root, instance_id=INST_A)
    shutil.rmtree(root)

    report = reconcile_instances(_load_ok(path), ())

    entry = _entry(report, INST_A)
    assert entry.category == "stale"
    assert entry.edge_status == "not_indexed"
    assert entry.indexed_locator == str(root.resolve())
    assert entry.local_locators == ()
    assert entry.local_derived_from_instance_ids == ()
    family = _family_view(report, FAMILY_A)
    assert family.instance_ids == (INST_A,)
    assert family.root_instance_ids == (INST_A,)
    assert family.children == ()


def test_pending_presented_instance_not_in_index(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    _write_project(
        tmp_path / "b",
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    local_b = _local(tmp_path / "b")

    report = reconcile_instances(_load_ok(path), (local_b,))

    pending = _entry(report, INST_B)
    assert pending.category == "pending"
    assert pending.edge_status == "not_indexed"
    assert pending.indexed_locator is None
    assert pending.indexed_derived_from_instance_id is None
    assert pending.local_locators == (str((tmp_path / "b").resolve()),)
    assert pending.local_derived_from_instance_ids == (INST_A,)
    # The live indexed instance is matched through verification of its
    # indexed locator even though it was not presented explicitly.
    assert _entry(report, INST_A).category == "matched"
    assert _entry(report, INST_A).local_locators == (
        str((tmp_path / "a").resolve()),
    )
    assert local_a.identity.instance_id == INST_A
    family = _family_view(report, FAMILY_A)
    assert family.instance_ids == (INST_A, INST_B)
    assert family.root_instance_ids == (INST_A,)
    assert family.children == ((INST_A, (INST_B,)),)


def test_edge_divergence_at_same_locator_keeps_matched_category(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    root_b = tmp_path / "b"
    _register(
        path,
        root_b,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    _write_project(root_b, instance_id=INST_B, derived_from=None)

    report = reconcile_instances(_load_ok(path), (local_a, _local(root_b)))

    entry = _entry(report, INST_B)
    assert entry.category == "matched"
    assert entry.edge_status == "divergent"
    assert entry.indexed_derived_from_instance_id == INST_A
    assert entry.local_derived_from_instance_ids == (None,)
    assert entry.indexed_locator == str(root_b.resolve())
    assert entry.local_locators == (str(root_b.resolve()),)
    family = _family_view(report, FAMILY_A)
    # The local edge is the family-view edge: B is now a derived root.
    assert family.root_instance_ids == (INST_A, INST_B)
    assert family.children == ()


def test_orphan_parent_is_root_and_informational_anomaly(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    local_b = _register(
        path,
        tmp_path / "b",
        instance_id=INST_B,
        derived_from=ABSENT_PARENT,
        created_at=CREATED_AT_2,
    )

    report = reconcile_instances(_load_ok(path), (local_b,))

    entry = _entry(report, INST_B)
    assert entry.category == "matched"
    assert entry.edge_status == "matched"
    family = _family_view(report, FAMILY_A)
    assert family.root_instance_ids == (INST_B,)
    assert family.children == ()
    assert len(report.anomalies) == 1
    anomaly = report.anomalies[0]
    assert anomaly.kind == "orphan_edge"
    assert anomaly.family_id == FAMILY_A
    assert anomaly.instance_id == INST_B
    assert anomaly.parent_instance_id == ABSENT_PARENT
    assert anomaly.cycle_instance_ids == ()


def test_crafted_cycle_among_presented_and_indexed_is_anomaly_not_error(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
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
    # Locally, A now derives from B while B derives from A.
    _write_project(root_a, instance_id=INST_A, derived_from=INST_B)

    report = reconcile_instances(_load_ok(path), (_local(root_a), _local(root_b)))

    entry_a = _entry(report, INST_A)
    assert entry_a.category == "matched"
    assert entry_a.edge_status == "divergent"
    assert entry_a.indexed_derived_from_instance_id is None
    assert entry_a.local_derived_from_instance_ids == (INST_B,)
    assert _entry(report, INST_B).edge_status == "matched"
    family = _family_view(report, FAMILY_A)
    assert family.root_instance_ids == ()
    assert family.children == ((INST_A, (INST_B,)), (INST_B, (INST_A,)))
    assert len(report.anomalies) == 1
    anomaly = report.anomalies[0]
    assert anomaly.kind == "cycle"
    assert anomaly.family_id == FAMILY_A
    assert anomaly.instance_id == INST_A
    assert anomaly.cycle_instance_ids == (INST_A, INST_B)
    assert anomaly.member_instance_ids == anomaly.cycle_instance_ids


def test_missing_index_makes_presented_locals_pending(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    _write_project(tmp_path / "a", instance_id=INST_A)
    local_a = _local(tmp_path / "a")

    loaded = load_coordination_index(path)
    assert loaded.state == "missing"

    report = reconcile_instances(loaded, (local_a,))

    assert report.state == "missing"
    assert report.diagnostic is None
    entry = _entry(report, INST_A)
    assert entry.category == "pending"
    assert entry.edge_status == "not_indexed"
    assert entry.indexed_locator is None
    assert entry.local_locators == (str((tmp_path / "a").resolve()),)
    family = _family_view(report, FAMILY_A)
    assert family.instance_ids == (INST_A,)
    assert family.root_instance_ids == (INST_A,)
    # Reconciliation creates nothing.
    assert not path.exists()


def test_corrupt_index_surfaces_diagnostic_and_claims_no_stale(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 2\nfamilies: [broken\n"
    path.write_text(content, encoding="utf-8")
    _write_project(tmp_path / "a", instance_id=INST_A)
    local_a = _local(tmp_path / "a")

    loaded = load_coordination_index(path)
    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"

    report = reconcile_instances(loaded, (local_a,))

    assert report.state == "unavailable"
    assert report.diagnostic == "index_corrupt"
    assert [entry.category for entry in report.entries] == ["pending"]
    assert all(entry.category != "stale" for entry in report.entries)
    assert _entry(report, INST_A).indexed_locator is None
    assert path.read_text(encoding="utf-8") == content


def test_duplicate_presented_locals_take_precedence_when_index_missing(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    original = tmp_path / "original"
    _write_project(original, instance_id=INST_A)
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)

    loaded = load_coordination_index(path)
    report = reconcile_instances(loaded, (_local(original), _local(copy_root)))

    assert report.state == "missing"
    entry = _entry(report, INST_A)
    assert entry.category == "duplicate"
    assert entry.local_locators == tuple(
        sorted([str(original.resolve()), str(copy_root.resolve())])
    )


def test_invalid_nearest_marker_at_indexed_locator_counts_as_not_presenting(
    tmp_path: Path,
) -> None:
    outer = tmp_path / "outer"
    _write_project(outer, instance_id=INST_A)
    outer_local = _local(outer)
    inner = outer / "inner"
    invalid_marker = inner / ".harpia" / "project.yml"
    invalid_marker.parent.mkdir(parents=True)
    invalid_marker.write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )
    # Premise: resolution at the indexed locator fails at the invalid
    # nearest marker instead of climbing to the valid outer instance.
    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(inner)

    indexed_inner = str(inner.resolve())
    load_result = CoordinationIndexLoadResult(
        "ok",
        CoordinationIndex(
            schema_version=2,
            families=[
                CoordinationFamily(
                    family_id=FAMILY_A,
                    family_name="Example",
                    instances=[
                        CoordinationInstance(
                            instance_id=INST_A,
                            created_at=CREATED_AT,
                            derived_from_instance_id=None,
                            locator=indexed_inner,
                        )
                    ],
                )
            ],
        ),
    )

    moved_report = reconcile_instances(load_result, (outer_local,))
    moved = _entry(moved_report, INST_A)
    assert moved.category == "moved"
    assert moved.edge_status == "matched"
    assert moved.indexed_locator == indexed_inner
    assert moved.local_locators == (str(outer.resolve()),)

    stale_report = reconcile_instances(load_result, ())
    stale = _entry(stale_report, INST_A)
    assert stale.category == "stale"
    assert stale.local_locators == ()


def test_entries_and_families_are_sorted_by_family_then_instance(
    tmp_path: Path,
) -> None:
    _write_project(
        tmp_path / "b-family",
        family_id=FAMILY_B,
        instance_id=INST_B,
    )
    _write_project(tmp_path / "a-family", instance_id=INST_A)
    load_result = CoordinationIndexLoadResult(
        "ok", CoordinationIndex(schema_version=2, families=[])
    )

    report = reconcile_instances(
        load_result,
        (_local(tmp_path / "b-family"), _local(tmp_path / "a-family")),
    )

    assert [(entry.family_id, entry.instance_id) for entry in report.entries] == [
        (FAMILY_A, INST_A),
        (FAMILY_B, INST_B),
    ]
    assert [family.family_id for family in report.families] == [FAMILY_A, FAMILY_B]
    assert {entry.category for entry in report.entries} == {"pending"}


def test_empty_ok_index_and_no_presented_locals_is_empty_report(
    tmp_path: Path,
) -> None:
    load_result = CoordinationIndexLoadResult(
        "ok", CoordinationIndex(schema_version=2, families=[])
    )

    report = reconcile_instances(load_result, ())

    assert report.state == "ok"
    assert report.diagnostic is None
    assert report.entries == ()
    assert report.families == ()
    assert report.anomalies == ()


def test_report_is_pure_and_idempotent_and_uses_no_git(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    local_a = _register(path, tmp_path / "a", instance_id=INST_A)
    local_b = _register(
        path,
        tmp_path / "b",
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    first = reconcile_instances(_load_ok(path), (local_a, local_b))
    second = reconcile_instances(_load_ok(path), (local_b, local_a))

    assert first == second
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode
    assert sorted(child.name for child in path.parent.iterdir()) == [path.name]
    assert [found for found in tmp_path.rglob(".git")] == []
    # No Git directory was created or consulted in any project root.
    for root in (tmp_path / "a", tmp_path / "b"):
        assert not (root / ".git").exists()


def test_index_file_bytes_are_unchanged_by_reconciliation(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    # A hand-written valid index naming a live project; reconciliation
    # must not rewrite it even though it only reads.
    local_a_root = tmp_path / "a"
    _write_project(local_a_root, instance_id=INST_A)
    raw: dict[str, Any] = {
        "schema_version": 2,
        "families": [
            {
                "family_id": FAMILY_A,
                "family_name": "Example",
                "instances": [
                    {
                        "instance_id": INST_A,
                        "created_at": CREATED_AT,
                        "derived_from_instance_id": None,
                        "locator": str(local_a_root.resolve()),
                    }
                ],
            }
        ],
    }
    content = yaml.safe_dump(raw, sort_keys=False)
    path.write_text(content, encoding="utf-8")

    report = reconcile_instances(_load_ok(path), (_local(local_a_root),))

    assert _entry(report, INST_A).category == "matched"
    assert path.read_text(encoding="utf-8") == content


def test_family_mismatch_same_locator_exposes_both_family_ids(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_project(
        root,
        family_id=FAMILY_B,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    load_result = CoordinationIndexLoadResult(
        "ok",
        CoordinationIndex(
            schema_version=2,
            families=[
                CoordinationFamily(
                    family_id=FAMILY_A,
                    family_name="Example",
                    instances=[
                        CoordinationInstance(
                            instance_id=INST_A,
                            created_at=CREATED_AT,
                            derived_from_instance_id=INST_B,
                            locator=str(root.resolve()),
                        )
                    ],
                )
            ],
        ),
    )

    report = reconcile_instances(load_result, (_local(root),))

    entry = _entry(report, INST_A)
    assert entry.category == "pending"
    assert entry.edge_status == "matched"
    assert entry.indexed_family_id == FAMILY_A
    assert entry.local_family_ids == (FAMILY_B,)
    assert entry.indexed_locator == str(root.resolve())
    assert entry.indexed_derived_from_instance_id == INST_B
    assert entry.local_derived_from_instance_ids == (INST_B,)


def test_family_mismatch_copy_elsewhere_exposes_both_family_ids(
    tmp_path: Path,
) -> None:
    original = tmp_path / "original"
    _write_project(
        original,
        family_id=FAMILY_A,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    _write_project(
        copy_root,
        family_id=FAMILY_B,
        instance_id=INST_A,
        derived_from=INST_B,
    )
    load_result = CoordinationIndexLoadResult(
        "ok",
        CoordinationIndex(
            schema_version=2,
            families=[
                CoordinationFamily(
                    family_id=FAMILY_A,
                    family_name="Example",
                    instances=[
                        CoordinationInstance(
                            instance_id=INST_A,
                            created_at=CREATED_AT,
                            derived_from_instance_id=INST_B,
                            locator=str(original.resolve()),
                        )
                    ],
                )
            ],
        ),
    )

    report = reconcile_instances(load_result, (_local(copy_root),))

    entry = _entry(report, INST_A)
    assert entry.category == "duplicate"
    assert entry.edge_status == "matched"
    assert entry.indexed_family_id == FAMILY_A
    assert entry.local_family_ids == (FAMILY_A, FAMILY_B)
    assert entry.indexed_locator == str(original.resolve())
    assert entry.local_locators == tuple(
        sorted([str(original.resolve()), str(copy_root.resolve())])
    )
    assert entry.local_derived_from_instance_ids == (INST_B, INST_B)


def test_duplicate_divergent_parents_align_with_locators(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    _register(path, tmp_path / "a", instance_id=INST_A)
    original = tmp_path / "original"
    _register(
        path,
        original,
        instance_id=INST_B,
        derived_from=INST_A,
        created_at=CREATED_AT_2,
    )
    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    _write_project(
        copy_root,
        instance_id=INST_B,
        derived_from=INST_C,
        created_at=CREATED_AT_2,
    )

    report = reconcile_instances(
        _load_ok(path), (_local(original), _local(copy_root))
    )

    entry = _entry(report, INST_B)
    assert entry.category == "duplicate"
    assert entry.edge_status == "divergent"
    assert entry.indexed_derived_from_instance_id == INST_A
    # Locators sort copy before original; parents align in that order.
    assert entry.local_locators == (
        str(copy_root.resolve()),
        str(original.resolve()),
    )
    assert entry.local_derived_from_instance_ids == (INST_C, INST_A)
