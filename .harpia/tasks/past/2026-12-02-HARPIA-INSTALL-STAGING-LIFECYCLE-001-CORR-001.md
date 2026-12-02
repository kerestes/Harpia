---
signature_version: 2
task_id: HARPIA-INSTALL-STAGING-LIFECYCLE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: install
objective: Correct the three accepted Low installer-staging review findings without changing lifecycle behavior.
scope_summary: Centralize the shared config filename and install seams, remove Any from staging runner typing, and preserve continuation fields via dataclasses.replace.
keywords:
- corrective
- installer
- staging
- contracts
- continuation
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001.md
replacement_task: null
accepted_findings:
- harpia-staging-low-001
- harpia-staging-low-002
- harpia-staging-low-003
result_summary: >-
  Corrected the three accepted Low staging lifecycle findings. The operator
  approved promotion after review; no acceptance deviations remain. The
  accepted OpenCode multi-layer rollback residual remains unresolved. Final
  context handoff completed and reviewed.
verification_summary: >-
  Focused installer suite: 29 passed; full suite: 287 passed; Ruff, mypy
  (74 source files), and git diff --check passed. Reviewer-2 and QA
  independently reran all five; security-reviewer ran the focused suite and
  diff check; reviewer relied on recorded fresh evidence. Context reviewer
  could not run shell checks; architect reviewed the context diff and
  git diff --check passed after handoff.
source_path: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001.md
---

# Task: Tighten staging lifecycle contracts

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested a short corrective cycle on 2026-12-02 for the three Low findings from the staging lifecycle review.
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-STAGING-LOW-001`, `HARPIA-STAGING-LOW-002`,
  and `HARPIA-STAGING-LOW-003`.

## Objective

Correct only the three accepted Low review findings by sharing the config
filename and install seam types between the installer and staging component,
typing the runner result without `Any`, and deriving continuation-root state
with `dataclasses.replace`. Preserve the behavior and public entrypoint of the
staging lifecycle extracted in the origin task.

## Context and approved decisions

- The original task, its verification evidence, independent reviews, gates,
  and full disposition report are preserved in
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001.md`.
- The operator explicitly authorized correction of
  `HARPIA-STAGING-LOW-001`, `HARPIA-STAGING-LOW-002`, and
  `HARPIA-STAGING-LOW-003`. Informational findings are excluded.
- The origin lifecycle task was deprecated when this corrective cycle was
  opened. The origin extraction and this correction remain uncommitted in the
  current worktree; HEAD is still `e332a1f`.
- `src/harpia/install/contracts.py` is the established home for shared
  installer contracts and constants. Keep `CommandResult`, `CommandRunner`,
  `VenvBuilder`, and `CONFIG_FILENAME` importable from `installer.py` for
  existing import compatibility while giving them one shared definition.
- Use `dataclasses.replace(continuation, managed_root=continuation_root)` so
  every existing and future continuation field is preserved except the root
  being changed.
- Preserve the continuation wire protocol, lifecycle side effects, error and
  warning behavior, injected runner/venv seams, and accepted OpenCode rollback
  residual. Do not claim that residual is fixed.

## Accepted findings and correction scope

### HARPIA-STAGING-LOW-001 — Continuation artifact path duplicates config filename

Use the shared `CONFIG_FILENAME` constant for the staging continuation artifact
check rather than a duplicated `"config.yml"` literal. Do not claim this task
centralizes every existing config filename reference in continuation or
uninstaller modules.

### HARPIA-STAGING-LOW-002 — Runner protocols are duplicated and staging return type uses `Any`

Move the existing shared `CommandResult`, `CommandRunner`, and `VenvBuilder`
contracts to `install.contracts`; import them into installer and staging so
there is one typed definition. Type `CommandRunner.run` as returning
`CommandResult`, remove the staging-local duplicate protocols and `Any`, and
preserve the existing installer import names as re-exports.

### HARPIA-STAGING-LOW-003 — Continuation state is reconstructed field-by-field

Use `dataclasses.replace` to change only the continuation state's managed root.
Keep the current continuation state fields, serialization, validation, and
serialized output unchanged.

## Scope and non-goals

### Included

- Correct only the three accepted findings.
- Add or update focused tests for shared imports/types, continuation artifact
  lookup and state preservation.
- Run all verification commands listed below.

### Excluded

- Changes to staging/promotion/rollback behavior, continuation protocol or
  continuation-state schema.
- Centralizing config filename literals across `continuation.py` or
  `uninstaller.py`; the accepted finding is limited to the staging artifact
  check and shared installer/staging ownership.
- Fixing informational findings such as `old_present` snapshot timing or tests
  using private helpers.
- Changes to onboarding, harness registration, path policy, uninstall behavior,
  or accepted OpenCode rollback limitations.
- New generic abstractions, dependencies, or application/context files outside
  the whitelist.

## Permitted files

- `src/harpia/install/contracts.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/staging.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`
- `.harpia/tasks/current.md` for correction evidence and disposition only

Do not modify other application files, tests, context, catalogs, configuration
schemas, or task history. The origin task is archived and must not be rewritten
during this correction.

## Acceptance criteria

- [ ] `CONFIG_FILENAME` has one shared definition used by installer and staging;
      the staging artifact validator no longer hardcodes `"config.yml"`.
- [ ] `CommandResult`, `CommandRunner`, and `VenvBuilder` each have one shared
      definition in `install.contracts`; installer import compatibility remains.
