---
signature_version: 2
task_id: HARPIA-INSTALL-HARNESS-003
kind: standard
status: deprecated
date: '2026-12-17'
module: install, adapters, config
objective: Detect and register all compatible harnesses during installation without
  manual harness selection.
scope_summary: Detect supported harnesses, apply OpenCode compatibility, register
  available compatible harnesses with partial failure reporting, record machine availability
  and isolate reusable detection and registration for future CLI; defer init changes.
keywords:
- detection
- harness
- install
- opencode
- registration
origin_task: null
replacement_task: HARPIA-INSTALL-HARNESS-003-CORR-001
accepted_findings: []
result_summary: Superseded by approved corrective cycle for installer registration
  and diagnostics findings; intermediate downstream breakage and residual race risks
  recorded.
verification_summary: Architect suite 1645 passed, 116 skipped, 2 warnings; mypy failed
  with 22 errors. Five independent participant findings submitted; final context handoff
  completed. Skips are missing evidence.
source_path: .harpia/tasks/future/install-init-redesign/003-harness-detection-and-auto-selection.md
---

# Task: Installation harness detection and registration

## Objective and operator decisions
Detect OpenCode, Codex and Claude Code using adapter availability. Installation must not prompt for a harness. Register Harpia in all detected compatible harnesses, record machine availability and distinguish failed registrations from successful ones. If none are detected, stop and identify supported harnesses. Exclude an incompatible OpenCode with a diagnostic; proceed with other compatible harnesses. Report registration failures and proceed only if at least one registration succeeds. Separate detection and registration so future addition/removal commands can reuse them. No backwards compatibility is required. Preserve existing model preference semantics.

## Scope and non-goals
Permitted application files: `src/harpia/install/**`, `src/harpia/adapters/harness/**`, `src/harpia/config/global_config.py`; relevant focused files under `tests/`. Any other application file requires operator approval. Do not implement per-project selection or change `harpia init` (card 005); do not implement a CLI command (future card 003B); do not introduce a temporary globally selected harness. Existing downstream consumers may require follow-up in card 005 and this limitation must be disclosed, not hidden. Card 001 concurrently modifies `global_config.py` in another worktree; preserve and explicitly integrate its changes later, without touching that worktree.

## Acceptance criteria
- Installation detects supported harnesses deterministically using adapter availability and does not prompt for a harness selection.
- When none are detected, installation stops and identifies OpenCode, Codex, and Claude Code as supported.
- An incompatible OpenCode is reported and excluded, while other compatible harnesses can proceed.
- Harpia is registered with each available compatible harness; failures are reported, failed registrations are not presented as ready, and installation proceeds only if at least one registration succeeds.
- Machine-level persistence distinguishes detected, compatible, and successfully registered harnesses.
- Detection and registration boundaries are reusable for future harness addition and removal without implementing those commands here.
- Focused tests use fakes to cover detection, compatibility, partial success, failure and relevant side effects; safe rollback and incomplete recovery are reported.
- The architect runs the complete test suite; operator-authorized skipped tests and their missing coverage remain explicitly disclosed and scheduled for restoration.

## Risks
Exact persistence contract and safe intermediate integration are implementation risks. Downstream consumers and security-sensitive tests are temporarily affected under the operator's recorded override; do not treat skips as passing evidence.

## Verification
Implementer task-perimeter: `uv run pytest tests/test_install_real.py tests/test_install_flow.py tests/test_install_mcp_resilience.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_onboarding.py tests/test_project_config.py` (plus new or affected focused tests, not the complete suite).
Architect hard gate after implementation: `uv run pytest` exactly once before review; repeat after any subsequent application/test change. Additional architect checks: `uv run ruff check .`, `uv run mypy`, `git diff --check`. Record commands, exit codes, warnings, timings and limitations. Reviewers use this evidence and do not rerun repository suites by default.

## Participants
Implementer: `backend-developer`, configured in `.harpia/project.yml` and available in the harness. Independent reviewers: `reviewer` and `reviewer-2`; final context reviewer: `context-reviewer`. Optional gate selection pending.

