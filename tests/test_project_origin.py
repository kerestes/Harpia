from pathlib import Path

import pytest
import yaml

from harpia.config.project_config import ProjectPolicy
from harpia.config.project_origin import ProjectOriginError, resolve_project_origin


def _project(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "project"
    (root / ".harpia").mkdir(parents=True)
    (root / ".harpia" / "project.yml").write_text(
        f"""schema_version: 1
project:
  name: Example
  invocation_address: {root}
stack: {{id: null, catalog_version: null}}
harnesses: [Codex]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )
    registry = tmp_path / "runtime" / "projects.yml"
    registry.parent.mkdir()
    policy = ProjectPolicy.free_with_git_restrictions().model_dump()
    registry.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "projects": [
                    {
                        "name": "Example",
                        "address": str(root),
                        "harness": "Codex",
                        "policy": policy,
                        "agents": [],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return root, registry


def test_resolves_registered_project_and_rejects_unregistered(tmp_path: Path) -> None:
    root, registry = _project(tmp_path)
    origin = resolve_project_origin(root, registry=registry)
    assert origin.directory == root.resolve()
    registry.unlink()
    with pytest.raises(ProjectOriginError):
        resolve_project_origin(root, registry=registry)
