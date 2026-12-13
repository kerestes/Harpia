---
signature_version: 2
task_id: HARPIA-REVIEW-FINDINGS-SUBMISSION-007
kind: standard
status: deprecated
date: '2026-12-10'
module: review-findings
objective: Evolve harpia_review_findings into participant submission with persisted
  Markdown reports and resume_findings, in two stages ending with reviewer, gate,
  and architect instructions.
scope_summary: Stage 1 mechanism and Stage 2 agent instructions in one task; no session
  or expected-participant registry.
keywords:
- findings-report
- mcp
- resume-findings
- review-findings
- system-one-review
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-10-HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/mcp_functions/007-review-findings-submission-and-resume.md
---

## Lifecycle events

These machine-readable events are task-body records, separate from the signed
header. Append an event for each corrective cycle or explicitly authorized
operator bypass; do not treat skipped checks as passed.

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator approved the two-stage single-task flow and, after
  the final open-question analysis reported no open questions, authorized
  launching the canonical development cycle on 2026-12-10.
- Origin task: `.harpia/tasks/future/mcp_functions/007-review-findings-submission-and-resume.md`
- Replacement task: none

## Objective

Evolve `harpia_review_findings` from read-only analysis into the single
combined MCP operation by which a finished reviewer/gate submits one complete
batch of detailed findings: Harpia analyzes them through System One, persists
one detailed Markdown report per declared participant under
`.harpia/tasks/findings/<task_id>/<participant_id>.md` in the exact resolved
instance, and returns a compact receipt. Add `resume_findings`, which reads
only report front matter and returns, per participant actually present,
findings ordered by declared level descending with compact summaries, paths,
and System One triage metadata. Complete the task with reviewer, gate, and
architect agent instructions that match the implemented contract.

## Context and approved decisions

- Dependency card 006 is implemented: exact local instance resolution,
  exact-instance-bound read-only `harpia_review_findings`, controlled
  `sign_task`, and best-effort identity-only coordination already exist.
- Current baseline (verified in code): `review_findings` resolves the exact
  local instance, reads only that instance's signed
  `.harpia/tasks/current.md`, analyzes findings sequentially through five
  keyed System One dimensions, never writes, and returns the full structured
  result. There is no `resume_findings`, no report persistence, and no
  `system_one_review` field.
- Governing records: `.harpia/context/architectural_migration.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/decisions.md`, and the origin future card above.

Operator overrides and decisions recorded for this activation (the operator
has final authority; these supersede the origin card where they conflict):

1. **No session record.** There is no review-session establishment trigger,
   no expected-participant registry, and no validation against expected
   participants. Rationale recorded by the operator: a reviewer may never be
   launched and a gate may be added mid-cycle, so Harpia records whoever
   actually submits. `resume_findings` therefore never reports missing
   participants; report files present are the evidence of submission.
   Downstream effect: card 009's completeness premise ("derived from
   expected participants") must be revisited in that card; it is not part of
   this task.
2. **One batch submission per participant.** A reviewer/gate makes one
   `harpia_review_findings` participant call carrying its complete finding
   list. One-call-per-finding submission is not the contract: it would leave
   report completion ambiguous and require merge/append semantics.
3. **Mandatory detailed fields per participant finding:** stable unique
   `id`, `level` (`Critical`/`High`/`Medium`/`Low`/`Informational`),
   `summary`, `cause`, `impact`, `evidence`, at least one `references`
   entry, `violated_criterion`, `detail`, and `potential_solution`
   (which may explicitly state that no correction is obvious and what needs
   investigation). Reviewers/gates must send maximum useful detail in the
   structured payload; sending only a summary is a contract violation.
   Participant-mode validation is all-or-nothing: a missing/invalid
   mandatory field, duplicate `id`, or malformed record rejects the whole
   submission with zero writes and zero decider calls, naming position and
   field without echoing content, so the agent can correct and resubmit the
   complete list. Advisory mode keeps today's flexible per-position
   isolation unchanged.
4. **Deterministic front-matter projection.** Front matter summaries are
   copied field-by-field from the payload (`level`, `summary`, `cause`,
   `impact`, `potential_solution`, `id`, `position`, references) plus compact
   System One metadata and server-derived identity
   (`participant_id`, `task_id`, `family_id`, `instance_id`,
   `submission_sha256`). Harpia never summarizes prose. Report body carries
   the complete detailed list (evidence, criterion, detail, full System One
   dimensions/model/latency/token data). Entries are stored ordered by level
   descending, tie-broken by original position.
5. **`system_one_review` block.** Each finding records the raw System One
   outcome verbatim (`status`: `no_suspicion_detected`, `alert_detected`, or
   `human_review_required`, with `alerts` and `diagnostics`), plus a
   deterministically derived compact disposition for resume/architect use:
   `consistent` for `no_suspicion_detected`, `flagged` for `alert_detected`,
   `human_review_required` for `human_review_required`; and `triage` tags
   derived only from alert types — `possibly_excessive` for
   `OVERENGINEERING_CANDIDATE`, `DEFENSIVE_ONLY_CANDIDATE`,
   `SOLUTION_SCOPE_EXPANSION`; `needs_attention` for
   `EVIDENCE_INCONSISTENCY`, `SCOPE_CLAIM_INCONSISTENCY`,
   `REACHABILITY_CONFLICT`, `CRITERION_MISMATCH`. No `accept`/`mandatory`
   decision is recorded: System One triage is advisory metadata, severity
   remains the reviewer-declared `level`, and obligation remains the
   operator's disposition. Provider-unavailable or ambiguous analysis still
   persists the participant report with `human_review_required` diagnostics.
