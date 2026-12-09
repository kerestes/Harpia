---
signature_version: 2
task_id: HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001
kind: corrective
status: deprecated
date: '2026-12-09'
module: engine
objective: Correct F-02 harness-bound snapshot filtering, F-01 symlink-loop objectives
  fallback, and F-03 header separator guard
scope_summary: Correction only for accepted findings F-01, F-02, F-03 of HARPIA-GATE-SELECTION-CONTEXT-012;
  F-04-F-07 opportunistic non-blocking tests only
keywords:
- corrective
- gate-selection
- implement-stack
- reviewer-models
origin_task: HARPIA-GATE-SELECTION-CONTEXT-012
replacement_task: .harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002.md
accepted_findings:
- c-01
result_summary: null
verification_summary: null
source_path: null
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-09"
    authorized_by: operator
    scope: "Correct only C-01 (Medium, pre-existing): AgentModelDeclaration.agent becomes the closed harness-name literal from a single source; whitespace validator remains only for model. Operator directed a corrective cycle (CORR-002), not a new standard task and not promotion of CORR-001 first."
    replacement_task: ".harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002.md"
    accepted_findings:
      - C-01
    skipped_stages: []
    reason: "CORR-001 reviews (reviewer-2 Medium RV2-M-01, reviewer Informational CORR001-INF-01) confirmed Claude Code snapshot declarations are unconstructible; the operator authorized correcting it as a corrective cycle with the delimited closed-enum strategy."
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator authorized the canonical cycle for
  HARPIA-GATE-SELECTION-CONTEXT-012 on 2026-12-09, received the consolidated
  deviation report, and on 2026-12-09 authorized this corrective cycle
  ("concordo pode lancar o ciclo de correcao") for F-01, F-02, and F-03, with
  F-04-F-07 as opportunistic non-blocking test additions only. On 2026-12-09 the operator
  further directed that the C-01 Medium residual be corrected through a
  second corrective cycle (CORR-002) instead of promoting this task first
  and opening a new standard task.
- Origin task: `.harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012.md`
  (deprecated; history preserved without rewrite)
- Replacement task: `.harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002.md`

## Objective

Correct only the accepted findings from the origin task's consolidated
review:

- F-02 (required): `implement_stack` must bind project snapshot models to
  the harness they were declared for, so a model ID captured under one
  harness is never emitted into another harness's reviewer definitions.
- F-01 (rider): a symlink-loop `objectives.md` must fall back to header-only
  state instead of raising out of gate selection.
- F-03 (rider): the objectives excerpt must never fuse with the closing
  header delimiter when the header lacks a trailing newline.

F-04-F-07 from the origin report are opportunistic non-blocking test
additions only; they are not acceptance gates for this corrective task.

## Context and approved decisions

- Origin task evidence: `.harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012.md`
  (consolidated deviation report, per-harness verification addendum, and
  rejected finding R-01 preserved there).
- F-02 evidence: `implement_stack.py:96` extracts
  `tuple(declaration.model for declaration in config.agents)` ignoring
  `declaration.agent`; `ProjectConfig` requires declarations to match the
  project's selected harness (`src/harpia/config/project_config.py:304-311`),
  while `implement_stack` materializes for the installation-wide global
  harness (`implement_stack.py:70-71`). Per-harness verification (official
  Claude Code docs; Docker Codex v0.175.0 runtime probe with the
  operator-authorized OpenRouter free model; local OpenCode probe):
  a wrong-namespace model ID silently drops or fails only that reviewer
  invocation (OpenCode: agent absent; Codex: unknown field dropped with
  warning, wrong model fails at spawn with provider 400; Claude Code:
  documented fallback to parent model). Omitting `model` is safe on all
  three harnesses.
- Approved correction direction for F-02 (operator-approved proposal):
  filter snapshot declarations by `declaration.agent == harness` before
  precedence resolution; no match falls back to installation preferences
  through the existing helper semantics. No per-harness format/catalog
  validation is added; model IDs remain opaque.
- F-01 evidence: `Path.resolve()` at `gate_selection.py:52` raises
  `RuntimeError` on symlink loops; the except tuple at `:57` does not catch
  it, and the call at `select_gates.py:128` is outside the pending-mapping
  try. Operator threat-model note recorded at activation: local/self-inflicted
  and fail-closed; fix is a trivial rider, not a security claim.
