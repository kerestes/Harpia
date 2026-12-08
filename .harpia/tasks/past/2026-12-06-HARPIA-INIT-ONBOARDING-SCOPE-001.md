---
signature_version: 2
task_id: HARPIA-INIT-ONBOARDING-SCOPE-001
kind: standard
status: promoted
date: '2026-12-06'
module: project-initialization
objective: Restrict harpia init to the mode-selected planner or adopter onboarding
  agent
scope_summary: Remove architect, concept-tester, and optional gate materialization
  from init while preserving canonical agents in implement_stack and dev setup
keywords:
- adopter
- agent-materialization
- canonical-agents
- harpia-init
- planner
- scope-correction
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: >-
  Promoted the init-onboarding scope correction: harpia init now materializes
  only planner or adopter onboarding plus the existing reviewer and context
  scaffolding, while implement_stack and harpia dev setup retain canonical
  agent materialization. Three non-blocking test-coverage limitations were
  accepted as residuals.
verification_summary: >-
  78 focused tests and 650 full-suite tests passed; Ruff, mypy for 81 source
  files, and git diff checks passed. Independent reviewers and selected gates
  completed, advisory finding analysis returned human_review_required without
  automatic action, and final context handoff completed.
source_path: .harpia/tasks/current.md
---

# Task: Restrict init to planner or adopter onboarding

## Lifecycle events

```yaml
events:
  - type: previous-promoted-task-archived
    date: '2026-12-06'
    summary: >-
      The previously promoted canonical-agent task was preserved at
      .harpia/tasks/past/2026-12-06-HARPIA-CANONICAL-AGENT-GOVERNANCE-001.md
      before this new task was created.
  - type: task-signature-created
    date: '2026-12-06'
    summary: >-
      The signed task header was produced by Harpia sign_task before the active
      task was written.
  - type: canonical-cycle-authorized
    date: '2026-12-06'
    summary: >-
      The operator explicitly authorized the canonical development cycle for
      this correction plan.
  - type: operator-gate-selection
    authorized_at: '2026-12-06'
    authorized_by: operator
    scope: >-
      Optional gates for HARPIA-INIT-ONBOARDING-SCOPE-001.
    selected_gates:
      - mcp-specialist
      - qa-engineer
    skipped_stages:
      - select_gates
    reason: >-
      The operator directly selected mcp-specialist and qa-engineer.
  - type: operator-bypass
    authorized_at: '2026-12-06'
    authorized_by: operator
    scope: >-
      Gate-selector invocation for HARPIA-INIT-ONBOARDING-SCOPE-001.
    skipped_stages:
      - select_gates
    reason: >-
      Direct operator gate selection was explicit; no selector result is
      treated as evidence.
  - type: operator-disposition
    date: '2026-12-06'
    summary: >-
      The operator approved promotion with the three non-blocking Low test
      coverage findings accepted as residuals. The passing test commands remain
      valid evidence; the accepted gaps do not authorize a correction cycle.
    accepted_residuals:
      - HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-001
      - HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-002
      - HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-003
    informational_dispositions:
      - HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-001: accepted-no-action
      - HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-002: context-handoff-required
      - HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-003: promotion-integration-required
      - HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-004: accepted-out-of-scope
      - HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-005: rejected-out-of-scope
    correction_started: false
  - type: context-review
    date: '2026-12-06'
    summary: >-
      The context-reviewer updated current_state.md, architecture.md, and
      decisions.md with the verified init onboarding boundary, retained
      canonical materialization paths, and accepted coverage limitations.
      index.md and modules.md required no change.
  - type: promotion
    date: '2026-12-06'
    summary: >-
      The task was promoted after fresh verification, independent reviews,
      selected gates, operator approval with accepted residuals, advisory
      finding analysis, and architect validation of the context-only diff.
```

## Status and authorization

- Status: promoted.
- Type: standard.
- Authorization: The operator approved the correction plan and explicitly
  authorized the canonical development cycle on 2026-12-06.
- Origin task: none.
- Replacement task: none.
- Task-authoring skill: loaded before authoring this task.
- Previous promoted task: archived without rewriting its history.
- Optional gates selected directly by the operator:
  `mcp-specialist` and `qa-engineer`.
- The direct gate selection is not evidence that `select_gates` passed.

## Objective

Correct `harpia init` so that its onboarding materialization is mode-specific:

1. Starter-only projects materialize `planner`.
2. Projects with existing code materialize `adopter`.
3. `architect`, `concept-tester`, and optional governance gates are not
   materialized or added to the initial project inventory by `harpia init`.
4. The canonical agent set remains unchanged for `implement_stack` and
   `harpia dev setup`.

The existing reviewer pair and `context-reviewer` remain part of the current
initialization scaffolding unless directly affected by the bounded correction.