6. **Idempotency, first-submission-wins.** Identical retry for the same
   resolved `(family_id, instance_id, task_id, participant_id)` with
   identical canonical submitted content returns the existing receipt
   without rewriting or reanalyzing; divergent resubmission is rejected
   without overwriting. Distinct participants write distinct files.
7. **Participant identity is declared.** `participant_id` is validated
   against the canonical agent registry and recorded as declared; no
   authentication is claimed. No caller-supplied path, task id, or report
   path is accepted; all paths derive from the resolved instance plus the
   signed task header.
8. **Two stages, one task.** Stage 1 implements and freezes the mechanism;
   Stage 2 (fresh implementer instance) aligns reviewer/gate/architect
   instructions with the frozen contract. Agent-instruction alignment is
   pulled forward from card 008 into Stage 2 by operator decision; permission
   narrowing and materialization changes remain in card 008.
9. **Checkpoint/review flow (operator-approved override of per-stage
   independent review).** The architect performs non-independent checkpoints
   after each stage. Pre-freeze checkpoint failures are corrected by appends
   to this task body (signed header unchanged) delegated to the same Stage 1
   implementer instance, or the same Stage 2 instance for Stage 2 defects.
   Independent `reviewer`/`reviewer-2` and selected gates run once, after
   both stages and the architect-owned full-suite gate, over both stages and
   all appends. Checkpoint approval is never independent-review evidence.
   After the final review, no automatic correction or promotion occurs;
   operator disposition governs any corrective cycle.

## Scope and non-goals

### Stage 1 — Mechanism (implementer instance A)

Included:

- Extend typed requests/dispatcher and the `review_findings` use case with a
  declared-participant submission mode, reusing the existing sequential
  five-dimension analysis and confidence/diagnostic mapping unchanged.
- Validate resolved instance, signed current task, canonical participant,
  strict mandatory fields, duplicate ids, and existing-report idempotency
  before analysis/writes; reject unsafe paths and symlinked targets.
- Persist exactly one detailed Markdown report per participant through the
  bounded writer in the same call: YAML front matter with server-derived
  identity, `submission_sha256`, level-ordered summarized entries including
  compact `system_one_review`, followed by the complete detailed body
  including full System One evidence.
- Return a compact participant receipt (identity, report path, hash/outcome,
  aggregate status) instead of the full report by default; preserve the
  existing advisory payload and behavior when no participant is declared.
- Implement `resume_findings` in engine and MCP: resolve the exact instance
  and signed task, read only front matter of participant reports present,
  and return participants with report paths and level-ordered summaries
  including compact `system_one_review`, without parsing report bodies and
  without claiming missing participants.
- MCP contracts/translator/server: participant input, strict validation
  errors sanitized to position/field, closed output schemas for both modes
  and for `resume_findings`, middleware/tool naming, and docs strings that
  disclose declared identity and write behavior.

Excluded from Stage 1:

- Any session/expected-participant record, establishment trigger, or
  completeness/missing-participant logic.
- Agent instruction edits (Stage 2), permission or materialization changes.
- Sibling-instance aggregation for resume; resume is scoped to the resolved
  instance. Consolidation/promotion/archiving (card 009). Database/event bus.
- System One severity reassignment, automatic correction, or promotion.

### Stage 2 — Reviewer, gate, and architect instructions (new implementer instance B)

Included:

- Update canonical instructions for `reviewer`, `reviewer-2`, `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer`, and `architect` to match the frozen Stage 1 contract:
  submit once with the complete detailed list and all mandatory fields via
  structured tool arguments (never JSON pasted as text, never summary-only);
  concrete evidence and `file:line` references without dumping whole files;
  correct and resubmit the complete list after a validation rejection; never
  write report files directly; architect consumption of `resume_findings`,
  on-demand body reads, and presentation of findings to the operator by level
  with System One triage buckets (`consistent`, `needs_attention`,
  `possibly_excessive`, `human_review_required`) as advisory metadata.
- No behavior, schema, permission, or materialization changes in Stage 2.
  If Stage 2 finds a Stage 1 contract defect, stop and return it to the
  architect instead of documenting around it.

## Permitted files

Stage 1:

- New report module under `src/harpia/tasks/` (report rendering, front-matter
  parsing, canonical hash, path derivation)
- `src/harpia/tasks/review_sources.py` (reuse/extension only as needed)
- `src/harpia/engine/requests.py`, `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/review_findings.py`
- New `src/harpia/engine/use_cases/resume_findings.py`
- `src/harpia/adapters/mcp/contracts.py`, `translator.py`, `server.py`
- `src/harpia/scaffolding/writer.py` (reuse only; no edits)
- `tests/test_review_findings.py`, `tests/test_mcp_review_findings.py`,
  new `tests/test_resume_findings.py`, new `tests/test_mcp_resume_findings.py`

Stage 2:

- `libraries/agents/reviewer.md`, `libraries/agents/reviewer-2.md`,
  `libraries/agents/qa-engineer.md`, `libraries/agents/security-reviewer.md`,
  `libraries/agents/mcp-specialist.md`, `libraries/agents/database-reviewer.md`,
  `libraries/agents/design-reviewer.md`, `libraries/agents/architect.md`
