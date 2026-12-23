---
signature_version: 2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
kind: corrective
status: deprecated
date: '2026-12-23'
module: cli
objective: Prevent installer diagnostic and activity messages from aborting on incompatible
  terminal encodings and restore remote EOF/termination evidence.
scope_summary: Prioritize High diagnostic encoding; include Medium remote EOF and
  Low remote termination gaps, plus overlapping activity-label safety.
keywords:
- banner
- cli
- encoding
- installation
- regression
- remote
origin_task: .harpia/tasks/past/2026-12-23-HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001.md
replacement_task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
accepted_findings:
- corr-encoding-guard-partial
- corr-remote-activity-termination-unasserted
- corr-remote-eof-coverage-removed
- r2-corr-banner-installer-diagnostic-encoding-001
result_summary: Deprecated on operator direction for comprehensive encoding corrective
  cycle covering all reachable install/update user-facing writes.
verification_summary: 'Architect suite exit 0: 2093 passed, 2 FastMCP warnings. CORR-002
  fixed TTY diagnostic path but residual encoding writes remained; final context handoff
  reviewed.'
source_path: null
---

# Second corrective cycle: diagnostics encoding and remote evidence

## Plan objectives

- OBJ-001: Prevent installer diagnostics and activity rendering from aborting installation/update on strict or incompatible terminal encodings; this is the highest-priority High finding.
- OBJ-002: Restore separate remote EOF coverage and explicitly verify remote activity termination; include overlapping activity-label safety.

## Accepted findings and disposition

Priority: High `r2-corr-banner-installer-diagnostic-encoding-001`. Included: Medium `corr-remote-eof-coverage-removed`, Low `corr-remote-activity-termination-unasserted`, and overlapping Low `corr-encoding-guard-partial`. The diagnostic risk predates banner correction; do not present it as newly caused by it. Preserve original severity and evidence in prior archived reports. The header normalizes IDs to lowercase. Prompt future-risk and startup-log observations remain out of scope and unresolved. CLI/QA gate reports had no findings but no receipts; do not treat them as passed.

## Included and excluded

- Route all installer-facing stdout diagnostic/progress writes used in production entrypoint through one encoding-safe path, including detection diagnostics, while preserving non-TTY behavior and direct API callback semantics. Do not merely catch the current exception in main; protect writes where they occur. Preserve existing safety behavior for security or failure reporting.
- Protect activity rendering in `terminal_progress` against strict encoding errors; non-ASCII stage labels should be safely written or omitted rather than abort. Retain existing ASCII fallback for banner and non-TTY silence.
- Add a regression for incompatible OpenCode harness diagnostic containing Unicode, with a second compatible harness, and verify installation continues rather than raising UnicodeEncodeError. Add an activity rendering regression for non-ASCII labels.
- Restore a separate remote EOF scenario with real install.sh/remote-install.sh fixture and strengthened outcome/diagnostic assertions and banner reachability, retaining the affirmative activity scenario. Verify no post-failure activity frames in the remote activity test using bounded draining.
- Preserve stdlib-only bootstrap, TTY-only banner/activity, noninteractive, dry-run, JSON, --version, prompts, effects, security, recovery and exit behavior. No changes to `remote-install.sh`, prompt boundary, startup logging, staging cleanup, MCP or unrelated presentation.

## Permitted files

- `src/harpia/install/terminal_progress.py`, `src/harpia/install/installer.py`, `src/harpia/install/updater.py`, `src/harpia/install/harness_detection.py` only as strictly needed, and `src/harpia/install/staging.py` only if strictly needed.
- `tests/test_install_terminal_progress.py`, `tests/test_install_script.py`, `tests/test_remote_installation.py`, `tests/test_install_update.py`, `tests/test_install_update_stable.py`, `tests/test_install_simplified.py`, `tests/test_install_lifecycle_stage1_stage2.py`.
- Final context-reviewer may edit `.harpia/context/**`; architect appends lifecycle evidence only.

## Acceptance criteria

- On strict ASCII TTY, an incompatible-harness Unicode diagnostic does not abort install apply; installer continues toward staging or reports a meaningful non-encoding failure. Non-ASCII activity labels likewise do not raise UnicodeEncodeError. Banner artwork still preserved on capable terminals and ASCII fallback on incompatible streams.
- Remote EOF scenario is separate from affirmative activity scenario and checks exit 1 and `Harpia installation failed` plus remote banner reachability. Remote activity test checks no activity frames after failure diagnostic. Non-TTY and FORCE_COLOR behavior unchanged.
- Existing dry-run, JSON, --version, arguments, exit, prompts, security, lifecycle and recovery behavior preserved. Installer interruption may leave staging directory; this pre-existing behavior remains documented, not claimed as corrected.
- Focused tests pass and static checks pass; architect-owned complete suite passes for corrected code, with previous suite evidence invalid.

## Verification ownership

Implementer focused perimeter: `uv run pytest -q tests/test_install_terminal_progress.py tests/test_install_script.py tests/test_remote_installation.py tests/test_install_update.py tests/test_install_update_stable.py tests/test_install_simplified.py tests/test_install_lifecycle_stage1_stage2.py`; static `uv run ruff check .` and `uv run mypy`. Implementer does not run full suite. Architect owns `uv run pytest -q` after implementation and before review, records exit, duration, warnings, limitations; freezes application/tests after pass. Reviewers/gates do not rerun suite by default; supplemental isolated checks allowed.

## Roles and risks

Implementer backend-developer; optional gates selected by MCP; independent reviewer and reviewer-2; final context-reviewer. Risks: masking meaningful diagnostics, weakening security handling, PTY hangs, false activity termination inference, and accidental actual installation. Use isolated synthetic fixtures.

