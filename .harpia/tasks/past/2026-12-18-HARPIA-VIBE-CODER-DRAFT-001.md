---
signature_version: 2
task_id: HARPIA-VIBE-CODER-DRAFT-001
kind: governance
status: active
date: '2026-12-18'
module: libraries/agents
objective: Draft the unwired vibe-coder express agent contract in libraries for operator
  review
scope_summary: Create only libraries/agents/vibe-coder.md as an unwired draft; no
  registry, permission profile, materialization, skill, test, or context wiring in
  this stage
keywords:
- agent-contract
- express-agent
- vibe-coder
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---

## Plan objectives

- OBJ-001: Draft the `vibe-coder` express agent contract as one unwired file in
  `libraries/agents/` for operator reading and approval.
- OBJ-002: Apply the operator corrections: escalation out of the express class
  is a warning and a suggestion only (the operator decides, nothing silent),
  and the end-of-work reviewer is asked about, never assumed or silently
  skipped.

## Included work

- Create `libraries/agents/vibe-coder.md` only: mission, operator authority,
  risk classification, `sign_task`/body/`promote_task` history flow,
  proportional verification, explicit reviewer question, escalation-suggestion
  clause, boundaries, and completion report.
- Record this direct meta-architectural override in this task body.

## Non-goals (this stage, explicitly unwired)

- No `libraries/agents/registry.yml` entry.
- No permission profile (`express_implementation` is proposed in the draft
  text, not implemented).
- No materialization change (`harpia init`, `implement_stack`, `dev setup`
  profiles/counts unchanged).
- No new/changed skill, engine, MCP, catalog, test, or context file.
- No promotion: this task stays active until the operator reads and approves
  or rejects the draft text. Wiring is a later, separately authorized stage.

## Permitted files

- `libraries/agents/vibe-coder.md` (new, untracked draft)
- `.harpia/tasks/current.md` (this file; header created by `sign_task`, body
  appended at EOF only)

## Acceptance criteria

- The draft states operator final authority, suggest-and-warn escalation with
  an explicit operator choice, and an explicit question before any reviewer.
- The draft keeps `sign_task` before coding and `promote_task` after operator
  disposition, with only a `promoted` receipt counting as promoted.
- `git status` shows the single new agent file and no wiring changes.
- Focused structural tests pass: `tests/test_agent_registry.py` and
  `tests/test_agent_loader.py` (the unwired file breaks no registry/loader
  contract).

## Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-18"
  authorized_by: operator
  scope: "Stage 1 only: direct creation of the unwired libraries/agents/vibe-coder.md draft for operator reading; wiring deferred until the operator approves the text"
  skipped_stages:
    - canonical delegation to an implementer
    - select_gates
    - architect-owned full-suite run
    - reviewer/reviewers and optional gates
    - context-reviewer handoff
    - promote_task (pending operator approval of the draft text)
  reason: "Operator explicitly staged the work: create the agent text in libraries first, read and approve it, then wire it"
```

## Verification ownership

- Architect (direct governance draft): focused structural tests above plus
  `git status` evidence, recorded in the final report.
- Not run in this stage: complete repository suite, reviewer pair, optional
  gates, System One advisory, context-reviewer. These are skipped by this
  recorded operator staging decision, not passed.

## Structural verification record (stage 1)

- `libraries/agents/vibe-coder.md` created as the only tracked-file change
  (`git status --porcelain` shows only `?? libraries/agents/vibe-coder.md`;
  this task file is git-ignored).
- Wiring untouched: `vibe-coder` occurs 0 times in
  `libraries/agents/registry.yml`, `src/harpia/agents/materialization.py`,
  and `src/harpia/permissions/resolver.py`.
- `.venv/bin/python -m pytest tests/test_agent_registry.py
  tests/test_agent_loader.py -q` -> 11 passed.
- Pending: operator reading/approval of the draft text. No promotion and no
  wiring until that disposition.

