---
signature_version: 2
task_id: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
kind: standard
status: promoted
date: '2026-12-21'
module: cli
objective: Render harpia status and doctor with the shared presentation standard.
scope_summary: Structured, colored human output for status/doctor using the card-001
  presenter, with a debug-logging hint in doctor; --json and exit codes unchanged.
keywords:
- cli
- diagnostics
- doctor
- presentation
- status
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: "Card 002 delivered: harpia status/doctor human output renders through\
  \ the card-001 shared presenter (approved section order/titles and human labels,\
  \ local diagnostic-state palette mapping, reviewer slot table with semantics/drift\
  \ rows, severity-ordered colored findings, doctor-only debug-logging hint and Developer\
  \ setup section); --json byte-identical via presentation.emit_json; exit codes unchanged;\
  \ engine, presentation.py, and coordination_presenter.py untouched. Operator disposition\
  \ (2026-12-22): APPROVE with accepted residual findings \u2014 High R2-002-01 (reviewer\
  \ table markup sink: rich parses plain-str table cells, so schema-accepted bracketed\
  \ model values can lose information or crash) accepted as a latent uncorrected residual,\
  \ with operator-directed context guidance to avoid square brackets in values rendered\
  \ to terminal/CLI tables; findings 2-7 delivered as-is, findings 3/7 (Reconciliation\
  \ Diagnostic row beyond the enumerated Q2 set) ratified as delivered by the approval.\
  \ Four participants present and submitted one-batch reports (reviewer, reviewer-2,\
  \ cli-reviewer, qa-regression-reviewer); final context-reviewer handoff completed,\
  \ diff validated, and recorded; no corrective cycle requested."
verification_summary: "Architect-recorded evidence: baseline complete suite at pristine\
  \ HEAD `uv run pytest -q` exit 0 (2043 passed, 2 pre-existing FastMCP deprecation\
  \ warnings, 1319.39s); architect-reverified focused perimeter (tests/test_cli_diagnostics.py\
  \ tests/test_diagnostics.py tests/test_cli_presentation.py tests/test_cli_layout.py)\
  \ exit 0 (81 passed), matching implementer evidence; architect hard-gate complete\
  \ suite exit 0 (2062 passed, same 2 pre-existing warnings, 1386.56s); `uv run ruff\
  \ check .` exit 0; `uv run mypy` exit 0 (138 source files). implementation_triage\
  \ advisory (jev-1.14.0): OBJ-001/002/004 reported_coverage, OBJ-003 partial_or_unclear\
  \ \u2014 verified as a report-reading artifact (hint implemented and test-covered),\
  \ recorded. Review: 4 participant submissions, 7 findings (1 High, 3 Low, 3 Informational);\
  \ canonical advisory harpia_review_findings returned human_review_required with\
  \ diagnostic finding_malformed for all seven positions \u2014 recorded as a limitation\
  \ and NOT treated as a successful review. File freeze held through promotion (application/test\
  \ diff unchanged: 778 insertions/23 deletions across the three whitelisted files).\
  \ Reviewers and gates did not rerun the repository suite; cli-reviewer's first launch\
  \ was cancelled by the harness and relaunched at operator direction (recorded)."
source_path: .harpia/tasks/future/cli-experience-evolution/002-status-doctor-presentation.md
---

# Task: status and doctor presentation (card 002)

## Status and authorization

- Status: active. Canonical cycle authorized by the operator on 2026-12-21
  ("pode lancar o ciclo canonico de dev").
- Source intent: future card
  `.harpia/tasks/future/cli-experience-evolution/002-status-doctor-presentation.md`
  (2026-12-20). The card authorized no implementation; this signed task does,
  within the scope below.
