from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "uninstall.sh"


def run_script(
    *args: str,
    home: Path,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
):
    process_env = os.environ.copy()
    process_env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"))
    if env:
        process_env.update(env)
    return subprocess.run(
        [str(SCRIPT), *args],
        cwd=cwd or ROOT,
        env=process_env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_uninstall_dry_run_is_non_destructive(tmp_path: Path) -> None:
    home = tmp_path / "home"
    config_home = home / ".config"
    root = config_home / "harpia"
    root.mkdir(parents=True)
    (root / "config.yml").write_text("config", encoding="utf-8")
    before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))

    result = run_script("--dry-run", home=home, cwd=tmp_path)

    assert result.returncode == 0
    assert "disposable uninstall dry-run" in result.stdout.lower()
    assert "No files were removed" in result.stdout
    assert before == sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))


def test_uninstall_requires_mode(tmp_path: Path) -> None:
    result = run_script(home=tmp_path / "home")
    assert result.returncode != 0
    assert "--dry-run" in result.stderr and "--apply" in result.stderr


def test_uninstall_apply_removes_canonical_root_after_confirmation(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    config_home = home / ".config"
    root = config_home / "harpia"
    (root / "bin").mkdir(parents=True)
    (root / "bin" / "harpia").write_text("owned", encoding="utf-8")
    opencode = home / ".config" / "opencode" / "opencode.json"
    opencode.parent.mkdir(parents=True)
    opencode.write_text(
        '{"theme":"dark","mcp":{"servers":{"harpia":'
        '{"type":"local","command":["' + str(root / "bin" / "harpia-mcp")
        + '"]},"other":{"command":["keep"]}}}}',
        encoding="utf-8",
    )

    process_env = os.environ.copy()
    process_env.update(HOME=str(home), XDG_CONFIG_HOME=str(config_home))
    result = subprocess.run(
        [str(SCRIPT), "--apply"],
        cwd=tmp_path,
        env=process_env,
        input="y\n",
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    assert not root.exists()
    document = json.loads(opencode.read_text(encoding="utf-8"))
    assert document == {
        "theme": "dark",
        "mcp": {"servers": {"other": {"command": ["keep"]}}},
    }
