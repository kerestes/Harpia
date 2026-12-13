"""FastMCP server entrypoint for Harpia.

MCP tools translate structured tool arguments into the same typed requests used
by the other adapters. Protocol output stays on stdout and diagnostics stay on
stderr.
"""

from __future__ import annotations

from typing import Any, Literal

from fastmcp.exceptions import ToolError
from pydantic import StrictBool, StrictInt

from harpia import __version__
from harpia.config.global_config import GlobalConfigError
from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.decider import runtime
from harpia.decider.factory import DecisionUnavailableError
from harpia.decider.service import DecisionService
from harpia.engine import dispatcher
from harpia.engine.requests import CompatibilityCategory, ListStackCatalogRequest
from harpia.engine.use_cases.create_worktree import WorktreeError
from harpia.engine.use_cases.promote_task import PromoteTaskError
from harpia.engine.use_cases.resolve_reviewer_models import (
    ReviewerModelResolutionError,
)
from harpia.engine.use_cases.resume_findings import ResumeFindingsError
from harpia.engine.use_cases.review_findings import ParticipantSubmissionError
from harpia.engine.use_cases.search_past_tasks import SearchPastTasksError
from harpia.engine.use_cases.sign_task import SignTaskError
from harpia.logging import log_process_start

from .contracts import (
    CheckStackCompatibilityInput,
    CreateWorktreeInput,
    DecideStackInput,
    ImplementStackInput,
    LoadSkillInput,
    PromoteTaskInput,
    ResolveReviewerModelsInput,
    ResumeFindingsInput,
    ReviewFindingsInput,
    SearchPastTasksInput,
    SearchSkillsInput,
    SelectGatesInput,
    SignTaskInput,
)
from .runtime import mcp
from .schemas import (
    _CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA,
    _LIST_STACK_CATALOG_OUTPUT_SCHEMA,
    _LOAD_SKILL_OUTPUT_SCHEMA,
    _PROMOTE_TASK_OUTPUT_SCHEMA,
    _RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA,
    _RESUME_FINDINGS_OUTPUT_SCHEMA,
    _REVIEW_FINDINGS_OUTPUT_SCHEMA,
    _SEARCH_PAST_TASKS_OUTPUT_SCHEMA,
    _SEARCH_SKILLS_OUTPUT_SCHEMA,
    _WORKTREE_OUTPUT_SCHEMA,
)
from .translator import (
    ParticipantFindingValidationError,
    compatibility_result_payload,
    create_worktree_payload,
    gate_selection_payload,
    implement_stack_payload,
    list_stack_catalog_payload,
    load_skill_payload,
    promote_task_payload,
    resolve_reviewer_models_payload,
    result_payload,
    resume_findings_payload,
    review_findings_payload,
    search_past_tasks_payload,
    search_skills_payload,
    task_signature_payload,
    to_check_stack_compatibility_request,
    to_create_worktree_request,
    to_implement_stack_request,
    to_load_skill_request,
    to_promote_task_request,
    to_request,
    to_resolve_reviewer_models_request,
    to_resume_findings_request,
    to_review_findings_request,
    to_search_past_tasks_request,
    to_search_skills_request,
    to_select_gates_request,
    to_sign_task_request,
)


def get_status() -> dict[str, str]:
    """Return the scaffold status without protocol-specific formatting."""

    return {"name": "harpia", "version": __version__, "status": "scaffold"}


def _decision_service() -> DecisionService | None:
    """Resolve the MCP process cache without changing generic dispatch."""

    try:
        return runtime.get_decision_service()
    except DecisionUnavailableError:
        return None
    except Exception:
        return None


def _dispatch_decision(request: object) -> Any:
    return dispatcher.dispatch(request, service=_decision_service())


@mcp.tool()
def harpia_status() -> dict[str, str]:
    """Return the installed Harpia version and scaffold status."""

    return get_status()


