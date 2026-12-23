"""The shared use case for initializing an initial Harpia project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NoReturn

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    PlannerMaterialization,
    ReviewerMaterialization,
    plan_adopter_materialization,
    plan_context_reviewer_materialization,
    plan_planner_materialization,
    plan_reviewer_materialization,
)
from harpia.config.coordination_index import (
    CoordinationState,
    RegistrationDiagnostic,
    coordination_outcome,
    families_by_display_name,
    load_coordination_index,
    newest_instance_id,
    register_or_reconcile_local_instance,
)
from harpia.config.global_config import (
    GlobalConfig,
    GlobalConfigError,
    HarnessName,
    load_global_config,
)
from harpia.config.paths import coordination_index_path
from harpia.config.project_config import (
    AgentModelDeclaration,
    AgentSkillInventory,
    DockerPolicy,
    GitPolicy,
    LibraryVersions,
    Permission,
    ProjectConfig,
    ProjectInfo,
    ProjectPolicy,
    StackSelection,
    create_project_identity,
    load_project_config,
)
from harpia.config.project_origin import LocalInstance
from harpia.config.resources import resource_root
from harpia.engine.requests import (
    InitializeProjectRequest,
    InitInteraction,
    SystemOneInteraction,
)
from harpia.engine.use_cases.harness_selection import (
    HarnessSelectionError,
    configure_undecided_system_one,
    select_registered_harness,
)
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)

CoordinationDiagnostic = RegistrationDiagnostic | Literal["locator_healed"]

SUPPORTED_HARNESS_DIRECTORIES = frozenset({".opencode", ".claude", ".codex"})
APPROVED_STARTER_FILES = frozenset({".gitignore", "AGENTS.md"})


@dataclass(frozen=True)
class InitializeProjectResult:
    project: ProjectConfig
    address: str
    coordination: CoordinationState
    coordination_diagnostic: CoordinationDiagnostic | None
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...] = ()
    adoption_mode: bool = False
    locator_healed: bool = False
    previous_derived_from_instance_id: str | None = None
    new_derived_from_instance_id: str | None = None


class InitializationError(ValueError):
    """Raised when initialization cannot safely be completed."""


class InitializationConflict(InitializationError):
    """Raised when the target already contains Harpia state or a conflict."""


class _MissingInteraction:
    def _fail(self) -> NoReturn:
        raise InitializationError("Initialization interaction is required.")

    def ask_repository_name(self) -> str:
        self._fail()
        return ""

    def choose_filesystem_outside_read_policy(self) -> Permission:
        self._fail()
        return ""

    def choose_filesystem_outside_write_policy(self) -> Permission:
        self._fail()
        return ""

    def choose_git_policy(self) -> GitPolicy:
        self._fail()
        return GitPolicy()

    def choose_docker_policy(self) -> DockerPolicy:
        self._fail()
        return DockerPolicy()

    def choose_network_policy(self) -> Literal["allow", "approve", "deny"]:
        self._fail()
        return "allow"

    def choose_secrets_policy(self) -> Permission:
        self._fail()
        return "allow"

    def confirm_policy(self, policy: ProjectPolicy) -> bool:
        del policy
        self._fail()
        return False

    def confirm_derived_instance(
        self, family_name: str, parent_locator: str | None, known_instances: int
    ) -> bool:
        del family_name, parent_locator, known_instances
        raise InitializationError(
            "Initialization interaction is required: the derivation "
            "confirmation (confirm_derived_instance) is not available."
        )
        return False

    def inform(self, message: str) -> None:
        del message

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool:
        del degradations
        return False

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool:
        del kind, paths
        self._fail()
        return False

    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName:
        self._fail()
        return harnesses[0]

    def confirm_system_one(self, message: str) -> bool:
        del message
        self._fail()
        return False

    def system_one_interaction(self) -> SystemOneInteraction:
        self._fail()

    def choose_agents(
        self, harness: HarnessName, configured_models: list[str]
    ) -> list[AgentModelDeclaration]:
        return [
            AgentModelDeclaration(agent=harness, model=model)
            for model in configured_models[:2]
        ]


def _starter_file(name: str) -> bool:
    upper = name.upper()
    return upper.startswith("README") or upper.startswith("LICENSE")


def _is_approved_starter_entry(entry: Path) -> bool:
    name = entry.name
    if name in APPROVED_STARTER_FILES or _starter_file(name):
        return entry.is_file() and not entry.is_symlink()
    if name == ".git":
        return (entry.is_dir() or entry.is_file()) and not entry.is_symlink()
    if name in SUPPORTED_HARNESS_DIRECTORIES:
        return entry.is_dir() and not entry.is_symlink()
    return False


def _check_initial_project(root: Path) -> bool:
    marker = root / ".harpia" / "project.yml"
    if marker.is_file():
        try:
            load_project_config(marker)
        except Exception as exc:
            raise InitializationConflict(
                f"A Harpia project already exists but is invalid: {marker}"
            ) from exc
        raise InitializationConflict(f"Harpia project already initialized: {root}")
    if (root / ".harpia").exists() or (root / ".harpia").is_symlink():
        raise InitializationConflict(
            "Initialization stopped: existing .harpia content is not an "
            f"initial project: {root}"
        )
    if (root / "CLAUDE.md").exists() or (root / "CLAUDE.md").is_symlink():
        raise InitializationConflict("Initialization stopped: root CLAUDE.md exists.")
    return any(not _is_approved_starter_entry(entry) for entry in root.iterdir())


def _context_sources() -> tuple[tuple[str, str], ...]:
    context_root = resource_root() / "templates" / "project" / ".harpia" / "context"
    names = (
        "index.md",
        "current_state.md",
        "architecture.md",
        "modules.md",
        "decisions.md",
        "objectives.md",
    )
    try:
        return tuple(
            (name, (context_root / name).read_text(encoding="utf-8")) for name in names
        )
    except OSError as exc:
        raise InitializationError(
            "Harpia project context templates are unavailable."
        ) from exc


def _task_sources() -> tuple[tuple[Path, str], ...]:
    task_root = resource_root() / "templates" / "project" / ".harpia" / "tasks"
    paths = (
        Path("README.md"),
        Path("current.template.md"),
        Path("future") / "README.md",
        Path("backlog") / "README.md",
        Path("past") / "README.md",
    )
    try:
        return tuple(
            (path, (task_root / path).read_text(encoding="utf-8")) for path in paths
        )
    except OSError as exc:
        raise InitializationError(
            "Harpia project task templates are unavailable."
        ) from exc


def _agents(
    harness: HarnessName,
    global_config: GlobalConfig,
    request: InitializeProjectRequest,
    interaction: InitInteraction,
) -> list[AgentModelDeclaration]:
    configured = list(global_config.harness.model_preferences[:2])
    interaction.inform(
        "Choose project-local models; global model preferences are suggestions only."
    )
    if request.agents is not None:
        selected = request.agents
    else:
        # Interactive init always collects a local snapshot, including when the
        # installation has no global model preferences.
        try:
            selected = interaction.choose_agents(harness, configured)
        except (EOFError, StopIteration) as exc:
            raise InitializationError(
                "Project-local model selection was cancelled."
            ) from exc
        except ValueError as exc:
            raise InitializationError(
                "Invalid project-local model; enter a non-empty identifier "
                "without whitespace."
            ) from exc
    if not 0 <= len(selected) <= 2:
        raise InitializationError(
            "Initialization allows zero, one, or two project agents."
        )
    for declaration in selected:
        if declaration.agent != harness:
            raise InitializationError(
                "Project agent names must exactly match the selected harness."
            )
    return selected


def _plan_initial_reviewers(
    root: Path,
    harness: str,
    config: ProjectConfig,
    installation_models: tuple[str, ...],
    *,
    replacement_targets: tuple[Path, ...] = (),
) -> ReviewerMaterialization:
    return plan_reviewer_materialization(
        root,
        harness,
        tuple(declaration.model for declaration in config.agents),
        installation_models,
        replace_targets=replacement_targets,
        include_required_skills=True,
        project_policy=config.policy,
    )


def _write_new_project_files(
    root: Path,
    config: ProjectConfig,
    context: tuple[tuple[str, str], ...],
    harness: str,
    installation_models: tuple[str, ...],
    adoption_mode: bool,
    replacement_targets: tuple[Path, ...],
    replace_agents_file: bool,
) -> tuple[ProjectWriteTransaction, tuple[Path, ...]]:
    metadata_root = root / ".harpia"
    files = [
        ProjectFile(
            metadata_root / "project.yml",
            yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False),
        )
    ]
    context_root = metadata_root / "context"
    files.extend(ProjectFile(context_root / name, content) for name, content in context)
    tasks_root = metadata_root / "tasks"
    files.extend(
        ProjectFile(tasks_root / relative_path, content)
        for relative_path, content in _task_sources()
    )
    # Onboarding-agent materialization is part of the same bounded transaction.
    # Exact confirmed native targets may be replaced; all other existing
    # targets are preserved.
    if adoption_mode:
        onboarding_plan: PlannerMaterialization | ReviewerMaterialization = (
            plan_adopter_materialization(
                root,
                harness,
                replace_targets=replacement_targets,
                primary=True,
                project_policy=config.policy,
            )
        )
    else:
        onboarding_plan = plan_planner_materialization(
            root,
            harness,
            config.policy or ProjectPolicy.free_with_git_restrictions(),
            replace_targets=replacement_targets,
            primary=True,
            include_discovery_skill=True,
        )
    planned_agents: list[ProjectFile] = []
    seen_paths: set[Path] = set()

    def add_unique(items: tuple[ProjectFile, ...]) -> None:
        for item in items:
            if item.path not in seen_paths:
                planned_agents.append(item)
                seen_paths.add(item.path)

    add_unique(onboarding_plan.files)
    reviewer_plan = _plan_initial_reviewers(
        root,
        harness,
        config,
        installation_models,
        replacement_targets=replacement_targets,
    )
    add_unique(reviewer_plan.files)
    context_reviewer_plan = plan_context_reviewer_materialization(
        root,
        harness,
        replace_targets=replacement_targets,
        project_policy=config.policy,
    )
    add_unique(context_reviewer_plan.files)
    files.extend(planned_agents)
    agents_path = root / "AGENTS.md"
    if not agents_path.exists() or replace_agents_file:
        try:
            content = (
                resource_root() / "templates" / "project" / "AGENTS.md"
            ).read_text(encoding="utf-8")
        except OSError as exc:
            raise InitializationError(
                "Harpia project templates are unavailable."
            ) from exc
        files.append(
            ProjectFile(agents_path, content, replace_existing=replace_agents_file)
        )
    return (
        write_project_files(ProjectWritePlan(root, tuple(files))),
        onboarding_plan.preserved
        + reviewer_plan.preserved
        + context_reviewer_plan.preserved,
    )


def _interaction_policy(interaction: InitInteraction) -> ProjectPolicy:
    """Collect one typed answer for each approved semantic capability group."""

    try:
        return ProjectPolicy(
            preset="free-with-git-restrictions",
            # Repository filesystem, shell, Git inspection, Docker safety values,
            # secrets, and direct installation access are fixed policy values.
            filesystem_outside_read=interaction.choose_filesystem_outside_read_policy(),
            filesystem_outside_write=interaction.choose_filesystem_outside_write_policy(),
            git=interaction.choose_git_policy(),
            docker=interaction.choose_docker_policy(),
            network=interaction.choose_network_policy(),
        )
    except ValueError as exc:
        raise InitializationError(f"Invalid project policy choice: {exc}") from exc


def initialize_project(request: InitializeProjectRequest) -> InitializeProjectResult:
    """Validate, materialize, and register one initial project."""

    root = request.project_root.expanduser().resolve()
    if not root.is_dir():
        raise InitializationError(f"Project target is not a directory: {root}")
    interaction: InitInteraction = request.interaction or _MissingInteraction()

    adoption_mode = _check_initial_project(root)
    if any((root / name).is_dir() for name in SUPPORTED_HARNESS_DIRECTORIES):
        interaction.inform(
            "A supported native harness directory exists; exact Harpia targets "
            "may be replaced after confirmation."
        )

    # Hard conflicts are validated before the first interaction.
    name = request.repository_name or interaction.ask_repository_name()
    name = name.strip()
    if not name:
        raise InitializationError("Repository name must not be blank.")

    index_path = coordination_index_path()
    loaded = load_coordination_index(index_path)
    known_families = (
        ()
        if loaded.state == "unavailable"
        else families_by_display_name(loaded.index, name)
    )
    derived_identity: tuple[str, str] | None = None
    if len(known_families) > 1:
        raise InitializationError(
            f"Refusing to pick silently among multiple project families named "
            f"'{name}': {len(known_families)} matching families. Nothing was "
            "written. Choose a different repository name, or repair the "
            "coordination index so only one family uses this name, then retry."
        )
    if len(known_families) == 1:
        family = known_families[0]
        if not family.instances:
            raise InitializationError(
                f"Known family '{name}' has no known instance to derive from "
                f"(1 matching family). Nothing was written. Remove or repair "
                "the empty family in the coordination index, or choose a "
                "different repository name, then retry."
            )
        parent_id = newest_instance_id(family)
        parent_locator = next(
            entry.locator
            for entry in family.instances
            if entry.instance_id == parent_id
        )
        confirm_derived = getattr(interaction, "confirm_derived_instance", None)
        if not callable(confirm_derived):
            raise InitializationError(
                "Initialization interaction is required: the derivation "
                "confirmation (confirm_derived_instance) is not available."
            )
        if not confirm_derived(name, parent_locator, len(family.instances)):
            raise InitializationError(
                f"Derived instance of family '{name}' was declined; the "
                "derived instance was not created and nothing was written."
            )
        derived_identity = (family.family_id, parent_id)

    try:
        global_config = load_global_config(request.global_config_path)
    except GlobalConfigError as exc:
        raise InitializationError(str(exc)) from exc
    try:
        selection = select_registered_harness(global_config, interaction)
        configure_undecided_system_one(
            global_config, request.global_config_path, interaction
        )
    except HarnessSelectionError as exc:
        raise InitializationError(str(exc)) from exc
    harness = selection.harness
    preset = request.policy
    if preset is None:
        preset = _interaction_policy(interaction)
    if preset.preset != "free-with-git-restrictions":
        raise InitializationError(f"Unsupported project policy preset: {preset.preset}")
    if not interaction.confirm_policy(preset):
        raise InitializationError("Project policy was not explicitly confirmed.")

    selected_agents = _agents(harness, global_config, request, interaction)
    address = str(root)
    initial_agent_ids = [
        "adopter" if adoption_mode else "planner",
        "reviewer",
        "reviewer-2",
        "context-reviewer",
    ]
    agent_loader = AgentLoader(resource_root())
    initial_inventory = [
        AgentSkillInventory(
            agent_id=agent_id,
            generation_profile=(
                "onboarding" if agent_id in {"planner", "adopter"} else "standard"
            ),
            required_skill_ids=(
                ["project-discovery"]
                if agent_id == "planner"
                else list(agent_loader.load(agent_id).metadata.skills)
            ),
        )
        for agent_id in initial_agent_ids
    ]
    if derived_identity is not None:
        derived_family_id, derived_from = derived_identity
        identity = create_project_identity(
            name,
            family_id=derived_family_id,
            derived_from_instance_id=derived_from,
        )
    else:
        identity = create_project_identity(name)
    config = ProjectConfig(
        schema_version=2,
        identity=identity,
        project=ProjectInfo(name=name),
        stack=StackSelection(id=None, catalog_version=None),
        harnesses=[harness],
        libraries=LibraryVersions(agents_version=None, skills_version=None),
        policy=preset,
        agents=selected_agents,
        agent_inventory=initial_inventory,
    )
    installation_models = tuple(global_config.harness.model_preferences)
    try:
        if adoption_mode:
            onboarding_plan: PlannerMaterialization | ReviewerMaterialization = (
                plan_adopter_materialization(root, harness, primary=True)
            )
        else:
            onboarding_plan = plan_planner_materialization(
                root,
                harness,
                preset,
                primary=True,
                include_discovery_skill=True,
            )
        all_initial_degradations = onboarding_plan.degradations
        if all_initial_degradations:
            confirm = getattr(interaction, "confirm_degradations", None)
            if not callable(confirm) or not confirm(all_initial_degradations):
                raise InitializationError(
                    "Onboarding agent policy degradation was not explicitly confirmed."
                )
        replacement_targets: tuple[Path, ...] = ()
        if (root / "AGENTS.md").exists() or (root / "AGENTS.md").is_symlink():
            if not interaction.confirm_replacement("AGENTS.md", (root / "AGENTS.md",)):
                raise InitializationError("AGENTS.md replacement was not confirmed.")
            replace_agents_file = True
        else:
            replace_agents_file = False
        collisions_list: list[Path] = []
        collisions_list.extend(onboarding_plan.preserved)
        collisions_list.extend(
            _plan_initial_reviewers(
                root, harness, config, installation_models
            ).preserved
        )
        context_reviewer_plan = plan_context_reviewer_materialization(root, harness)
        agent_permission_degradations = tuple(
            dict.fromkeys(
                (
                    *onboarding_plan.degradations,
                    *context_reviewer_plan.degradations,
                )
            )
        )
        for degradation in agent_permission_degradations:
            interaction.inform(
                "Best-effort agent filesystem boundary: "
                f"{degradation}. The selected harness does not enforce this "
                "per-agent path restriction natively."
            )
        collisions_list.extend(context_reviewer_plan.preserved)
        collisions = tuple(dict.fromkeys(collisions_list))
        if collisions:
            interaction.inform(
                "Exact Harpia agent/skill targets selected for replacement: "
                + ", ".join(map(str, collisions))
            )
            if not interaction.confirm_replacement("Harpia agent/skill", collisions):
                raise InitializationError(
                    "Harpia agent/skill replacement was not confirmed."
                )
            replacement_targets = collisions
        transaction, preserved = _write_new_project_files(
            root,
            config,
            _context_sources(),
            harness,
            installation_models,
            adoption_mode,
            replacement_targets,
            replace_agents_file,
        )
    except (ProjectWriteError, ValueError) as exc:
        raise InitializationError(str(exc)) from exc
    created = transaction.created_files
    # Best-effort central coordination: the local transaction has committed,
    # so no registration outcome may roll back the generated project files.
    registration = register_or_reconcile_local_instance(
        index_path, LocalInstance(root, config)
    )
    coordination, mapped_diagnostic = coordination_outcome(registration)
    coordination_diagnostic: CoordinationDiagnostic | None = mapped_diagnostic
    locator_healed = registration.outcome == "locator_healed"
    if locator_healed and coordination_diagnostic is None:
        coordination_diagnostic = "locator_healed"
    return InitializeProjectResult(
        project=config,
        address=address,
        coordination=coordination,
        coordination_diagnostic=coordination_diagnostic,
        created_files=created,
        preserved_files=preserved,
        adoption_mode=adoption_mode,
        locator_healed=locator_healed,
        previous_derived_from_instance_id=(
            registration.previous_derived_from_instance_id
        ),
        new_derived_from_instance_id=registration.new_derived_from_instance_id,
    )


__all__ = [
    "InitializationConflict",
    "InitializationError",
    "InitInteraction",
    "InitializeProjectRequest",
    "InitializeProjectResult",
    "initialize_project",
]