## Governance preparation
Operator explicitly requested direct preparation of future cards 003 and 003B and locally missing skill files before this cycle. This preparation skipped implementation delegation and independent review for those planning-only changes; structural verification consisted of checking copied skill files against library sources and inspecting the resulting task artifacts. `task-authoring` was supplied manually by the operator. These actions do not constitute implementation or review evidence. The 003A MCP-worktree correction is a possible future task, not authorized here.

## Gate selection receipt
Selector status: selected. Answers: http-api no; mcp-protocol no; dba no; screen-design no; system-design no; qa-regression yes; auth-and-secrets no; cli no; performance no; concurrency no; observability no; filesystem yes; security yes. Suggested: `qa-regression-reviewer`, `filesystem-reviewer`, `security-reviewer`; unclear: none. Although the receipt reports `operator_confirmation_required: false`, the architect's governing two-gate rule requires an operator choice because three gates were suggested. Launch is paused pending that choice; no implementer or reviewer has been delegated.
Operator decision 2026-12-17: authorize all three suggested optional gates. Selected launch set: `qa-regression-reviewer`, `filesystem-reviewer`, `security-reviewer`.

## Operator decision: intermediate init breakage
On 2026-12-17 the operator explicitly authorized the intermediate redesign to break `harpia init` until card 005; the trail will not be merged to main before the integration is fixed. The implementer may mark only init tests that actually require it as skipped, with explicit reasons, and must enumerate every skipped test and its reason. Skips are not passing evidence. Card 005 must remove those skips and correct all init regressions. Other downstream limitations must be disclosed, not silently treated as accepted or skipped. The architect's full-suite gate remains required, with skips recorded. The operator approved no temporary global harness selection.

## Operator decision: trail-wide intermediate breakage
On 2026-12-17 the operator explicitly authorized intermediate breakage throughout the redesign trail, including non-init downstream workflows, and permitted skips of tests affected by these changes. The trail is not to be merged to main before all functionality is restored. The implementer must document every affected workflow, skipped test, reason and proposed future owner; skips are not passing evidence. Do not silently skip unrelated failures or security and safety checks. The architect will update the relevant future cards and, only after all modifications are known, create a future reconciliation task if necessary, with an explicit inventory and removal of all skips. Access to the original worktree's card 005 is currently denied from this session and must be resolved; this limitation does not authorize modifying another worktree. The architect complete-suite hard gate remains required, with all skips disclosed.

## Architect verification in progress
`uv run pytest`: started once; still running after 120 seconds, result pending. `uv run ruff check .`: exit 0. `uv run mypy`: exit 1, 22 errors in seven files, caused by removed `HarnessSettings.name` or obsolete constructor use in deferred downstream consumers. `git diff --check`: exit 0. Mypy failure is real and is not passing evidence; operator authorized intermediate breakage, not a bypass of the full-suite hard gate. Architect review launch is blocked until the suite result is known and the canonical gate is satisfied or the operator explicitly decides on any bypass.

## Architect complete-suite result
`uv run pytest`: exit 1; 131 failed, 1630 passed, 2 FastMCP deprecation warnings; 456.38s (wall 7m36.562s). Full output: `/home/kerestes/.local/share/opencode/shell/18103c7d2f49c0ce079dd0bf98176be8227d6089/sh_285d0b2b9001qb39WY8OO6LILG.out`. No skips reported. Failures span init, model configuration, diagnostics, reviewer resolution, skill binding, stack, MCP runtime, decider and task review/search tests; some use obsolete global config fixtures and some assert older installer behavior. Causes have not been independently classified per test. Gate failed; reviews are blocked. The operator already authorized skips for tests genuinely affected by this redesign; each skip must be traceable and not obscure unrelated failures or security checks. Full suite must run again after any changes.

