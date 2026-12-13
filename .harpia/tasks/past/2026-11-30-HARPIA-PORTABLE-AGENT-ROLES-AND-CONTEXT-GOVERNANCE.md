---
signature_version: 2
task_id: HARPIA-PORTABLE-AGENT-ROLES-AND-CONTEXT-GOVERNANCE
kind: standard
status: promoted
date: '2026-11-30'
module: legacy-archive
objective: Configure the portable `concept-tester` and `context-reviewer` agents with
  complete English instructions and enforce the approved boundaries needed for proof-of-concept
  execution, scoped evidence persistence, future-task drafting, subagent delegation,
  and confirmation before creating new context files.
scope_summary: configure portable concept and context agents
keywords:
- agents
- and
- approved
- before
- boundaries
- complete
- concept
- configure
- confirmation
- context
- creating
- delegation
- drafting
- enforce
- english
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: configure portable concept and context agents

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator approved the canonical cycle on 2026-11-30,
  confirmed `concept-tester` as the primary proof-of-concept agent, approved
  explicit artifact and future-task writing, approved the context-reviewer
  confirmation flow for new context files, and requested no independent review
  or optional gates after implementation.
- Origin task: none
- Replacement task: none

## Objective

Configure the portable `concept-tester` and `context-reviewer` agents with
complete English instructions and enforce the approved boundaries needed for
proof-of-concept execution, scoped evidence persistence, future-task drafting,
subagent delegation, and confirmation before creating new context files.

## Context and approved decisions

- All maintained repository content must remain in English.
- `concept-tester` is a primary, user-facing agent. It is not a code reviewer.
- `concept-tester` runs repository-related proof-of-concept experiments and
  returns evidence and recommendations without turning the experiment into
  production implementation.
- Experiments may use an approved temporary workspace under `/tmp`.
- Persistent experiment evidence may be written to explicitly approved
  repository artifact paths when requested by the operator or task.
- `concept-tester` may create bounded planned tasks only under
  `.harpia/tasks/future/**`; it must never create or replace
  `.harpia/tasks/current.md`.
- `concept-tester` may delegate a specialist when the experiment requires it.
  The child receives only the intersected scope required for that experiment.
- `context-reviewer` may update existing `.harpia/context/**` files within its
  existing context-only permission boundary.
- When a new context file is needed, `context-reviewer` must propose it and ask
  the operator for confirmation before writing it. If no interaction tool is
  available, it must stop that write and report the pending decision.
- Skills may guide procedure but cannot grant permissions.
- The current task is not parallelized.
- The current `libraries/agents` metadata contract does not permit new skill
  references; this task must not invent a skill-loader or package a new skill
  system.

## Scope and non-goals

### Included

- Replace the placeholder `concept-tester` instructions with a portable,
  user-facing proof-of-concept workflow.
- Replace the placeholder `context-reviewer` instructions with a portable,
  factual context-handoff workflow and the new-file confirmation behavior.
- Keep the canonical agent IDs and registry relationships consistent.
- Extend the typed permission boundary needed to distinguish approved
  temporary workspaces, persistent concept artifacts, future-task writes, and
  scoped subagent delegation.
- Give `concept-tester` the minimum baseline capability required to delegate
  subagents while preserving role, invocation, project, task, component, and
  harness intersections.
- Add focused tests for the new agent instructions, registry metadata, path
  boundaries, delegation boundaries, future-task boundaries, and context-only
  writes.
- Update affected Harpia context documents only when the verified implementation
  changes a documented fact.

### Excluded

- Renaming `concept-tester` to `concept-reviewer`.
- Production application code, stack catalog behavior, MCP business tools, or
  scaffolding behavior.
- General implementation authority for `concept-tester`.
- Writes to production source, production tests, project configuration, or
  `.harpia/tasks/current.md` by `concept-tester`.
- Automatic creation of new context files.
- A new generic plugin system, command manifest, or skill-loader implementation.
- Harness-specific native agent definitions or repository-local `.opencode`
  output.
- Automatic task promotion, implementation handoff, or operator decision.

## Permitted files