- Directly related agent-resource tests only if a Stage 2 text change
  requires one (`tests/test_agent_registry.py` or
  `tests/test_agent_materialization.py`); no permission/materialization
  behavior changes.

Prohibited for implementers: `.harpia/context/**`, the signed header of this
file, `libraries/skills/**`, `.opencode/**`, permission resolvers/models, and
any file not listed above. Implementers do not edit this task file; the
architect records checkpoint/append/evidence entries in the body.

## Acceptance criteria

- [ ] Exact identity: participant submission and resume resolve only through
  the local instance and its signed current task; no caller-supplied path or
  task id can redirect reads/writes; invalid nearest marker, sibling
  substitution, and symlinked targets fail closed with zero writes.
- [ ] Strict participant contract: one batch call with all mandatory fields
  (unique `id`, valid `level`, `summary`, `cause`, `impact`, `evidence`,
  >=1 reference, `violated_criterion`, `detail`, `potential_solution`)
  analyzes and persists exactly that participant's report; any missing or
  invalid mandatory field rejects the whole submission before decider calls
  or writes.
- [ ] Report shape: `<resolved_root>/.harpia/tasks/findings/<task_id>/<participant_id>.md`
  contains YAML front matter (participant, task/family/instance identity,
  `submission_sha256`, level-ordered summarized entries with compact
  `system_one_review`) followed by the complete detailed body including full
  System One dimensions, alerts, diagnostics, and model metadata.
- [ ] `system_one_review` mapping: raw `status`/`alerts`/`diagnostics`
  preserved; `disposition` and `triage` derived by the closed rules in the
  approved decisions; provider-unavailable/ambiguous results persist as
  `human_review_required` in both modes' records.
- [ ] Idempotency: identical canonical retry returns the existing receipt
  with no rewrite and no reanalysis; divergent resubmission and duplicate
  attempts never overwrite any participant's first report; distinct
  participants produce distinct files.
- [ ] `resume_findings` returns every present participant's findings ordered
  by level descending (tie-break position) with summary, cause, impact,
  potential solution, compact `system_one_review`, and report path, reading
  only front matter and never claiming expected/missing participants.
- [ ] Advisory mode remains available without a participant, writes nothing,
  and keeps the existing closed payload/behavior for the architect's
  consolidated advisory analysis.
- [ ] No reviewer/gate filesystem write capability is introduced; Harpia is
  the only writer of report files.
- [ ] Stage 2 instructions for reviewers, all five gates, and architect
  exactly match the frozen Stage 1 field names, level enum, validation
  behavior, `system_one_review` vocabulary, and no-direct-write boundary,
  with no permission broadening.

## Verification

### Stage 1 implementer task-perimeter tests (instance A)

```bash
.venv/bin/python -m pytest -q tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_mcp_resume_findings.py tests/test_project_writer.py tests/test_project_origin.py
.venv/bin/python -m ruff check src/harpia/engine src/harpia/tasks src/harpia/scaffolding src/harpia/adapters/mcp tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py
.venv/bin/python -m mypy src/harpia/engine src/harpia/tasks src/harpia/scaffolding src/harpia/adapters/mcp
git diff --check
```

Expected: all pass on temporary instances with deterministic decider fakes.

### Stage 2 implementer task-perimeter tests (instance B)

```bash
.venv/bin/python -m pytest -q tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_mcp_resume_findings.py
git diff --check
```

Expected: all pass; load/inspection confirms agent resources remain valid.

### Architect full-suite gate

- Command: `.venv/bin/python -m pytest -q`
- Owner: architect, exactly once over the final frozen state of both stages,
  after both implementer perimeter evidences pass and before any reviewer or
  gate is launched. Record exact command, exit code, warnings, duration if
  available, and limitations in Completion evidence below. A later authorized
  application/test change invalidates the evidence and requires a new
  architect-owned full-suite run over the new frozen state.

### Other checks

- Stage checkpoints A and B: architect inspects the current diff against
  this whitelist, the implementer's perimeter evidence, and the acceptance
  criteria. Checkpoint evidence is recorded below; checkpoints are not
  independent review.
- Lint/type checks run in the Stage 1 perimeter command above; Stage 2 is
  documentation-only and is covered by the agent-resource tests and the
  architect full-suite gate.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/HARPIA-REVIEW-FINDINGS-SUBMISSION-007/` workspaces
  without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Result recorded at activation on 2026-12-10 after the signed header was
written and before any implementer delegation. Available registered optional
gate IDs passed to Harpia MCP `select_gates`:
`qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`,
`design-reviewer`.

- Status: `selected`
- Answers: `qa-engineer: no`, `security-reviewer: no`,
  `mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: yes`
- Suggested gates: `mcp-specialist`, `design-reviewer`
- Unclear gates: none
- Operator confirmation required: false

All answers are definite, so the cycle launches with only the `yes` gates
(`mcp-specialist`, `design-reviewer`, subject to the availability check at
invocation) without another selection confirmation. A `pending` result would
have required manual handling; that outcome did not occur.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Architect advisory `harpia_review_findings` was
  called after consolidation with the 16 consolidated findings below (no
  participant mode; write-free advisory use only). Valid-shape call outcome:
  aggregate `human_review_required`; every finding
  `C007-MED-001`..`C007-INF-006` returned status `human_review_required`,
  alerts `[]`, diagnostics `["review_context_unavailable"]`, model
  `jev-1.14.0` with dimensions present but no alerts emitted under the
  existing confidence/diagnostic policy; `automatic_correction: false`,
  `automatic_promotion: false`.
- Finding-analysis limitations: A first advisory attempt returned
  per-position `finding_malformed`/`human_review_required` because the
  architect's structured objects initially omitted this MCP server's
  recognized `content` field; it was repeated once with `content` populated
  and superseded by the results above. The valid call still produced no
  alerts: all findings carry `review_context_unavailable`, so the advisory
  analysis is uncertain evidence only. It did not change any consolidated
  severity, correct any finding, create a participant report, or promote
  the task.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (Stage 1 instance retained for Stage 1
  append corrections; Stage 2 uses a new fresh instance of the same role).
- Independent reviewers: `reviewer` and `reviewer-2`, launched isolated only
  after both stages, both checkpoints, and the architect full-suite gate.
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer` (subject to availability check at launch).
- Ollaya gate answers: `qa-engineer: no`, `security-reviewer: no`,
  `mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: yes`
