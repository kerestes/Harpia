---
signature_version: 2
task_id: HARPIA-INIT-OPTIONAL-REVIEWER-MODELS
kind: standard
status: promoted
date: '2026-12-22'
module: cli
objective: Make init reviewer model selection optional and improve init CLI presentation;
  support repeatable models set options without breaking existing behavior.
scope_summary: CLI init model prompts and presentation, repeatable models set option,
  compatibility and focused tests.
keywords:
- cli
- init
- optional
- presentation
- reviewer models
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented optional init reviewer models, shared init presentation
  and repeatable --model CLI; operator accepted all seven reported findings as unresolved
  residuals and authorized promotion. CLI gate submitted no persisted batch; reviewer
  model identities unattested.
verification_summary: 'Architect complete suite .venv/bin/python -m pytest -q: 2134
  passed, 2 FastMCP deprecation warnings. Initial suite failure and operator-authorized
  test correction retained. Independent reviewer and QA submissions and final context
  handoff recorded.'
source_path: null
---

## Objective
Deliver optional reviewer-model configuration in interactive init and a repeatable CLI model option while refreshing init presentation to the existing shared CLI standard without changing review-model resolution contracts.

## Plan objectives
- OBJ-001: Collect zero, one, or two optional init reviewer models and clearly explain effective fallback and shared-single-model behavior.
- OBJ-002: Add repeatable ordered `models set --model` with backward-compatible positional arguments and safe rejection of mixed forms.
- OBJ-003: Apply the existing shared CLI presentation standard to init output without changing other init behavior.

## Scope and decisions
The operator approved the proposal and clarified: models only override reviewer launches, not developer or architect models. Local declarations win as a list; absent local models fall back to global preferences; absent both, no model is passed and the harness chooses its default. A single chosen model is shared by both reviewers; two are assigned in order. The init asks for both optional values even when no global suggestions exist; an empty input is a deliberate absence, not implicit acceptance of a global suggestion. If only either field is populated, retain the one model as the sole list entry, explain sharing. Suggested global models can be displayed but must not silently prevent the user from leaving both empty. Do not claim to verify the harness's actual model identity.

The `models set` repeatable `--model` option preserves order and accepts one or two values. Keep existing positional syntax and reject mixing syntax without writes. Preserve `--global`/`--local`, dry-run, validation, redaction, exit semantics, precedence, no automatic rematerialization, and existing security protections. Apply existing Rich shared helpers and TTY/color contracts where applicable across init's presentation, preserving prompts, permission semantics, errors, side effects, and ordering except as necessary for optional model collection. Do not create a speculative new prompt framework. Tests should verify public terminal behavior and outputs.

## Acceptance criteria
- Init allows both model prompts to be empty, first only, second only, or both populated, and correctly saves zero, one or two local declarations in order; no unintended global config model write occurs.
- Explain empty-local global fallback and absent-global harness default, and one-model sharing. Validate identifiers and cancellation safely; global suggestions remain suggestions.
- Existing local/global fallback and native materialization semantics remain unchanged and verified through public flows and resolver tests.
- Repeatable `--model` works for both scopes and dry-run, old positional syntax still works, mixing forms or invalid counts is rejected without config changes; show/help explains syntax and ordering.
- Init uses approved shared presentation features where applicable; non-TTY output avoids ANSI even with FORCE_COLOR, NO_COLOR is respected; preserve init operations and failure behavior.
- Focused tests cover flows, CLI parser, invalid/cancel input, regression, presentation and fallback. Changes remain within whitelist.

