---
signature_version: 2
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
kind: corrective
status: deprecated
date: '2026-12-19'
module: install, packaging, ci
objective: Correct the accepted remote-installation review findings without changing
  installer core behavior.
scope_summary: Harden stable-tag release validation, bootstrap metadata/cleanup diagnostics
  and signal handling, pin the release workflow action, and add focused hermetic regression
  oracles only; no optional gates or complete-suite rerun.
keywords:
- checksum
- corrective-cycle
- release
- remote-install
- tests
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006.md
replacement_task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
accepted_findings:
- qa-006-001
- qa-006-002
- r2-001
- r2-002
- r2-003
- r2-004
- r2-005
- sec-install-remote-006-001
result_summary: Corrective task CORR-001 is deprecated after independent review found
  remaining signal, TTY, archive-oracle, hermeticity, checksum-oracle, workflow-oracle,
  and diagnostic findings. Its implementation and findings bundle are preserved; the
  next corrective task will address all ten findings under the operator's newly authorized
  full-cycle process.
verification_summary: "Architect focused command: uv run pytest tests/test_remote_installation.py\
  \ \u2014 10 passed in 2.06 seconds. Complete suite, mypy, and optional gates were\
  \ explicitly bypassed in CORR-001. Two independent reviewer receipts were created;\
  \ resume_findings returned 10 findings (4 Medium, 6 Low). Corrected advisory returned\
  \ human_review_required for all positions with no alerts, no automatic correction,\
  \ and no automatic promotion. Final context-reviewer handoff completed and updated\
  \ current_state.md and architecture.md; git diff --check on context passed."
source_path: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006.md
---

# Corrective task: Remote pinned installation

## Lifecycle events

events:
  - type: corrective-cycle
    root_task_id: HARPIA-INSTALL-REMOTE-PINNED-006
    origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006.md
    accepted_findings:
      - QA-006-001
      - R2-001
      - QA-006-002
      - R2-002
      - R2-003
      - R2-004
      - R2-005
      - SEC-INSTALL-REMOTE-006-001
  - type: operator-bypass
    authorized_at: "2026-12-19"
    authorized_by: operator
    scope: "Verification and review stages of HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001"
    skipped_stages:
      - architect-complete-suite
      - optional-gates
    reason: "The operator explicitly restricted this corrective cycle to the new focused tests and the mandatory independent reviewer pair; no complete repository suite or optional gate review is required."

## Status and authorization

- Status: active
- Type: corrective
- Authorization: The operator explicitly authorized this corrective cycle on 2026-12-19 and restricted it to the accepted remote-installation findings, new focused tests, and the mandatory independent reviewer pair.
- Origin task: `.harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006.md`
- Replacement task: none

## Objective

Correct the accepted remote-installation review findings without changing installer core staging, promotion, rollback, or registration behavior.

## Context and approved decisions

- The original task was archived with a `deprecated` receipt after the final context-reviewer handoff; its findings bundle is preserved under `.harpia/tasks/past/findings/HARPIA-INSTALL-REMOTE-PINNED-006/`.
- Accepted findings are limited to focused oracle gaps, stable-tag workflow validation, duplicate asset handling, bootstrap interruption/diagnostic behavior, and the mutable release-workflow action reference.
- The prior scope findings concerning `.harpia/context/decisions.md` were resolved by the operator's recorded scope override in the original task and are not implementation findings for this corrective task.
- The operator explicitly bypassed the architect complete-suite hard gate and all optional gates for this corrective cycle. This is a process override, not evidence that the full suite passes.
- The mandatory independent reviewer pair remains required. The final context-reviewer handoff remains required before promotion.

## Scope and non-goals

### Included

- Add hermetic focused regression tests in `tests/test_remote_installation.py` for:
  - malformed, draft, prerelease, missing-asset, mismatched-asset, and duplicate-asset metadata;
  - checksum-failure cleanup;
  - traversal, absolute-path, symlink, and hardlink archive members;
  - handled interruption and no-terminal prompt behavior;
  - strict release tag/version and README/workflow consistency where directly observable.
- Harden `.github/workflows/release.yml` with strict stable-tag validation, ancestry validation against `main`, and an immutable reviewed `actions/checkout` reference.
- Harden `remote-install.sh` to reject duplicate assets, preserve fail-closed checksum behavior, forward handled signals to the installer child, and emit clear parser/TTY diagnostics.
- Preserve the existing installer entrypoint and all staging/promotion/rollback behavior.

### Excluded

- Any Python application code or installer-core change.
- Changes to `install.sh`, `src/harpia/install/`, `pyproject.toml`, `uv.lock`, README files, or `.harpia/context/**`.
- New GitHub providers, release formats, PyPI publication, or stable `harpia update` behavior.
- Optional specialized gates.
- The complete repository test suite, repository-wide mypy, and live GitHub/clean-machine testing; these are explicitly bypassed or remain outside this corrective scope.

## Permitted files

- `.github/workflows/release.yml`
- `remote-install.sh`
- `tests/test_remote_installation.py`