## Gate selection — 2026-12-23

`select_gates` selected `cli-reviewer` and `qa-regression-reviewer`; other four no; no unclear answers. Two suggested gates; canonical launch without additional confirmation.

## Corrective implementation and triage — 2026-12-23

Implementer reports safe `_write_safe` with ASCII replacement and silent second-failure suppression; `TerminalProgress.diagnostic` and safe `_render`; production `installer.main` routes `_progress` through `progress.diagnostic` and `_stage_progress` through `progress.stage` on TTY. Focused GREEN for four target tests and perimeter: 152 passed; ruff exit 0; mypy exit 0 (139 files). Architect inspected implementation and relevant tests. High finding is addressed at production diagnostic path; tests include incompatible OpenCode Unicode diagnostic with compatible Codex/Claude. Remote EOF separate scenario and remote post-failure termination assertion restored/added. Residual caveats: `_write_safe` omits output if ASCII retry fails; `main` still uses direct `print` for post-success messages and errors (outside accepted findings); non-TTY default `_print_progress` unchanged. Pre-existing installer staging-directory interruption limitation remains documented.

`implementation_triage` assessed; both objectives reported_coverage; model jev-1.14.0, no diagnostic. This is advisory comparison of unverified report only, not proof; inspection above is separate.

## Architect complete-suite hard gate — 2026-12-23

`uv run pytest -q` exit 0: 2093 passed, 2 FastMCP deprecation warnings; pytest 1147.08 s, wall 1148.56 s. No skips reported. This gate validates corrected code and freezes application/tests. Live installation and network not exercised.

Review launch: reviewer session ses_d5e1591cbffesy5cD3u2sgUwgL requested mimo/mimo-v2.6-pro; reviewer-2 session ses_d5e1591c6ffeqH40w25lZaCfLo requested openai/gpt-5.6-luna. Harness returned session IDs without model attestation; identities unattested and no cross-family diversity claim. Gates cli-reviewer session ses_d5e1591d4ffeYKQIYoefcMTRRY and qa-regression-reviewer session ses_d5e1591c1ffep2HHZu3fNJZ0ZX launched with defaults. Initial submissions isolated.

Review limitation: qa-regression-reviewer session ses_d5e1591c1ffep2HHZu3fNJZ0ZX was cancelled without a report or MCP receipt. It is not treated as passed. Will relaunch the same declared participant with harness default after other reviews finish, reusing session resolution; no finding or receipt is fabricated.

Operator instruction 2026-12-23: relaunch qa-regression-reviewer explicitly with requested model `openai/gpt-5.6-luna` (same model as reviewer-2 by operator choice). Requested, not attested; no cross-family claim for this pair. Previous QA session cancelled with no report or receipt.

QA relaunch session ses_d5e0f47edffetKKet9mpAPmrz6 requested openai/gpt-5.6-luna. Harness returned session ID without model attestation; requested only.

QA relaunch result: qa-regression-reviewer (requested openai/gpt-5.6-luna, unattested) found no confirmed findings and made no MCP submission because empty batches are rejected. No receipt exists; the session report is evidence of review work, not a participant receipt. Live installation/network not exercised.

## Review consolidation — CORR-002, 2026-12-23

`resume_findings` returned cli-reviewer (2), reviewer (1), reviewer-2 (1). QA relaunch reported no confirmed findings and no MCP submission because empty batches rejected; no receipt. Severity order: High `r2-corr-encoding-no-compatible-001`: no-compatible-harness error written to strict-ASCII stderr without safe writer. Medium overlaps: `corr-encoding-guard-residual-unsafe-writes-001` (model-pull, non-TTY default diagnostics, post-apply prints) and `corr002-installer-main-unguarded-postsuccess-and-failure-prints` (failure/success/warning/registration prints). Low `corr002-updater-main-unguarded-postsuccess-warning-print` (updater result/warning prints and failure handler pattern). Accepted High diagnostic path on TTY and remote EOF/termination improvements were traced as fixed; remaining issue is broader encoding-safe coverage, including stderr/non-TTY/model-pull paths.

Participant System One: installer post-success/failure `consistent`; updater `consistent`; reviewer medium `human_review_required` diagnostic `finding_budget_exceeded`; reviewer-2 High `consistent`; no triage tags. Canonical advisory aggregate `human_review_required`; installer post-success and reviewer medium `no_suspicion_detected`; updater and High `human_review_required`; no alerts or diagnostics. Advisory is not severity/disposition evidence. Await operator decision; no correction or promotion.

## Operator disposition — 2026-12-23

Operator requests a comprehensive next corrective cycle for the encoding-failure class, not only the named residual cases. Scope must include every reachable user-facing write in install apply and update: TTY/non-TTY progress and diagnostics, prompts, installer/updater failure and post-success reporting, continuation child-process diagnostics/protocol output, and shared installer progress/model-output helpers. Skip `select_gates`; use the previously selected `cli-reviewer` and `qa-regression-reviewer` gates. Reviewer models remain requested `mimo/mimo-v2.6-pro` for `reviewer` and `openai/gpt-5.6-luna` for `reviewer-2`; one gate, `qa-regression-reviewer`, requested `openai/gpt-5.6-luna`. Current task will be deprecated for replacement `HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003` after final context handoff.

## Final context handoff — CORR-002, 2026-12-23

Context-reviewer updated only `.harpia/context/current_state.md`, `decisions.md`, `design.md`, and `modules.md` to record TTY-only diagnostic fix, residual encoding writes, and approved comprehensive CORR-003. Architect inspected diffs; `git diff --check -- .harpia/tasks/current.md` was not run for task body, but `git diff --check -- .harpia/context/` exit 0. No suite rerun; no correction or promotion claimed. Handoff complete.
