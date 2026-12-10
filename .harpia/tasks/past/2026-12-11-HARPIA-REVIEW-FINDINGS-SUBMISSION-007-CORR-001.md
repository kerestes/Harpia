---
signature_version: 2
task_id: HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001
kind: corrective
status: promoted
date: '2026-12-10'
module: review-findings
objective: Correct accepted findings C007-MED-001, C007-MED-002, C007-MED-003, C007-LOW-001,
  C007-LOW-002, C007-LOW-004, C007-LOW-005 and C007-LOW-006 from HARPIA-REVIEW-FINDINGS-SUBMISSION-007.
scope_summary: 'Correction only: signed-header symmetry, architect vocabulary, report
  rendering and parser hardening, MCP schema and compositional test, engine id and
  position guards.'
keywords:
- corrective
- mcp-schema
- resume-findings
- review-findings
- system-one-review
origin_task: HARPIA-REVIEW-FINDINGS-SUBMISSION-007
replacement_task: null
accepted_findings:
- c007-low-001
- c007-low-002
- c007-low-004
- c007-low-005
- c007-low-006
- c007-med-001
- c007-med-002
- c007-med-003
result_summary: Corrective scope completed and operator-approved with CORR-LOW-001..007
  and CORR-INF-001..002 accepted as residuals.
verification_summary: Implementer perimeter 133 passed; architect full suite .venv/bin/python
  -m pytest -q exit 0, 1239 passed in 407.10s; ruff/mypy/diff-check passed; correction-scope
  final review complete.
source_path: .harpia/tasks/past/2026-12-10-HARPIA-REVIEW-FINDINGS-SUBMISSION-007.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: Operator reviewed the consolidated deviation report for
  `HARPIA-REVIEW-FINDINGS-SUBMISSION-007` on 2026-12-10 and explicitly
  accepted a corrective cycle for the correction scope below. All Medium
  findings must be corrected; the listed Low findings are also accepted for
  correction. The remaining Low/Informational findings are accepted
  residuals and are out of scope.
- Origin task: `HARPIA-REVIEW-FINDINGS-SUBMISSION-007`, deprecated and
  archived verbatim at
  `.harpia/tasks/past/2026-12-10-HARPIA-REVIEW-FINDINGS-SUBMISSION-007.md`
  (full deviation report and evidence preserved there; not edited further).
- Replacement task: this task replaces the deprecated origin task for the
  correction scope only.

## Objective

Correct only the accepted findings from the origin task's final independent
review, preserving all other behavior and accepted residuals, then prove the
corrected frozen state with perimeter tests, one architect-owned complete
suite run, and a final correction-scope review using explicitly resolved
distinct reviewer models.

## Context and approved decisions

- Origin task evidence: Stage 1/Stage 2 checkpoints passed; architect
  full-suite gate on the origin frozen state was
  `.venv/bin/python -m pytest -q` exit 0, 1230 passed in 399.54s. That
  evidence applies to the archived origin state only and is invalidated for
  the corrected state until rerun over the new frozen state.
- Consolidated findings accepted for correction:
  `C007-MED-001`, `C007-MED-002`, `C007-MED-003`, `C007-LOW-001`,
  `C007-LOW-002`, `C007-LOW-004`, `C007-LOW-005`, `C007-LOW-006`.
- Accepted residuals, out of scope and unchanged by this task:
  `C007-LOW-003`, `C007-LOW-007`, `C007-INF-001`, `C007-INF-002`,
  `C007-INF-003`, `C007-INF-004`, `C007-INF-005`, `C007-INF-006`.
- Reviewer model requirement (operator-identified): the origin final review
  was launched without explicit model selection, so it did not use the
  materialized reviewer models and no cross-family diversity is claimed for
  it. For this corrective task's final review, the architect must resolve
  each reviewer's model from its materialized native definition and pass it
  explicitly at launch: `reviewer` materializes
  `mimo/mimo-V2.6-pro` (catalog id `mimo/mimo-v2.6-pro`, MiMo) and
  `reviewer-2` materializes `openai/gpt-5.6-luna` (OpenAI). If either model
  is unavailable at launch, disclose that limitation instead of claiming
  cross-family review.

