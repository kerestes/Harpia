---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001
kind: corrective
status: deprecated
date: '2026-12-08'
module: system-one-credentials-and-mcp-runtime
objective: Correct Jev credential lifecycle and MCP cache boundary defects identified
  in the original file-secret implementation.
scope_summary: Move durable secret storage outside the disposable managed root, harden
  ancestor/ownership checks, and keep decision-service caching MCP-specific.
keywords:
- corrective-cycle
- jev
- mcp-boundary
- secret-lifecycle
- symlink-safety
origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009.md
replacement_task: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-002
accepted_findings:
- harpia-mcp-boundary-005
- harpia-secret-lifecycle-001
- harpia-secret-ownership-003
- harpia-secret-parent-symlink-002
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Correct Jev secret lifecycle and MCP cache boundary

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009
    origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009.md
    accepted_findings:
      - HARPIA-SECRET-LIFECYCLE-001
      - HARPIA-SECRET-PARENT-SYMLINK-002
      - HARPIA-SECRET-OWNERSHIP-003
      - HARPIA-MCP-BOUNDARY-005
  - type: previous-task-deprecated-and-archived
    date: '2026-12-08'
    summary: >-
      The original implementation task was marked deprecated and preserved at
      .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009.md.
  - type: task-signature-created
    date: '2026-12-08'
    summary: >-
      The signed corrective task header was produced by Harpia sign_task before
      the first write of this task file.
  - type: operator-corrective-cycle-authorized
    date: '2026-12-08'
    summary: >-
      The operator authorized a corrective cycle for the accepted lifecycle,
      symlink, ownership, and MCP-boundary findings, while accepting the
      publication-race and replacement-race Low findings as residual risk.
  - type: gate-selection-unavailable
    date: '2026-12-08'
    summary: >-
      The Harpia MCP select_gates operation was unavailable after the tool
      catalog changed. Automatic gate selection was not completed; manual
      operator gate authorization is required and is not treated as selector
      evidence.
  - type: gate-selection-pending
    date: '2026-12-08'
    summary: >-
      A repeated Harpia select_gates call returned pending with no answers or
      suggested gates. Automatic launch is stopped; manual operator gate
      authorization is required and is not selector evidence.
  - type: jev-install-investigation
    date: '2026-12-08'
    summary: >-
      Post-install inspection found valid global provider configuration for Jev
      but no local credential file under the current managed-root secret path.
      Runtime logs show staging, promotion, continuation, and registration
      completed before the gate-selection failure. This confirms the accepted
      lifecycle finding: the credential was lost with the disposable managed
      root. JEV_API was not read by the implementation and no credential value
      was recorded in diagnostics.
  - type: operator-diagnostic-credential-file
    date: '2026-12-08'
    summary: >-
      For a live Jev diagnostic only, the operator-authorized JEV_API value was
      written locally to the current implementation's secret path with mode
      0600 and its directory with mode 0700. The environment variable remains
      outside application behavior and is not an approved credential fallback.
  - type: gate-selection
    date: '2026-12-08'
    summary: >-
      After the diagnostic credential file was present, Harpia select_gates
      returned definite yes answers for qa-engineer, security-reviewer, and
      mcp-specialist. All three gates were selected and no operator
      confirmation was required.
  - type: architect-full-suite
    date: '2026-12-08'
    summary: >-
      The architect-owned corrective full suite ran exactly once after focused
      evidence: `.venv/bin/python -m pytest` passed with exit code 0,
      768 tests passed in 89.30 seconds, with no warnings reported. No live Jev
      service or real credential was used by the implementer or suite.
  - type: independent-review-complete
    date: '2026-12-08'
    summary: >-
      Reviewer, reviewer-2, qa-engineer, security-reviewer, and mcp-specialist
      completed isolated read-only reports. Three implementation deviations and
      one pending context deviation remain; the MCP gate confirmed no
      MCP-specific finding.
  - type: advisory-finding-analysis
    date: '2026-12-08'
    summary: >-
      Harpia harpia_review_findings returned human_review_required for all five
      consolidated observations, each with diagnostic
      review_context_unavailable. The inherited-origin-files observation also
      returned SCOPE_CLAIM_INCONSISTENCY. No automatic correction or promotion
      occurred.
  - type: operator-disposition
    date: '2026-12-08'
    summary: >-
      The operator accepted only HARPIA-CORR-SECRET-PATH-COLLISION-001 for
      correction. HARPIA-CORR-SECRET-HEALTH-GATE-002 was rejected because Jev
      credential persistence is independent of selected harness health.
      HARPIA-CORR-SECRET-ANCESTOR-TOCTOU-001 was accepted as an out-of-scope
      threat-model residual for the current single-user, non-sudo project.
      HARPIA-CORR-CONTEXT-STALE-003 was rejected as out of scope for operator
      and implementer-facing context under an explicit operator override.
      The inherited-origin observation remains attribution only.
  - type: operator-override
    date: '2026-12-08'
    summary: >-
      The operator explicitly overrode the context-maintenance expectation for
      exposing System One credential/storage internals to project operators and
      implementers. The skipped context update is not evidence that context
      review passed; the final handoff must record the override and its scope.
  - type: corrective-cycle
    root_task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009
    origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md
    accepted_findings:
      - HARPIA-CORR-SECRET-PATH-COLLISION-001