@mcp.tool()
def decide_stack(description: str) -> dict[str, Any]:
    """Project-independent: propose technologies from a description only.

    No project directory, local Harpia instance, or central registration is
    required or consulted; the catalog and global decider configuration are
    the only inputs.
    """

    try:
        request = to_request(DecideStackInput(description))
    except (TypeError, ValueError):
        raise ToolError("Invalid decide_stack arguments") from None

    try:
        try:
            result = _dispatch_decision(request)
        except DecisionUnavailableError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except GlobalConfigError:
            raise ToolError(
                "Function unavailable: no System One provider is configured."
            ) from None
        except ValueError:
            raise ToolError(
                "Unable to decide stack for the supplied description"
            ) from None
        except Exception:
            raise ToolError("Stack decision is temporarily unavailable") from None
        return result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the stack decision") from None


@mcp.tool(output_schema=_LIST_STACK_CATALOG_OUTPUT_SCHEMA)
def list_stack_catalog() -> dict[str, Any]:
    """List canonical IDs and labels in the compatibility catalog."""
    try:
        return list_stack_catalog_payload(
            dispatcher.dispatch(ListStackCatalogRequest())
        )
    except ValueError:
        raise ToolError("Unable to list the stack catalog") from None
    except Exception:
        raise ToolError("Stack catalog is temporarily unavailable") from None


