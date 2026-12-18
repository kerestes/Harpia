---
signature_version: 2
task_id: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
kind: standard
status: promoted
date: '2026-12-18'
module: engine/review-findings
objective: Repair finding-review dispositions so confident alerts remain visible,
  genuine uncertainty remains human review, and oversized context is rejected safely.
scope_summary: Curate bounded task context; keep one compact five-dimension decision;
  apply the approved alert/human/no-suspicion policy; separate budget diagnostics;
  make alert status win aggregate reporting; add deterministic regression tests and
  repository-local synthetic validation.
keywords:
- alerts
- context-budget
- disposition
- finding-review
- human-review
- no-suspicion
- regression
- system-one
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Finding-review gate repaired with bounded compact context, single
  five-dimension analysis, approved alert/human/no-suspicion disposition policy, distinct
  budget diagnostics, alert-first aggregation, and deterministic regression coverage.
  Operator approved promotion with accepted residual findings; REVIEW-020-001 was
  reclassified from High to Low and remains unfixed.
verification_summary: 'Focused tests: 60 passed. Historical architect full suite before
  the authorized one-line test formatting correction: 1763 passed with 2 existing
  FastMCP deprecation warnings; no post-correction full-suite rerun by explicit operator
  override. Post-correction Ruff passed; mypy passed. Four independent review receipts
  were created and resumed. Final context-reviewer updated only .harpia/context/**
  and git diff --check passed. Advisory System One was write-free but unavailable
  for the consolidated payload due finding_malformed diagnostics.'
source_path: .harpia/tasks/future/020-finding-review-gate-diagnosis.md
---

# Task: Finding-review gate diagnosis and disposition-policy repair

## Lifecycle events

events:
  - type: operator-authorization
    date: 2026-12-18
    detail: Operator authorized launch of the canonical development cycle after final open-question analysis.
  - type: diagnosis-evidence
    date: 2026-12-18
    detail: Repository-local experiments in /tmp/opencode/harpia020 compared bounded context curation and disposition policies using Jev and a manually invoked remote Ollaya winnow:e4b run; no production or test files were changed by the experiments.

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator authorized the canonical development cycle on 2026-12-18 after confirming no blocking questions remained.
- Origin task: .harpia/tasks/future/020-finding-review-gate-diagnosis.md
- Replacement task: none

## Objective

Repair the finding-review gate so confident alerts remain visible, genuine uncertainty remains `human_review_required`, `no_suspicion_detected` is reachable only with sufficiently consistent evidence, and oversized task/finding state is rejected safely without sending large payloads to local or remote deciders.

## Context and approved decisions

- The source diagnosis found 109 of 149 historical findings classified as `human_review_required`, 90 `review_context_unavailable` diagnostics, 18 `finding_too_long` diagnostics, and alert suppression when other dimensions were ambiguous.
- Measurements of the latest ten signed version-2 tasks found compact task summaries between 1,089 and 1,886 JSON characters, while every complete body exceeded 9,000 characters. The decision state must use bounded summaries rather than the complete task body.
- Approved context representation: objective, scope summary, acceptance criteria, and bounded included/excluded scope aggregates when available. Do not retry with the complete expanded task body.
- Approved policy: retain all five dimensions and use one compact decision call. `alert_detected` requires at least two confident alert dimensions at dominant probability >= 0.65 and margin >= 0.15, or one unusually strong alert dimension at dominant probability >= 0.85 and margin >= 0.30. `no_suspicion_detected` requires at least four of five benign dimensions at dominant probability >= 0.55 and margin >= 0.10, with no confident non-alert adverse dimension. All other outcomes are `human_review_required`.
- Approved diagnostic behavior: budget overflow is distinct from context unavailability and does not call the decider. Oversized context/finding state receives a safe human-review result with a budget diagnostic; it is not retried with a reduced payload or a larger budget.
- Approved aggregate behavior: when aggregating a batch, `alert_detected` wins if any finding has that status; otherwise `human_review_required` wins; otherwise the batch is `no_suspicion_detected`. Individual statuses remain preserved.
- Automatic correction and automatic promotion remain false. Severity, acceptance, and operator disposition remain outside System One.
- Provider-backed validation is not part of automated tests. Automated tests use deterministic fakes only. A repository-local synthetic validation suite may be run manually by the architect as supplemental evidence; it must not require every developer to configure Jev or an endpoint.
- Relevant evidence: `.harpia/tasks/future/020-finding-review-gate-diagnosis.md`, `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Bound and shape review task context from approved summary fields and available included/excluded scope information.
- Remove the forcing complete-body expanded retry and distinguish budget overflow from unavailable context.
- Implement the approved per-finding disposition policy while preserving the five dimensions and existing option vocabulary unless a supplied-state redefinition is strictly required.
- Preserve alerts alongside human-review diagnostics and update batch aggregation consistently in engine and persisted-report parsing.
- Ensure oversized findings never reach the decider and produce a safe budget diagnostic.
- Add focused deterministic regression tests for compact ambiguity, context budget overflow, alert-plus-low-dimension results, oversized findings, aggregate precedence, report parsing, and backward compatibility.
- Add or update repository-local synthetic fixtures/tests that exercise the three observable statuses without a live provider.

### Excluded

- Live-provider calls in automated tests or any requirement for developer Jev/Ollaya configuration.
- Changing participant validation, submission contracts, report identity, severity, persistence paths, or historical reports under `.harpia/tasks/past/**`.
- Changing `select_gates` behavior.
- Automatic correction, promotion, severity changes, or operator disposition decisions.
- Sending complete task bodies or oversized findings to a decider; increasing the state budgets; staged reduced-payload retries.
- Broad redesign of question text or option vocabularies beyond the minimum needed to align questions with supplied bounded state.

## Permitted files

- `src/harpia/engine/use_cases/review_findings.py`
- `src/harpia/tasks/review_sources.py`
- `src/harpia/tasks/review_report.py`
- `tests/test_review_findings.py`
- `tests/test_mcp_review_findings.py`
- Additional focused `tests/test_*.py` files only when directly required for this gate and recorded before creation.

## Acceptance criteria

- [ ] The review state uses bounded task summaries and does not send the complete current task body to the decider.
- [ ] An ambiguous compact decision is not forced to `human_review_required` solely by a failed complete-context expansion; the result preserves the compact evidence and records a distinct non-provider budget diagnostic when applicable.
- [ ] A finding with at least two confident alert dimensions, or one alert dimension meeting the approved strong threshold, is `alert_detected` even when other dimensions are ambiguous or require human review.
- [ ] `no_suspicion_detected` is produced only when the approved four-of-five benign policy passes and no confident adverse non-alert dimension blocks it.
- [ ] Findings or task context exceeding their budgets never call the decider and return `human_review_required` with a distinct budget diagnostic.
- [ ] Context unavailability remains distinguishable from context budget overflow in advisory results and persisted report metadata.
- [ ] Batch aggregation reports `alert_detected` when any individual finding is alert-detected, otherwise human review when present, otherwise no suspicion; participant and advisory outputs remain consistent.
- [ ] Existing persisted reports remain parseable, and newly allowed informational diagnostics have explicit coherence validation.
- [ ] Focused deterministic tests cover every root cause and the approved policy boundaries, including exact threshold boundaries and malformed/insufficient responses.
- [ ] A repository-local synthetic test suite demonstrates reachable and correctly separated `no_suspicion_detected`, `alert_detected`, and `human_review_required` outcomes without a live provider.
- [ ] The architect-owned complete suite, lint, and type checks pass before review launch.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_review_findings.py tests/test_mcp_review_findings.py -q` — focused finding-review, MCP serialization, aggregate, budget, diagnostic, and backward-compatibility behavior.
- `uv run pytest tests/test_review_findings_synthetic.py -q` — repository-local deterministic synthetic status-separation fixtures, if the implementer adds this focused file.

### Architect full-suite gate

- `uv run pytest -q` — complete repository suite, run exactly once by the architect after implementer perimeter evidence passes and before review launch.

### Other checks

- `uv run ruff check .` — architect-owned static lint check after the full suite.
- `uv run mypy` — architect-owned type check after the full suite.
- Optional manual provider-backed synthetic validation may be run only by the architect in `/tmp/opencode/HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020/`; it is supplemental, not an automated acceptance gate, and must use the bounded repository implementation without changing repository files.

### Post-suite boundary

- After a passing architect full suite, application and test files are frozen. Reviewers and gates do not rerun repository suites unless explicitly authorized and recorded.
- Reviewers and gates may run supplemental custom tests only in isolated `/tmp/opencode/HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020/` workspaces.
- Any later application or test change invalidates the full-suite evidence and requires a new architect-owned full-suite run before promotion.

## Optional gate selection

- Available registered gate IDs will be recorded from the live selector result before delegation.
- Gate answers, selected gates, and any required operator confirmation will be recorded here.
- The independent reviewer pair and final context-reviewer remain required outside optional selection.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: not yet run for the active implementation task
- Finding-analysis limitations: prior diagnosis and experiments were read-only and advisory; no implementation claim is made from them.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (configured project role, implementation permission profile; backend engine/task/review-report scope).
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must remain isolated.
- Optional gates available to the selector: to be populated from live registered/materialized availability.
- Ollaya gate answers: pending selector result.
- Suggested gates: pending selector result.
- Operator confirmation for unclear results: pending selector result.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. The implementation and focused tests share the same review-policy ownership and must remain in one task/perimeter.

## Risks and open decisions

No blocking operator decisions remain. The selected thresholds and aggregate precedence are operator-approved through the launch authorization. Remaining implementation choices must stay within the permitted files and acceptance criteria; if implementation reveals a contract conflict, stop and report it rather than inventing a replacement contract.

## Completion evidence

The architect will record exact commands, exit codes, warnings, durations when available, implementation evidence, review receipts, advisory finding-analysis results, and any skipped or supplemental validation here.

## Deviation report and operator disposition

Pending implementation and independent review.

## Gate selection record

- Selector: `select_gates` called for the exact instance on 2026-12-18.
- Available registered/materialized gates passed: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`, `security-reviewer`.
- Answers: `http-api-reviewer=no`; `mcp-protocol-reviewer=no`; `dba-reviewer=no`; `screen-design-reviewer=no`; `system-design-reviewer=no`; `qa-regression-reviewer=yes`; `auth-and-secrets-reviewer=no`; `cli-reviewer=no`; `performance-reviewer=no`; `concurrency-reviewer=no`; `observability-reviewer=no`; `filesystem-reviewer=no`; `security-reviewer=yes`.
- Suggested gates: `qa-regression-reviewer`, `security-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required; automatic launch permitted by definite selector result.
- Selector receipt identity: family `fam_ea8842589dfb460ab8c4eb1bddba6c3f`, instance `inst_fcdde3ecbb114856b2296cc61e4cd3e6`, root `/home/kerestes/Documentos/Emporio_Mkt/git/Harpia`.

## Implementation evidence (implementer handoff)

- `backend-developer` changed only the permitted finding-review engine/source/report modules and `tests/test_review_findings.py`.
- Implementer focused command: `uv run pytest tests/test_review_findings.py tests/test_mcp_review_findings.py -q` — 60 passed.
- Implementer structural check: `git diff --check` — passed.
- Implementer did not run the complete suite, lint, mypy, or live provider calls; those remain architect-owned or explicitly excluded.
- Architect full-suite command `uv run pytest -q` was started on 2026-12-18 and is the single required repository-suite run before review launch; result pending.

## Architect full-suite evidence

- Command: `uv run pytest -q`
- Date: 2026-12-18
- Exit code: 0
- Result: 1763 passed in 1397.26s (0:23:17)
- Warnings: 2 existing `FastMCPDeprecationWarning` instances in `tests/test_stack_integration_phase4.py` for deprecated `Tool.inputSchema`/`Tool.outputSchema` access; no task-test failures.
- This was the single architect-owned complete repository-suite run before review launch.

## Architect static-check evidence and blocker

- Command: `uv run mypy` — exit code 0; no issues found in 128 source files.
- Command: `uv run ruff check .` — exit code 1.
- Failure: `tests/test_review_findings.py:602:89`, `E501 Line too long (90 > 88)`, in implementer-added test code.
- Review launch is blocked. No reviewer or optional gate has been launched.
- The passing full-suite evidence is retained as historical evidence but is invalid for promotion after any correction. An authorized correction must fix the lint failure and require a new architect-owned `uv run pytest -q` before review launch.

## Authorized lint correction

- Operator authorized correction on 2026-12-18, limited to the Ruff E501 formatting failure.
- `backend-developer` changed only the line at `tests/test_review_findings.py:602`; no behavior or other file was changed.
- Focused validation: `uv run ruff check tests/test_review_findings.py` — passed.
- The prior full-suite result is invalidated by this test-file change. The architect must rerun the complete suite before review launch.

## Operator override after lint correction

- Operator explicitly instructed the architect to run Ruff only and proceed to review, skipping the required post-change complete suite.
- Scope of override: skip the architect-owned `uv run pytest -q` rerun after the one-line test formatting correction; no application behavior or test logic was changed by the correction.
- Validation run: `uv run ruff check .` — exit code 0, all checks passed.
- Limitation: the prior 1763-pass full-suite result predates the correction and is retained as historical evidence only; no post-correction full-suite pass is claimed. Reviewers and gates must use this limitation as fresh verification evidence and must not rerun the repository suite by default.
- Application and test files are now frozen for review. Any further authorized application/test change invalidates the available suite evidence and requires reconsulting the operator before progression.

## Reviewer model resolution and launch record

- Live `resolve_reviewer_models` receipt on 2026-12-18 for the exact instance: harness `OpenCode`; semantics `distinct`; family `fam_ea8842589dfb460ab8c4eb1bddba6c3f`; instance `inst_fcdde3ecbb114856b2296cc61e4cd3e6`; materialized drift `false`.
- `reviewer`: requested `mimo/mimo-V2.6-pro`, source `installation`, materialized status `matched`; launch identity/model attestation depends on harness metadata and will not be inferred beyond returned metadata.
- `reviewer-2`: requested `openai/gpt-5.6-luna`, source `installation`, materialized status `matched`; launch identity/model attestation depends on harness metadata and will not be inferred beyond returned metadata.
- Distinct reviewer model families are available by live resolution.
- Launch set: `reviewer`, `reviewer-2`, `qa-regression-reviewer`, `security-reviewer`.
- All participants are read-only for application/test files. Each must independently inspect the exact repository, task, diff, acceptance criteria, and fresh architect evidence, then submit exactly one complete detailed batch through `harpia_review_findings` with its declared participant ID. No participant may read peer reports before its own initial submission.

## Reviewer launch limitation

- Initial `reviewer` launch did not start: the live resolver returned `mimo/mimo-V2.6-pro`, but the harness model catalog rejected that exact casing as unavailable.
- The available catalog entry is `mimo/mimo-v2.6-pro`; this is being used only as an explicitly available case-normalized launch reference for the same declared slot, with the mismatch disclosed and no attestation inferred from the launch parameter.
- `reviewer-2`, `qa-regression-reviewer`, and `security-reviewer` launches completed and remain independent; their initial reports remain isolated.

## Ordered deviation report

The architect resumed four participant receipts on 2026-12-18. Initial reports were isolated until submission. System One metadata below is advisory only and does not alter severity or disposition.

### Critical

- None reported.

### High

- `REVIEW-020-001` — Participants: `reviewer`; corroborated by `qa-regression-reviewer`, `reviewer-2`, and `security-reviewer` as `QA-REG-020-REPORT-COHERENCE-001`, `REV2-020-001`, and `SEC-020-REPORT-001`. Source: `reviewer` report and three independent supplemental reproductions. File/lines: `src/harpia/engine/use_cases/review_findings.py:477-479,392-398`; `src/harpia/tasks/review_report.py:576-581`; `src/harpia/engine/use_cases/resume_findings.py:142-148`. Criterion: persisted reports must remain parseable and diagnostics must have explicit coherence validation. Evidence: a partial malformed response with a strong alert produces `alert_detected` plus `ollaya_malformed_response`; persistence succeeds, but `parse_report_front_matter` rejects the generated report, breaking resume and identical retry. Cause: generator preserves alert status with malformed diagnostic while parser permits only budget diagnostics for alert status. Impact: persisted review evidence becomes unavailable on a reachable malformed-response path. Potential solution: align generator/parser; either retain alert-plus-malformed as an explicitly allowed round-trippable combination or downgrade status while preserving alert details, and add submit/resume/idempotency regression coverage. Disposition: confirmed deviation; operator decision required before correction.

### Medium

- `REVIEW-020-002` — Participant: `reviewer`. File/lines: `tests/test_review_findings.py:423-446,482-539,629-733`. Criterion: focused tests must cover approved policy boundaries and malformed/insufficient responses. Evidence: positive exact boundaries exist, but no negative one-alert non-strong case, below-threshold alert case, or assertion of `ollaya_malformed_response`/round-trip. Cause: incomplete regression matrix. Impact: future regressions in the new policy can pass tests. Potential solution: add deterministic negative and malformed round-trip tests. Disposition: confirmed deviation; operator decision required before correction.

### Low

- `REVIEW-020-003` — Participant: `reviewer`. File/lines: `src/harpia/tasks/review_sources.py:132-156`; `src/harpia/engine/use_cases/review_findings.py:139-141`. Criterion: included/excluded aggregates must be bounded. Evidence: extraction copies every non-empty line without per-entry or count cap; active compact state measured 3,942/5,000 chars, with 1,575 chars from aggregates. Cause: only whole-state budget is enforced. Impact: larger realistic tasks become human-review-only without reaching the decider. Potential solution: bullet-only extraction with explicit entry/count bounds and remeasurement. Disposition: confirmed deviation; operator decision required before correction.

### Informational

- `REVIEW-020-004` — Participant: `reviewer`. File/lines: `src/harpia/engine/use_cases/review_findings.py:386-391`; `.harpia/tasks/current.md:60`. Criterion: approved policy wording. Evidence: implementation prevents `no_suspicion_detected` when any confident alert exists, including one non-strong alert with four benign dimensions. Cause: conservative `not confident_alerts` guard. Impact: more human review, never a hidden alert. Disposition: policy clarification pending; not treated as a confirmed defect.
- `REVIEW-020-005` — Participant: `reviewer`; corroborated by all participants' evidence disclosures. File/lines: `.harpia/tasks/current.md` correction/override record; `tests/test_review_findings.py:602`. Criterion: complete suite before review. Evidence: 1763-pass suite predates one-line formatting correction; operator explicitly overrode the post-correction suite rerun and required Ruff-only validation. Cause: recorded operator override. Impact: current frozen diff has no post-correction full-suite pass. Disposition: environment/evidence limitation, not an implementation deviation; never claim the historical suite as current.

### Duplicate and out-of-scope handling

- The four malformed-response report-coherence reports are one consolidated confirmed deviation, not four separate defects.
- No finding concerns `select_gates`, participant validation, historical report modification, or automatic correction/promotion; those remain out of scope.

### System One metadata before advisory call

- Participant front matter reported `consistent`/`human_review_required` metadata as advisory only; no System One disposition or triage tag is merged into severity.
- Final advisory call is pending; its per-finding status, alerts, diagnostics, and any unavailable/human-review outcome will be recorded separately.

## Advisory System One result

- Operation: `harpia_review_findings` called in advisory mode after consolidation on 2026-12-18; no `participant_id`; no writes.
- Result: `status=human_review_required`, `original_findings_preserved=true`, `automatic_correction=false`, `automatic_promotion=false`.
- Per-finding outcomes: `REVIEW-020-001`, `REVIEW-020-002`, `REVIEW-020-003`, `REVIEW-020-004`, and `REVIEW-020-005` each returned `status=human_review_required`, no dimensions, no alerts, and diagnostic `finding_malformed`.
- Limitation: the advisory payload was rejected as malformed because the consolidated architect records did not include the flexible advisory `source`/`content` shape expected by the translator. This is not a successful System One analysis and must not change severity, disposition, correction, or promotion. The participant reports and architect consolidation remain the evidence.

## Operator disposition

- Date: 2026-12-18.
- Disposition: approval with accepted residual findings; no corrective cycle requested.
- `REVIEW-020-001` original High severity is reclassified by the operator to Low. Rationale: the malformed-partial-response shape is difficult to reach through the current Ollaya/Jev adapters, the observed historical incidence is zero in the analyzed 149 findings, and the original participant finding remains recoverable from the persisted report file even though the read/resume path can reject it. This is a declared severity/disposition change, not a claim that the parser mismatch is fixed.
- `REVIEW-020-002` Medium test-coverage gap is accepted as nonblocking residual; no test correction requested.
- `REVIEW-020-003` Low bounded-aggregate risk is accepted as nonblocking residual; no implementation correction requested.
- `REVIEW-020-004` Informational policy-interpretation observation is accepted as residual; the conservative behavior remains.
- `REVIEW-020-005` Informational post-correction full-suite evidence limitation is accepted under the explicit operator override; the historical 1763-pass result will not be represented as current evidence.
- No application or test files will be changed after the passing Ruff validation. Promotion remains subject to final context-reviewer handoff and architect validation of its context-only diff.

## Final context-reviewer handoff

- `context-reviewer` completed the final handoff on 2026-12-18.
- Context-only updates: `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, `.harpia/context/decisions.md`, and `.harpia/context/modules.md`.
- The updates document the bounded compact decision state, approved thresholds and aggregation, parser-coherence residual, accepted operator dispositions, and the missing post-correction full-suite evidence.
- `git diff --check -- .harpia/context` passed. Core context files and index links were verified.
- No application, test, task, or findings files were changed by the context reviewer. No repository suite, Ruff, or mypy was rerun by that reviewer.

## Final completion evidence

- Focused implementer validation: `uv run pytest tests/test_review_findings.py tests/test_mcp_review_findings.py -q` — 60 passed.
- Historical architect full suite before the authorized formatting correction: `uv run pytest -q` — 1763 passed, exit 0, 2 existing FastMCP deprecation warnings; not current evidence after correction.
- Post-correction validation under explicit operator override: `uv run ruff check .` — passed; `uv run mypy` — passed before the formatting correction and no application behavior changed afterward.
- Review receipts: `reviewer`, `reviewer-2`, `qa-regression-reviewer`, and `security-reviewer` all `created`; findings resumed and consolidated. Reviewer model limitation and distinct requested assignments are recorded above.
- Advisory System One call was write-free but returned `finding_malformed` for all consolidated findings because the architect advisory payload omitted required flexible source/content fields; it is recorded as unavailable and was not used for disposition.
- Final disposition: promoted with accepted residual findings; no corrective cycle; no automatic correction or promotion performed by System One.
