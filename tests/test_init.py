import importlib
import re
from pathlib import Path
from typing import Literal

import pytest
import yaml

from harpia.config.coordination_index import (
    CoordinationFamily,
    CoordinationIndex,
    CoordinationInstance,
    load_coordination_index,
)
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    load_project_config,
)
from harpia.config.resources import resource_root
from harpia.engine.use_cases.harness_selection import (
    HarnessSelectionError,
    configure_undecided_system_one,
    select_registered_harness,
    selected_project_harness,
)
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
  detected: [OpenCode]
  compatible: [OpenCode]
  registered: [OpenCode]
  model_preferences:
    - agent:model
"""


class Interaction(InitInteraction):
    def __init__(
        self,
        name: str = "demo",
        confirm: bool = True,
        confirm_degradations: bool = True,
        derived: bool = True,
    ) -> None:
        self.name = name
        self.confirm = confirm
        self.degradation_confirmation = confirm_degradations
        self.derived = derived
        self.derived_questions: list[tuple[str, str | None, int]] = []
        self.events: list[str] = []
        self.messages: list[str] = []

    def ask_repository_name(self) -> str:
        self.events.append("name")
        return self.name

    def confirm_derived_instance(
        self, family_name: str, parent_locator: str | None, known_instances: int
    ) -> bool:
        self.events.append("derived-confirmation")
        self.derived_questions.append((family_name, parent_locator, known_instances))
        return self.derived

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
        if not configured_models:
            return []
        return [AgentModelDeclaration(agent=harness, model=configured_models[0])]


@pytest.fixture(autouse=True)
def isolated_coordination_index(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Path:
    # An isolated managed root still exists so tests can prove the legacy
    # registry under it stays absent; the coordination index is the seam
    # init actually uses now.
    managed = tmp_path / "managed"
    managed.mkdir()
    index_path = tmp_path / "durable" / "coordination-index.yml"
    module = importlib.import_module("harpia.engine.use_cases.initialize_project")
    monkeypatch.setattr(module, "coordination_index_path", lambda: index_path)
    return index_path


def _seed_family(index_path: Path, family: CoordinationFamily) -> None:
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index = CoordinationIndex(schema_version=2, families=[family])
    index_path.write_text(
        yaml.safe_dump(index.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )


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


def test_init_accepts_three_installed_preferences(tmp_path: Path) -> None:
    class PairInteraction(Interaction):
        def choose_agents(
            self, harness: str, configured_models: list[str]
        ) -> list[AgentModelDeclaration]:
            assert configured_models == ["agent:first", "agent:second"]
            return [
                AgentModelDeclaration(agent=harness, model=model)
                for model in configured_models
            ]

    target = tmp_path / "project"
    target.mkdir()
    init_request = request(tmp_path, target, PairInteraction())
    assert init_request.global_config_path is not None
    init_request.global_config_path.write_text(
        GLOBAL.replace(
            "- agent:model", "- agent:first\n    - agent:second\n    - agent:third"
        ),
        encoding="utf-8",
    )
    initialize_project(init_request)
    config = load_project_config(target / ".harpia" / "project.yml")
    assert [item.model for item in config.agents] == ["agent:first", "agent:second"]


def test_init_writes_valid_metadata_context_and_core_snapshot(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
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
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert len(config.identity.created_at) == len("2026-01-01T12:00:00Z")
    assert config.identity.created_at.endswith("Z")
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
    profiles = {
        item.agent_id: item.generation_profile for item in config.agent_inventory
    }
    assert profiles == {
        "planner": "onboarding",
        "reviewer": "standard",
        "reviewer-2": "standard",
        "context-reviewer": "standard",
    }
    assert not (target / ".harpia" / "agents").exists()
    assert not (target / ".harpia" / "skills").exists()
    native_agents = target / ".opencode" / "agents"
    for agent_id in (
        "architect",
        "feasibility-tester",
        "qa-regression-reviewer",
        "security-reviewer",
        "mcp-protocol-reviewer",
        "dba-reviewer",
        "screen-design-reviewer",
    ):
        assert not (native_agents / f"{agent_id}.md").exists()
    assert result.coordination == "registered"
    assert result.coordination_diagnostic is None
    assert "derived-confirmation" not in interaction.events
    loaded = load_coordination_index(isolated_coordination_index)
    assert loaded.state == "ok"
    assert len(loaded.index.families) == 1
    family = loaded.index.families[0]
    assert family.family_id == config.identity.family_id
    assert family.family_name == "demo"
    assert not hasattr(family, "master_instance_id")
    assert family.instances[0].locator == str(target.resolve())
    assert family.instances[0].created_at == config.identity.created_at
    assert family.instances[0].derived_from_instance_id is None
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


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
        "objectives.md",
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
        "feasibility-tester",
        "qa-regression-reviewer",
        "security-reviewer",
        "mcp-protocol-reviewer",
        "dba-reviewer",
        "screen-design-reviewer",
    ):
        assert not (agents / f"{agent_id}.md").exists()


@pytest.mark.parametrize("confirm_degradations", (True, False))
def test_adoption_init_respects_planner_degradation_confirmation(
    tmp_path: Path,
    confirm_degradations: bool,
    isolated_coordination_index: Path,
) -> None:
    target = tmp_path / "existing"
    target.mkdir()
    (target / "main.py").write_text("print('existing')\n", encoding="utf-8")
    global_path = tmp_path / "global.yml"
    global_path.write_text(
        GLOBAL.replace("[OpenCode]", "[Claude Code]"),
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
        assert not isolated_coordination_index.exists()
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
        GLOBAL.replace("[OpenCode]", f"[{harness}]"),
        encoding="utf-8",
    )
    interaction = Interaction()
    request_value = InitializeProjectRequest(
        project_root=target,
        agents=[],
        global_config_path=global_path,
        interaction=interaction,
    )

    result = initialize_project(request_value)
    from harpia.agents.materialization import (
        plan_agent_skill_materialization,
        plan_inventory_agent,
    )
    from harpia.config.global_config import load_global_config
    from harpia.skills.materialization import verify_existing_skill_artifacts

    for entry in result.project.agent_inventory:
        # Use the actual global fallback used at initialization.
        native, plan = plan_inventory_agent(
            target, harness, result.project, entry,
            tuple(load_global_config(global_path).harness.model_preferences),
        )
        assert (target / native.path).read_bytes() == native.content.encode()
        skills = plan_agent_skill_materialization(target, harness, plan)
        verify_existing_skill_artifacts(target, skills, require_all=True)

    assert any(
        "best-effort" in message.lower() and "path" in message.lower()
        for message in interaction.messages
    )


@pytest.mark.parametrize(
    ("harness", "skill_root"),
    [
        ("OpenCode", ".opencode/skills"),
        ("Claude Code", ".claude/skills"),
        ("Codex", ".agents/skills"),
    ],
)
@pytest.mark.parametrize("adoption", [False, True])
def test_init_installs_reviewer_skills_once_per_native_target(
    tmp_path: Path, harness: str, skill_root: str, adoption: bool
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    if adoption:
        (target / "main.py").write_text("print('owned')\n", encoding="utf-8")
    init_request = request(tmp_path, target, Interaction())
    assert init_request.global_config_path is not None
    init_request.global_config_path.write_text(
        GLOBAL.replace("[OpenCode]", f"[{harness}]"), encoding="utf-8"
    )

    result = initialize_project(init_request)

    assert result.adoption_mode is adoption
    for package in ("review-contract", "project-governance"):
        skill = target / skill_root / package / "SKILL.md"
        canonical = resource_root() / "libraries/skills" / package / "SKILL.md"
        assert skill.is_file()
        assert skill.read_bytes() == canonical.read_bytes()
        assert result.created_files.count(skill) == 1


@pytest.mark.parametrize("approve", [False, True])
def test_init_confirms_exact_reviewer_skill_replacements(
    tmp_path: Path, isolated_coordination_index: Path, approve: bool
) -> None:
    class ReplacementInteraction(Interaction):
        def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
            assert kind == "Harpia agent/skill"
            replacements.append(paths)
            return approve

    target = tmp_path / "project"
    native_skills = target / ".opencode/skills"
    review_contract = native_skills / "review-contract/SKILL.md"
    governance = native_skills / "project-governance/SKILL.md"
    unrelated = native_skills / "custom/SKILL.md"
    original = b"operator-owned content\n"
    for path in (review_contract, governance, unrelated):
        path.parent.mkdir(parents=True)
        path.write_bytes(original)
    replacements: list[tuple[Path, ...]] = []
    init_request = request(tmp_path, target, ReplacementInteraction())

    if approve:
        initialize_project(init_request)
        for path in (review_contract, governance):
            canonical = resource_root() / "libraries/skills" / path.parent.name
            assert path.read_bytes() == (canonical / "SKILL.md").read_bytes()
    else:
        with pytest.raises(InitializationError, match="replacement"):
            initialize_project(init_request)
        assert not isolated_coordination_index.exists()
        assert {path for path in target.rglob("*") if path.is_file()} == {
            review_contract,
            governance,
            unrelated,
        }
        assert review_contract.read_bytes() == original
        assert governance.read_bytes() == original
    assert len(replacements) == 1
    assert len(replacements[0]) == 2
    assert set(replacements[0]) == {review_contract, governance}
    assert unrelated.read_bytes() == original


def test_init_rejects_reviewer_skill_symlink_even_with_confirmation(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    linked_skill = target / ".opencode/skills/review-contract/SKILL.md"
    linked_skill.parent.mkdir(parents=True)
    outside = tmp_path / "operator-skill.md"
    outside.write_bytes(b"untouched\n")
    linked_skill.symlink_to(outside)

    with pytest.raises(InitializationError, match="not a regular file"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert linked_skill.is_symlink()
    assert outside.read_bytes() == b"untouched\n"
    assert not (target / ".harpia").exists()
    assert not isolated_coordination_index.exists()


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
                '  created_at: "2026-01-01T12:00:00Z"',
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


def test_claude_code_declaration_constructs_and_rejects_invalid() -> None:
    from pydantic import ValidationError

    declaration = AgentModelDeclaration(agent="Claude Code", model="sonnet")
    assert declaration.agent == "Claude Code"
    assert declaration.model == "sonnet"
    for harness in ("OpenCode", "Codex"):
        assert AgentModelDeclaration(agent=harness, model="sonnet").agent == harness

    with pytest.raises(ValidationError):
        AgentModelDeclaration(agent="Claude Code", model="son net")
    with pytest.raises(ValidationError):
        AgentModelDeclaration(agent="claude", model="sonnet")  # type: ignore[arg-type]


def test_project_config_round_trips_claude_code_declaration(tmp_path: Path) -> None:
    path = tmp_path / "project.yml"
    path.write_text(
        "schema_version: 2\n"
        "identity:\n"
        "  family_id: fam_0123456789abcdef0123456789abcdef\n"
        "  family_name: Example\n"
        "  instance_id: inst_0123456789abcdef0123456789abcdef\n"
        '  created_at: "2026-01-01T12:00:00Z"\n'
        "  derived_from_instance_id: null\n"
        "project:\n  name: Example\n  description: ''\n"
        "stack:\n  id: null\n  catalog_version: null\n"
        'harnesses: ["Claude Code"]\n'
        "libraries:\n  agents_version: null\n  skills_version: null\n"
        "agents:\n"
        '  - agent: "Claude Code"\n    model: sonnet\n'
        '  - agent: "Claude Code"\n    model: claude-model-b\n',
        encoding="utf-8",
    )

    config = load_project_config(path)

    assert config.harnesses == ["Claude Code"]
    assert [(item.agent, item.model) for item in config.agents] == [
        ("Claude Code", "sonnet"),
        ("Claude Code", "claude-model-b"),
    ]

    round_trip_path = tmp_path / "round-trip.yml"
    round_trip_path.write_text(
        yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )
    reloaded = load_project_config(round_trip_path)
    assert reloaded.harnesses == ["Claude Code"]
    assert reloaded.agents == config.agents


@pytest.mark.parametrize(
    ("supply_declaration", "expected_model"),
    [(True, "sonnet"), (False, "agent:model")],
)
def test_init_accepts_claude_code_declaration(
    tmp_path: Path,
    supply_declaration: bool,
    expected_model: str,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    global_path = tmp_path / "global.yml"
    global_path.write_text(
        GLOBAL.replace("[OpenCode]", "[Claude Code]"), encoding="utf-8"
    )
    agents = (
        [AgentModelDeclaration(agent="Claude Code", model="sonnet")]
        if supply_declaration
        else None
    )
    init_request = InitializeProjectRequest(
        project_root=target,
        agents=agents,
        global_config_path=global_path,
        interaction=Interaction(),
    )

    result = initialize_project(init_request)

    assert result.project.harnesses == ["Claude Code"]
    assert result.project.agents == [
        AgentModelDeclaration(agent="Claude Code", model=expected_model)
    ]
    loaded = load_project_config(target / ".harpia" / "project.yml")
    assert loaded.harnesses == ["Claude Code"]
    assert loaded.agents == result.project.agents
    assert (target / ".claude" / "agents" / "reviewer.md").is_file()


def test_init_rejects_public_managed_root_override() -> None:
    with pytest.raises(TypeError, match="managed_root"):
        InitializeProjectRequest(
            project_root=Path("."), managed_root=Path("/tmp/other")
        )  # type: ignore[call-arg]


def test_corrupt_coordination_index_still_succeeds_locally_as_unavailable(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    isolated_coordination_index.parent.mkdir(parents=True)
    corrupt = b"schema_version: 2\nfamilies: \xff\n"
    isolated_coordination_index.write_bytes(corrupt)

    result = initialize_project(request(tmp_path, target, Interaction()))

    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    config = load_project_config(target / ".harpia/project.yml")
    assert config.schema_version == 2
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert (target / "AGENTS.md").is_file()
    assert isolated_coordination_index.read_bytes() == corrupt
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


def test_coordination_write_failure_is_pending_without_rollback(
    tmp_path: Path,
    isolated_coordination_index: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    isolated_coordination_index.parent.mkdir(parents=True, exist_ok=True)
    isolated_coordination_index.write_text(
        "schema_version: 2\nfamilies: []\n", encoding="utf-8"
    )
    original_replace = Path.replace

    def failing_replace(self: Path, target_path: Path) -> Path:
        if self.parent == isolated_coordination_index.parent and self.name.startswith(
            "."
        ):
            raise OSError("injected coordination replace failure")
        return original_replace(self, target_path)

    monkeypatch.setattr(Path, "replace", failing_replace)

    result = initialize_project(request(tmp_path, target, Interaction()))

    assert result.coordination == "pending"
    assert result.coordination_diagnostic == "index_write_failed"
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert (target / "AGENTS.md").is_file()
    assert isolated_coordination_index.read_text(encoding="utf-8") == (
        "schema_version: 2\nfamilies: []\n"
    )


@pytest.mark.parametrize(
    "failure_path",
    [
        ".harpia/context/current_state.md",
        ".opencode/skills/review-contract/SKILL.md",
        "AGENTS.md",
    ],
)
def test_init_rolls_back_project_files_when_materialization_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure_path: str
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    module = importlib.import_module("harpia.scaffolding.writer")
    original = module._write_file

    def fail_at_target(transaction, path: Path, content: str) -> None:
        if path == target / failure_path:
            raise OSError(f"injected failure for {failure_path}")
        original(transaction, path, content)

    monkeypatch.setattr(module, "_write_file", fail_at_target)

    with pytest.raises(InitializationError, match="rolled back"):
        initialize_project(request(tmp_path, target, Interaction()))

    assert tuple(target.iterdir()) == (target / ".gitignore",)


def test_init_reports_deterministic_recovery_paths_when_rollback_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    module = importlib.import_module("harpia.scaffolding.writer")
    original_write = module._write_file
    original_remove = module._remove_created_file

    def fail_at_agents(transaction, path: Path, content: str) -> None:
        if path.name == "AGENTS.md":
            raise OSError("injected write failure")
        original_write(transaction, path, content)

    def fail_rollback(path: Path) -> None:
        if path.name == "project.yml":
            raise OSError("injected rollback failure")
        original_remove(path)

    monkeypatch.setattr(module, "_write_file", fail_at_agents)
    monkeypatch.setattr(module, "_remove_created_file", fail_rollback)

    with pytest.raises(InitializationError) as raised:
        initialize_project(request(tmp_path, target, Interaction()))

    message = str(raised.value)
    assert "Recovery paths:" in message
    assert str(target / ".harpia" / "project.yml") in message
    assert not (target / ".harpia" / "context").exists()


def test_rejecting_policy_confirmation_performs_no_writes(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")

    with pytest.raises(InitializationError, match="not explicitly confirmed"):
        initialize_project(request(tmp_path, target, Interaction(confirm=False)))

    assert not (target / ".harpia").exists()
    assert not isolated_coordination_index.exists()


def test_repositories_keep_different_policy_snapshots(
    tmp_path: Path, isolated_coordination_index: Path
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
    loaded = load_coordination_index(isolated_coordination_index)
    assert loaded.state == "ok"
    assert {family.family_name for family in loaded.index.families} == {
        "first",
        "second",
    }
    assert not (tmp_path / "managed/runtime/projects.yml").exists()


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


def test_hard_conflicts_stop_before_any_interaction(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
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
        assert not isolated_coordination_index.exists()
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
    tmp_path: Path, isolated_coordination_index: Path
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
    assert not isolated_coordination_index.exists()


def test_declined_agents_file_replacement_leaves_project_and_index_unchanged(
    tmp_path: Path, isolated_coordination_index: Path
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
    assert not isolated_coordination_index.exists()


def test_coordination_failure_keeps_confirmed_replacements_and_modes(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    from harpia.config.resources import resource_root

    clean = tmp_path / "clean"
    clean.mkdir()
    (clean / "main.py").write_text("owned source", encoding="utf-8")
    initialize_project(request(tmp_path, clean, Interaction()))
    expected_agents = (
        resource_root() / "templates" / "project" / "AGENTS.md"
    ).read_bytes()
    expected_reviewer = (clean / ".opencode/agents/reviewer.md").read_bytes()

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
    isolated_coordination_index.parent.mkdir(parents=True, exist_ok=True)
    corrupt = b"families: [broken\n"
    isolated_coordination_index.write_bytes(corrupt)

    result = initialize_project(request(tmp_path, target, Interaction()))

    assert result.coordination == "unavailable"
    assert result.coordination_diagnostic == "index_corrupt"
    assert agents.read_bytes() == expected_agents
    assert agents.stat().st_mode & 0o777 == agents_mode
    assert native.read_bytes() == expected_reviewer
    assert native.stat().st_mode & 0o777 == native_mode
    assert unrelated.read_bytes() == b'{"keep": true}'
    assert (target / "main.py").read_text(encoding="utf-8") == "owned source"
    config = load_project_config(target / ".harpia/project.yml")
    assert config.identity.derived_from_instance_id is None
    assert not hasattr(config.identity, "instance_role")
    assert isolated_coordination_index.read_bytes() == corrupt


def test_init_rejects_confirmed_harness_replacement_through_symlink_parent(
    tmp_path: Path, isolated_coordination_index: Path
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
    assert not isolated_coordination_index.exists()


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
        lambda: SimpleNamespace(
            harness=SimpleNamespace(
                detected=["OpenCode"],
                compatible=["OpenCode"],
                registered=["OpenCode"],
                model_preferences=[],
            )
        ),
    )
    monkeypatch.setattr(
        module,
        "coordination_index_path",
        lambda: tmp_path / "coordination-index.yml",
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
        ImplementStackRequest(
            target,
            ApprovedStackPlan(technology_ids=("python",)),
            ("backend-developer",),
        )
    )

    after = load_project_config(target / ".harpia/project.yml")
    inventory = {item.agent_id: item for item in after.agent_inventory}
    assert initial_agent in inventory
    assert inventory[initial_agent] == next(
        item for item in before.agent_inventory if item.agent_id == initial_agent
    )
    assert "backend-developer" in inventory
    assert "python" in inventory["backend-developer"].required_skill_ids
    assert "python" not in inventory["reviewer"].required_skill_ids


def test_init_derives_instance_when_known_family_confirmed(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for target in (first, second):
        target.mkdir()
        (target / ".gitignore").write_text("", encoding="utf-8")

    first_result = initialize_project(request(tmp_path, first, Interaction("demo")))
    first_identity = first_result.project.identity

    interaction = Interaction("demo", derived=True)
    result = initialize_project(request(tmp_path, second, interaction))

    assert interaction.events[1] == "derived-confirmation"
    assert interaction.derived_questions == [("demo", str(first.resolve()), 1)]
    identity = result.project.identity
    assert identity.family_id == first_identity.family_id
    assert identity.instance_id != first_identity.instance_id
    assert not hasattr(identity, "instance_role")
    assert identity.derived_from_instance_id == first_identity.instance_id
    assert identity.family_name == "demo"
    config = load_project_config(second / ".harpia/project.yml")
    assert config.identity == identity
    assert (second / ".harpia/context/index.md").is_file()
    assert result.coordination == "registered"
    assert result.coordination_diagnostic is None
    loaded = load_coordination_index(isolated_coordination_index)
    assert len(loaded.index.families) == 1
    family = loaded.index.families[0]
    assert not hasattr(family, "master_instance_id")
    assert {entry.instance_id for entry in family.instances} == {
        first_identity.instance_id,
        identity.instance_id,
    }
    derived_entry = next(
        entry for entry in family.instances if entry.instance_id == identity.instance_id
    )
    assert derived_entry.derived_from_instance_id == first_identity.instance_id
    assert derived_entry.created_at == identity.created_at


def test_init_declined_derivation_fails_before_writes_and_keeps_index(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for target in (first, second):
        target.mkdir()
        (target / ".gitignore").write_text("", encoding="utf-8")
    initialize_project(request(tmp_path, first, Interaction("demo")))
    before = isolated_coordination_index.read_bytes()

    with pytest.raises(InitializationError, match="derived"):
        initialize_project(
            request(tmp_path, second, Interaction("demo", derived=False))
        )

    assert not (second / ".harpia").exists()
    assert not (second / "AGENTS.md").exists()
    assert isolated_coordination_index.read_bytes() == before


def test_init_multiple_same_name_families_fails_before_writes(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    index_path = isolated_coordination_index
    index_path.parent.mkdir(parents=True)
    index = CoordinationIndex(
        schema_version=2,
        families=[
            CoordinationFamily(
                family_id="fam_" + "a" * 32,
                family_name="demo",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "a" * 32,
                        created_at="2026-01-01T12:00:00Z",
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "a").resolve()),
                    )
                ],
            ),
            CoordinationFamily(
                family_id="fam_" + "b" * 32,
                family_name="demo",
                instances=[
                    CoordinationInstance(
                        instance_id="inst_" + "b" * 32,
                        created_at="2026-01-01T12:00:00Z",
                        derived_from_instance_id=None,
                        locator=str((tmp_path / "b").resolve()),
                    )
                ],
            ),
        ],
    )
    index_path.write_text(
        yaml.safe_dump(index.model_dump(mode="json"), sort_keys=False),
        encoding="utf-8",
    )
    before = index_path.read_bytes()
    interaction = Interaction("demo", derived=True)

    with pytest.raises(InitializationError, match="multiple") as raised:
        initialize_project(request(tmp_path, target, interaction))

    message = str(raised.value)
    assert "2" in message
    assert "Nothing was written" in message
    assert "different repository name" in message
    assert "derived-confirmation" not in interaction.events
    assert not (target / ".harpia").exists()
    assert index_path.read_bytes() == before


def test_init_name_differing_only_by_case_creates_new_family(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for target in (first, second):
        target.mkdir()
        (target / ".gitignore").write_text("", encoding="utf-8")
    first_result = initialize_project(request(tmp_path, first, Interaction("demo")))

    interaction = Interaction("Demo", derived=True)
    result = initialize_project(request(tmp_path, second, interaction))

    assert "derived-confirmation" not in interaction.events
    assert result.project.identity.family_id != first_result.project.identity.family_id
    assert result.project.identity.derived_from_instance_id is None
    assert not hasattr(result.project.identity, "instance_role")
    assert result.project.identity.family_name == "Demo"
    loaded = load_coordination_index(isolated_coordination_index)
    assert {family.family_name for family in loaded.index.families} == {
        "demo",
        "Demo",
    }


def test_init_without_interaction_fails_before_writes_when_derivation_required(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    _seed_family(
        isolated_coordination_index,
        CoordinationFamily(
            family_id="fam_" + "a" * 32,
            family_name="demo",
            instances=[
                CoordinationInstance(
                    instance_id="inst_" + "a" * 32,
                    created_at="2026-01-01T12:00:00Z",
                    derived_from_instance_id=None,
                    locator=str((tmp_path / "root").resolve()),
                )
            ],
        ),
    )
    before = isolated_coordination_index.read_bytes()
    global_path = tmp_path / "global.yml"
    global_path.write_text(GLOBAL, encoding="utf-8")

    with pytest.raises(InitializationError, match="derivation confirmation") as raised:
        initialize_project(
            InitializeProjectRequest(
                project_root=target,
                repository_name="demo",
                global_config_path=global_path,
            )
        )

    assert "confirm_derived_instance" in str(raised.value)

    assert not (target / ".harpia").exists()
    assert isolated_coordination_index.read_bytes() == before


def test_init_derived_from_picks_newest_known_instance(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    smallest = "inst_" + "1" * 32
    larger = "inst_" + "9" * 32
    _seed_family(
        isolated_coordination_index,
        CoordinationFamily(
            family_id="fam_" + "a" * 32,
            family_name="demo",
            instances=[
                CoordinationInstance(
                    instance_id=larger,
                    created_at="2026-01-02T12:00:00Z",
                    derived_from_instance_id=smallest,
                    locator=str((tmp_path / "larger").resolve()),
                ),
                CoordinationInstance(
                    instance_id=smallest,
                    created_at="2026-01-01T12:00:00Z",
                    derived_from_instance_id=None,
                    locator=str((tmp_path / "smaller").resolve()),
                ),
            ],
        ),
    )

    interaction = Interaction("demo", derived=True)
    result = initialize_project(request(tmp_path, target, interaction))

    # The newest known instance (largest created_at) is the parent, and
    # its locator is the one named in the derivation question.
    assert interaction.derived_questions == [
        ("demo", str((tmp_path / "larger").resolve()), 2)
    ]
    assert result.project.identity.family_id == "fam_" + "a" * 32
    assert not hasattr(result.project.identity, "instance_role")
    assert result.project.identity.derived_from_instance_id == larger


def test_init_derived_from_tie_breaks_to_greatest_instance_id(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    smaller = "inst_" + "a" * 32
    greater = "inst_" + "b" * 32
    tied_created_at = "2026-01-01T12:00:00Z"
    _seed_family(
        isolated_coordination_index,
        CoordinationFamily(
            family_id="fam_" + "a" * 32,
            family_name="demo",
            instances=[
                CoordinationInstance(
                    instance_id=greater,
                    created_at=tied_created_at,
                    derived_from_instance_id=smaller,
                    locator=str((tmp_path / "greater").resolve()),
                ),
                CoordinationInstance(
                    instance_id=smaller,
                    created_at=tied_created_at,
                    derived_from_instance_id=None,
                    locator=str((tmp_path / "smaller").resolve()),
                ),
            ],
        ),
    )

    interaction = Interaction("demo", derived=True)
    result = initialize_project(request(tmp_path, target, interaction))

    # Equal created_at: the greatest instance_id is the parent, and its
    # locator is the one named in the derivation question.
    assert interaction.derived_questions == [
        ("demo", str((tmp_path / "greater").resolve()), 2)
    ]
    assert result.project.identity.derived_from_instance_id == greater


def test_init_empty_family_fails_before_writes_without_asking(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    _seed_family(
        isolated_coordination_index,
        CoordinationFamily(
            family_id="fam_" + "a" * 32,
            family_name="demo",
            instances=[],
        ),
    )
    before = isolated_coordination_index.read_bytes()
    interaction = Interaction("demo", derived=True)

    with pytest.raises(InitializationError, match="no known instance") as raised:
        initialize_project(request(tmp_path, target, interaction))

    message = str(raised.value)
    assert "1" in message
    assert "Nothing was written" in message
    assert "different repository name" in message
    assert "derived-confirmation" not in interaction.events
    assert interaction.derived_questions == []
    assert not (target / ".harpia").exists()
    assert not (target / "AGENTS.md").exists()
    assert isolated_coordination_index.read_bytes() == before


def test_init_leaves_pre_seeded_legacy_registry_byte_untouched(
    tmp_path: Path, isolated_coordination_index: Path
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    (target / ".gitignore").write_text("", encoding="utf-8")
    legacy = tmp_path / "managed" / "runtime" / "projects.yml"
    legacy.parent.mkdir(parents=True)
    seeded = b"projects:\n  - name: legacy-seed\n    address: /somewhere/legacy\n"
    legacy.write_bytes(seeded)

    result = initialize_project(request(tmp_path, target, Interaction()))

    assert result.coordination == "registered"
    assert legacy.read_bytes() == seeded


class _SystemOneBoundaryInteraction:
    def __init__(self, configure: bool) -> None:
        self.configure = configure
        self.informed: list[str] = []

    def confirm_system_one(self, message: str) -> bool:
        del message
        return self.configure

    def choose(self, message: str, options: tuple[str, ...]) -> str:
        del message
        return options[0]

    def confirm(self, message: str) -> bool:
        del message
        return False

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        return "model"

    def inform(self, message: str) -> None:
        self.informed.append(message)

    def read_secret(self, prompt: str) -> str:
        del prompt
        return "credential"


def _selection_config(registered: list[str], provider: str = "ollaya") -> object:
    return type(
        "Config",
        (),
        {
            "harness": type(
                "Harness",
                (),
                {
                    "detected": ["OpenCode", "Codex"],
                    "compatible": ["OpenCode", "Codex"],
                    "registered": registered,
                    "model_preferences": [],
                },
            )(),
            "decider": type("Decider", (), {"provider": provider})(),
        },
    )()


def test_registered_harness_selection_reports_non_operational_state() -> None:
    class SelectionInteraction:
        def __init__(self) -> None:
            self.messages: list[str] = []

        def inform(self, message: str) -> None:
            self.messages.append(message)

        def choose_harness(self, harnesses: tuple[str, ...]) -> str:
            assert harnesses == ("OpenCode", "Codex")
            return "Codex"

    interaction = SelectionInteraction()
    selected = select_registered_harness(
        _selection_config(["OpenCode", "Codex"]), interaction
    )
    assert selected.harness == "Codex"
    assert selected.registered == ("OpenCode", "Codex")

    informational = SelectionInteraction()
    select_registered_harness(_selection_config(["Codex"]), informational)
    assert "informational only" in informational.messages[0]
    assert selected_project_harness(["OpenCode"]) == "OpenCode"

    with pytest.raises(HarnessSelectionError, match="Detected: OpenCode, Codex"):
        select_registered_harness(_selection_config([]), interaction)


def test_system_one_factoryless_interaction_and_no_branch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import harpia.engine.use_cases.harness_selection as module

    calls = []
    monkeypatch.setattr(module, "set_system_one", lambda request: calls.append(request))

    yes = _SystemOneBoundaryInteraction(True)
    config = _selection_config(["OpenCode"], provider="undecided")
    configure_undecided_system_one(config, None, yes)
    assert calls[-1].provider is None
    assert calls[-1].interaction is yes

    no = _SystemOneBoundaryInteraction(False)
    configure_undecided_system_one(config, None, no)
    assert calls[-1].provider == "none"
    assert any("systemone set" in message for message in no.informed)

    decided = _selection_config(["OpenCode"], provider="none")
    before = len(calls)
    configure_undecided_system_one(decided, None, no)
    assert len(calls) == before


def test_system_one_unexpected_failure_is_sanitized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import harpia.engine.use_cases.harness_selection as module

    monkeypatch.setattr(
        module,
        "set_system_one",
        lambda request: (_ for _ in ()).throw(OSError("/secret/path")),
    )
    with pytest.raises(
        HarnessSelectionError, match="System One setup failed"
    ) as exc_info:
        configure_undecided_system_one(
            _selection_config(["OpenCode"], provider="undecided"),
            None,
            _SystemOneBoundaryInteraction(True),
        )
    assert "/secret/path" not in str(exc_info.value)


def test_terminal_interactions_retry_invalid_harness_and_model(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from harpia.adapters.cli.commands.project_lifecycle.interactions import (
        TerminalInitInteraction,
    )

    answers = iter(["bad", "9", "2", "bad model", "valid-model", ""])
    monkeypatch.setattr(
        "harpia.adapters.cli.commands.project_lifecycle.interactions.typer.prompt",
        lambda *args, **kwargs: next(answers),
    )
    interaction = TerminalInitInteraction()
    assert interaction.choose_harness(("OpenCode", "Codex")) == "Codex"
    selected = interaction.choose_agents("Codex", [])
    assert [item.model for item in selected] == ["valid-model"]
    output = capsys.readouterr().out
    assert "Invalid harness selection" in output
    assert "Invalid project-local model" in output


def test_init_with_no_registered_harness_fails_before_project_writes(
    tmp_path: Path,
) -> None:
    target = tmp_path / "project"
    target.mkdir()
    global_path = tmp_path / "global.yml"
    global_path.write_text(
        GLOBAL.replace("registered: [OpenCode]", "registered: []"),
        encoding="utf-8",
    )
    interaction = Interaction()
    with pytest.raises(InitializationError, match="No registered harness"):
        initialize_project(
            InitializeProjectRequest(
                target, global_config_path=global_path, interaction=interaction
            )
        )
    assert not (target / ".harpia").exists()
