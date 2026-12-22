"""Shared typed request contracts for application use cases."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol

from harpia.catalog.models import (
    COMPATIBILITY_CATEGORIES as COMPATIBILITY_CATEGORIES,
)
from harpia.catalog.models import (
    CompatibilityCategory as CompatibilityCategory,
)
from harpia.config.global_config import HarnessName
from harpia.config.project_config import (
    AgentModelDeclaration,
    DockerPolicy,
    GitPolicy,
    Permission,
    ProjectPolicy,
)
from harpia.skills.models import ApprovedStackPlan


class HarnessReconcileInteraction(Protocol):
    def status(self, name: str, state: str) -> None: ...

    def confirm(self, name: str) -> bool: ...


@dataclass(frozen=True)
class HarnessReconcileRequest:
    interaction: HarnessReconcileInteraction


@dataclass(frozen=True)
class ImplementationTriageRequest:
    directory: Path
    report: str


class InitInteraction(Protocol):
    """Interaction boundary injected by terminal or other adapters."""

    def ask_repository_name(self) -> str: ...

    def choose_filesystem_outside_read_policy(self) -> Permission: ...

    def choose_filesystem_outside_write_policy(self) -> Permission: ...

    def choose_git_policy(self) -> GitPolicy: ...

    def choose_docker_policy(self) -> DockerPolicy: ...

    def choose_network_policy(self) -> Permission: ...

    def choose_secrets_policy(self) -> Permission: ...

    def confirm_policy(self, policy: ProjectPolicy) -> bool: ...

    def confirm_derived_instance(
        self, family_name: str, parent_locator: str | None, known_instances: int
    ) -> bool: ...

    def inform(self, message: str) -> None: ...

    def confirm_degradations(self, degradations: tuple[str, ...]) -> bool: ...

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool: ...

    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName: ...

    def confirm_system_one(self, message: str) -> bool: ...

    def system_one_interaction(self) -> SystemOneInteraction: ...

    def choose_agents(
        self, harness: HarnessName, configured_models: list[str]
    ) -> list[AgentModelDeclaration]: ...


@dataclass(frozen=True)
class InitializeProjectRequest:
    project_root: Path
    repository_name: str | None = None
    policy: ProjectPolicy | None = None
    agents: list[AgentModelDeclaration] | None = None
    global_config_path: Path | None = None
    interaction: InitInteraction | None = None


# Short adapter-facing name retained for the initial command contract.
InitRequest = InitializeProjectRequest


class DevSetupInteraction(Protocol):
    """Interaction boundary for developer setup prompts and replacement confirmation."""

    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName: ...

    def confirm_system_one(self, message: str) -> bool: ...

    def system_one_interaction(self) -> SystemOneInteraction: ...

    def choose_agents(
        self, harness: HarnessName, configured_models: list[str]
    ) -> list[AgentModelDeclaration]: ...

    def confirm_replacement(self, kind: str, paths: tuple[Path, ...]) -> bool: ...

    def inform(self, message: str) -> None: ...


@dataclass(frozen=True)
class DevSetupRequest:
    """Typed request for preparing a Harpia contributor checkout."""

    project_root: Path
    global_config_path: Path | None = None
    interaction: DevSetupInteraction | None = None
    check: bool = False
    repair: bool = False
    refresh: bool = False


DeveloperSetupRequest = DevSetupRequest


@dataclass(frozen=True)
class ShowModelsRequest:
    directory: Path
    raw: bool = False


@dataclass(frozen=True)
class DiagnosticsRequest:
    """Read-only installation and project diagnostics."""

    directory: Path
    doctor: bool = False


@dataclass(frozen=True)
class ChangeModelsRequest:
    directory: Path
    scope: Literal["global", "local"]
    models: tuple[str, ...]
    dry_run: bool = False


@dataclass(frozen=True)
class ImplementStackRequest:
    project_root: Path
    plan: ApprovedStackPlan
    component_agent_ids: tuple[str, ...]


@dataclass(frozen=True)
class ListSkillsRequest:
    """Project-independent request for body-free canonical skill metadata."""


@dataclass(frozen=True)
class ListAgentsRequest:
    """Discover registered agents and optionally their local materialization."""

    directory: Path | None = None


@dataclass(frozen=True)
class MaterializeAgentRequest:
    """Add one registered agent to an exact local project instance."""

    directory: Path
    agent_id: str


@dataclass(frozen=True)
class BindSkillsRequest:
    """Bind confirmed non-identity skills to one exact local agent."""

    directory: Path
    agent_id: str
    skill_ids: tuple[str, ...]


@dataclass(frozen=True)
class SelectGatesRequest:
    """Available optional gate IDs and trusted repository location."""

    available_gate_ids: tuple[str, ...]
    project_directory: Path


@dataclass(frozen=True)
class ResolveReviewerModelsRequest:
    """Live reviewer-model resolution for the exact local instance.

    ``directory`` is resolved solely through ``resolve_local_instance``;
    the global harness named by the installation-wide config filters the
    project declarations and selects the native materialization format
    used for drift reporting. No caller-supplied models are accepted.
    """

    directory: Path


@dataclass(frozen=True)
class DecideStackRequest:
    """Project-independent input for catalog-backed stack discovery."""

    description: str


@dataclass(frozen=True)
class ListStackCatalogRequest:
    """Request for the compatibility catalog categories."""


@dataclass(frozen=True)
class CheckStackCompatibilityRequest:
    """Project-independent request for one catalog technology lookup."""

    category: CompatibilityCategory
    name: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.category, str)
            or self.category not in COMPATIBILITY_CATEGORIES
        ):
            raise ValueError(
                "category must be one of " + ", ".join(COMPATIBILITY_CATEGORIES)
            )
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must not be blank")


@dataclass(frozen=True)
class SignTaskRequest:
    """Typed request for controlled creation of the exact instance's task.

    ``overwrite`` records declared operator consent relayed by the caller;
    it is not cryptographic authentication.
    """

    directory: Path
    draft: TaskDraft
    overwrite: bool = False


@dataclass(frozen=True)
class FinalizeTaskRequest:
    """Typed request for applying completion metadata to a signed task."""

    signature: TaskSignature
    result_summary: str
    verification_summary: str
    status: TaskStatus
    replacement_task: str | None = None


if TYPE_CHECKING:
    from harpia.tasks.signing import TaskDraft, TaskSignature, TaskStatus


@dataclass(frozen=True)
class SearchSkillsRequest:
    """Search registered contextual skill descriptions using any keyword."""

    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class LoadSkillRequest:
    """Load the full content of one contextual skill by canonical ID."""

    skill_id: str


@dataclass(frozen=True)
class ReviewFinding:
    """One untrusted finding translated at the MCP boundary."""

    finding_id: str | None
    source: str
    content: str
    references: tuple[str, ...] = ()
    fields: tuple[tuple[str, str], ...] = ()
    position: int = 0
    validation_diagnostics: tuple[str, ...] = ()

    def as_mapping(self) -> dict[str, object]:
        result: dict[str, object] = {
            "id": self.finding_id,
            "source": self.source,
            "content": self.content,
            "references": list(self.references),
        }
        result.update(dict(self.fields))
        return result


@dataclass(frozen=True)
class ReviewFindingsRequest:
    """Finding-review request for the shared engine.

    Without ``participant_id`` this is the write-free advisory analysis.
    With a declared ``participant_id`` it is one participant batch
    submission: strict validation, System One analysis, and persistence of
    exactly that participant's report.
    """

    project_directory: Path
    findings: tuple[ReviewFinding, ...]
    participant_id: str | None = None


@dataclass(frozen=True)
class ResumeFindingsRequest:
    """Read-only resume of stored participant reports for one instance."""

    project_directory: Path


@dataclass(frozen=True)
class SearchPastTasksRequest:
    """Instance-bound past-task search with required keywords and paging.

    ``question`` is the caller's specific standalone question about the
    past corpus; ``keywords`` are required normalized terms.  Validation
    lives in the search use case (and the MCP translator), following the
    existing request patterns.
    """

    directory: Path
    question: str
    keywords: tuple[str, ...]
    limit: int = 10
    offset: int = 0


@dataclass(frozen=True)
class PromoteTaskRequest:
    """Declared finalization for archiving the exact instance's signed task.

    ``status`` is restricted by the promote use case to ``promoted`` or
    ``deprecated``; ``replacement_task`` is required exactly when deprecated.
    ``task_id`` is never a caller-chosen path: it is only a validated lookup
    key used to recover the receipt after the source task has been archived.
    The declared finalization records the operator disposition relayed by
    the caller; it is not authenticated identity.
    """

    directory: Path
    status: TaskStatus
    result_summary: str
    verification_summary: str
    replacement_task: str | None = None
    task_id: str | None = None


class WorktreeInteraction(Protocol):
    """Terminal confirmation boundary for a resolved worktree target."""

    def confirm_target(self, target: Path) -> bool: ...


@dataclass(frozen=True)
class CreateWorktreeRequest:
    """Create a worktree from a new branch or an existing local branch."""

    source_path: Path
    branch_name: str
    branch_mode: Literal["new", "existing"]
    target_path: Path | None = None
    interaction: WorktreeInteraction | None = None
    preparation: Literal["none", "recreate", "copy"] = "none"


class SystemOneInteraction(Protocol):
    """Interaction boundary for System One onboarding.

    ``read_secret`` must use protected, non-echoing input; secrets never
    travel through argv, configuration, output, or logs.
    """

    def choose(self, message: str, options: Sequence[str]) -> str: ...

    def confirm(self, message: str) -> bool: ...

    def text(self, message: str, default: str | None = None) -> str: ...

    def inform(self, message: str) -> None: ...

    def read_secret(self, prompt: str) -> str: ...


@dataclass(frozen=True)
class SetSystemOneRequest:
    """Change the single global System One provider/model/credential.

    Exactly one global System One exists: ``provider`` selects it,
    ``model`` updates only the model for the current provider when given
    alone, and ``credential`` (a boolean flag, never a secret value)
    requests protected Jev credential entry. ``interaction=None`` is
    valid only when the requested mode needs no prompts.
    """

    provider: Literal["ollaya", "jev", "none"] | None = None
    model: str | None = None
    credential: bool = False
    interaction: SystemOneInteraction | None = None
    global_config_path: Path | None = None
    # Injectable provider/storage boundaries (production defaults are built
    # lazily by the use case); adapters normally leave these unset.
    ollaya_gateway: object | None = None
    ollaya_detector: object | None = None
    runner: object | None = None
    gpu_detector: object | None = None
    secret_store: object | None = None
    jev_client_factory: object | None = None


@dataclass(frozen=True)
class ReconcileInstancesRequest:
    """Reconcile one presented local instance's family with the index.

    ``directory`` is resolved to the nearest local instance (a
    subfolder resolves to its instance root). ``apply`` heals moved
    locators and divergent edges for presented instances; when false
    the request is read-only.
    """

    directory: Path
    apply: bool = True
