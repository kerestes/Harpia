---
signature_version: 2
task_id: HARPIA-GENERAL-AGENT-FOUNDATION-INCOMPLETE
kind: continuation
status: incomplete
date: '2026-11-30'
module: legacy-archive
objective: Create the first general Harpia agents and a typed, fail-closed loading
  flow that constructs effective permissions dynamically from role and invocation
  constraints.
scope_summary: general agent roles and dynamic permission loading
keywords:
- a
- agent
- agents
- and
- closed
- constraints
- constructs
- create
- dynamic
- dynamically
- effective
- fail
- first
- flow
- from
origin_task: .harpia/tasks/future/011-agent-role-permission-and-skill-library.md
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: general agent roles and dynamic permission loading

## Status and authorization

- Status: incomplete
- Type: standard
- Authorization: `Proceed with the canonical cycle` (semantic equivalent,
  2026-11-30)
- Origin task: `.harpia/tasks/future/011-agent-role-permission-and-skill-library.md`
- Replacement task: none

## Operator scope decision

The operator explicitly narrowed this cycle to the first phase of the agent
foundation:

- Create the general agent resources.
- Implement the registry, safe loading, and dynamic permission-plan flow.
- Stop after this phase for operator review.
- Do not create, modify, or load any new skills. Skills are a separate future
  conversation and task.

The existing canonical planner and its existing `project-discovery` skill are
outside this cycle and must remain unchanged.

## Objective

Create the first general Harpia agents and a typed, fail-closed loading flow
that constructs effective permissions dynamically from role and invocation
constraints.

The flow must produce a resolved agent plan for later project materialization,
but must not implement `implement_stack` or write project files.

## Context and approved decisions

- `libraries/agents/planner.md` is the existing canonical planner model.
- The sibling project agents are reference material only; their project-specific
  contracts, languages, paths, and permissions must not be copied as Harpia
  behavior.
- The initial general agent roles are:
  - `architect`
  - `concept-tester`
  - `backend-developer`
  - `frontend-developer`
  - `database-specialist`
  - `design-specialist`
  - `reviewer`
  - `reviewer-2`
  - `qa-engineer`
  - `security-reviewer`
  - `mcp-specialist`
  - `catalog-curator`
  - `design-reviewer`
  - `context-reviewer`
- `architect` and `concept-tester` are user-facing roles.
- Domain agents are delegated roles.
- Reviewers and gates are read-only roles.
- `context-reviewer` is limited to `.harpia/context/**`.
- `concept-tester` cannot edit production source and may write only a
  caller-approved experiment-artifact scope.
- Frontend implementation and visual design are separate roles.
- Database schema/migration responsibility is separate from backend adapter
  implementation.
- Skills are not part of this cycle. New agent resources must declare no new
  skill references.
- Effective permissions are constructed as:

  ```text
  role_baseline
  intersect project_policy
  intersect task_scope
  intersect component_scope
  intersect invocation_scope
  intersect harness_enforcement
  ```

- A later layer may narrow a role baseline but never broaden it.
- Permission enforcement must not rely only on Markdown instructions.
- The resource registry is an explicit agent-resource allowlist, not a generic
  command manifest or dynamic plugin loader.
- All maintained repository content remains in English.