```

## Status and authorization

- Status: deprecated.
- Type: corrective.
- Authorization: The operator authorized this corrective cycle on 2026-12-08.
- Origin task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009.md`.
- Replacement task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-002.md`.
- Task-authoring skill: loaded before authoring this task.
- Accepted findings:
  - `HARPIA-SECRET-LIFECYCLE-001`
  - `HARPIA-SECRET-PARENT-SYMLINK-002`
  - `HARPIA-SECRET-OWNERSHIP-003`
  - `HARPIA-MCP-BOUNDARY-005`
- Accepted residual findings outside this corrective scope:
  - `HARPIA-SECRET-PUBLISH-004` — Low.
  - `HARPIA-SECRET-REPLACE-006` — Low.

## Objective

Correct only the accepted findings from the original file-secret implementation.
Durable Jev credentials must survive the disposable managed-runtime lifecycle,
unsafe ancestor/ownership paths must fail closed, and process-scoped decision
service caching must remain an MCP-adapter concern rather than changing the
shared dispatcher behavior.

## Approved corrective design

- Keep the validated credential in memory throughout onboarding and staging.
- Store the durable secret outside the disposable managed installation root,
  using the platformdirs-resolved Harpia user data area:
  `user_data_path("harpia", appauthor=False) / "secrets" / "jev"`.
- Keep the directory mode `0700` and credential file mode `0600`, with regular
  file, user ownership, and no-symlink enforcement.
- Persist the credential as the final durable commit inside the staging
  lifecycle after staged runtime, final continuation, registration, and health
  checks succeed, but before disposable backup cleanup and successful return.
- If that final persistence fails, restore the previous managed root/references
  and restore the previous secret snapshot, or remove only a newly published
  secret when no prior secret existed.
- Preserve the validated non-secret `auth_reference: jev` configuration and
  secret-free continuation state.
- Keep successful MCP decision-service caching lazy and process-scoped, but pass
  it explicitly through an MCP boundary. Generic engine dispatch and CLI
  callers must retain their prior non-cached behavior when no service is
  supplied.
- Retain the original task's accepted residual decisions: no corrective work is
  required for the publication-race or concurrent-replacement Low findings.

## Scope and non-goals

### Included

- Correct durable secret path ownership and lifecycle preservation.
- Add the staging/installer secret-commit and compensation boundary needed to
  prevent secret loss on failed promotion or cleanup.
- Harden all relevant secret-path ancestor checks and fail closed when reliable
  ownership verification is unavailable; do not use a tautological owner
  fallback.
- Move decision-service injection/cache use to the MCP adapter boundary while
  preserving use-case injection and existing MCP contracts.
- Add focused regression tests for lifecycle rollback/preservation, safe path
  validation, ownership failure, MCP-only caching, and CLI/shared-dispatch
  behavior.
- Update README and affected factual context through the final context-review
  handoff.

### Excluded

- Any migration or compatibility behavior for previous installations.
- Reopening or correcting `HARPIA-SECRET-PUBLISH-004` or
  `HARPIA-SECRET-REPLACE-006`.
- A secret-management CLI, automatic secret reload, environment fallback,
  keyring backend, or encryption layer.
- Changes to Jev HTTP contracts, model policy, retry semantics, or provider
  response schemas.
- Unrelated installer, uninstall, harness, catalog, or project-init behavior.

## Permitted files

- `src/harpia/secret_store.py`
- `src/harpia/config/paths.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/uninstaller.py`
- `src/harpia/decider/runtime.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/adapters/mcp/server.py`
- `README.md`
- `tests/test_secret_store.py`
- `tests/test_install_paths.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_uninstaller.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_gate_selection.py`
- `tests/test_mcp_review_findings.py`
- `tests/test_mcp_decision_cache.py`
- `tests/test_cli.py`
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final `context-reviewer`
  handoff.

No other application or test files are authorized without stopping and
reporting a scope conflict.

## Acceptance criteria

- [ ] The durable Jev secret path is outside `managed_installation_path()` and
      is not removed by staging promotion, reinstall, or uninstall.
- [ ] The credential remains in memory until the final durable secret commit;
      staging/configuration/continuation never serializes it.
- [ ] Final secret persistence occurs only after staged runtime, final
      continuation, registration, and health checks succeed.
- [ ] Failure of the final secret commit compensates managed-root/reference
      changes and restores the previous secret state.
- [ ] Every relevant ancestor is protected against symlink redirection, and
      path operations fail closed when no-follow/containment guarantees cannot
      be established.
- [ ] Ownership validation uses a reliable current-user check and fails closed
      rather than accepting a foreign owner when verification is unavailable.
- [ ] The MCP process still lazily caches one decision service for Jev-backed
      requests, but the shared dispatcher does not create or inject that cache
      for callers that do not explicitly provide a service.
- [ ] Existing CLI/shared-engine behavior remains non-cached when no service is
      supplied.
- [ ] The accepted Low publication-race and replacement-race residuals remain
      explicitly documented and are not silently represented as corrected.
- [ ] Focused tests, complete suite, static checks, and diff checks pass.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_secret_store.py tests/test_install_paths.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_mcp_decision_cache.py tests/test_cli.py
```