## Context and approved decisions

- `harpia init` selects planner for starter-only projects and adopter for
  adoption-mode projects.
- `implement_stack` and `harpia dev setup` use the canonical project-agent
  profile independently of `harpia init`.
- Existing native targets must be preserved unless an explicit replacement was
  already requested by the initialization interaction.
- The bounded project writer remains the filesystem application boundary.
- All maintained repository content and tests remain in English.

## Scope and non-goals

### Included

- Removing canonical-agent planning from the `harpia init` use case.
- Removing the canonical user-facing agents and optional gates from the initial
  `harpia init` inventory.
- Regression tests for starter and adoption initialization.
- Tests confirming that `implement_stack` and developer setup retain their
  canonical-agent behavior.

### Excluded

- Changes to `implement_stack`.
- Changes to `harpia dev setup`.
- Changes to planner, adopter, reviewer, or context-reviewer contracts.
- Deletion or migration of existing native agent files.
- Changes to MCP schemas, gate-selection behavior, permissions, catalogs,
  installers, or registry semantics.
- Changes to the unrelated Harpia project.

## Permitted files

- `src/harpia/engine/use_cases/initialize_project.py`
- `tests/test_init.py`
- `tests/test_agent_materialization.py`
- `tests/test_dev_setup.py`
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final
  `context-reviewer` handoff

No other files are authorized without stopping and reporting a scope conflict.

## Acceptance criteria

- [x] Starter-mode `harpia init` creates `planner` and does not create native
      `architect`, `concept-tester`, or optional-gate files.
- [x] Adoption-mode `harpia init` creates `adopter` and does not create native
      `architect`, `concept-tester`, or optional-gate files.
- [x] Starter and adoption project inventories exclude `architect`,
      `concept-tester`, and all five optional gates.
- [x] The existing `reviewer`, `reviewer-2`, and `context-reviewer` initialization
      behavior remains intact.
- [x] Existing native files are not deleted by this correction.
- [x] `implement_stack` still selects and materializes its canonical agents.
- [x] `harpia dev setup` still materializes its approved canonical contributor
      profile.
- [x] Focused tests cover both init modes and the preserved non-init paths.
- [x] The full test suite and all declared static checks pass.

## Verification

```text
.venv/bin/python -m pytest tests/test_init.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_agent_registry.py
.venv/bin/python -m pytest
.venv/bin/python -m ruff check src/harpia/engine/use_cases/initialize_project.py src/harpia/agents/materialization.py tests/test_init.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_agent_registry.py
.venv/bin/python -m mypy
git diff --check
```

Verification must record exact commands, exit codes, warnings, and limitations.
The complete suite is a hard gate before review launch or promotion. No live
Ollaya or native harness interoperability call is part of automated
verification.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Selected optional gates: `mcp-specialist` and `qa-engineer`.
- Context reviewer: required after implementation, verification, and review.
- Model-family diversity is not claimed unless independently established.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this task before acting.

## Risks and open decisions

- Existing generated native files are intentionally preserved; this correction
  does not remove artifacts from earlier initialization behavior.
- The init inventory and generated files must remain aligned across all
  supported harnesses.
- Shared canonical constants and materialization helpers are used by non-init
  flows, so the correction must remain isolated to the initialization use case.

No unresolved operator decision blocks the approved scope.

## Completion evidence

### Implementation

- Implementer: `python-implementer`.
- Changed files:
  - `src/harpia/engine/use_cases/initialize_project.py`
  - `tests/test_init.py`
- No commits or pushes were performed.
- The implementer reported that `harpia init` now materializes only the
  mode-selected planner/adopter onboarding agent plus the existing reviewer
  pair and context reviewer. `implement_stack` and `harpia dev setup` were not
  changed.
- The implementer reported an initial TDD red phase with two expected failures
  before the implementation change. This is process evidence, not a passing
  verification result.

### Fresh verification

- `.venv/bin/python -m pytest tests/test_init.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_agent_registry.py`
  — exit 0; 78 passed in 34.43s; no warnings reported.
- `.venv/bin/python -m pytest`
  — exit 0; 650 passed in 89.35s; no warnings reported.
- `.venv/bin/python -m ruff check src/harpia/engine/use_cases/initialize_project.py src/harpia/agents/materialization.py tests/test_init.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_agent_registry.py`
  — exit 0; `All checks passed!`.
- `.venv/bin/python -m mypy`
  — exit 0; `Success: no issues found in 81 source files`.
- `git diff --check`
  — exit 0; no output.
- The worktree diff contains the two permitted tracked implementation/test
  files. The archived predecessor is an expected untracked task-history file
  created before the active task.
- No live Ollaya call, native harness CLI run, or external interoperability
  check was performed; these limitations are within the approved task scope.