- Suggested gates: `mcp-specialist`, `design-reviewer`
- Operator confirmation for unclear results: not required (no `unclear`
  answers; selector returned `operator_confirmation_required: false`)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, final code review,
  and operator disposition, before promotion. Context reviewer may edit only
  `.harpia/context/**`.

## Worktree plan

Not parallelized. One task, sequential stages in the current checkout:
Stage 1 (mechanism) → architect checkpoint A (with same-instance append
corrections if needed) → Stage 2 (agent instructions, fresh instance) →
architect checkpoint B → architect full-suite gate → isolated independent
review (reviewer pair + selected gates) → operator disposition → final
context-reviewer handoff.

## Risks and open decisions

- No open operator decisions remain for this approved plan at activation.
- Residual implementation risks to verify, not assume: strict participant
  validation error shape; canonical hash definition over normalized findings;
  YAML front-matter round-trip for detailed text; closed MCP output schemas
  serving both advisory-full and participant-receipt payloads; symlink and
  concurrent-create behavior of the bounded writer; large-detail findings
  exceeding decider analysis budgets (persisted in body with diagnostics,
  never truncated silently).
- Downstream note: removing expected participants changes card 009's
  completeness premise; that card must redefine its completeness check when
  activated. This task does not implement promotion or completeness.
- Declared `participant_id` is validated against the canonical registry and
  recorded as declared; it is not authentication, and Stage 2 instructions
  (not Harpia) are what direct intended reviewer/gate roles to submit.

## Completion evidence

### Stage 1 checkpoint A (architect, non-independent) — 2026-12-10

- Implementer instance A session: `ses_d9dfdb99dffeya5fPTtH2biVBc`
  (retained for any Stage 1 append corrections before freeze).
- Architect inspected the actual diff: only Stage 1 whitelist files changed
  (new `src/harpia/tasks/review_report.py`,
  `src/harpia/engine/use_cases/resume_findings.py`,
  `tests/test_resume_findings.py`, `tests/test_mcp_resume_findings.py`;
  modified engine/MCP review files and the two existing review test files).
  `scaffolding/writer.py` and `review_sources.py` untouched; no Stage 2,
  context, permission, or task-file edits by the implementer. One
  pre-existing over-long test name in `tests/test_review_findings.py` was
  shortened (name only; required for the declared ruff command to pass on
  the baseline).
- Implementer Stage 1 perimeter evidence reported and spot-checked by the
  architect against the changed code/tests:
  - `.venv/bin/python -m pytest -q tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_mcp_resume_findings.py tests/test_project_writer.py tests/test_project_origin.py`
    — exit 0, 78 passed.
  - `.venv/bin/python -m ruff check src/harpia/engine src/harpia/tasks src/harpia/scaffolding src/harpia/adapters/mcp tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py`
    — exit 0.
  - `.venv/bin/python -m mypy src/harpia/engine src/harpia/tasks src/harpia/scaffolding src/harpia/adapters/mcp`
    — exit 0.
  - `git diff --check` — exit 0 (also re-run clean by the architect at
    checkpoint).
  - Supplemental disclosed runs by the implementer:
    `tests/test_mcp_task_signing.py` exit 0 (4 passed) and ruff on
    `tests/test_mcp_resume_findings.py` exit 0. The complete repository
    suite was not run; it remains the architect-owned gate after Stage 2.
- Contract points verified in code/tests: strict all-or-nothing participant
  validation before decider calls/writes; deterministic front-matter
  projection with level ordering; closed `system_one_review` derivation;
  identical-retry receipt without reanalysis; divergent rejection;
  provider-unavailable persistence; front-matter-only resume over present
  participants with no missing-participant claim; advisory mode write-free.
- Recorded operationalizations/limitations accepted at checkpoint (not
  deviations requiring append): empty participant list rejected; a single
  string `references` value normalized like a one-item list; `finding_id`
  accepted as alias of `id` at the MCP boundary; participant validity is
  canonical-registry membership of the declared id (no exposure restriction
  and no authentication claim); a losing concurrent same-participant racer
  gets a sanitized write error instead of an identical receipt; resume
  fails closed on any malformed/unsafe `.md` report present.
- Checkpoint A result: **pass**. Stage 1 files are frozen. Any Stage 1
  contract defect discovered later reopens this checkpoint by append to the
  same retained instance before final review; Stage 2 must not document
  around a defect.

