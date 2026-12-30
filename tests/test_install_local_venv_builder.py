from __future__ import annotations

import os
import subprocess
import sys
import venv
from pathlib import Path
from types import SimpleNamespace

import pytest

from harpia.install.installer import LocalVenvBuilder, RealInstallError


def test_copied_environment_with_missing_base_builds_candidate(tmp_path: Path) -> None:
    managed = tmp_path / "managed"
    venv.EnvBuilder(with_pip=True, symlinks=False).create(managed)
    config = managed / "pyvenv.cfg"
    lines = config.read_text().splitlines()
    lines = [
        f"home = {tmp_path / 'missing'}" if line.startswith("home =") else line
        for line in lines
    ]
    config.write_text("\n".join(lines) + "\n")
    python = managed / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    candidate = tmp_path / "candidate"
    source = Path(__file__).resolve().parents[1] / "src"
    script = (
        "import sys; from pathlib import Path; "
        "assert not Path(sys._base_executable).exists(); "
        "from harpia.install.installer import LocalVenvBuilder; "
        f"LocalVenvBuilder().create(Path({str(candidate)!r}))"
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(source)
    subprocess.run([str(python), "-c", script], env=env, check=True)
    child = candidate / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    result = subprocess.run(
        [str(child), "-I", "-c", "import sys, pip; print(*sys.version_info[:2])"],
        check=True, capture_output=True, text=True,
    )
    assert result.stdout.strip() == f"{sys.version_info.major} {sys.version_info.minor}"


def test_missing_associated_interpreters_do_not_search_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    (managed / "pyvenv.cfg").write_text("executable = relative-python\n")
    monkeypatch.setattr(sys, "prefix", str(managed))
    monkeypatch.setattr(sys, "_base_executable", str(tmp_path / "missing"))
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(RealInstallError, match="associated base Python"):
        LocalVenvBuilder().create(tmp_path / "candidate")
    assert not (tmp_path / "candidate").exists()


def test_incompatible_associated_python_is_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    managed = tmp_path / "managed"
    managed.mkdir()
    candidate = tmp_path / "python"
    candidate.write_text("fixture")
    (managed / "pyvenv.cfg").write_text(f"executable = {candidate}\n")
    monkeypatch.setattr(sys, "prefix", str(managed))
    monkeypatch.setattr(sys, "_base_executable", str(tmp_path / "missing"))
    monkeypatch.setenv("PYTHONPATH", "untrusted")
    monkeypatch.setenv("PYTHONHOME", "untrusted")

    def probe(args, **kwargs):
        assert args[0] == str(candidate)
        assert "PYTHONPATH" not in kwargs["env"]
        assert "PYTHONHOME" not in kwargs["env"]
        assert kwargs["env"]["PYTHONNOUSERSITE"] == "1"
        return SimpleNamespace(returncode=0, stdout="0.0\n")

    monkeypatch.setattr(subprocess, "run", probe)
    with pytest.raises(RealInstallError, match="associated base Python"):
        LocalVenvBuilder().create(tmp_path / "candidate")
