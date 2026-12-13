---
signature_version: 2
task_id: HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002
kind: corrective
status: promoted
date: '2026-12-09'
module: config
objective: 'Correct C-01: closed harness-name literal for AgentModelDeclaration.agent
  so Claude Code snapshot declarations are constructible'
scope_summary: 'Correction only for C-01 from CORR-001 review: single-sourced closed
  harness literal for declaration agent; whitespace validator only for model; regression
  tests including Claude matching precedence'
keywords:
- claude-code
- corrective
- harness-enum
- model-declarations
origin_task: HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001
replacement_task: null
accepted_findings:
- c-01
result_summary: 'C-01 corrected: AgentModelDeclaration.agent is the single-sourced
  closed HarnessName literal shared with HarnessSettings.name; whitespace validator
  applies only to model. Claude Code declarations now construct, load, round-trip
  the registry, are accepted by init, and reach F-02 matching precedence. Approved
  with K-01 fail-closed narrowing residual accepted.'
verification_summary: 'Architect full suite 928 passed exit 0; perimeter 94 passed;
  Ruff clean; mypy clean on config files plus implement_stack/initialize_project and
  cli/requests (D-01 typing-only extension); git diff --check clean. Reviews: reviewer
  Approve, reviewer-2 Accept, qa-engineer PASS; finding analysis human_review_required/review_context_unavailable
  recorded as unavailable. Final context-reviewer handoff reviewed by architect before
  promotion.'
source_path: null
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective (second corrective cycle in the 012 chain, authorized
  explicitly by the operator)