@mcp.tool(output_schema=_CHECK_STACK_COMPATIBILITY_OUTPUT_SCHEMA)
def check_stack_compatibility(
    category: CompatibilityCategory, name: str
) -> dict[str, Any]:
    """Check one catalog technology without project or stack-combination context."""

    try:
        request = to_check_stack_compatibility_request(
            CheckStackCompatibilityInput(category, name)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid check_stack_compatibility arguments") from None

    try:
        try:
            result = dispatcher.dispatch(request)
        except ValueError:
            raise ToolError("Unable to check technology support") from None
        except Exception:
            raise ToolError("Compatibility lookup is temporarily unavailable") from None
        return compatibility_result_payload(result)
    except ToolError:
        raise
    except Exception:
        raise ToolError("Unable to present the technology support result") from None


@mcp.tool()
def implement_stack(
    directory: str,
    backend_language: str | None = None,
    runtime: str | None = None,
    framework: str | None = None,
    frontend_rendering_mode: str | None = None,
    frontend_technology: str | None = None,
    primary_database_model: str | None = None,
    primary_database: str | None = None,
    auxiliary_store: str | None = None,
) -> dict[str, Any]:
    """Instance-bound: materialize agents/skills for the exact local instance.

    The directory resolves to its exact local Harpia instance and invalid
    identity is rejected before any write; all writes anchor at the
    resolved root and a sibling instance is never substituted. Central
    registration is never required; coordination is best-effort and
    reported on the receipt.
    """
    try:
        request = to_implement_stack_request(
            ImplementStackInput(
                directory,
                backend_language,
                runtime,
                framework,
                frontend_rendering_mode,
                frontend_technology,
                primary_database_model,
                primary_database,
                auxiliary_store,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid implement_stack arguments") from None
    try:
        return implement_stack_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to implement the supplied stack") from None
    except Exception:
        raise ToolError("Stack implementation is temporarily unavailable") from None


@mcp.tool(output_schema=_WORKTREE_OUTPUT_SCHEMA)
def create_worktree(
    source_directory: str,
    branch_name: str,
    branch_mode: Literal["new", "existing"],
    target_path: str,
    preparation: Literal["none", "recreate", "copy"] = "none",
) -> dict[str, object]:
    """Create a Git worktree at the caller-confirmed explicit target path."""
    try:
        request = to_create_worktree_request(
            CreateWorktreeInput(
                source_directory,
                branch_name,
                branch_mode,
                target_path,
                preparation,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid create_worktree arguments") from None
    try:
        return create_worktree_payload(dispatcher.dispatch(request))
    except WorktreeError as exc:
        raise ToolError(str(exc)) from None
    except ValueError:
        raise ToolError("Unable to create the requested worktree") from None
    except Exception:
        raise ToolError("Worktree creation is temporarily unavailable") from None


def main() -> None:
    """Run the MCP server using stdio transport."""

    from harpia.logging import configure_logging

    logger = configure_logging()
    log_process_start(logger, "MCP server")
    mcp.run(transport="stdio")


@mcp.tool()
def sign_task(
    directory: str,
    task_id: str,
    kind: str,
    objective: str,
    scope_summary: str,
    module: str,
    origin_task: str | None = None,
    accepted_findings: list[str] | None = None,
    keywords: list[str] | None = None,
    source_path: str | None = None,
    overwrite: StrictBool = False,
) -> dict[str, Any]:
    """Instance-bound: create the exact instance's current task header.

    Resolves ``directory`` to its exact local Harpia instance and creates
    ``.harpia/tasks/current.md`` containing only the serialized signed
    header through the bounded writer; it never accepts a task body. An
    absent file is created, a file with at most 5 lines is replaced as
    empty, and byte-identical content returns an identical receipt. With
    more than 5 written lines it refuses unless ``overwrite`` is true, in
    which case the predecessor is archived verbatim first.
    ``overwrite`` records declared operator consent relayed by the caller;
    it is not authenticated caller identity. Coordination registration is
    best-effort and reported on the receipt.
    """
    try:
        request = to_sign_task_request(
            SignTaskInput(
                directory,
                task_id,
                kind,
                objective,
                scope_summary,
                module,
                origin_task,
                accepted_findings,
                keywords,
                source_path,
                overwrite,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid sign_task arguments") from None
    try:
        result = dispatcher.dispatch(request)
        return task_signature_payload(result)
    except SignTaskError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError("Unable to sign task for the supplied directory") from None
    except ValueError:
        raise ToolError("Invalid sign_task arguments") from None
    except Exception:
        raise ToolError("Task signing is temporarily unavailable") from None


@mcp.tool()
def select_gates(available_gate_ids: list[str], directory: str) -> dict[str, Any]:
    """Instance-bound: select optional gates for the exact local instance.

    The directory resolves solely to its local Harpia instance (central
    registration is not required); supplied IDs are validated against the
    canonical gate registry and the resolved family/instance/root are
    disclosed in the result.
    """
    try:
        request = to_select_gates_request(
            SelectGatesInput(available_gate_ids, directory)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid select_gates arguments") from None
    try:
        result = _dispatch_decision(request)
        return gate_selection_payload(result)
    except DecisionUnavailableError:
        raise ToolError(
            "Function unavailable: no System One provider is configured."
        ) from None
    except ValueError:
        raise ToolError("Unable to select gates for the supplied instance") from None
    except Exception:
        raise ToolError("Gate selection is temporarily unavailable") from None


@mcp.tool(output_schema=_REVIEW_FINDINGS_OUTPUT_SCHEMA)
def harpia_review_findings(
    directory: str,
    findings: list[object],
    participant_id: str | None = None,
) -> dict[str, Any]:
    """Instance-bound finding analysis; participant mode persists one report.

    Advisory mode (no ``participant_id``) analyzes findings against the
    exact local instance's signed task, writes nothing, and returns the full
    structured result. Participant mode requires one complete batch with
    mandatory fields (``id``, ``level``, ``summary``, ``cause``, ``impact``,
    ``evidence``, ``references``, ``violated_criterion``, ``detail``, and
    ``potential_solution`` per finding); validation is all-or-nothing and
    errors name only position and field. Harpia then analyzes the batch,
    persists exactly that declared participant's detailed report under the
    resolved instance's ``.harpia/tasks/findings/<task_id>/``, and returns a
    compact receipt. ``participant_id`` is declared and validated against
    the canonical registry; it is not authentication. No caller-supplied
    path or task id is accepted.
    """
    try:
        request = to_review_findings_request(
            ReviewFindingsInput(directory, findings, participant_id)
        )
    except ParticipantFindingValidationError as exc:
        raise ToolError(str(exc)) from None
    except (TypeError, ValueError):
        raise ToolError("Invalid harpia_review_findings arguments") from None
    try:
        return review_findings_payload(_dispatch_decision(request))
    except ParticipantSubmissionError as exc:
        raise ToolError(str(exc)) from None
    except DecisionUnavailableError:
        raise ToolError(
            "Function unavailable: no System One provider is configured."
        ) from None
    except ValueError:
        raise ToolError("Unable to review the supplied findings") from None
    except Exception:
        raise ToolError("Finding review is temporarily unavailable") from None


@mcp.tool(output_schema=_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA)
def resolve_reviewer_models(directory: str) -> dict[str, Any]:
    """Instance-bound, read-only: resolve reviewer models live at call time.

    The directory resolves to its exact local Harpia instance. Project
    model declarations filtered by the installation-wide global harness
    name win as a single source (1st model to ``reviewer``, 2nd to
    ``reviewer-2``); installation ``harness.model_preferences`` sliced to at
    most two apply only when the project declares none. One resolved model
    is shared by both reviewers; no source yields explicit ``none``
    semantics in both slots. Each slot also reports its native materialized
    file as matched, drifted, model_absent, absent, or unparseable against
    the live resolution; a parseable model-less file is decoupled evidence,
    not drift. Materialized fields are generated evidence only. This tool
    writes nothing and launches no reviewer.
    """
    try:
        request = to_resolve_reviewer_models_request(
            ResolveReviewerModelsInput(directory)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid resolve_reviewer_models arguments") from None
    try:
        return resolve_reviewer_models_payload(dispatcher.dispatch(request))
    except ReviewerModelResolutionError:
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError(
            "Unable to resolve reviewer models for the supplied directory"
        ) from None
    except Exception:
        raise ToolError(
            "Reviewer model resolution is temporarily unavailable"
        ) from None


@mcp.tool(output_schema=_RESUME_FINDINGS_OUTPUT_SCHEMA)
def resume_findings(directory: str) -> dict[str, Any]:
    """Instance-bound, read-only: resume stored participant report summaries.

    The directory resolves to its exact local Harpia instance and signed
    current task. Only the YAML front matter of participant reports actually
    present under ``.harpia/tasks/findings/<task_id>/`` is read; bodies are
    never parsed and no expected or missing participant is claimed. Returns
    each present participant's report path and findings ordered by level
    descending with compact System One review metadata.
    """
    try:
        request = to_resume_findings_request(ResumeFindingsInput(directory))
    except (TypeError, ValueError):
        raise ToolError("Invalid resume_findings arguments") from None
    try:
        return resume_findings_payload(dispatcher.dispatch(request))
    except ResumeFindingsError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to resume findings for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError(
            "Unable to resume findings for the supplied directory"
        ) from None
    except Exception:
        raise ToolError("Resume findings is temporarily unavailable") from None


@mcp.tool(output_schema=_PROMOTE_TASK_OUTPUT_SCHEMA)
def promote_task(
    directory: str,
    status: str,
    result_summary: str,
    verification_summary: str,
    replacement_task: str | None = None,
    task_id: str | None = None,
) -> dict[str, Any]:
    """Instance-bound: archive the signed current task and findings bundle.

    Resolves ``directory`` to its exact local Harpia instance and archives
    ``.harpia/tasks/current.md`` (finalized header plus verbatim body) and
    any findings bundle present under ``past/``, removing the sources only
    after verified copies exist.  The tool validates no participants and
    never approves a task: any participant echo on the receipt is
    informational only, derived from bundle filenames actually present, and
    a missing or empty bundle never blocks promotion.  ``status`` must be
    ``promoted`` or ``deprecated`` (deprecated requires
    ``replacement_task``) and records declared operator disposition relayed
    by the caller; it is not authenticated identity.  The optional
    ``task_id`` is a validated lookup key used only to recover the receipt
    after the source task has been archived; it is never a path.  No central
    coordination index is read, written, or required.
    """
    try:
        request = to_promote_task_request(
            PromoteTaskInput(
                directory,
                status,
                result_summary,
                verification_summary,
                replacement_task,
                task_id,
            )
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid promote_task arguments") from None
    try:
        return promote_task_payload(dispatcher.dispatch(request))
    except PromoteTaskError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError("Unable to promote task for the supplied directory") from None
    except ValueError:
        raise ToolError("Invalid promote_task arguments") from None
    except Exception:
        raise ToolError("Task promotion is temporarily unavailable") from None


@mcp.tool(output_schema=_SEARCH_PAST_TASKS_OUTPUT_SCHEMA)
def search_past_tasks(
    directory: str,
    question: str,
    keywords: list[str],
    limit: StrictInt = 10,
    offset: StrictInt = 0,
) -> dict[str, Any]:
    """Instance-bound, read-only: search the exact instance's past tasks.

    The directory resolves to its exact local Harpia instance; only the
    direct strict version-2 ``.md`` children of that instance's
    ``.harpia/tasks/past/`` are searched (no family or sibling expansion
    and no coordination-index read).  ``keywords`` are required and
    ``question`` must be a specific standalone question about prior work.
    Candidates are ranked in bounded decider lots against header metadata
    only (never body text); when no provider is available or the decider
    fails, the result degrades to deterministic keyword order labeled
    ``decider_unavailable`` instead of a tool error.  One bounded page is
    returned (``limit`` 1..50 with ``offset`` pagination).
    """
    try:
        request = to_search_past_tasks_request(
            SearchPastTasksInput(directory, question, keywords, limit, offset)
        )
    except (TypeError, ValueError):
        raise ToolError("Invalid search_past_tasks arguments") from None
    try:
        result = _dispatch_decision(request)
    except SearchPastTasksError as exc:
        raise ToolError(str(exc)) from None
    except (LocalInstanceInvalidError, LocalInstanceNotFoundError):
        raise ToolError(
            "Unable to search past tasks for the supplied directory"
        ) from None
    except ValueError:
        raise ToolError("Invalid search_past_tasks arguments") from None
    except Exception:
        raise ToolError("Past-task search is temporarily unavailable") from None
    try:
        return search_past_tasks_payload(result)
    except Exception:
        raise ToolError("Unable to present past-task search results") from None


@mcp.tool(output_schema=_SEARCH_SKILLS_OUTPUT_SCHEMA)
def search_skills(keywords: list[str] | None = None) -> dict[str, Any]:
    """Search contextual skill descriptions and return metadata only."""
    try:
        request = to_search_skills_request(SearchSkillsInput(keywords))
    except (TypeError, ValueError):
        raise ToolError("Invalid search_skills arguments") from None
    try:
        return search_skills_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to search contextual skills") from None
    except Exception:
        raise ToolError("Contextual skill search is temporarily unavailable") from None


@mcp.tool(output_schema=_LOAD_SKILL_OUTPUT_SCHEMA)
def load_skill(skill_id: str) -> dict[str, Any]:
    """Load metadata and full content for one contextual skill ID."""
    try:
        request = to_load_skill_request(LoadSkillInput(skill_id))
    except (TypeError, ValueError):
        raise ToolError("Invalid load_skill arguments") from None
    try:
        return load_skill_payload(dispatcher.dispatch(request))
    except ValueError:
        raise ToolError("Unable to load contextual skill") from None
    except Exception:
        raise ToolError("Contextual skill loading is temporarily unavailable") from None