### Independent reports

- `reviewer`: no findings; independently confirmed the requested behavior,
  scope, and verification evidence.
- `reviewer-2`: three Low coverage findings and four Informational observations;
  no Critical, High, or Medium finding.
- `qa-engineer`: two Low coverage findings; no Critical, High, or Medium
  finding.
- `mcp-specialist`: no MCP finding; gate passed.
- The reports were launched independently and no reviewer received another
  report before completing its own review.
- Model-family diversity is not claimed because the available model-family
  identities were not independently established.

## Consolidated deviation report

### Low

#### HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-001 — Adoption inventory lacks a direct regression assertion

- **Source:** `reviewer-2` and `qa-engineer`; corroborated by the focused test
  inspection.
- **File and line:** `tests/test_init.py:250-272`; starter inventory assertion
  at `tests/test_init.py:158-163`.
- **Violated criterion:** Acceptance criterion 3 requires both starter and
  adoption inventories to exclude `architect`, `concept-tester`, and all five
  optional gates.
- **Evidence:** The starter test asserts the exact inventory set, while the
  adoption test asserts native-file absence but does not load
  `.harpia/project.yml` and assert the adoption inventory.
- **Cause:** The implementation update added adoption native-file assertions
  but did not add the corresponding inventory assertion.
- **Impact:** A future adoption-only inventory regression could pass the
  focused suite. The current shared `initial_agent_ids` implementation does
  produce the approved inventory.
- **Potential solution:** Assert the exact adoption inventory set in the
  adoption test or parameterize the inventory assertion across both modes.
- **Disposition:** Confirmed Low, accepted by the operator as a non-blocking
  coverage residual. No corrective change started.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-002 — Canonical stale-artifact preservation lacks a focused regression test

- **Source:** `reviewer-2` and `qa-engineer`.
- **File and line:** `tests/test_init.py:337-353`; implementation boundary
  at `src/harpia/engine/use_cases/initialize_project.py:298-315`.
- **Violated criterion:** Acceptance criterion 5 requires existing native files
  not to be deleted by this correction.
- **Evidence:** The preservation test covers existing planner/settings content,
  but does not seed pre-existing `architect`, `concept-tester`, or optional-gate
  files and assert byte-for-byte preservation.
- **Cause:** The new tests cover absence in empty targets, not preservation of
  artifacts from earlier initialization behavior.
- **Impact:** A future reintroduction of canonical planning with replacement or
  cleanup behavior could regress without a focused test. Static inspection and
  an independent temporary-root probe showed current behavior preserves these
  files.
- **Potential solution:** Seed excluded native agent/gate files in a temporary
  project and assert they are unchanged after initialization.
