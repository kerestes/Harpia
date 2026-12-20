---
signature_version: 2
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
kind: corrective
status: promoted
date: '2026-12-17'
module: install, adapters, config
objective: Correct approved installer harness registration and diagnostic findings
  without expanding local concurrency guarantees.
scope_summary: Avoid rollback on rejected unsafe unwritten paths; handle defined operational
  registration failures; validate harness outcomes, clarify installer harness input
  and diagnostics, and strengthen targeted test evidence.
keywords:
- corrective
- harness
- install
- registration
- rollback
origin_task: .harpia/tasks/past/2026-12-17-HARPIA-INSTALL-HARNESS-003.md
replacement_task: null
accepted_findings:
- fs-install-003-002
- har-rev-003
- har-rev-004
- har-rev-005
- har-rev-006
- qa-harness-002
- r2-harness-reg-001
result_summary: Promoted with operator-accepted residual Low launcher symlink test-evidence
  gap and Informational warning wording; bounded installer rollback and Codex operational
  error corrections implemented. Concurrent races remain accepted residuals; trail
  reconciliation required before main merge.
verification_summary: 'Architect suite exit 0: 1667 passed, 116 skipped, 2 warnings;
  Ruff and git diff --check pass; mypy exit 1 with 22 deferred errors. Fresh independent
  reviewer assessments returned in conversation under operator-authorized MCP submission
  bypass; specialized gate reruns bypassed. Final context handoff validated.'
source_path: null
---

# Corrective task: Installer harness registration

## Objective and lineage
Correct only operator-accepted findings from `.harpia/tasks/past/2026-12-17-HARPIA-INSTALL-HARNESS-003.md`, preserving original review bundle. Signed header normalized accepted finding IDs to lowercase; original IDs are `FS-INSTALL-003-002`, `QA-HARNESS-002`, `R2-HARNESS-REG-001`, `HAR-REV-003`, `HAR-REV-004`, `HAR-REV-005`, `HAR-REV-006`.

## Scope and non-goals
Permitted application paths: `src/harpia/install/registration.py`, `src/harpia/install/contracts.py`, `src/harpia/install/installer.py`, `src/harpia/config/global_config.py`, relevant focused test files under `tests/`. Any additional file requires prior operator approval. Correct unsafe pre-existing symlink rollback when an adapter rejects the target without writing; preserve recovery for actual partial writes without claiming universal no-follow concurrency guarantees. Handle expected operational registration errors safely, continue remaining adapters after successful recovery, and never swallow arbitrary programming errors. Validate uniqueness in compatible harnesses. Avoid silently ignoring `InstallRequest.harness`; remove or explicitly reject it after auditing callers. Distinguish skipped, preserved, failed statuses in messaging. Strengthen the identified version-probe test. Complete dry-run alignment is card 004. No new harness, global selection, init, 003B command, compatibility migration, locks, journaling, universal race protection or repair of other deferred workflows. Preserve unrelated work and integrate later with card 001.

## Acceptance criteria
- A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback; an isolated regression test observes the target and reports outcome accurately.
- Real partial writes still trigger bounded recovery; failures or incomplete rollback are reported. Do not claim safety against concurrent symlink swaps or uncoordinated writers.
- A defined recoverable non-OS operational adapter failure is sanitized and does not prevent attempts for other compatible harnesses after successful recovery; test an observable later success and incomplete recovery separately. Unexpected programming errors remain explicit.
- `HarnessSettings` rejects duplicate `compatible` entries and tests cover the invalid state.
- Installer `InstallRequest.harness` is not silently ignored; audit callers and either remove the field or explicitly reject it. Full dry-run redesign remains outside this task.
- Registration messages distinguish skipped, preserved and failed results without implying success.
- The affected Jev enrollment test asserts that the OpenCode version probe occurred.
- Focused tests pass; the architect runs the full suite and transparently reports all operator-authorized skipped checks and their safety coverage gaps. No downstream limitation is claimed repaired without evidence.

## Risks and residuals
Operator accepted as residuals the concurrent-update and concurrent-symlink-substitution aspects of `FS-INSTALL-003-001` and `HARPIA-INSTALL-HARNESS-003-SEC-001`, without claiming correction. The non-race pre-existing-symlink aspect of SEC-001 is covered by this task. Original task has 116 authorized skips covering init, model privacy, diagnostics, reviewer resolution, skill-binding safety, and stack integration; `uv run mypy` had 22 errors. Preserve and disclose those failures; card 005 and the future post-correction reconciliation task must restore them before main merge. A reconciliation card is to be created after corrective changes are known. Prior access to the original worktree's card 005 was denied; do not edit another worktree without access.

