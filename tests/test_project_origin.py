from pathlib import Path

import pytest

from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"
CREATED_AT = "2026-01-01T12:00:00Z"


def _write_project(
    root: Path,
    *,
    family_id: str = FAMILY_ID,
    instance_id: str = INSTANCE_ID,
    created_at: str = CREATED_AT,
    derived: str = "null",
) -> Path:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {family_id}
  family_name: Example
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


def test_resolves_root_deep_subfolder_and_file_path(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_project(root)
    deep = root / "src" / "harpia" / "engine"
    deep.mkdir(parents=True)
    source_file = deep / "module.py"
    source_file.write_text("", encoding="utf-8")

    from_root = resolve_local_instance(root)
    from_deep = resolve_local_instance(deep)
    from_file = resolve_local_instance(source_file)

    for resolved in (from_root, from_deep, from_file):
        assert resolved.directory == root.resolve()
        assert resolved.metadata.project.name == "Example"
        assert resolved.family_id == FAMILY_ID
        assert resolved.instance_id == INSTANCE_ID
        assert resolved.created_at == CREATED_AT
        assert resolved.derived_from_instance_id is None
        assert not hasattr(resolved, "instance_role")
        assert resolved.identity.family_id == FAMILY_ID
        assert resolved.identity.instance_id == INSTANCE_ID
        assert resolved.identity.created_at == CREATED_AT
        assert not hasattr(resolved.identity, "instance_role")
        assert resolved.identity.derived_from_instance_id is None


def test_resolves_nearest_valid_ancestor_without_registry(tmp_path: Path) -> None:
    parent = tmp_path / "project"
    _write_project(parent, instance_id="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    child = parent / "nested"
    _write_project(
        child,
        instance_id="inst_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        derived="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    )

    nested_src = child / "src"
    nested_src.mkdir()
    resolved = resolve_local_instance(nested_src)

    assert resolved.directory == child.resolve()
    assert resolved.identity.instance_id == "inst_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    assert resolved.identity.created_at == CREATED_AT
    assert (
        resolved.identity.derived_from_instance_id
        == "inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    )


def test_missing_path_is_not_found(tmp_path: Path) -> None:
    with pytest.raises(LocalInstanceNotFoundError):
        resolve_local_instance(tmp_path / "does-not-exist")


def test_without_ancestor_metadata_is_not_found(tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()

    with pytest.raises(LocalInstanceNotFoundError):
        resolve_local_instance(plain)


def test_invalid_nearest_metadata_shadows_valid_ancestor(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").write_text(
        "schema_version: 2\nidentity: [broken\n", encoding="utf-8"
    )

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(nested)


def test_undecodable_nearest_metadata_is_invalid(tmp_path: Path) -> None:
    root = tmp_path / "project"
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_bytes(b"\xff\xfe not utf-8")

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(root)


def test_directory_marker_shadows_valid_ancestor(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    (nested / ".harpia" / "project.yml").mkdir(parents=True)

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(nested)


def test_dangling_symlink_marker_shadows_valid_ancestor(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").symlink_to(nested / "missing-target.yml")

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(nested)


def test_symlink_to_directory_marker_shadows_valid_ancestor(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    directory_target = tmp_path / "directory-target"
    directory_target.mkdir()
    (nested / ".harpia" / "project.yml").symlink_to(
        directory_target, target_is_directory=True
    )

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(nested)


def test_harpia_as_regular_file_shadows_valid_ancestor(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    nested.mkdir()
    (nested / ".harpia").write_text("not a directory", encoding="utf-8")

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(nested)


def test_unreadable_regular_marker_shadows_valid_ancestor(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    marker = _write_project(nested)
    marker.chmod(0o000)
    try:
        with pytest.raises(LocalInstanceInvalidError):
            resolve_local_instance(nested)
    finally:
        marker.chmod(0o600)


def test_unreadable_harpia_directory_shadows_valid_ancestor(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _write_project(root)
    nested = root / "nested"
    _write_project(nested)
    harpia_dir = nested / ".harpia"
    harpia_dir.chmod(0o000)
    try:
        with pytest.raises(LocalInstanceInvalidError):
            resolve_local_instance(nested)
    finally:
        harpia_dir.chmod(0o755)


def test_symlink_to_regular_marker_is_followed(tmp_path: Path) -> None:
    # Chosen policy: a symlink to a regular file is followed (stat semantics),
    # so the nested instance resolves through the link instead of failing
    # or climbing to the valid ancestor above it.
    root = tmp_path / "project"
    _write_project(root, instance_id="inst_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    external = tmp_path / "external"
    external_marker = _write_project(
        external, instance_id="inst_cccccccccccccccccccccccccccccccc"
    )
    nested = root / "nested"
    (nested / ".harpia").mkdir(parents=True)
    (nested / ".harpia" / "project.yml").symlink_to(external_marker)

    resolved = resolve_local_instance(nested)

    assert resolved.directory == nested.resolve()
    assert resolved.identity.instance_id == "inst_cccccccccccccccccccccccccccccccc"


def test_no_follow_resolution_rejects_symlinked_metadata_parent(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    external = tmp_path / "external"
    _write_project(external)
    (root / ".harpia").symlink_to(external / ".harpia", target_is_directory=True)

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(root, no_follow_metadata=True)


def test_schema_version_1_metadata_is_invalid(tmp_path: Path) -> None:
    root = tmp_path / "project"
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_text(
        "schema_version: 1\n"
        "project:\n  name: Example\n"
        "stack: {id: null, catalog_version: null}\n"
        "harnesses: []\n"
        "libraries: {agents_version: null, skills_version: null}\n",
        encoding="utf-8",
    )

    with pytest.raises(LocalInstanceInvalidError):
        resolve_local_instance(root)