## Scope and non-goals

### Included corrections

- **C007-MED-001 — Signed-header symmetry.** Participant submission must
  validate the strict version-2 signed current task header for the exact
  resolved instance before decider calls or writes (same definition resume
  uses), deriving `task_id` through that validated header while still
  loading review criteria context. A loose/minimal header must reject the
  participant submission sanitized with zero decider calls and zero writes;
  a sanctioned `sign_task` header passes both operations. Advisory mode
  keeps its pre-existing baseline behavior unless strictly required by the
  shared helper; do not broaden advisory changes.
- **C007-MED-002 — Architect vocabulary.** In `libraries/agents/architect.md`
  only, define System One disposition (exactly one of `consistent`,
  `flagged`, `human_review_required`) separately from triage tags (zero or
  more of `needs_attention`, `possibly_excessive`), explicitly naming
  `flagged` = `alert_detected`, and state that both are presented without
  merging them into severity.
- **C007-MED-003 — Multiline-safe body rendering.** Rendered report body
  must preserve field attribution and intended heading hierarchy for
  multiline participant text: indent continuation lines under their field
  bullet or use equivalent labelled sub-blocks, and prevent participant
  text from creating spurious headings/list structure outside the intended
  hierarchy. Front matter remains authoritative and unchanged in shape.
- **C007-LOW-001 — MCP schema precision + compositional test.** Encode
  mode-specific required fields in the `harpia_review_findings` output
  schema (closed branches discriminated by `mode`: advisory requires its
  full payload fields; participant requires non-null receipt fields), and
  add one permanent temporary-instance MCP test that composes participant
  submission through the real MCP client/dispatcher/writer followed by
  `resume_findings`. No payload shape change beyond schema enforcement.
- **C007-LOW-002 — Engine id/position guards.** In participant validation,
  reject (sanitized, before service construction/decider calls) findings
  whose id is not already normalized, whose position is negative, or whose
  position duplicates another finding's; map analysis results by a
  normalized key that cannot `KeyError`. MCP translator path behavior is
  unchanged (it assigns stripped ids and enumerate positions).
- **C007-LOW-004 — Stored-report parser strictness.** `resume_findings`
  parsing must fail closed on non-canonical front matter: alert types
  limited to the closed mapped vocabulary, status/alert coherence
  consistent with generated reports, unique positions, trimmed non-blank
  texts, stripped/deduped non-blank references, and non-blank diagnostics.
  Harpia-generated reports must continue to parse and resume.
- **C007-LOW-005 — Binary front-matter-only reading.** Stored-report parsing
  must read only front-matter bytes/lines until the closing delimiter and
  decode only that collected front matter, so an invalid-UTF-8 body cannot
  block resume. Add a regression test with an invalid-UTF-8 body.
- **C007-LOW-006 — Body presentation grouping.** Finding headings include
  the level (single-line safe rendering of the id), and each finding's
  System One evidence is grouped under its own subheading with readable
  dimensions instead of one flat bullet/JSON continuation. Bundle with the
  C007-MED-003 rendering rework; do not change front-matter shape.

### Excluded

- Accepted residuals listed above, including concurrent-loser receipt
  behavior (LOW-003) and participant-major resume ordering (LOW-007).
- Any new feature, session/expected-participant logic, permission or
  materialization change, context edit, database, sibling aggregation, or
  severity/System One semantic change.
- Editing the archived origin task, other agent files, skills, or the
  bounded writer.

## Permitted files

- `src/harpia/engine/use_cases/review_findings.py`
- `src/harpia/engine/use_cases/resume_findings.py` (only if parser/resume
  alignment strictly requires it)
- `src/harpia/tasks/review_report.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py` (only if the LOW-001 schema/payload
  alignment strictly requires it; no behavior change beyond enforcement)
