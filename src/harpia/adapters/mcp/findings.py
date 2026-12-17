"""Findings review, reviewer-model resolution, and resume MCP tools."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
)
from harpia.decider.factory import DecisionUnavailableError
from harpia.engine import dispatcher
from harpia.engine.requests import (
    ResolveReviewerModelsRequest,
    ResumeFindingsRequest,
)
from harpia.engine.use_cases.resolve_reviewer_models import (
    ReviewerModelResolutionError,
)
from harpia.engine.use_cases.resume_findings import ResumeFindingsError
from harpia.engine.use_cases.review_findings import ParticipantSubmissionError

from .contracts import (
    ResolveReviewerModelsInput,
    ResumeFindingsInput,
    ReviewFindingsInput,
)
from .findings_schemas import (
    _RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA,
    _RESUME_FINDINGS_OUTPUT_SCHEMA,
    _REVIEW_FINDINGS_OUTPUT_SCHEMA,
)
from .findings_translator import (
    ParticipantFindingValidationError,
    review_findings_payload,
    to_review_findings_request,
)
from .runtime import _dispatch_decision


def to_resolve_reviewer_models_request(
    arguments: ResolveReviewerModelsInput,
) -> ResolveReviewerModelsRequest:
    """Translate live reviewer-model resolution arguments."""
    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return ResolveReviewerModelsRequest(directory)


def resolve_reviewer_models_payload(result: object) -> dict[str, Any]:
    """Present the live reviewer assignment with materialized evidence."""
    from harpia.engine.use_cases.resolve_reviewer_models import (
        ResolveReviewerModelsResult,
    )

    if not isinstance(result, ResolveReviewerModelsResult):
        raise ValueError("unexpected reviewer-model resolution result")
    return {
        "harness": result.harness,
        "semantics": result.semantics,
        "materialized_drift": result.materialized_drift,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "slots": [
            {
                "agent_id": slot.agent_id,
                "model": slot.model,
                "source": slot.source,
                "materialized_model": slot.materialized_model,
                "materialized_status": slot.materialized_status,
            }
            for slot in result.slots
        ],
    }


def to_resume_findings_request(
    arguments: ResumeFindingsInput,
) -> ResumeFindingsRequest:
    """Translate resume arguments into the shared engine request."""

    if not isinstance(arguments.directory, str) or not arguments.directory.strip():
        raise ValueError("directory must not be blank")
    try:
        directory = Path(arguments.directory).expanduser()
    except (OSError, RuntimeError, TypeError, ValueError):
        raise ValueError("directory is invalid") from None
    if not directory.is_absolute():
        raise ValueError("directory must be absolute")
    return ResumeFindingsRequest(directory)


def resume_findings_payload(result: object) -> dict[str, Any]:
    """Present only front-matter summaries for participants present."""

    from harpia.engine.use_cases.resume_findings import ResumeFindingsResult

    if not isinstance(result, ResumeFindingsResult):
        raise ValueError("unexpected resume-findings result")
    return {
        "task_id": result.task_id,
        "family_id": result.family_id,
        "instance_id": result.instance_id,
        "resolved_root": str(result.resolved_root),
        "participants": [
            {
                "participant_id": participant.participant_id,
                "report_path": str(participant.report_path),
                "submission_sha256": participant.submission_sha256,
                "findings": [
                    {
                        "id": finding.finding_id,
                        "level": finding.level,
                        "position": finding.position,
                        "summary": finding.summary,
                        "cause": finding.cause,
                        "impact": finding.impact,
                        "potential_solution": finding.potential_solution,
                        "references": list(finding.references),
                        "system_one_review": {
                            "status": finding.system_one_review.status,
                            "disposition": finding.system_one_review.disposition,
                            "triage": list(finding.system_one_review.triage),
                            "alerts": list(finding.system_one_review.alerts),
                            "diagnostics": list(finding.system_one_review.diagnostics),
                        },
                    }
                    for finding in participant.findings
                ],
            }
            for participant in result.participants
        ],
    }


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


def register_findings(mcp: FastMCP) -> None:
    mcp.tool(output_schema=_REVIEW_FINDINGS_OUTPUT_SCHEMA)(harpia_review_findings)
    mcp.tool(output_schema=_RESOLVE_REVIEWER_MODELS_OUTPUT_SCHEMA)(
        resolve_reviewer_models
    )
    mcp.tool(output_schema=_RESUME_FINDINGS_OUTPUT_SCHEMA)(resume_findings)
