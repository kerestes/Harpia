---
signature_version: 2
task_id: HARPIA-LOCAL-IDENTITY-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-09'
module: config-identity
objective: 'Correct three consolidated findings from HARPIA-LOCAL-IDENTITY-001: fail
  closed on non-regular nearest project.yml markers, unify schema_version as strict
  int in loader and dev-setup peek, and delete the divergent find_project_root helper.'
scope_summary: Correction only for accepted findings F-01, F-02, and F-03 of the origin
  task. No identity-model redesign, no producer behavior change beyond version typing
  coherence, and no deferrals from the origin report are implemented here.
keywords:
- architectural-migration
- corrective
- local-identity
- resolver
- schema-v2
origin_task: HARPIA-LOCAL-IDENTITY-001
replacement_task: null
accepted_findings:
- f-01
- f-02
- f-03
result_summary: 'F-01, F-02, and F-03 corrected and unanimously verified: lexical
  fail-closed marker presence, strict-int schema_version in loader and dev-setup peek,
  and find_project_root deleted. Origin clean schema-v2 identity work promoted with
  recorded Informational residuals only.'
verification_summary: Architect complete suite .venv/bin/python -m pytest -q = 886
  passed exit 0 in 245.74s no warnings; implementer perimeter 126 passed with Ruff
  and mypy clean; four isolated corrective reviews found no findings above Informational;
  final context-reviewer handoff reviewed by architect before promotion.
source_path: null
---

# Task: Corrective — resolver marker presence, strict schema version, helper removal

## Status and authorization

- Status: active corrective task. Origin task
  `HARPIA-LOCAL-IDENTITY-001` is archived at
  `.harpia/tasks/past/2026-12-09-HARPIA-LOCAL-IDENTITY-001.md` as
  `deprecated`, with its full report preserved and
  `replacement_task` pointing here. Do not rewrite its history.
- Operator disposition (2026-12-09): correct **F-01, F-02, and F-03 only**
  before promotion. Findings F-04…F-13 of the origin consolidation are
  accepted residuals/deferrals recorded there and are **not** in this scope.
- Governing records: the archived origin report (consolidated findings
  F-01…F-13), `.harpia/context/architectural_migration.md` (updated with the
  lexical-presence and exact-integer rules), and this task.

## Accepted findings (complete correction scope)

### F-01 (Medium) — Non-regular nearest marker must fail closed
- `resolve_local_instance` currently skips a nearest `.harpia/project.yml`
  that is not a regular file (directory, dangling symlink, symlink to a
  directory) — and likewise when `.harpia` itself is a regular file — and
  resolves to a valid ancestor instead of raising
  `LocalInstanceInvalidError`.
- Correction: marker presence is lexical. At each ancestor, if `.harpia` or
  `.harpia/project.yml` lexically exists (including symlinks) but the marker
  is not a readable regular file, or `.harpia` is not a directory, fail with
  `LocalInstanceInvalidError` at that ancestor without climbing. Decide and
  test the symlink-to-regular-file policy explicitly and consistently with
  the resolver's local-trust contract (follow or reject); regular-file
  invalid/undecodable behavior is unchanged.
- Tests: directory marker, dangling symlink, symlink-to-directory,
  `.harpia`-as-regular-file, and the chosen symlink-to-regular policy, each
  shadowing a valid ancestor.

### F-02 (Low) — One strict-int `schema_version` policy everywhere
- Loader currently accepts `2.0` (Pydantic `Literal[2]` coercion) while the
  `dev setup` peek requires exact `int` and rejects `1.0`/`2.0`.
- Correction: `schema_version` is exact-integer typed in the loader
  (`2.0`, `true`, `"2"` rejected; only integer `2` loads) and the peek keeps
  recognizing only integer `1` for replacement. Paired loader+peek tests.

### F-03 (Low) — Delete the divergent `find_project_root` helper
- It climbs `is_file()` markers without loading/validating and has no
  production caller in `src/`. Delete it and its tests; `resolve_local_instance`
  is the single discovery logic. Confirm by search that no `src/` caller
  exists before deletion.