- `libraries/agents/architect.md` (C007-MED-002 only)
- `tests/test_review_findings.py`, `tests/test_mcp_review_findings.py`,
  `tests/test_resume_findings.py`, `tests/test_mcp_resume_findings.py`

Prohibited: `.harpia/context/**`, other `libraries/agents/*.md`, skills,
`scaffolding/writer.py` edits, permissions/materialization, and the archived
origin task. Implementers do not edit this task file; the architect records
evidence/appends in the body.

## Acceptance criteria

- [ ] C007-MED-001: loose/minimal header rejects participant submission
  before decider calls/writes; strict signed v2 header submits and resumes;
  advisory behavior otherwise unchanged.
- [ ] C007-MED-002: `architect.md` defines `flagged` and separates disposition
  from triage exactly as in the frozen `system_one_review` mapping.
- [ ] C007-MED-003 + C007-LOW-006: multiline summary/cause/impact/evidence/
  detail/solution render without spurious headings/list structure or lost
  field attribution; headings show level; System One evidence is grouped
  under a per-finding subheading; front matter round-trips unchanged.
- [ ] C007-LOW-001: output schema rejects incomplete/hybrid advisory and
  participant payloads at schema level (negative tests), accepts both valid
  shapes, and a permanent MCP participant→resume composition test passes on
  a temporary instance.
- [ ] C007-LOW-002: padded id, duplicate position, and negative position
  reject sanitized before decider construction with zero writes; valid
  direct-engine submissions persist and resume.
- [ ] C007-LOW-004: mutated front matter (invented alert, incoherent
  status/alerts, duplicate positions/references, untrimmed/blank texts or
  diagnostics) fails resume closed; generated reports still resume.
- [ ] C007-LOW-005: valid front matter with invalid-UTF-8 body resumes from
  front matter only.
- [ ] Accepted residuals behave exactly as before (no scope leakage), and
  no file outside the whitelist changes.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_mcp_resume_findings.py tests/test_agent_registry.py tests/test_agent_materialization.py