## Permitted files
- `src/harpia/adapters/cli/commands/project_lifecycle/interactions.py`
- `src/harpia/adapters/cli/commands/project_lifecycle/init.py`
- `src/harpia/adapters/cli/commands/models.py`
- `src/harpia/adapters/cli/shared/presentation.py` only if a narrowly necessary existing-standard helper is required
- `tests/test_init.py`, `tests/test_cli_models.py`, `tests/test_reviewer_model_resolution.py`, `tests/test_cli_layout.py`, `tests/test_cli_presentation.py` where present, and new `tests/test_init_optional_models.py` or `tests/test_cli_init_presentation.py` if useful.
- `README.md` only for concise usage documentation if warranted.
- `.harpia/tasks/current.md` append-only architect lifecycle evidence; `.harpia/context/**` final context reviewer only.

## Non-goals
No new model slots, role assignment policy, project schema, MCP change, resolver precedence change, dev setup UI refactor, model catalog validation, automatic rematerialization, installation, or unrelated work. No Git mutations.

## Risks
Breaking scripted CLI input or output, false no-model claims when global fallback applies, confusing shared-one-model semantics, invalid model leaks, or color pollution in piped output. Existing init System One setup can have its own global effects; do not broaden them.

## Verification ownership
Implementer uses TDD and runs focused perimeter: `.venv/bin/python -m pytest -q tests/test_init.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py` plus any new task-specific test files. Do not run full suite.
Architect inspects diff and evidence, calls implementation triage, then runs `.venv/bin/python -m pytest -q` exactly once as pre-review complete-suite hard gate (rerun required after any subsequent application/test change). Record command, exit code, warnings, duration and limitations. Reviewers/gates do not rerun suite unless explicitly authorized; task-specific custom tests may run in isolated `/tmp/opencode/HARPIA-INIT-OPTIONAL-REVIEWER-MODELS/`. Freeze application/test files after passing suite.

## Participants
Implementer: backend-developer. Independent reviewers: reviewer and reviewer-2. Optional gates: selected by Harpia MCP from registered and available harness roles. Final context handoff: context-reviewer. No bypass authorized.

## Gate selection
Harpia MCP `select_gates` returned `selected`: cli-reviewer=yes, qa-regression-reviewer=yes, filesystem-reviewer=no, security-reviewer=no, system-design-reviewer=no, mcp-protocol-reviewer=no. Selected cli-reviewer and qa-regression-reviewer; two definite suggestions require no additional confirmation. The operator authorized the canonical cycle.

## Pre-review correction amendment — 2026-12-22
Architect inspection of `TerminalInitInteraction.choose_agents` found `del configured_models`: the approved plan says existing global models are presented as suggestions, and the delivered flow omits the promised clear summary of the choices. Correct within the original objective: display existing global suggestions as informational only without implicitly selecting them; after collecting both optional inputs, present a clear summary of the local choice and its effective fallback/shared behavior, without modifying global preferences or exposing anything beyond the existing model-display behavior. Empty inputs remain deliberate absences, and single selection remains shared. Preserve validation, ordering, cancellation, UI standards and whitelist. Add focused behavioral tests for no/one/two suggestions, summary and unchanged global config; use the permitted test files. Run the exact task focused command plus any new task-specific test files. Architect must run the full suite afterward; earlier suite evidence, if any, is invalid for changed application/test code. Read the complete task and implement only this amendment. Continue with the same backend-developer implementer.

## Implementation and pre-review triage
Implementer reported initial focused test run: 156 passed in 91.35s, including `tests/test_cli_presentation.py`; later amendment changed code and invalidated that run for the final tree. Second-round focused command `.venv/bin/python -m pytest -q tests/test_init.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_init_optional_models.py` reported 141 passed in 102.77s, no warnings, and `git diff --check` passed. These are implementer-reported, not architect-run.

Harpia MCP implementation triage returned `assessed` (advisory only) for the initial report: all three objectives `reported_coverage`. For the amendment-only report: OBJ-001 `reported_coverage`, OBJ-002 `insufficient_mention`, OBJ-003 `partial_or_unclear`; this second report described only amendment work. Architect inspected the actual diff: repeatable option and compatibility logic remain in `models.py`; presentation changes appear in init interaction. This inspection and advisory triage do not constitute proof of full acceptance; independent review remains required. Actual harness model and real-TTY styling remain unattested.

