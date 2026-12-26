"""Exercise a real wheel in a disposable environment, not the live installation."""

import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

import yaml


def test_wheel_source_and_installed_agent_discovery(tmp_path: Path) -> None:
    checkout = Path(__file__).resolve().parents[1]
    source = tmp_path / "source"
    source.mkdir()
    for name in ("src", "libraries", "catalog", "templates"):
        shutil.copytree(
            checkout / name, source / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"),
        )
    for name in ("pyproject.toml", "README.md"):
        shutil.copy2(checkout / name, source / name)
    env = os.environ.copy()
    for name in tuple(env):
        if name.startswith(("UV_", "PIP_")):
            env.pop(name)
    for name in (
        "PYTHONPATH", "PYTHONHOME", "HARPIA_DATA_DIR", "VIRTUAL_ENV", "NETRC",
    ):
        env.pop(name, None)
    env.update({
        "HOME": str(tmp_path / "home"),
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "XDG_CACHE_HOME": str(tmp_path / "cache"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "UV_CACHE_DIR": str(tmp_path / "uv-cache"),
        "PYTHONNOUSERSITE": "1",
    })
    uv = shutil.which("uv")
    assert uv is not None
    wheel_dir = tmp_path / "wheel"
    subprocess.run(
        [uv, "build", "--wheel", "--out-dir", str(wheel_dir), str(source)],
        cwd=tmp_path, env=env, check=True, capture_output=True, text=True, timeout=180,
    )
    wheel, = wheel_dir.glob("*.whl")
    venv = tmp_path / "venv"
    subprocess.run(
        [uv, "venv", "--python", sys.executable, str(venv)],
        cwd=tmp_path, env=env, check=True, capture_output=True, text=True, timeout=60,
    )
    python = venv / "bin/python"
    subprocess.run(
        [uv, "pip", "install", "--python", str(python), "--no-deps", str(wheel)],
        cwd=tmp_path, env=env, check=True, capture_output=True, text=True, timeout=60,
    )
    project = tmp_path / "project"
    marker = project / ".harpia/project.yml"
    marker.parent.mkdir(parents=True)
    marker.write_text(yaml.safe_dump({
        "schema_version": 2,
        "identity": {
            "family_id": "fam_" + "a" * 32,
            "family_name": "example",
            "instance_id": "inst_" + "b" * 32,
            "created_at": "2026-01-01T00:00:00Z",
            "derived_from_instance_id": None,
        },
        "project": {"name": "example"},
        "stack": {},
        "harnesses": ["OpenCode"],
        "libraries": {},
    }))
    config = tmp_path / "config/harpia/config.yml"
    config.parent.mkdir(parents=True)
    config.write_text(yaml.safe_dump({
        "schema_version": 1,
        "decider": {
            "provider": "none", "endpoint_url": None, "model": None,
            "compute_target": "unknown", "connect_timeout_seconds": 5,
            "request_timeout_seconds": 30,
        },
        "harness": {
            "detected": ["OpenCode"], "compatible": ["OpenCode"],
            "registered": ["OpenCode"], "model_preferences": [],
        },
    }))
    # Dependencies are borrowed from the invoking test environment, without
    # processing its editable-install .pth files; Harpia itself comes first
    # from the installed wheel's isolated venv.
    code = """
import json, sys
from pathlib import Path
sys.path.append(sys.argv[1])
import harpia
from harpia.config.resources import resource_root
from harpia.engine.requests import ListAgentsRequest, MaterializeAgentRequest
from harpia.engine.use_cases.list_agents import list_agents
from harpia.engine.use_cases.materialize_agent import materialize_agent
plain = list_agents(ListAgentsRequest())
materialize_agent(MaterializeAgentRequest(Path(sys.argv[2]), "reviewer"))
local = list_agents(ListAgentsRequest(Path(sys.argv[2])))
print(json.dumps({
    "package": str(Path(harpia.__file__).parent),
    "resources": str(resource_root()),
    "plain": [item.id for item in plain.agents],
    "local": [item.id for item in local.agents],
    "materialized": [item.id for item in local.agents if item.materialized],
    "root": str(local.resolved_root),
    "instance": local.instance_id,
}))
"""
    result = subprocess.run(
        [str(python), "-c", code, sysconfig.get_path("purelib"), str(project)],
        cwd=tmp_path, env=env, check=True, capture_output=True, text=True, timeout=60,
    )
    data = json.loads(result.stdout)
    installed = Path(data["package"])
    assert installed.is_relative_to(venv)
    assert Path(data["resources"]).is_relative_to(venv)
    for relative in (
        "agents/materialization.py",
        "agents/reviewer_models.py",
        "engine/use_cases/list_agents.py",
        "adapters/cli/commands/project_lifecycle/interactions.py",
    ):
        assert (installed / relative).read_bytes() == (
            source / "src/harpia" / relative
        ).read_bytes()
    assert (
        Path(data["resources"]) / "libraries/agents/registry.yml"
    ).read_bytes() == (source / "libraries/agents/registry.yml").read_bytes()
    assert data["plain"] == data["local"]
    assert "reviewer" in data["plain"] and "reviewer-2" in data["plain"]
    assert data["materialized"] == ["reviewer"]
    assert data["root"] == str(project)
    assert data["instance"] == "inst_" + "b" * 32