- Operator approval on 2026-12-21: the implementation proposal was approved
  with the recommended disposition for all six open questions:
  - Q1: local diagnostic-state mapping in `diagnostics.py`; shared
    `presentation.py` untouched.
  - Q2: reconciliation summary (state + per-category counts); per-entry detail
    remains in findings and `--json`.
  - Q3: render the doctor-only `Developer setup` section when present.
  - Q4: debug hint as a dim line after Findings, wording
    "Debug logging: set HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr."
  - Q5: focused-test perimeter includes `tests/test_diagnostics.py` (minimal
    presentation-assertion updates only, preserving JSON and redaction
    assertions).
  - Q6: reviewer `semantics` and `materialized_drift` render as label rows
    above the slot table when present.
  - Micro-details approved by delegation: empty lists render as `none`;
    booleans render as words (`present`/`missing`); IDs render in full with
    console-width wrapping; an empty Findings section renders a `None` row.

## Objective

Make `harpia status` and `harpia doctor` readable at a glance using the
card-001 shared presenter: labeled sections, human labels, state colors per
the approved local mapping, a reviewer slot table, severity-ordered findings,
and a doctor-only debug-logging hint, while keeping machine-readable behavior
untouched.

## Plan objectives

- OBJ-001: status/doctor human output renders the approved sections with human labels, state colors, the reviewer slot table, and severity-ordered colored findings on a TTY.
- OBJ-002: `--json` output stays byte-identical; exit codes and `--version` unchanged; engine payload shape unchanged.
- OBJ-003: the doctor-only human-path debug-logging hint communicates `HARPIA_LOG_LEVEL=DEBUG`.
- OBJ-004: focused CLI diagnostics tests cover styled TTY rendering, non-TTY fallback, `--json` stability, exit codes, and the hint, with redaction assertions preserved.

## Non-goals

- No change to the diagnostics engine result shape or `DiagnosticsRequest`.
- No `--json` behavior, exit-code, or `--version` change.
- No `harpia models show` rendering (card 005), no prompt/non-interactive
  contracts (card 003), no MCP adapter change.
- No change to `presentation.py` or `coordination_presenter.py` unless a
  review-agreed standard addition is required (none anticipated; `presentation.py`
  changes need review agreement per the card).
- No deduplication of repeated findings (engine-faithful rendering; engine
  changes are out of scope).
- No change to CLI startup logging (card 000 territory).

## Permitted files

- `src/harpia/adapters/cli/commands/diagnostics.py`
- `src/harpia/adapters/cli/shared/coordination_presenter.py` (only if shared
  rendering is affected; otherwise untouched)
- `tests/test_cli_diagnostics.py`
- `tests/test_diagnostics.py` (operator-approved 2026-12-21; minimal
  presentation-assertion updates only)
- `src/harpia/adapters/cli/shared/presentation.py` only if the approved
  standard requires an addition agreed in review (not anticipated)

## Approved rendering decisions (operator, 2026-12-21)

1. State coloring: a local mapping table in `diagnostics.py` from diagnostic
   states to palette words (for example valid→ok/green, invalid→error/red,
   missing/unavailable→warning/yellow, not_checked/absent→info/blue or plain);
   original state words render. The exact table is fixed in implementation and
   reviewed; `presentation.py` stays untouched.
2. Reconciliation: summary rows (state + per-category entry counts + anomaly
   count); the section renders in both commands (status shows
   `State: not_checked`).
3. Developer setup: doctor-only section rendered when the payload includes it
   (root, classification, diagnostic).
4. Debug hint: dim line after Findings, doctor-only, human path only, wording
   "Debug logging: set HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr."
5. Reviewers: `semantics` and `materialized_drift` render as label rows above
   the four-column slot table when present; no empty table for
   `not_checked`/`unavailable` states.
6. Section order and titles follow the approved `design.md` list: Version,
   Installation, Global configuration, Project, Coordination index, Reviewers,
   Reconciliation, Findings, Developer setup.

## Acceptance criteria

- [ ] `harpia status` and `harpia doctor` render sections, labels, state
      colors, the reviewer table, and severity-ordered findings on a TTY.
- [ ] Output is unstyled and stable when stdout is not a TTY or `NO_COLOR`
      is set (card-001 FORCE_COLOR clamp contract).
- [ ] `--json` output is byte-identical to the pre-change output.
- [ ] Exit codes unchanged: status semantics preserved; doctor exits 1 on
      error findings; dispatch failure exits 1.
