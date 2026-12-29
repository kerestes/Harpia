import os
import stat
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

import harpia.config.global_config as global_config
import harpia.config.resources as resources
from harpia.config.global_config import (
    GlobalConfigError,
    global_config_path,
    load_global_config,
)
from harpia.config.project_config import (
    AgentSkillInventory,
    ProjectConfigError,
    create_project_identity,
    load_project_config,
)
from harpia.config.resources import resource_root

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"
DERIVED_FROM_ID = "inst_fedcba9876543210fedcba9876543210"
CREATED_AT = "2026-01-01T12:00:00Z"


def test_agent_inventory_generation_profile_is_explicit_and_validated() -> None:
    for profile in ("onboarding", "developer", "standard"):
        entry = AgentSkillInventory.model_validate(
            {"agent_id": "planner", "generation_profile": profile}
        )
        assert entry.generation_profile == profile
    with pytest.raises(ValidationError):
        AgentSkillInventory.model_validate(
            {"agent_id": "planner", "generation_profile": "unknown"}
        )


def test_missing_generation_profile_is_not_invented_when_serialized() -> None:
    entry = AgentSkillInventory(agent_id="planner")
    assert entry.generation_profile is None
    assert "generation_profile" not in entry.model_dump(mode="json")


def test_no_follow_metadata_reader_rejects_fifo_without_waiting(tmp_path: Path) -> None:
    marker = tmp_path / "project.yml"
    os.mkfifo(marker)
    home = tmp_path / "home"
    env = {
        **os.environ,
        "HOME": str(home),
        **{f"XDG_{kind}_HOME": str(home / kind.lower()) for kind in (
            "CACHE", "CONFIG", "DATA", "STATE",
        )},
    }

    result = subprocess.run(
        [
            sys.executable, "-c",
            "from pathlib import Path\n"
            "from harpia.config.project_config import (\n"
            "    ProjectConfigError, load_project_config_with_bytes,\n"
            ")\n"
            "try:\n"
            "    load_project_config_with_bytes(Path('project.yml'), no_follow=True)\n"
            "except ProjectConfigError as exc:\n"
            "    print(exc)\n"
            "else:\n"
            "    raise SystemExit('non-regular metadata was accepted')\n",
        ],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=10, check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Cannot read Harpia project config" in result.stdout
    assert stat.S_ISFIFO(marker.lstat().st_mode)
    assert list(tmp_path.iterdir()) == [marker]


def _identity_yaml(derived: str = "null", created_at: str = CREATED_AT) -> str:
    return (
        "identity:\n"
        f"  family_id: {FAMILY_ID}\n"
        "  family_name: synthetic-project\n"
        f"  instance_id: {INSTANCE_ID}\n"
        f'  created_at: "{created_at}"\n'
        f"  derived_from_instance_id: {derived}\n"
    )


def test_project_config_loads_synthetic_configuration(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text(
        """
schema_version: 2
"""
        + _identity_yaml()
        + """
project:
  name: synthetic-project
stack:
  id: null
  catalog_version: null
harnesses: []
libraries:
  agents_version: null
  skills_version: null
""".lstrip("\n"),
        encoding="utf-8",
    )

    config = load_project_config(path)

    assert config.schema_version == 2
    assert config.identity.family_id == FAMILY_ID
    assert config.identity.family_name == "synthetic-project"
    assert config.identity.instance_id == INSTANCE_ID
    assert config.identity.created_at == CREATED_AT
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert "instance_role" not in config.identity.model_dump()
    assert config.project.name == "synthetic-project"
    assert config.stack.id is None
    assert not hasattr(config.project, "invocation_address")
    assert config.skill_bindings == []
    assert config.skill_binding_completed is False


def test_invalid_project_config_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text("schema_version: 99\n", encoding="utf-8")

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_project_name_must_not_be_blank(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text(
        "schema_version: 2\n"
        + _identity_yaml()
        + """
project:
  name: "   "
stack:
  id: null
  catalog_version: null
harnesses: []
libraries:
  agents_version: null
  skills_version: null
""".lstrip("\n"),
        encoding="utf-8",
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_selected_stack_requires_catalog_version(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text(
        "schema_version: 2\n"
        + _identity_yaml()
        + """
project:
  name: example
stack:
  id: python-web
  catalog_version: null
harnesses: []
libraries:
  agents_version: null
  skills_version: null
""".lstrip("\n"),
        encoding="utf-8",
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_resource_root_finds_repository_content() -> None:
    assert (resource_root() / "libraries" / "skills").is_dir()


def test_resource_root_uses_explicit_install_location(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data_root = tmp_path / "share" / "harpia"
    (data_root / "libraries").mkdir(parents=True)
    monkeypatch.setenv("HARPIA_DATA_DIR", str(data_root))

    assert resource_root() == data_root


def test_resource_root_uses_standard_install_scheme(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    system_root = tmp_path / "system" / "share" / "harpia"
    (system_root / "libraries").mkdir(parents=True)
    monkeypatch.delenv("HARPIA_DATA_DIR", raising=False)
    monkeypatch.setattr(
        resources.sysconfig,
        "get_path",
        lambda name, scheme=None: str(
            tmp_path / ("user" if scheme == "user-scheme" else "system")
        ),
    )
    monkeypatch.setattr(
        resources.sysconfig,
        "get_preferred_scheme",
        lambda key: "user-scheme",
    )

    assert resource_root() == system_root


def test_resource_root_checks_user_install_scheme(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_data_root = tmp_path / "user" / "share" / "harpia"
    (user_data_root / "libraries").mkdir(parents=True)
    monkeypatch.delenv("HARPIA_DATA_DIR", raising=False)
    monkeypatch.setattr(
        resources.sysconfig,
        "get_path",
        lambda name, scheme=None: str(
            tmp_path / ("user" if scheme == "user-scheme" else "system")
        ),
    )
    monkeypatch.setattr(
        resources.sysconfig,
        "get_preferred_scheme",
        lambda key: "user-scheme",
    )

    assert resource_root() == user_data_root


def test_global_config_path_does_not_create_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config_root = tmp_path / "harpia"
    from harpia.config.platform_paths import LinuxPaths

    monkeypatch.setattr(LinuxPaths, "managed_root", lambda self: config_root)
    path = global_config_path()

    assert path.name == "config.yml"
    assert path.parent.name == "harpia"
    assert not config_root.exists()


def test_global_config_loads_the_configured_classifier(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    config = load_global_config(path)

    assert config.decider.provider == "ollaya"
    assert config.decider.model == "winnow:e4b"
    assert config.decider.keep_alive is None
    assert config.decider.compute_target == "cpu"


def test_global_config_loads_explicitly_disabled_decider(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: none
  endpoint_url: null
  model: null
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    config = load_global_config(path)

    assert config.schema_version == 1
    assert config.decider.provider == "none"
    assert config.decider.endpoint_url is None
    assert config.decider.model is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("endpoint_url", "https://example.test"),
        ("model", "model"),
        ("auth_reference", "secret"),
        ("compute_target", "cpu"),
    ],
)
def test_undecided_rejects_configured_values(field: str, value: str) -> None:
    settings = {
        "provider": "undecided",
        "endpoint_url": None,
        "model": None,
        "auth_reference": None,
        "compute_target": "unknown",
        "connect_timeout_seconds": 5,
        "request_timeout_seconds": 30,
    }
    settings[field] = value
    with pytest.raises(ValueError):
        global_config.DeciderSettings.model_validate(settings)


def test_undecided_factory_fails_before_client_or_secret_access(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import harpia.decider.factory as factory

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("provider or secret accessed")

    monkeypatch.setattr(factory, "OllayaClient", forbidden)
    monkeypatch.setattr(factory, "JevClient", forbidden)
    monkeypatch.setattr(factory, "create_secret_store", forbidden)
    config = global_config.GlobalConfig.model_validate(
        {
            "schema_version": 1,
            "decider": {
                "provider": "undecided",
                "endpoint_url": None,
                "model": None,
                "compute_target": "unknown",
                "connect_timeout_seconds": 5,
                "request_timeout_seconds": 30,
            },
            "harness": {
                "detected": ["OpenCode"],
                "compatible": ["OpenCode"],
                "registered": ["OpenCode"],
                "model_preferences": [],
            },
        }
    )
    with pytest.raises(factory.DecisionUnavailableError, match="undecided"):
        factory.create_decision_service(config)


@pytest.mark.parametrize(
    "endpoint",
    [
        "localhost:11435",
        "ftp://ollaya.example.test",
        "http://user:password@ollaya.example.test",
        "http://ollaya.example.test?debug=true",
        "http://ollaya.example.test#section",
    ],
)
def test_global_config_rejects_invalid_ollaya_endpoints(
    tmp_path: Path, endpoint: str
) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        f"""
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: {endpoint}
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


@pytest.mark.parametrize(
    "provider, endpoint, model",
    [
        ("ollaya", "null", "winnow:e4b"),
        ("ollaya", "http://ollaya.example.test", "null"),
        ("none", "http://ollaya.example.test", "null"),
        ("none", "null", "winnow:e4b"),
        ("unknown", "null", "null"),
    ],
)
def test_global_config_rejects_invalid_provider_combinations(
    tmp_path: Path, provider: str, endpoint: str, model: str
) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        f"""
schema_version: 1
decider:
  provider: {provider}
  endpoint_url: {endpoint}
  model: {model}
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


@pytest.mark.parametrize("model", ["", "model with spaces"])
def test_global_config_rejects_invalid_ollaya_models(
    tmp_path: Path, model: str
) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        f"""
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://ollaya.example.test
  model: {model!r}
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


@pytest.mark.parametrize("missing_field", ["endpoint_url", "model"])
def test_global_config_requires_ollaya_fields(
    tmp_path: Path, missing_field: str
) -> None:
    path = tmp_path / "config.yml"
    field_lines = {
        "endpoint_url": "  endpoint_url: http://ollaya.example.test\n",
        "model": "  model: winnow:e4b\n",
    }
    config = """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://ollaya.example.test
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip().replace(field_lines[missing_field], "")
    path.write_text(config, encoding="utf-8")

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


def test_global_config_loads_harness_and_compute_target_in_schema_one(
    tmp_path: Path,
) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: gpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences:
    - primary:model
""".strip(),
        encoding="utf-8",
    )

    config = load_global_config(path)

    assert config.decider.compute_target == "gpu"
    assert config.harness.detected == ["OpenCode"]
    assert config.harness.registered == ["OpenCode"]
    assert config.harness.model_preferences == ["primary:model"]


def test_global_config_rejects_unknown_harness_fields(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
  unexpected: true
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


def test_global_config_rejects_unknown_nested_decider_fields(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
  unexpected: true
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


def test_global_config_rejects_invalid_harness_preferences(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: winnow:e4b
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: ["model with spaces"]
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


def test_global_config_rejects_unknown_fields(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text("schema_version: 1\nunexpected: true\n", encoding="utf-8")

    with pytest.raises(GlobalConfigError, match="Invalid Harpia global config"):
        load_global_config(path)


def test_global_config_rejects_secret_values(tmp_path: Path) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        """
schema_version: 1
decider:
  provider: none
  endpoint_url: null
  model: null
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: unknown
harness:
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences: []
jev_api: synthetic-secret-value
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        GlobalConfigError, match="Invalid Harpia global config"
    ) as error:
        load_global_config(path)
    assert "synthetic-secret-value" not in str(error.value)


def test_git_policy_uses_refined_repository_groups() -> None:
    from pydantic import ValidationError

    from harpia.config.project_config import GitPolicy

    policy = GitPolicy(
        local_mutations="approve",
        remote_writes="deny",
        destructive="approve",
        worktree="allow",
    )

    assert policy.inspection == "allow"
    assert policy.local_mutations == "approve"
    assert policy.remote_writes == "deny"
    assert policy.destructive == "approve"
    assert policy.worktree == "allow"
    with pytest.raises(ValidationError):
        GitPolicy(mutations="allow")  # type: ignore[call-arg]


def test_agent_inventory_rejects_unknown_canonical_agents(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text(
        "schema_version: 2\n"
        + _identity_yaml()
        + "project:\n  name: example\n"
        "stack:\n  id: null\n  catalog_version: null\nharnesses: []\n"
        "libraries:\n  agents_version: null\n  skills_version: null\n"
        "agent_inventory:\n  - agent_id: invented-agent\n    required_skill_ids: []\n",
        encoding="utf-8",
    )
    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_project_policy_has_distinct_outside_filesystem_defaults() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions()
    assert policy.filesystem_outside_read == "approve"
    assert policy.filesystem_outside_write == "approve"
    assert policy.filesystem == "allow"
    assert policy.shell == "allow"


def test_development_policy_factory_is_explicitly_permissive() -> None:
    from harpia.config.project_config import ProjectPolicy

    policy = ProjectPolicy.free_with_git_restrictions()

    assert policy.model_dump(mode="json") == {
        "preset": "free-with-git-restrictions",
        "filesystem_outside_read": "approve",
        "filesystem_outside_write": "approve",
        "shell": "allow",
        "git": {
            "inspection": "allow",
            "local_mutations": "allow",
            "remote_writes": "deny",
            "destructive": "deny",
            "worktree": "approve",
        },
        "docker": {
            "inspection": "allow",
            "builds_and_runs": "approve",
            "privileged": "deny",
            "host_mounts": "approve",
            "destructive": "approve",
        },
        "network": "allow",
        "secrets": "allow",
        "direct_agent_installation_access": "deny",
        "harness_mcp_startup": "allow",
        "subagent_spawning": "allow",
        "mcp_access": "allow",
        "unknown_operations": "approve",
    }


def test_policy_accepts_delegation_and_defaults_secrets_to_allow() -> None:
    from harpia.config.project_config import ProjectConfig, ProjectPolicy

    project = ProjectConfig.model_validate(
        {
            "schema_version": 2,
            "identity": {
                "family_id": FAMILY_ID,
                "family_name": "fixture",
                "instance_id": INSTANCE_ID,
                "created_at": CREATED_AT,
                "derived_from_instance_id": None,
            },
            "project": {"name": "fixture"},
            "stack": {"id": None, "catalog_version": None},
            "harnesses": ["OpenCode"],
            "libraries": {},
            "policy": {
                "preset": "free-with-git-restrictions",
                "subagent_spawning": "allow",
            },
        }
    )
    policy = project.policy

    assert policy is not None
    assert policy.subagent_spawning == "allow"
    assert policy.secrets == "allow"
    assert ProjectPolicy.free_with_git_restrictions().subagent_spawning == "allow"
    assert ProjectPolicy.free_with_git_restrictions().secrets == "allow"


def _project_document(**overrides: object) -> dict[str, object]:
    document: dict[str, object] = {
        "schema_version": 2,
        "identity": {
            "family_id": FAMILY_ID,
            "family_name": "synthetic-project",
            "instance_id": INSTANCE_ID,
            "created_at": CREATED_AT,
            "derived_from_instance_id": None,
        },
        "project": {"name": "synthetic-project"},
        "stack": {"id": None, "catalog_version": None},
        "harnesses": [],
        "libraries": {"agents_version": None, "skills_version": None},
    }
    identity = dict(document["identity"])  # type: ignore[arg-type]
    for key, value in overrides.items():
        if key.startswith("identity_"):
            identity[key.removeprefix("identity_")] = value
        else:
            document[key] = value
    document["identity"] = identity
    return document


def _write_document(tmp_path: Path, document: object) -> Path:
    path = tmp_path / "project.yml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    return path


def test_project_config_rejects_schema_version_1(tmp_path: Path) -> None:
    path = _write_document(
        tmp_path,
        _project_document(schema_version=1, identity={}),
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


@pytest.mark.parametrize("schema_version", [2.0, True, "2"])
def test_project_config_requires_exact_int_schema_version_2(
    tmp_path: Path, schema_version: object
) -> None:
    path = _write_document(tmp_path, _project_document(schema_version=schema_version))

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_project_config_requires_identity(tmp_path: Path) -> None:
    document = _project_document()
    del document["identity"]

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(_write_document(tmp_path, document))


@pytest.mark.parametrize(
    ("skill_bindings", "skill_binding_completed"),
    [
        (
            [{"agent_id": "planner", "skill_ids": ["fastmcp-development"]}],
            False,
        ),
        ([], True),
    ],
)
def test_project_config_rejects_unpaired_skill_binding_state(
    tmp_path: Path,
    skill_bindings: list[dict[str, object]],
    skill_binding_completed: bool,
) -> None:
    path = _write_document(
        tmp_path,
        _project_document(
            skill_bindings=skill_bindings,
            skill_binding_completed=skill_binding_completed,
        ),
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_project_config_loads_derived_identity_with_parent(tmp_path: Path) -> None:
    path = _write_document(
        tmp_path,
        _project_document(
            identity_derived_from_instance_id=DERIVED_FROM_ID,
        ),
    )

    config = load_project_config(path)

    assert config.identity.created_at == CREATED_AT
    assert config.identity.derived_from_instance_id == DERIVED_FROM_ID
    assert not hasattr(config.identity, "instance_role")
    assert "instance_role" not in config.identity.model_dump()


def test_project_config_rejects_instance_role_field(tmp_path: Path) -> None:
    path = _write_document(
        tmp_path,
        _project_document(identity_instance_role="master"),
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


def test_project_config_requires_created_at(tmp_path: Path) -> None:
    document = _project_document()
    identity = document["identity"]
    assert isinstance(identity, dict)
    del identity["created_at"]

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(_write_document(tmp_path, document))


@pytest.mark.parametrize(
    "created_at",
    [
        CREATED_AT,
        "2024-02-29T23:59:59Z",
        "2026-12-31T00:00:00Z",
    ],
)
def test_project_config_accepts_valid_created_at(
    tmp_path: Path, created_at: str
) -> None:
    path = _write_document(
        tmp_path,
        _project_document(identity_created_at=created_at),
    )

    config = load_project_config(path)

    assert config.identity.created_at == created_at


@pytest.mark.parametrize(
    "created_at",
    [
        "",
        "not-a-timestamp",
        "2026-01-01",
        "2026-01-01T12:00:00",
        "2026-01-01T12:00:00+00:00",
        "2026-01-01T12:00:00.123Z",
        "2026-01-01 12:00:00Z",
        "2026-01-01T12:00:00z",
        "2026-1-01T12:00:00Z",
        "2026-01-01T1:00:00Z",
        " 2026-01-01T12:00:00Z",
        "2026-01-01T12:00:00Z ",
        "2026-02-30T12:00:00Z",
        "2025-02-29T12:00:00Z",
        "2026-13-01T12:00:00Z",
        "2026-00-10T12:00:00Z",
        "2026-01-32T12:00:00Z",
        "2026-01-01T24:00:00Z",
        "2026-01-01T12:60:00Z",
        "2026-01-01T12:00:60Z",
        # Non-ASCII decimal digits must not satisfy the strict format,
        # even where strptime/int parsing would otherwise accept them.
        "२०२६-01-01T12:00:00Z",
        "202٦-01-01T12:00:00Z",
        "2026-01-01T12:00:0٠Z",
        "２０２６-01-01T12:00:00Z",
        "𝟐𝟎𝟐𝟔-01-01T12:00:00Z",
        "٢٠٢٦-٠١-٠١T١٢:٠٠:٠٠Z",
    ],
)
def test_project_config_rejects_invalid_created_at(
    tmp_path: Path, created_at: str
) -> None:
    path = _write_document(
        tmp_path,
        _project_document(identity_created_at=created_at),
    )

    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(path)


@pytest.mark.parametrize(
    "overrides",
    [
        {"identity_family_id": "family-1"},
        {"identity_family_id": "fam_short"},
        {"identity_family_id": "fam_0123456789ABCDEF0123456789abcdef"},
        {"identity_family_id": "inst_0123456789abcdef0123456789abcdef"},
        {"identity_instance_id": "instance-1"},
        {"identity_instance_id": "inst_0123456789abcdef0123456789abcde"},
        {"identity_instance_id": "fam_0123456789abcdef0123456789abcdef"},
        {"identity_family_name": "   "},
        {"identity_family_name": ""},
        {"identity_derived_from_instance_id": INSTANCE_ID},
        {"identity_derived_from_instance_id": "not-an-instance"},
        {"identity_unexpected": True},
        {"project": {"name": "x", "invocation_address": "/somewhere"}},
    ],
)
def test_project_config_rejects_invalid_identity(
    tmp_path: Path, overrides: dict[str, object]
) -> None:
    with pytest.raises(ProjectConfigError, match="Invalid Harpia project config"):
        load_project_config(_write_document(tmp_path, _project_document(**overrides)))


def test_create_project_identity_mints_root_identity() -> None:
    before = datetime.now(UTC).replace(microsecond=0)
    identity = create_project_identity("demo")
    after = datetime.now(UTC).replace(microsecond=0)

    assert identity.family_id.startswith("fam_")
    assert len(identity.family_id) == len("fam_") + 32
    assert identity.instance_id.startswith("inst_")
    assert len(identity.instance_id) == len("inst_") + 32
    assert identity.family_name == "demo"
    assert identity.derived_from_instance_id is None
    assert not hasattr(identity, "instance_role")
    assert "instance_role" not in identity.model_dump()
    minted = datetime.strptime(identity.created_at, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=UTC
    )
    assert minted.strftime("%Y-%m-%dT%H:%M:%SZ") == identity.created_at
    assert before <= minted <= after
    other = create_project_identity("demo")
    assert other.family_id != identity.family_id
    assert other.instance_id != identity.instance_id


def test_create_project_identity_accepts_injected_ids_for_tests() -> None:
    identity = create_project_identity(
        "demo",
        family_id=FAMILY_ID,
        instance_id=INSTANCE_ID,
        derived_from_instance_id=DERIVED_FROM_ID,
        created_at=CREATED_AT,
    )

    assert identity.family_id == FAMILY_ID
    assert identity.instance_id == INSTANCE_ID
    assert identity.derived_from_instance_id == DERIVED_FROM_ID
    assert identity.created_at == CREATED_AT


def test_create_project_identity_rejects_self_derivation() -> None:
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        create_project_identity(
            "demo",
            family_id=FAMILY_ID,
            instance_id=INSTANCE_ID,
            derived_from_instance_id=INSTANCE_ID,
            created_at=CREATED_AT,
        )


def test_create_project_identity_rejects_invalid_injected_created_at() -> None:
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        create_project_identity(
            "demo",
            family_id=FAMILY_ID,
            instance_id=INSTANCE_ID,
            created_at="2026-02-30T12:00:00Z",
        )
