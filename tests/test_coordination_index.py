import os
import shutil
import stat
import uuid
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
import yaml

from harpia.config import coordination_index as coordination_module
from harpia.config.coordination_index import (
    CoordinationFamily,
    CoordinationIndex,
    CoordinationInstance,
    CoordinationRegistrationResult,
    coordination_outcome,
    coordination_state_for,
    families_by_display_name,
    find_family_and_instance_by_instance_id,
    load_coordination_index,
    newest_instance_id,
    register_or_reconcile_local_instance,
)
from harpia.config.paths import (
    coordination_index_path,
    managed_installation_path,
    user_data_path,
)
from harpia.config.project_origin import (
    LocalInstance,
    resolve_local_instance,
)

FAMILY_A = "fam_" + "a" * 32
FAMILY_B = "fam_" + "b" * 32
ROOT_A = "inst_" + "a" * 32
DERIVED_A = "inst_" + "b" * 32
DERIVED_A2 = "inst_" + "c" * 32
ROOT_A2 = "inst_" + "d" * 32
ROOT_B = "inst_" + "e" * 32
OTHER_INSTANCE = "inst_" + "f" * 32
CREATED_AT = "2026-01-01T12:00:00Z"
CREATED_AT_2 = "2026-01-02T12:00:00Z"


def _write_project(
    root: Path,
    *,
    family_id: str = FAMILY_A,
    family_name: str = "Example",
    instance_id: str = ROOT_A,
    created_at: str = CREATED_AT,
    derived: str = "null",
) -> Path:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {family_id}
  family_name: {family_name}
  instance_id: {instance_id}
  created_at: "{created_at}"
  derived_from_instance_id: {derived}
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


def _root(root: Path, **kwargs: Any) -> LocalInstance:
    _write_project(root, **kwargs)
    return _local(root)


def _derived(
    root: Path,
    *,
    instance_id: str = DERIVED_A,
    derived: str = ROOT_A,
    family_id: str = FAMILY_A,
    family_name: str = "Example",
    created_at: str = CREATED_AT,
) -> LocalInstance:
    _write_project(
        root,
        family_id=family_id,
        family_name=family_name,
        instance_id=instance_id,
        created_at=created_at,
        derived=derived,
    )
    return _local(root)


def _index_path(tmp_path: Path) -> Path:
    return tmp_path / "durable" / "coordination-index.yml"


