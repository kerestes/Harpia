from __future__ import annotations

import importlib
import json
import sysconfig
from pathlib import Path
from types import SimpleNamespace

import pytest

from harpia.config.global_config import load_global_config, save_global_config
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    load_project_config,
)
from harpia.engine.requests import SetSystemOneRequest
from harpia.engine.use_cases.initialize_project import (
    InitializeProjectRequest,
    InitInteraction,
    initialize_project,
)
from harpia.engine.use_cases.set_system_one import set_system_one
from harpia.install.harness_detection import HarnessDetection
from harpia.install.installer import Installer, InstallRequest


class _Runner:
    def run(self, args, *, cwd=None, env=None):
        del cwd, env
        command = tuple(args)
        if "pip" in command and "wheel" in command:
            wheel_dir = Path(command[command.index("--wheel-dir") + 1])
            wheel_dir.mkdir(parents=True, exist_ok=True)
            (wheel_dir / "harpia-fixture-py3-none-any.whl").write_bytes(b"wheel")
        if "harpia.install.continuation" in command:
            state = json.loads(command[command.index("--state") + 1])
            root = Path(state["managed_root"])
            from harpia.install.continuation_state import ContinuationState
            from harpia.install.finalization import finalize_local_installation

            continuation = ContinuationState.from_mapping(state)
            (root / ".venv" / "bin").mkdir(parents=True, exist_ok=True)
            (root / ".venv" / "bin" / "python").write_text(
                "fixture interpreter", encoding="utf-8"
            )
            finalize_local_installation(
                continuation, staging="--staging" in command
            )
            if "--staging" not in command:
                document = load_global_config(root / "config.yml").model_dump(
                    mode="json"
                )
                document["harness"]["registered"] = ["OpenCode"]
                save_global_config(document, root / "config.yml")
            return SimpleNamespace(
                returncode=0,
                stdout=json.dumps(
                    {
                        "status": "completed",
                        "warnings": [],
                        "registrations": (
                            []
                            if "--staging" in command
                            else [
                                {
                                    "harness": "OpenCode",
                                    "scope": "user",
                                    "name": "harpia",
                                    "status": "completed",
                                    "definition": {
                                        "type": "local",
                                        "command": [str(root / "bin" / "harpia-mcp")],
                                        "protocol": "2026-07-28",
                                    },
                                    "target": str(
                                        Path.home()
                                        / ".config"
                                        / "opencode"
                                        / "opencode.json"
                                    ),
                                    "message": "",
                                    "owned": True,
                                }
                            ]
                        ),
                    }
                ),
                stderr="",
            )
        if "-c" in command and "find_spec('harpia')" in command[-1]:
            purelib = Path(sysconfig.get_paths()["purelib"]).resolve()
            return SimpleNamespace(
                returncode=0,
                stdout=json.dumps(
                    {
                        "origin": str(purelib / "harpia" / "__init__.py"),
                        "purelib": str(purelib),
                    }
                ),
                stderr="",
            )
        return SimpleNamespace(returncode=0, stdout="", stderr="")


class _Venv:
    def create(self, path: Path) -> None:
        (path / "bin").mkdir(parents=True)
        (path / "bin" / "python").write_text("fixture interpreter", encoding="utf-8")


class _Prompt:
    def confirm(self, message: str) -> bool:
        del message
        return True

    def choose(self, message: str, options: tuple[str, ...]) -> str:
        del message
        return options[0]

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        return ""


class _UnusedProviderBoundary:
    def detect(self) -> bool:
        raise AssertionError("provider detection must not run")


class _UnusedGpuBoundary:
    def detect(self):
        raise AssertionError("GPU detection must not run")


class _UnusedGateway:
    def __getattr__(self, name: str):
        raise AssertionError(f"provider gateway must not run: {name}")


class _DeferredInitInteraction(InitInteraction):
    def __init__(self) -> None:
        self.messages: list[str] = []

    def ask_repository_name(self) -> str:
        return "regression-project"

    def choose_filesystem_outside_read_policy(self) -> Permission:
        return "approve"

    def choose_filesystem_outside_write_policy(self) -> Permission:
        return "approve"

    def choose_git_policy(self) -> GitPolicy:
        return GitPolicy()

    def choose_docker_policy(self) -> DockerPolicy:
        return DockerPolicy()

    def choose_network_policy(self) -> Permission:
        return "allow"

    def choose_secrets_policy(self) -> Permission:
        return "allow"

    def confirm_policy(self, policy) -> bool:
        del policy
        return True

    def confirm_derived_instance(
        self, family_name: str, parent_locator: str | None, known_instances: int
    ) -> bool:
        del family_name, parent_locator, known_instances
        return False

    def inform(self, message: str) -> None:
        self.messages.append(message)

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool:
        del degradations
        return True

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        del kind, paths
        return True

    def choose_harness(self, harnesses: tuple[str, ...]) -> str:
        return harnesses[0]

    def confirm_system_one(self, message: str) -> bool:
        del message
        return False

    def system_one_interaction(self):
        return None

    def choose_agents(
        self, harness: str, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        del configured_models
        return [AgentModelDeclaration(agent=harness, model="project:model")]


@pytest.mark.parametrize("provider", ["undecided"])
def test_install_to_init_to_systemone_none_is_hermetic(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    provider: str,
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(
        "harpia.install.installer.require_compatible_harnesses",
        lambda runner: HarnessDetection(
            available=("OpenCode",),
            compatible=("OpenCode",),
            diagnostics=(),
        ),
    )
    index_path = tmp_path / "coordination-index.yml"
    initialize_module = importlib.import_module(
        "harpia.engine.use_cases.initialize_project"
    )
    monkeypatch.setattr(
        initialize_module, "coordination_index_path", lambda: index_path
    )

    managed_root = tmp_path / "managed"
    repository = Path(__file__).resolve().parents[1]
    installer = Installer(
        runner=_Runner(),
        venv_builder=_Venv(),
        prompt=_Prompt(),
        ollaya_detector=_UnusedProviderBoundary(),
        gpu_detector=_UnusedGpuBoundary(),
        gateway=_UnusedGateway(),
        system_name="Linux",
    )
    result = installer.install(
        InstallRequest(
            repository_root=repository,
            managed_root=managed_root,
            authorize_config=True,
        )
    )

    config_path = result.config_path
    installed = load_global_config(config_path)
    assert installed.decider.provider == provider
    assert installed.harness.registered == ["OpenCode"]

    project = tmp_path / "project"
    project.mkdir()
    interaction = _DeferredInitInteraction()
    initialize_project(
        InitializeProjectRequest(
            project_root=project,
            global_config_path=config_path,
            interaction=interaction,
        )
    )

    project_config = load_project_config(project / ".harpia" / "project.yml")
    assert project_config.harnesses == ["OpenCode"]
    assert [item.model for item in project_config.agents] == ["project:model"]
    configured = load_global_config(config_path)
    assert configured.decider.provider == "none"
    assert any("systemone set" in message for message in interaction.messages)

    set_system_one(
        SetSystemOneRequest(
            provider="none",
            global_config_path=config_path,
            interaction=None,
        )
    )
    assert load_global_config(config_path).decider.provider == "none"
