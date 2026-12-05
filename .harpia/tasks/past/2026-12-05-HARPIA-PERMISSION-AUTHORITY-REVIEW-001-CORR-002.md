---
signature_version: 2
task_id: HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-05'
module: permissions, agents, config, cli, engine, tests
objective: Integrate the harpia init outside-filesystem policy with the parallel agent-permission
  implementation and preserve effective role, scope, and harness intersections.
scope_summary: Resolve the permission merge, derive external read/write decisions
  through the effective agent plan, preserve native materialization behavior, and
  correct the outside-path bypass.
keywords:
- agents
- corrective
- filesystem
- merge
- permissions
- scope
origin_task: HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001
replacement_task: null
accepted_findings:
- harpia-permission-authority-review-001-corr-001-high-001
result_summary: Integrated the harpia init outside-filesystem policy with the
  parallel agent-permission resolver and native materialization, preserving
  role/scope/systemic intersections and accepting documented best-effort native
  enforcement residuals.
verification_summary: Focused 151 passed; full suite 577 passed; conflict checks,
  Ruff, mypy, and git diff checks passed; reviewer pair and qa/mcp gates
  completed; final context handoff completed.
source_path: .harpia/tasks/current.md
---

# Task: Integrate agent permissions with init filesystem policy

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    date: '2026-12-05'
    origin_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001.md
    accepted_findings:
      - HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001-HIGH-001
    summary: >-
      Integrate the init outside-filesystem policy with the parallel
      permissive agent-permission implementation and resolve the current
      unmerged resolver/test state.
  - type: operator-authorization
    date: '2026-12-05'
    summary: >-
      The operator authorized this correction-only integration cycle and
      selected qa-engineer and mcp-specialist as optional gates.
  - type: context-review
    date: '2026-12-05'
    summary: >-
      The context-reviewer updated only current_state.md, architecture.md, and
      decisions.md with the integrated permission behavior and accepted
      residuals. No index update was needed.
  - type: promotion
    date: '2026-12-05'
    summary: >-
      The operator approved promotion with the native-materialization,
      harness-best-effort, and persistence-coverage residuals accepted. The
      architect reviewed the context-only diff and verified no application,
      test, or task files were changed by the context handoff.
