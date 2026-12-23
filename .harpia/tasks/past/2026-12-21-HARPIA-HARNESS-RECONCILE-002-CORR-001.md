---
signature_version: 2
task_id: HARPIA-HARNESS-RECONCILE-002-CORR-001
kind: corrective
status: promoted
date: '2026-12-21'
module: cli, install, tests
objective: Correct harness reconciliation CLI output streams, rollback classification
  and color test evidence.
scope_summary: Fix accepted CLI-RECONCILE-001, QA-HARNESS-RECONCILE-001 and REV-001
  only, preserving existing interactive registration semantics.
keywords:
- color
- harness
- reconcile
- rollback
- streams
origin_task: HARPIA-HARNESS-RECONCILE-002
replacement_task: null
accepted_findings:
- cli-reconcile-001
- qa-harness-reconcile-001
- rev-001
result_summary: Operator approved as-is; CLI streams, absent-target rollback classification
  and color test improvements implemented. REV-CORR-001 Medium and R2-CORR-001 Low
  remain unresolved accepted residuals; interpreter symlink restriction rejected as
  disproportionate and remains a limitation.
verification_summary: 'Architect uv run pytest -q exit 0 within 2700s: 2118 passed,
  2 FastMCP deprecation warnings. Implementer focused 113 passed, Ruff and mypy passed,
  diff check passed (untracked excluded). Independent reviewers submitted findings;
  CLI and QA reported no findings without receipts. Final context handoff validated;
  live harness interoperability and concurrency unverified.'
source_path: .harpia/tasks/past/2026-12-21-HARPIA-HARNESS-RECONCILE-002.md
---

# Correct harness reconciliation findings

## Plan objectives

- OBJ-001: Keep interactive prompts and operational failure diagnostics visible with redirected stdout.
- OBJ-002: Accurately report incomplete rollback when an originally missing target remains occupied by a non-regular entry.
- OBJ-003: Make harness CLI color and NO_COLOR test evidence discriminating.

## Operator disposition and scope

On 2026-12-21 the operator authorized this correction-only cycle for CLI-RECONCILE-001, QA-HARNESS-RECONCILE-001 and REV-001. Original task HARPIA-HARNESS-RECONCILE-002 was deprecated with receipt outcome created and its four participant reports archived by promote_task. Read the original task and reports for exact evidence. Correct only these three accepted findings. The operator rejected R2-HARNESS-001's blanket symlink restriction as disproportionate for a user-controlled local installation; this limitation remains unfixed. REV-002 is informational, no general helper refactor requested. Do not alter unrelated commands, shared presenter, other harness functionality, model/provider settings, projects, real host harness configuration, symlink policy or CLI migration work being performed separately.

## Permitted files

- `src/harpia/adapters/cli/commands/harness.py` (CLI stream fix only).
- `src/harpia/install/registration.py` (bounded rollback verification correction only; preserve safe objects rather than deleting unknown/unsafe entries).
- `src/harpia/engine/use_cases/harness_reconcile.py` only if necessary to communicate rollback classification accurately.
- `tests/test_cli_harness_reconcile.py`, `tests/test_harness_reconcile.py`, `tests/test_harness_detection_install.py`, `tests/test_harness_adapters.py` for relevant regression tests.

Original task changes exist in the working tree and are baseline for this corrective task, not authorization for unrelated modifications. Context changes remain for final handoff.

## Acceptance criteria

- [ ] Consent prompts and retry instructions remain visible on stderr when stdin is a terminal and stdout redirected; operational failure diagnostics reach stderr, while normal results remain on stdout. Consent, no-TTY behavior, exit codes, palette and ordinary output behavior remain consistent.
- [ ] If an originally absent registration path remains occupied after failed/interrupted registration by a directory, symlink or other unsafe/non-regular entry, restoration must not be reported as clean. Preserve unknown objects and disclose rollback failure; retain existing behavior for successfully restored regular files and correct existing-target snapshots. Add isolated regressions for failure and interruption, and check installer/shared rollback consumers as appropriate.
- [ ] Add discriminating command-specific styled terminal and NO_COLOR evidence, as well as non-TTY no-ANSI coverage; tests must fail if color behavior is broken instead of relying solely on non-TTY output.
- [ ] Tests use synthetic harnesses and isolated HOME/XDG directories, never touch host registrations. Scope excludes real interoperability and new concurrency or symlink protection guarantees.

## Verification ownership

Implementer: TDD and focused `uv run pytest -q tests/test_harness_reconcile.py tests/test_cli_harness_reconcile.py tests/test_harness_detection_install.py tests/test_harness_adapters.py tests/test_cli_layout.py`, plus `uv run ruff check .`, `uv run mypy`, and `git diff --check`. Report exact results including untracked-file limitation. Do not run full repository suite.

Architect: inspect diff and focused evidence, call `implementation_triage`, then run `uv run pytest -q` exactly once as complete-suite hard gate before reviews; record exact result, duration and warnings. Original task's 2110-pass suite is invalid for any subsequently changed application/test files. After a pass freeze application/tests; any later change requires a new complete suite. Reviewers/gates are independent and read-only; no repository suite reruns unless explicitly authorized. Final context-review follows disposition before promotion.

## Roles and gates

Implementer: backend-developer. Independent reviewers: reviewer and reviewer-2; resolve launch models live per active architect contract. Final context-reviewer. Available registered optional gates: cli-reviewer, filesystem-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer, system-design-reviewer. Gate selection pending; selection must reflect this corrective scope, not be inferred from previous cycle.

## Risks

Shared registration rollback is also used by installer; avoid unbounded refactor and test regressions. stdout/stderr redirection and real terminal behavior require discriminating isolated tests. No real native harness interoperability or full interprocess atomicity is claimed.

