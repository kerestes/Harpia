---
signature_version: 2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-23'
module: cli
objective: Prevent banner encoding failures from interrupting installation or update
  and strengthen requested activity regression evidence.
scope_summary: Prioritize terminal encoding fallback; correct remote activity and
  interruption tests and stabilize timing without changing lifecycle behavior.
keywords:
- banner
- cli
- encoding
- installation
- regression
- update
origin_task: .harpia/tasks/past/2026-12-22-HARPIA-CLI-BANNER-INSTALL-UPDATE-001.md
replacement_task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
accepted_findings:
- cli-banner-001
- qa-banner-001
- qa-banner-002
- qa-banner-003
- r2-banner-remote-activity-evidence-001
- remote-invocation-evidence-gap
result_summary: Deprecated on operator direction for second corrective cycle prioritizing
  High diagnostic encoding risk and accepted Medium/Low remote evidence gaps.
verification_summary: 'Architect suite exit 0: 2090 passed, 2 FastMCP warnings. CORR-001
  reviews identified High diagnostic encoding risk and Medium/Low evidence gaps; final
  context handoff reviewed.'
source_path: null
---

# Corrective cycle: terminal encoding and verification

## Plan objectives

- OBJ-001: Prevent approved banner rendering from aborting install apply or update when the TTY cannot encode its Unicode artwork; this is the operator's highest priority.
- OBJ-002: Strengthen isolated regression evidence for remote-invoked activity and interruption of installer/updater activity, and remove timing-sensitive activity-test synchronization.

## Operator disposition and accepted findings

Correct CLI-BANNER-001 first. Correct testing findings QA-BANNER-001, QA-BANNER-002, QA-BANNER-003 and overlapping remote-invocation-evidence-gap and R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001. Original task archive and reports retain full evidence and original severity. The header normalizes finding IDs to lowercase; identifiers here retain original spelling. Prompt future-risk `activity-prompt-boundary-unenforced` and informational `tty-parse-error-startup-log-dropped` are out of scope and remain unresolved, not corrected. Do not broaden to unrelated presentation work.

## Included and excluded

- Make both large and narrow banner safe for strict non-Unicode TTY output, with a readable ASCII-compatible fallback or safe omission as necessary, without adding dependencies or allowing presentation encoding errors to abort install/update. Preserve approved artwork on capable terminals; avoid partial or corrupt output where practical. Respect existing TTY-only and noninteractive invariants.
- Add behavioral regressions through installer and updater entrypoints using strict ASCII TTY streams and verify lifecycle proceeds rather than simply testing a helper.
- Strengthen remote integration: controlled TTY-backed authorization and isolated simulated dependencies, observe actual install stage activity and termination without network or host installation, preserving separate EOF behavior; assert meaningful success/failure outcome and diagnostics instead of any nonzero outcome. Avoid unbounded or flaky PTY handling.
- Test interruption after real activity starts for installer and updater entrypoints using isolated synthetic state; assert shutdown, exit/error behavior and relevant recovery evidence without real host writes.
- Replace narrow timing margin with deterministic or bounded signal-based test synchronization and verify shutdown.
- Preserve stdlib-only bootstrap, non-TTY output, prompts, lifecycle/security/rollback, existing options, exit codes, JSON and --version. No edits to remote bootstrap itself, prompt architecture, startup logging, unrelated commands, MCP or general presentation.

## Permitted files

- `src/harpia/install/terminal_progress.py`, `src/harpia/install/installer.py`, `src/harpia/install/updater.py`, `src/harpia/install/staging.py` only as strictly needed for the accepted correction.
- `tests/test_install_terminal_progress.py`, `tests/test_install_script.py`, `tests/test_remote_installation.py`, `tests/test_install_update.py`, `tests/test_install_update_stable.py`, `tests/test_install_simplified.py`, `tests/test_install_lifecycle_stage1_stage2.py`.
- Final context-reviewer may edit `.harpia/context/**`; architect appends lifecycle evidence to task.

## Acceptance criteria

