from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from harpia.adapters.harness import (
    ClaudeCodeAdapter,
    McpServerDefinition,
    OpenCodeAdapter,
)
from harpia.adapters.harness.opencode import _strip_jsonc
from harpia.install.continuation import finalize_installation
from harpia.install.continuation_state import ContinuationState
from harpia.install.contracts import ModelNotFoundError
from harpia.install.flow import DecisionVerification, OllayaEndpoint, TagsResponse
from harpia.install.installer import (
    GpuInfo,
    Installer,
    InstallRequest,
    RealInstallError,
)
from harpia.install.paths import (
    external_launcher_path,
    external_mcp_launcher_path,
    launcher_content,
)
from harpia.install.uninstaller import apply_uninstall, build_uninstall_plan


@pytest.fixture(autouse=True)
def fake_selected_harness_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bin_dir = tmp_path / "harness-bin"
    bin_dir.mkdir()
    for name in ("opencode", "codex", "claude"):
        executable = bin_dir / name
        script = (
            "#!/bin/sh\nprintf '2.1.0\n'\n"
            if name == "opencode"
            else "#!/bin/sh\nexit 0\n"
        )
        executable.write_text(script, encoding="utf-8")
        executable.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir) + os.pathsep + os.environ.get("PATH", ""))


class Gateway:
    def discover_models(self, endpoint: OllayaEndpoint) -> TagsResponse:
        del endpoint
        return TagsResponse(("model:one",))

    def verify_model(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        del endpoint
        if model == "harpia-installer-nonexistent-model":
            raise ModelNotFoundError("Ollaya returned MODEL_NOT_FOUND")
        return DecisionVerification("choice", "ready", {"ready": 1.0}, 1, 1)


class Prompt:
    def confirm(self, message: str) -> bool:
        del message
        return True

    def choose(self, message: str, options: tuple[str, ...]) -> str:
        del message
        return options[0]

    def text(self, message: str, default=None) -> str:
        del message, default
        return ""


class Venv:
    def create(self, path: Path) -> None:
        (path / "bin").mkdir(parents=True)
        (path / "bin" / "python").write_text("fake", encoding="utf-8")


class Runner:
    def __init__(self, continuation_code: int = 0) -> None:
        self.calls: list[tuple[str, ...]] = []
        self.continuation_code = continuation_code

    def run(self, args, *, cwd=None, env=None):
        del cwd, env
        self.calls.append(tuple(args))
        if tuple(args) == ("opencode", "--version"):
            return SimpleNamespace(returncode=0, stdout="2.1.0\n", stderr="")
        if len(args) >= 3 and args[1] == "-c" and "find_spec('harpia')" in args[2]:
            purelib = "/managed/site-packages"
            return SimpleNamespace(
                returncode=0,
                stdout=json.dumps(
                    {
                        "origin": f"{purelib}/harpia/__init__.py",
                        "purelib": purelib,
                    }
                ),
                stderr="",
            )
        if "pip" in args and "wheel" in args:
            wheel_dir = Path(args[args.index("--wheel-dir") + 1])
            wheel_dir.mkdir(parents=True, exist_ok=True)
            (wheel_dir / "fixture-py3-none-any.whl").write_bytes(b"wheel")
            return SimpleNamespace(returncode=0, stdout="", stderr="")
        if "harpia.install.continuation" in args:
            return SimpleNamespace(
                returncode=self.continuation_code,
                stdout="",
                stderr="failed" if self.continuation_code else "",
            )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    def run_shell(self, command):
        del command
        return SimpleNamespace(returncode=0, stdout="", stderr="")


class Detector:
    def detect(self) -> bool:
        return True


class Gpu:
    def detect(self) -> GpuInfo:
        return GpuInfo(False, "CPU")


def request(repo: Path, managed: Path) -> InstallRequest:
    return InstallRequest(
        repository_root=repo,
        managed_root=managed,
        endpoint_url="http://127.0.0.1:11435",
        decider_model="model:one",
        model_preferences=(),
        compute_target="cpu",
        authorize_config=True,
        provider="ollaya",
    )


def installer(runner: Runner) -> Installer:
    return Installer(
        runner=runner,
        venv_builder=Venv(),
        prompt=Prompt(),
        ollaya_detector=Detector(),
        gpu_detector=Gpu(),
        gateway=Gateway(),
        system_name="Linux",
    )


def test_failed_managed_continuation_is_non_success_and_cleans_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local" / "share"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(home / ".cache"))
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    managed = tmp_path / "managed"
    runner = Runner(continuation_code=1)

    with pytest.raises(RealInstallError, match="continuation failed"):
        installer(runner).install(request(repo, managed))
    assert not managed.exists()


def test_state_round_trip_has_no_secret_or_credential_fields() -> None:
    state = ContinuationState(
        Path("/tmp/managed"),
        "http://127.0.0.1:11435",
        "model:one",
        ("OpenCode",),
        ("OpenCode",),
        (),
        "cpu",
        True,
    )
    assert set(state.as_mapping()) == {
        "managed_root",
        "endpoint_url",
        "model",
        "detected_harnesses",
        "compatible_harnesses",
        "model_preferences",
        "compute_target",
        "authorize_config",
        "provider",
    }
    assert ContinuationState.from_mapping(state.as_mapping()) == state


def test_uninstall_removes_modified_reserved_entry_and_preserves_other_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    managed = tmp_path / "managed"
    managed.mkdir()
    adapter = ClaudeCodeAdapter(home=home)
    adapter.target.parent.mkdir(parents=True)
    adapter.target.write_text(
        json.dumps(
            {
                "settings": {"keep": True},
                "mcpServers": {
                    "other": {"command": "other"},
                    "harpia": {"modified": True},
                },
            }
        ),
        encoding="utf-8",
    )

    plan = build_uninstall_plan(managed)
    assert len(plan.registration_removable) == 1
    result = apply_uninstall(managed, authorized=True)
    assert result.applied and not managed.exists()
    document = json.loads(adapter.target.read_text(encoding="utf-8"))
    assert document == {
        "settings": {"keep": True},
        "mcpServers": {"other": {"command": "other"}},
    }


@pytest.mark.parametrize(
    "stdout, expected",
    [
        ("", "malformed protocol output"),
        ('{"status":"failed"}', "status: completed"),
    ],
)
def test_continuation_protocol_rejects_missing_or_non_completed_status(
    tmp_path: Path, stdout: str, expected: str
) -> None:
    from harpia.install.installer import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    (root / ".venv" / "bin" / "python").write_text("python", encoding="utf-8")

    with pytest.raises(RealInstallError, match=expected):
        _read_continuation(CommandResult(0, stdout=stdout), root, staging=False)


def test_continuation_protocol_requires_finalized_artifacts(tmp_path: Path) -> None:
    from harpia.install.installer import CommandResult
    from harpia.install.staging import _read_continuation

    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    (root / ".venv" / "bin" / "python").write_text("python", encoding="utf-8")

    with pytest.raises(RealInstallError, match="required artifacts"):
        _read_continuation(
            CommandResult(
                0,
                stdout=json.dumps(
                    {
                        "status": "completed",
                        "warnings": [],
                        "registrations": [
                            {
                                "harness": "Codex",
                                "scope": "user",
                                "name": "harpia",
                                "status": "completed",
                                "definition": {
                                    "command": str(root / "bin/harpia-mcp"),
                                    "args": [],
                                },
                                "target": str(root / "config.toml"),
                                "message": "",
                                "owned": True,
                            }
                        ],
                    }
                ),
            ),
            root,
            staging=False,
            compatible_harnesses=("Codex",),
        )


def test_exact_old_external_launchers_migrate_but_conflicts_are_preserved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    import harpia.install.registration as registration_module
    from harpia.adapters.harness import CodexAdapter

    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"Codex": CodexAdapter(home=home)},
    )
    old_root = tmp_path / "managed"
    new_root = tmp_path / "replacement"
    for root in (old_root, new_root):
        (root / ".venv" / "bin").mkdir(parents=True)
        (root / ".venv" / "bin" / "python").write_text("python", encoding="utf-8")
    state = ContinuationState(
        new_root,
        "http://127.0.0.1:11435",
        "model:one",
        ("Codex",),
        ("Codex",),
        (),
        "cpu",
        True,
    )

    old_command = launcher_content(
        old_root / ".venv" / "bin" / "python", "harpia.adapters.cli.app", "harpia"
    )
    new_command = launcher_content(
        new_root / ".venv" / "bin" / "python", "harpia.adapters.cli.app", "harpia"
    )
    new_mcp = launcher_content(
        new_root / ".venv" / "bin" / "python",
        "harpia.adapters.mcp.server",
        "harpia-mcp",
    )
    external_launcher_path().parent.mkdir(parents=True)
    external_launcher_path().write_bytes(old_command)
    external_mcp_launcher_path().write_bytes(b"unrelated launcher")

    warnings, _registrations = finalize_installation(state, previous_root=old_root)

    assert external_launcher_path().read_bytes() == new_command
    assert external_mcp_launcher_path().read_bytes() == b"unrelated launcher"
    assert external_mcp_launcher_path().read_bytes() != new_mcp
    assert any("conflicting user-local launcher" in item for item in warnings)