- **Disposition:** Confirmed Low, accepted by the operator as a non-blocking
  coverage residual. No corrective change started.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-003 — Cross-harness canonical materialization absence lacks direct coverage

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_init.py:167-176` and `tests/test_init.py:263-272`.
- **Violated criterion:** Acceptance criteria 1 and 2, together with the task
  risk requiring inventory and generated-file alignment across supported
  harnesses.
- **Evidence:** The negative assertions cover `.opencode/agents/*.md` only.
  The Codex and Claude Code initialization tests do not directly assert absence
  of canonical/gate native files or their role skills.
- **Cause:** Tests were extended for OpenCode agent-file absence, but not for
  all harness-specific destinations or canonical role-skill directories.
- **Impact:** A future regression could re-materialize excluded agents or
  skills on Codex/Claude Code while the current focused suite remains green.
- **Potential solution:** Add cross-harness assertions for excluded agent files
  and canonical role-skill directories, using synthetic temporary projects.
- **Disposition:** Confirmed Low, accepted by the operator as a non-blocking
  coverage residual. No corrective change started.

### Informational

#### HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-001 — Existing non-init coverage is reused

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/tasks/current.md:120-121`;
  `tests/test_agent_materialization.py:311-357`;
  `tests/test_dev_setup.py:69-89`.
- **Violated criterion:** None. The focused command executes the existing
  non-init regression coverage.
- **Evidence:** `implement_stack` and developer setup tests were not modified,
  but they assert canonical behavior and passed in the focused and full runs.
- **Cause:** The correction relies on existing coverage rather than adding new
  assertions in those files.
- **Impact:** No confirmed functional impact.
- **Potential solution:** None required for this bounded correction; add further
  pinning only in a future test-hardening task if desired.
- **Disposition:** Informational, accepted as no-action pending operator
  disposition.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-002 — Context still reflects the former init behavior

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/context/current_state.md:7-10,155-156,314-317`.
- **Violated criterion:** None; context updates are reserved for the final
  `context-reviewer` handoff.
- **Evidence:** The context currently says init materializes architect,
  concept-tester, and the five gates, while the verified implementation no
  longer does so.
- **Cause:** The final context handoff has not yet run.
- **Impact:** The project context is temporarily stale.
- **Potential solution:** Require the final `context-reviewer` to update the
  affected context documents before promotion.
- **Disposition:** Informational, resolved by the completed final context
  handoff; the context-only diff was validated by the architect.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-003 — Archived predecessor is untracked and outside the task whitelist

- **Source:** `reviewer-2` and repository state inspection.
- **File and line:** `.harpia/tasks/past/2026-12-06-HARPIA-CANONICAL-AGENT-GOVERNANCE-001.md`;
  whitelist at `.harpia/tasks/current.md:133-143`.
- **Violated criterion:** None of the behavioral acceptance criteria.
- **Evidence:** `git status --short` shows the archived predecessor as
  untracked. It was created by the architect's archive-before-create lifecycle
  step and is referenced by the active task.
- **Cause:** The previous promoted task had to be preserved before creating the
  new active task.
- **Impact:** The task history would be incomplete if the archive were omitted
  from final integration.
- **Potential solution:** Include the archive in final integration or record an
  explicit operator decision to leave it untracked.
- **Disposition:** Informational, accepted as expected task-history archival
  state at promotion; no application impact.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-004 — Canonical init helper is now unused by production code

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/agents/materialization.py:64-67,556-577`;
  current production consumers are absent after the scoped change.
- **Violated criterion:** None; the helper remains used by tests and is outside
  the authorized correction files.
- **Evidence:** `plan_canonical_agent_materialization` and
  `CANONICAL_PROJECT_AGENT_IDS` have no remaining production caller in the
  current tree, while `implement_stack` still uses the canonical primary and
  optional-gate constants directly.
- **Cause:** The correction intentionally removed the init caller without
  broadening scope into shared materialization cleanup.
- **Impact:** Minor inert production-code surface; no runtime behavior impact.
- **Potential solution:** Leave unchanged, or address in a separately authorized
  cleanup task.
- **Disposition:** Informational, accepted as out of scope; no action.

#### HARPIA-INIT-ONBOARDING-SCOPE-001-INFO-005 — Pre-existing adoption-call indentation anomaly

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/initialize_project.py:273-276`.
- **Violated criterion:** None.
- **Evidence:** The formatting is unchanged from `HEAD`, remains valid Python,
  Ruff passes, and `git diff --check` passes.
- **Cause:** Historical formatting predating this correction.
- **Impact:** Readability only.
- **Potential solution:** Reindent in a separately authorized formatting task.
- **Disposition:** Informational, rejected as out of scope for this correction.

## Rejected, duplicate, out-of-scope, and environment observations

- The no-finding `reviewer` and `mcp-specialist` reports are retained as
  independent evidence that no Critical, High, Medium, or MCP-specific
  deviation was identified.
- QA LOW-001 and reviewer-2 F-1 are consolidated as LOW-001.
- QA LOW-002 and reviewer-2 F-2 are consolidated as LOW-002.
- Reviewer-2 F-3 is retained as LOW-003 because it covers cross-harness and
  skill absence not covered by the other reports.
- No live Ollaya, native harness CLI, or external interoperability check is
  treated as passed; these are environment/scope limitations.
- No correction cycle has started. The three Low findings remain pending
  operator disposition.

## Finding-analysis status

The required advisory `harpia_review_findings` analysis was called against this
consolidated report before operator disposition. Its result is recorded below
and cannot authorize correction, severity changes, or promotion.

### Advisory finding analysis result

- Tool: `harpia_review_findings`.
- Directory: `/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`.
- Status: `human_review_required`.
- Original findings preserved: `true`.
- Automatic correction: `false`.
- Automatic promotion: `false`.
- Model metadata: `pplx-decider:flash`.
- Diagnostics: each result reported `review_context_unavailable`; the final
  informational finding also reported `SCOPE_CLAIM_INCONSISTENCY`.
- Per-finding result status: all eight supplied findings returned
  `human_review_required`.
- The tool result is advisory only and does not resolve, reprioritize, correct,
  or promote any finding. No automatic action was taken.

## Operator disposition

The operator approved promotion on 2026-12-06 with the three Low test-coverage
findings accepted as non-blocking residuals:

- `HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-001`
- `HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-002`
- `HARPIA-INIT-ONBOARDING-SCOPE-001-LOW-003`

The operator's statement that test gaps must not block continuation does not
waive or relabel the declared test commands: all declared tests passed. It
accepts only the remaining coverage limitations and does not start a
corrective cycle. Informational dispositions are recorded in the lifecycle
event above. The required `context-reviewer` handoff completed, and the
architect validated its context-only diff before promotion.
