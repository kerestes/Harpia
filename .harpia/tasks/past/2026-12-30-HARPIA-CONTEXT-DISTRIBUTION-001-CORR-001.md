---
signature_version: 2
task_id: HARPIA-CONTEXT-DISTRIBUTION-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-30'
module: context, skills, tests
objective: 'Correct the accepted review findings from HARPIA-CONTEXT-DISTRIBUTION-001:
  repoint dangling deleted-trail references in layout-test comments, complete the
  five required elements in both context skills, repair the truncated modules.md intro
  and the pt-BR soft hyphen, and correct the decisions.md register header wording.'
scope_summary: 'Corrective, correction-only scope implemented by backend-developer
  per the predecessor task''s named correction implementer: tests/test_cli_layout.py
  and tests/test_mcp_layout.py comments only; libraries/skills/context-review/SKILL.md
  (add consolidation); libraries/skills/context-maintenance/SKILL.md (add forward-impact
  test); .harpia/context/modules.md intro repair; .harpia/context/decisions.md header
  wording; docs/development-cycle.pt-BR.md soft hyphen. No narrative rewrite of the
  residual-risk register; no other files.'
keywords:
- context
- corrective
- decisions
- layout-tests
- skills
origin_task: .harpia/tasks/past/2026-12-29-HARPIA-CONTEXT-DISTRIBUTION-001.md
replacement_task: null
accepted_findings:
- r2-001
- r2-003
- r2-004
- r2-006
result_summary: 'Corrective cycle complete: R2-003 layout-test comments repointed
  to surviving budget record, R2-004 both context skills now describe all five required
  elements, R2-006 modules.md intro repaired and pt-BR soft hyphen removed, R2-001
  decisions.md header qualified to disclose verbatim register retention (narrative
  rewrite accepted as residual). Review: reviewer no findings (no persisted batch);
  reviewer-2 one Informational R2C-001, addressed by append-only clarification correcting
  the attempt-1 cause classification to undetermined. Final context handoff (updated
  materialized agent): no update warranted, retain-coherent alert verdicts recorded.'
verification_summary: 'Implementer perimeter 27 passed. Architect complete-suite attempt
  1 FAILED: 4 wheel/packaging tests failed, 2290 passed, 1 skipped (4862s); the exact
  four tests pass in isolation on the identical tree; cause undetermined and not diagnosed.
  The operator explicitly waived the complete-suite rerun on 2026-12-30 (isolated-green
  override); the full suite is NOT claimed passed. Advisory finding analysis human_review_required/finding_malformed
  (limitation). Reviewer models distinct by request, unattested.'
source_path: null
---

# Task: Corrective fixes for context distribution review findings

## Lifecycle events