- Approved Unicode banner renders as before on capable TTY streams; strict ASCII or incompatible TTY streams do not raise an encoding exception or prevent install apply or update, with a readable ASCII fallback or safe omission. Test both entrypoints and compact/large behavior.
- Non-TTY emits no banner or activity regardless of FORCE_COLOR and keeps preexisting behavior; dry-run, JSON, --version, existing argument/exit, prompt, effect and security/recovery semantics remain unchanged.
- Simulated remote apply integration uses controlled terminal and authorization, actually reaches an installation activity stage, checks its termination and a meaningful lifecycle result without live network or host installation; separate EOF coverage retained.
- Installer and updater interruption after activity begins are exercised through their entrypoints using isolated state; activity stops and existing observable interruption and recovery behavior remains intact.
- Periodic activity tests use bounded synchronization rather than a 200ms scheduler margin and check no post-shutdown output.
- Focused tests and architect-owned complete suite pass; static results and limitations recorded.

## Verification ownership

Implementer focused perimeter: `uv run pytest -q tests/test_install_terminal_progress.py tests/test_install_script.py tests/test_remote_installation.py tests/test_install_update.py tests/test_install_update_stable.py tests/test_install_simplified.py tests/test_install_lifecycle_stage1_stage2.py`; static checks `uv run ruff check .` and `uv run mypy`. Implementer does not run complete suite. Architect owns complete suite `uv run pytest -q` after implementation and before review, records exit, duration, warnings and limitations; previous suite evidence is invalid for changed application/tests. Reviewers/gates do not rerun repository suites by default; supplemental isolated checks allowed. Freeze application/tests after passing suite.

## Roles and risks

Implementer backend-developer, selected optional gates via Harpia MCP, independent reviewer and reviewer-2, final context-reviewer. Risks: encoding errors while rendering fallback, hidden changes to installation lifecycle, terminal signal handling, PTY hangs, and accidental actual installation; use bounded isolated fixtures. Do not claim live-install validation.

## Gate selection — 2026-12-23

`select_gates` selected `cli-reviewer` and `qa-regression-reviewer` (yes); system-design-reviewer, security-reviewer, mcp-protocol-reviewer and filesystem-reviewer no; no unclear answers. Two suggested gates; canonical rule permits launch without further confirmation.

## Corrective implementation and triage — 2026-12-23

Implementer reports four strict-ASCII installer/updater entrypoint cases initially failed with UnicodeEncodeError then passed after ASCII fallback. Focused command as declared: exit 0, 149 passed; `uv run ruff check .` exit 0; `uv run mypy` exit 0 (139 source files); `git diff --check` exit 0. Intermediate perimeter run had incorrect test cleanup assertion, revised before the passing run. Architect inspected fallback, strict-ASCII entrypoint tests, remote PTY test, lifecycle interruption tests and current diff. Remote fixture reaches installer staging under controlled fake network and synthetic venv failure; no live host installation. Interruption test finds previous managed root preserved but staging directory left when interrupted during venv creation: `staging.py` catches `Exception`, not `KeyboardInterrupt`; this code was not changed by corrective implementation, so limitation is recorded rather than described as new regression or corrected. The update interruption test exercises restoration following promotion. No live installation claimed.

`implementation_triage`: assessed; OBJ-001 reported_coverage, OBJ-002 reported_coverage; diagnostic null, model jev-1.14.0. Advisory compares unverified report only and is not proof; architect inspection and test evidence above are separate.

## Architect complete-suite hard gate — 2026-12-23

`uv run pytest -q` exit 0: 2090 passed, 2 FastMCP deprecation warnings (deprecated Tool.inputSchema and Tool.outputSchema in tests/test_stack_integration_phase4.py); pytest duration 2139.19 s, wall 2151.05 s. No skips reported. This is the architect-owned complete suite for corrected code; application and tests frozen. Remote live host/network not exercised. Installer interrupted during venv creation may leave staging directory, as previously documented.

Operator confirmed 2026-12-23 use of previously requested models for corrective reviews: `reviewer` requested `mimo/mimo-v2.6-pro`, `reviewer-2` requested `openai/gpt-5.6-luna`, as an override of the same-session live project resolution (shared MiMo for both). Prior catalog lookup found both active. This override applies to this corrective review launch, changes no project configuration, and does not attest models or prove cross-family diversity.

