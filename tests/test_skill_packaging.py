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

        assert registry["schema_version"] == 1
        assert len(registry["skills"]) == 73
        assert "README.md" in {
            name.removeprefix(skill_root_name) for name in names
            if name.startswith(skill_root_name)
        }
        for entry in registry["skills"]:
            assert skill_root_name + entry["source"] in names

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