- Authorization: The operator approved CORR-001 with residuals on
  2026-12-09 and directed that C-01 be corrected through a corrective cycle
  rather than a new standard task ("lance a task somente para o achado
  medio"; "como um ciclo de correçao e nao como um novo ciclo"). The
  delimited strategy below was presented and accepted: closed harness-name
  literal for `AgentModelDeclaration.agent` from a single source, whitespace
  validator only for `model`, no required compatibility break (no valid
  Claude Code declaration exists today; OpenCode/Codex values unchanged).
- Origin task: `.harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001.md`
  (deprecated in favor of this task; history preserved without rewrite)
- Replacement task: none

## Objective

Correct only C-01 (Medium, pre-existing, confirmed by two independent
reviews of CORR-001): project snapshot model declarations for Claude Code
are unconstructible because the whitespace-free identifier validator on
`AgentModelDeclaration.agent` (`src/harpia/config/project_config.py:109-115`)
rejects the canonical harness name `"Claude Code"`
(`src/harpia/config/global_config.py:83`). Consequently: `harpia init` with
model preferences fails constructing declarations for Claude Code, a
hand-written Claude Code `project.yml` declarations section fails to load,
and the F-02 matching-harness snapshot precedence can never apply there.

## Context and approved decisions

- Origin chain: HARPIA-GATE-SELECTION-CONTEXT-012 (deprecated) ->
  HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001 (deprecated, F-01/F-02/F-03
  implemented and verified in the working tree) -> this task.
- C-01 evidence (archived CORR-001 deviation report): probes confirmed
  `AgentModelDeclaration(agent="Claude Code", ...)` raises `ValidationError`
  and a `project.yml` with such declarations fails `load_project_config`;
  code identical at HEAD before the 012 chain. The F-02 filter itself
  (`implement_stack.py:96-100`) is correct and unchanged by this task.
- Consumers of `declaration.agent` (verified): construction in
  `adapters/cli/app.py` `choose_agents` and the fallback builder in
  `initialize_project.py:132`; equality checks in `initialize_project.py:237`
  (against global harness name), `project_config.py:308-311` (against the
  project's sole harness), and `implement_stack.py:99` (F-02 filter).
  Schema homes: `ProjectConfig.agents` and the registry snapshot
  `RegisteredProject.agents` (`project_registry.py:21`).
- Approved strategy (operator-accepted): `agent` becomes a closed
  harness-name literal from a single source of truth, reused by
  `HarnessSettings.name`; the no-whitespace validator remains only for
  `model`. Rejected alternatives recorded in the CORR-001 addendum:
  stable harness-id keys and removing the field (both break existing
  OpenCode/Codex snapshots/registry entries for no functional gain over
  the closed literal). No migration is needed: no valid Claude Code
  declaration exists today, and OpenCode/Codex values are unchanged.
- Operator direction on tests: deterministic behavior assertions with
  synthetic fixtures only; never real-world/live values.
- Out of this task's scope, recorded for a later governance touch:
  root `AGENTS.md` and `README.md` still listing four core context
  documents (drift from the origin five-core change), and the duplicated
  sentence in `libraries/agents/architect.md:225-226`.

## Scope and non-goals

### Included

- `AgentModelDeclaration.agent` as a closed single-sourced harness-name
  literal; whitespace-free validation retained for `model` only.
- Regression tests: Claude Code declaration constructs and round-trips
  through `project.yml` loading and the registry snapshot; init accepts a
  Claude Code declaration (engine-level, synthetic); `implement_stack`
  matching-Claude precedence emits snapshot models into Claude reviewer
  definitions; Claude-declared snapshot under a different global harness
  still falls back (F-02 filter now reachable/testable for Claude);
  unknown `agent` values and whitespace-containing `model` values still
  rejected; OpenCode/Codex behavior unchanged.

### Excluded

- Renaming harness display names or introducing harness-id keys; removing
  the `agent` field; any `project.yml`/registry format change beyond the
  widened constructibility of the already-canonical `"Claude Code"` value.
- Changes to CLI choice flow, init policy flow, F-02 filter logic, MCP
  contracts, or reviewer materialization beyond what the widened
  constructibility requires (expected: none).
- The `AGENTS.md`/`README.md` four-core drift and duplicated-sentence
  cleanup (recorded above for a later governance touch).
- Any other finding from the origin/CORR-001 reports; no further
  corrective cycle without a new explicit operator decision.

## Permitted files

- `src/harpia/config/project_config.py` (`AgentModelDeclaration` only)
- `src/harpia/config/global_config.py` (harness-name literal single-sourcing
  only)
- `src/harpia/engine/requests.py`,
  `src/harpia/engine/use_cases/initialize_project.py`,
  `src/harpia/adapters/cli/app.py` (typing-only narrowing of the
  `choose_agents` harness parameter to the single-sourced harness literal;
  architect-authorized extension 2026-12-09 after implementer stop-and-report
  D-01; no runtime behavior change)
- `tests/test_init.py`
- `tests/test_agent_materialization.py`
- `tests/test_project_registry.py`
- `tests/test_gate_selection.py` (only if a declaration-related fixture needs
  the literal update; otherwise untouched)

No other files expected. In particular `implement_stack.py`,
`initialize_project.py`, and `adapters/cli/app.py` should need no changes
(they already pass/compare the canonical harness name); if the implementer
finds one unavoidable, stop and report instead of expanding scope.

## Acceptance criteria

- [ ] C-01: `AgentModelDeclaration(agent="Claude Code", model="sonnet")`
  constructs; a `project.yml` with Claude Code declarations loads; the
  registry snapshot round-trips such declarations.
- [ ] Init accepts a synthetic Claude Code declaration through the engine
  `_agents` path (no `InitializationError`, no validation crash) with
  matching global harness.
- [ ] `implement_stack`: Claude Code matching snapshot models take
  precedence in generated Claude reviewer definitions (parsed
  frontmatter); Claude snapshot under a different global harness falls
  back to installation preferences/omission with no Claude model leakage.
- [ ] Negative cases: unknown `agent` literal rejected; whitespace in
  `model` still rejected; OpenCode/Codex declarations behave exactly as
  before (existing tests pass unmodified in expectation).
- [ ] No MCP/CLI contract changes; F-02 filter semantics unchanged;
  full suite green at the architect gate.

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_init.py tests/test_agent_materialization.py tests/test_project_registry.py`
  — correction perimeter; expected: all pass.
- `.venv/bin/python -m ruff check src/harpia/config/project_config.py src/harpia/config/global_config.py`
  — expected: clean.
- `.venv/bin/python -m mypy src/harpia/config/project_config.py src/harpia/config/global_config.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/initialize_project.py`
  — expected: clean (strict config).

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — complete suite; architect runs it after
  the implementer perimeter passes and before launching correction reviews.
  Every declared test must pass.
- `git diff --check` — expected: clean.

### Other checks

- Synthetic declarations/configs only; no live providers. The
  `select_gates` MCP selection call for this task (below) is operator-run
  selection evidence, not a regression test.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do
  not rerun repository test suites unless the architect explicitly
  authorizes the exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/HARPIA-GATE-SELECTION-CONTEXT-012-CORR-002/`
  workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate
  that evidence and require the architect to rerun the full suite before
  promotion.

## Optional gate selection

- Operator direction (2026-12-09): gate selection for this task is delegated
  to Harpia MCP `select_gates` with the origin task's new implementation
  (enriched questions + bounded objectives excerpt), called by the architect
  against this task's signed header after creation. Result recorded below
  before any launch; `unclear` gates are included only with explicit
  operator confirmation of the complete set; `pending` requires manual
  operator selection and never presumes all/none.
- Ollaya gate answers: MCP `select_gates` was called by the architect with
  all five registered gate IDs against this task after creation, per
  operator direction to exercise the new enriched/objectives implementation.
  It failed before provider classification with the generic MCP error;
  local diagnosis: project-origin authentication fails
  (`LocalInstanceNotFoundError` — this checkout has no registered local
  instance metadata in the current identity format), while header loading
  (755 bytes) and the bounded objectives excerpt (3554 chars) succeed.
  The live new-format selection is therefore inconclusive, recorded as a
  pending/manual outcome — never as all/none.
- Suggested gates: `qa-engineer` (manual operator selection after the MCP
  pending outcome, 2026-12-09)
- Operator confirmation for unclear results: not applicable (manual
  selection; no unclear answers produced)
- The independent reviewer pair and final context-reviewer remain separate
  and mandatory.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Advisory `harpia_review_findings` run by the
  architect on consolidated findings K-01..K-04 before recording
  disposition: overall `human_review_required`, zero alerts, every finding
  diagnostic `review_context_unavailable` (model `jev-1.14.0`). Recorded as
  unavailable advisory evidence, not a pass or a clearance.
- Finding-analysis limitations: review context unavailable from the
  provider in this run
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (role used by the 012 chain)
- Independent reviewers: `reviewer` and `reviewer-2`, scoped to this
  correction only (initial reports isolated)
- Optional gates: per MCP `select_gates` result recorded above
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion. Its final handoff updates the C-01 records (currently
  "accepted residual, not fixed" in `.harpia/context/decisions.md`,
  `current_state.md`, and `objectives.md`) to the fixed state for the whole
  012 chain, under architect review of the context diff.
- Model-family diversity disclosure: subagent launch model identity in this
  harness is unknown; no cross-family diversity is claimed.

## Worktree plan

Not parallelized. Single session on the existing working tree (origin +
CORR-001 layers uncommitted beneath this correction).

## Risks and open decisions

- No open planning questions: scope is C-01 only with the delimited
  closed-enum strategy. The `AGENTS.md`/`README.md` drift and duplicated
  sentence are recorded exclusions for a later governance touch.
- Single-sourcing the harness literal must not create an import cycle
  (`project_config` currently does not import `global_config`); the
  implementer verifies import direction and mypy cleanliness, choosing the
  existing dependency direction rather than inventing a new module.
- Widening constructibility changes no valid existing file; hand-written
  Claude Code declarations that previously failed to load will now load —
  intended effect, covered by tests.

## Completion evidence

Interim: implementer completed C-01 within the original whitelist
(perimeter 94 passed, Ruff and diff-check clean) and stopped at D-01: the
mandated literal typing makes the declared mypy command fail
(`initialize_project.py:132` passes `str` where `HarnessName` is expected;
same class at the other `choose_agents` sites). Architect authorized the
typing-only whitelist extension above (annotations only, deferred by
`from __future__ import annotations`; runtime unchanged) and delegated the
follow-up to the same implementer. Follow-up completed annotation-only
(import + parameter type in `requests.py`, `initialize_project.py`,
`cli/app.py`); both mypy commands clean; runtime smoke 10 passed.

Architect verification on the current repository state:

- `.venv/bin/python -m pytest -q` -> exit 0, 928 passed in 295.43s
  (CORR-001 gate was 915; +13 CORR-002 test instances from the RED/GREEN
  selection).
- `.venv/bin/python -m ruff check src/harpia/config/project_config.py src/harpia/config/global_config.py`
  -> exit 0, all checks passed.
- `.venv/bin/python -m mypy src/harpia/config/project_config.py src/harpia/config/global_config.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/initialize_project.py`
  -> exit 0, no issues in 4 files (D-01 resolved).
- `.venv/bin/python -m mypy src/harpia/adapters/cli/app.py src/harpia/engine/requests.py`
  -> exit 0, no issues in 2 files.
- `git diff --check` -> exit 0.
- Architect spot-inspection: annotation-only hunks in the three extended
  files (import + `harness: HarnessName`), closed-literal declaration and
  model-only whitespace validator in `project_config.py`.

Correction-scoped independent reviews launched in parallel (isolated
initial reports): `reviewer`, `reviewer-2`, `qa-engineer` (operator manual
selection after MCP select_gates pending outcome). `mcp-specialist` was not
selected for this task. Reviewers were instructed not to rerun repository
suites and to limit findings to the C-01 correction, the typing-only
extension, and regressions thereby introduced. Model-family identity of
subagent launches is unknown; no cross-family diversity is claimed.

Final context handoff: the `context-reviewer` updated the C-01 records in
`decisions.md`, `current_state.md`, and `objectives.md` from residual to
fixed by CORR-002, with accepted residual K-01 stated honestly; architect
reviewed the context diff (diff-check clean) before promotion.

## Deviation report and operator disposition

Consolidated from three isolated correction-scoped reports (`reviewer`,
`reviewer-2`, `qa-engineer`), deduplicated and adjudicated against the
code. C-01 acceptance criteria are satisfied item by item in all three
sources; no Critical, High, or Medium findings; no regression from the
CORR-002 layer confirmed.

### Low (non-blocking, accept as residual)

- K-01 (RV2-C002-L-01): the closed literal narrows acceptance versus the
  pre-change schema — previously loadable non-canonical `agent` spellings
  (e.g. lowercase `claude`, padded `" OpenCode "`, possible only in
  hand-edited files since all machine-generated values come from the closed
  `HarnessSettings.name`) now hard-fail; a registry entry carrying such a
  value makes `load_registry` fail closed, blocking `register_project` for
  every project until hand-fixed (`project_config.py:108`,
  `project_registry.py:41-62`). This corrects the task's earlier
  compatibility claim ("changes no valid existing file" holds only for
  canonically generated values). Behavior is the operator-approved
  closed-literal semantics (unknown literals rejected, fail-closed, no
  leak) and no acceptance criterion is violated. Proposed disposition:
  accept as recorded residual; final context handoff states the narrowing
  honestly. Optional future hardening (not in this cycle): a negative load
  test locking padded-agent rejection.

### Informational (accepted residuals)

- K-02 (CORR002-INF-01 + QA-CORR002-INF-02 merged): the `choose_agents`
  test double in `tests/test_init.py:103-107` retains `harness: str`, and no
  repo test calls the real `choose_agents` implementations (both probed
  correct for Claude Code). Annotation-only D-01 change; runtime risk nil.
- K-03 (QA-CORR002-INF-01 + RV2-C002-I-01 merged): negative-case matrix is
  narrow (one unknown agent, one spaced model); padded `model` values are
  trimmed-and-accepted exactly as the pre-change validator behaved, so the
  criterion wording ("whitespace in model rejected") is imprecise for
  padding only. Behavior probe-verified; accept residual.
- K-04 (CORR002-INF-02 + RV2-C002-I-03 merged): parallel pre-existing
  harness representations remain outside scope (`SUPPORTED_HARNESSES`
  frozenset in `install/contracts.py:17-19`, plain `str` harness fields),
  and the OpenCode->Codex mismatch direction remains untested (all other
  directed pairs covered). Accepted residuals.

### Operator disposition

Approved by the operator on 2026-12-09 with residuals accepted: K-01 is
recorded as an accepted fail-closed narrowing residual, and K-02..K-04 as
accepted Informational residuals. Final context-reviewer handoff follows
(updating the C-01 records in `.harpia/context/` from residual to fixed,
with the K-01 narrowing stated honestly), then architect review of the
context diff, finalization of the whole 012 chain as promoted, and
commit/push only with separate explicit operator confirmation. No further
corrective cycle without a new explicit operator decision. This task is
promoted and archived; chain: 012 deprecated -> CORR-001 deprecated ->
CORR-002 promoted.