## Architect complete-suite rerun
After authorized test changes, `uv run pytest`: exit 0, 1645 passed, 116 skipped, 2 FastMCP deprecation warnings, pytest reported 436.52s (shell real 7m10.252s). The 116 skips are operator-authorized missing evidence, not passing tests. They cover `tests/test_init.py` (33 cases), `tests/test_cli.py` (1), `tests/test_cli_models.py` (13), `tests/test_diagnostics.py` (26), `tests/test_reviewer_model_resolution.py` (20), `tests/test_skill_binding_mcp.py` (17), `tests/test_agent_routing_phase3.py` (3), and `tests/test_stack_integration_phase4.py` (3). Exact skipped cases and reasons are recorded as skip decorators in those test files. Coverage gaps include init rollback and symlink protection, model redaction and recovery-path reporting, diagnostics privacy/read-only behavior, and skill-binding conflict, symlink, and rollback checks. Operator requires all skips removed and functionality restored before merge to main; future task reconciliation is required. The earlier `uv run mypy` failure (22 errors in seven files due to missing `HarnessSettings.name`) remains unresolved; no passing mypy claim is made. Focused implementer evidence: installer and MCP runtime 345 passed, affected downstream 143 passed and 116 skipped, additional independent checks 31 passed (overlap possible). Full-suite output: `/home/kerestes/.local/share/opencode/shell/18103c7d2f49c0ce079dd0bf98176be8227d6089/sh_285e1d7fb001oOi980BXPK1HH7.out`.

## Reviewer model resolution and launch limitation
Live `resolve_reviewer_models` for this exact instance returned semantics `distinct`, source `installation` for both: reviewer requested `mimo/mimo-v2.6-pro`, reviewer-2 requested `openai/gpt-5.6-luna`; both materialized statuses `model_absent`, no drift. Model identities are unattested and no family-diversity claim is made. The harness tool instruction prohibits passing an explicit model to a subagent unless the operator explicitly asks for a particular model; the architect contract requires passing both resolved models. Reviewer launch is paused for the operator to explicitly authorize those exact requested model IDs; neither reviewer nor optional gate has yet been launched.
Operator explicitly authorized the resolved model IDs. Launched reviewer with requested `mimo/mimo-v2.6-pro` (installation) and reviewer-2 with requested `openai/gpt-5.6-luna` (installation); both session receipts omit model identity, so attestation is unknown. Distinct requested identifiers are not proof of distinct model families. Launched authorized optional gates qa-regression-reviewer, filesystem-reviewer and security-reviewer with harness defaults. All participants instructed to perform independent initial reviews and submit one complete participant-mode batch; submissions pending.
Filesystem-reviewer session reported participant submission failure: `Participant submission requires a valid signed current task for the exact local instance.` No receipt. Session reported two potential filesystem issues but no persisted complete batch; review submission is missing pending resolution. Full-suite staleness not independently established by reviewer; architect recorded post-change suite before launching reviews.
Security-reviewer session likewise reported signed-task validation rejection from participant submission and no receipt; it reported a possible rollback concern. `resume_findings` on the exact instance independently resolved task `HARPIA-INSTALL-HARNESS-003` but returned an empty participant list at this moment; this does not establish cause of the participant submission failures or completeness.
QA-regression-reviewer reported the same signed-task participant submission failure, no receipt. It identified potential skipped-safety coverage and partial-registration exception handling issues; without a complete persisted batch these remain unsubmitted observations.

## Participant submission recovery
Operator requested adding the missing `## Acceptance criteria` section and recalling participants whose submissions failed. The MCP review-context parser requires that exact section; participant-mode wraps a `ReviewContextError` in the same generic invalid-signed-task message. The signed header was not changed; `resume_findings` had resolved it successfully. Recalling affected participants to submit their original independent findings without reading peer reports or rerunning the suite.
Security-reviewer resubmission succeeded: participant receipt outcome `created`, one finding, aggregate status `no_suspicion_detected`, SHA-256 `690e1d8947a5e180c785f81a4a0eed986f0b173fc0c17ea2ad15bff9da74d707`.
Reviewer-2 resubmission: receipt `created`, one finding, `human_review_required`, SHA-256 `65dc1c3bb3da519077496afac8d3d1717276edbe52e81b72eeb5b55e797cf915`. QA-regression-reviewer resubmission: `created`, two findings, `human_review_required`, SHA-256 `7a7c93087faa3191ac3586e180d26e648170b44f730b6c99f99af55f50c5caa9`.
Filesystem-reviewer resubmission: receipt `created`, two findings, `no_suspicion_detected`, SHA-256 `2c874eb523589198391048b1c5a4d8449eb1052b28d573be1880fd4c44437a57`.

