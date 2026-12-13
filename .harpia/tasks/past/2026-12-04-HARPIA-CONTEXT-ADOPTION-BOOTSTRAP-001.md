---
signature_version: 2
task_id: HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001
kind: standard
status: deprecated
date: '2026-12-04'
module: agents-and-initialization
objective: Bootstrap initial project context after stack materialization and require
  independent planner/adopter fact reviews.
scope_summary: Review the operator-requested skill refinements and adopter/context-bootstrap
  implementation; do not implement the implement_stack MCP tool.
keywords:
- adopter
- context-bootstrap
- context-reviewer
- init
- planner
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md
accepted_findings: []
result_summary: Review cycle complete with confirmed findings; awaiting operator disposition.
verification_summary: 'uv run pytest -q: 410 passed; focused tests: 114 passed; Ruff,
  mypy, and diff check passed.'
source_path: null
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized implementation in this conversation on 2026-12-04.
- Origin task: none
- Replacement task: `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`

## Objective

Add a bootstrap path for context-reviewer when project context is absent or still
the initial template, materialize the required onboarding and context agents from
`harpia init`, and have planner and adopter independently review generated
context. Do not implement the `implement_stack` MCP tool.

## Context and approved decisions

- `.harpia/context/architecture.md`: CLI/MCP adapter, engine, catalog, skill and
  bounded filesystem ownership.
- `.harpia/context/decisions.md`: canonical agents and skills are
  harness-neutral; `harpia init` materializes native project resources.
- `libraries/agents/planner.md`, `libraries/agents/adopter.md`, and
  `libraries/agents/context-reviewer.md` define the involved agent roles.
- The operator approved a post-`implement_stack` context-reviewer handoff and
  independent planner/adopter reviews. The MCP implementation of
  `implement_stack` is explicitly deferred.

## Scope and non-goals

### Included

- Canonical planner, adopter, and context-reviewer instructions.
- Bootstrap behavior in the context review and maintenance skills.
- Native agent and required skill materialization during `harpia init`.
- Bounded adopter MCP capability and tests for the new initialization behavior.
- Review of the operator-authorized skill refinements for API services, workers,
  CLI applications, queue processing, security-sensitive changes, safe
  scaffolding, cross-platform CLI behavior, and performance investigation.
- Relevant Harpia context documentation.

### Excluded

- The MCP `implement_stack` tool, its engine use case, stack persistence schema,
  and stack-selection policy.
- Application-code adoption or project-code modification.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `libraries/agents/adopter.md`
- `libraries/agents/planner.md`
- `libraries/agents/context-reviewer.md`
- `libraries/agents/registry.yml`
- `libraries/skills/registry.yml`
- `libraries/skills/context-review/SKILL.md`
- `libraries/skills/context-maintenance/SKILL.md`
- `libraries/skills/project-discovery/SKILL.md`
- `libraries/skills/api-service-development/SKILL.md`
- `libraries/skills/background-worker-development/SKILL.md`
- `libraries/skills/cli-application-development/SKILL.md`
- `libraries/skills/cli-cross-platform/SKILL.md`
- `libraries/skills/queue-processing/SKILL.md`
- `libraries/skills/security-sensitive-change/SKILL.md`
- `libraries/skills/safe-scaffolding/SKILL.md`
- `libraries/skills/performance-investigation/SKILL.md`
- `src/harpia/agents/models.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/planner/materialization.py`
- `src/harpia/skills/materialization.py`
- `templates/project/.harpia/context/index.md`
- `templates/project/.harpia/context/current_state.md`
- `tests/test_agent_loader.py`
- `tests/test_agent_registry.py`
- `tests/test_agent_skill_bindings.py`
- `tests/test_agent_materialization.py`
- `tests/test_context_review_bootstrap.py`
- `tests/test_init.py`
- `tests/test_agent_permissions.py`
- `tests/test_planner_materialization.py`
- `tests/test_skill_loader.py`
- `tests/test_skill_materialization.py`

## Acceptance criteria

- [ ] Revised skills provide domain-specific, sufficiently complete guidance and
  avoid taking over governance responsibilities owned by agent instructions.
- [ ] Context-reviewer can bootstrap when the context directory/index is absent
  or contains only the explicit Harpia bootstrap marker.
- [ ] Bootstrap evidence separates repository facts, user-provided facts,
  decisions, assumptions, and unknowns.