The implementer must not run the complete repository suite.

### Architect full-suite gate

```text
.venv/bin/python -m pytest
```

The architect runs this exact suite once after focused evidence passes and
before review launch. Exit code, count, warnings, duration, and limitations
must be recorded.

### Other checks

```text
.venv/bin/python -m ruff check src/harpia/secret_store.py src/harpia/config/paths.py src/harpia/install/installer.py src/harpia/install/staging.py src/harpia/install/uninstaller.py src/harpia/decider/runtime.py src/harpia/engine/dispatcher.py src/harpia/adapters/mcp/server.py tests/test_secret_store.py tests/test_install_paths.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_mcp_decision_cache.py tests/test_cli.py
.venv/bin/python -m mypy
git diff --check
```

### Post-suite boundary

- After a passing architect full suite, application and test files are frozen.
- Reviewers and gates do not rerun repository suites by default.
- Supplemental tests may run only in isolated
  `/tmp/opencode/HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001/`.
- Any authorized application/test change after the suite requires a new
  architect-owned full-suite run before review or promotion.

## Optional gate selection

The selector may receive only these currently registered/project-configured
optional gates:

- `qa-engineer`
- `security-reviewer`
- `mcp-specialist`

The independent reviewer pair and final context reviewer remain separate.

Automatic gate-selector status: the first invocation was unavailable because
the Harpia MCP tool namespace was removed from the active tool catalog; the
retry returned `pending` with no answers or suggested gates. After the
operator-authorized diagnostic credential file was created, the selector
returned definite `yes` answers for `qa-engineer`, `security-reviewer`, and
`mcp-specialist`; all three gates were selected without additional
confirmation.

## Finding analysis

- Finding-analysis status: human_review_required.
- Finding-analysis results:
  - `HARPIA-CORR-SECRET-PATH-COLLISION-001`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-CORR-SECRET-ANCESTOR-TOCTOU-001`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-CORR-SECRET-HEALTH-GATE-002`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-CORR-CONTEXT-STALE-003`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-CORR-INHERITED-ORIGIN-FILES-004`: human_review_required;
    diagnostic `review_context_unavailable`; alert
    `SCOPE_CLAIM_INCONSISTENCY`.