Relevant context:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.opencode/agents/architect.md`
- `src/harpia/config/resources.py`
- `src/harpia/planner/materialization.py`

## Scope and non-goals

### Included

- General agent resources under `libraries/agents/` for the approved role set.
- Agent metadata for stable ID, exposure, role, permission profile, and empty
  skill references.
- A strict, versioned agent registry/allowlist under `libraries/agents/`.
- Typed agent metadata and registry validation.
- Safe repository/installed-resource agent lookup.
- Resolution of only explicitly selected agents.
- Typed permission capability groups and bounded path scopes.
- Effective permission-plan construction from the approved intersection model.
- Read-only reviewer and gate profiles.
- Context-reviewer scope enforcement.
- Concept-tester experiment-artifact scope handling.
- Harness-capability degradation reporting without claiming unsupported
  enforcement.
- Focused tests for registry, loading, permission intersection, role boundaries,
  ambiguity, and installed-resource lookup.
- Packaging of the new agent resources.

### Excluded

- Creating, modifying, or adding any new skill.
- Modifying `libraries/skills/**`.
- Modifying the existing planner or `project-discovery` skill.
- Resolving or loading technology-specific skills.
- `implement_stack`.
- Project-file materialization or native project agent installation.
- Complete component-selection or stack-combination logic.
- Version selection.
- Dynamic plugin loading or arbitrary command manifests.
- Production application code, database migrations, frontend components, or
  browser execution.
- Granting reviewers, gates, or skills production-edit authority.

## Proposed permission profiles

The role registry must define typed baseline profiles at minimum for:

- `architect`;
- `concept_tester`;
- `implementation`;
- `design`;
- `read_only_review`;
- `context_review`.

The profiles must describe capabilities and bounded scopes, not arbitrary
unvalidated shell commands. The resolver must reject unsafe or contradictory
profiles and fail closed when a requested restriction cannot be represented.

## Registration and loading flow

Canonical new agent resources are stored as:

```text
libraries/agents/<agent-id>.md
```

The registry must record each selected resource's ID, root-contained source
path, exposure, role, permission profile, and empty skill-reference list.

Loading must:

1. resolve repository or installed `resource_root`;
2. load and strictly validate the agent registry;
3. reject unknown fields, duplicate IDs, unsafe paths, and missing resources;
4. resolve only the requested agent IDs;
5. validate the agent frontmatter against its registry entry;
6. construct the role baseline;
7. intersect project, task, component, invocation, and harness constraints;
8. return a typed resolved-agent plan with degradations;
9. fail closed when a required restriction cannot be safely represented.

No implementation code may treat agent Markdown as the enforcement boundary.

## Permitted files

- `libraries/agents/**` for the approved general agents
- the agent registry/allowlist under `libraries/agents/`
- `src/harpia/agents/**`
- `src/harpia/permissions/**` only when required by the approved typed
  permission boundary
- `src/harpia/config/resources.py` only for agent-resource lookup integration
- `src/harpia/planner/**` only for reuse of existing harness capability models;
  do not alter planner behavior
- `pyproject.toml` only for packaging the new agent resources
- agent registry, loader, permission, and resource tests
- affected `.harpia/context/**`

No `libraries/skills/**`, application business module, MCP tool, stack
template, project registry, or project-local generated artifact may be changed.

## Acceptance criteria

- [ ] All approved general agents have stable validated IDs and English role
      content.
- [ ] `architect` and `concept-tester` are marked as user-facing roles.
- [ ] Domain roles are marked as delegated roles.
- [ ] Reviewers and gates are marked read-only.
- [ ] `context-reviewer` is restricted to `.harpia/context/**`.
- [ ] `concept-tester` cannot edit production source and accepts only a
      caller-approved experiment-artifact scope.
- [ ] New agents declare no new skill references.
- [ ] The versioned agent registry rejects unknown fields, duplicate IDs,
      unsafe paths, missing resources, and registry/resource metadata drift.
- [ ] Agent loading resolves only explicitly selected IDs from repository or
      installed resources.
- [ ] Effective permissions equal the approved intersection of role, project,
      task, component, invocation, and harness constraints.
- [ ] No later permission layer can broaden a role baseline.
- [ ] Unsupported harness restrictions produce explicit degradations and never
      claim enforcement.
- [ ] Invalid or ambiguous agent resources fail closed.
- [ ] The existing planner and `project-discovery` skill behavior remains
      unchanged.
- [ ] No new skill file, skill registry, or skill metadata is created.
- [ ] No project files or application files are written by the new flow.
- [ ] Repository and installed-resource loading are tested.
- [ ] The new agent resources are included in the built package.

## Verification

- `uv run pytest tests/test_agent_registry.py tests/test_agent_loader.py tests/test_agent_permissions.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The architect must record exact commands, exit codes, warnings, and
environmental limitations. No live Ollaya call, real harness operation, browser
execution, or project installation is required for this phase.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator pending manual review
- Optional gates selected by the operator: none
- Optional gates declined for this stage: `security-reviewer`,
  `qa-engineer`, `catalog-curator`
- Context reviewer: deferred by the operator pending manual review and a later
  explicit decision to continue

## Worktree plan

Not parallelized. Agent resources, registry, loader, permission resolution, and
tests share contracts and must remain one bounded changeset.

## Risks and open decisions

- The exact registry filename and strict metadata field set must remain aligned
  across source and registry.
- Native harness permission enforcement may differ; unsupported controls must
  remain explicit degradations.
- The caller must provide bounded task/component/invocation scopes without
  allowing arbitrary paths.
- Experiment-artifact scope is a capability input in this phase; its final
  project materialization path is deferred.
- The existing planner resource is intentionally outside the new registry
  refactor to avoid mixing this phase with skill loading.

## Completion evidence

Implementation completed within the approved agent-only whitelist. The
implementer added the fourteen general agent resources, strict registry,
repository/installed-resource loader, typed permission models and intersection
resolver, resolved-agent planning, package data, and focused tests. No skills,
planner behavior, `project-discovery`, application code, project materialization,
or task files were changed by the implementer.

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py tests/test_agent_loader.py tests/test_agent_permissions.py` — exit code 0; 12 passed in 0.50 seconds.
- `uv run pytest` — exit code 0; 163 passed in 11.10 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

No warnings were emitted by the declared verification commands. Generated
Python cache artifacts were removed after verification. No live Ollaya call,
real harness operation, browser execution, or project installation was
performed.

The architect inspected the current repository, registry, agent resources,
loader, permission models, resolver, tests, package-data change, and the
existing planner boundary. No application-scope deviation was identified.

## Architect content-review observation

The implementation foundation is present, but the agent-content portion does
not yet satisfy the operator's approved intent:

- `libraries/agents/architect.md` is a short metadata wrapper rather than the
  approved behavioral architect definition in `.opencode/agents/architect.md`;
- the other general agent files are short placeholders and do not yet define
  their complete responsibilities, interaction protocol, handoffs, evidence,
  or prohibitions;
- the current task therefore has not reached content acceptance or promotion.

No reviewers, gates, context handoff, correction, or promotion was started under
the operator's staged-review override. This observation is pending the
operator's decision about the correction method.

## Incomplete-task disposition

On 2026-11-30, the operator directed that this unfinished task be archived as
incomplete and revisited later. The permission/registry foundation and
verification evidence are preserved, but the agent behavior content was not
accepted. No promotion is claimed.

## Deviation report and operator disposition

Independent reviewers, optional gates, context-reviewer handoff, and promotion
were intentionally deferred by the operator's staged-review override. The task
is decision-pending for the operator's manual review.

## Operator staged-review override

On 2026-11-30, the operator explicitly instructed the architect to stop after
the implementer and architect verification and wait for the operator's manual
review. No independent reviewers, optional gates, context-reviewer handoff, or
promotion may be launched at this stage. A later reviewer/gate selection or
correction decision requires a new explicit operator instruction.

The task-authoring workflow and implementation agent remain authorized for this
stage. The skipped review, gate, context handoff, and promotion stages must not
be represented as completed evidence.