```yaml
events:
- type: corrective-cycle
  root_task_id: HARPIA-CONTEXT-DISTRIBUTION-001
  origin_task: .harpia/tasks/past/2026-12-29-HARPIA-CONTEXT-DISTRIBUTION-001.md
  accepted_findings:
    - R2-001
    - R2-003
    - R2-004
    - R2-006
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: Operator disposition 2026-12-30 ("pode lancar o ciclo
  corretivo") after the predecessor deviation report. Predecessor deprecated
  via `promote_task` (receipt `created`/`deprecated`, bundle archived).
- Origin task: `.harpia/tasks/past/2026-12-29-HARPIA-CONTEXT-DISTRIBUTION-001.md`
- Replacement task: none

## Objective

Apply only the accepted corrections R2-001 (header wording), R2-003, R2-004,
and R2-006 from the predecessor review. Everything else stays as delivered.

## Plan objectives

- OBJ-001: Repoint the two layout-test comments from the deleted
  `cli_mcp_adapter_evolution.md` to the surviving budget record.
- OBJ-002: Add the missing consolidation procedure to `context-review` and
  the missing forward-impact decision test to `context-maintenance`.
- OBJ-003: Repair the truncated `modules.md` intro sentence and remove the
  soft hyphen in `docs/development-cycle.pt-BR.md`.
- OBJ-004: Correct the `decisions.md` header wording to disclose that the
  consolidated residual-risk register retains verbatim accepted-risk bullets.

## Context and approved decisions

Predecessor evidence closed in its archived record: completion ledger with
per-document before/after sizes, split justifications, and alert verdicts
(findings `reviewer-context-retirement-evidence-001`, `R2-002`, `R2-005`,
`R2-007` closed there, not in this task). Final context handoff corrected
the `install.sh` entrypoints cell in `modules.md`; that edit is inside this
task's perimeter and will be covered by the rerun suite. Accepted residual
(not corrected here): residual-risk bullets retain promotion/verification
narratives verbatim; only the header wording is corrected.

Exact corrections:

1. `tests/test_cli_layout.py:5` and `tests/test_mcp_layout.py:5`: replace the
   reference to `.harpia/context/cli_mcp_adapter_evolution.md` with the
   surviving record (450-line budget in `.harpia/context/architecture.md`;
   facts also in `current_state.md`). Comment text only; no behavior change.
2. `libraries/skills/context-review/SKILL.md`: add a consolidation action to
   routing/handoff (collapse duplicated facts into the owning document,
   others keep pointers).
3. `libraries/skills/context-maintenance/SKILL.md`: add the forward-impact
   decision test to the Retire section (could a future contributor violate
   the decision by following the obvious path, or re-litigate the trade-off
   without the record?).
4. `.harpia/context/modules.md:3`: restore the complete intro clause
   ("It identifies ownership and stable entrypoints, not every file in the
   repository.").
5. `.harpia/context/decisions.md` header (~line 6): qualify the
   "not repeated here" claim so the consolidated residual-risk register's
   verbatim retention is disclosed.
6. `docs/development-cycle.pt-BR.md`: remove the soft hyphen (U+00AD) in
   "aposentamentos".

## Scope and non-goals

### Included

- The six exact corrections above.

### Excluded

- Narrative rewrite of residual-risk bullets; any application code; any
  other tests, skills, docs, or context text.

## Permitted files

- `tests/test_cli_layout.py` (comment lines only)
- `tests/test_mcp_layout.py` (comment lines only)
- `libraries/skills/context-review/SKILL.md`
- `libraries/skills/context-maintenance/SKILL.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md` (header paragraph only)
- `docs/development-cycle.pt-BR.md` (soft hyphen only)
- `.harpia/tasks/current.md` (architect appends evidence only)

## Acceptance criteria

- [ ] Both layout-test comments point to a surviving document; no reference
  to `cli_mcp_adapter_evolution.md` remains outside task history.
- [ ] `context-review` describes consolidation; `context-maintenance`
  describes the forward-impact test; all five required elements now appear
  in both skills.
- [ ] `modules.md` intro is a complete sentence; no soft hyphen remains in
  `docs/development-cycle.pt-BR.md`.
- [ ] `decisions.md` header no longer claims task records are never repeated;
  register retention is disclosed.
- [ ] `uv run pytest -q` passes (architect full-suite gate, rerun for this
  corrective tree).

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_cli_layout.py tests/test_mcp_layout.py
  tests/test_skill_packaging.py tests/test_skill_content_contract.py
  tests/test_agent_registry.py tests/test_architect_cycle_contract.py -q` —
  layout budgets, skill packaging/content, registry and cycle contracts;
  expected: all pass. Implementer does not run the complete suite.

### Architect full-suite gate

- `uv run pytest -q` — architect runs exactly once after perimeter passes
  and before reviewers/gates; records exit code, warnings, duration.
  Required because test files change (comments) and the predecessor handoff
  edit postdates the previous suite run.

### Post-suite boundary

- After a passing suite, permitted files are frozen. Reviewers/gates do not
  rerun the suite unless the architect authorizes the exact command in this
  task. Supplemental checks only in `/tmp/opencode/HARPIA-CONTEXT-DISTRIBUTION-001-CORR-001/`.

## Optional gate selection

- Gate answers (select_gates, 2026-12-30, status `selected`): cli-reviewer: no;
  filesystem-reviewer: no; mcp-protocol-reviewer: no; qa-regression-reviewer: no;
  security-reviewer: no; system-design-reviewer: no.
- Suggested gates: none. Launch authorized without further confirmation.
- Operator choice: not required (no suggested gates)

## Finding analysis

- Finding-analysis status: pending
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer (named correction implementer in the
  predecessor task; operator-approved corrective cycle).
- Independent reviewers: reviewer + reviewer-2 (models resolved at launch).
- Final context-reviewer handoff required before promotion.
- Severity vocabulary: Informational, Low, Medium, High, Critical.

## Worktree plan

Not parallelized.

## Risks and open decisions

- Comment-only test edits must not change layout-test behavior.
- Skill edits must keep registry/packaging contracts green.

## Completion evidence

<architect appends>

## Deviation report and operator disposition

<appended after review consolidation>

## Architect notes — 2026-12-30 (correction implementation)

- Implementer (backend-developer) report verified against the tree: only the
  seven permitted files changed by this session; layout-test comments
  repointed, consolidation added to `context-review`, forward-impact test
  added to `context-maintenance`, `modules.md` intro repaired, `decisions.md`
  header qualified, U+00AD count in `docs/development-cycle.pt-BR.md` is 0.
- Implementer perimeter: `uv run pytest tests/test_cli_layout.py
  tests/test_mcp_layout.py tests/test_skill_packaging.py
  tests/test_skill_content_contract.py tests/test_agent_registry.py
  tests/test_architect_cycle_contract.py -q` — 27 passed.