## Excluded (explicit non-goals)

- F-04 (MCP docstrings), F-05 (empty injected IDs), F-09 (closed output
  schemas), F-10/F-11 (MCP/engine composition tests): deferred to card 006
  or accepted as recorded in the origin report. Do not implement them here.
- F-12 durable undecodable/scalar dev-setup tests: not required by this
  correction unless needed to prove F-02 peek behavior; the F-02 paired
  tests are in scope, a broader matrix is not.
- F-06/F-07/F-08/F-13: non-code dispositions handled at promotion/context
  steps, not by this task.
- No identity-model redesign, producer semantics change (beyond F-02 typing),
  central index, derivation, or MCP contract work.

## Permitted files

- `src/harpia/config/project_origin.py` (F-01 resolver presence logic)
- `src/harpia/config/project_config.py` (F-02 strict-int validation; F-03 helper deletion)
- `src/harpia/engine/use_cases/dev_setup.py` (only if F-02 requires aligning the peek)
- Directly related tests: `tests/test_project_origin.py`,
  `tests/test_project_config.py`, `tests/test_dev_setup.py`, and test
  imports/usages of `find_project_root` in those files

## Prohibited

- Editing the archived origin task, future cards, or context documents.
- Running the complete suite (architect-owned hard gate).
- Any behavior change for regular-file valid/invalid metadata, producers'
  outputs, registry behavior, or MCP surfaces.

## Acceptance criteria

- [ ] Non-regular nearest markers (directory, dangling symlink,
      symlink-to-directory, unreadable entry) and non-directory `.harpia`
      raise `LocalInstanceInvalidError` and never resolve to an ancestor;
      chosen symlink-to-regular policy is tested and consistent.
- [ ] `schema_version` is exact-int in loader and peek: `2.0`/`true`/`"2"`
      rejected by the loader; integer `2` loads; integer `1` is the only
      dev-setup replacement trigger; `1.0` fails closed without overwriting.
- [ ] `find_project_root` no longer exists in `src/` or tests, and no caller
      breaks (full suite proves it).
- [ ] Regular-file resolver behavior, producer outputs, and consumer
      behavior are otherwise unchanged (focused consumer tests pass).
- [ ] No F-04…F-13 item is implemented or claimed corrected by this task.

## Verification

Implementer perimeter (focused; must pass before handoff):

```bash
.venv/bin/python -m pytest -q tests/test_project_origin.py tests/test_project_config.py tests/test_dev_setup.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py
.venv/bin/python -m ruff check src/harpia/config src/harpia/engine/use_cases/dev_setup.py tests/test_project_origin.py tests/test_project_config.py tests/test_dev_setup.py
.venv/bin/python -m mypy src/harpia/config src/harpia/engine/use_cases/dev_setup.py
git diff --check
```

Architect-owned hard gate (exactly once after perimeter evidence, before
review; any correction to app/test code after it requires a fresh run):

```bash
.venv/bin/python -m pytest -q
```

## Gate selection

- Tool: Harpia MCP `select_gates` on this corrective header, all five
  registered optional gate IDs: definite `no` for every gate
  (`unclear_gates=[]`, `operator_confirmation_required=false`).
- **Operator-preference override:** for this migration lineage the operator
  previously directed `mcp-specialist` + `qa-engineer` over the selector's
  design-only answer (origin task record). That direction is applied here as
  a recorded override of the none-selection: launch `mcp-specialist` and
  `qa-engineer` after the architect hard gate, alongside the mandatory
  independent `reviewer`/`reviewer-2` pair. No other validation is skipped
  by this override.

## Risks

- The origin task's 874-pass suite evidence is stale for any new diff; this
  task must earn its own architect full-suite run before review.
- Symlink-to-regular policy must be one explicit rule, tested, not emergent.
- Deleting `find_project_root` must be preceded by a caller search recorded
  in the implementer report.

## Architect hard gate (corrective)