```

## Status and authorization

- Status: promoted; implementation, verification, independent review, gates,
  operator residual approval, and context handoff are complete.
- Type: corrective.
- Authorization: The operator authorized this correction-only cycle on
  2026-12-05.
- Origin task:
  `.harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001.md`.
- Replacement task: none.
- Accepted finding: outside filesystem checks bypassing effective agent
  intersections.
- Optional gates: `qa-engineer`, `mcp-specialist`.
- Promotion: approved by the operator on 2026-12-05 with residual findings
  accepted and not corrected.

## Objective

Produce one coherent permission implementation in which the user policy stored
by `harpia init` and the parallel agent-permission architecture share the same
effective plan. Outside filesystem `allow`/`approve`/`deny` values must never
override agent role, task/component scope, invocation scope, systemic path
guards, or harness capability boundaries.

The implementation is best effort. It must not claim complete native harness
enforcement or complete script containment.

## Context and approved decisions

- The previous corrective task and its reports are preserved in the origin
  archive and are not rewritten.
- The parallel agent-permission implementation is present in commit
  `bf276f8` and introduces a permissive baseline, systemic denials, path
  classification, protected minimums, and native agent materialization.
- The current worktree contains an unresolved merge between that implementation
  and the prior init filesystem correction in
  `src/harpia/permissions/resolver.py` and
  `tests/test_agent_permissions.py`. The correction must resolve the conflict;
  no conflict marker or unmerged index entry may remain.
- The init policy stores `filesystem_outside_read` and
  `filesystem_outside_write`, each with `allow`, `approve`, and `deny`, with
  `approve` as the empty-input default. Repository-relative filesystem access
  remains fixed `allow`.
- Normal shell execution is fixed `allow` and is not an init question.
- `subagent_spawning` remains fixed `deny`; `unknown_operations` remains fixed
  `approve` without adding an unknown-operation guard.
- Native agent materialization follows positive-default semantics:
  `allow` rules need not be emitted; only `approve` and `deny` restrictions
  are emitted. Absence of a native restriction means positive authorization,
  subject to the effective typed plan and systemic guards.
- Git inspection, Docker, secrets, direct installation, and MCP decisions
  remain as previously approved. This task does not reopen them.

## Scope and non-goals

### Included

- Resolve the unmerged permission resolver and agent-permission test changes
  without choosing one side in a way that drops either evolution.
- Integrate outside read/write policy values into the effective permission
  plan and path classification.
- Ensure outside checks first honor effective filesystem capability,
  role/profile, task/component/invocation scopes, systemic denials, and
  harness boundaries.
- Preserve repository-relative `allow` independently from outside policy.
- Preserve protected installed-Harpia/system paths and resolved symlink guards
  from the agent-permission implementation.
- Preserve native materialization of `approve` and `deny` restrictions while
  omitting redundant `allow` entries.
- Add regression tests for read-only roles, narrowed scopes, harness
  capability denial, outside confirmation, repository/outside separation, and
  materialized positive-default rules.

### Excluded

- New Docker advanced-inspection policy.
- Legacy compatibility or migration.
- Unknown-operation classification or guards.
- A new hard-block catalog beyond the systemic protections already present in
  the parallel agent-permission implementation.
- Complete script/interpreter enforcement.
- MCP, harness registration, installer, protocol, or installed-core changes.
- Product-context updates; the final context-reviewer owns any warranted
  context maintenance after review.
- Commit, push, or promotion.

## Permitted files

- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/permissions/__init__.py`
- `src/harpia/config/project_config.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/agents/planning.py`
- `src/harpia/agents/materialization.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_planner_materialization.py`
- `tests/test_cli.py`
- `tests/test_init.py`
- `tests/test_project_config.py`
- `.harpia/tasks/current.md`

No other application, MCP, harness, installer, packaging, or context file is
authorized for this correction.

## Acceptance criteria

- [ ] No unmerged index entry or conflict marker remains.
- [ ] The init outside read/write values are present in the stored policy and
  are consumed by the same effective agent permission plan as all other
  project-policy values.
- [ ] An outside `allow` cannot grant an operation denied by the agent role,
  task/component/invocation scope, systemic path guard, or harness boundary.
- [ ] An outside `approve` requires confirmation only after the effective
  plan permits the underlying filesystem capability.
- [ ] An outside `deny` remains denied.
- [ ] Repository-relative read/write behavior remains fixed `allow` when
  outside access is denied.
- [ ] Read-only roles cannot write outside even when project outside write is
  `allow` or confirmed `approve`.
- [ ] Narrow task/component scopes cannot be bypassed through absolute paths.
- [ ] Installed Harpia/system roots and resolved symlink protections remain
  denied as defined by the parallel agent-permission implementation.
- [ ] Native materialization omits redundant `allow` entries and emits
  `approve`/`deny` restrictions without claiming stronger enforcement than the
  harness supports.
- [ ] The init CLI, project/registry persistence, agent planning, and
  materialization tests cover the integrated behavior.
- [ ] No excluded Docker, compatibility, unknown-operation, MCP, or installer
  behavior is introduced.

## Verification

- `git diff --name-only --diff-filter=U`
- `grep -R -n '<<<<<<<\|=======\|>>>>>>>' src tests`
- `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py tests/test_project_config.py tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_planner_materialization.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/permissions src/harpia/config/project_config.py src/harpia/adapters/cli/app.py src/harpia/engine src/harpia/agents tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_cli.py tests/test_init.py tests/test_project_config.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

The unmerged-file and conflict-marker commands must produce no matches. Record
exact commands, exit codes, warnings, and limitations. Review launch is blocked
until the architect independently inspects the integrated diff and all
declared tests pass.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- The mandatory reviewer pair remains required.
- Initial reports must remain isolated.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`.
- Optional gates: `qa-engineer`, `mcp-specialist`.
- Delegated agents use `openai/gpt-5.6-luna` as directed by the operator.
- Model-family diversity is not claimed.
- Context reviewer: required after implementation, tests, and review.