- F-03 evidence: `select_gates.py:129` concatenates header + excerpt without
  a separator guard.
- Operator direction on tests (recorded): unit tests lock deterministic
  function behavior with synthetic fixtures only; they never test
  real-world/live values. F-04-F-07 additions are welcome opportunistically
  and never block promotion.

## Scope and non-goals

### Included

- F-02: filter project snapshot models by declared harness in
  `implement_stack`; mismatched snapshot yields installation-preference
  fallback through the existing shared helper. Minimal behavior test with
  synthetic configs (matching harness precedence retained; mismatched
  harness falls back; no project models in either source omits `model`).
- F-01: objectives loader never raises on symlink loops (catch
  `RuntimeError` and/or check final-component symlink before resolving),
  with loop cases (self-loop and mutual loop) added to the fallback tests.
- F-03: separator guard so state never fuses `---` with the excerpt when
  the header lacks a trailing newline, with a shape test.
- Opportunistic, non-blocking: F-04 empty/intermediate-symlink fallback
  cases; F-05 repeat dev-setup idempotency with models; F-06 dev-setup
  e2e multi-format parametrization if trivial; F-07 phrase-level
  bootstrap/architect assertions. The implementer may add any subset where
  adjacent; absence of these additions does not fail this task.

### Excluded

- Any change to F-04-F-07 findings beyond opportunistic tests above.
- Per-harness model-ID format validation, provider catalogs, or namespace
  translation; IDs remain opaque and harness-bound by provenance only.
- MCP/CLI contract, signature, schema, or result changes (no new result
  fields; filtering is internal to the use case).
- Gate-selection semantics changes (yes/no/unclear/pending) beyond the
  F-01/F-03 state-composition correctness fixes.
- Any other origin-task behavior, Informational finding, or R-01 (rejected)
  item; no second corrective cycle without a new operator decision.
- Live provider or native harness runtime claims; tests use synthetic
  fixtures and fake services only.

## Permitted files

- `src/harpia/engine/use_cases/implement_stack.py` (F-02 filter only)
- `src/harpia/tasks/gate_selection.py` (F-01 loader hardening only)
- `src/harpia/engine/use_cases/select_gates.py` (F-03 separator guard only)
- `tests/test_agent_materialization.py` (F-02 mismatch tests; opportunistic
  F-05/F-06 as noted)
- `tests/test_gate_selection.py` (F-01 loop cases, F-03 shape case;
  opportunistic F-04 cases)
- `tests/test_dev_setup.py` (opportunistic F-05/F-06 only)
- `tests/test_context_review_bootstrap.py` (opportunistic F-07 only)

No other files. In particular: no materialization.py changes are expected
(the shared helper already implements precedence); if the implementer finds
one unavoidable, stop and report instead of expanding scope.

## Acceptance criteria

- [ ] F-02: with a project snapshot declared for harness A materialized
  under global harness B, no A-namespaced model ID appears in B's reviewer
  definitions; installation preferences apply instead (or model omitted
  when no source). Matching-harness snapshot precedence over installation
  preferences is retained. Covered by deterministic unit tests with
  synthetic configs.
- [ ] F-01: self-loop and mutual-loop `objectives.md` symlinks fall back to
  header-only `selected` state; `load_objectives_excerpt` never raises for
  loop shapes. Existing fallback cases still pass.
- [ ] F-03: a header without trailing newline yields state with the excerpt
  separated from the closing `---` (exact-shape test).
- [ ] No behavior change outside F-01-F-03: enriched questions, 4096 cap,
  yes/no/unclear/pending semantics, dev-setup/stack model matrices,
  init-path materialization, and MCP contracts unchanged (existing tests
  pass; full suite green at the architect gate).