def test_opencode_stale_jsonc_registration_migrates_without_cli(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setattr("shutil.which", lambda _: None)
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    old = tmp_path / "old" / "bin" / "harpia-mcp"
    new = tmp_path / "new" / "bin" / "harpia-mcp"
    payload = json.dumps(
        {
            "theme": "dark",
            "mcp": {
                "servers": {
                    "other": {"type": "local", "command": ["other"]},
                    "harpia": {"type": "local", "command": [str(old)]},
                }
            },
        }
    )
    target.write_text(payload[:-1] + ",\n}\n", encoding="utf-8")

    result = OpenCodeAdapter(home=home).register(
        McpServerDefinition("harpia", (str(new),)),
        previously_owned=True,
    )

    assert result.status == "completed"
    document = json.loads(_strip_jsonc(target.read_text(encoding="utf-8")))
    assert document["theme"] == "dark"
    assert document["mcp"]["servers"]["other"] == {
        "type": "local",
        "command": ["other"],
    }
    assert document["mcp"]["servers"]["harpia"]["command"] == [str(new)]


def test_reinstall_registration_targets_new_canonical_launcher(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    import harpia.install.registration as registration_module
    from harpia.adapters.harness import RegistrationResult

    class Adapter:
        harness = "OpenCode"
        target = tmp_path / "harness.json"
        definition_seen: dict[str, object] | None = None

        def register(self, server, *, previously_owned=False):
            del previously_owned
            self.definition_seen = {"command": list(server.command)}
            return RegistrationResult(
                self.harness,
                "user",
                server.name,
                "completed",
                self.definition_seen,
                self.target,
                owned=True,
            )

    adapter = Adapter()
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {adapter.harness: adapter},
    )
    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    interpreter = root / ".venv" / "bin" / "python"
    interpreter.write_text("python", encoding="utf-8")
    state = ContinuationState(
        root,
        "http://127.0.0.1:11435",
        "model:one",
        ("OpenCode",),
        ("OpenCode",),
        (),
        "cpu",
        True,
    )

    finalize_installation(state)

    assert adapter.definition_seen == {"command": [str(root / "bin" / "harpia-mcp")]}


def test_partial_registration_failure_restores_previous_harness_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    import harpia.install.registration as registration_module
    from harpia.adapters.harness import RegistrationResult

    class Adapter:
        def __init__(self, name: str, *, fail: bool) -> None:
            self.harness = name
            self.fail = fail
            self.target = tmp_path / f"{name}.json"

        def register(self, server, *, previously_owned=False):
            del previously_owned
            self.target.write_text(server.name, encoding="utf-8")
            status = "failed" if self.fail else "completed"
            return RegistrationResult(
                self.harness,
                "user",
                server.name,
                status,
                {"command": list(server.command)},
                self.target,
                message="injected failure" if self.fail else "",
                owned=not self.fail,
            )

    first = Adapter("Codex", fail=False)
    second = Adapter("Claude Code", fail=True)
    first.target.write_text("old-first", encoding="utf-8")
    second.target.write_text("old-second", encoding="utf-8")
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"Codex": first, "Claude Code": second},
    )
    root = tmp_path / "managed"
    (root / ".venv" / "bin").mkdir(parents=True)
    (root / ".venv" / "bin" / "python").write_text("python", encoding="utf-8")
    state = ContinuationState(
        root,
        "http://127.0.0.1:11435",
        "model:one",
        ("Codex", "Claude Code"),
        ("Codex", "Claude Code"),
        (),
        "cpu",
        True,
    )

    warnings, results = finalize_installation(state)

    assert [item.status for item in results] == ["completed", "failed"]
    assert any("Claude Code" in item for item in warnings)
    assert first.target.read_text(encoding="utf-8") == "harpia"
    assert second.target.read_text(encoding="utf-8") == "old-second"


