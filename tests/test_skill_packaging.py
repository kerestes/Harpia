"""Packaging coverage for the complete canonical skill library."""

from __future__ import annotations

import shutil
import subprocess
import zipfile
from pathlib import Path

import yaml

from harpia.config.resources import resource_root
from harpia.skills.loader import load_skill_registry, load_skills

ROOT = Path(__file__).resolve().parents[1]


def _expected_package_files() -> set[str]:
    """Dynamically compute every file the wheel must ship for the skills.

    The expected set is derived from the registered sources plus any
    regular files under each package's references/ directory, so a future
    references file breaks this test until packaging covers it.
    """

    registry = yaml.safe_load(
        (ROOT / "libraries/skills/registry.yml").read_text(encoding="utf-8")
    )
    expected: set[str] = {"README.md", "registry.yml"}
    skills_root = ROOT / "libraries/skills"
    for entry in registry["skills"]:
        expected.add(entry["source"])
        package_root = skills_root / Path(entry["source"]).parent
        references_dir = package_root / "references"
        if references_dir.is_dir():
            for path in sorted(references_dir.rglob("*")):
                if path.is_file() and not path.is_symlink():
                    relative = path.relative_to(skills_root).as_posix()
                    expected.add(relative)
    return expected


def test_wheel_contains_and_loads_every_registered_skill(
    tmp_path: Path, monkeypatch
) -> None:
    build_root = tmp_path / "source-copy"
    shutil.copytree(
        ROOT,
        build_root,
        ignore=shutil.ignore_patterns(
            ".git",
            ".opencode",
            ".venv",
            "__pycache__",
            ".pytest_cache",
            ".mypy_cache",
            ".ruff_cache",
            "build",
            "dist",
            "*.egg-info",
            ".coverage",
        ),
    )
    wheel_dir = tmp_path / "wheel"
    wheel_dir.mkdir()
    subprocess.run(
        ["uv", "build", "--wheel", "--out-dir", str(wheel_dir)],
        cwd=build_root,
        check=True,
        capture_output=True,
        text=True,
    )

    expected_files = _expected_package_files()

    wheels = sorted(wheel_dir.glob("*.whl"))
    assert len(wheels) == 1
    with zipfile.ZipFile(wheels[0]) as archive:
        names = set(archive.namelist())
        assert any(
            name.endswith("templates/project/.harpia/context/objectives.md")
            for name in names
        )
        registry_paths = [
            name
            for name in names
            if name.endswith(".data/data/share/harpia/libraries/skills/registry.yml")
        ]
        assert len(registry_paths) == 1
        registry_path = registry_paths[0]
        skill_root_name = registry_path.removesuffix("registry.yml")
        registry = yaml.safe_load(archive.read(registry_path))

        assert registry["schema_version"] == 2
        assert type(registry["schema_version"]) is int
        assert len(registry["skills"]) == 86

        wheel_skill_files = {
            name.removeprefix(skill_root_name)
            for name in names
            if name.startswith(skill_root_name)
        }
        assert wheel_skill_files == expected_files
        assert {
            "kotlin/SKILL.md",
            "ktor/SKILL.md",
            "typescript/SKILL.md",
            "angular/SKILL.md",
            "angular-ssr/SKILL.md",
            "go/SKILL.md",
            "fastapi/SKILL.md",
            "vue/SKILL.md",
            "vue-ssr/SKILL.md",
            "rust/SKILL.md",
            "axum/SKILL.md",
        } <= wheel_skill_files

        archive.extractall(tmp_path / "extracted")

    data_prefix = registry_path.split(".data/", 1)[0]
    installed_root = (
        tmp_path
        / "extracted"
        / f"{data_prefix}.data"
        / "data"
        / "share"
        / "harpia"
    )
    monkeypatch.setenv("HARPIA_DATA_DIR", str(installed_root))

    assert resource_root() == installed_root
    installed_registry = load_skill_registry()
    selected = load_skills([entry.id for entry in installed_registry.skills])

    assert len(selected) == len(installed_registry.skills)
    assert {skill.metadata.name for skill in selected} == {
        entry.id for entry in installed_registry.skills
    }
    # The installed root loads the same package files as the repository root.
    for skill in selected:
        package_relatives = {
            item.relative_path for item in skill.package_files
        }
        assert "SKILL.md" in package_relatives
        for relative in package_relatives:
            on_disk = skill.package_root / relative
            assert on_disk.is_file()
