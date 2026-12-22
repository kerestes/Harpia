---
signature_version: 2
task_id: HARPIA-HARNESS-RECONCILE-002
kind: standard
status: deprecated
date: '2026-12-21'
module: cli, engine, install, harness
objective: Reconcile supported harness MCP registrations interactively after installation
  without reinstalling Harpia.
scope_summary: Detect and verify compatible harnesses, request per-harness consent,
  preserve conflicts, update global registration state, and present outcomes using
  the CLI standard.
keywords:
- compatibility
- harness
- interactive
- reconcile
- registration
origin_task: null
replacement_task: HARPIA-HARNESS-RECONCILE-002-CORR-001
accepted_findings: []
result_summary: Operator directed corrective cycle for CLI-RECONCILE-001, QA-HARNESS-RECONCILE-001
  and REV-001; symlink blocking rejected as disproportionate for local installation,
  interpreter limitation unresolved; REV-002 informational.
verification_summary: 'Architect uv run pytest -q exit 0: 2110 passed, two FastMCP
  deprecation warnings. Reviews submitted; MCP gate reported no applicable finding
  without receipt; filesystem and security gates bypassed. Final context handoff diff
  checked. Findings not yet corrected.'
source_path: .harpia/tasks/future/pre-012-lifecycle-alignment/002-harness-registration-refresh.md
---

# Harness registration reconciliation

## Plan objectives

- OBJ-001: Reconcile available compatible harness registrations through explicit individual consent and safe conflict preservation.
- OBJ-002: Persist accurate global harness availability and confirmed registration with partial-failure recovery.
- OBJ-003: Present the interactive workflow using the shared CLI presentation standard and verified exit behavior.

## Scope and approved decisions

The operator approved and launched this canonical cycle on 2026-12-21. The future card is planning input, not a binding contract; the conversation's decisions below govern this task. Implement CLI-only `harpia harness reconcile`, scanning supported OpenCode, Codex and Claude Code via the existing PATH discovery and compatibility boundaries (including OpenCode >= 2.1.0); no custom paths or targeted harness arguments. Show current status and individually ask default-no before registering each compatible absent or unconfirmed harness. A no is not consent or an operational error. Existing exact expected managed registrations are observed and reported unchanged, not freshly registered; missing registrations can be offered again; preserve unsafe, conflicting or unverifiable entries, never replacing unknown configurations silently. Do not equate executable discovery or merely preserved configuration with confirmed registration. Use the canonical managed MCP launcher, verify it before external writes, and do not assume an external conflicting launcher is managed. Reuse adapter boundaries only with behavior that preserves these guarantees; verify each adapter's actual semantics, including OpenCode layers.

Record detected and compatible results even when registration is declined; registered contains only currently compatible entries confirmed as expected. Keep schema subset invariants, other settings and external config when a harness disappears. Registration confirmation means verified expected configuration, not a promise of live runtime health. Show per-harness and aggregate diagnostics and avoid leaking raw configuration. Make a single global persistence attempt at the end, also trying to persist completed progress on a catchable interruption; disclose partial external success or persistence failure, without cross-file atomicity claims. A retry must observe state first. No available terminal never grants consent; disclose any completed progress. Exit 0 for normal completion including refusal, 1 for operational failure, preserved conflict, zero compatible or partial result, 2 invalid usage, and 130 on user interruption. Do not conflate an explicit decline with a failure. Use the shared presentation foundation and palette; no JSON in this version. No changes to existing projects, unrelated commands, general CLI migration, provider/model config, live host harness registration during tests, MCP operation, custom path support, new harness, generalized locking or concurrency guarantees.

## Permitted files