### Stage 2 checkpoint B (architect, non-independent) — 2026-12-10

- Implementer instance B session: `ses_d9df4e36cffeJG542IcrINE5cz`
  (fresh instance; Stage 1 instance A not continued).
- Architect inspected the actual diff: only the eight permitted Stage 2
  files changed under `libraries/agents/` (`reviewer.md`, `reviewer-2.md`,
  `qa-engineer.md`, `security-reviewer.md`, `mcp-specialist.md`,
  `database-reviewer.md`, `design-reviewer.md`, `architect.md`); Stage 1
  code/test diff unchanged from checkpoint A baseline; no context, task
  file, permission, materialization, skill, or test edits by instance B.
- Implementer Stage 2 perimeter evidence reported: first run of
  `.venv/bin/python -m pytest -q tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_mcp_resume_findings.py`
  exit 1 (1 failed, 141 passed; a line-wrapped level list broke a pinned
  reviewer-contract substring), then the same exact command re-run at
  exit 0 with 142 passed. `git diff --check` exit 0 (also re-run clean by
  the architect at checkpoint). No test was edited; the failure was fixed
  by re-wrapping instruction text only. Complete repository suite not run
  by the implementer.
- Contract points verified against frozen Stage 1 code/tests: exact
  mandatory field names and level enum in all reviewer/gate instructions;
  one complete batch call with declared `participant_id`; structured
  arguments only (never pasted JSON/Markdown); all-or-nothing correction
  and resubmission; first-submission-wins after receipt; no direct writes
  to report paths; no peer-report reads before own initial submission;
  empty-batch/no-findings outcome reported instead of submitted; architect
  `resume_findings` consumption (present participants only, front matter
  only, bodies on demand), level-ordered presentation with advisory-only
  System One triage buckets, and write-free advisory
  `harpia_review_findings` after consolidation. Stage 2 explicitly does
  not claim reviewer/gate permission narrowing (remaining card 008 work).
- Checkpoint B result: **pass**. No Stage 1 contract defect was found.
  Stage 1 and Stage 2 files are now frozen pending the architect
  full-suite gate.

### Architect full-suite hard gate — 2026-12-10

- State: Stage 1 and Stage 2 frozen after checkpoints A and B; no
  application/test changes after this run without invalidating the
  evidence below.
- Owner: architect (single run over the frozen final state).
- Exact command: `.venv/bin/python -m pytest -q`
- Exit code: 0
- Result: 1230 passed in 399.54s (0:06:39); no warnings reported in the
  `-q` output.
- Limitations: none known for this gate; this is the complete repository
  suite declared in Verification above. Reviewers/gates must use this
  recorded evidence and must not rerun repository suites unless the
  architect explicitly authorizes an exact command in this task.

Pending: operator disposition and, only after approval, context-reviewer
handoff. Final independent review is complete (see Deviation report below);
no post-suite application/test changes were made by reviewers/gates.

## Deviation report and operator disposition

Consolidated from the isolated final reports of `reviewer`, `reviewer-2`,
`mcp-specialist` (selected gate), and `design-reviewer` (selected gate).
Critical: none. High: none. Duplicates are consolidated under one identifier
with all source identifiers retained. Every disposition below is
**pending operator decision**; nothing has been corrected or promoted.

### Medium

#### C007-MED-001 — Signed-task definition asymmetry between submit and resume
- Sources: `REV007-M01`, `R2-007-MED-001` (confirmed duplicates).
- File/line: `src/harpia/engine/use_cases/review_findings.py:577-590`;
  `src/harpia/tasks/review_sources.py:66-84`;
  `src/harpia/engine/use_cases/resume_findings.py:58-64`;
  `src/harpia/tasks/gate_selection.py:89-91`.
- Violated criterion: exact identity / signed current task validation before
  analysis/writes; resume returns every present participant.
- Evidence: both reviewers' supplemental probes created a participant report
  on a loose/minimal header via submission, then resume failed closed with
  `ResumeFindingsError` on the same instance.
- Cause: submission reuses the loose advisory context loader; resume uses
  strict v2 signed-header validation. No shared signed-task definition.
- Impact: a hand-authored/legacy header can orphan a persisted report from
  resume (retry can still return `identical`); sanctioned `sign_task`
  headers are unaffected, bounding severity.
- Potential solution: validate strict v2 header in participant submission
  before decider calls/writes (shared helper/loader alignment), with paired
  loose-rejected-by-both and strict-passes-both tests. Decide separately
  whether advisory mode keeps baseline leniency.
- Disposition: pending operator — correct before promotion or explicitly
  accept as residual. Any code/test correction requires a new architect
  full-suite run over the corrected frozen state.

#### C007-MED-002 — Architect instructions omit `flagged` and merge disposition with triage
- Sources: `DR007-DES-001` (Medium), `REV007-L02` (Low),
  `R2-007-INF-001` (Informational) — consolidated at Medium because the
  violated Stage 2 criterion requires exact vocabulary and the architect is
  the sole operator presenter.
- File/line: `libraries/agents/architect.md:211-219`; frozen mapping
  `src/harpia/tasks/review_report.py:35-49`.
- Violated criterion: Stage 2 instructions exactly match frozen
  `system_one_review` vocabulary; disposition and triage are separate.