## Verification
Implementer focused perimeter: `uv run pytest tests/test_harness_detection_install.py tests/test_install_real.py tests/test_install_mcp_resilience.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_project_config.py`; no complete suite by implementer. Architect hard gate: `uv run pytest` exactly once after implementation, and repeat after any subsequent source or test change; record exit code, duration, warnings and skips. Additional architect checks `uv run ruff check .`, `uv run mypy`, `git diff --check`. Reviewers use architect evidence and do not rerun suite unless explicitly authorized.

## Participants and gate selection
Implementer: `backend-developer`. Independent reviewers: `reviewer`, `reviewer-2`; final handoff: `context-reviewer`. Gate selection pending. No implementation delegation before gate selection permits it.

## Lifecycle
Original deprecated receipt: `created`, archived task `.harpia/tasks/past/2026-12-17-HARPIA-INSTALL-HARNESS-003.md`, findings bundle `.harpia/tasks/past/findings/HARPIA-INSTALL-HARNESS-003/`. Operator authorized intermediate breakage and skips in the origin task; these are not evidence of passing validation.

## Gate selection receipt
Selector status `selected`: http-api no; mcp-protocol yes; dba no; screen-design no; system-design no; qa-regression yes; auth-and-secrets no; cli no; performance no; concurrency no; observability no; filesystem yes; security yes. Suggested: `mcp-protocol-reviewer`, `qa-regression-reviewer`, `filesystem-reviewer`, `security-reviewer`; unclear none. Despite the receipt's `operator_confirmation_required: false`, the architect's governing two-gate rule requires an operator decision for four suggested gates. No implementer or review delegated pending that decision.
Operator decision 2026-12-17: launch the same optional gates as the original cycle: `qa-regression-reviewer`, `filesystem-reviewer`, `security-reviewer`. Suggested `mcp-protocol-reviewer` was not authorized and will not be launched; this is not passing MCP review evidence.

## Architect verification (corrective cycle)
- Complete suite `uv run pytest`: exit 0, 1651 passed, 116 skipped (operator-authorized, disclosed gaps — not passing evidence), 2 FastMCP deprecation warnings, 448.30s pytest (7m19.940s wall).
- `uv run ruff check .`: exit 0. `git diff --check`: exit 0.
- `uv run mypy`: exit 1, 22 errors in 7 files — all deferred `HarnessSettings.name` consumers from the trail redesign (init, dev_setup, implement_stack, bind_skills, diagnostics, model_configuration, resolve_reviewer_models). Not passing evidence; must be repaired before merge to main.
- Implementer focused evidence: perimeter 270 passed; RED regressions observed; new registration typing error fixed and focused mypy on registration.py passes.
- Application/test files frozen after this point. Any change invalidates this suite evidence.

## Corrective review launch
Live `resolve_reviewer_models` re-run: distinct, installation source — reviewer `mimo/mimo-v2.6-pro`, reviewer-2 `openai/gpt-5.6-luna` (operator previously authorized these exact IDs; both materialized_status=model_absent, no drift; attestation unavailable, no family-diversity claim). Launched reviewer, reviewer-2, qa-regression-reviewer, filesystem-reviewer, security-reviewer with isolated-submission duties and no suite reruns. Submitted receipts pending.
Reviewer-2 first corrective session failed: usage limit reached, no submission. Relaunched same declared participant with same requested model `openai/gpt-5.6-luna`; outcome pending.
Reviewer-2 relaunch also failed: usage limit reached. No submission exists for reviewer-2 in this corrective cycle unless a later session submits. Recorded as missing review; not fabricated, not attested. Other participants pending.
Filesystem-reviewer submitted: outcome `created`, 3 findings, `human_review_required`, SHA `77865ffafd5205bace378ef4ae1d4a40562a15549716feaef2f3df0b1b7f2707`. Verified per-harness symlink guard; findings concern outer integrated paths with pre-existing symlinks (no race). Supplemental isolated checks only.
Security-reviewer submitted: outcome `created`, 2 findings (Medium integrated rollback via pre-existing symlinked parent; Low skipped-coverage evidence), SHA prefix `dd174980…25d9d`. Supplemental isolated probe confirmed integrated path rewrite. Operator-accepted race residuals not re-raised.
QA-regression-reviewer submitted: `created`, 2 findings (1 Medium, 1 Low), SHA `8acbdba7628d35bd221fb1a258c2c883eedf2d48daa963976f3821928b03c0d6`. Verified duplicate/operational/rejection/probe criteria; Medium appears to concern integrated symlinked-parent path via isolated probes.
Reviewer submitted `created`, 2 findings, status `human_review_required`, SHA `3ba592d44d543a2ab7cd2ae1f3bb5aad7cf54f28234d239b920585683407e218`. On operator request, architect checked premature sessions: only reviewer-2 failed, twice due to usage limit. Third attempt launched same declared participant with same resolved and operator-authorized model; no participant identity attestation available. Other gates and reviewer have submitted receipts.