- [ ] Opportunistic F-04-F-07 test additions, if made, pass and assert
  behavior only; their absence does not fail acceptance.

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_gate_selection.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_context_review_bootstrap.py`
  — correction perimeter; expected: all pass.
- `.venv/bin/python -m ruff check src/harpia/engine/use_cases/select_gates.py src/harpia/tasks/gate_selection.py src/harpia/engine/use_cases/implement_stack.py`
  — expected: clean.
- `.venv/bin/python -m mypy src/harpia/engine/use_cases/select_gates.py src/harpia/agents/materialization.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/dev_setup.py`
  — expected: clean (strict config).

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — complete suite; architect runs it after
  the implementer perimeter passes and before launching correction reviews.
  Every declared test must pass.
- `git diff --check` — expected: clean.

### Other checks

- Synthetic model identifiers and fake configs only; no live providers, no
  native harness runtime claims. The earlier Docker Codex probe is recorded
  evidence in the origin task, not a regression test.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do
  not rerun repository test suites unless the architect explicitly
  authorizes the exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001/`
  workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate
  that evidence and require the architect to rerun the full suite before
  promotion.

## Optional gate selection

- Operator-selected gates carried over for this corrective cycle:
  `mcp-specialist`, `qa-engineer` (selected by the operator for the origin
  cycle; correction scope is limited to the accepted findings above, so
  gates review only the correction).
- Ollaya gate answers: not applicable (operator selection).
- Suggested gates: `mcp-specialist`, `qa-engineer`.
- Operator confirmation for unclear results: not applicable.
- The independent reviewer pair and final context-reviewer remain separate
  and mandatory.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Advisory `harpia_review_findings` run by the
  architect on consolidated findings C-01..C-04 before recording
  disposition: overall `human_review_required`, diagnostic
  `review_context_unavailable` on every finding (model `jev-1.14.0`); alerts
  raised only on C-01 (scope/criterion relations) and C-04 (scope relation)
  under unavailable context, so they are recorded as uncertain advisory
  evidence, not confirmations or clearances.
- Finding-analysis limitations: review context unavailable from the
  provider in this run; treated as unavailable evidence, not as a pass
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (role named by the origin task)
- Independent reviewers: `reviewer` and `reviewer-2`, scoped to the
  correction only (initial reports isolated)
- Optional gates launched: `mcp-specialist`, `qa-engineer`, scoped to the
  correction only
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion. The origin task's deferred context alignment (this
  repository's own `objectives.md` and four-to-five core-documents wording)
  remains part of that final handoff, under architect review.
- Model-family diversity disclosure: subagent launch model identity in this
  harness is unknown; no cross-family diversity is claimed.

## Worktree plan

Not parallelized. Single session, sequential implementation, then
correction-scoped reviews.

## Risks and open decisions

- No open planning questions: F-01/F-02/F-03 scope and the harness-binding
  direction are operator-approved. F-04-F-07 remain explicitly
  non-blocking.
- The F-02 filter is silent by design (no new result fields); mismatch
  fallback is deterministic and unit-tested, but operators observe only the
  resulting definitions.
- F-01 fix must not weaken existing containment (resolve + `relative_to` +
  final-component symlink rejection + regular-file requirement).

## Completion evidence

Implementer (`backend-developer` role) reported the correction within the
whitelist, layered on the origin working tree: F-02 harness filter in
`implement_stack.py` (materialization.py untouched), F-01 `is_symlink()`
pre-check + `RuntimeError` catch in `gate_selection.py`, F-03 separator
guard in `select_gates.py`; tests for both loop shapes, F-03 shape, F-02
mismatch fallback (installation present/absent), retained matching-harness
precedence. Opportunistic additions made: F-04 empty case, F-05 repeat
dev-setup idempotency, F-07 phrase-level bootstrap/architect assertions.
Skipped as non-trivial and non-blocking: F-06 parametrization and the
intermediate-symlink-outside variant of F-04. RED/GREEN evidence recorded
by the implementer (targeted run 6 failed -> 10 passed). Implementer
perimeter: exit 0, 107 passed in 196.72s; Ruff/mypy/`git diff --check`
clean. Full suite not run by implementer, per contract.

Architect verification on the current repository state:

- `.venv/bin/python -m pytest -q` -> exit 0, 915 passed in 408.75s, no
  failures or warnings shown (origin gate was 909; +6 correction tests).
- `.venv/bin/python -m ruff check <3 task source files>` -> exit 0, all
  checks passed.
- `.venv/bin/python -m mypy <4 source files>` -> exit 0, no issues.
- `git diff --check` -> exit 0.
- Architect spot-inspection of the corrective hunks in
  `implement_stack.py`, `gate_selection.py`, and `select_gates.py` against
  F-01/F-02/F-03.