- Evidence: architect text lists `consistent`, `needs_attention`,
  `possibly_excessive`, `human_review_required` as one bucket list and never
  defines `flagged` (`alert_detected`); generated findings can carry
  `flagged` plus both triage tags simultaneously.
- Cause: Stage 2 summarized the bucket list without the full closed mapping.
- Impact: `flagged` findings are unexplained to the architect/or operator
  and dual-tagged findings may be forced into one bucket; raw
  `status`/`alerts` remain present, so the error is recoverable.
- Potential solution: documentation-only rewrite defining disposition
  (exactly one: `consistent`/`flagged`/`human_review_required`) separately
  from triage tags (zero or more: `needs_attention`/`possibly_excessive`).
- Disposition: pending operator — cheap prose correction or explicit accept.

#### C007-MED-003 — Multiline finding text breaks rendered body structure
- Sources: `DR007-DES-002` (Medium), `REV007-I02` (Informational observation).
- File/line: `src/harpia/tasks/review_report.py:367-392`, `:443`.
- Violated criterion: complete detailed report body remains legible and
  structured for on-demand operator reading; textual heading hierarchy.
- Evidence: design gate's synthetic render showed multiline `cause` detached
  from its bullet, multiline `evidence` creating spurious bullet/heading,
  and multiline `detail` creating a competing H1; front matter handled the
  same values correctly via YAML. Reviewer noted participant values can
  forge body headings/status-like lines in their own report.
- Cause: participant strings are interpolated inline after `- Label: `
  without indentation, escaping, or sub-block structure.
- Impact: content is preserved and machine resume is unaffected, but field
  attribution and Markdown outline degrade in the encouraged multiline case.
- Potential solution: indent continuation lines under their bullet or render
  long fields as labelled sub-blocks; add multiline rendering tests
  asserting intended hierarchy.
- Disposition: pending operator — correct before promotion or accept as
  presentation residual. Rendering correction requires a new architect
  full-suite run.

### Low

#### C007-LOW-001 — Mode-specific MCP output-schema requirements and compositional test gap
- Sources: `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-MCP-LOW-001`,
  `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-MCP-INF-002`, `REV007-L03`.
- File/line: `src/harpia/adapters/mcp/server.py:223-347`;
  `src/harpia/adapters/mcp/translator.py:586-650`;
  `tests/test_mcp_review_findings.py:188-235,312-317`.
- Violated criterion: closed output schemas for both modes; temporary-instance
  deterministic verification evidence.
- Evidence: union schema requires only common fields, so incomplete/hybrid
  payloads would validate prospectively (probed with a stub; unreachable via
  current engine); permanent participant MCP test stubs dispatch and no
  permanent test composes MCP participant submit → writer → resume, though
  reviewer/mcp supplemental probes composed it successfully.
- Cause: one union schema without `anyOf` mode discrimination; component
  test architecture.
- Impact: forward-looking schema-reliance and wiring-regression risk; no
  currently observable wrong payload.
- Potential solution: `anyOf` branches discriminated by `mode` with required
  advisory/receipt fields, negative client tests, and one permanent
  temporary-instance MCP participant→resume test.
- Disposition: pending operator — corrective append or recorded acceptance.

#### C007-LOW-002 — Direct-engine id/position normalization gaps
- Sources: `REV007-L01`, `R2-007-LOW-002`.
- File/line: `src/harpia/engine/use_cases/review_findings.py:480-495,535,657-660`;
  `src/harpia/tasks/review_report.py:563-565`.
- Violated criterion: strict participant contract rejects invalid submissions
  sanitized before decider calls/writes; resumable report shape.
- Evidence: probes with padded id raised raw `KeyError` after a decider call
  with no report; duplicate positions accepted/persisted; negative position
  accepted on submit then rejected by resume for a Harpia-written report.
  MCP translator path is unaffected (it strips ids, assigns positions).
- Cause: engine strips ids but maps results by original id; positions are
  not validated for uniqueness/non-negativity.
- Impact: direct typed-engine callers only; decider spend plus unsanitized
  crash or ambiguous ordering/self-unresumable report.
- Potential solution: normalize-or-reject padded ids, validate unique
  positions >= 0 before service construction, map results by normalized
  key/position, add engine regression tests.
- Disposition: pending operator — fix opportunistically with C007-MED-001 or
  accept as internal-API precondition residual.

#### C007-LOW-003 — Concurrent identical-submission loser gets write error after reanalysis
- Sources: `R2-007-LOW-001`; checkpoint-A operationalization.
- File/line: `src/harpia/engine/use_cases/review_findings.py:591-594,644-656,703-710`;
  `src/harpia/scaffolding/writer.py:278-280,300-305`.
- Violated criterion: identical canonical retry returns existing receipt
  without rewriting/reanalyzing; duplicates never overwrite.
- Evidence: simulated concurrent winner during loser's analysis: loser spent
  one decider call then got sanitized write error; winner intact; sequential
  retry afterward returned `identical` with zero calls.
- Cause: no-overwrite enforcement at write time with no post-error re-read.
- Impact: no integrity loss; duplicate analysis cost and no loser receipt;
  deterministic sequential recovery exists.
- Potential solution: on write-exists failure, re-parse target and return
  identical receipt (hash match) or divergent rejection, with deterministic
  race test.
- Disposition: pending operator — fix or accept recorded residual.