def _raw_index(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _valid_raw(locator: str) -> dict[str, Any]:
    return {
        "schema_version": 2,
        "families": [
            {
                "family_id": FAMILY_A,
                "family_name": "Example",
                "instances": [
                    {
                        "instance_id": ROOT_A,
                        "created_at": CREATED_AT,
                        "derived_from_instance_id": None,
                        "locator": locator,
                    }
                ],
            }
        ],
    }


def _all_keys(value: Any) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            keys.add(str(key))
            keys |= _all_keys(item)
    elif isinstance(value, list):
        for item in value:
            keys |= _all_keys(item)
    return keys


def test_missing_index_loads_empty_pending_and_local_resolution_unaffected(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    local = _root(tmp_path / "project")

    result = load_coordination_index(path)

    assert result.state == "missing"
    assert result.diagnostic is None
    assert result.index == CoordinationIndex(schema_version=2, families=[])
    assert coordination_state_for(local, result) == "pending"
    # Local resolution is unaffected by a missing index.
    assert _local(tmp_path / "project").identity.instance_id == ROOT_A


def test_register_root_creates_durable_file_and_derives_registered(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    local = _root(tmp_path / "project")

    result = register_or_reconcile_local_instance(path, local)

    assert result.outcome == "registered"
    assert result.diagnostic is None
    assert path.is_file()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    assert coordination_state_for(local, loaded) == "registered"
    raw = _raw_index(path)
    assert raw == _valid_raw(str((tmp_path / "project").resolve()))
    assert set(raw) == {"schema_version", "families"}


def test_registering_same_instance_twice_is_idempotent_without_rewrite(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    local = _root(tmp_path / "project")
    assert (
        register_or_reconcile_local_instance(path, local).outcome == "registered"
    )
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    second = register_or_reconcile_local_instance(path, local)

    assert second.outcome == "already_registered"
    assert second.diagnostic is None
    assert path.read_bytes() == before_bytes
    assert path.stat().st_ino == before_inode


def test_name_snapshot_change_is_the_only_noop_path_write(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    register_or_reconcile_local_instance(path, local)
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    renamed = _root(root, family_name="Renamed")
    result = register_or_reconcile_local_instance(path, renamed)

    assert result.outcome == "already_registered"
    assert path.read_bytes() != before_bytes
    assert path.stat().st_ino != before_inode
    assert _raw_index(path)["families"][0]["family_name"] == "Renamed"

    stable_inode = path.stat().st_ino
    again = register_or_reconcile_local_instance(path, renamed)
    assert again.outcome == "already_registered"
    assert path.stat().st_ino == stable_inode


def test_derived_first_registers_then_root_joins_family(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    derived = _derived(tmp_path / "wt1")

    result = register_or_reconcile_local_instance(path, derived)

    assert result.outcome == "registered"
    family = _raw_index(path)["families"][0]
    assert "master_instance_id" not in family
    assert family["instances"] == [
        {
            "instance_id": DERIVED_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": ROOT_A,
            "locator": str((tmp_path / "wt1").resolve()),
        }
    ]

    derived2 = _derived(tmp_path / "wt2", instance_id=DERIVED_A2)
    assert register_or_reconcile_local_instance(path, derived2).outcome == "registered"
    family = _raw_index(path)["families"][0]
    assert len(family["instances"]) == 2

    # A later root joins the known family like any other instance.
    root = _root(tmp_path / "root")
    assert register_or_reconcile_local_instance(path, root).outcome == "registered"
    family = _raw_index(path)["families"][0]
    assert "master_instance_id" not in family
    assert [i["instance_id"] for i in family["instances"]] == [
        DERIVED_A,
        DERIVED_A2,
        ROOT_A,
    ]
    assert load_coordination_index(path).state == "ok"


def test_new_derived_in_known_family_registers_alongside_root(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    root = _root(tmp_path / "root")
    register_or_reconcile_local_instance(path, root)

    derived = _derived(tmp_path / "wt")
    result = register_or_reconcile_local_instance(path, derived)

    assert result.outcome == "registered"
    family = _raw_index(path)["families"][0]
    assert "master_instance_id" not in family
    assert [i["instance_id"] for i in family["instances"]] == [
        ROOT_A,
        DERIVED_A,
    ]
    assert family["instances"][1]["derived_from_instance_id"] == ROOT_A


def test_moved_instance_heals_locator_preserving_identity(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    local = _root(old_root)
    register_or_reconcile_local_instance(path, local)

    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    moved = _local(new_root)
    result = register_or_reconcile_local_instance(path, moved)

    assert result.outcome == "locator_healed"
    assert result.diagnostic is None
    family = _raw_index(path)["families"][0]
    assert family["family_id"] == FAMILY_A
    assert "master_instance_id" not in family
    assert family["instances"] == [
        {
            "instance_id": ROOT_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": None,
            "locator": str(new_root.resolve()),
        }
    ]


def test_moved_instance_heals_when_old_locator_is_different_identity(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _root(old_root))
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))

    # A different instance now occupies the old locator.
    _root(old_root, instance_id=OTHER_INSTANCE)

    result = register_or_reconcile_local_instance(path, _local(new_root))

    assert result.outcome == "locator_healed"
    family = _raw_index(path)["families"][0]
    assert family["instances"][0]["locator"] == str(new_root.resolve())
    assert family["instances"][0]["instance_id"] == ROOT_A


def test_moved_instance_heals_when_old_locator_is_invalid(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _root(old_root))
    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))

    invalid_marker = old_root / ".harpia" / "project.yml"
    invalid_marker.parent.mkdir(parents=True, exist_ok=True)
    invalid_marker.write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )

    result = register_or_reconcile_local_instance(path, _local(new_root))

    assert result.outcome == "locator_healed"
    assert _load_locator(path) == str(new_root.resolve())


def _load_locator(path: Path) -> str:
    return str(_raw_index(path)["families"][0]["instances"][0]["locator"])


def test_duplicate_live_copy_is_reported_and_indexed_locator_preserved(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    original = tmp_path / "original"
    register_or_reconcile_local_instance(path, _root(original))
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    copy_local = _local(copy_root)
    assert copy_local.identity.instance_id == ROOT_A

    result = register_or_reconcile_local_instance(path, copy_local)

    assert result.outcome == "duplicate_copy"
    assert result.indexed_locator == str(original.resolve())
    assert result.attempted_locator == str(copy_root.resolve())
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode
    assert _load_locator(path) == str(original.resolve())
    # The copy is never adopted as a second entry.
    assert len(_raw_index(path)["families"][0]["instances"]) == 1


@pytest.mark.parametrize(
    ("derived", "created_at"),
    [
        (OTHER_INSTANCE, CREATED_AT),
        ("null", CREATED_AT_2),
        (OTHER_INSTANCE, CREATED_AT_2),
    ],
)
def test_duplicate_copy_precedence_over_edge_and_snapshot_divergence(
    tmp_path: Path, derived: str, created_at: str
) -> None:
    path = _index_path(tmp_path)
    original = tmp_path / "original"
    register_or_reconcile_local_instance(path, _root(original))
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    copy_root = tmp_path / "copy"
    shutil.copytree(original, copy_root)
    # The live copy additionally diverges in its derivation edge and/or
    # created_at snapshot; duplicate detection still wins, zero writes.
    _write_project(
        copy_root,
        instance_id=ROOT_A,
        derived=derived,
        created_at=created_at,
    )

    result = register_or_reconcile_local_instance(path, _local(copy_root))

    assert result.outcome == "duplicate_copy"
    assert result.diagnostic is None
    assert result.previous_derived_from_instance_id is None
    assert result.new_derived_from_instance_id is None
    assert result.indexed_locator == str(original.resolve())
    assert result.attempted_locator == str(copy_root.resolve())
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_heal_to_cycle_is_rejected_without_writing(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    root_a = tmp_path / "a"
    root_b = tmp_path / "b"
    register_or_reconcile_local_instance(path, _root(root_a))
    register_or_reconcile_local_instance(path, _derived(root_b))
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    # Healing ROOT_A's edge to DERIVED_A would close A -> B -> A.
    _write_project(root_a, instance_id=ROOT_A, derived=DERIVED_A)
    result = register_or_reconcile_local_instance(path, _local(root_a))

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode
    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    entries = {e.instance_id: e for e in loaded.index.families[0].instances}
    assert entries[ROOT_A].derived_from_instance_id is None
    assert entries[DERIVED_A].derived_from_instance_id == ROOT_A


def test_registration_completing_forward_reference_cycle_is_rejected(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    root_b = tmp_path / "b"
    # DERIVED_A derives from ROOT_A, which is not indexed yet (forward
    # reference); storing that orphan edge alone loads fine.
    register_or_reconcile_local_instance(path, _derived(root_b))
    assert load_coordination_index(path).state == "ok"
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    # Registering ROOT_A derived from DERIVED_A would close the cycle.
    root_a = tmp_path / "a"
    _write_project(root_a, instance_id=ROOT_A, derived=DERIVED_A)
    result = register_or_reconcile_local_instance(path, _local(root_a))

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode
    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    assert [e.instance_id for e in loaded.index.families[0].instances] == [
        DERIVED_A
    ]


def test_family_mismatch_conflict_writes_nothing(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    register_or_reconcile_local_instance(path, _root(tmp_path / "first"))
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    divergent = _root(
        tmp_path / "second", family_id=FAMILY_B, instance_id=ROOT_A
    )
    result = register_or_reconcile_local_instance(path, divergent)

    assert result.outcome == "conflict"
    assert result.diagnostic == "identity_family_mismatch"
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_two_roots_same_family_both_register_ok(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    register_or_reconcile_local_instance(path, _root(tmp_path / "first"))

    second_root = _root(tmp_path / "second", instance_id=ROOT_A2)
    result = register_or_reconcile_local_instance(path, second_root)

    assert result.outcome == "registered"
    assert result.diagnostic is None
    family = _raw_index(path)["families"][0]
    assert "master_instance_id" not in family
    assert [i["instance_id"] for i in family["instances"]] == [ROOT_A, ROOT_A2]
    assert all(
        i["derived_from_instance_id"] is None for i in family["instances"]
    )
    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    assert coordination_state_for(second_root, loaded) == "registered"


@pytest.mark.parametrize(
    ("previous_yaml", "updated_yaml", "previous_id", "updated_id"),
    [
        (ROOT_A, OTHER_INSTANCE, ROOT_A, OTHER_INSTANCE),
        ("null", ROOT_A, None, ROOT_A),
        (ROOT_A, "null", ROOT_A, None),
    ],
)
def test_edge_divergence_heals_from_local_at_same_locator(
    tmp_path: Path,
    previous_yaml: str,
    updated_yaml: str,
    previous_id: str | None,
    updated_id: str | None,
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    _write_project(root, instance_id=DERIVED_A, derived=previous_yaml)
    register_or_reconcile_local_instance(path, _local(root))
    before_inode = path.stat().st_ino

    _write_project(root, instance_id=DERIVED_A, derived=updated_yaml)
    result = register_or_reconcile_local_instance(path, _local(root))

    assert result.outcome == "edge_healed"
    assert result.diagnostic == "edge_updated"
    assert result.previous_derived_from_instance_id == previous_id
    assert result.new_derived_from_instance_id == updated_id
    assert path.stat().st_ino != before_inode
    family = _raw_index(path)["families"][0]
    assert family["instances"][0]["derived_from_instance_id"] == updated_id
    assert family["instances"][0]["locator"] == str(root.resolve())

    stable_inode = path.stat().st_ino
    again = register_or_reconcile_local_instance(path, _local(root))
    assert again.outcome == "already_registered"
    assert again.diagnostic is None
    assert path.stat().st_ino == stable_inode


def test_edge_and_locator_divergence_heals_locator_with_edge_diagnostic(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _derived(old_root))

    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    _write_project(new_root, instance_id=DERIVED_A, derived=OTHER_INSTANCE)

    result = register_or_reconcile_local_instance(path, _local(new_root))

    assert result.outcome == "locator_healed"
    assert result.diagnostic == "edge_updated"
    assert result.previous_derived_from_instance_id == ROOT_A
    assert result.new_derived_from_instance_id == OTHER_INSTANCE
    instance = _raw_index(path)["families"][0]["instances"][0]
    assert instance["locator"] == str(new_root.resolve())
    assert instance["derived_from_instance_id"] == OTHER_INSTANCE


def test_created_at_snapshot_mismatch_heals_silently(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    register_or_reconcile_local_instance(path, _root(root))
    before_bytes = path.read_bytes()
    before_inode = path.stat().st_ino

    updated = _root(root, created_at=CREATED_AT_2)
    result = register_or_reconcile_local_instance(path, updated)

    assert result.outcome == "already_registered"
    assert result.diagnostic is None
    assert path.read_bytes() != before_bytes
    assert path.stat().st_ino != before_inode
    assert _raw_index(path)["families"][0]["instances"][0]["created_at"] == (
        CREATED_AT_2
    )

    stable_inode = path.stat().st_ino
    again = register_or_reconcile_local_instance(path, updated)
    assert again.outcome == "already_registered"
    assert path.stat().st_ino == stable_inode


def test_same_display_name_different_families_coexist(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    first = _root(tmp_path / "first")
    second = _root(
        tmp_path / "second",
        family_id=FAMILY_B,
        instance_id=ROOT_B,
        family_name="Example",
    )

    assert register_or_reconcile_local_instance(path, first).outcome == "registered"
    assert register_or_reconcile_local_instance(path, second).outcome == "registered"

    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    assert {f.family_id for f in loaded.index.families} == {FAMILY_A, FAMILY_B}
    assert {f.family_name for f in loaded.index.families} == {"Example"}
    assert coordination_state_for(first, loaded) == "registered"
    assert coordination_state_for(second, loaded) == "registered"


def test_coordination_pending_for_unknown_instance_in_ok_index(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    register_or_reconcile_local_instance(path, _root(tmp_path / "first"))
    loaded = load_coordination_index(path)
    absent = _derived(tmp_path / "absent")

    assert loaded.state == "ok"
    assert coordination_state_for(absent, loaded) == "pending"


def test_corrupt_yaml_is_unavailable_preserved_and_register_writes_nothing(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 2\nfamilies: [broken\n"
    path.write_text(content, encoding="utf-8")
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    assert loaded.index == CoordinationIndex(schema_version=2, families=[])
    assert coordination_state_for(local, loaded) == "unavailable"

    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.read_text(encoding="utf-8") == content
    # Local resolution remains unaffected.
    assert _local(tmp_path / "project").identity.instance_id == ROOT_A


def test_undecodable_index_is_unavailable_and_preserved(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = b"schema_version: 2\nfamilies: \xff\n"
    path.write_bytes(content)
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.read_bytes() == content


def test_non_regular_index_path_is_unavailable_and_preserved(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    path.mkdir(parents=True)
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.is_dir()
    assert _local(tmp_path / "project").identity.instance_id == ROOT_A


@pytest.mark.parametrize(
    "schema_line",
    ["1", "3", "2.0", '"2"', "true"],
)
def test_non_integer_2_schema_version_is_unsupported_and_preserved(
    tmp_path: Path, schema_line: str
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = f"schema_version: {schema_line}\nfamilies: []\n"
    path.write_text(content, encoding="utf-8")
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "unsupported_schema_version"
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "unsupported_schema_version"
    assert path.read_text(encoding="utf-8") == content


def test_schema_1_legacy_content_is_never_migrated_or_overwritten(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = (
        "schema_version: 1\n"
        "projects:\n"
        "  - name: legacy\n"
        "    address: /somewhere/legacy\n"
        "    harness: OpenCode\n"
    )
    path.write_text(content, encoding="utf-8")
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "unsupported_schema_version"
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "unsupported_schema_version"
    assert path.read_text(encoding="utf-8") == content


def _corrupt_variants(locator: str) -> dict[str, dict[str, Any]]:
    base = _valid_raw(locator)

    extra_instance = deepcopy(base)
    extra_instance["families"][0]["instances"][0]["branch"] = "main"

    extra_policy = deepcopy(base)
    extra_policy["policy"] = {"preset": "free"}

    extra_family = deepcopy(base)
    extra_family["families"][0]["policy"] = {}

    bad_family_id = deepcopy(base)
    bad_family_id["families"][0]["family_id"] = "fam_short"

    bad_instance_id = deepcopy(base)
    bad_instance_id["families"][0]["instances"][0]["instance_id"] = (
        "inst_" + "A" * 32
    )

    duplicate_family = deepcopy(base)
    second_family = deepcopy(base["families"][0])
    second_family["instances"] = [
        {
            "instance_id": DERIVED_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": ROOT_A,
            "locator": locator,
        }
    ]
    duplicate_family["families"].append(second_family)

    duplicate_instance = deepcopy(base)
    other_family = deepcopy(base["families"][0])
    other_family["family_id"] = FAMILY_B
    duplicate_instance["families"].append(other_family)

    removed_master_pointer = deepcopy(base)
    removed_master_pointer["families"][0]["master_instance_id"] = ROOT_A

    removed_instance_role = deepcopy(base)
    removed_instance_role["families"][0]["instances"][0]["instance_role"] = "master"

    missing_derived = deepcopy(base)
    del missing_derived["families"][0]["instances"][0]["derived_from_instance_id"]

    missing_created_at = deepcopy(base)
    del missing_created_at["families"][0]["instances"][0]["created_at"]

    malformed_created_at = deepcopy(base)
    malformed_created_at["families"][0]["instances"][0]["created_at"] = (
        "2026-02-30T12:00:00Z"
    )

    non_ascii_created_at = deepcopy(base)
    non_ascii_created_at["families"][0]["instances"][0]["created_at"] = (
        "२०२६-01-01T12:00:00Z"
    )

    malformed_derived = deepcopy(base)
    malformed_derived["families"][0]["instances"][0][
        "derived_from_instance_id"
    ] = "not-an-instance"

    self_derived = deepcopy(base)
    self_derived["families"][0]["instances"][0][
        "derived_from_instance_id"
    ] = ROOT_A

    derivation_cycle = deepcopy(base)
    derivation_cycle["families"][0]["instances"] = [
        {
            "instance_id": ROOT_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": DERIVED_A,
            "locator": locator,
        },
        {
            "instance_id": DERIVED_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": ROOT_A,
            "locator": locator,
        },
    ]

    relative_locator = deepcopy(base)
    relative_locator["families"][0]["instances"][0]["locator"] = "relative/path"

    blank_locator = deepcopy(base)
    blank_locator["families"][0]["instances"][0]["locator"] = "   "

    blank_name = deepcopy(base)
    blank_name["families"][0]["family_name"] = "   "

    missing_families = {"schema_version": 2}

    missing_instances = deepcopy(base)
    del missing_instances["families"][0]["instances"]

    return {
        "extra_instance_field": extra_instance,
        "extra_top_level_field": extra_policy,
        "extra_family_field": extra_family,
        "malformed_family_id": bad_family_id,
        "malformed_instance_id": bad_instance_id,
        "duplicate_family_id": duplicate_family,
        "duplicate_instance_id": duplicate_instance,
        "removed_master_pointer_field": removed_master_pointer,
        "removed_instance_role_field": removed_instance_role,
        "missing_derived_from_instance_id": missing_derived,
        "missing_created_at": missing_created_at,
        "malformed_created_at": malformed_created_at,
        "malformed_created_at_non_ascii_digits": non_ascii_created_at,
        "malformed_derived_from_instance_id": malformed_derived,
        "self_derived_instance": self_derived,
        "derivation_cycle": derivation_cycle,
        "relative_locator": relative_locator,
        "blank_locator": blank_locator,
        "blank_family_name": blank_name,
        "missing_families": missing_families,
        "missing_instances": missing_instances,
    }


@pytest.mark.parametrize(
    "variant_name",
    sorted(_corrupt_variants("/tmp/example").keys()),
)
def test_strict_v2_invariant_violations_are_corrupt(
    tmp_path: Path, variant_name: str
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    raw = _corrupt_variants(str((tmp_path / "project").resolve()))[variant_name]
    content = yaml.safe_dump(raw, sort_keys=False)
    path.write_text(content, encoding="utf-8")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    assert path.read_text(encoding="utf-8") == content


def test_derivation_cycle_in_stored_index_is_unavailable_and_preserved(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    locator = str((tmp_path / "project").resolve())
    raw = _corrupt_variants(locator)["derivation_cycle"]
    content = yaml.safe_dump(raw, sort_keys=False)
    path.write_text(content, encoding="utf-8")
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.read_text(encoding="utf-8") == content


def test_serialized_keys_are_exactly_the_model_fields(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    register_or_reconcile_local_instance(path, _root(tmp_path / "root"))
    register_or_reconcile_local_instance(path, _derived(tmp_path / "wt"))

    raw = _raw_index(path)

    assert _all_keys(raw) == {
        "schema_version",
        "families",
        "family_id",
        "family_name",
        "instances",
        "instance_id",
        "created_at",
        "derived_from_instance_id",
        "locator",
    }
    text = path.read_text(encoding="utf-8")
    for forbidden in (
        "branch",
        "policy",
        "agent",
        "finding",
        "master",
        "instance_role",
    ):
        assert forbidden not in text


def test_replace_failure_cleans_temp_and_preserves_original(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    register_or_reconcile_local_instance(path, _root(tmp_path / "root"))
    before = path.read_bytes()
    derived = _derived(tmp_path / "wt")

    original_replace = Path.replace

    def failing_replace(self: Path, target: Path) -> Path:
        if self.parent == path.parent and self.name.startswith("."):
            raise OSError("injected replace failure")
        return original_replace(self, target)

    monkeypatch.setattr(Path, "replace", failing_replace)
    result = register_or_reconcile_local_instance(path, derived)

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert path.read_bytes() == before
    assert sorted(p.name for p in path.parent.iterdir()) == [path.name]


def test_replace_failure_on_first_create_leaves_no_file_or_temp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    local = _root(tmp_path / "project")
    original_replace = Path.replace

    def failing_replace(self: Path, target: Path) -> Path:
        if self.parent == path.parent and self.name.startswith("."):
            raise OSError("injected replace failure")
        return original_replace(self, target)

    monkeypatch.setattr(Path, "replace", failing_replace)
    result = register_or_reconcile_local_instance(path, local)

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert not path.exists()
    assert list(path.parent.iterdir()) == []


def test_coordination_index_path_is_under_user_data_not_managed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.config.paths as paths_module

    durable = tmp_path / "xdg-data" / "harpia"
    monkeypatch.setattr(paths_module, "user_data_path", lambda: durable)

    assert coordination_index_path() == durable / "coordination-index.yml"
    assert not coordination_index_path().is_relative_to(managed_installation_path())
    # The unpatched helper also follows user_data_path() exactly.
    monkeypatch.undo()
    assert coordination_index_path() == user_data_path() / "coordination-index.yml"
    assert coordination_index_path().name == "coordination-index.yml"


def test_coordination_module_does_not_import_legacy_registry_models() -> None:
    source = Path(coordination_module.__file__).read_text(encoding="utf-8")
    assert "project_registry" not in source
    assert "RegisteredProject" not in source
    assert "ProjectRegistry" not in source


def _inject_failing_replace(
    monkeypatch: pytest.MonkeyPatch, index_path: Path
) -> None:
    original_replace = Path.replace

    def failing_replace(self: Path, target: Path) -> Path:
        if self.parent == index_path.parent and self.name.startswith("."):
            raise OSError("injected replace failure")
        return original_replace(self, target)

    monkeypatch.setattr(Path, "replace", failing_replace)


def test_deeply_nested_families_yaml_loads_unavailable_index_corrupt_without_raising(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 2\nfamilies: " + "[" * 2000 + "]" * 2000 + "\n"
    path.write_text(content, encoding="utf-8")
    before_inode = path.stat().st_ino
    local = _root(tmp_path / "project")

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    assert loaded.index == CoordinationIndex(schema_version=2, families=[])
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.read_bytes() == content.encode("utf-8")
    assert path.stat().st_ino == before_inode


@pytest.mark.parametrize(
    ("parse_fails", "diagnostic"),
    [(True, "index_corrupt"), (False, "unsupported_schema_version")],
)
def test_large_integer_schema_version_preserves_index_for_both_parser_outcomes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, parse_fails: bool, diagnostic: str,
) -> None:
    path = _index_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = "schema_version: 0x" + "f" * 5000 + "\nfamilies: []\n"
    path.write_text(content, encoding="utf-8")
    before_inode = path.stat().st_ino
    local = _root(tmp_path / "project")
    if parse_fails:
        def fail_parse(text: str) -> object:
            assert text == content
            raise ValueError("synthetic integer conversion failure")

        monkeypatch.setattr(coordination_module.yaml, "safe_load", fail_parse)

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == diagnostic
    assert loaded.index == CoordinationIndex(schema_version=2, families=[])
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == diagnostic
    assert path.read_bytes() == content.encode("utf-8")
    assert path.stat().st_ino == before_inode


@pytest.mark.parametrize(
    "locator_form",
    ["trailing_slash", "dot_segment", "double_slash_prefix"],
)
def test_noncanonical_locator_loads_canonicalized_reregisters_already_registered(
    tmp_path: Path, locator_form: str
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    canonical = str(root.resolve())
    variants = {
        "trailing_slash": canonical + "/",
        "dot_segment": canonical + "/.",
        "double_slash_prefix": "/" + canonical,
    }
    path.parent.mkdir(parents=True)
    path.write_text(
        yaml.safe_dump(_valid_raw(variants[locator_form]), sort_keys=False),
        encoding="utf-8",
    )
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    loaded = load_coordination_index(path)

    assert loaded.state == "ok"
    assert loaded.diagnostic is None
    assert loaded.index.families[0].instances[0].locator == canonical
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "already_registered"
    assert result.outcome != "duplicate_copy"
    assert result.diagnostic is None
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_symlink_alias_locator_loads_canonicalized_reregisters_already_registered(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    canonical = str(root.resolve())
    alias = tmp_path / "alias"
    alias.symlink_to(Path(canonical), target_is_directory=True)
    path.parent.mkdir(parents=True)
    path.write_text(
        yaml.safe_dump(_valid_raw(str(alias)), sort_keys=False),
        encoding="utf-8",
    )
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    loaded = load_coordination_index(path)

    assert loaded.state == "ok"
    assert loaded.index.families[0].instances[0].locator == canonical
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "already_registered"
    assert result.outcome != "duplicate_copy"
    assert result.diagnostic is None
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_move_plus_symlink_at_old_path_is_not_duplicate_copy(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _root(old_root))
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    old_root.symlink_to(new_root.resolve(), target_is_directory=True)
    canonical_new = str(new_root.resolve())

    loaded = load_coordination_index(path)
    assert loaded.state == "ok"
    assert loaded.index.families[0].instances[0].locator == canonical_new

    result = register_or_reconcile_local_instance(path, _local(new_root))

    assert result.outcome == "already_registered"
    assert result.outcome != "duplicate_copy"
    assert result.diagnostic is None
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_nul_containing_locator_loads_unavailable_index_corrupt(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    nul_locator = str(root.resolve()) + "\x00extra"
    path.parent.mkdir(parents=True)
    path.write_text(
        yaml.safe_dump(_valid_raw(nul_locator), sort_keys=False),
        encoding="utf-8",
    )
    before = path.read_bytes()
    before_inode = path.stat().st_ino

    loaded = load_coordination_index(path)

    assert loaded.state == "unavailable"
    assert loaded.diagnostic == "index_corrupt"
    assert loaded.index == CoordinationIndex(schema_version=2, families=[])
    result = register_or_reconcile_local_instance(path, local)
    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_corrupt"
    assert path.read_bytes() == before
    assert path.stat().st_ino == before_inode


def test_ancestor_climb_heals_subdirectory_locator_to_instance_root(
    tmp_path: Path,
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    subdirectory = root / "sub" / "deep"
    subdirectory.mkdir(parents=True)
    path.parent.mkdir(parents=True)
    path.write_text(
        yaml.safe_dump(_valid_raw(str(subdirectory.resolve())), sort_keys=False),
        encoding="utf-8",
    )

    result = register_or_reconcile_local_instance(path, local)

    assert result.outcome == "locator_healed"
    assert result.diagnostic is None
    family = _raw_index(path)["families"][0]
    assert family["family_id"] == FAMILY_A
    assert "master_instance_id" not in family
    assert family["instances"] == [
        {
            "instance_id": ROOT_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": None,
            "locator": str(root.resolve()),
        }
    ]


def test_replace_failure_on_heal_branch_preserves_original_and_leaves_no_temp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _root(old_root))
    before = path.read_bytes()

    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    _inject_failing_replace(monkeypatch, path)
    result = register_or_reconcile_local_instance(path, _local(new_root))

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert path.read_bytes() == before
    assert sorted(p.name for p in path.parent.iterdir()) == [path.name]


def test_replace_failure_on_name_change_branch_preserves_original_and_leaves_no_temp(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    register_or_reconcile_local_instance(path, _root(root))
    before = path.read_bytes()

    renamed = _root(root, family_name="Renamed")
    _inject_failing_replace(monkeypatch, path)
    result = register_or_reconcile_local_instance(path, renamed)

    assert result.outcome == "coordination_unavailable"
    assert result.diagnostic == "index_write_failed"
    assert path.read_bytes() == before
    assert sorted(p.name for p in path.parent.iterdir()) == [path.name]


def test_heal_also_updates_family_name_snapshot(tmp_path: Path) -> None:
    path = _index_path(tmp_path)
    old_root = tmp_path / "old"
    register_or_reconcile_local_instance(path, _root(old_root))

    new_root = tmp_path / "new"
    shutil.move(str(old_root), str(new_root))
    renamed = _root(new_root, family_name="Renamed")
    result = register_or_reconcile_local_instance(path, renamed)

    assert result.outcome == "locator_healed"
    assert result.diagnostic is None
    family = _raw_index(path)["families"][0]
    assert family["family_id"] == FAMILY_A
    assert family["family_name"] == "Renamed"
    assert "master_instance_id" not in family
    assert family["instances"] == [
        {
            "instance_id": ROOT_A,
            "created_at": CREATED_AT,
            "derived_from_instance_id": None,
            "locator": str(new_root.resolve()),
        }
    ]


def test_exclusive_temp_skips_preplanted_colliding_regular_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    colliding = uuid.UUID(int=111111)
    fresh = uuid.UUID(int=222222)
    sequence = iter([colliding, fresh])
    monkeypatch.setattr(
        coordination_module.uuid, "uuid4", lambda: next(sequence)
    )
    path.parent.mkdir(parents=True)
    candidate_name = f".coordination-index.{os.getpid()}-0-{colliding.hex}.tmp"
    candidate = path.parent / candidate_name
    candidate.write_bytes(b"pre-planted regular sentinel")

    result = register_or_reconcile_local_instance(path, local)

    assert result.outcome == "registered"
    assert result.diagnostic is None
    assert candidate.read_bytes() == b"pre-planted regular sentinel"
    assert _load_locator(path) == str(root.resolve())
    assert sorted(p.name for p in path.parent.iterdir()) == sorted(
        [path.name, candidate_name]
    )


def test_exclusive_temp_skips_preplanted_symlinked_candidate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _index_path(tmp_path)
    root = tmp_path / "project"
    local = _root(root)
    colliding = uuid.UUID(int=333333)
    fresh = uuid.UUID(int=444444)
    sequence = iter([colliding, fresh])
    monkeypatch.setattr(
        coordination_module.uuid, "uuid4", lambda: next(sequence)
    )
    path.parent.mkdir(parents=True)
    victim = tmp_path / "victim.txt"
    victim.write_bytes(b"symlink victim sentinel")
    candidate_name = f".coordination-index.{os.getpid()}-0-{colliding.hex}.tmp"
    candidate = path.parent / candidate_name
    candidate.symlink_to(victim)

    result = register_or_reconcile_local_instance(path, local)

    assert result.outcome == "registered"
    assert result.diagnostic is None
    assert victim.read_bytes() == b"symlink victim sentinel"
    assert candidate.is_symlink()
    assert candidate.readlink() == victim
    assert _load_locator(path) == str(root.resolve())
    assert sorted(p.name for p in path.parent.iterdir()) == sorted(
        [path.name, candidate_name]
    )


def _lookup_index() -> CoordinationIndex:
    return CoordinationIndex(
        schema_version=2,
        families=[
            CoordinationFamily(
                family_id=FAMILY_A,
                family_name="Example",
                instances=[
                    CoordinationInstance(
                        instance_id=ROOT_A,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator="/tmp/example-root",
                    ),
                    CoordinationInstance(
                        instance_id=DERIVED_A,
                        created_at=CREATED_AT_2,
                        derived_from_instance_id=ROOT_A,
                        locator="/tmp/example-wt",
                    ),
                ],
            ),
            CoordinationFamily(
                family_id=FAMILY_B,
                family_name="Example",
                instances=[
                    CoordinationInstance(
                        instance_id=ROOT_B,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator="/tmp/example-other",
                    )
                ],
            ),
            CoordinationFamily(
                family_id="fam_" + "c" * 32,
                family_name="example",
                instances=[
                    CoordinationInstance(
                        instance_id=OTHER_INSTANCE,
                        created_at=CREATED_AT,
                        derived_from_instance_id=None,
                        locator="/tmp/example-lower",
                    )
                ],
            ),
        ],
    )


def test_families_by_display_name_is_exact_after_stripping() -> None:
    index = _lookup_index()

    matches = families_by_display_name(index, "  Example\n")

    assert [family.family_id for family in matches] == [FAMILY_A, FAMILY_B]
    # Case differs -> no match for the capitalized families.
    assert [
        family.family_id for family in families_by_display_name(index, "example")
    ] == ["fam_" + "c" * 32]
    assert families_by_display_name(index, "missing") == ()
    assert families_by_display_name(index, "   ") == ()


def test_find_family_and_instance_by_instance_id_returns_owning_pair() -> None:
    index = _lookup_index()

    found = find_family_and_instance_by_instance_id(index, DERIVED_A)
    assert found is not None
    family, entry = found
    assert family.family_id == FAMILY_A
    assert entry.instance_id == DERIVED_A
    assert entry.locator == "/tmp/example-wt"

    assert find_family_and_instance_by_instance_id(index, "inst_" + "0" * 32) is None


def test_newest_instance_id_picks_latest_created_at() -> None:
    family = CoordinationFamily(
        family_id=FAMILY_A,
        family_name="Example",
        instances=[
            CoordinationInstance(
                instance_id=ROOT_A,
                created_at=CREATED_AT,
                derived_from_instance_id=None,
                locator="/tmp/oldest",
            ),
            CoordinationInstance(
                instance_id=DERIVED_A2,
                created_at="2026-01-03T12:00:00Z",
                derived_from_instance_id=DERIVED_A,
                locator="/tmp/newest",
            ),
            CoordinationInstance(
                instance_id=DERIVED_A,
                created_at=CREATED_AT_2,
                derived_from_instance_id=ROOT_A,
                locator="/tmp/middle",
            ),
        ],
    )

    assert newest_instance_id(family) == DERIVED_A2


def test_newest_instance_id_tie_breaks_by_greatest_instance_id() -> None:
    family = CoordinationFamily(
        family_id=FAMILY_A,
        family_name="Example",
        instances=[
            CoordinationInstance(
                instance_id=ROOT_A,
                created_at=CREATED_AT_2,
                derived_from_instance_id=None,
                locator="/tmp/tied-smaller",
            ),
            CoordinationInstance(
                instance_id=DERIVED_A2,
                created_at=CREATED_AT,
                derived_from_instance_id=ROOT_A,
                locator="/tmp/earlier-but-larger-id",
            ),
            CoordinationInstance(
                instance_id=DERIVED_A,
                created_at=CREATED_AT_2,
                derived_from_instance_id=ROOT_A,
                locator="/tmp/tied-larger",
            ),
        ],
    )

    # DERIVED_A and ROOT_A tie on created_at; the greatest instance_id
    # wins. DERIVED_A2 has a greater instance_id but an earlier created_at.
    assert newest_instance_id(family) == DERIVED_A


@pytest.mark.parametrize(
    ("outcome", "diagnostic", "expected_state"),
    [
        ("registered", None, "registered"),
        ("already_registered", None, "registered"),
        ("locator_healed", None, "registered"),
        ("locator_healed", "edge_updated", "registered"),
        ("edge_healed", "edge_updated", "registered"),
        ("coordination_unavailable", "index_corrupt", "unavailable"),
        ("coordination_unavailable", "unsupported_schema_version", "unavailable"),
        ("coordination_unavailable", "index_write_failed", "pending"),
        ("conflict", "identity_family_mismatch", "pending"),
        ("duplicate_copy", None, "pending"),
    ],
)
def test_coordination_outcome_mapping_table_preserves_diagnostic(
    outcome, diagnostic, expected_state
) -> None:
    registration = CoordinationRegistrationResult(
        outcome=outcome, diagnostic=diagnostic
    )

    state, mapped_diagnostic = coordination_outcome(registration)

    assert state == expected_state
    assert mapped_diagnostic == diagnostic