## Worktree plan

Not parallelized. The resolver merge, agent planning/materialization, init
policy, and tests share overlapping permission contracts.

## Risks and open decisions

- The current worktree is already in an unresolved merge state; the
  implementer must preserve both permission evolutions rather than selecting a
  side mechanically.
- Absolute-path scope semantics must remain bounded without introducing a
  second, conflicting authorization model.
- Native harness behavior remains best effort; omitted `allow` rules must not
  be described as universal runtime enforcement.
- The correction intentionally does not preserve legacy policy values.

## Completion evidence

- The implementer integrated the init outside-filesystem policy with the
  parallel agent-permission resolver and native materialization. It preserved
  role/scope/systemic/harness intersections, omitted redundant `allow` native
  rules, and emitted `approve`/`deny` restrictions.
- The implementer reported 151 focused tests and 577 full-suite tests passing,
  with Ruff, mypy, and diff checks passing.
- Architect inspection found the worktree content had no conflict markers, but
  the two integrated files remained unmerged in the Git index because the
  implementer was not authorized to stage them.
- The architect resolved the index state with `git add` for the two inspected
  integrated files; no commit or push was performed.
- `git diff --name-only --diff-filter=U` — exit 0; no unmerged files.
- Conflict-marker grep — exit 0; no markers.
- Focused pytest — exit 0; 151 passed.
- Full pytest first attempt — timed out at 120 seconds with exit 143 during
  `tests/test_install_real.py`; this is not treated as passing evidence.
- Full pytest rerun with a 300-second timeout — exit 0; 577 passed in 102.77s.
- Focused Ruff — exit 0; all checks passed.
- mypy — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0; no output.

Review launch is now authorized by fresh architect verification evidence.

## Consolidated integration review report

The independent reviewer pair and selected gates completed their integration
reviews. All successful delegated reviews used `openai/gpt-5.6-luna` as
directed by the operator; model-family diversity is not claimed.

### Critical

None.

### High

#### HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-HIGH-001 — Native artifacts omit outside read restrictions

- **Sources:** `reviewer` (Medium) and `reviewer-2` (High); consolidated and
  raised to High because the same deviation affects all supported native
  artifact forms.
- **File and line:** `src/harpia/agents/materialization.py:381-389,609-616`;
  `src/harpia/permissions/resolver.py:172-175,894-901`.
- **Violated criterion:** Native materialization must preserve effective
  outside read/write restrictions while omitting redundant `allow` rules.
- **Evidence:** OpenCode derives its `external_directory` rule only from
  `outside_write_permission`; Codex and Claude instructions enumerate neither
  separate outside read nor outside write states. A policy with outside read
  `deny` and outside write `allow` therefore has correct semantic resolver
  state but no corresponding native read restriction.
- **Cause:** Native projection models only outside-write state and does not
  expose both outside policy states in non-OpenCode artifacts.
- **Impact:** Generated agents may receive no artifact-level restriction for
  external reads, despite the stored policy denying them.
- **Potential solution:** Project both outside states into the strongest
  representable native rule; include explicit outside read/write states in
  Codex/Claude instructions and disclose unsupported native enforcement.
- **Disposition:** Confirmed and blocking; no correction started.

#### HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-HIGH-002 — Harness capability denial is not effective

- **Source:** `qa-engineer` QA-HIGH-001.
- **File and line:** `src/harpia/permissions/resolver.py:819-847,914`.
- **Violated criterion:** Outside `allow` must not bypass harness capability
  boundaries, and outside `approve` must require effective capability
  permission first.