- Finding-analysis limitations: the advisory operation cannot correct,
  reprioritize, change severity, or promote the corrective task.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, and `mcp-specialist`.
- Gate selector answers: `qa-engineer: yes`, `security-reviewer: yes`,
  `mcp-specialist: yes`.
- Selected optional gates: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`.
- Operator confirmation for unclear results: not required.
- Context reviewer: required after implementation, tests, and review.
- The project is configured for OpenCode. Model-family diversity is not claimed
  unless independently exposed by the harness.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this active task before acting.

## Worktree plan

Not parallelized. Secret lifecycle, staging compensation, and MCP boundary
changes share ownership and must be implemented as one corrective unit.

## Risks and open decisions

- The durable file remains plaintext at rest by approved design.
- The process cache retains the credential until MCP exit; automatic reload is
  excluded.
- The accepted publication and replacement race findings remain residual risks.
- No unresolved operator decision remains for this corrective scope.

## Completion evidence

### Implementer perimeter evidence

- TDD red phase: secret-path regression tests failed as expected with exit code
  1; 9 tests failed and 2 passed before the corrective implementation.
- Focused corrective perimeter: 148 tests passed with exit code 0.
- Declared Ruff check: exit code 0.
- Declared mypy check: exit code 0.
- `git diff --check`: exit code 0.
- No complete repository suite, live provider, real credential, environment
  credential, or local secret file was accessed by the implementer.

### Architect hard gate

- Exact command: `.venv/bin/python -m pytest`
- Exit code: 0.
- Result: 768 tests passed.
- Duration: 89.30 seconds.
- Warnings: none reported in the captured pytest output.
- Limitations: no live Jev service, real credential, WSL interactive flow, or
  native harness interoperability was exercised by the suite.

Application and test files are now frozen for review. Any authorized
application/test change invalidates this suite evidence and requires a new
architect-owned full-suite run.

## Deviation report and operator disposition

### High

#### HARPIA-CORR-SECRET-PATH-COLLISION-001

- Source: `qa-engineer`.
- File and line: `src/harpia/config/paths.py:23-49`;
  `src/harpia/secret_store.py:223-238`;
  `src/harpia/install/uninstaller.py:325-332`.
- Violated criterion: Durable Jev secret storage must remain disjoint from the
  disposable managed root and survive reinstall/uninstall.
- Evidence: With `XDG_CONFIG_HOME` and `XDG_DATA_HOME` set to the same
  directory, both paths resolved to `.../shared/harpia`; an isolated uninstall
  probe successfully deleted the synthetic credential.
- Cause: Independent XDG path resolution does not verify disjointness or
  resolved containment.
- Impact: A valid environment configuration can recreate the original lifecycle
  defect and delete the durable Jev credential.
- Potential solution: Reject colliding paths before secret creation/install, or
  select and validate a guaranteed separate durable location.
- Disposition: Confirmed blocking deviation; operator decision required.

### Medium

#### HARPIA-CORR-SECRET-ANCESTOR-TOCTOU-001

- Source: `reviewer`, `reviewer-2`, and `security-reviewer`; consolidated.
- File and line: `src/harpia/secret_store.py:223-242,251-261,164-178,271-283`.
- Violated criterion: Ancestor symlink redirection must fail closed with stable
  containment/no-follow guarantees.
- Evidence: Ancestors are checked with `lstat`, then ordinary path operations
  perform directory creation, temporary-file creation, and replacement. An
  isolated parent-swap probe redirected the credential to an outside directory.
- Cause: No stable descriptor-relative directory handles are retained across
  validation and write.
- Impact: A same-user concurrent process can redirect plaintext credential
  storage outside the intended durable data directory.
- Potential solution: Use descriptor-relative `openat`/`mkdirat`-style
  operations with `O_NOFOLLOW`, or reject environments where containment cannot
  be guaranteed.
- Disposition: Confirmed deviation; operator decision required.

#### HARPIA-CORR-SECRET-HEALTH-GATE-002

- Source: `reviewer`, `reviewer-2`, and `security-reviewer`; consolidated.
- File and line: `src/harpia/install/staging.py:438-455,275-277`;
  `src/harpia/install/registration.py:80-101`.
- Violated criterion: Secret persistence must occur only after runtime,
  continuation, registration, and selected-harness health checks succeed.
- Evidence: The secret commits after final continuation and registration
  parsing, but `_verify_selected_harness` is a retired placeholder and no
  `verify_health` call occurs before commit.
- Cause: The lifecycle commit hook was added without an active health-check
  boundary.
- Impact: A credential can be durably committed while the selected harness is
  unhealthy or unreachable.
- Potential solution: Run the selected adapter's fail-closed health check after
  registration and before `commit_secret`, routing failure through existing
  compensation.
- Disposition: Confirmed deviation; operator decision required.

### Low

#### HARPIA-CORR-CONTEXT-STALE-003

- Source: `reviewer-2`, with governance warnings from `mcp-specialist` and
  `qa-engineer`.
- File and line: `.harpia/context/current_state.md:79-90,188-192`;
  `.harpia/context/modules.md:18`;
  `.harpia/context/architecture.md:453-468,561-569`;
  `.harpia/context/decisions.md:486-489`.
- Violated criterion: Affected factual context must reflect durable user-data
  file storage, deferred commit, compensation, and accepted residuals.
- Evidence: Maintained documents still describe Secret Service/keyring storage
  and pre-staging credential persistence.
- Cause: The required final context-reviewer handoff has not yet occurred.
- Impact: Future operators may rely on obsolete storage and lifecycle facts.
- Potential solution: Complete the required context-reviewer handoff after
  implementation disposition and validate its context-only diff.
- Disposition: Pending required final context handoff; not a promotion approval.

### Informational

#### HARPIA-CORR-INHERITED-ORIGIN-FILES-004

- Source: `mcp-specialist`; scope attribution observation.
- File: `pyproject.toml`, `uv.lock`, and the deprecated origin task.
- Violated criterion: Corrective task edits must remain within its whitelist.
- Evidence: These files remain in the working diff from the deprecated origin
  implementation and are not new corrective edits.
- Cause: The corrective cycle reviews an uncommitted origin implementation plus
  corrective changes in one working tree.
- Impact: Without attribution, the aggregate diff could be misreported as
  corrective scope.
- Potential solution: Attribute these paths to the origin task and preserve them
  as inherited baseline; do not modify them in this corrective cycle.
- Disposition: Environment/scope attribution; no corrective action.
  Advisory alert: `SCOPE_CLAIM_INCONSISTENCY`.

### Verified corrective positives

- Durable storage is outside the normal managed root under
  `platformdirs.user_data_path`.
- Deferred secret commit and rollback compensation are wired through staging.
- Generic dispatch no longer creates the MCP cache; MCP injects it explicitly.
- Accepted residuals `HARPIA-SECRET-PUBLISH-004` and
  `HARPIA-SECRET-REPLACE-006` were not reopened.
- Architect full suite passed: 768 tests, exit code 0, 89.30 seconds.

### Overall disposition

The corrective implementation is not promotable. The High path-collision
finding and the two Medium findings require operator disposition before any
further correction. The Low context finding remains pending until the required
context handoff. No automatic correction or promotion occurred.

### Operator disposition

The operator's final disposition for this review set is:

- `HARPIA-CORR-SECRET-PATH-COLLISION-001`: accepted for correction; remains
  blocking.
- `HARPIA-CORR-SECRET-ANCESTOR-TOCTOU-001`: rejected as out of scope for the
  current single-user, non-sudo threat model; accepted residual risk.
- `HARPIA-CORR-SECRET-HEALTH-GATE-002`: rejected as a criterion mismatch;
  Jev credential persistence is independent of native harness health.
- `HARPIA-CORR-CONTEXT-STALE-003`: rejected as out of scope under the explicit
  operator override limiting operator/implementer context exposure of System
  One internals.
- `HARPIA-CORR-INHERITED-ORIGIN-FILES-004`: informational attribution only.

The original Low residuals `HARPIA-SECRET-PUBLISH-004` and
`HARPIA-SECRET-REPLACE-006` remain accepted. No application correction was
started automatically from this disposition.

The operator authorized a new correction-only cycle for
`HARPIA-CORR-SECRET-PATH-COLLISION-001`. The replacement task must not reopen
the rejected health-gate, ancestor-TOCTOU, stale-context, or inherited-origin
observations.