def test_opencode_stale_migration_preserves_existing_options_without_protocol_pin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: None)
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": [str(tmp_path / "old" / "harpia-mcp")],
                            "environment": {"KEEP": "yes"},
                            "cwd": "/keep",
                            "timeout": 3000,
                        },
                        "other": {"command": ["other"]},
                    }
                },
                "theme": "dark",
            }
        )[:-1]
        + ",\n}\n",
        encoding="utf-8",
    )

    result = OpenCodeAdapter(home=home).register(
        McpServerDefinition("harpia", (str(tmp_path / "new" / "harpia-mcp"),)),
        previously_owned=True,
    )

    assert result.status == "completed"
    document = json.loads(_strip_jsonc(target.read_text(encoding="utf-8")))
    entry = document["mcp"]["servers"]["harpia"]
    assert entry == {
        "type": "local",
        "command": [str(tmp_path / "new" / "harpia-mcp")],
        "environment": {"KEEP": "yes"},
        "cwd": "/keep",
        "timeout": 3000,
    }
    assert document["mcp"]["servers"]["other"] == {"command": ["other"]}
    assert document["theme"] == "dark"


def test_opencode_malformed_post_cli_configuration_fails_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)

    def corrupt_configuration(*args, **kwargs):
        target.write_text('{ "mcp": [', encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(home=home, command_runner=corrupt_configuration).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status != "completed"
    assert target.read_text(encoding="utf-8") == '{ "mcp": ['


def test_registration_rejects_selected_unavailable_harness(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.registration as module
    from harpia.adapters.harness import RegistrationResult

    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    class Adapter:
        def __init__(self, harness: str) -> None:
            self.harness = harness
            self.target = tmp_path / f"{harness}.json"

        def register(self, server, *, previously_owned=False):
            del previously_owned
            return RegistrationResult(
                self.harness,
                "user",
                server.name,
                "skipped",
                {},
                self.target,
                message=f"{self.harness} unavailable",
            )

    adapters = {name: Adapter(name) for name in ("OpenCode", "Codex", "Claude Code")}
    monkeypatch.setattr(module, "supported_adapters", lambda home: adapters)
    content = b"#!/bin/sh\n"

    with pytest.raises(RuntimeError, match="No harness registration succeeded"):
        module.register_installation(
            tmp_path / "harpia-mcp", content, content, harnesses=("OpenCode",)
        )


def test_opencode_rejects_malformed_preexisting_configuration_without_cli(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp": {broken}}', encoding="utf-8")
    calls: list[bool] = []

    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: (
            calls.append(True) or SimpleNamespace(returncode=0, stdout="", stderr="")
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status != "completed"
    assert calls == []
    assert target.read_text(encoding="utf-8") == '{"mcp": {broken}}'


def test_reinstall_aborts_on_previously_owned_opencode_layer_conflict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import harpia.install.registration as registration_module

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    config_dir = home / ".config" / "opencode"
    config_dir.mkdir(parents=True)
    json_path = config_dir / "opencode.json"
    jsonc_path = config_dir / "opencode.jsonc"
    json_path.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {"type": "local", "command": ["/old/harpia-mcp"]}
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    jsonc_path.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["/different/harpia-mcp"],
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    before = (json_path.read_bytes(), jsonc_path.read_bytes())
    adapter = OpenCodeAdapter(home=home)
    monkeypatch.setattr(
        registration_module,
        "supported_adapters",
        lambda home: {"OpenCode": adapter},
    )

    with pytest.raises(RuntimeError, match="OpenCode MCP registration failed"):
        registration_module.register_installation(
            tmp_path / "new" / "bin" / "harpia-mcp",
            b"harpia launcher",
            b"harpia-mcp launcher",
            previous_root=tmp_path / "old",
            harnesses=("OpenCode",),
        )

    assert (json_path.read_bytes(), jsonc_path.read_bytes()) == before