Correction-scoped independent reviews launched in parallel (isolated
initial reports): `reviewer`, `reviewer-2`, `mcp-specialist`, `qa-engineer`.
They were instructed to inspect code/tests/diff directly, treat implementer
and architect evidence as claims, not rerun repository suites, and limit
findings to the correction scope plus regressions it may introduce.
Model-family identity of subagent launches is unknown; no cross-family
diversity is claimed.

Post-implementation context handoff: the final `context-reviewer` completed
maintenance of `.harpia/context/**` for the origin + this corrective task
(new repository `objectives.md`; five-core alignment in index/decisions/
current_state/architecture/modules; 915-passed verification recorded; C-01
recorded as an unfixed accepted residual). Architect reviewed the context
diff (diff-check clean) before this deprecation. The CORR-002 final handoff
will update the C-01 records to the fixed state; documented Low drift in
root `AGENTS.md`/`README.md` core-document listings remains outside this
chain's whitelist for a later governance touch.

## Deviation report and operator disposition

Consolidated from four isolated correction-scoped reports (`reviewer`,
`reviewer-2`, `mcp-specialist`, `qa-engineer`), deduplicated and adjudicated
against the code. No Critical or High findings. F-01, F-02, and F-03 are
each satisfied as specified (all four sources concur); no regression from
the corrective layer was confirmed.

### Medium (pre-existing, outside corrective scope)

- C-01 (RV2-M-01 = CORR001-INF-01, duplicate merged; confirmed, pre-existing):
  "Claude Code" snapshot declarations are unconstructible because
  `AgentModelDeclaration.validate_identifier` rejects whitespace
  (`src/harpia/config/project_config.py:109-115`) while the canonical harness
  name contains a space (`global_config.py:83`). Consequences: the F-02
  filter can never match for Claude Code (safe installation fallback, no
  leak), matching-harness precedence is inapplicable there, and `harpia init`
  on a Claude Code installation with at least one model preference can fail
  when constructing declarations (`initialize_project.py:229,236-240`,
  `adapters/cli/app.py:247-273`). Code identical at HEAD; predates both
  tasks and is outside this whitelist. Proposed disposition: accept as a
  documented residual for this promotion and route to a separate operator
  decision (harness-id keying or validator exemption); not a blocker for
  this corrective task. Finding analysis flagged C-01 scope/criterion
  alerts under unavailable context (recorded, inconclusive).

### Low (non-blocking coverage)

- C-02 (RV2-L-01): F-02 tests cover matching precedence (OpenCode) and one
  mismatch direction (Codex->OpenCode) only; reverse/Codex-matching cases
  probe-verified correct. Proposed: parametrize spellings opportunistically
  later; accept residual now.
- C-03 (RV2-L-02 + QA-CORR-INFO-001 merged): repo tests exercise the
  `is_symlink()` pre-check loops but not an intermediate-component loop
  (the only path reaching the new `RuntimeError` catch) nor an unreadable
  case; all shapes probe-verified header-only fallback (`gate_selection.py:51-59`).
  Proposed: add cases opportunistically; accept residual now.

### Informational / accepted

- C-04 (QA-CORR-INFO-002): F-06 dev-setup e2e remains OpenCode-only;
  three-format proof compositional at planner level. Accepted non-blocking
  residual per operator direction.
- MCP-CORR-INFO-01/02 (mcp-specialist): silent mismatch fallback with no new
  result fields, and the intended outcome-class change for looped
  objectives (ToolError -> structured selected/pending). Accepted design;
  no criterion violated.
- RV2-I-06/07: hand-edited lowercase harness spellings fail safe to
  installation fallback; CRLF headers cannot fuse (universal newlines).
  Observations only.

### Operator disposition

Approved with residuals by the operator on 2026-12-09; the operator then
directed that C-01 be corrected through a corrective cycle (CORR-002) rather
than by promoting this task and opening a new standard cycle. This task is
therefore deprecated before promotion and preserved here without history
rewrite; its implemented F-01/F-02/F-03 corrections remain in the working
tree as the base for CORR-002. C-02/C-03/C-04 and the Informational items are
accepted as non-blocking residuals. Commit/push only with separate explicit
operator confirmation.