## Lifecycle events

- type: corrective-cycle
  root_task_id: HARPIA-HARNESS-RECONCILE-002
  origin_task: .harpia/tasks/past/2026-12-21-HARPIA-HARNESS-RECONCILE-002.md
  accepted_findings:
    - CLI-RECONCILE-001
    - QA-HARNESS-RECONCILE-001
    - REV-001
- 2026-12-21: Operator authorized corrective cycle. Original archived by `promote_task` outcome created, status deprecated; replacement signed by `sign_task`, outcome created. Operator's rejection of blanket symlink blocking and REV-002 informational disposition are preserved above.
- 2026-12-21: `select_gates` returned selected: cli-reviewer yes, qa-regression-reviewer yes, filesystem-reviewer no, mcp-protocol-reviewer no, security-reviewer no, system-design-reviewer no; no unclear. Selected gates cli-reviewer and qa-regression-reviewer. Two-gate rule permits launch without further confirmation.
- 2026-12-21: Implementer reported focused suite 113 passed, Ruff and mypy exit 0, git diff --check exit 0 (untracked files excluded). Architect inspected CLI stream handling, rollback lexical-absence verification, task-specific tests and tracked diff. Triage returned assessed/reported_coverage for OBJ-001/002/003, advisory on unverified report. No real harness interoperability or new concurrency guarantee established.
- 2026-12-22: Architect's corrective full-suite run was cancelled when the server restarted; no result or pass is claimed. Operator explicitly requested a fresh suite run with a 45-minute timeout. The new invocation is `uv run pytest -q`, bounded by `timeout 2700s`; no review launched until it completes successfully.
- 2026-12-22: Architect-owned corrective suite `uv run pytest -q`, bounded by `timeout 2700s`, exited 0 (wrapper 0): 2118 passed, 2 FastMCP deprecation warnings (Tool.inputSchema and Tool.outputSchema), pytest 1396.65 seconds, shell elapsed 1409 seconds. Prior restart-cancelled invocation remains inconclusive. Application/test files frozen; any later changes invalidate this suite. No live harness interoperability established.
- 2026-12-22: Live reviewer resolver for corrective cycle returned shared model `mimo/mimo-v2.6-pro` for both reviewer and reviewer-2, source project, materialized status matched. Prior operator override requested MiMo/reviewer and OpenAI/reviewer-2 for the original task launch only. Corrective reviewer-2 assignment needs explicit operator decision because previous override was recorded as launch-scoped and the harness requires explicit model requests. No reviews launched; model identity unattested, no cross-family claim.
- 2026-12-22: Operator explicitly confirmed reviewer `mimo/mimo-v2.6-pro` and reviewer-2 `openai/gpt-5.6-luna` for this corrective review, overriding the live project resolver's shared MiMo assignment for reviewer-2 for this launch only. Both catalog models active; requested values not attested by launch metadata, no cross-family identity claim. Gates: cli-reviewer and qa-regression-reviewer.
- 2026-12-22: Corrective reviews launched independently: reviewer ses_d63cb5931ffehysTlD1lP2wJqP requested MiMo (unattested); reviewer-2 ses_d63cb5908ffe003Qu4v3ajyfmW requested OpenAI (unattested, operator override); cli-reviewer ses_d63cb5905ffe9v4tKZ5qY7I2Dq and qa-regression-reviewer ses_d63cb58d0ffeeudrQ19Q7ydeg8 with default models. No report is inferred from launch and no model-family diversity attestation claimed.
- 2026-12-22: cli-reviewer completed corrective review reporting no applicable findings and submitted no batch/receipt (empty submissions not accepted). No suite or supplemental command run by gate. Context still describes pre-correction behavior and requires final handoff.
- 2026-12-22: qa-regression-reviewer reported no applicable finding, no batch or receipt (empty batches rejected). Inspected correction tests and recorded suite evidence without rerunning; timestamps do not independently prove suite freshness. Live harness interoperability and concurrency unverified.
- 2026-12-22: reviewer-2 submitted one Low finding R2-CORR-001 regarding command-level styled-color evidence; participant receipt created. No repository suite or live harness interoperability checks rerun. Requested OpenAI model unattested. Details pending resume after remaining independent report.
- 2026-12-22: reviewer submitted REV-CORR-001 (Medium) with receipt created, status human_review_required and finding_budget_exceeded diagnostic; reviewer-2 submitted R2-CORR-001 (Low), receipt created, status human_review_required, no tags/alerts/diagnostics. CLI and QA reported no findings and no participant receipts. `resume_findings` returned those two present participants; complete initial reviews finished. Canonical advisory `harpia_review_findings` returned overall human_review_required; both findings human_review_required, no alerts or diagnostics. Advisory only, no severity change, correction or promotion. Await operator disposition; architect notes Medium reproduction synthetic, Low a test-evidence gap. No code change post-review.
- 2026-12-22: Operator directed promotion of corrective task as-is after the complete deviation report, without authorizing another corrective cycle. REV-CORR-001 (Medium, synthetic installer rollback false-failure classification) and R2-CORR-001 (Low, command-level styled TTY evidence gap) remain unresolved residuals, not corrections. Proceed to final context handoff, validate its diff, then `promote_task` with status promoted; no promotion is claimed without receipt.
- 2026-12-22: Final context-reviewer session ses_d63abc55bfferYUIzZ3DbaTwAK updated `.harpia/context/current_state.md` and `decisions.md`, describing implemented corrections and unresolved residuals. Architect inspected context diff and ran `git diff --check -- .harpia/context` exit 0. No application/test changes or suite rerun during handoff; recorded 2118-pass suite remains the latest gate. Proceeding with operator-approved as-is promotion.