Any additional file requires prior operator approval.

## Acceptance criteria

- [ ] The focused tests cover every accepted metadata, archive-safety, checksum-cleanup, interruption, and no-terminal oracle named in this task.
- [ ] The release workflow rejects non-strict stable tags and tags whose commit is not reachable from `main`.
- [ ] The release workflow uses an immutable reviewed checkout action reference.
- [ ] Duplicate asset names fail before any asset download or installer invocation.
- [ ] Bootstrap signal handling forwards handled termination signals to the installer child and cleans up the temporary directory.
- [ ] Metadata parser failures and no-terminal fallback produce bounded, clear diagnostics without masking errors.
- [ ] Existing checksum fail-closed behavior and installer delegation remain covered by the focused tests.
- [ ] `uv run pytest tests/test_remote_installation.py` passes.
- [ ] No complete repository suite or optional gate is run, in accordance with the recorded operator bypass.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_remote_installation.py` — the only repository test command authorized for this corrective cycle.

### Architect full-suite gate

- Explicitly bypassed by the operator for this corrective cycle. No `uv run pytest` repository-wide run is authorized.

### Other checks

- Do not run optional gates.
- Mandatory independent reviewers inspect the focused diff and the focused test result without rerunning repository suites by default.
- Record the exact focused command, exit code, warnings, and limitations.

### Post-test boundary

- After the focused test command passes, freeze application, workflow, and test files for the independent reviewer pair.
- Reviewers do not rerun repository suites. Any authorized application/workflow/test change after focused verification invalidates the focused result and requires rerunning the exact focused command before review continuation.

## Optional gate selection

- Selector status: `selected` with an empty available-gate set.
- Gate-selection receipt: answers empty, suggested gates empty, unclear gates empty,
  operator confirmation not required.
- Operator-selected optional gates: none; explicit operator bypass recorded in
  Lifecycle events.
- No specialized gate will be launched.
- The mandatory independent reviewer pair and final context-reviewer remain required.

## Review launch evidence

- Focused architect command: `uv run pytest tests/test_remote_installation.py`
  — 10 passed in 2.06 seconds.
- Full repository suite, mypy, and optional gates were not run under the
  recorded operator bypass.
- Reviewer model resolution was reused from the same session:
  `reviewer=openai/gpt-5.6-luna` and
  `reviewer-2=mimo/mimo-v2.6-pro`, both installation-sourced with distinct
  semantics and matched materialized status.

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated; model-family diversity disclosed from evidence, never assumed.
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

- The corrective implementation uses the current exact local instance and must not edit another worktree.
- Only the three permitted files may change.
- Integration is not split across child worktrees because the correction is intentionally narrow and the operator limited the review to the mandatory pair.

## Risks and open decisions

- No live GitHub release or clean-machine evidence will be produced in this corrective cycle.
- The full repository suite, 104 redesign skips, and 18 known downstream mypy errors remain outside this corrective verification and must remain disclosed.
- The release workflow's GitHub repository Ruleset configuration is external evidence; the workflow ancestry check is the repository-controlled defense.
- The `curl | bash` origin remains network-dependent and is not independently authenticated by the checksum.

## Completion evidence

No implementation or corrective verification has been performed yet. The original task was archived with a deprecated receipt, and this corrective task was created with `sign_task`.

## Finding analysis

- Both mandatory independent reviewers submitted `created` participant
  receipts. `resume_findings` returned ten corrective findings.
- The architect focused command was
  `uv run pytest tests/test_remote_installation.py`: 10 passed in 2.06
  seconds. The operator bypassed the complete suite, mypy, and optional gates;
  no such checks were run.
- Corrected advisory review returned `human_review_required` for all ten
  positions, with no alerts, no automatic correction, and no automatic
  promotion.
- Consolidated findings:
  - Medium: `r2c-001` signal handling swallows pre-install termination and
    races cleanup with an un-reaped child.
  - Medium: `r2c-002` / overlapping `CORR-REMOTE-006-001` raw `/dev/tty`
    diagnostics remain in no-terminal fallback.
  - Medium: `r2c-003` archive-safety tests accept post-extraction layout
    failure and do not prove no escape.
  - Medium: `r2c-004` no-terminal and signal tests depend on whether the
    runner has a controlling terminal.
  - Low: `r2c-005` duplicate-asset download-order oracle is vacuous.
  - Low: `r2c-006` prompt-dependent EOF behavior lacks an oracle.
  - Low: `r2c-007` malformed checksum manifests lack focused coverage.
  - Low: `r2c-008` workflow/README consistency checks are hardcoded and do not
    parse the workflow or compare the runtime version.
  - Low: `r2c-009` parser stderr is masked in a temporary file.
- Operator disposition is pending. No corrective change or promotion is
  authorized by the review result.

## Deviation report and operator disposition

The accepted findings listed in the signed header are the corrective scope. The original review bundle remains archived and immutable. No new findings or disposition exist yet.