- `libraries/agents/concept-tester.md`
- `libraries/agents/context-reviewer.md`
- `libraries/agents/registry.yml` only if metadata descriptions or relationships
  require synchronization
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/models.py` only if required by the approved metadata or
  capability boundary
- `tests/test_agent_registry.py`
- `tests/test_agent_permissions.py`
- new focused agent/permission tests under `tests/`
- affected `.harpia/context/**`

No other source, task, catalog, packaging, application, or harness file may be
changed.

## Acceptance criteria

- [ ] `concept-tester` remains a user-facing primary agent with clear
      proof-of-concept responsibilities.
- [ ] `concept-tester` explicitly distinguishes experiment, evidence, proposal,
      future-task drafting, and production implementation.
- [ ] Experiments can be bounded to an approved temporary workspace under
      `/tmp` without granting arbitrary external filesystem write access.
- [ ] Persistent experiment artifacts can be written only to explicitly
      approved repository artifact paths.
- [ ] `concept-tester` cannot write production source, production tests,
      project configuration, context, or `.harpia/tasks/current.md` through its
      concept-specific write boundary.
- [ ] Planned task output is limited to `.harpia/tasks/future/**` and does not
      authorize implementation.
- [ ] `concept-tester` can delegate only when its effective permission plan
      permits subagent spawning, and the child cannot receive broader paths or
      capabilities than the parent invocation.
- [ ] Skills remain unable to broaden permissions.
- [ ] `context-reviewer` remains able to write only `.harpia/context/**`.
- [ ] `context-reviewer` identifies when a new context file is warranted and
      requests explicit operator confirmation before creating it.
- [ ] Without an available confirmation interaction, `context-reviewer` does
      not create the proposed new context file.
- [ ] Existing registry loading, read-only reviewer behavior, context path
      restrictions, and fail-closed path validation remain intact.
- [ ] All changed agent and task-governance content is in English.

## Verification

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations. No live project installation, real harness operation, external
service call, browser run, or production application execution is required.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: explicitly bypassed by the operator for this cycle;
  neither `reviewer` nor `reviewer-2` may be launched.
- Optional gates selected by the operator: none
- Gate selections declined by the operator: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, and `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: explicitly deferred and bypassed for this cycle. The
  operator will inspect the agent text and validate it before any later review,
  handoff, or promotion decision.

The skipped independent reviews, gates, and context-reviewer handoff are an
explicit operator override and are not evidence that those stages passed.

## Worktree plan

Not parallelized. Agent content, permission resolution, registry behavior, and
focused tests share contracts and must remain one bounded changeset.

## Risks and open decisions

- External temporary-workspace support must not weaken the existing
  root-contained path validation or introduce an unbounded `/tmp` write grant.
- Subagent delegation may expose experiment data or commands; the effective
  child plan must remain an intersection and must not inherit broader authority.
- A future task written by `concept-tester` may be mistaken for authorization;
  its planned status and non-authorizing wording must remain explicit.
- The confirmation interaction for new context files is harness-dependent. The
  portable instructions must define the safe fallback when no ask/question
  interaction is available.
- This cycle does not resolve the broader packaged skill-loading limitation.

## Completion evidence

Implementation changed only the five permitted files:

- `libraries/agents/concept-tester.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `tests/test_agent_permissions.py`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py` —
  exit code 0; 21 passed in 0.69 seconds.
- `uv run pytest` — exit code 0; 177 passed in 11.35 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The implementer reported one earlier Ruff formatting failure (exit code 1);
formatting was applied before the fresh architect run, which passed. No
warnings were emitted by the fresh verification commands. No live project
installation, real harness operation, external service call, browser run, or
production application execution was performed.

No reviewer, optional gate, or context-reviewer handoff was run, as explicitly
required by the operator.

## Deviation report and operator disposition

No independent review, optional gate, or context-reviewer handoff is authorized
before the operator reviews the implemented agent text and validates the
behavior. The architect must stop after implementation verification and deliver
the changeset and evidence to the operator. No promotion or corrective cycle may
start without a new explicit operator decision.

### High

#### CONCEPT-PERM-HIGH-001 — Broad artifact scope can write outside artifact areas

- **Source:** Architect verification; focused semantic permission probe.
- **File and line:** `src/harpia/permissions/resolver.py:405-410`;
  `src/harpia/permissions/models.py:79-90`.
- **Violated criterion:** `concept-tester` cannot write production source,
  production tests, project configuration, context, or
  `.harpia/tasks/current.md` through its concept-specific write boundary.
- **Evidence:** An invocation scope with
  `experiment_artifact_paths=(".",)` produces a concept plan for which
  `can_write("src/main.py")`, `can_write(".harpia/tasks/current.md")`, and
  `can_write("README.md")` all return `True`.
- **Cause:** Experiment artifact paths accept the repository-root `"."` and
  intersect them with `"."` without restricting them to an artifact namespace.
- **Impact:** A caller can label the whole repository as an experiment artifact
  scope and bypass the intended separation between evidence and implementation.
- **Potential solution:** Reject `"."` for concept experiment-artifact scopes and
  require an approved artifact subtree, or introduce a distinct typed artifact
  root that cannot include production, context, or current-task paths.
- **Disposition:** Confirmed deviation; pending operator decision. No corrective
  change was started, and no reviewer or gate was launched.

The temporary-workspace path model remains a semantic permission boundary only;
actual harness filesystem enforcement and symlink/TOCTOU behavior were not
validated in this cycle. This limitation is recorded without claiming that
runtime enforcement was verified.

## Correction append 1: context index guide, architect portability, and permission boundary

### Status and operator override

- Status: active
- Origin task: this task, including `CONCEPT-PERM-HIGH-001`
- Authorization: The operator requested an anticipatory correction append on
  2026-11-30, approved updating the general context-index guidance, requested
  that the portable `architect` library match this project's canonical
  architect behavior, and authorized the `python-implementer` to implement the
  append.
- Process override: preserve this task and append the correction scope instead
  of archiving it and opening a separate corrective task. Do not promote this
  task after implementation.
- Review override: do not launch `reviewer`, `reviewer-2`, any optional gate, or
  `context-reviewer`. The operator will inspect the agent and context text
  directly before deciding the next step.

### Included

- Correct `CONCEPT-PERM-HIGH-001` so concept artifact scopes cannot grant
  production, context, or current-task writes.
- Expand `libraries/agents/architect.md` with the canonical Harpia architect
  behavior from this project's architect resource, keeping the portable
  library free of harness-native permission configuration.
- Expand `libraries/agents/context-reviewer.md` with general context routing,
  source precedence, current-state compaction, and new-document confirmation
  behavior.
- Update the Harpia context index and generated project context index with a
  general English guide covering core documents, conditional domain documents,
  ownership, history, and context-document creation.
- Preserve the current canonical agent IDs and registry schema.
- Add or update focused tests for the corrected concept permission boundary and
  any changed agent/resource contracts.

### Excluded

- Promotion of this task or any context-reviewer handoff.
- Independent reviewers and optional gates.
- A new generic skill loader or dynamic plugin system.
- Harness-native architect permission blocks in `libraries/agents/`.
- Application, catalog, MCP, installer, or scaffolding behavior.
- Automatic creation of project-specific optional context documents.

### Correction append whitelist

- `.harpia/tasks/current.md`
- `.harpia/context/index.md`
- `templates/project/.harpia/context/index.md`
- `libraries/agents/architect.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_registry.py` only if required by the resource contract
- new focused tests under `tests/` only when required by this append

### Correction append acceptance criteria

- [ ] An explicitly approved concept artifact scope cannot include `"."` or
      otherwise allow writes to production source, context, or
      `.harpia/tasks/current.md`.
- [ ] The concept permission regression is covered by a focused test.
- [ ] The portable architect library contains the canonical English Harpia
      coordination, planning, review-selection, deviation, correction, and
      promotion-boundary behavior.
- [ ] The portable architect library does not contain harness-native permission
      syntax.
- [ ] The context-reviewer instructions define a general context taxonomy and
      source precedence without assuming a specific technology stack.
- [ ] The context-reviewer instructions require compaction and replacement of
      stale `current_state` facts instead of chronological accumulation.
- [ ] New context files require an operator confirmation interaction, with a
      safe report-only fallback when no interaction tool is available.
- [ ] The Harpia and generated-project indexes explain core documents,
      conditional documents, document ownership, historical task separation,
      and the criteria for proposing a new context file.
- [ ] All maintained content remains in English.
- [ ] No reviewer, gate, context handoff, or promotion is performed.

### Correction append verification

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations. The architect must inspect the final whitelist and verification
evidence, then stop for operator review. No promotion or further correction may
start without a new explicit operator decision.

### Correction append completion evidence

The implementer changed only the correction append whitelist:

- `.harpia/context/index.md`
- `libraries/agents/architect.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `templates/project/.harpia/context/index.md`
- `tests/test_agent_permissions.py`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py` —
  exit code 0; 23 passed in 0.55 seconds.
- `uv run pytest` — exit code 0; 179 passed in 11.44 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The implementer reported one earlier full-test failure caused by an outdated
`"Not created"` assertion; it was corrected and the rerun passed. The fresh
architect commands emitted no warnings. No live project installation, real
harness operation, external service call, browser run, or production
application execution was performed.

No reviewer, optional gate, or context-reviewer handoff was run. The task was
not promoted, committed, or pushed.

### Correction append limitations and pending operator review

- Temporary-workspace filesystem enforcement and symlink/TOCTOU behavior remain
  semantic-only and were not validated against a real harness.
- Persistent concept artifacts are currently constrained to
  `.harpia/experiments/**`. This is safe and tested, but the operator should
  confirm whether the portable contract should also allow another explicitly
  approved repository artifact namespace such as `artifacts/**`.
- The operator must review the ported architect text, context-reviewer text,
  both index guides, and the corrected permission boundary before any
  promotion or further correction decision.

## Correction append 2: portable Git policy and expanded context catalog

### Status and operator override

- Status: active
- Origin task: this task and its previous correction append
- Authorization: The operator approved this append on 2026-11-30 after
  reviewing the sibling repository context trees and the current project
  initialization flow.
- Process boundary: keep this work as an append to the current task. Do not
  promote the task.
- Review boundary: preserve the prior operator decision. Do not launch
  `reviewer`, `reviewer-2`, optional gates, or `context-reviewer`. Stop after
  architect verification for direct operator review.

### Included

- Remove repository-specific Git and worktree authority assumptions from the
  portable `libraries/agents/architect.md`.
- Keep the portable architect instruction limited to following the active
  repository and harness Git policy without inventing authority.
- Remove the one-off repository-specific future-task override from the
  portable architect resource.
- Expand both context indexes with a general candidate catalog of context
  documents, their responsibilities, creation conditions, and status.
- Make the candidate catalog distinguish architecture, modules, feature maps,
  database structure, data ownership, contracts, integrations, operations,
  security, observability, testing, design, configuration, workflows,
  performance, compatibility, migrations, and glossary concerns.
- Update `context-reviewer` to route new-document proposals through the index
  candidate catalog and to compact `current_state.md` by moving detailed facts
  to the owning document.
- Preserve the current initialization behavior: create only the five core
  context documents; do not materialize optional candidate documents.
- Add focused resource/content tests only when required to verify the changed
  portable contracts.

### Excluded

- Creating optional context documents during `harpia init`.
- Dynamic context discovery, plugin loading, or a generic document manifest.
- Changing the initialization transaction or project writer behavior.
- Application, catalog, MCP, installer, scaffolding, or permission behavior.
- A repository-wide Git policy change.
- Promotion, independent review, optional gates, or context-reviewer handoff.

### Correction append 2 whitelist

- `.harpia/tasks/current.md`
- `.harpia/context/index.md`
- `templates/project/.harpia/context/index.md`
- `libraries/agents/architect.md`
- `libraries/agents/context-reviewer.md`
- `tests/test_agent_registry.py`
- new focused agent/content tests under `tests/` only when required

### Correction append 2 acceptance criteria

- [ ] The portable architect does not claim universal authority to create
      branches or worktrees, merge, rebase, reset, fetch, pull, tag, commit, or
      push.
- [ ] The portable architect instructs the agent to follow the active
      repository, harness, and operator Git policy and not invent missing
      authority.
- [ ] The one-off 2026-11-28 future-task override is absent from the portable
      architect resource.
- [ ] The Harpia context index contains a broad English candidate catalog with
      each candidate's function, creation condition, and status.
- [ ] The generated project context index contains the same general catalog
      without creating the optional files.
- [ ] The catalog distinguishes architecture from module ownership and feature
      navigation, and distinguishes database structure from broader data
      ownership and lifecycle.
- [ ] `context-reviewer` uses the index catalog when proposing a new document
      and compacts `current_state.md` instead of appending chronology.
- [ ] `harpia init` still creates exactly the five core context documents and
      does not create optional catalog entries.
- [ ] All maintained content remains in English.
- [ ] No reviewer, gate, context handoff, or promotion is performed.

### Correction append 2 verification

- `uv run pytest tests/test_agent_registry.py tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations. The architect must inspect the final whitelist and fresh
verification evidence, then stop for operator review. No promotion or further
correction may start without a new explicit operator decision.

### Correction append 2 completion evidence

The implementer changed only the correction append 2 whitelist:

- `.harpia/context/index.md`
- `libraries/agents/architect.md`
- `libraries/agents/context-reviewer.md`
- `templates/project/.harpia/context/index.md`
- `tests/test_agent_registry.py`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py tests/test_init.py` — exit code 0;
  20 passed in 1.48 seconds.
- `uv run pytest` — exit code 0; 180 passed in 11.82 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The implementer reported one transient Ruff formatting failure caused by a test
line exceeding the configured length; it was corrected before the final
verification. The fresh architect commands emitted no warnings. No live project
installation, real harness operation, external service call, browser run, or
production application execution was performed.

No reviewer, optional gate, or context-reviewer handoff was run. The task was
not promoted, committed, or pushed.

### Correction append 2 limitations and pending operator review

- The portable architect now defers Git authority to the active repository,
  harness, and operator policy; no repository-specific Git workflow was tested
  because this append changes documentation only.
- Optional context documents remain catalog entries and are not materialized by
  initialization.
- The operator must review the portable Git guidance, the expanded context
  catalog, and the context-reviewer routing rules before any promotion or
  further correction decision.

## Correction append 3: flexible frontend and backend implementation agents

### Status and operator override

- Status: active
- Origin task: this task and its previous correction appends
- Authorization: The operator approved this append on 2026-11-30 and
  authorized implementation of the revised frontend and backend developer
  contracts.
- Process boundary: keep this work as an append to the current task. Do not
  promote the task.
- Review boundary: preserve the prior operator decision. Do not launch
  `reviewer`, `reviewer-2`, optional gates, or `context-reviewer`. Stop after
  architect verification for direct operator review.

### Included

- Replace the placeholder `frontend-developer` instructions with a portable
  delegated implementation contract.
- Replace the placeholder `backend-developer` instructions with a portable
  delegated implementation contract.
- Make production-code TDD mandatory and explicit:
  RED, GREEN, REFACTOR must be evidenced for production behavior; if the task
  cannot support that sequence, the agent must stop and report the blocker
  rather than silently bypassing it.
- Require the final task report to be printed in the agent's terminal response.
- Instruct the agents not to create report files unless the active task
  explicitly requests a written report.
- Keep technical patterns flexible: direct HTTP, signals, services, facades,
  database access, migrations, queues, and other mechanisms are allowed when
  required by the task, selected skills, or verified project conventions.
- Define `frontend-developer` as the technical integrator of approved visual
  direction, not the owner of visual exploration or design-system decisions.
- Define `backend-developer` as an implementation role that may work on APIs,
  integrations, persistence, migrations, and tests when the task authorizes
  those areas.
- Keep only authority, safety, task-scope, and evidence boundaries mandatory.
- Add focused resource-content tests only when required to verify these
  contracts.

### Excluded

- Framework-specific instructions for Angular, React, Spring, Laravel, Node,
  Python, SQL, or any other stack.
- Universal prohibitions against direct HTTP, signals, services, facades,
  database access, migrations, queues, or other implementation mechanisms.
- Creating or changing technology skills.
- Changes to permission profiles, registry schema, initialization, planner,
  application, catalog, MCP, installer, or scaffolding behavior.
- Promotion, independent review, optional gates, or context-reviewer handoff.

### Correction append 3 whitelist

- `.harpia/tasks/current.md`
- `libraries/agents/frontend-developer.md`
- `libraries/agents/backend-developer.md`
- `tests/test_agent_registry.py` only if required by the resource contract
- new focused agent/content tests under `tests/` only when required

### Correction append 3 acceptance criteria

- [ ] Both agents are written in English and remain portable across stacks.
- [ ] Both agents require an active, authorized task and respect its whitelist
      and component scope.
- [ ] Both agents explicitly require RED, GREEN, and REFACTOR for production
      code.
- [ ] Neither agent silently bypasses production TDD; an unsupported TDD flow
      is reported as a blocker unless an explicit operator decision changes it.
- [ ] Both agents print their completion report in the terminal response and
      do not create report files unless the task explicitly requests one.
- [ ] `frontend-developer` can technically implement and integrate UI,
      components, state/signals, HTTP, forms, routes, styles, and tests when
      authorized, without owning independent visual direction.
- [ ] `backend-developer` can implement APIs, integrations, persistence,
      migrations, queues, and tests when authorized, without universal
      mechanism-specific prohibitions.
- [ ] Direct implementation mechanisms remain governed by task scope, skills,
      project conventions, and safety boundaries rather than blanket agent
      prohibitions.
- [ ] Neither agent creates or promotes tasks, invokes other agents, commits,
      pushes, deploys, or claims unrun gates.
- [ ] All maintained agent and test content remains in English.
- [ ] No reviewer, gate, context handoff, or promotion is performed.

### Correction append 3 verification

- `uv run pytest tests/test_agent_registry.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations in the terminal response. The architect must inspect the final
whitelist and fresh verification evidence, then stop for operator review. No
promotion or further correction may start without a new explicit operator
decision.

## Promotion evidence

The operator approved promotion on 2026-11-30. The final `context-reviewer`
handoff completed before promotion and modified only:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`

`.harpia/context/index.md` was inspected and required no additional change.
The context reviewer corrected the stale full-suite count from 173 to 184,
recorded the finalized portable agent and permission facts, and preserved the
authoritative context catalog. No new context documents were created.

The architect reviewed the context-only diff and found it factual and aligned
with the final code, focused tests, approved operator decisions, harness-neutral
resolver behavior, and accepted unsupported-harness limitation.

Final context validation:

- `git diff --check -- .harpia/context` — exit code 0; no output.

The task is promoted. No commit or push was performed. The unrelated untracked
`docs/ollaya-gate-selection.md` remains outside this task and was not promoted
as part of this changeset.

## Independent review reports and consolidated deviation report

### Review execution

- `reviewer` and `reviewer-2` completed independent initial reviews.
- Optional gates selected: none.
- No reviewer, gate, or context-reviewer modified files, committed, pushed, or
  promoted the task.
- Both reviewer reports identify model identity as OpenAI GPT-5.6 Luna.
  Cross-family diversity with the implementer and between reviewers is unknown
  and is not claimed.
- Fresh architect verification remains:
  - focused registry tests: 6 passed;
  - full suite: 181 passed;
  - Ruff, mypy, `git diff --check`, and wheel build passed.

### High

#### HARPIA-REVIEW-HIGH-001 — Delegation does not intersect typed concept scopes

- **Source:** `reviewer` independent review; architect reproduction.
- **File and line:** `src/harpia/permissions/resolver.py:107-120,127-134`.
- **Violated criterion:** A delegated child cannot receive broader paths or
  capabilities than the parent invocation; delegation must preserve typed scope
  intersections.
- **Evidence:** A parent with `.harpia/experiments/run-1` can delegate a child
  boundary containing only `.harpia/experiments/child`. The resulting child
  can still write `.harpia/experiments/run-1/other.json` and cannot write the
  requested child path. The typed artifact intersection is stored as metadata,
  but is not used to narrow `write_paths`.
- **Cause:** `delegate()` intersects typed artifact and future-task metadata
  separately while `_apply_boundary()` receives only `boundary.write_paths`.
- **Impact:** A delegated specialist can retain broader parent artifact or
  future-task write access than the child scope requested.
- **Potential solution:** Derive the child write paths from the intersected
  typed scopes, or require and validate corresponding child `write_paths`;
  add regression tests for narrower artifact, future-task, and temporary
  scopes.
- **Disposition:** Confirmed deviation; corrective decision pending. No
  correction started.

#### HARPIA-REVIEW-HIGH-002 — Absolute `/tmp` paths match the repository wildcard

- **Source:** `reviewer` independent review; corrected architect reproduction.
- **File and line:** `src/harpia/permissions/resolver.py:141-152`.
- **Violated criterion:** Existing fail-closed path validation must remain
  intact; absolute paths outside an approved temporary workspace must not gain
  access through a repository-root wildcard.
- **Evidence:** The reviewer's exact `/etc/passwd` example is rejected by the
  current `/tmp` fallback. However, `_contains()` accepts an absolute
  `/tmp/other/file` candidate against `scope == "."`; a concept plan can read
  that path, and an implementation plan with task/component write scope `"."`
  can write it. The absolute path is not a caller-approved temporary workspace.
- **Cause:** The shared containment fallback permits `/tmp` candidates to reach
  the universal relative `"."` scope.
- **Impact:** Absolute paths outside the approved workspace can bypass the
  intended project-root or temporary-workspace boundary.
- **Potential solution:** Handle approved temporary paths in a separate
  containment branch and never let `"."` match absolute candidates; add
  absolute-path read and write regression tests.
- **Disposition:** Confirmed deviation with corrected evidence; corrective
  decision pending. No correction started.

### Medium

#### HARPIA-REVIEW-MEDIUM-001 — Temporary workspace enforcement is omitted from harness degradation

- **Source:** `reviewer` independent review; architect reproduction.
- **File and line:** `src/harpia/permissions/resolver.py:445-458`.
- **Violated criterion:** Temporary workspaces must remain bounded and the plan
  must not claim path enforcement when the selected harness cannot enforce it.
- **Evidence:** With only `/tmp/harpia-concept-1` as the temporary workspace and
  `HarnessCapabilities(path_scopes=False)`, the plan still allows writes,
  reports `harness_enforced_path_scopes=True`, and emits no degradation.
- **Cause:** `bounded_paths` checks only `read_paths` and `write_paths`, not
  `temporary_workspace_paths`.
- **Impact:** The effective plan can report a bounded temporary workspace as
  enforceable when the selected harness cannot enforce its boundary.
- **Potential solution:** Include temporary workspace paths in bounded-path
  detection and fail closed or report degradation when path scopes are absent;
  add focused regression coverage.
- **Disposition:** Confirmed deviation; corrective decision pending. No
  correction started.

#### CTX-001 — Context candidate catalog is duplicated and incomplete

- **Source:** `reviewer-2` independent review; architect inspection.
- **File and line:** `.harpia/context/index.md:21-58`;
  `templates/project/.harpia/context/index.md:21-70`.
- **Violated criterion:** Both indexes must provide one coherent general
  context catalog with routing information.
- **Evidence:** `api.md` appears as an example but not as a formal catalog row.
  The generated-project index also retains a separate older optional-document
  table, duplicating the catalog and presenting overlapping status information.
- **Cause:** The catalog expansion retained the earlier optional-document table
  and did not add every example to the authoritative catalog.
- **Impact:** `context-reviewer` may encounter competing or incomplete routing
  information when proposing a new document.
- **Potential solution:** Add `api.md` to the formal catalog and remove or
  reconcile the duplicate optional table, leaving one authoritative candidate
  list in each index.
- **Disposition:** Confirmed deviation; corrective decision pending. No
  correction started.

### Informational

#### CTX-STALE-001 — Current-state test count is stale

- **Source:** `reviewer` independent review; architect inspection.
- **File and line:** `.harpia/context/current_state.md:151-154`.
- **Violated criterion:** Current context must describe the verified current
  repository state.
- **Evidence:** The document reports 173 tests while the fresh full suite
  reports 181 tests.
- **Cause:** The context snapshot was not updated after later agent-resource
  tests were added.
- **Impact:** The context contains a stale verification count.
- **Potential solution:** Update the current-state snapshot during the eventual
  context-reviewer handoff, without adding chronology.
- **Disposition:** Confirmed informational observation; deferred to the
  context-reviewer handoff and not correction scope yet.

### Rejected, out-of-scope, and environment observations

- The reviewer's exact claim that `/etc/passwd` is readable is rejected by
  direct reproduction; the broader `/tmp` wildcard boundary issue is confirmed
  separately as `HARPIA-REVIEW-HIGH-002`.
- Symlink/TOCTOU and real harness filesystem enforcement remain unvalidated
  environment limitations, not independently confirmed deviations in this
  report.
- `docs/ollaya-gate-selection.md` is an unrelated untracked file outside the
  task whitelist. It is classified as out-of-scope/environment and was not
  attributed to this changeset.

## Operator disposition required

The task is decision-pending. The operator must choose one of:

1. approve with the confirmed residual findings accepted;
2. request a corrective append limited to selected findings; or
3. provide another explicit disposition.

No automatic correction, context-reviewer handoff, or promotion will occur.

## Correction append 5: scope intersection and authoritative context catalog

### Status and operator disposition

- Status: active
- Origin task: this task and its previous correction appends
- Authorization: The operator requested correction on 2026-11-30 and accepted
  the recommended solutions for `HARPIA-REVIEW-HIGH-001`,
  `HARPIA-REVIEW-HIGH-002`, and `CTX-001`.
- Harness decision: the two permission findings are defects in Harpia's typed
  semantic resolver, not OpenCode-only behavior. The current supported
  `OpenCode`, `Codex`, and `Claude Code` capability declarations all expose
  `path_scopes=True`; the correction applies once at the shared resolver layer.
- Rejected finding: `HARPIA-REVIEW-MEDIUM-001` is rejected by the operator and
  remains out of correction scope. Harpia will not weaken agent capabilities
  solely because a hypothetical harness cannot enforce a restriction.
- Deferred context observation: `CTX-STALE-001` remains deferred to the final
  `context-reviewer` handoff at the end of the task. No current-state context
  update is part of this correction append.
- Process boundary: keep this work as an append to the current task. Do not
  promote the task during correction.
- Review boundary: after implementation and fresh architect verification,
  rerun `reviewer` and `reviewer-2` independently on this correction scope,
  with no optional gates. Do not call `context-reviewer` until the operator
  approves the corrected deviation report.

### Included

- Fix typed artifact, future-task, and temporary-workspace intersections in
  delegated child plans so child write authority cannot retain the parent's
  broader typed scope.
- Prevent relative repository wildcard `"."` from matching absolute paths;
  allow absolute paths only through an explicitly approved temporary workspace
  scope.
- Add focused regression tests for child scope narrowing and absolute path
  containment.
- Make the context index the single authoritative catalog of candidate context
  documents.
- Add `api.md` to the formal catalog with function, creation condition, and
  status.
- Remove the duplicate older optional-document table from the generated
  project index.
- Update `context-reviewer` to treat the index catalog as the only source for
  candidate document routing.
- Preserve `harpia init` creation of exactly the five core documents.

### Excluded

- Any change for `HARPIA-REVIEW-MEDIUM-001` or hypothetical unsupported-harness
  path enforcement.
- Updating `.harpia/context/current_state.md`; that belongs to the final
  context-reviewer handoff.
- OpenCode-, Codex-, or Claude-Code-specific permission implementation.
- Application, catalog, MCP, installer, scaffolding, or unrelated task changes.
- Optional gates, automatic context handoff, or promotion.

### Correction append 5 whitelist

- `.harpia/tasks/current.md`
- `.harpia/context/index.md`
- `templates/project/.harpia/context/index.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/resolver.py`
- `src/harpia/permissions/models.py` only if required by the shared semantic
  boundary
- `tests/test_agent_permissions.py`
- `tests/test_agent_registry.py` only if required by the catalog contract
- new focused tests under `tests/` only when required

### Correction append 5 acceptance criteria

- [ ] A delegated child receives only the intersection of the parent's and
      child's typed artifact, future-task, and temporary-workspace scopes.
- [ ] A child cannot retain a parent's broader artifact or future-task write
      path when its typed scope is narrower.
- [ ] `"."` never matches an absolute path.
- [ ] An absolute path is writable only when it belongs to the explicitly
      approved temporary workspace scope.
- [ ] Absolute-path containment has focused regression coverage.
- [ ] `HARPIA-REVIEW-MEDIUM-001` receives no corrective behavior or capability
      reduction.
- [ ] Each context index has exactly one authoritative candidate catalog.
- [ ] `api.md` is a formal catalog entry in both indexes.
- [ ] The generated project index no longer contains a duplicate candidate
      table.
- [ ] `context-reviewer` routes candidate proposals exclusively through the
      index catalog.
- [ ] `harpia init` still creates exactly the five core context documents.
- [ ] `CTX-STALE-001` remains deferred to final context maintenance.
- [ ] No reviewer or gate runs before implementation verification; after
      correction verification, only the independent reviewer pair is rerun.
- [ ] No promotion occurs.

### Correction append 5 verification

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

After implementation, the architect must run the commands above, record exact
evidence, and launch only `reviewer` and `reviewer-2` independently for this
correction scope. The operator must decide the resulting deviation report
before the final context-reviewer handoff or promotion.

### Correction append 5 completion evidence

The implementer changed only the correction append 5 whitelist:

- `.harpia/context/index.md`
- `libraries/agents/context-reviewer.md`
- `src/harpia/permissions/resolver.py`
- `templates/project/.harpia/context/index.md`
- `tests/test_agent_permissions.py`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py tests/test_agent_permissions.py tests/test_init.py` —
  exit code 0; 43 passed in 1.25 seconds.
- `uv run pytest` — exit code 0; 184 passed in 12.15 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The implementer reported one initial targeted failure caused by outdated
assertions; the assertions were corrected before the final verification. The
fresh architect commands emitted no warnings. No live project installation,
real harness operation, external service call, browser run, or production
application execution was performed.

The unrelated untracked `docs/ollaya-gate-selection.md` remains outside the
whitelist and was not changed.

### Correction append 5 review reports and consolidated disposition

- `reviewer` and `reviewer-2` completed independent corrective-scope reviews.
- No optional gates were selected.
- Cross-family review diversity could not be confirmed; both reviewer reports
  identify OpenAI GPT-5.6 Luna and no diversity is claimed.
- No reviewer, gate, context-reviewer, implementer, or architect modified files
  during review; no commit, push, or promotion occurred.

#### Resolved High findings

- `HARPIA-REVIEW-HIGH-001` — Delegated artifact, future-task, and temporary
  workspace scopes now narrow child write authority through typed
  intersections. Verified by resolver inspection and focused tests.
- `HARPIA-REVIEW-HIGH-002` — Relative `"."` no longer matches absolute paths;
  absolute access requires an approved temporary workspace. Verified by
  resolver inspection, supported harness semantic checks, and focused tests.

#### Resolved Medium finding

- `CTX-001` — Both indexes now have one authoritative catalog including
  `api.md`; the duplicate optional-document table was removed, and
  `context-reviewer` routes candidate proposals exclusively through the index.

#### Resolved Informational finding

- `CTX-ROUTING-001` — Context-reviewer routing authority is explicitly defined
  by the index catalog and does not treat the catalog as creation permission.

#### Rejected and deferred observations

- `HARPIA-REVIEW-MEDIUM-001` — Rejected by explicit operator disposition and
  not reopened. No capability reduction or unsupported-harness degradation
  behavior was added. Supported OpenCode, Codex, and Claude Code continue to
  declare `path_scopes=True`; the corrected resolver remains harness-neutral.
- `CTX-STALE-001` — Deferred to the final context-reviewer handoff. No
  `.harpia/context/current_state.md` update was made in this correction.
- Symlink/TOCTOU and real harness filesystem enforcement remain environment
  limitations and were not claimed as verified.

### Operator approval required

The correction append has no remaining Critical, High, Medium, or Low
deviations within its accepted scope. The task remains decision-pending. The
operator must approve the corrected deviation report before the final
`context-reviewer` handoff. No context handoff or promotion has occurred.

## Operator approval and final context handoff

- On 2026-11-30, the operator approved the corrected deviation report and
  authorized promotion.
- Final `context-reviewer` handoff is authorized and required before promotion.
- No commit or push is authorized or requested.

### Correction append 4 completion evidence

The implementer changed only:

- `libraries/agents/design-specialist.md`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py` — exit code 0; 6 passed in
  0.51 seconds.
- `uv run pytest` — exit code 0; 181 passed in 10.67 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The fresh architect commands emitted no warnings. No live project installation,
real harness operation, external service call, browser run, or production
application execution was performed.

An unrelated untracked file, `docs/ollaya-gate-selection.md`, is present in the
working tree. It was not created or modified by this append and remains outside
the whitelist and verification scope.

No reviewer, optional gate, or context-reviewer handoff was run. The task was
not promoted, committed, or pushed.

### Correction append 4 limitations and pending operator review

- The design resource defines a portable visual-design role; framework-specific
  visual behavior remains delegated to selected skills and project context.
- No browser or production integration was run because this was a
  documentation-only resource change.
- The operator must review the design-specialist contract and its separation
  from frontend technical integration before any promotion or further
  correction decision.

## Review authorization

- Authorization: The operator authorized proceeding to independent review on
  2026-11-30 after the prototype agent set was configured.
- Selected independent reviewers: `reviewer` and `reviewer-2`.
- Optional gates selected: none.
- Optional gates declined: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `catalog-curator`, and `design-reviewer`.
- Context reviewer: deferred until the operator approves the consolidated
  deviation report; no promotion is authorized in this phase.
- The previous operator bypass of reviewers is superseded only for this review
  phase. The no-gate and no-promotion boundaries remain active.
- Reviewer reports must remain independent until both initial reports are
  complete. No reviewer or gate may edit files, commit, push, or promote.

### Correction append 3 completion evidence

The implementer changed only the correction append 3 whitelist:

- `libraries/agents/frontend-developer.md`
- `libraries/agents/backend-developer.md`
- `tests/test_agent_registry.py`

Fresh architect verification:

- `uv run pytest tests/test_agent_registry.py` — exit code 0; 6 passed in
  0.61 seconds.
- `uv run pytest` — exit code 0; 181 passed in 12.06 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.
- `uv build --wheel` — exit code 0; wheel built successfully.

The implementer reported an expected initial RED failure and one unavailable
plain `python` command; the final verification used `uv run` and passed. The
fresh architect commands emitted no warnings. No live project installation,
real harness operation, external service call, browser run, or production
application execution was performed.

No reviewer, optional gate, or context-reviewer handoff was run. The task was
not promoted, committed, or pushed.

### Correction append 3 limitations and pending operator review

- The frontend and backend resources define portable role contracts only;
  framework and stack behavior remains delegated to selected skills and project
  context.
- Production TDD is mandatory in the resource instructions, but no production
  task was executed in this documentation-only append.
- The operator must review both developer resources and their flexible
  mechanism/TDD/reporting boundaries before any promotion or further correction
  decision.

## Correction append 4: configure the design specialist

### Status and operator override

- Status: active
- Origin task: this task and its previous correction appends
- Authorization: The operator authorized this append on 2026-11-30 and
  delegated the implementation to `python-implementer`.
- Process boundary: keep this work as an append to the current task. Do not
  promote the task.
- Review boundary: preserve the prior operator decision. Do not launch
  `reviewer`, `reviewer-2`, optional gates, or `context-reviewer`. Stop after
  architect verification for direct operator review.

### Included

- Replace the placeholder `libraries/agents/design-specialist.md` with a
  portable delegated visual-design contract.
- Define the specialist as the owner of visual exploration, screen design,
  visual proposals, prototypes, tokens, composition, and visual evidence within
  the authorized task and component scopes.
- Allow the specialist to create visual prototypes, assets, styles, browser
  evidence, and temporary or persistent design artifacts when explicitly
  authorized by the task.
- Keep technical implementation integration with `frontend-developer`; the
  design specialist must not silently assume ownership of functional frontend,
  backend, HTTP, persistence, or business-rule implementation.
- Permit browser or local integration checks when the task and selected skills
  require them; do not impose a universal prohibition on direct technical
  mechanisms used to validate a design.
- Require the specialist to distinguish visual proposal, prototype, and
  production-ready implementation.
- Require the completion report in the terminal response and prohibit report
  files unless the active task explicitly requests them.
- Add focused resource-content tests only when required by the changed contract.

### Excluded

- Framework-specific design rules, visual tokens, fonts, colors, or product
  identity that belong to selected skills or project context.
- Functional API, backend, persistence, authorization, or domain implementation.
- Automatic frontend integration of an unapproved design proposal.
- Universal prohibitions against browser, HTTP, local fixtures, screenshots, or
  other mechanisms needed for visual validation.
- Permission-profile, registry-schema, initialization, planner, application,
  catalog, MCP, installer, or scaffolding changes.
- Promotion, independent review, optional gates, or context-reviewer handoff.

### Correction append 4 whitelist

- `.harpia/tasks/current.md`
- `libraries/agents/design-specialist.md`
- `tests/test_agent_registry.py` only if required by the resource contract
- new focused agent/content tests under `tests/` only when required

### Correction append 4 acceptance criteria

- [ ] `design-specialist` remains a delegated, portable agent using the existing
      `design` permission profile.
- [ ] The resource clearly assigns visual exploration, screen design,
      prototypes, visual artifacts, and visual evidence to the specialist.
- [ ] The resource clearly separates design ownership from frontend technical
      integration and functional application behavior.
- [ ] The specialist may use task-authorized browser, local integration,
      fixtures, screenshots, and other appropriate validation mechanisms.
- [ ] The specialist does not invent product claims, data, API contracts,
      business rules, or production behavior.
- [ ] The specialist distinguishes proposal/prototype evidence from production
      approval and implementation.
- [ ] The completion report is printed in the terminal, and report files are
      created only when explicitly requested by the task.
- [ ] The resource remains English and stack-portable.
- [ ] No reviewer, gate, context handoff, or promotion is performed.

### Correction append 4 verification

- `uv run pytest tests/test_agent_registry.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations in the terminal response. The architect must inspect the final
whitelist and fresh verification evidence, then stop for operator review. No
promotion or further correction may start without a new explicit operator
decision.
