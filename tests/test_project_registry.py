from pathlib import Path

import pytest

from harpia.config.project_registry import ProjectRegistryError, load_registry


def test_invalid_registry_encoding_is_a_project_registry_error(tmp_path: Path) -> None:
    path = tmp_path / "projects.yml"
    path.write_bytes(b"projects: \xff\n")

    with pytest.raises(ProjectRegistryError, match="Invalid Harpia project registry"):
        load_registry(path)


def test_registry_replace_failure_cleans_temporary_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.config.project_config import ProjectPolicy
    from harpia.config.project_registry import RegisteredProject, register_project

    path = tmp_path / "runtime" / "projects.yml"
    path.parent.mkdir()
    path.write_text("schema_version: 1\nprojects: []\n", encoding="utf-8")
    project = RegisteredProject(
        name="demo",
        address="/project",
        harness="OpenCode",
        policy=ProjectPolicy.free_with_git_restrictions(),
    )
    original_replace = Path.replace

    def fail_replace(self: Path, target: Path) -> Path:
        if self.name == ".projects.yml.tmp":
            raise OSError("injected replace failure")
        return original_replace(self, target)

    monkeypatch.setattr(Path, "replace", fail_replace)

    with pytest.raises(ProjectRegistryError, match="Cannot update"):
        register_project(path, project)

    assert not path.with_name(".projects.yml.tmp").exists()