## Corrective review consolidation and advisory
Reviewer-2 third attempt submitted receipt `created`, SHA `f6b5a2ba1a297d893a9a8e6bf0cfc299f76c1b6360a072925ef1668a267abcd4`; prior usage-limit failures are not submissions. `resume_findings` returned five participants and 11 findings. Independent general reviewers were requested with distinct configured identifiers; attestation unavailable, no family-diversity claim. Advisory `harpia_review_findings` returned aggregate `human_review_required`, no alerts, no automatic correction or promotion. Per finding advisory statuses: `fs-corr001-outer-rollback-symlinked-parent` no_suspicion_detected; `fs-corr001-launcher-rollback-follows-symlink` human_review_required/review_context_unavailable; `fs-corr001-symlink-regression-test-scope-gap` human_review_required/review_context_unavailable; `qa-corr001-001` no_suspicion_detected; `qa-corr001-002` human_review_required/review_context_unavailable; `rev-corr-001` no_suspicion_detected; `rev-corr-002` human_review_required/review_context_unavailable; `r2-corr-symlink-rollback-001` human_review_required/review_context_unavailable; `r2-corr-operational-exception-002` human_review_required/review_context_unavailable; `sec-corr-001-001` human_review_required/review_context_unavailable; `sec-corr-001-002` human_review_required/review_context_unavailable. Advisory is not a severity or acceptance decision. Several independent findings overlap at integrated outer rollback and operational ValueError. Corrective operator disposition pending; no automatic correction or promotion.

## Operator-authorized same-task continuation
Operator explicitly directs the same developer session to continue this existing corrective task instead of archiving and signing a further task. Scope: complete the already-accepted integrated pre-existing-symlink rollback and real operational-exception criteria. This is a process override of the normal new corrective-task/archival cycle, not evidence that prior review findings were corrected. A separately reported launcher-symlink issue has not been authorized for correction in this continuation. The previous full-suite evidence becomes invalid if source/tests change; architect must rerun the full suite before renewed review. Independent reviews and operator disposition remain required; no review is skipped by this override.
Operator decision 2026-12-18 for same-task continuation: architect must independently inspect implementation and not consider it complete until architect judges it ready; launch only the independent reviewer pair, no specialized gates. Previously selected qa-regression-reviewer, filesystem-reviewer and security-reviewer will not rerun for this continuation; this is an explicit gate-review bypass, not passing gate evidence. Previous gate reports remain historical evidence against the earlier code. The external-launcher symlink finding remains pending operator disposition and is not included in the continuation unless explicitly authorized.
Operator approved a bounded whitelist expansion to `src/harpia/adapters/harness/codex.py` on 2026-12-18 to expose a specific expected table-location operational error. Architect rejected the traceback-frame/message inspection as fragile. No broader scope change; launcher finding remains separate.
Operator expanded this same-task continuation on 2026-12-18 to address `fs-corr001-launcher-rollback-follows-symlink`: a pre-existing symlinked external launcher or launcher parent preserved by `write_launcher` must not be rewritten/unlinked by integrated rollback when it was not mutated; add integrated isolated regression coverage. `src/harpia/install/registration.py` and focused tests are already whitelisted. Do not extend into concurrent substitution or uncoordinated-writer guarantees, which remain accepted residuals.

