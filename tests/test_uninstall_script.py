from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "uninstall.sh"


def run_script(*args: str, cwd: Path | None = None, env: dict[str, str] | None = None):
    process_env = os.environ.copy()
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
    config_home = tmp_path / "config"
    root = config_home / "harpia"
    root.mkdir(parents=True)
    (root / "config.yml").write_text("config", encoding="utf-8")
    before = sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))

    result = run_script(
        "--dry-run", cwd=tmp_path, env={"XDG_CONFIG_HOME": str(config_home)}
    )

    assert result.returncode == 0
    assert "disposable uninstall dry-run" in result.stdout.lower()
    assert "No files were removed" in result.stdout
    assert before == sorted(path.relative_to(tmp_path) for path in tmp_path.rglob("*"))


def test_uninstall_requires_mode() -> None:
    result = run_script()
    assert result.returncode != 0
    assert "--dry-run" in result.stderr and "--apply" in result.stderr


def test_uninstall_apply_removes_canonical_root_after_confirmation(
    tmp_path: Path,
) -> None:
    config_home = tmp_path / "config"
    root = config_home / "harpia"
    (root / "bin").mkdir(parents=True)
    (root / "bin" / "harpia").write_text("owned", encoding="utf-8")

    result = subprocess.run(
        [str(SCRIPT), "--apply"],
        cwd=tmp_path,
        env={**os.environ, "XDG_CONFIG_HOME": str(config_home)},
        input="y\n",
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    assert not root.exists()