Review launch: reviewer session ses_d5fd3f727ffeLRgofAJuIzWeVu requested mimo/mimo-v2.6-pro; reviewer-2 session ses_d5fd3f70affe3QAP3GjH9nwDtY requested openai/gpt-5.6-luna. Harness returned session IDs without model attestation; identities unattested, no cross-family diversity claim. Optional gates cli-reviewer session ses_d5fd3f6ccffeoi87LPrayFDZ1s and qa-regression-reviewer session ses_d5fd3f6c8ffeuzq7AbjMrvl3Bd launched using defaults. Initial submissions isolated.

Review submission limitation: cli-reviewer reported no applicable findings and declined to submit an empty batch, citing its gate instructions; no MCP submission was attempted and no receipt exists. Architect requested a submission retry but participant declined. Review report text exists only in session handoff, not in the participant bundle. No finding or receipt is fabricated.
QA submission limitation: qa-regression-reviewer reported no applicable findings and declined to submit an empty batch, citing its gate instructions; no MCP submission was attempted and no receipt exists. Architect requested a submission retry but participant declined. Review report text exists only in session handoff, not in the participant bundle. No finding or receipt is fabricated.

## Corrective review consolidation — 2026-12-23

`resume_findings` returned only reviewer and reviewer-2, both with created participant receipts. CLI and QA gate sessions each reported no applicable findings but declined to submit an empty batch even after architect follow-up, citing gate instructions; no MCP call attempted and no receipt exists for either. This is a submission/record limitation, not a tool failure and not a fabricated finding.

Severity order: High `r2-corr-banner-installer-diagnostic-encoding-001`: installer detection diagnostics derived from incompatible OpenCode version output may contain Unicode and are printed to strict ASCII stdout without encoding guard, potentially aborting installation even with another compatible harness; relevant code `installer.py:1001-1003`, `harness_detection.py:39-46`, `terminal_progress.py:41`. The unguarded installer diagnostic predates this corrective change; do not present it as a new banner regression. Low `corr-encoding-guard-partial` overlaps this risk and includes future non-ASCII activity labels; actual labels currently ASCII. Medium `corr-remote-eof-coverage-removed`: earlier real-installer remote EOF/banner scenario was replaced, while stub EOF tests remain; distinction from absence of all EOF tests is material. Low `corr-remote-activity-termination-unasserted`: remote test checks failure and process exit but does not assert no frame after failure diagnostic.

Participant System One: high diagnostic `consistent`, medium EOF `human_review_required` diagnostic finding_budget_exceeded, low encoding `human_review_required` diagnostic finding_budget_exceeded, low remote termination `consistent`; no triage tags. Canonical advisory subsequent call aggregate `no_suspicion_detected`, all four findings `no_suspicion_detected`, no alerts or diagnostics. These statuses are advisory only, neither proof nor disposition. Await operator decision; no code correction or promotion performed.

## Operator disposition — 2026-12-23

Operator approves a new corrective cycle focused on High finding `r2-corr-banner-installer-diagnostic-encoding-001`, including Medium `corr-remote-eof-coverage-removed` and Low `corr-remote-activity-termination-unasserted`. The separate Low `corr-encoding-guard-partial` overlaps the diagnostic issue; route all installer-facing presentation writes safely and add non-ASCII activity/diagnostic evidence where practical. Out-of-scope prompt-boundary and startup-log observations remain unresolved. Current task will be deprecated for replacement `HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002` after final context handoff; prior suite evidence is invalid for corrected code.

## Final context handoff — CORR-001, 2026-12-23

Context-reviewer updated only `.harpia/context/design.md`, `current_state.md`, and `decisions.md` to state banner fallback, strict-ASCII coverage, remaining High diagnostic risk, remote/interruption test gaps and second corrective cycle. Architect inspected diffs; `git diff --check -- .harpia/context/` exit 0. No suite rerun; no correction or promotion claimed. Handoff complete.