- **Evidence:** With
  `HarnessCapabilities(filesystem_read=False, filesystem_write=False)`,
  outside policy `allow` returned `can_read("/tmp/a") == True` and
  `can_write("/tmp/a", confirmed=True) == True`.
- **Cause:** Harness capability flags append degradations but do not narrow
  effective filesystem operation permission before outside checks.
- **Impact:** A harness-denied filesystem capability can still receive
  outside read/write authorization through project policy.
- **Potential solution:** Intersect effective filesystem capabilities or
  operation states with harness capability flags before outside evaluation.
  Keep best-effort degradation only for unsupported path-scope enforcement.
- **Disposition:** Confirmed and blocking; no correction started.

### Medium

None. The reviewer Medium finding is consolidated into
`HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-HIGH-001`.

### Low

None.

### Informational

#### HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-INFO-001 — Persistence coverage gap

- **Source:** `qa-engineer`.
- **File and line:** `tests/test_init.py:484-513`.
- **Violated criterion:** None directly; coverage limitation.
- **Evidence:** Tests do not compare distinct outside read/write values in both
  project metadata and registry snapshots.
- **Cause:** Existing persistence assertions cover Git policy but not both new
  outside fields.
- **Impact:** A project/registry divergence could escape focused tests.
- **Potential solution:** Add a focused equality assertion using distinct
  outside read/write values.
- **Disposition:** Informational, non-blocking unless included in a later
  correction.

## Integration review results without findings

- `mcp-specialist`: no MCP boundary findings.
- No reviewer reported an issue with merge completion, repository-relative
  behavior, systemic path guards, or the absence of conflict markers.

## Integration verification evidence

The architect independently verified:

- no unmerged index entries;
- no conflict markers;
- focused pytest — exit 0; 151 passed;
- full pytest — exit 0; 577 passed;
- focused Ruff — exit 0; all checks passed;
- mypy — exit 0; no issues in 77 source files;
- `git diff --check` — exit 0; no output.

No live native harness enforcement was run. No commit or push was performed.

## Integration operator disposition

Promotion is blocked by the two High findings above. The operator must
authorize a correction scope or explicitly approve the residual findings.

### Operator approval with accepted residuals

On 2026-12-05, the operator approved promotion with the following residuals
accepted and not corrected:

- `HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-HIGH-001`: native
  materialization cannot perfectly express separate outside read/write
  restrictions across all supported harnesses; the semantic plan remains the
  source of truth and native enforcement is best effort.
- `HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-HIGH-002`: unsupported or
  artificially disabled native harness capabilities are disclosed as
  best-effort limitations rather than used to block the user's semantic
  permission plan.
- `HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002-INFO-001`: persistence
  equality coverage remains an accepted informational gap.

This approval is not a correction. No further corrective implementation is
authorized for these residuals. Final context-reviewer handoff is required
before promotion.

## Deviation report and operator disposition

Only the origin High finding is accepted into this correction. The origin
compatibility, Docker advanced-inspection, and coverage observations remain
excluded and are not reopened.

## Final context-reviewer handoff

- The context-reviewer changed only:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/decisions.md`
- No `index.md` update was needed.
- The context diff records the integrated outside filesystem policy, positive
  default native materialization, best-effort harness limitations, accepted
  persistence coverage gap, and lack of native runtime enforcement evidence.
- The architect reviewed the context-only diff; `git diff --check` passed and no
  application, test, or task file was changed by the handoff.

## Final promotion

Promoted on 2026-12-05 after:

- merge resolution and accepted integration implementation;
- 151 focused tests and 577 full-suite tests passing;
- conflict checks, Ruff, mypy, and `git diff --check` passing;
- isolated reviewer pair completion;
- `qa-engineer` and `mcp-specialist` gate completion;
- operator approval with native/best-effort residuals accepted;
- final context-reviewer handoff and architect validation.

No commit or push was performed.