- [ ] Staging has no `Any` runner return type or duplicated runner/venv protocols;
      `run()` returns the shared typed result.
- [ ] Continuation state for staging/finalization is created by replacing only
      `managed_root`; all other fields and serialized protocol output remain
      unchanged.
- [ ] Existing public installer imports, injected runner/venv behavior, and
      lifecycle behavior remain unchanged.
- [ ] Focused tests establish the corrected shared contracts and continuation
      state preservation.
- [ ] Changes remain within the task whitelist; accepted OpenCode rollback
      limitations remain explicitly unresolved.

## Verification

```bash
uv run pytest tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Record exact commands, exit codes, warnings, and limitations; the origin task's
verification does not substitute for fresh corrective-cycle evidence.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer` and
  `security-reviewer`.
- Optional gates declined: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and review, before
  promotion.

## Worktree plan

Single corrective task; not parallelized. One implementer owns the whitelist.
Re-run implementation and review only for these three accepted findings. No
additional corrective cycle may start without a new explicit operator
decision.

## Risks and open decisions

- Preserve backward imports while moving shared contracts, without creating
  import cycles.
- Keep staging artifact validation and continuation JSON behavior unchanged.
- No other unresolved implementation decisions are recorded.

## Completion evidence

The Harpia MCP `sign_task` tool was unavailable when this task header was
created; it was authored using the repository's existing version-2 format.
No signing tool result is claimed.

- `uv run pytest tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py`
  — exit 0; 29 passed.
- `uv run pytest` — exit 0; 287 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 74 source files.
- `git diff --check` — exit 0; clean.
- Implementer reports targeted RED tests failed before implementation and
  passed after; it independently ran the focused suite, mypy, focused Ruff,
  and diff checks. It did not run full-suite pytest or repository-wide Ruff.
- `reviewer-2` independently reran all five verification commands with
  matching results. `qa-engineer` independently reran all five with matching
  results. `security-reviewer` independently ran the focused suite (29 passed).
  `reviewer` relied on fresh task evidence and did not rerun tests. No review
  agent modified files.
- Review-family limitation: `reviewer-2` reported MiMo
  (`mimo-v2.6-pro`); implementer and `reviewer` families are unknown.
  Cross-family diversity for the full review set is not claimed.
- Context reviewer updated `.harpia/context/current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`; no new context document
  or index change was warranted. The architect inspected the complete context
  diff and confirmed the ownership and test facts. Context review could not run
  shell checks; the architect reran `git diff --check` afterward and it exited
  0. Application/test code was unchanged after the fresh verification run.

## Deviation report and operator disposition

### Confirmed acceptance deviations

None. `reviewer`, `reviewer-2`, `qa-engineer`, and `security-reviewer` found
all three accepted correction criteria met. The accepted OpenCode multi-layer
rollback residual remains unresolved and is not claimed as fixed.

### Low

#### HARPIA-STAGING-CORR-LOW-001 — Origin commit state was misstated

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/tasks/current.md:61-62` at review time.
- **Violated criterion:** Accurate task/evidence records; the task stated that
  the origin lifecycle refactor was committed.
- **Evidence:** `git log -1` was `e332a1f` (onboarding), not a staging
  lifecycle commit; `src/harpia/install/staging.py` remained untracked and
  installer/contracts edits remained in the worktree.
- **Cause:** Incorrect task-authoring bookkeeping.
- **Impact:** Could mislead audit of how origin and corrective diffs relate.
- **Potential solution:** Replace the false claim with the actual origin,
  commit, and worktree state.
- **Disposition:** Corrected by the architect before promotion; the origin task
  remains deprecated and the changes are still uncommitted.

### Rejected observation

#### HARPIA-STAGING-CORR-OBS-001 — Validator coverage could assert config-only recovery

- **Source:** `qa-engineer`.
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:341-358`;
  `tests/test_mcp_runtime_corrections.py:209-222`.
- **Violated criterion:** None. The task requires tests of shared definitions,
  artifact lookup, and continuation state preservation.
- **Evidence:** One test pins the staging config artifact path to the shared
  constant; another exercises continuation rejection when finalized artifacts
  are missing.
- **Cause:** The tests do not separately demonstrate that creating only the
  missing config file makes the validator pass.
- **Impact:** No acceptance failure was identified; the combined tests exercise
  path construction and missing-artifact validation.
- **Potential solution:** Add a more specific validator fixture if future
  changes make the artifact behavior ambiguous.
- **Disposition:** Rejected as a task deviation; optional coverage improvement
  only. No corrective scope expansion.

### Informational observations

- `reviewer-2` noted the origin and corrective changes remain in one
  uncommitted worktree diff, which is accurately recorded above; review
  isolation used the archived origin report. The user had not authorized a
  commit.
- Origin observations about `old_present` timing and tests using private
  helpers remain informational and excluded.
- The accepted OpenCode multi-layer rollback limitation remains unresolved.
- Cross-family diversity is not claimed: reviewer-2 reported MiMo; implementer
  and reviewer model families are unknown.

**Operator disposition:** The operator approved promotion on 2026-12-02 after
reviewing the consolidated reports. All three accepted corrective findings
were confirmed resolved. The historical OpenCode multi-layer rollback
residual remains unresolved and is not claimed as fixed. The final
context-reviewer handoff completed and its diff was reviewed by the architect;
no further corrective cycle was authorized.