- `src/harpia/adapters/cli/app.py`, `src/harpia/adapters/cli/commands/root.py`, new `src/harpia/adapters/cli/commands/harness.py`.
- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`, new `src/harpia/engine/use_cases/harness_reconcile.py`.
- `src/harpia/install/harness_detection.py`, `src/harpia/install/registration.py`, `src/harpia/config/global_config.py` only as needed for shared, safe behavior.
- `src/harpia/adapters/harness/base.py`, `src/harpia/adapters/harness/registration.py`, `src/harpia/adapters/harness/opencode.py`, `src/harpia/adapters/harness/codex.py`, `src/harpia/adapters/harness/claude_code.py` only as needed for safe observation and preservation, with installer regressions covered.
- New `tests/test_harness_reconcile.py`, `tests/test_cli_harness_reconcile.py`; existing `tests/test_harness_detection_install.py`, `tests/test_harness_adapters.py`, `tests/test_cli_layout.py` if needed.
- No edits to shared presentation foundation or other CLI commands being migrated by another developer. Context updates belong to final context handoff.

## Acceptance criteria

- [ ] Supported executables found on PATH are compatibility-checked, accurately shown, and compatible unregistered harnesses individually offered registration; OpenCode incompatibility and zero compatible are explicit.
- [ ] Default-no, refusal, noninteractive EOF and cancellation never authorize writes; already confirmed registrations remain unchanged; missing registrations can be retried.
- [ ] User approval cannot replace conflicting, unknown, unsafe or unverifiable external entries; no external harness configuration is deleted merely because an executable disappears.
- [ ] Only confirmed expected registrations are marked registered; detected/compatible/registered schema invariants and unrelated global settings are preserved, including after declines and failures.
- [ ] Expected managed launcher is checked before registration; per-harness failures, rollback failures, persistence conflicts and partial external success are disclosed with safe retry and no atomicity claim.
- [ ] Catchable interruption attempts to persist completed progress and exits 130; EOF without consent never starts dependent registration; exit behavior and command effects are documented in help.
- [ ] Output follows existing shared palette, remains meaningful without color, honors non-TTY and NO_COLOR behavior, and does not change unrelated CLI presentation.
- [ ] Isolated fake harness, runner, environment and filesystem tests cover successful, repeated, refused, incompatible, missing, conflict, failed, partial, persistence-failure, cancellation and safe retry paths for applicable adapters; no real user HOME or registrations are modified.

## Verification ownership

Implementer: TDD and focused `uv run pytest -q tests/test_harness_reconcile.py tests/test_cli_harness_reconcile.py tests/test_harness_detection_install.py tests/test_harness_adapters.py tests/test_cli_layout.py`; `uv run ruff check .`; `uv run mypy`; `git diff --check`. Report exact results and limitations. Do not run full repository suite.

Architect: inspect diff and focused evidence, call implementation triage, then run `uv run pytest -q` exactly once as the full-suite hard gate before reviews; record command, exit, warnings and duration. Any subsequent application/test change invalidates that evidence and requires a rerun. Reviews are independent and read-only; reviewers may use isolated supplemental tests without rerunning the repository suite unless explicitly authorized. Final context-reviewer follows operator disposition and precedes promotion.

## Roles and gates

Implementer: backend-developer (registered, configured, harness-available). Independent reviewers: reviewer and reviewer-2, with live model resolution immediately before launch. Final handoff: context-reviewer. Available registered optional gates: cli-reviewer, filesystem-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer, system-design-reviewer; gate selection pending. No operator bypass authorized.

## Risks

Adapters currently may overwrite existing reserved entries and per-harness rollback is not an interprocess transaction. Global expected-byte checks are not atomic compare-and-swap. Another developer is migrating other CLI commands: do not edit shared presentation or unrelated commands, and report any overlapping external changes. Live harness interoperability is not established by fake tests.

## Lifecycle events

- 2026-12-21: Operator approved the plan, selected simple exit codes and one final global persistence attempt with catchable-interruption recovery, and authorized the canonical development cycle. Header created by `sign_task`; coordination reported registered.
- 2026-12-21: `select_gates` returned selected; answers: cli-reviewer yes, filesystem-reviewer yes, mcp-protocol-reviewer yes, qa-regression-reviewer yes, security-reviewer yes, system-design-reviewer no. Suggested set: cli-reviewer, filesystem-reviewer, mcp-protocol-reviewer, qa-regression-reviewer, security-reviewer. Although the tool reported `operator_confirmation_required: false`, the active architect contract requires an operator choice when more than two gates are suggested. No implementation or review delegated pending that choice.
- 2026-12-21: Operator selected cli-reviewer, mcp-protocol-reviewer and qa-regression-reviewer from five suggested gates; filesystem-reviewer and security-reviewer are bypassed, not passed. Proceed with backend-developer implementation, then architect full-suite gate and selected reviews.

## Pre-review correction amendment — 2026-12-21

Evidence: backend-developer reported incomplete implementation: only adapter observation was added; CLI, workflow, consent, global persistence, recovery and end-to-end tests are absent. Architect inspection confirmed changed adapter files and an untracked test, no command delivered. Declared focused command exited 4 because `tests/test_cli_harness_reconcile.py` was absent; the implementer reported 70 passed on a reduced perimeter, and Ruff, mypy and diff-check exited 0. No full suite or review ran. `implementation_triage` returned assessed and `explicitly_unfinished` for OBJ-001, OBJ-002 and OBJ-003; advisory on the unverified report, not proof.

Complete only the original approved task and permitted files, including all acceptance criteria and missing CLI/engine/consent/persistence/recovery behavior. Read the complete task first. Verify existing adapter semantics and that observations protect against overwriting unknown entries; account for approved partial-result and interruption behavior. Add the missing CLI test file and full isolated task-perimeter tests. Run the exact task-declared focused command and static checks; do not run the complete suite. Architect must inspect the updated diff and rerun `uv run pytest -q` as the complete-suite gate after delivery before any review. Any earlier suite evidence is invalid for changed application/test code; no full-suite pass is claimed here. Continue with the same backend-developer role/session.

## Pre-review correction amendment — 2026-12-21 (interrupted observation)

The second implementer report claims completion and 100 focused passes; `implementation_triage` returned reported_coverage for OBJ-001/002 and partial_or_unclear for OBJ-003, advisory only. Architect inspection of `engine/use_cases/harness_reconcile.py` lines 146-167, 188-209 found a material acceptance inconsistency: `confirmed` accumulates during the same loop that calls `interaction.status`; KeyboardInterrupt/EOF or another presentation exception before a later previously registered compatible adapter is observed falls through to persistence with an incomplete `confirmed` list, incorrectly dropping that registration even though its status was never checked. This can occur before any consent prompt. Do not silently classify unobserved registrations as unregistered.

Implement a correction inside the original permitted perimeter: separate complete observation from interruption-prone presentation or otherwise ensure an interrupted/incomplete observation preserves previously recorded compatible registrations as unconfirmed rather than falsely removing them; maintain schema invariants and never newly assert unverified entries as confirmed. Resolve the tradeoff explicitly in reporting if state cannot safely be verified. Add focused regression covering a compatible already-registered later harness when interruption occurs during earlier status display, asserting correct global state, exit 130 and no unauthorized external write; cover EOF/ordinary presentation failure where applicable. Maintain approved once-at-end persistence and existing behavior. Run exact task-declared focused command and static checks. Earlier focused evidence does not establish changed code, and any earlier complete-suite evidence would be invalid; no complete suite has run. After delivery architect reinspects and runs `uv run pytest -q` before any review.
- 2026-12-21: Implementer reported correction focused perimeter 105 passed, Ruff/mypy/diff-check exit 0; Git diff-check excludes untracked files. Architect inspected the amended observation loop and targeted tests. `implementation_triage` of the correction-only report assessed OBJ-001 insufficient_mention and OBJ-002/003 partial_or_unclear; the report described only the correction, not the full implementation, so these labels are advisory and not an independent verification. Prior full-delivery triage returned reported_coverage for OBJ-001/002 and partial_or_unclear for OBJ-003. The preserved prior snapshot following interrupted observation can be stale and is explicitly reported unverified. Full architect suite `uv run pytest -q` started; result pending. No review launched.
- 2026-12-21: Architect-owned complete suite `uv run pytest -q` exited 0: 2110 passed, 2 FastMCP deprecation warnings (`Tool.inputSchema`, `Tool.outputSchema`), pytest duration 1299.17 seconds; shell elapsed 1297 seconds (timings differ), no skipped tests reported. Application/test files frozen; any change invalidates this suite. Developer focused test results remain as reported; no live harness interoperability or concurrency guarantee established.
- 2026-12-21: Live reviewer resolver returned shared semantics: reviewer and reviewer-2 both `mimo/mimo-v2.6-pro`, project source, native materialization matched. Model catalog lists it active. Harness launch tool requires explicit user request for any model argument, so the pair cannot yet be launched with the resolved explicit model; awaiting operator's explicit model request. No model is attested and no family diversity is claimed. Reviews and gates not launched.
- 2026-12-21: Operator explicitly directed reviewer `mimo/mimo-v2.6-pro` and reviewer-2 `openai/gpt-5.6-luna`, overriding the live resolver's shared `mimo/mimo-v2.6-pro` assignment for reviewer-2 for this review launch only. Both requested identifiers are active in the harness model catalog. Resolver source for both slots was project; requested reviewer-2 source is operator override, not resolver. Launch metadata does not attest model identity; no cross-family diversity claim is made. Selected gates remain cli-reviewer, mcp-protocol-reviewer and qa-regression-reviewer; filesystem-reviewer and security-reviewer bypassed per operator.
- 2026-12-21: Independent review sessions launched: reviewer `ses_d6550118dffeB1WyytG4kHrauh` requested mimo/mimo-v2.6-pro (unattested); reviewer-2 `ses_d655010a3ffeJPvxuF2oykqf8q` requested openai/gpt-5.6-luna (unattested; operator override above); cli-reviewer `ses_d65500f95ffeAGFPKbCpqRGeMU`, mcp-protocol-reviewer `ses_d65500f36ffeFfOtmtRp10OOR1`, qa-regression-reviewer `ses_d65500f34ffeqnF4MzALoNsp5W` at harness defaults. Initial submissions isolated; no report is inferred from launch. No cross-family attestation.
- MCP gate `mcp-protocol-reviewer` returned no applicable MCP protocol finding; no empty batch was submitted and no participant receipt exists. It reported no repository suite rerun and no supplemental protocol test; live harness interoperability remains unverified. Session ses_d65500f36ffeFfOtmtRp10OOR1 completed.
- CLI gate `cli-reviewer` returned one finding with participant receipt outcome created and System One raw status no_suspicion_detected; it reports prompts and failure diagnostics sent to stdout. Supplemental in-process CLI check reported; no repository suite rerun. Details await `resume_findings` after independent submissions.
- reviewer-2 session submitted one finding R2-HARNESS-001 concerning symlinked managed interpreter validation; reported participant receipt created and no_suspicion_detected, hash 1d2c19a24e2ebbea17cd08bfea3195d96a6d8755a62804548ac82c5e4ef969c8. No repository suite or live-interoperability/concurrency check rerun; details await resume. Requested model openai/gpt-5.6-luna remains unattested by launch metadata.
- qa-regression-reviewer reported one Medium finding on rollback classification, participant receipt outcome created and advisory status no_suspicion_detected. Supplemental isolated synthetic-adapter check reported; real-host occurrence not established. No repository suite rerun. Details await resume.
- reviewer submitted two findings with receipt outcome created, status human_review_required, hash 08809ba07214fe396e985454c836b2a69ff1de46cb09c862952e6d2607d3ffc2. All five independent sessions completed. `resume_findings` returned four participant reports (reviewer, reviewer-2, cli-reviewer, qa-regression-reviewer), five findings; MCP gate reported none and did not submit a batch. Participant metadata: CLI-RECONCILE-001, QA-HARNESS-RECONCILE-001, R2-HARNESS-001 consistent with no triage tags; REV-001 and REV-002 human_review_required with no triage tags. These are advisory, not severity or disposition decisions.
- Canonical advisory `harpia_review_findings`: first attempt with summary-only records returned human_review_required/finding_malformed for all five; recorded as unsuccessful analysis. Retry with `content` and references returned overall human_review_required; per-finding CLI-RECONCILE-001 human_review_required, QA-HARNESS-RECONCILE-001 human_review_required, R2-HARNESS-001 no_suspicion_detected, REV-001 human_review_required, REV-002 human_review_required; no alerts or diagnostics on retry. Advisory only; no automatic correction or promotion. The reviewer-2 blanket no-symlink remedy is questionable: this checkout .venv/bin/python is a symlink and installer uses standard venv.EnvBuilder; live managed installation behavior not established. Await operator disposition for all findings; no application/test changes authorized after review freeze.
- 2026-12-21: Operator authorized corrective cycle for CLI-RECONCILE-001, QA-HARNESS-RECONCILE-001 and REV-001 (test evidence). R2-HARNESS-001: operator rejects added symlink blocking as disproportionate for local user-controlled installation; limitation remains, not fixed, and blanket rejection would break legitimate venv symlinks. REV-002 remains an informational observation with no refactor requested. Operator requested replacement corrective cycle; final context handoff then deprecation through promote_task required before signing replacement HARPIA-HARNESS-RECONCILE-002-CORR-001. Current suite remains passed for frozen code; no review finding is represented as corrected.
- 2026-12-21: Final context-reviewer handoff session ses_d653c15b1ffeklETpeoK5MzG3N updated `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, `decisions.md`, `design.md`; architect reviewed the diff and requested correction of a stale presenter statement and time-sensitive task-state wording. Corrected context diff checked with `git diff --check -- .harpia/context`, exit 0. No repository suite rerun for context-only edits. Deprecation requested for replacement HARPIA-HARNESS-RECONCILE-002-CORR-001.
