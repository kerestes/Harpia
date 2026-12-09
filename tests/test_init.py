import importlib
import re
from pathlib import Path
from typing import Literal

import pytest
import yaml

from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    load_project_config,
)
from harpia.config.project_registry import load_registry, registry_path
from harpia.engine.use_cases.initialize_project import (
    InitializationConflict,
    InitializationError,
    InitializeProjectRequest,
    InitInteraction,
    initialize_project,
)

GLOBAL = """
schema_version: 1
decider:
  provider: ollaya
  endpoint_url: http://127.0.0.1:11435
  model: decider:model
  connect_timeout_seconds: 5
  request_timeout_seconds: 120
  keep_alive: null
  compute_target: cpu
harness:
  name: OpenCode
  model_preferences:
    - agent:model
"""


class Interaction(InitInteraction):
    def __init__(
        self,
        name: str = "demo",
        confirm: bool = True,
        confirm_degradations: bool = True,
    ) -> None:
        self.name = name
        self.confirm = confirm
        self.degradation_confirmation = confirm_degradations
        self.events: list[str] = []
        self.messages: list[str] = []

    def ask_repository_name(self) -> str:
        self.events.append("name")
        return self.name

    def choose_filesystem_outside_read_policy(
        self,
    ) -> Literal["allow", "approve", "deny"]:
        self.events.append("filesystem-outside-read")
        return "approve"

    def choose_filesystem_outside_write_policy(
        self,
    ) -> Literal["allow", "approve", "deny"]:
        self.events.append("filesystem-outside-write")
        return "approve"

    def choose_git_policy(self) -> GitPolicy:
        self.events.append("git")
        return GitPolicy()

    def choose_docker_policy(self) -> DockerPolicy:
        self.events.append("docker")
        return DockerPolicy()

    def choose_network_policy(self) -> Literal["allow", "approve", "deny"]:
        self.events.append("network")
        return "allow"

    def choose_secrets_policy(self) -> Permission:
        self.events.append("secrets")
        return "allow"

    def confirm_policy(self, policy) -> bool:
        self.events.append("policy-confirmation")
        return self.confirm

    def inform(self, message: str) -> None:
        self.events.append("inform")
        self.messages.append(message)

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool:
        self.events.append("degradation-confirmation")
        return self.degradation_confirmation

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        self.events.append(f"replacement:{kind}")
        return self.confirm

    def choose_agents(
        self, harness: str, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        self.events.append("agents")
        return [AgentModelDeclaration(agent=harness, model=configured_models[0])]


@pytest.fixture(autouse=True)
def canonical_managed_root(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    managed = tmp_path / "managed"
    managed.mkdir()
    module = importlib.import_module("harpia.engine.use_cases.initialize_project")
    monkeypatch.setattr(module, "managed_installation_path", lambda: managed)
    return managed


def request(
    tmp_path: Path, target: Path, interaction: Interaction
) -> InitializeProjectRequest:
    global_path = tmp_path / "global.yml"
    global_path.write_text(GLOBAL, encoding="utf-8")
    return InitializeProjectRequest(
        project_root=target,
        global_config_path=global_path,
        interaction=interaction,
    )


def test_init_writes_valid_metadata_context_and_core_snapshot(tmp_path: Path) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    interaction = Interaction()

    result = initialize_project(request(tmp_path, target, interaction))

    assert interaction.events[:6] == [
        "name",
        "filesystem-outside-read",
        "filesystem-outside-write",
        "git",
        "docker",
        "network",
    ]
    assert result.address == str(target.resolve())
    config = load_project_config(target / ".harpia" / "project.yml")
    assert config.schema_version == 2
    assert config.identity.instance_role == "master"
    assert config.identity.derived_from_instance_id is None
    assert config.identity.family_name == "demo"
    assert config.identity.family_id.startswith("fam_")
    assert config.identity.instance_id.startswith("inst_")
    assert not hasattr(config.project, "invocation_address")
    assert config.harnesses == ["OpenCode"]
    assert config.policy is not None
    assert config.policy.unknown_operations == "approve"
    assert config.policy.subagent_spawning == "allow"
    assert config.policy.secrets == "allow"
    assert config.policy.git.inspection == "allow"
    assert config.policy.git.local_mutations == "allow"
    assert config.policy.git.remote_writes == "deny"
    assert config.policy.git.destructive == "deny"
    assert config.policy.git.worktree == "deny"
    assert config.agents[0].agent == "OpenCode"
    assert {item.agent_id for item in config.agent_inventory} == {
        "planner",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
    }
    assert not (target / ".harpia" / "agents").exists()
    assert not (target / ".harpia" / "skills").exists()
    native_agents = target / ".opencode" / "agents"
    for agent_id in (
        "architect",
        "concept-tester",
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    ):
        assert not (native_agents / f"{agent_id}.md").exists()
    assert "agent:model" in (tmp_path / "managed/runtime/projects.yml").read_text()


def test_init_materializes_context_and_task_bootstrap_without_active_task(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")

    initialize_project(request(tmp_path, target, Interaction()))

    agents = target / ".opencode" / "agents"
    assert "mode: primary" in (agents / "planner.md").read_text(encoding="utf-8")
    assert not (agents / "adopter.md").exists()
    assert (agents / "context-reviewer.md").is_file()
    assert (target / ".opencode/skills/project-discovery/SKILL.md").is_file()

    context = target / ".harpia" / "context"
    expected_context = {
        "index.md",
        "current_state.md",
        "architecture.md",
        "modules.md",
        "decisions.md",
    }
    assert {path.name for path in context.iterdir()} == expected_context
    index = (context / "index.md").read_text(encoding="utf-8")
    assert "Not created" in index
    for domain in (
        "api.md",
        "data.md",
        "db.md",
        "security.md",
        "operations.md",
        "testing.md",
        "integrations.md",
    ):
        assert domain in index
        assert not (context / domain).exists()

    tasks = target / ".harpia" / "tasks"
    assert (tasks / "README.md").is_file()
    assert (tasks / "current.template.md").is_file()
    assert (tasks / "future" / "README.md").is_file()
    assert (tasks / "backlog" / "README.md").is_file()
    assert (tasks / "past" / "README.md").is_file()
    assert not (tasks / "current.md").exists()
    assert not (target / ".harpia" / "agents").exists()
    assert not (target / ".harpia" / "skills").exists()

    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert ".harpia/context/index.md" in agents
    assert "English" in agents


def test_init_builds_policy_from_each_semantic_group(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    interaction = Interaction()
    interaction.choose_git_policy = lambda: GitPolicy(local_mutations="approve")  # type: ignore[method-assign]
    interaction.choose_network_policy = lambda: "deny"  # type: ignore[method-assign]

    result = initialize_project(request(tmp_path, target, interaction))

    assert result.project.policy is not None
    assert result.project.policy.git.local_mutations == "approve"
    assert result.project.policy.network == "deny"


def test_init_installs_adopter_as_entry_agent_for_existing_code(tmp_path: Path) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "main.py").write_text("", encoding="utf-8")

    initialize_project(request(tmp_path, target, Interaction()))
    agents = target / ".opencode/agents"
    assert (agents / "adopter.md").is_file()
    assert not (agents / "planner.md").exists()
    assert (agents / "context-reviewer.md").is_file()
    assert (target / ".opencode/skills/project-discovery/SKILL.md").is_file()
    assert (target / ".opencode/skills/context-review/SKILL.md").is_file()
    assert "mode: primary" in (agents / "adopter.md").read_text(encoding="utf-8")
    for agent_id in (
        "architect",
        "concept-tester",
        "qa-engineer",
        "security-reviewer",
        "mcp-specialist",
        "database-reviewer",
        "design-reviewer",
    ):
        assert not (agents / f"{agent_id}.md").exists()


@pytest.mark.parametrize("confirm_degradations", (True, False))
def test_adoption_init_respects_planner_degradation_confirmation(
    tmp_path: Path,
    confirm_degradations: bool,
) -> None:
    target = tmp_path / "existing"
    target.mkdir()
    (target / "main.py").write_text("print('existing')\n", encoding="utf-8")
    global_path = tmp_path / "global.yml"
    global_path.write_text(
        GLOBAL.replace("name: OpenCode", "name: Claude Code"),
        encoding="utf-8",
    )
    interaction = Interaction(confirm_degradations=confirm_degradations)
    request_value = InitializeProjectRequest(
        project_root=target,
        agents=[],
        global_config_path=global_path,
        interaction=interaction,
    )

    if confirm_degradations:
        initialize_project(request_value)
        assert "degradation-confirmation" in interaction.events
        assert (target / ".claude/agents/adopter.md").is_file()
    else:
        with pytest.raises(InitializationError, match="degradation"):
            initialize_project(request_value)
        assert "degradation-confirmation" in interaction.events
        assert not (target / ".harpia").exists()
        assert not (tmp_path / "managed/runtime/projects.yml").exists()


@pytest.mark.parametrize("harness", ("Codex", "Claude Code"))
def test_init_reports_best_effort_agent_path_scopes(
    tmp_path: Path,
    harness: str,
) -> None:
    target = tmp_path / "existing"
    target.mkdir()
    (target / "main.py").write_text("print('existing')\n", encoding="utf-8")
    global_path = tmp_path / "global.yml"
    global_path.write_text(
        GLOBAL.replace("name: OpenCode", f"name: {harness}"),
        encoding="utf-8",
    )
    interaction = Interaction()
    request_value = InitializeProjectRequest(
        project_root=target,
        agents=[],
        global_config_path=global_path,
        interaction=interaction,
    )

    initialize_project(request_value)

    assert any(
        "best-effort" in message.lower() and "path" in message.lower()
        for message in interaction.messages
    )


def test_init_preserves_existing_starter_and_harness_content(tmp_path: Path) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "AGENTS.md").write_text("owned", encoding="utf-8")
    harness = target / ".opencode"
    harness.mkdir()
    (harness / "settings.json").write_text("{}", encoding="utf-8")
    planner = harness / "agents" / "planner.md"
    planner.parent.mkdir()
    planner.write_text("planner owned", encoding="utf-8")

    result = initialize_project(request(tmp_path, target, Interaction()))

    assert planner not in result.preserved_files
    assert planner.read_text(encoding="utf-8") != "planner owned"
    assert (target / "AGENTS.md").read_text(encoding="utf-8") != "owned"
    assert (harness / "settings.json").read_text(encoding="utf-8") == "{}"


def test_init_rejects_existing_harpia_project_before_policy_questions(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    marker = target / ".harpia"
    marker.mkdir()
    (marker / "project.yml").write_text(
        "\n".join(
            (
                "schema_version: 2",
                "identity:",
                "  family_id: fam_0123456789abcdef0123456789abcdef",
                "  family_name: old",
                "  instance_id: inst_0123456789abcdef0123456789abcdef",
                "  instance_role: master",
                "  derived_from_instance_id: null",
                "project:",
                "  name: old",
                "stack:",
                "  id: null",
                "  catalog_version: null",
                "harnesses: []",
                "libraries:",
                "  agents_version: null",
                "  skills_version: null",
            )
        ),
        encoding="utf-8",
    )
    interaction = Interaction()

    with pytest.raises(InitializationConflict):
        initialize_project(request(tmp_path, target, interaction))

    assert interaction.events == []


def test_init_rejects_agent_for_wrong_harness_without_writing(tmp_path: Path) -> None:
    target = tmp_path / "project"
    target.mkdir()
    interaction = Interaction()
    req = request(tmp_path, target, interaction)
    req = InitializeProjectRequest(
        **{**req.__dict__, "agents": [AgentModelDeclaration(agent="Codex", model="x")]}
    )

    with pytest.raises(InitializationError, match="exactly match"):
        initialize_project(req)

    assert not (target / ".harpia").exists()


def test_init_rejects_public_managed_root_override() -> None:
    with pytest.raises(TypeError, match="managed_root"):
        InitializeProjectRequest(
            project_root=Path("."), managed_root=Path("/tmp/other")
        )  # type: ignore[call-arg]


def test_registry_failure_rolls_back_generated_project_files(
    tmp_path: Path, canonical_managed_root: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    (canonical_managed_root / "runtime").write_text("not-a-directory", encoding="utf-8")

    with pytest.raises(InitializationError, match="rolled back"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert not (target / ".harpia").exists()
    assert not (target / "AGENTS.md").exists()


def test_invalid_registry_encoding_is_reported_as_initialization_error(
    tmp_path: Path, canonical_managed_root: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    runtime = canonical_managed_root / "runtime"
    runtime.mkdir()
    (runtime / "projects.yml").write_bytes(b"projects: \xff\n")

    with pytest.raises(InitializationError, match="Invalid Harpia project registry"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert not (target / ".harpia").exists()


@pytest.mark.parametrize("failure_name", ["current_state.md", "AGENTS.md"])
def test_init_rolls_back_project_files_when_materialization_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure_name: str
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    module = importlib.import_module("harpia.scaffolding.writer")
    original = module._write_file

    def fail_at_target(transaction, path: Path, content: str) -> None:
        if path.name == failure_name:
            raise OSError(f"injected failure for {failure_name}")
        original(transaction, path, content)

    monkeypatch.setattr(module, "_write_file", fail_at_target)

    with pytest.raises(InitializationError, match="rolled back"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert not (target / ".harpia").exists()
    assert not (target / "AGENTS.md").exists()


def test_init_reports_deterministic_recovery_paths_when_rollback_fails(
    tmp_path: Path, canonical_managed_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    (canonical_managed_root / "runtime").write_text("not-a-directory", encoding="utf-8")
    module = importlib.import_module("harpia.scaffolding.writer")
    original_remove = module._remove_created_file

    def fail_rollback(path: Path) -> None:
        if path.name == "project.yml":
            raise OSError("injected rollback failure")
        original_remove(path)

    monkeypatch.setattr(module, "_remove_created_file", fail_rollback)

    with pytest.raises(InitializationError) as raised:
        initialize_project(request(tmp_path, target, Interaction()))

    message = str(raised.value)
    assert "recovery paths:" in message
    assert str(target / ".harpia" / "project.yml") in message
    assert not (target / ".harpia" / "context").exists()


def test_rejecting_policy_confirmation_performs_no_writes(
    tmp_path: Path, canonical_managed_root: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")

    with pytest.raises(InitializationError, match="not explicitly confirmed"):
        initialize_project(request(tmp_path, target, Interaction(confirm=False)))

    assert not (target / ".harpia").exists()
    assert not (canonical_managed_root / "runtime" / "projects.yml").exists()


def test_repositories_keep_different_policy_snapshots(
    tmp_path: Path, canonical_managed_root: Path
) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for target in (first, second):
        target.mkdir()
        (target / ".gitignore").write_text("", encoding="utf-8")

    first_interaction = Interaction("first")
    initialize_project(request(tmp_path, first, first_interaction))
    second_interaction = Interaction("second")
    second_interaction.choose_git_policy = lambda: GitPolicy(
        local_mutations="deny",
        remote_writes="approve",
        destructive="deny",
        worktree="allow",
    )  # type: ignore[method-assign]
    initialize_project(request(tmp_path, second, second_interaction))

    first_policy = load_project_config(first / ".harpia" / "project.yml").policy
    second_policy = load_project_config(second / ".harpia" / "project.yml").policy
    assert first_policy is not None and second_policy is not None
    assert first_policy.git.local_mutations == "allow"
    assert second_policy.git.local_mutations == "deny"
    snapshot = load_registry(registry_path(canonical_managed_root))
    assert [item.policy.git.local_mutations for item in snapshot.projects] == [
        "allow",
        "deny",
    ]


def test_init_with_no_model_sources_emits_no_reviewer_model_or_decider_agent(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    global_path = tmp_path / "empty-global.yml"
    empty_global = GLOBAL.replace(
        "  model_preferences:\n    - agent:model", "  model_preferences: []"
    )
    global_path.write_text(empty_global, encoding="utf-8")
    init_request = InitializeProjectRequest(
        project_root=target,
        global_config_path=global_path,
        interaction=Interaction(),
    )

    result = initialize_project(init_request)

    assert result.project.agents == []
    reviewer_files = tuple((target / ".opencode" / "agents").glob("reviewer*.md"))
    assert len(reviewer_files) == 2
    assert all(
        "model:" not in path.read_text(encoding="utf-8") for path in reviewer_files
    )
    assert "decider:model" not in "\n".join(
        path.read_text(encoding="utf-8") for path in reviewer_files
    )


def test_task_templates_expose_matching_signature_contract() -> None:
    repository = Path(__file__).parents[1]
    current = (repository / ".harpia/tasks/current.template.md").read_text(
        encoding="utf-8"
    )
    project = (
        repository / "templates/project/.harpia/tasks/current.template.md"
    ).read_text(encoding="utf-8")

    def yaml_blocks(document: str) -> list[object]:
        return [
            yaml.safe_load(block)
            for block in re.findall(r"```yaml\s*(.*?)```", document, re.DOTALL)
        ]

    current_blocks = yaml_blocks(current)
    project_blocks = yaml_blocks(project)
    assert current_blocks == project_blocks
    assert len(current_blocks) == 2
    header, lifecycle = current_blocks
    assert isinstance(header, dict)
    assert header["signature_version"] == 2
    assert "corrective_loop_subject" not in header
    assert lifecycle == {"events": []}


def test_hard_conflicts_stop_before_any_interaction(tmp_path: Path) -> None:
    for conflict in (".harpia", "CLAUDE.md"):
        target = tmp_path / conflict.replace("/", "_")
        target.mkdir()
        path = target / conflict
        if conflict == ".harpia":
            path.mkdir()
        else:
            path.write_text("user content", encoding="utf-8")
        interaction = Interaction()
        with pytest.raises(InitializationConflict):
            initialize_project(request(tmp_path, target, interaction))
        assert interaction.events == []
        assert not (tmp_path / "managed/runtime/projects.yml").exists()


def test_existing_project_content_installs_adoption_and_context_agents(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "main.py").write_text("print('owned')", encoding="utf-8")

    initialize_project(request(tmp_path, target, Interaction()))

    agents = target / ".opencode/agents"
    assert (agents / "adopter.md").is_file()
    assert not (agents / "planner.md").exists()
    assert (agents / "context-reviewer.md").is_file()
    assert (agents / "reviewer.md").is_file()
    assert (agents / "reviewer-2.md").is_file()
    assert (target / ".opencode/skills/project-discovery/SKILL.md").is_file()
    assert (target / ".opencode/skills/context-maintenance/SKILL.md").is_file()
    assert "not implemented" not in (agents / "adopter.md").read_text().lower()


def test_declined_existing_agents_replacement_aborts_without_writes(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "main.py").write_text("owned", encoding="utf-8")
    native = target / ".opencode/agents/reviewer.md"
    native.parent.mkdir(parents=True)
    native.write_text("user reviewer", encoding="utf-8")
    interaction = Interaction()
    interaction.confirm_replacement = lambda kind, paths: False  # type: ignore[attr-defined]

    with pytest.raises(InitializationError, match="replacement"):
        initialize_project(request(tmp_path, target, interaction))

    assert native.read_text(encoding="utf-8") == "user reviewer"
    assert not (target / ".harpia").exists()
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


def test_declined_agents_file_replacement_leaves_project_and_registry_unchanged(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    agents = target / "AGENTS.md"
    agents.write_bytes(b"operator-owned\x00content")
    interaction = Interaction()
    interaction.confirm_replacement = lambda kind, paths: False  # type: ignore[method-assign]

    with pytest.raises(InitializationError, match="AGENTS.md replacement"):
        initialize_project(request(tmp_path, target, interaction))

    assert agents.read_bytes() == b"operator-owned\x00content"
    assert not (target / ".harpia").exists()
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


def test_registry_failure_restores_confirmed_replacements_and_modes(
    tmp_path: Path, canonical_managed_root: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "main.py").write_text("owned source", encoding="utf-8")
    agents = target / "AGENTS.md"
    agents.write_bytes(b"original instructions\x00")
    agents.chmod(0o640)
    agents_mode = agents.stat().st_mode & 0o777
    native = target / ".opencode/agents/reviewer.md"
    native.parent.mkdir(parents=True)
    native.write_bytes(b"original reviewer")
    native.chmod(0o600)
    native_mode = native.stat().st_mode & 0o777
    unrelated = target / ".opencode/settings.json"
    unrelated.write_bytes(b'{"keep": true}')
    (canonical_managed_root / "runtime").write_text("not-a-directory", encoding="utf-8")

    with pytest.raises(InitializationError, match="rolled back"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert agents.read_bytes() == b"original instructions\x00"
    assert agents.stat().st_mode & 0o777 == agents_mode
    assert native.read_bytes() == b"original reviewer"
    assert native.stat().st_mode & 0o777 == native_mode
    assert unrelated.read_bytes() == b'{"keep": true}'
    assert (target / "main.py").read_text(encoding="utf-8") == "owned source"
    assert not (target / ".harpia").exists()


def test_init_rejects_confirmed_harness_replacement_through_symlink_parent(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / "main.py").write_text("owned source", encoding="utf-8")
    destination = target / "redirected-harness"
    destination.mkdir()
    existing = destination / "reviewer.md"
    existing.write_text("operator-owned reviewer", encoding="utf-8")
    harness_agents = target / ".opencode" / "agents"
    harness_agents.parent.mkdir()
    harness_agents.symlink_to(destination, target_is_directory=True)
    interaction = Interaction()

    with pytest.raises(InitializationError, match="symlink"):
        initialize_project(request(tmp_path, target, interaction))

    assert "replacement:Harpia agent/skill" in interaction.events
    assert existing.read_text(encoding="utf-8") == "operator-owned reviewer"
    assert not (destination / "reviewer-2.md").exists()
    assert not (target / ".harpia").exists()
    assert {path.name for path in target.iterdir()} == {
        "main.py",
        ".opencode",
        "redirected-harness",
    }
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


@pytest.mark.parametrize(
    ("adoption_mode", "initial_agent"),
    [(False, "planner"), (True, "adopter")],
)
def test_init_inventory_survives_later_stack_implementation(
    tmp_path: Path,
    adoption_mode: bool,
    initial_agent: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import importlib
    from types import SimpleNamespace

    module = importlib.import_module("harpia.engine.use_cases.implement_stack")
    monkeypatch.setattr(
        module,
        "load_global_config",
        lambda: SimpleNamespace(harness=SimpleNamespace(name="OpenCode")),
    )
    from harpia.engine.requests import ImplementStackRequest
    from harpia.engine.use_cases.implement_stack import implement_stack
    from harpia.skills import ApprovedStackPlan

    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    if adoption_mode:
        (target / "user-file.txt").write_text("adopt", encoding="utf-8")
    initialize_project(request(tmp_path, target, Interaction()))
    before = load_project_config(target / ".harpia/project.yml")
    assert initial_agent in {item.agent_id for item in before.agent_inventory}

    implement_stack(
        ImplementStackRequest(target, ApprovedStackPlan(backend_language="python"))
    )

    after = load_project_config(target / ".harpia/project.yml")
    inventory = {item.agent_id: item for item in after.agent_inventory}
    assert initial_agent in inventory
    assert inventory[initial_agent] == next(
        item for item in before.agent_inventory if item.agent_id == initial_agent
    )
    assert "backend-developer" in inventory
    assert "python" in inventory["reviewer"].required_skill_ids