- [ ] Planner and adopter hand off to context-reviewer after successful
  `implement_stack` with explicit, mode-aware prompts.
- [ ] Planner and adopter independently review the context result read-only;
  material findings return to context-reviewer for evidence-backed correction.
- [ ] `harpia init` materializes the canonical onboarding and context agents
  needed by both initialization modes, without changing application files.
- [ ] The adopter can use Harpia MCP compatibility lookup while retaining
  read-only filesystem scope.
- [ ] No `implement_stack` tool or behavior is added.

## Verification

- `uv run pytest -q` — 410 passed, exit 0.
- `uv run pytest -q tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_agent_permissions.py tests/test_context_review_bootstrap.py tests/test_agent_loader.py tests/test_agent_registry.py tests/test_agent_skill_bindings.py tests/test_skill_loader.py tests/test_skill_materialization.py` — 114 passed, exit 0.
- `pytest -q tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_agent_permissions.py tests/test_context_review_bootstrap.py tests/test_agent_loader.py tests/test_agent_registry.py tests/test_agent_skill_bindings.py tests/test_skill_loader.py tests/test_skill_materialization.py` — command unavailable (`pytest: command not found`), exit 127.
- `uv run ruff check` — passed, exit 0.
- `uv run mypy` — passed, 79 source files, exit 0.
- `git diff --check` — passed, exit 0.

## Optional gate selection

- Selected by the operator on 2026-12-04: `qa-engineer`, `mcp-specialist`.
- Not selected: `security-reviewer`.
- The operator requested the mandatory independent reviewer pair plus the two
  selected gates.

## Agents, reviewers, and context

- Implementer: current coding agent
- Independent reviewers: reviewer and reviewer-2 after implementation and tests.
- Optional gates selected: `qa-engineer`, `mcp-specialist`.
- Context reviewer: required after implementation, tests, and code review; this
  task itself adds bootstrap behavior to that agent.
- Operator requested that `implement_stack` remain out of scope.

## Worktree plan

Not parallelized.

## Risks and open decisions

- The adopter's MCP access must remain limited to Harpia's compatibility
  operations until the `implement_stack` contract is separately discussed.
- Context review cannot claim architecture or technology compatibility beyond
  repository evidence and current catalog support.

## Completion evidence

Verification passed: `uv run pytest -q` (410 passed); focused suite (114 passed);
`uv run ruff check`; `uv run mypy` (79 source files); and `git diff --check`.
The reviewer pair and selected QA/MCP gates independently inspected the task,
current repository, diff, acceptance criteria, and verification evidence.
Security-reviewer was not selected by the operator. Reviewer model-family
diversity could not be established.

## Operator disposition — 2026-12-04

- The operator rejected `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`.
  Retain generic MCP capability so planner and adopter are ready for a future
  `implement_stack`; do not add tool-specific MCP permissions in this
  corrective cycle.
- The operator accepted findings `MED-002`, `MED-003`, `LOW-001`, `LOW-002`,
  `LOW-003`, `INFO-001`, `INFO-002`, and `INFO-003` for the replacement
  corrective task.
- `INFO-004` is a working-tree reminder only. The new test remains in scope;
  no staging, commit, or push was requested.
- `implement_stack` remains unimplemented and outside the corrective scope.
- Replacement task:
  `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`.

## Deviation report and operator disposition

### High

None.

### Medium

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001** — Sources: reviewer,
  reviewer-2, QA, and MCP specialist. File/line:
  `src/harpia/permissions/resolver.py:250-256`;
  `libraries/agents/adopter.md:32-37`. Criterion: adopter MCP scope is
  bounded to compatibility operations until the `implement_stack` contract is
  discussed. Evidence: adopter receives the generic `mcp` capability, which
  does not distinguish individual tools. Cause: permission model has no
  per-tool MCP boundary. Impact: semantic plan cannot enforce the agent's
  narrower tool instructions. Potential solution: add tool-level permission
  constraints or explicitly accept the prompt-only boundary. Disposition:
  pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-002** — Source: QA. File/line:
  `src/harpia/permissions/resolver.py:250-255`;
  `libraries/agents/adopter.md:21-25`. Criterion: adopter must not access
  secret values or protected paths. Evidence: profile reads `"."` and has no
  path exclusions, while instructions prohibit reading secrets and protected
  harness/managed paths. Cause: adopter profile models read-only, not a
  restricted read set. Impact: typed plan permits access the agent contract
  forbids. Potential solution: add bounded read exclusions/scopes and tests.
  Disposition: pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-003** — Source: QA. File/line:
  `src/harpia/permissions/resolver.py:257-262`;
  `libraries/agents/context-reviewer.md:26-38`. Criterion: context reviewer
  must inspect repository evidence during bootstrap. Evidence: `context_review`
  read paths are limited to `.harpia/context`, while bootstrap requires
  manifests, source, tests, and configuration. Cause: context-only refresh
  profile reused for repository-wide bootstrap. Impact: typed permission plan
  cannot authorize the stated evidence reads. Potential solution: add a
  bootstrap-scoped read boundary while preserving context-only writes.
  Disposition: pending operator decision.