- Implementer perimeter: 126 focused passed; Ruff clean; mypy clean on 8
  files; `git diff --check` clean (after an EOF blank-line fix in
  `project_config.py`). Symlink policy chosen by implementer: a marker
  symlink resolving to a regular file is followed (stat semantics); dangling,
  dir-pointing, or non-regular markers and non-directory `.harpia` fail
  invalid without climbing. `dev_setup.py` needed no change (peek already
  exact-int). Caller search recorded: no `src/` caller of `find_project_root`
  before deletion; remaining mention is `modules.md` inventory (context step).
- Architect-owned complete suite, run exactly once after perimeter evidence:
  `.venv/bin/python -m pytest -q` — **886 passed, exit 0, 245.74s reported by
  pytest (247s wall), no warnings reported**. This supersedes the origin
  task's 874-pass evidence for the corrected diff. Code is frozen for review;
  any later app/test change requires a fresh architect run.

## Review consolidation (corrective, pre-disposition)

All four isolated reports (`reviewer`, `reviewer-2`, `qa-engineer`,
`mcp-specialist`) agree: **F-01, F-02, and F-03 are corrected**; no
Critical/High/Medium/Low findings; no F-04…F-13 scope creep. Consolidated
Informational residuals only:

- **C-01** — `modules.md:26` still lists deleted `find_project_root`
  (context-step fix; not a correction defect).
- **C-02** — Origin and corrective diffs are inseparable in uncommitted git
  (attribution rests on task records + surface inspection; record baseline
  at promotion).
- **C-03** — Extra edge forms (`.harpia` symlink variants, FIFO, loops) are
  probe-verified but lack durable tests; enumerated acceptance forms are
  durably tested.
- **C-04** — Unreadable-entry tests assume non-root execution (fail loudly,
  not silently, under root).
- **C-05** — Resolver follows symlink-to-regular (read) while `dev setup`
  rejects symlinked `project.yml` (write-through guard); judged coherent.
- **C-06** — Carryover F-04: MCP docstrings still say "registered project"
  (deferred to card 006; correction correctly did not touch it).
- **C-07** — Carryover F-09/F-10: open MCP output schemas and missing wire
  tests remain deferred to card 006.

Advisory `harpia_review_findings` for this corrective consolidation is
recorded below after the call; it cannot correct, reprioritize, bypass, or
promote. Result: overall `human_review_required`, originals preserved,
`automatic_correction=false`, `automatic_promotion=false`, model
`jev-1.14.0`; all C-01…C-07 `human_review_required` with diagnostic
`review_context_unavailable` (same expanded-context budget limitation as the
origin call), alerts `scope_relation` on C-01/C-06/C-07 only. Recorded as a
limitation, not substantive review evidence; the four gate reports above are
the substantive record and operator disposition is still required.

## Lifecycle

- Implementation: `backend-developer` (TDD, perimeter above).
- Architecture hard gate: complete suite run by architect.
- Review: `reviewer` + `reviewer-2` on this correction scope plus only the
  optional gates selected/recorded above.
- Final: `context-reviewer` handoff; promotion of the corrected origin work
  only with operator disposition after this correction passes.

## Promotion disposition (2026-12-09)

- Operator approved promotion directly: no findings beyond Informational
  remained after the corrective cycle. Consolidated residuals C-01…C-07 and
  origin deferrals F-04…F-13 (except corrected F-01…F-03) are accepted/
  deferred exactly as recorded above; none blocks promotion.
- Final `context-reviewer` handoff completed (permanent context updated in
  `modules.md`, `current_state.md`, `architecture.md`, `decisions.md`;
  temporary migration document retained until card 011). Architect reviewed
  that context diff and `git diff --check` passed.
- This corrective task is promoted and archived to
  `past/2026-12-09-HARPIA-LOCAL-IDENTITY-001-CORR-001.md`; the origin task
  remains `deprecated` with this task as its replacement. Promotion commits
  separate the card-000 governance baseline from the card-001+correction
  implementation baseline; no remote push is part of promotion.
