---
signature_version: 2
task_id: HARPIA-ARCHITECT-APPEND-CORRECTION-001
kind: governance
status: promoted
date: '2026-12-20'
module: architect governance
objective: Add a pre-review append correction loop to the canonical architect contract
scope_summary: Direct governance edit only in libraries/agents/architect.md canonical
  cycle step 6; preserve task history and operator-ordered promotion while defining
  the bridge to a formal corrective cycle
keywords:
- append-correction
- architect-contract
- canonical-cycle
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Added a pre-review append correction loop to canonical cycle step
  6 of libraries/agents/architect.md, bridging initial implementation and the formal
  corrective cycle while preserving operator-ordered promotion. The change is committed
  (b466aad). Final context review concluded no .harpia/context update is warranted
  (governance-only change; no stale context facts; the decision is durably recorded
  in the task lifecycle events and the contract file).
verification_summary: 'Focused tests/test_architect_cycle_contract.py: 6 passed (recorded
  in the task). git diff --check on libraries/agents/architect.md: passed (recorded
  in the task). Final context-reviewer confirmed a clean working tree and the committed
  step-6 text. Complete repository suite, reviewer pair, and gates were not run for
  this governance-only direct edit (recorded operator-bypass). Promotion disposition
  declared by the operator.'
source_path: null
---

## Plan objectives

- OBJ-001: In canonical cycle step 6 of `libraries/agents/architect.md`, define
  an append-only pre-review correction loop that preserves the active task and
  its failed evidence while the implementer corrects a suite failure or material
  inconsistency.

## Included work

- Edit only `libraries/agents/architect.md`, step 6, after the existing
  suite-failure sentence and before the rule against reviewer suite reruns.
- State that the loop is the bridge between initial implementation and a formal
  corrective cycle; promotion remains the operator-directed normalization path,
  not a forbidden outcome and not a shortcut around unresolved correction.

## Non-goals

- No implementation delegation, gate selection, reviewer launch, complete-suite
  rerun, context-maintained files, application/test edits, commit, or promotion
  of the prior cycle in this direct governance change.

## Permitted files

- `libraries/agents/architect.md`
- `.harpia/tasks/current.md` body only, appended at EOF without editing the
  signed header above.

## Acceptance criteria

- The inserted text covers suite failures and material pre-review
  inconsistencies, dated EOF appends, preservation of header/history, named
  implementer relaunch, focused verification, architect suite rerun, evidence
  invalidation, scope limits, exit to formal corrective cycle, and truthful
  operator-ordered promotion.

## Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-20"
  authorized_by: operator
  scope: "Direct architect edit of canonical cycle step 6 before commit; operator reviewed location and revised text, rejected an absolute no-promote rule, and approved insertion"
  skipped_stages:
    - canonical implementer delegation
    - select_gates and optional gates
    - reviewer pair and gates
    - complete repository suite
    - context-reviewer handoff
  reason: "Operator explicitly directed the architect to make this small governance modification directly before commit"
```

## Verification ownership

- Architect: focused `tests/test_architect_cycle_contract.py` contract checks
  and `git diff --check` for the edited governance file.
- Not run: complete suite, implementation delegation, reviews/gates, or final
  context maintenance; skipped by the recorded direct-governance override.

## Structural verification record

- `.venv/bin/python -m pytest -q tests/test_architect_cycle_contract.py`
  completed with `6 passed`.
- `git diff --check -- libraries/agents/architect.md` passed.
- The diff is limited to the approved pre-review append correction loop in
  canonical cycle step 6 of `libraries/agents/architect.md`.

