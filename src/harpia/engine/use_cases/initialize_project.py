"""The shared use case for initializing an initial Harpia project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NoReturn

import yaml

from harpia.agents.loader import AgentLoader
from harpia.agents.materialization import (
    CANONICAL_PROJECT_AGENT_IDS,
    PlannerMaterialization,
    ReviewerMaterialization,
    plan_adopter_materialization,
    plan_canonical_agent_materialization,
    plan_context_reviewer_materialization,
    plan_planner_materialization,
    plan_reviewer_materialization,
)
from harpia.config.global_config import (
    GlobalConfig,
    GlobalConfigError,
    load_global_config,
)
from harpia.config.paths import managed_installation_path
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
    load_project_config,
)
from harpia.config.project_registry import (
    ProjectRegistryError,
    RegisteredProject,
    load_registry,
    register_project,
    registry_path,
)
from harpia.config.resources import resource_root
from harpia.engine.requests import InitializeProjectRequest, InitInteraction
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    ProjectWriteTransaction,
    write_project_files,
)

SUPPORTED_HARNESS_DIRECTORIES = frozenset({".opencode", ".claude", ".codex"})
APPROVED_STARTER_FILES = frozenset({".gitignore", "AGENTS.md"})


@dataclass(frozen=True)
class InitializeProjectResult:
    project: ProjectConfig
    address: str
    registered: bool
    created_files: tuple[Path, ...]
    preserved_files: tuple[Path, ...] = ()
    adoption_mode: bool = False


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

    def choose_secrets_policy(self) -> Literal["deny"]:
        self._fail()
        return "deny"

    def confirm_policy(self, policy: ProjectPolicy) -> bool:
        del policy
        self._fail()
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

    def choose_agents(
        self, harness: str, configured_models: list[str]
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
    global_config: GlobalConfig,
    request: InitializeProjectRequest,
    interaction: InitInteraction,
) -> list[AgentModelDeclaration]:
    configured = list(global_config.harness.model_preferences)
    if len(configured) > 2:
        raise InitializationError(
            "The installed configuration declares more than two agents."
        )
    interaction.inform(
        "Two configured agents can improve project performance; "
        "project choices are a local snapshot."
    )
    if request.agents is not None:
        selected = request.agents
    elif configured:
        selected = interaction.choose_agents(global_config.harness.name, configured)
    else:
        selected = []
    if not 0 <= len(selected) <= 2:
        raise InitializationError(
            "Initialization allows zero, one, or two project agents."
        )
    for declaration in selected:
        if declaration.agent != global_config.harness.name:
            raise InitializationError(
                "Project agent names must exactly match the selected harness."
            )
    return selected


def _write_new_project_files(
    root: Path,
    config: ProjectConfig,
    context: tuple[tuple[str, str], ...],
    harness: str,
    project_models: tuple[str, ...],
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
    canonical_plans = plan_canonical_agent_materialization(
        root,
        harness,
        replace_targets=replacement_targets,
        project_policy=config.policy,
    )
    for plan in canonical_plans:
        add_unique(plan.files)
    reviewer_plan = plan_reviewer_materialization(
        root,
        harness,
        project_models,
        installation_models,
        replace_targets=replacement_targets,
        project_policy=config.policy,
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
        + tuple(path for plan in canonical_plans for path in plan.preserved)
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

    try:
        global_config = load_global_config(request.global_config_path)
    except GlobalConfigError as exc:
        raise InitializationError(str(exc)) from exc
    preset = request.policy
    if preset is None:
        preset = _interaction_policy(interaction)
    if preset.preset != "free-with-git-restrictions":
        raise InitializationError(f"Unsupported project policy preset: {preset.preset}")
    if not interaction.confirm_policy(preset):
        raise InitializationError("Project policy was not explicitly confirmed.")

    selected_agents = _agents(global_config, request, interaction)
    address = str(root)
    initial_agent_ids = [
        "adopter" if adoption_mode else "planner",
        *CANONICAL_PROJECT_AGENT_IDS,
        "reviewer",
        "reviewer-2",
        "context-reviewer",
    ]
    agent_loader = AgentLoader(resource_root())
    initial_inventory = [
        AgentSkillInventory(
            agent_id=agent_id,
            required_skill_ids=(
                ["project-discovery"]
                if agent_id == "planner"
                else list(agent_loader.load(agent_id).metadata.skills)
            ),
        )
        for agent_id in initial_agent_ids
    ]
    config = ProjectConfig(
        schema_version=1,
        project=ProjectInfo(name=name, invocation_address=address),
        stack=StackSelection(id=None, catalog_version=None),
        harnesses=[global_config.harness.name],
        libraries=LibraryVersions(agents_version=None, skills_version=None),
        policy=preset,
        agents=selected_agents,
        agent_inventory=initial_inventory,
    )
    managed_root = managed_installation_path().expanduser().resolve()
    if not managed_root.is_dir():
        raise InitializationError(
            f"Installed Harpia core was not found: {managed_root}"
        )
    target_registry = registry_path(managed_root)
    registered_project = RegisteredProject(
        name=name,
        address=address,
        harness=global_config.harness.name,
        policy=preset,
        agents=selected_agents,
    )
    try:
        registry = load_registry(target_registry)
        for existing in registry.projects:
            if existing.address == address or existing.name == name:
                if existing == registered_project:
                    raise InitializationConflict(
                        "Project is already registered without local metadata: "
                        f"{address}"
                    )
                raise InitializationConflict(
                    f"A different project is already registered at {existing.address}."
                )
    except ProjectRegistryError as exc:
        raise InitializationError(str(exc)) from exc

    try:
        if adoption_mode:
            onboarding_plan: PlannerMaterialization | ReviewerMaterialization = (
                plan_adopter_materialization(
                    root, global_config.harness.name, primary=True
                )
            )
        else:
            onboarding_plan = plan_planner_materialization(
                root,
                global_config.harness.name,
                preset,
                primary=True,
                include_discovery_skill=True,
            )
        canonical_plans = plan_canonical_agent_materialization(
            root,
            global_config.harness.name,
            project_policy=preset,
        )
        all_initial_degradations = tuple(
            dict.fromkeys(
                (
                    *onboarding_plan.degradations,
                    *(
                        degradation
                        for plan in canonical_plans
                        for degradation in plan.degradations
                    ),
                )
            )
        )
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
            path for plan in canonical_plans for path in plan.preserved
        )
        collisions_list.extend(
            plan_reviewer_materialization(
                root,
                global_config.harness.name,
                tuple(declaration.model for declaration in selected_agents),
                tuple(global_config.harness.model_preferences),
            ).preserved
        )
        context_reviewer_plan = plan_context_reviewer_materialization(
            root, global_config.harness.name
        )
        agent_permission_degradations = tuple(
            dict.fromkeys(
                (
                    *onboarding_plan.degradations,
                    *(
                        degradation
                        for plan in canonical_plans
                        for degradation in plan.degradations
                    ),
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
            global_config.harness.name,
            tuple(declaration.model for declaration in selected_agents),
            tuple(global_config.harness.model_preferences),
            adoption_mode,
            replacement_targets,
            replace_agents_file,
        )
    except (ProjectWriteError, ValueError) as exc:
        raise InitializationError(str(exc)) from exc
    created = transaction.created_files
    try:
        registered = register_project(target_registry, registered_project)
    except ProjectRegistryError as exc:
        rollback_failures = transaction.rollback()
        if rollback_failures:
            recovery = (
                " Generated project files could not all be rolled back; recovery "
                f"paths: {', '.join(str(path) for path in rollback_failures)}."
            )
        else:
            recovery = " Generated project files were rolled back."
        raise InitializationError(
            f"Core registration failed: {exc}.{recovery}"
        ) from exc
    return InitializeProjectResult(
        config, address, registered, created, preserved, adoption_mode
    )


__all__ = [
    "InitializationConflict",
    "InitializationError",
    "InitInteraction",
    "InitializeProjectRequest",
    "InitializeProjectResult",
    "initialize_project",
]