## Architect complete-suite hard gate — 2026-12-22
Command: `.venv/bin/python -m pytest -q` (wrapped in `/usr/bin/time -p`); exit code 1. Result: 1 failed, 2133 passed, 2 warnings; pytest reported 1253.81s, time reported real 1233.27s, user 1143.31s, sys 37.28s. Warnings: FastMCP deprecations `Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`. Failure: `tests/test_cli.py::test_init_cli_success_output_reflects_unavailable_coordination`, whose old scripted init input supplies `n` for the old model-confirmation prompt and no second new model answer; the new first prompt consumes `n` as a model and the second encounters EOF. The old test file is outside the task's permitted implementation/test whitelist. Consequently the suite failed and review launch is blocked; no evidence is treated as passing for the full suite. This failure falls outside the permitted correction perimeter because the regression test itself needs assessment/update; operator disposition is required before proceeding. No reviews launched.

## Operator override and pre-review correction amendment — 2026-12-22
Operator explicitly directed appending a correction and resuming the same developer session after the complete-suite failure, authorizing the narrow perimeter expansion to `tests/test_cli.py` for this correction. This overrides the normal requirement to leave the pre-review append loop and use a separate corrective cycle for a file outside the original whitelist; the separate deprecation/new-signing stages are skipped, not treated as completed. Preserve all prior evidence and the signed header.

Evidence: architect full suite failed `tests/test_cli.py::test_init_cli_success_output_reflects_unavailable_coordination` because the test's scripted input reflects the previous model-selection interaction and now exhausts input at the second optional reviewer model prompt. Correct only this regression within the existing task objective: adjust the test to use intentional inputs for the approved new init flow, retaining its original assertions about unavailable coordination and adding relevant checks if needed. Investigate actual behavior before changing any assertion; do not mask real regressions. Permitted correction file: `tests/test_cli.py` only. If production behavior must change or additional files are necessary, stop and report rather than expanding scope.

Focused verification by the same `backend-developer`: `.venv/bin/python -m pytest -q tests/test_cli.py` and `.venv/bin/python -m pytest -q tests/test_init.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_init_optional_models.py`. Do not run full suite. After the developer report, architect must inspect the diff and rerun `.venv/bin/python -m pytest -q` as the complete-suite hard gate. Earlier failed full-suite evidence remains recorded and is invalid for any changed code. No reviews or gates have launched. Implement only this amendment; read the complete task first.

## Correction report and triage
Implementer reported reproducing the failing test before the change and updating only `tests/test_cli.py`; the original coordination assertions remain and the saved local model is now asserted. Focused results reported: `.venv/bin/python -m pytest -q tests/test_cli.py` exit 0, 33 passed in 8.47s; `.venv/bin/python -m pytest -q tests/test_init.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_init_optional_models.py` exit 0, 141 passed in 110.53s; no warnings; scoped `git diff --check` exit 0. Architect inspected the diff and status; full `git diff --check` exit 0.

Harpia MCP implementation triage of the amendment-only report returned assessed, OBJ-001 and OBJ-002 `partial_or_unclear`, OBJ-003 `insufficient_mention`. This advisory compares the narrow correction report with all original objectives, and is not proof of completion; original implementation evidence and full-suite/review remain necessary.

## Architect complete-suite rerun — 2026-12-22
After the operator-authorized test correction, architect ran `.venv/bin/python -m pytest -q` under `/usr/bin/time -p`: exit 0, 2134 passed, 2 warnings. Pytest reported 1382.09s; time reported real 1354.32s, user 1259.61s, sys 36.96s. Warnings are FastMCP `Tool.inputSchema` and `Tool.outputSchema` deprecations at `tests/test_stack_integration_phase4.py:57,77`. This rerun supersedes neither the historical failed result nor its recorded override. Application/test files are frozen; any later application/test change invalidates this suite result and requires a new architect-owned full-suite run before promotion. Reviewers/gates must not rerun repository suites without explicit authorization; isolated task-specific custom tests are supplemental only.