#### C007-LOW-004 — Stored-report parser accepts non-canonical front matter
- Sources: `R2-007-LOW-003`.
- File/line: `src/harpia/tasks/review_report.py:76-84,450-461,464-490,563-568`.
- Violated criterion: closed `system_one_review` mapping; fail-closed
  malformed stored-report handling.
- Evidence: mutation probe accepted duplicate positions/references, padded
  summary, invented alert under `consistent`, and empty diagnostic verbatim.
- Cause: parser does not enforce closed alert vocabulary/status coherence,
  position uniqueness, or trimmed/deduped canonical values.
- Impact: only tampered/corrupt/non-Harpia-written reports; resume could
  present incoherent metadata to the architect.
- Potential solution: enforce alerts subset of mapped types, non-blank
  diagnostics, unique positions, stripped texts/references, and
  status/alert coherence, or explicitly accept leniency under the
  declared/no-authentication local-trust model.
- Disposition: pending operator — tighten cheaply or accept residual.

#### C007-LOW-005 — Non-UTF-8 body blocks front-matter-only resume
- Sources: `R2-007-LOW-004`.
- File/line: `src/harpia/tasks/review_report.py:493-519`;
  `src/harpia/engine/use_cases/resume_findings.py:103-110`.
- Violated criterion: resume reads only front matter and never parses bodies.
- Evidence: invalid UTF-8 bytes appended immediately after a valid closing
  delimiter made `parse_report_front_matter` fail invalid front matter;
  repo corrupted-body tests use valid UTF-8 only.
- Cause: text-mode buffered iteration decodes beyond the delimiter before
  stopping; `UnicodeError` is mapped to invalid front matter.
- Impact: fail-safe direction; externally corrupted bodies block resume for
  all participants. Harpia-written bodies are always UTF-8.
- Potential solution: binary read of lines until closing delimiter, decoding
  only collected front-matter bytes, plus invalid-UTF-8 body test.
- Disposition: pending operator — fix or explicitly accept fail-closed
  corrupt-body behavior.

#### C007-LOW-006 — Body heading/grouping presentation weaknesses
- Sources: `DR007-DES-003`, `DR007-DES-004`.
- File/line: `src/harpia/tasks/review_report.py:371-375,393-441`.
- Violated criterion: textual hierarchy/grouping clarity for on-demand
  operator reading.
- Evidence: headings show only opaque finding id (level buried in first
  bullet; position sequence looks broken in outline scans); System One
  fields continue the reviewer bullet list with single-line JSON
  dimensions/tokens/timings.
- Cause: heading template lacks level; flat sequential body construction.
- Impact: operators cannot prioritize by severity at outline level and may
  misread advisory System One status as reviewer judgement.
- Potential solution: include level in headings (e.g. `Critical — <id>`) and
  group System One under a per-finding subheading with readable dimensions;
  bundle with any C007-MED-003 rendering correction.
- Disposition: pending operator — Low, non-blocking; fix opportunistically
  with rendering rework or accept.

#### C007-LOW-007 — Resume participant-major ordering relies on architect regrouping
- Sources: `DR007-DES-005` (mitigated Low).
- File/line: `src/harpia/engine/use_cases/resume_findings.py:159-165`;
  `src/harpia/adapters/mcp/translator.py:679-706`;
  `libraries/agents/architect.md:205-212`.
- Violated criterion: operator-facing severity-first presentation clarity.
- Evidence: resume returns participants alphabetically with level ordering
  only within participant (own test encodes `qa-engineer` Medium before
  `reviewer` Critical); architect instructions correctly require
  severity-first regrouping.
- Cause: payload groups by participant with no flattened view/counts.
- Impact: mitigated; only a consumer copying resume order directly could
  present Medium before Critical.
- Potential solution: accept mitigation, or optional future flattened
  severity-sorted view with participant attribution.
- Disposition: pending operator — recommend accept; not an acceptance
  violation under the per-participant reading.

### Informational

#### C007-INF-001 — MCP annotations/input structure are runtime-enforced only
- Sources: `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-MCP-INF-001`.
- File/line: `src/harpia/adapters/mcp/server.py:736-741,779-789`.
- Violated criterion: none identified.
- Evidence: `list_tools` probe showed `annotations=None` for both tools and
  unconstrained `findings` items; mandatory participant fields and write
  behavior are enforced by description plus runtime translator (probed).
- Cause: codebase-wide absence of tool annotations; `list[object]` preserves
  advisory flexibility.
- Impact: schema-only hosts get no read-only/write hint distinction; runtime
  guarantees unaffected.
- Potential solution: optional future annotations and typed participant
  input schema if compatible with advisory flexibility.
- Disposition: pending operator — accept observation.

#### C007-INF-002 — Unbounded line lengths in rendered reports
- Sources: `DR007-DES-006`.
- File/line: `src/harpia/tasks/review_report.py:350-356,439`.
- Violated criterion: none explicit.
- Evidence: YAML width disables wrapping; body dimensions JSON is
  single-line; synthetic lines exceeded 600 characters.
- Cause: `width=1_000_000` and compact `json.dumps`.
- Impact: horizontal scrolling in raw-source reading only.
- Potential solution: optional moderate YAML width verified by round-trip
  tests and pretty JSON if rendering is reworked.
- Disposition: pending operator — accept unless touched by rendering rework.