- [ ] Doctor communicates the debug-logging hint; status and `--json` do not.
- [ ] Focused tests cover styled TTY rendering, non-TTY fallback, `--json`
      stability, and exit codes; redaction assertions preserved.
- [ ] The task-declared complete suite and static checks pass.

## Verification ownership

- Implementer perimeter (TDD loop):
  `uv run pytest -q tests/test_cli_diagnostics.py tests/test_diagnostics.py tests/test_cli_presentation.py tests/test_cli_layout.py`
- Architect-owned hard gate (complete suite, run once after perimeter
  evidence, before review launch): `uv run pytest -q`
- Static checks (architect records): `uv run ruff check .` and `uv run mypy`
- Reviewers and gates rely on the architect's recorded full-suite evidence and
  do not rerun repository suites; supplemental custom tests only in isolated
  `/tmp/opencode/HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION/`.
- The architect records the full-suite command, exit code, warnings, duration,
  and limitations in this task.

## Baseline verification (architect)

- Card 001's final code has no claimed full-suite result (only focused tests
  and file-level static checks were run after the clamp correction, per
  `decisions.md`). The architect therefore ran a baseline complete suite at
  pristine HEAD before delegation, to distinguish pre-existing failures from
  introduced ones. Result recorded in the verification log below.

## Risks

1. Scripts parsing default (non-JSON) output: the `--json` invariant preserves
   automation; the operator approved the redesign on 2026-12-20/21 (disposition
   recorded above).
2. Section layout and palette follow the card-001 standard plus the approved
   local state mapping; deviations require review.
3. `coordination_presenter.py` shared with other commands keeps its existing
   callers unchanged.
4. `diagnostics.py` 450-line CLI budget: estimated ~250-330 lines total; if
   exceeded, stop and ask (a new module is not in the permitted list).

## Agents, reviewers, and context

- Implementer: `backend-developer` (available authorized role; project agent
  inventory includes TDD/backend skills).
- Independent reviewers: `reviewer` and `reviewer-2`. Live resolution
  (2026-12-22, `resolve_reviewer_models`): harness OpenCode; semantics
  `shared`; both slots `mimo/mimo-v2.6-pro`, source `project`, materialized
  status `matched`, no drift. Requested for both reviewers:
  `mimo/mimo-v2.6-pro` (passed explicitly at launch); attested: unattested
  (the harness returns no model metadata for subagent launches). Because one
  model is shared by both reviewers, no cross-family diversity is claimed for
  the reviewer pair; this limitation is disclosed per the canonical process.
- Selected gates: `cli-reviewer` and `qa-regression-reviewer` (see Gate
  selection). Gate model records: `qa-regression-reviewer` requested
  `openai/gpt-5.6-luna` (operator instruction 2026-12-21; registry-verified
  active); attested: unattested. `cli-reviewer`: requested none (harness
  default call); attested: default/unattested. No model-family claim from
  launch parameters alone.
- Implementer launch: `backend-developer` with the harness default model
  (requested: none; attested: unattested).
- Final context review: `context-reviewer` before promotion.

## Gate selection

`select_gates` result (2026-12-21, instance inst_f5403fed299f491ebe25c7ed885f2321):
status `selected`.

| Gate | Answer |
|---|---|
| cli-reviewer | yes |
| qa-regression-reviewer | yes |
| filesystem-reviewer | no |
| mcp-protocol-reviewer | no |
| security-reviewer | no |
| system-design-reviewer | no |

Suggested set: `cli-reviewer`, `qa-regression-reviewer`; no `unclear` gates;
`operator_confirmation_required: false`. At most two gates were suggested, so
they launch without another confirmation per the canonical rule; no operator
gate choice was needed. Selected set: `cli-reviewer`, `qa-regression-reviewer`.

