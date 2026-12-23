"""Routes validated request types to application use cases."""

from __future__ import annotations

from typing import Any

from harpia.decider.service import DecisionService

from .requests import (
    BindSkillsRequest,
    ChangeModelsRequest,
    CheckStackCompatibilityRequest,
    CreateWorktreeRequest,
    DecideStackRequest,
    DevSetupRequest,
    DiagnosticsRequest,
    FinalizeTaskRequest,
    HarnessReconcileRequest,
    ImplementationTriageRequest,
    ImplementStackRequest,
    InitializeProjectRequest,
    ListAgentsRequest,
    ListSkillsRequest,
    ListStackCatalogRequest,
    LoadSkillRequest,
    MaterializeAgentRequest,
    PromoteTaskRequest,
    ReconcileInstancesRequest,
    ResolveReviewerModelsRequest,
    ResumeFindingsRequest,
    ReviewFindingsRequest,
    SearchPastTasksRequest,
    SearchSkillsRequest,
    SelectGatesRequest,
    SetSystemOneRequest,
    ShowModelsRequest,
    SignTaskRequest,
)
from .use_cases.bind_skills import bind_skills
from .use_cases.check_stack_compatibility import check_stack_compatibility
from .use_cases.contextual_skills import load_skill, search_skills
from .use_cases.create_worktree import create_worktree
from .use_cases.decide_stack import decide_stack
from .use_cases.dev_setup import DevSetupResult, dev_setup
from .use_cases.diagnostics import diagnostics
from .use_cases.harness_reconcile import reconcile_harnesses
from .use_cases.implement_stack import implement_stack
from .use_cases.implementation_triage import implementation_triage
from .use_cases.initialize_project import InitializeProjectResult, initialize_project
from .use_cases.list_agents import list_agents
from .use_cases.list_skills import list_skills
from .use_cases.list_stack_catalog import list_stack_catalog
from .use_cases.materialize_agent import materialize_agent
from .use_cases.model_configuration import change_models, show_models
from .use_cases.promote_task import promote_task
from .use_cases.reconcile_instances import reconcile_instances
from .use_cases.resolve_reviewer_models import resolve_reviewer_models
from .use_cases.resume_findings import resume_findings
from .use_cases.review_findings import review_findings
from .use_cases.search_past_tasks import search_past_tasks
from .use_cases.select_gates import select_gates
from .use_cases.set_system_one import set_system_one
from .use_cases.sign_task import finalize_task, sign_task


def dispatch(request: object, *, service: DecisionService | None = None) -> Any:
    """Dispatch one explicit shared request to its application use case."""

    if isinstance(request, CreateWorktreeRequest):
        return create_worktree(request)
    if isinstance(request, DiagnosticsRequest):
        return diagnostics(request)
    if isinstance(request, HarnessReconcileRequest):
        return reconcile_harnesses(request)
    if isinstance(request, ShowModelsRequest):
        return show_models(request)
    if isinstance(request, ChangeModelsRequest):
        return change_models(request)
    if isinstance(request, SetSystemOneRequest):
        return set_system_one(request)
    if isinstance(request, ListStackCatalogRequest):
        return list_stack_catalog(request)
    if isinstance(request, ListSkillsRequest):
        return list_skills(request)
    if isinstance(request, BindSkillsRequest):
        return bind_skills(request)
    if isinstance(request, SearchSkillsRequest):
        return search_skills(request)
    if isinstance(request, LoadSkillRequest):
        return load_skill(request)
    if isinstance(request, DevSetupRequest):
        return dev_setup(request)
    if isinstance(request, ListAgentsRequest):
        return list_agents(request)
    if isinstance(request, MaterializeAgentRequest):
        return materialize_agent(request)
    if isinstance(request, ReconcileInstancesRequest):
        return reconcile_instances(request)
    if isinstance(request, ImplementStackRequest):
        return implement_stack(request)
    if isinstance(request, ImplementationTriageRequest):
        return implementation_triage(request, service=service)
    if isinstance(request, InitializeProjectRequest):
        return initialize_project(request)
    if isinstance(request, SelectGatesRequest):
        return select_gates(request, service=service)
    if isinstance(request, ReviewFindingsRequest):
        return review_findings(request, service=service)
    if isinstance(request, ResolveReviewerModelsRequest):
        return resolve_reviewer_models(request)
    if isinstance(request, ResumeFindingsRequest):
        return resume_findings(request)
    if isinstance(request, SearchPastTasksRequest):
        return search_past_tasks(request, service=service)
    if isinstance(request, SignTaskRequest):
        return sign_task(request)
    if isinstance(request, PromoteTaskRequest):
        return promote_task(request)
    if isinstance(request, FinalizeTaskRequest):
        return finalize_task(request)
    if isinstance(request, DecideStackRequest):
        return decide_stack(request, service=service)
    if isinstance(request, CheckStackCompatibilityRequest):
        return check_stack_compatibility(request)
    raise TypeError(f"Unsupported Harpia request: {type(request).__name__}")


__all__ = ["dispatch", "DevSetupResult", "InitializeProjectResult"]