## Architect verification after same-task continuation
Architect inspected integrated installer and registration rollback code and tests, typed Codex error handling and preservation of unexpected errors. Task perimeter implementer evidence: 286 passed, focused mypy and ruff passed. Architect `uv run pytest`: exit 0, 1667 passed, 116 skipped, 2 FastMCP deprecation warnings, 434.64s (wall 7m15.656s). Skips remain authorized but are not evidence of passing behavior. `uv run ruff check .` and `git diff --check`: exit 0. `uv run mypy`: exit 1, 22 deferred errors in seven files, not passing evidence. Code/test files frozen pending review. Prior participant batches under this same task ID already exist for reviewer and reviewer-2 and are immutable to divergent submissions (review_findings.py:643-675). Same-task continuation cannot create a fresh complete batch for those participant IDs through participant mode; architect must obtain explicit operator decision rather than claim old reports review the new implementation.
Operator decision 2026-12-18: keep same task identity and relaunch both independent reviewers with fresh read-only assessments returned in the conversation, bypassing new MCP participant submissions because divergent batches under those participant IDs cannot be written. No report files will be overwritten and old batches must not be presented as reviews of the new code. Operator separately bypassed all optional gate reruns. Resolver repeated for exact instance: requested reviewer `mimo/mimo-v2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, installation sources, distinct semantics, both model_absent, no drift; attestation unknown. The same model IDs were explicitly authorized by operator in this session. No family-diversity claim.
Reviewer-2 same-task continuation report (conversation, no MCP submission per operator override): no findings identified; inspected per-harness/launcher symlink guards, recovery, typed Codex error, explicit request rejection and outcomes. Did not rerun suite or read peer reports; 116 skips and 22 mypy errors remain evidence gaps; accepted concurrent-race residuals unchanged. Requested model `openai/gpt-5.6-luna`, attestation unavailable.

## Same-task continuation review reports and advisory
Independent fresh reports returned in conversation under operator-authorized no-participant-submission override. Reviewer-2: no findings. Reviewer (requested `mimo/mimo-v2.6-pro`, attestation unavailable): `rev2-corr001-launcher-symlink-unlink-unobserved` Low, tests/test_harness_detection_install.py:809-852, missing direct assertion that preserved launcher symlink entry survives integrated rollback; target bytes/mtime alone would not detect unlink; proposed assert is_symlink for file and parent. No present runtime failure demonstrated. `rev2-corr001-warning-not-owned-completed-tail` Informational, src/harpia/install/registration.py:161-167, completed-but-not-owned warning may end in `completed`; production reachability not established, proposed fallback to normalized status. Both awaiting operator disposition; former participant report bundle is stale for this new code, not overwritten.
Advisory `harpia_review_findings` on both fresh conversation findings (no participant_id) returned `human_review_required` for each, `review_context_unavailable`, no alerts, no automatic correction or promotion. No triage flags. Gate reruns omitted by explicit operator authorization. Both review identities requested but unattested; no cross-family diversity claim. The 116 skipped tests and 22 mypy errors remain unresolved and require trail reconciliation before main merge.

## Operator disposition for promotion
On 2026-12-18 operator requested promotion after presentation of continuation review findings; approved with residual `rev2-corr001-launcher-symlink-unlink-unobserved` (Low test-evidence gap) and `rev2-corr001-warning-not-owned-completed-tail` (Informational wording observation), neither corrected. Full suite 1667 passed, 116 skipped and mypy exit 1 / 22 errors remain limitations, not passing evidence. Concurrent race residuals remain as previously recorded. Operator explicitly bypassed specialized gate reruns and new persisted reviewer batches for same-task continuation; the two fresh independent reports were delivered in conversation, summarized in this task, with no attested model metadata. Future trail reconciliation card `.harpia/tasks/future/install-init-redesign/008-trail-reconciliation.md` was authored under the earlier operator request and captures restoration; this does not authorize implementation. Card 005 in original worktree is not accessible from this session and its file remains to be updated. No merge to main before trail restoration.

## Final context handoff for promotion
`context-reviewer` updated `.harpia/context/current_state.md` and `.harpia/context/decisions.md`; architect independently inspected the complete context diff, and `git diff --check -- .harpia/context` exited 0. The handoff records the two accepted residual findings, operator bypasses, 116 skipped tests and 22 mypy errors without claiming they passed, and the requirement for trail reconciliation before main merge. No tests were rerun; promotion is pending receipt.