Operator instruction (2026-12-21): launch the `qa-regression-reviewer` gate
with the explicitly requested model `openai/gpt-5.6-luna` (verified active in
the harness model registry at request time). The `cli-reviewer` gate has no
explicit model instruction and launches with the harness default call.
The requested-vs-attested recording discipline applies at launch: record the
requested value; record the attested model only if the harness returns model
metadata; otherwise record requested-but-unattested, and make no model-family
claim from launch parameters alone.

## Verification log

- 2026-12-21T21:23:55Z: architect baseline complete-suite attempt at pristine
  HEAD (`uv run pytest -q`) exceeded the 600-second explicit background
  command timeout and was stopped (exit 143/SIGTERM); no suite result was
  produced. Retrying the same declared command without an explicit stop
  timeout so the run completes in the background; the full output is captured
  at `/tmp/opencode/harpia-baseline-20261221/pytest.log`.
- Baseline result (completed): started 2026-12-21T21:34:41Z, `uv run pytest
  -q` exit 0 — 2043 passed, 0 failed, 2 warnings, duration 1319.39s. The two
  warnings are pre-existing `FastMCPDeprecationWarning`s at
  `tests/test_stack_integration_phase4.py:57` (`Tool.inputSchema`) and
  `tests/test_stack_integration_phase4.py:77` (`Tool.outputSchema`). Full
  output: `/tmp/opencode/harpia-baseline-20261221/pytest.log`. HEAD is green
  before delegation; later suite failures are attributable to task changes
  unless evidence shows otherwise.
- 2026-12-21: `implementation_triage` (advisory, model `jev-1.14.0`) against
  the implementer's factual report: OBJ-001 `reported_coverage`; OBJ-002
  `reported_coverage`; OBJ-003 `partial_or_unclear`; OBJ-004
  `reported_coverage`. Triage is advisory about an unverified report, not
  proof of implementation.
- Architect verification of the OBJ-003 discrepancy: the debug hint is
  implemented (`_DEBUG_HINT`, rendered doctor-only in the human path) and
  covered by `test_debug_hint_is_doctor_human_path_only` (present in doctor
  human output; absent from status human output and from both `--json`
  outputs) plus presence/absence assertions in the styled/plain rendering
  tests. The advisory `partial_or_unclear` is a reading of the unverified
  report, not an observed gap; no clarification or implementer resume needed.
- Architect perimeter re-run (verification of implementer evidence):
  `uv run pytest -q tests/test_cli_diagnostics.py tests/test_diagnostics.py
  tests/test_cli_presentation.py tests/test_cli_layout.py` exit 0 — 81
  passed, 0 failed, matching the implementer's 81-passed perimeter evidence.
  Supplemental regressions
  `tests/test_cli_models.py::test_undecided_provider_is_reported_without_changes`
  and `tests/test_cli.py::test_help_documents_complete_lifecycle`: exit 0,
  2 passed — the out-of-whitelist consumer coupling noted in the implementer
  report (e)(1) is verified not broken at console width 80.
- Repository inspection: only the three whitelisted files changed
  (`diagnostics.py` 60→312 lines, within the 450 budget;
  `test_cli_diagnostics.py` rewritten with 20 tests; `test_diagnostics.py`
  minimal update preserving JSON-shape and redaction assertions).
  `presentation.py` and `coordination_presenter.py` untouched; no engine
  changes; `git diff --check` clean; working tree left uncommitted.
- Architect hard gate (complete suite, run once, before review launch):
  `uv run pytest -q` — first attempt started after perimeter verification but
  was cancelled by a server restart before producing a suite result (no
  evidence produced; nothing is claimed as passed). Re-run with a 45-minute
  explicit timeout; output captured at
  `/tmp/opencode/harpia-hardgate-20261221/pytest.log`.
- Hard-gate re-run result: started 2026-12-21T23:14:55Z (UTC), `uv run
  pytest -q` exit 0 — 2062 passed, 0 failed, 2 warnings, duration 1386.56s.
  The two warnings are the same pre-existing `FastMCPDeprecationWarning`s as
  the baseline (`tests/test_stack_integration_phase4.py:57,77`). Full output:
  `/tmp/opencode/harpia-hardgate-20261221/pytest.log`.