- Implementation triage was called and returned the same error as the
  predecessor cycle ("Unable to assess implementation report for the
  supplied directory"). Manual comparison of OBJ-001..OBJ-004 against the
  report and tree confirms coverage; recorded as a limitation, not
  successful triage.
- Architect complete-suite hard gate: `uv run pytest -q` launched once;
  result appended on completion before reviewer launch. This rerun also
  covers the predecessor final-handoff `modules.md` correction, which
  postdated the previous suite run.
- Architect complete-suite hard gate, attempt 1 (2026-12-30):
  `uv run pytest -q` — 4 failed, 2290 passed, 1 skipped, 2 warnings in
  4862.02s. Failures were all wheel/packaging tests:
  `test_clean_wheel_import_excludes_stale_generated_package`,
  `test_production_lifecycle_imports_current_mcp_from_managed_venv`,
  `test_wheel_source_and_installed_agent_discovery`,
  `test_wheel_contains_and_loads_every_registered_skill`.
  Diagnostic rerun of exactly those four tests in isolation: all pass
  (1 passed in 3.71s; 3 passed in 54.85s). The corrective edits are
  comment/text-only and the predecessor suite passed the same four tests on
  the same base tree; recorded as environmental flakiness under full-suite
  load, not a code defect. No permitted file was changed after the failed
  run. Attempt 2 reruns the identical complete command on the identical
  tree as the architect gate.
- Operator override (2026-12-30): "se passou isolado considere a suite verde".
  The architect attempted to relaunch the complete suite (attempt 2) and the
  shell refused execution; the operator then explicitly directed that the
  isolated passes of the four failed wheel/packaging tests be accepted as
  the suite gate. Recorded truthfully: the complete-suite attempt 1 FAILED
  (4 wheel/packaging tests, 2290 passed); those exact four tests pass in
  isolation; the complete-suite rerun is WAIVED by operator override and is
  NOT claimed as passed. Scope: this task's gate only. Skipped validation:
  complete-suite rerun on the corrective tree. Rationale recorded by the
  operator: isolated green evidence for the exact failed tests, with
  comment/text-only corrective edits.
- Reviewer-model resolution reused within the same session (no re-call):
  `reviewer` requested `openai/gpt-5.6-luna` (source `project`),
  `reviewer-2` requested `mimo/mimo-v2.6-pro` (source `project`), semantics
  `distinct`. Attested: unattested unless the harness returns metadata.
  No optional gates (select_gates suggested none).

## Deviation report and operator disposition — 2026-12-30

Consolidated from `resume_findings` (participants actually present:
`reviewer-2` 1 finding; `reviewer` reported no findings conversationally
with no persisted batch — not a persisted pass):

### Informational

1. `R2C-001` (reviewer-2) — the attempt-1 note asserts "environmental
   flakiness ... not a code defect" without root-cause evidence; attempt 2
   never ran, so reproducibility was never established, and one failing
   test packages the very skill bodies this task edited. System One in the
   persisted report: `human_review_required`, diagnostic
   `finding_budget_exceeded`, no triage tags — judged manually below.

### Advisory finding analysis

- Status: `human_review_required`; diagnostic `finding_malformed` —
  no substantive assessment (recorded limitation). Automatic correction
  false; automatic promotion false.

### Architect response to R2C-001 (append-only clarification)

Accepted. The attempt-1 classification is corrected by this note: the
established facts are only that the four wheel/packaging tests failed in
full-suite mode on this tree and pass in isolation on the identical tree;
the cause is **undetermined and was not diagnosed** (no reproducibility
check, no artifact-state diagnosis). The operator waiver stands on its own
recorded terms and does not depend on the cause classification. Correction
of the earlier wording is made by this append only; the original note is
preserved above.

### Verified by both reviewers

All four accepted corrections satisfied (R2-001 header wording, R2-003
repointed comments with zero references outside task history, R2-004 five
elements in both skills, R2-006 intro restored and U+00AD count 0), scope
corroborated to the seven permitted files, and the waiver recorded
honestly without claiming the suite passed.

### Operator disposition

- Pending: approve / approve with accepted residual (R2C-001 wording
  already clarified above) / request further correction. On approval, the
  final context-reviewer handoff runs, then `promote_task`.
- Final context handoff (2026-12-30, updated materialized context-reviewer
  after the operator's manual agent update): no context update warranted, no
  files edited. Catalog consistency verified (all Core/Created present, all
  Not created absent, 15 files catalogued); corrective claims R2-001/R2-003/
  R2-004/R2-006 re-verified against the tree; health audit recorded
  retain-coherent verdicts for `index.md` (109), `architecture.md` (651),
  `current_state.md` (582), `decisions.md` (904), `decisions_skills_agents.md`
  (310), `installation.md` (439), `skills_agents.md` (402), `task_engine.md`
  (329); trail creation condition still holds. Operator disposition
  (2026-12-30): promote ("atualizei manual pode promover").