.venv/bin/python -m ruff check src/harpia/engine src/harpia/tasks src/harpia/adapters/mcp tests/test_review_findings.py tests/test_mcp_review_findings.py tests/test_resume_findings.py
.venv/bin/python -m mypy src/harpia/engine src/harpia/tasks src/harpia/scaffolding src/harpia/adapters/mcp
git diff --check
```

Expected: all pass on temporary instances with deterministic fakes.

### Architect full-suite gate

- Command: `.venv/bin/python -m pytest -q`
- Owner: architect, once over the corrected frozen state after implementer
  perimeter evidence passes and before final correction reviewers/gates.
  Record exact command, exit code, warnings, duration if available, and
  limitations below. Any later application/test change invalidates it and
  requires a new architect full-suite run over the new frozen state.

### Post-suite boundary

- Reviewers/gates do not rerun repository suites unless the architect
  explicitly authorizes the exact command in this task. Supplemental custom
  tests only in isolated
  `/tmp/opencode/HARPIA-REVIEW-FINDINGS-SUBMISSION-007-CORR-001/` workspaces.

## Optional gate selection

Result recorded at activation on 2026-12-10 before implementer delegation.
Available registered optional gate IDs passed: `qa-engineer`,
`security-reviewer`, `mcp-specialist`, `database-reviewer`,
`design-reviewer`.

- Status: `selected`
- Answers: `qa-engineer: yes`, `security-reviewer: yes`,
  `mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: no`
- Suggested gates: `qa-engineer`, `security-reviewer`, `mcp-specialist`
- Unclear gates: none
- Operator confirmation required: false
- Resolved identity disclosed: family/instance/resolved root for this exact
  checkout (see selector receipt in architect transcript).

All answers are definite, so launch uses only the `yes` gates above (subject
to availability check at invocation) without another selection confirmation.

Activation note: the first `select_gates` attempt after the `harpia update`
swap failed generically in the still-running pre-update MCP server process
(see card 012); after the operator reloaded OpenCode and the MCP server
respawned from the updated managed root, this retry succeeded. The stale
process failure itself is tracked in future card 012, not fixed here.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Architect advisory `harpia_review_findings`
  (mode `advisory`, no participant, write-free) was called after correction
  review consolidation with consolidated findings `CORR-LOW-001`..
  `CORR-LOW-007` and `CORR-INF-001`/`CORR-INF-002`. Aggregate outcome:
  `human_review_required`; every finding returned status
  `human_review_required`, alerts `[]`, diagnostics
  `["review_context_unavailable"]`, model `jev-1.14.0`, with dimensions
  present but no alerts emitted under the existing policy;
  `automatic_correction: false`, `automatic_promotion: false`.
- Finding-analysis limitations: The advisory outcome is uncertain evidence
  only (expanded-context diagnostic on every finding) and changed no
  consolidated severity or disposition. It created no participant report.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (fresh correction instance).
- Independent reviewers: `reviewer` and `reviewer-2` for correction scope
  only, launched isolated after the architect full-suite gate with explicit
  models resolved from materialized definitions (`reviewer` → MiMo,
  `reviewer-2` → OpenAI GPT per Context section; disclose if unavailable).
- Optional gates: `qa-engineer: yes`, `security-reviewer: yes`,
  `mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: no`
  (definite `selected`; no operator launch confirmation required, subject
  to availability check at invocation).
- Context reviewer: required only after correction review, operator
  disposition, and before promotion; may edit only `.harpia/context/**`.

## Worktree plan

Not parallelized. Correction-only scope in the current checkout, sequential:
implement → architect full-suite gate → isolated correction-scope review →
operator disposition → (only on approval) context-reviewer handoff.

## Risks and open decisions

- No open operator decisions for the correction scope above.
- Main risks: strict-header validation accidentally broadening advisory
  behavior; FastMCP handling of `anyOf` output-schema branches; parser
  tightening rejecting a legitimately generated report shape; rendering
  changes breaking pinned body substrings in tests. Each is covered by a
  named regression/perimeter test expectation above.
- Accepted residuals remain accepted; do not fix them opportunistically in
  this task.

## Completion evidence

### Correction checkpoint (architect, non-independent) — 2026-12-11

- Implementer session: `ses_d9dd303dcffed27QKrj4oL4nLF` (fresh correction
  instance; no commit/push; complete suite not run by implementer).
- Architect inspected the corrective diff against the whitelist: only
  `review_findings.py`, `review_report.py`, `adapters/mcp/server.py`,
  `libraries/agents/architect.md`, and the three permitted test files
  changed this session; `resume_findings.py`/`translator.py` untouched;
  archived origin task and context untouched.
- Implementer perimeter evidence reported: TDD RED 9 failed/2 passed on the
  new/updated focused tests, GREEN 11 passed; exact declared perimeter
  command exit 0 with 133 passed (99.52s pre-refactor, re-run 100.58s after
  refactor); ruff first exit 1 (5 style errors) then final exit 0;
  mypy first exit 1 (2 arg-type errors) then final exit 0 over 28 files;
  `git diff --check` exit 0.
- Contract points spot-verified by the architect in code/tests: strict
  signed-header validation in participant submission before decider/writes
  with advisory loose behavior pinned unchanged; architect disposition/
  triage separation; multiline-safe grouped rendering with level headings;
  closed `anyOf` mode schemas plus a permanent MCP participant→resume
  composition test (dispatch not stubbed); engine id/position guards before
  service construction; parser closed-alert/coherence/unique/trimmed
  invariants; binary front-matter-only parsing. Accepted residuals
  LOW-003/LOW-007/INF-* remain unchanged by design.
- Checkpoint result: **pass**. Corrected files are frozen pending the
  architect full-suite gate below; any later application/test change
  invalidates that evidence and requires a new architect full-suite run.

### Architect full-suite hard gate (corrected state) — 2026-12-11

- State: corrective scope frozen after the correction checkpoint above; no
  application/test changes after this run without invalidating the evidence.
- Owner: architect (single run over the corrected frozen state).
- Exact command: `.venv/bin/python -m pytest -q`
- Exit code: 0
- Result: 1239 passed in 407.10s (0:06:47); no warnings reported in the
  `-q` output.
- Limitations: this replaces the origin task's suite evidence for the
  corrected state only; accepted residuals were not changed. Reviewers/
  gates must use this recorded evidence and must not rerun repository
  suites unless the architect explicitly authorizes an exact command here.

Correction-scope final review is complete (see Deviation report below):
all eight accepted corrections verified behaviorally by the five isolated
reports; no Critical/High/Medium correction defects remain. Operator
disposition (2026-12-11): **approved with accepted residuals**
`CORR-LOW-001`..`CORR-LOW-007` and `CORR-INF-001`..`CORR-INF-002`. Final
context handoff: context-reviewer updated only `.harpia/context/**`
(5 files) from verified final code/tests; architect reviewed that diff
(stat/check and targeted claim checks) before promotion. This task is
promoted and archived; its full-suite evidence remains the corrected-state
run above (context-only handoff edits after that run are the canonical
final step, not application/test changes).
Reviewer model launch record: `reviewer` was launched with explicit model
parameter `mimo/mimo-v2.6-pro` (harness-declared requested assignment; not
independently attested) and `reviewer-2` with `openai/gpt-5.6-luna`
(requested assignment; actual-model attestation unavailable in its session
metadata). Selected gates `qa-engineer`, `security-reviewer`, and
`mcp-specialist` also reviewed the correction scope in parallel; no peer
report was read by any participant before its initial submission.

## Deviation report and operator disposition

Consolidated from isolated correction-scope reports by `reviewer` (MiMo
requested), `reviewer-2` (GPT requested), `qa-engineer`,
`security-reviewer`, and `mcp-specialist`. Critical/High/Medium: none.
All dispositions below are **pending operator decision**; nothing further
has been corrected or promoted.

### Low

#### CORR-LOW-001 — Blank continuation lines detach from their field bullet
- Sources: `reviewer-2` (GPT).
- File/line: `src/harpia/tasks/review_report.py:337-353`.
- Violated criterion: C007-MED-003/C007-LOW-006 — multiline text including
  blank lines must preserve field attribution and hierarchy.
- Evidence: probe rendering `cause="first\n\n- list\n```"` emits an
  unindented blank line, terminating the bullet before later lines.
- Cause: `_field_lines()` appends `""` for blank continuations.
- Impact: paragraph-broken participant fields lose reliable attribution in
  the rendered body; other escaping verified working.
- Potential solution: emit indented blank continuation lines (or labelled
  sub-block rendering) with `\n\n` regression coverage.
- Disposition: pending operator — cheap rendering fix or explicit residual.

#### CORR-LOW-002 — Participant HTML/thematic-break text can forge body headings
- Sources: `security-reviewer` (`SEC-CORR007-LOW-001`).
- File/line: `src/harpia/tasks/review_report.py:318,327-366`.
- Violated criterion: C007-MED-003 — no spurious headings/list structure
  outside the intended hierarchy.
- Evidence: probe summary `<h1>Forged heading</h1>` / `<script>…` rendered
  unescaped in HTML-block position; first-line `<h2>System One evidence</h2>`
  renders inline as a heading; continuation `___` renders as thematic break.
- Cause: structural escaping excludes `<` and `_`; first lines are raw.
- Impact: bounded to the participant's own report in HTML-rendering viewers
  (forged visual headings); front matter/resume unaffected; script execution
  requires an unsafe raw-HTML viewer and is not claimed.
- Potential solution: escape `<` in all rendered participant text (first
  lines and continuations) and add `_` to structural starts; regression
  cases for `<h1>`, `<script>`, `___`.
- Disposition: pending operator — cheap contained fix or explicit residual.

#### CORR-LOW-003 — Provider-controlled dimension labels can inject column-0 headings
- Sources: `SEC-CORR007-LOW-002`, `CORR-REV-001` (confirmed duplicates).
- File/line: `src/harpia/tasks/review_report.py:483-502` (readable dimension
  lines); reachable via arbitrary non-blank probability keys in
  `src/harpia/decider/jev_client.py:362-370` and
  `ollaya_client.py:94-102`.
- Violated criterion: C007-MED-003/C007-LOW-006 body hierarchy/attribution.
- Evidence: both probes rendered a newline-bearing probability label as
  literal column-0 `# Forged heading…` lines, one per dimension, through the
  full engine path; status correctly degraded to `human_review_required`.
- Cause: the LOW-006 readable-dimension rework interpolates provider
  `choice`/probability keys raw (pre-correction `json.dumps` escaped
  newlines); model name already gets single-line treatment.
- Impact: requires malicious/compromised configured provider or provider
  labels steered via finding text; body structure only.
- Potential solution: single-line-collapse (or escape) dimension
  name/choice/probability keys at render time; optionally restrict keys to
  option IDs; add newline-label regression test.
- Disposition: pending operator — render-side fix is a few lines, or accept
  with provider-trust rationale recorded.

#### CORR-LOW-004 — Multiline-rendering test would pass a no-escape defective variant
- Sources: `qa-engineer` (`QA-CORR-001`).
- File/line: `tests/test_review_findings.py:1201-1216`;
  `src/harpia/tasks/review_report.py:327-353`.
- Violated criterion: C007-MED-003 regression evidence.
- Evidence: QA removed backslash escapes from rendered output and the
  permanent assertions still passed, while Markdown parsing then yielded
  spurious headings; current escaped body parses to only intended headings.
- Cause: assertions check indentation/column-0 markers, not escaping.
- Impact: future escape regression could return while suite stays green;
  no current behavior defect.
- Potential solution: assert exact escaped continuation lines or parse
  body headings with a Markdown parser in the existing test.
- Disposition: pending operator — test-only strengthening or residual.

#### CORR-LOW-005 — Guard tests do not observe decider construction timing
- Sources: `qa-engineer` (`QA-CORR-002`).
- File/line: `tests/test_review_findings.py:1063-1158`;
  `src/harpia/engine/use_cases/review_findings.py:620-628,693-705`.
- Violated criterion: C007-LOW-002/C007-MED-001 acceptance wording
  ("before decider construction").
- Evidence: tests inject a preconstructed fake and assert zero calls; QA's
  `_service` recorder probe confirmed current guards run with zero
  constructions on the production `service=None` path.
- Cause: `FakeClient.calls` observes `answer_many` only; no `_service` spy.
- Impact: a future reordering after construction would stay green; current
  ordering is correct.
- Potential solution: patch/record `_service` in guard tests and assert it
  was never called.
- Disposition: pending operator — test-only strengthening or residual.

#### CORR-LOW-006 — Parser mutation table omits several enforced invariants
- Sources: `qa-engineer` (`QA-CORR-003`).
- File/line: `tests/test_resume_findings.py:260-331`;
  `src/harpia/tasks/review_report.py:529-575,649-671`.
- Violated criterion: C007-LOW-004 regression evidence breadth.
- Evidence: QA probe verified current parser also rejects padded/blank
  references, negative positions, duplicate ids, disposition mismatch,
  valid-alert/empty-triage, duplicate alerts, and padded diagnostics, none
  with a permanent isolated case.
- Cause: representative mutation table rather than one case per invariant.
- Impact: deleting an individual parser check could stay green; generated
  reports unaffected today.
- Potential solution: extend mutation cases one invariant per case.
- Disposition: pending operator — test-only extension or residual.

#### CORR-LOW-007 — Strict-header task_id extraction duplicated across two modules
- Sources: `reviewer` (MiMo, `CORR-REV-002`).
- File/line: `src/harpia/engine/use_cases/review_findings.py:585-609` vs
  `src/harpia/engine/use_cases/resume_findings.py:58-86`.
- Violated criterion: C007-MED-001 symmetry guarantee as a maintenance
  invariant (behaviorally satisfied today).
- Evidence: identical 14-line extraction copied in both modules with
  divergent error types; probes confirm symmetric rejection today.
- Cause: correction aligned the loader but copied the helper.
- Impact: future one-sided edit could silently break submit/resume symmetry.
- Potential solution: extract one shared validated `task_id` helper (callers
  map their own error types) or a parametrized symmetry test table.
- Disposition: pending operator — optional cleanup or accept under the
  INF-005 duplication-drift family.

### Informational

#### CORR-INF-001 — Architect vocabulary correct but unpinned by tests
- Sources: `qa-engineer` (`QA-CORR-004`).
- File/line: `libraries/agents/architect.md:211-224`;
  `tests/test_architect_cycle_contract.py:33-93`.
- Violated criterion: none behaviorally (C007-MED-002 text verified correct).
- Evidence: no substring assertions pin `flagged`/disposition/triage
  separation in the architect contract test.
- Cause: MED-002 implemented as prose without a pinning test.
- Impact: future prose regression could drop `flagged` undetected.
- Potential solution: whitespace-normalized substring assertions in the
  architect contract test.
- Disposition: pending operator — accept or pin opportunistically.

#### CORR-INF-002 — Parser accepts duplicate YAML keys and impossible alert sets
- Sources: `security-reviewer` (`SEC-CORR007-INF-001`).
- File/line: `src/harpia/tasks/review_report.py:549-555,613`;
  same last-wins behavior in `src/harpia/tasks/gate_selection.py:89-91`.
- Violated criterion: partial — C007-LOW-004 fail-closed strictness for
  unenumerated shapes.
- Evidence: duplicate `participant_id`/`id` keys accepted (last wins, both
  operations derive the second header `task_id` symmetrically); a coherent
  seven-alert set including mutually exclusive proportionality alerts
  accepted (generated reports carry at most one alert per dimension).
- Cause: `yaml.safe_load` duplicate-key leniency; parser validates alert
  vocabulary/coherence but not generatable alert-set shape.
- Impact: requires local write access to stored report/header (canonical
  forgery equally possible under declared-identity local trust); marginal
  human-vs-parser differential only. No participant-reachable path.
- Potential solution: strict duplicate-key loader for stored reports (and
  separately the header loader); optionally bound alert sets to generatable
  combinations.
- Disposition: pending operator — accept as residual (recommended) or
  future hardening.

### Rejected observation (not a finding)

- `CORR-REV-003` (reviewer/MiMo): permanent tests do not drive an invalid
  payload through the real FastMCP Client to observe `anyOf` runtime
  enforcement. Rejected as a current defect because the `mcp-specialist`
  gate's supplemental Client probes did exactly that (valid shapes accepted;
  incomplete/hybrid/null and mode-swapped shapes rejected at runtime). The
  permanent-test boundary remains an evidence observation under
  CORR-LOW-004's family, not a separate deviation. `mcp-specialist` also
  recorded two no-action observations (FastMCP client-side error echo on a
  server-bug path; permanent negative schema tests are jsonschema-direct),
  both accepted without action at gate level.

### Operator disposition

**Approved with accepted residuals — 2026-12-11.** The operator approved
promotion of this corrective task, explicitly accepting `CORR-LOW-001`,
`CORR-LOW-002`, `CORR-LOW-003`, `CORR-LOW-004`, `CORR-LOW-005`,
`CORR-LOW-006`, `CORR-LOW-007`, `CORR-INF-001`, and `CORR-INF-002` as
residual findings (in addition to the origin task's accepted residuals).
No further corrective cycle was requested for this task. The final
context-reviewer handoff ran after this approval decision was communicated,
the architect reviewed its `.harpia/context/**` diff (5 files: stale
persistence/read-only and session claims removed; card 007/CORR-001 facts
and residuals recorded; sequence advanced past 007-CORR-001), and this task
is now promoted and archived below. Accepted residuals are recorded as
residuals, not as fixed.