## Reviewer launch resolution and operator override
Live `resolve_reviewer_models` returned project source for both slots, shared semantics: `reviewer` and `reviewer-2` each `mimo/mimo-v2.6-pro`, materialized `matched`, no drift. Operator explicitly directed one MiMo and one `openai/gpt-5.6-luna`, overriding the live resolver's shared assignment for this review launch only; project configuration is unchanged. Available model catalog lists both `mimo/mimo-v2.6-pro` and `openai/gpt-5.6-luna` as active chat models. Requested assignments: reviewer `mimo/mimo-v2.6-pro`; reviewer-2 `openai/gpt-5.6-luna`. Launch metadata does not attest model identity; assignments are requested, not proof of actual model use or cross-family independence. Selected gates use harness defaults.

## CLI gate submission limitation
`cli-reviewer` reported no confirmed findings, but did not submit a participant batch or produce an MCP receipt. On follow-up, it reported its role instructions prohibit an empty batch because validation rejects it; it did not attempt the call. This is a missing persisted participant submission, not a passed gate or an MCP failure. Supplemental isolated CLI check was blocked by `external_directory` permission; no behavioral evidence resulted. Real-TTY styling and live harness model identity remain unverified.

## Independent review and canonical advisory — 2026-12-22
`resume_findings` returned persisted participants `reviewer`, `reviewer-2`, `qa-regression-reviewer`; `cli-reviewer` supplied no persisted batch as recorded above. Reviewer requested models were unattested; no cross-family identity claim. Reviewers/gates did not rerun suite. Reviewer reported 16 isolated supplemental probes passed after correcting three initial probe fixture-framing failures; these are supplemental, not suite evidence.

Canonical `harpia_review_findings` advisory mode returned `human_review_required` overall, original findings preserved, no automatic correction or promotion. Per finding: QA-OPTIONAL-001 `no_suspicion_detected`, alerts none, diagnostics none; QA-OPTIONAL-002 `no_suspicion_detected`, alerts none, diagnostics none; REV1-01-SUMMARY-ASSERT-TAUTOLOGY `no_suspicion_detected`, alerts none, diagnostics none; REV1-02-MODELS-SET-CONTRACT-UNPINNED `no_suspicion_detected`, alerts none, diagnostics none; R2-INIT-PRESENTATION-001 `no_suspicion_detected`, alerts none, diagnostics none; REV1-03-PRIVATE-HELPER-IMPORT `human_review_required`, alert `SOLUTION_SCOPE_EXPANSION`, diagnostics none; REV1-04-POLICY-HEADER-EMPTY-VALUE-ROW `human_review_required`, alerts none, diagnostics none. Advisory statuses are not severity or disposition decisions. Participant-level front matter for QA-OPTIONAL-002 was `human_review_required`; all other participant-level statuses were `no_suspicion_detected`, no triage tags. The separately invoked canonical advisory may differ from participant analysis.

Operator disposition pending. No corrections, approval, final context handoff, or promotion performed after review.

## Operator disposition and final context handoff
Operator explicitly requested promotion after presentation of all seven findings, with those unresolved findings retained as residuals, not corrected. The selected CLI gate's missing persisted submission, two FastMCP deprecation warnings, and unattested reviewer model identities remain limitations. The operator-approved narrow pre-review whitelist/process override remains recorded; no independent review is represented as passing merely from an absent receipt.

Final context-reviewer updated `.harpia/context/current_state.md`, `modules.md`, and `decisions.md`; no application/test edits or suite rerun reported. Architect reviewed the context diff against implementation, review evidence, and operator disposition, removed its transient note that disposition was still pending after recording the decision, and validated `git diff --check -- .harpia/context/current_state.md .harpia/context/modules.md .harpia/context/decisions.md` exit 0. No claim of promotion until the MCP receipt.