- Test-count accounting: baseline 2043 → hard gate 2062 (+19 collected).
  `tests/test_cli_diagnostics.py` now contains 23 test functions (HEAD: 5;
  the implementer report said 20 — a minor report inaccuracy, recorded here;
  run-based evidence is authoritative); `tests/test_diagnostics.py` unchanged
  at 19 test functions. The delta is consistent with the rewritten
  diagnostics test file including parameterized cases.
- Architect static checks (recorded): `uv run ruff check .` exit 0 ("All
  checks passed!"); `uv run mypy` exit 0 ("Success: no issues found in 138
  source files").
- File freeze: application and test files are frozen after the passing
  architect-owned suite. Any later authorized application/test change
  invalidates this suite evidence and requires a new architect-owned
  full-suite run before promotion. Reviewers and gates are read-only; the
  final context-reviewer may edit only `.harpia/context/**`.
- A concurrent `Harpia-012-lifecycle` worktree suite run (another session)
  was observed during the hard-gate run; no file-level interaction (isolated
  tmp roots), CPU contention only; it does not affect this task's evidence.
- Final context-reviewer handoff (2026-12-22): the context reviewer edited
  only `.harpia/context/**` — `current_state.md` (status/doctor rendering
  facts; presentation foundation wired state; accepted-residual bullet for
  `R2-002-01` with the operator's bracket-avoidance guidance), `decisions.md`
  (card 002 approval record + accepted residual risk), `design.md` (wired
  state; reviewer-table markup-sink guidance), `modules.md` (first command
  consumer fact). Stale "not yet wired" facts replaced in all three owning
  documents; the residual is recorded as latent and uncorrected, never as
  fixed. Architect validation: context diff reviewed (129 insertions,
  18 deletions across the four files); file freeze confirmed — the
  application/test diff remains 778 insertions/23 deletions across the
  three whitelisted files, unchanged since reviewer verification. Handoff
  accepted; proceeding to promotion.
- `cli-reviewer` gate launch (2026-12-22, default harness model; requested:
  none, attested: unattested): the launched session was cancelled by the
  harness before completing its review; no submission was made and none is
  claimed. The operator explicitly directed a relaunch ("chama o cli de
  novo", 2026-12-22); the same declared participant `cli-reviewer` was
  relaunched with the default model, the original one-batch submission duty,
  and the isolation instructions (reports of other participants already
  present under `.harpia/tasks/findings/` remain unread until its own
  submission).

## Lifecycle events

(none)

## Deviation report and operator disposition

### Consolidated ordered deviation report (2026-12-22)

Participants present (`resume_findings`): cli-reviewer, qa-regression-reviewer,
reviewer, reviewer-2 — all submitted one-batch reports (outcomes `created`).
No expected-participant inference is made; this is the set actually present.

Findings ordered by severity (High > Low > Informational):

1. HIGH — `R2-002-01-reviewer-table-markup-sink` (reviewer-2)
   Rich markup sink in the reviewer slot table: engine slot values are added
   as plain `str` cells that rich parses as markup. Uncaught `MarkupError`
   crash on bracketed model strings (`evil[/]model`), silent consumption of
   balanced markup (`a[red]b[/red]c` renders `abc`), and the Model column
   drops the engine's `[redacted]` marker (shows
   `https://example.com/` instead of `https://example.com/[redacted]`).
   Newly introduced by this diff (the table did not exist before; the old
   path used `json.dumps`). JSON path unaffected; no secret leaked by the
   corruption. References: diagnostics.py:218, presentation.py:178,
   reviewer_models.py:11, test_cli_diagnostics.py:433. Potential solution:
   `Text`-literal table cells in `render_reviewer_slots` (touches
   presentation.py — needs review agreement per the card) or call-site
   escaping in diagnostics.py; regression tests with bracketed model values.
2. LOW — `QA-002-DISPATCH-STDERR-001` (qa-regression-reviewer)
   Dispatch-failure test asserts `result.output` only; stderr routing is not
   independently verified. Solution: monkeypatched-dispatch test asserting
   the fixed message on stderr and absence from stdout.
3. LOW — `rev-reconciliation-diagnostic-row` (reviewer)
   Extra `Diagnostic` row in the Reconciliation summary beyond the enumerated
   Q2 row set (diagnostics.py:127; locked by test_cli_diagnostics.py:614).
   Cosmetic. DUPLICATE OBSERVATION: finding 7 (reviewer-2, Informational)
   records the same issue; the two participants leveled it differently.
   Solution: drop the row or operator-ratify it.
4. LOW — `R2-002-02-redaction-assertions-not-discriminating` (reviewer-2)
   Redaction substring assertions are satisfied by the Model preferences
   label row while the table corrupts the same value; no test covers
   bracket-containing table cells, so the green suite could not detect
   finding 1. Evidence-strength gap related to finding 1.
5. INFORMATIONAL — `rev-hint-placement-style-untested` (reviewer)
   Debug-hint "after Findings" placement and dim style, and the reviewers
   unavailable-state no-table rule, are implemented correctly but lack
   assertions (regression-protection gap only).
6. INFORMATIONAL — `cli-002-undecided-hint-width-coupling` (cli-reviewer)
   "run harpia systemone set" phrase splits at console widths 30-35 and
   60-70; safe at the default 80; no active consumer breaks; latent COLUMNS
   vector in the out-of-whitelist consumer test. No criterion violated.
7. INFORMATIONAL — `R2-002-03-reconciliation-diagnostic-row-beyond-approval`
   (reviewer-2)
   Same `Diagnostic`-row observation as finding 3 (duplicate; Informational
   level). Ratify or drop.

Duplicate handling: findings 3 and 7 are the same underlying observation
recorded independently at two levels; they are kept distinct in the record
for participant attribution, and severity consolidation is the operator's
disposition decision.

System One advisory (per report front matter; advisory only; disposition is
kept separate from severity; triage tags are separate and none are present):
- Finding 1: human_review_required (diagnostic finding_budget_exceeded).
- Finding 2: consistent (reachability reachable 0.51).
- Finding 3: human_review_required (finding_budget_exceeded).
- Finding 4: consistent (reachability reachable 0.67; criterion aligned 0.90).
- Finding 5: consistent (reachability reachable 0.81).
- Finding 6: human_review_required (finding_budget_exceeded).
- Finding 7: consistent (reachability reachable 0.62; scope within 0.67).

Canonical advisory call (`harpia_review_findings`, no participant_id,
write-free) executed 2026-12-22: overall status `human_review_required`; all
seven positions returned status `human_review_required` with diagnostic
`finding_malformed`, empty dimensions, `original_findings_preserved` true,
`automatic_correction` false, `automatic_promotion` false. The advisory layer
produced no usable per-finding analysis for this batch shape; the outcome is
recorded as a limitation and the call is NOT treated as a successful review.
Disposition proceeds on the participant reports and the ordered deviation
report above.

Operator disposition (2026-12-22): **APPROVE with accepted residual
findings.** The operator reviewed the deviation report and the High finding
(R2-002-01) in detail, confirmed the defect is latent (the operator's current
machine configuration carries no bracketed model values; the installed 0.1.2
lacks the reviewer table entirely), and directed advancing without
correction:

- Accepted residual: R2-002-01 (reviewer table markup sink — crash or silent
  corruption on schema-accepted bracketed model values; `--json`, exit codes,
  and secrets unaffected). The operator asked that this finding be recorded
  in project context as guidance: avoid using square brackets in values
  rendered to the terminal/tables, because they can cause information loss
  (markup consumption, dropped `[redacted]` marker) or a possible crash.
  Recording is delegated to the final context-reviewer handoff.
- Findings 2-7 were not selected for correction; the delivered behavior is
  accepted as-is. Findings 3/7 (Reconciliation `Diagnostic` row beyond the
  enumerated Q2 set) are thereby ratified as delivered by the approval; the
  operator did not request removal.
- The pre-review append-correction loop stays closed (reviewers and gates
  launched). Final context-reviewer handoff follows, then promotion.