#### C007-INF-003 — Checkpoint-A operationalizations verified as accepted limitations
- Sources: `REV007-I01`, `R2-007-INF-002`.
- File/line: `.harpia/tasks/current.md` checkpoint A;
  `src/harpia/engine/use_cases/review_findings.py:468-477,542-564,703-710`;
  `src/harpia/adapters/mcp/translator.py:396-421,442-453`;
  `src/harpia/engine/use_cases/resume_findings.py:132-146`.
- Violated criterion: none against approved decisions as operationalized.
- Evidence: empty batches rejected (no-findings participant absent from
  resume); single-string references and `finding_id` alias normalized; any
  canonical registry id accepted as declared participant with no
  authentication claim; resume fails closed on malformed/unsafe reports;
  Stage 2 discloses permission narrowing remains card 008.
- Cause: deliberate recorded operationalizations of under-specified edges.
- Impact: bounded usability/availability trade-offs with first-submission-wins
  and zero-overwrite safety preserved (race-specific receipt gap is tracked
  separately as C007-LOW-003).
- Potential solution: none required for this task.
- Disposition: pending operator — accept as recorded residuals.

#### C007-INF-004 — Advisory `mode` discriminator and stale pre-handoff context
- Sources: `REV007-I03`.
- File/line: `src/harpia/adapters/mcp/translator.py:610-650`;
  `src/harpia/adapters/mcp/server.py:226,340-347`;
  `.harpia/context/current_state.md` finding-review section.
- Violated criterion: none confirmed as promotion blocker.
- Evidence: advisory payloads now include `"mode": "advisory"` (pinned by
  test) for the combined schema; maintained context still describes
  persistence as unimplemented, as expected before context-reviewer handoff
  (implementers were prohibited from editing context).
- Cause: intentional contract evolution; sequenced context maintenance.
- Impact: old-schema consumers must adopt the new schema; context is not
  current for card 007 until the scheduled handoff.
- Potential solution: none for Stages 1–2; complete context-reviewer pass
  after operator approval disposition.
- Disposition: pending operator — accept/document; do not treat stale
  pre-handoff context as an implementer deviation.

#### C007-INF-005 — Duplicated strict validation layers may drift
- Sources: `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-MCP-INF-003`.
- File/line: `src/harpia/adapters/mcp/translator.py:412-495`;
  `src/harpia/engine/use_cases/review_findings.py:446-539`.
- Violated criterion: none; both layers are by design.
- Evidence: concordant mandatory/level/reference/duplicate enforcement with
  sanitized errors at both layers in probes and tests.
- Cause: defense-in-depth validation at translation and engine boundaries.
- Impact: maintenance drift risk only if one layer changes without the other.
- Potential solution: optional shared mandatory-field constants or one
  parametrized case table in a future cycle.
- Disposition: pending operator — accept observation.

#### C007-INF-006 — Sanitized errors echo caller-supplied extra field names
- Sources: `R2-007-INF-003`.
- File/line: `src/harpia/adapters/mcp/translator.py:373-381,476-484`;
  `src/harpia/engine/use_cases/review_findings.py:457-465,485-488`.
- Violated criterion: errors name position/field without echoing content
  (values were never echoed).
- Evidence: probe with a non-JSON extra value reflected only the caller key
  name (<=64 chars) as the invalid field; no secret value/provider detail
  appeared.
- Cause: extra-field failures report the offending key name.
- Impact: nominal; the caller sees back only its own field name.
- Potential solution: optional hardening to report extra-key failures as
  `record`.
- Disposition: pending operator — accept observation.

### Operator disposition

Pending. Options when the operator decides:

1. **Approve** the task as-is, accepting the findings above as residuals
   (record which identifiers are accepted), after which the architect runs
   the final context-reviewer handoff and reviews its diff before promotion.
2. **Approve with accepted residual findings** explicitly enumerated,
   with the same context-reviewer handoff before promotion.
3. **Request a corrective cycle** for enumerated identifiers; per canonical
   flow the architect then deprecates this task (preserving this report),
   opens a new correction-only task, and reruns implementation/review for
   that scope only. Any correction invalidates the recorded full-suite
   evidence and requires a new architect-owned full-suite run before the
   corrected review.

No automatic correction or promotion has occurred.

## Deprecation and corrective replacement — 2026-12-10

- Status: **deprecated** by explicit operator decision after the final
  independent review. This file is archived verbatim (signed header/body
  unchanged apart from this lifecycle section) at
  `.harpia/tasks/past/2026-12-10-HARPIA-REVIEW-FINDINGS-SUBMISSION-007.md`.
- Replacement task: `HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001`
  (new correction-only task; this original task is not edited further).
- Accepted for correction: `C007-MED-001`, `C007-MED-002`, `C007-MED-003`,
  `C007-LOW-001`, `C007-LOW-002`, `C007-LOW-004`, `C007-LOW-005`,
  `C007-LOW-006`.
- Accepted residuals (not in corrective scope): `C007-LOW-003`,
  `C007-LOW-007`, `C007-INF-001`, `C007-INF-002`, `C007-INF-003`,
  `C007-INF-004`, `C007-INF-005`, `C007-INF-006`.
- The recorded full-suite evidence above applies to the archived frozen
  state only and is invalidated for any corrected state until the architect
  reruns the complete suite over that new frozen state.
- Reviewer model note: the final review of this original task was launched
  without explicit model selection and therefore did not verify the
  materialized reviewer models (`mimo` / `gpt`); that limitation is recorded
  here, not represented as cross-family evidence. The corrective task's
  final reviewer pair will be launched with explicitly resolved distinct
  models.