## Advisory analysis and consolidation
All five participants submitted `created` receipts; reviewer receipt hash `0f9ba250a944f6c15fb2afa208755614a198597ef8e788525b38a8ea8de96e91`. Architect called advisory `harpia_review_findings` on the 12 structured findings. First call omitted required `content`, yielding `finding_malformed` / `human_review_required` for all; this was an input limitation, not review evidence. Retried with `content` and references: aggregate `human_review_required`, no alerts, no automatic correction or promotion. Per finding: FS-INSTALL-003-001 human_review_required (review_context_unavailable); FS-INSTALL-003-002 human_review_required (review_context_unavailable); QA-HARNESS-001 human_review_required (review_context_unavailable); QA-HARNESS-002 human_review_required (review_context_unavailable); HAR-REV-001 human_review_required (review_context_unavailable); HAR-REV-002 human_review_required (review_context_unavailable); HAR-REV-003 human_review_required (review_context_unavailable); HAR-REV-004 human_review_required (review_context_unavailable); HAR-REV-005 no_suspicion_detected (no diagnostics); HAR-REV-006 human_review_required (review_context_unavailable); R2-HARNESS-REG-001 human_review_required (review_context_unavailable); HARPIA-INSTALL-HARNESS-003-SEC-001 human_review_required (review_context_unavailable). Advisory statuses do not change severity, findings, or disposition. Participant System One metadata remains separately stored in report front matter. Overlaps: security finding overlaps both filesystem findings; reviewer-2 and QA-002 overlap; QA-001 and HAR-REV-002 both relate to skip evidence. The reported disclosure aspect of HAR-REV-001 is narrowed by the implementer's report and active task, which already mention the affected workflows; fake-based coverage remains a separate observation. Operator disposition pending.

## Operator corrective disposition
On 2026-12-17 the operator approved a corrective cycle for `FS-INSTALL-003-002`, `QA-HARNESS-002`, `R2-HARNESS-REG-001`, `HAR-REV-003`, `HAR-REV-004`, `HAR-REV-005`, and `HAR-REV-006`. `QA-HARNESS-002` and `R2-HARNESS-REG-001` overlap. The approved fix for unsafe pre-existing symlink paths must also address the overlapping non-race aspect of `HARPIA-INSTALL-HARNESS-003-SEC-001`. The concurrent-update / concurrent-symlink-substitution aspects of `FS-INSTALL-003-001` and `HARPIA-INSTALL-HARNESS-003-SEC-001` are proposed accepted residuals: no locks, journal, cross-file transactions or universal race-proof guarantees. `HAR-REV-001`, `HAR-REV-002`, and `QA-HARNESS-001` remain deferred to the redesign trail and pre-merge reconciliation; operator-authorized 116 skips and 22 mypy errors are not passing evidence. Dry-run alignment belongs to card 004. The operator requires a future reconciliation card after corrective modifications are known and task 005 to restore init tests. Replacement task ID: `HARPIA-INSTALL-HARNESS-003-CORR-001`. No implementation is authorized until original task is archived through `promote_task` with deprecated receipt, new task is signed and gates selected.

## Final context handoff
`context-reviewer` updated `.harpia/context/current_state.md`, `decisions.md`, and `modules.md`, describing current transition, remaining breakage, skips and approved-not-yet-implemented correction. Architect inspected the context diff against task and code; `git diff --check -- .harpia/context` exited 0. No tests were rerun, and context handoff is not approval or a correction. Operator decision to correct is recorded above; deprecated archival pending receipt.