### Low

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-001** — Source: reviewer-2.
  File/line: `libraries/skills/README.md:64,75,77-89`. Criterion: skill
  catalog descriptions/classifications should agree with revised resources.
  Evidence: README entries still describe old skill behavior and classify
  `project-discovery` as contextual while the registry now classifies it as a
  role definition. Cause: README is outside this task's whitelist. Impact:
  documentation and routing summary are stale. Potential solution: authorize
  README updates in a follow-up. Disposition: pending operator decision; not
  changed.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-002** — Source: reviewer-2.
  File/line: `src/harpia/engine/use_cases/initialize_project.py:401-417`;
  `tests/test_init.py`. Criterion: init behavior should be covered for
  materialization/degradation paths. Evidence: adoption mode now reaches
  planner degradation confirmation, but no init-level test exercises confirm
  and abort outcomes. Cause: current fixtures use a harness with no
  degradation. Impact: those branches lack regression evidence. Potential
  solution: add a degradation-producing init fixture and explicit interaction
  behavior. Disposition: pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-LOW-003** — Source: reviewer-2.
  File/line: `tests/test_init.py`. Criterion: verify the canonical onboarding
  agents are installed in both init modes. Evidence: adoption mode has
  init-level agent assertions; starter mode lacks equivalent assertions for
  adopter/context-reviewer presence and primary/subagent selection. Cause:
  integration assertions cover adoption more fully than starter mode. Impact:
  a future starter-mode regression could escape tests. Potential solution: add
  starter-mode init assertions. Disposition: pending operator decision.

### Informational

- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-001** — Source: reviewer-2.
  File/line: `src/harpia/agents/materialization.py:176`. Codex TOML
  materialization interpolates agent description without `_toml_string`
  escaping; current description is safe. Potential solution: use the existing
  escaping helper. Disposition: optional hardening.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-002** — Source: reviewer-2.
  File/line: `src/harpia/engine/use_cases/initialize_project.py:257-258`.
  Comment says existing targets are omitted, while confirmed `replace_targets`
  can replace them. Potential solution: update the comment. Disposition:
  documentation cleanup.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-003** — Source: reviewer-2.
  File/line: `libraries/skills/cli-cross-platform/SKILL.md:3`. Description
  names Harpia CLI while the body is broadly applicable. Potential solution:
  decide whether this skill is Harpia-specific or distributable generic CLI
  guidance. Disposition: pending operator decision.
- **HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-INFO-004** — Source: reviewer-2.
  File: `tests/test_context_review_bootstrap.py`. This new test is untracked
  in Git status and must be included if the changeset is later committed.
  Disposition: operator integration reminder.

Security-reviewer was not selected. The MCP specialist noted that the future
`implement_stack` argument contract is not yet defined; no such tool or
behavior was added. This remains deferred and out of scope.

## Operator corrective disposition — 2026-12-04

- The operator rejected `HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-MED-001`.
  The adopter's generic MCP capability remains so planner/adopter can be ready
  for the future `implement_stack` operation. No tool-specific MCP restriction
  is authorized by this corrective task.
- The operator accepted the actionable findings other than M1 for a bounded
  corrective cycle: `MED-002`, `MED-003`, `LOW-001`, `LOW-002`, `LOW-003`,
  `INFO-001`, `INFO-002`, and `INFO-003`.
- `INFO-004` is accepted as a working-tree reminder, not a corrective code
  change. The new test remains in task scope; no staging, commit, or push was
  requested.
- `implement_stack` itself remains explicitly out of scope.
- Replacement task:
  `.harpia/tasks/past/HARPIA-CONTEXT-ADOPTION-BOOTSTRAP-001-CORR-001.md`.
