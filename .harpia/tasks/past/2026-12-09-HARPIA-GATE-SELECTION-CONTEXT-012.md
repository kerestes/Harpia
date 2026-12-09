---
signature_version: 2
task_id: HARPIA-GATE-SELECTION-CONTEXT-012
kind: standard
status: deprecated
date: '2026-12-09'
module: engine
objective: Enrich select_gates with bounded objectives context and propagate reviewer
  models through dev setup and stack materialization
scope_summary: Enriched per-gate questions, bounded objectives.md append with core
  bootstrap, shared reviewer-model assignment wired into dev setup and implement_stack
keywords:
- dev-setup
- gate-selection
- implement-stack
- objectives-context
- reviewer-models
- select_gates
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001.md
accepted_findings:
- f-01
- f-02
- f-03
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/012-gate-selection-context-and-reviewer-model-diversity.md
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-09"
    authorized_by: operator
    scope: "Correct F-02 (required: harness-bound snapshot filtering in implement_stack) with F-01 and F-03 as trivial riders. F-04-F-07 are opportunistic non-blocking test additions only."
    replacement_task: ".harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001.md"
    accepted_findings:
      - F-01
      - F-02
      - F-03
    skipped_stages: []
    reason: "The operator authorized a corrective cycle after the consolidated review. F-02 was additionally verified against per-harness model-field behavior (official Claude Code docs, a Docker Codex runtime probe with the operator-authorized OpenRouter free model, and a local OpenCode probe)."
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: Operator launched the canonical cycle on 2026-12-09
  ("pode lancar o ciclo canonico") and, in the same session, explicitly
  selected the optional gates `mcp-specialist` and `qa-engineer` and accepted
  the five recorded decisions below (Q1-Q5). On 2026-12-09 the operator
  authorized a corrective cycle for F-01, F-02, and F-03, with F-04-F-07 as
  opportunistic non-blocking test additions only.
- Origin task: none (planned future card 012, based on card-001-era live
  gate-selection experiments recorded in that card)
- Replacement task: `.harpia/tasks/past/2026-12-09-HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001.md`

## Objective

Two related improvements to reviewer/gate launching:

1. `select_gates` classifies gates from enriched per-gate questions plus a
   bounded project objectives context instead of bare role names and the task
   header alone.
2. Reviewer model diversity works in `harpia dev setup` and stack
   materialization: installed/project model preferences reach the generated
   `reviewer`/`reviewer-2` native definitions instead of being dropped, so
   reviewers no longer silently launch on the session default model.

## Context and approved decisions

Verified current facts (2026-12-09 inspection):

- `src/harpia/engine/use_cases/select_gates.py:64-80` builds each question
  from `allowed[gate_id].role` only and sends only the validated task header
  as decider state. Selection semantics: `yes` suggests, `no` omits,
  `unclear` includes with operator confirmation, provider/setup failure
  returns `pending`.
- `src/harpia/tasks/gate_selection.py:38-69` already owns the containment
  pattern to reuse (resolve, `relative_to` project root, reject symlink,
  require regular file, never send task body).
- `AgentEntry` (`src/harpia/agents/models.py:63-73`) has no `description`;
  canonical gate descriptions live in `libraries/agents/*.md` frontmatter.
  Enriched wording is therefore data in the `select_gates` use case, per the
  future card.
- Existing size contracts: serialized header <= 4096 bytes
  (`src/harpia/tasks/signing.py:25`); finding-review context budget 5000
  chars (`src/harpia/engine/use_cases/review_findings.py:108-109`). The
  decider has no own state budget; providers flag `state_truncated`, which
  `select_gates` already maps to `pending`.
- Reviewer model assignment exists only in `plan_reviewer_materialization`
  (`src/harpia/agents/materialization.py:118-216`): project models win over
  installation models, at most two (else `ValueError`), index assignment to
  reviewer/reviewer-2, one model shared by both, omitted when no source.
  Emission per format already proven: OpenCode/Claude Code frontmatter
  `model:` via `_yaml_string`, Codex TOML `model = "..."` via `_toml_string`.
- `_developer_agent_file` (materialization.py:677-725) and
  `_stack_agent_file` (585-634) emit no model field and take no model
  parameter; `plan_developer_profile_materialization` (728+) and
  `plan_stack_agent_materialization` (814+) have no model pass-through.
- `dev_setup.py` loads global config (line 191) but calls the planner three
  times without models (lines 203-205, 236-241, 257-262) and normalizes
  project metadata to `agents=[]` (line 112). `implement_stack.py` loads
  global config (line 70) and project config (line 76) but passes no models
  (line 96).
- Global schema allows up to 3 model preferences
  (`src/harpia/config/global_config.py:84`; `MAX_MODEL_PREFERENCES = 3` in
  `src/harpia/install/contracts.py:20`), while `harpia init` interactively
  guards >2 (`initialize_project.py:216-219`). Dev setup/stack currently
  ignore preferences, so valid 3-preference installations work today.
- Init scaffolding of context documents is a hardcoded tuple in
  `_context_sources` (`initialize_project.py:172-180`); `pyproject.toml:121-127`
  lists the five current context templates as data-files.
- Bootstrap of project context is agent-contract driven, not code driven:
  planner/adopter call the materialized `context-reviewer` after successful
  `implement_stack` with an explicit bootstrap prompt carrying the confirmed
  brief and decisions (`libraries/agents/planner.md:37-60`,
  `adopter.md:75-103`); `context-reviewer.md` bootstrap mode and
  `libraries/skills/context-maintenance/SKILL.md:30-35` operate on "the core
  context documents" as defined by the index catalog. The planner/adopter
  prompts already say "create or update the core `.harpia/context/` documents
  and index" and need no change once `objectives.md` is core.
- Preservation semantics already exist: dev setup replaces exact generated
  targets only after explicit confirmation (`dev_setup.py:143-163,247-254`);
  stack materialization preserves existing targets
  (`materialization.py:826-829`).

Operator decisions recorded at activation (2026-12-09):

- Q1 (objectives append bound): cap of 4096, aligned with the signed-header
  cap, with deterministic truncation; the exact bound is tested.
- Q2 (objectives status): `.harpia/context/objectives.md` becomes a fifth
  Core context document, created by `harpia init` from template, listed as
  Core in the template index catalog, and bootstrapped/maintained by the
  `context-reviewer` like other core documents. This supersedes the previous
  "init creates only the four core documents" wording for templates; the
  governing decision record is updated through the final context handoff.
- Q3 (>2 preferences in dev setup/stack): slice installation preferences to
  the first two (`[:2]`) at those pass-through points only (best-effort, no
  new failure mode on valid 3-preference installations); the shared helper
  keeps the existing >2 `ValueError` semantics used by the init path.
- Q4 (whitelist): expanded beyond the future card exactly as listed under
  Permitted files, because init scaffolding and bootstrap cannot otherwise
  happen.
- Q5 (sequencing): isolated canonical cycle before card 006; no MCP
  contract/signature changes in this task.

Live-experiment evidence (from future card 012, 2026-12-09): enriched
questions + objectives context produced the exact expected gate set
(`security-reviewer`, `mcp-specialist`, `qa-engineer`) on both Jev and
Ollaya/winnow:e4b; bare questions + header-only did not. These are
experiment evidence, not routine regression tests.

## Scope and non-goals

### Included

- Enriched `select_gates` question construction with per-gate scope/guardrail
  text derived from the canonical gate descriptions; deterministic unit
  coverage of the exact generated questions/state with fake services.
- Bounded objectives loading: fixed-path append of at most 4096 characters
  from `.harpia/context/objectives.md` after the signed header; missing,
  unreadable, symlinked, or non-regular file falls back to header-only
  state and never fails or pends selection. Task body, secrets, and
  credentials are never included (only that fixed file is read).
- `objectives.md` template in project scaffolding (marked as unverified
  starter content like the other templates), `pyproject.toml` data-files
  entry, Core listing in the template context index, and catalog consistency
  in loader/context references.
- Bootstrap/maintenance instruction: `context-reviewer` contract and the
  context-maintenance skill name `objectives.md` as a core document filled
  during bootstrap from the confirmed brief/decisions plus repository
  evidence, with unknowns left explicit and never invented.
- Shared reviewer-model assignment helper extracted from
  `plan_reviewer_materialization` (behavior unchanged there); wired through
  `plan_developer_profile_materialization` (via `dev setup`, installation
  preferences sliced `[:2]`) and `_stack_agent_file`/`implement_stack`
  (project snapshot models win over installation preferences, sliced
  `[:2]`), emitting `model:` in OpenCode/Claude Code frontmatter and `model`
  in Codex TOML using the existing serializers. Only `reviewer`/`reviewer-2`
  receive a model field.
- Architect instruction update: reviewer launches resolve the pair's models
  from the materialized definitions / preferences and pass them explicitly
  where the harness launch API requires an explicit model, disclosing when
  cross-family diversity cannot be achieved.

### Excluded

- Changing gate-selection semantics/outcomes policy (yes/no/unclear/pending).
- MCP tool signature/schema changes or other contract evolution (card 006).
- Removing `directory` from `decide_stack` (card 006 owns contracts).
- Persisting model preferences into project metadata beyond today's
  `agents[]` snapshot semantics; no new global config fields.
- Adding `model` fields to any agent other than `reviewer`/`reviewer-2`.
- Provider catalog validation or cross-harness model-ID translation; model
  identifiers remain opaque pass-through strings.
- Automatic backfill of `objectives.md` into existing projects (init refuses
  existing `.harpia`; `select_gates` falls back header-only there).
- Live-provider accuracy suites as regression tests.

## Permitted files

- `src/harpia/engine/use_cases/select_gates.py`
- `src/harpia/tasks/gate_selection.py` (bounded objectives loading only)
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/dev_setup.py` (model pass-through only)
- `src/harpia/engine/use_cases/implement_stack.py` (model pass-through only)
- `src/harpia/engine/use_cases/initialize_project.py` (add `objectives.md`
  to `_context_sources` only; Q4 expansion)
- `templates/project/.harpia/context/objectives.md` (new)
- `templates/project/.harpia/context/index.md` (Core row + catalog row +
  creation-count wording; Q2/Q4 expansion)
- `pyproject.toml` (data-files entry for the new template only)
- `libraries/agents/architect.md` (launch-model instruction only)
- `libraries/agents/context-reviewer.md` (objectives bootstrap/maintenance
  only; Q4 expansion)
- `libraries/skills/context-maintenance/SKILL.md` (bootstrap paragraph naming
  `objectives.md`; Q4 expansion)
- `libraries/skills/context-review/SKILL.md` (only if a one-phrase objectives
  evidence note is needed in the bootstrap plan; Q4 expansion, conditional)
- Directly related tests: `tests/test_gate_selection.py`,
  `tests/test_mcp_gate_selection.py`, `tests/test_agent_materialization.py`,
  `tests/test_dev_setup.py`, `tests/test_init.py`,
  `tests/test_skill_packaging.py`, `tests/test_mcp_implement_stack.py`,
  `tests/test_context_review_bootstrap.py` (Q4 expansion)

Not permitted: any other source, adapter (CLI/MCP), catalog, skill, or agent
file; `.harpia/context/**` of this repository (final context-reviewer
handoff only); generated `.opencode/` output.

## Acceptance criteria

- [ ] `select_gates` sends enriched per-gate questions; a deterministic fake
  service test captures the exact question/state shape, including the
  objectives append and its 4096 bound.
- [ ] A project without `objectives.md` behaves exactly as header-only; a
  project with it includes only the bounded excerpt, never the task body or
  any credential (sentinel-tested); missing/unreadable/symlinked objectives
  never fails or pends selection.
- [ ] Fresh projects scaffolded by `init` contain `objectives.md`; packaging
  includes it; template index lists it as Core and loader/context catalog
  references stay consistent.
- [ ] Bootstrap contract: `context-reviewer` agent/skill instructions name
  `objectives.md` as a core document filled from the confirmed brief during
  bootstrap, asserted by `test_context_review_bootstrap.py`.
- [ ] With global preferences `[modelA, modelB]`, `dev setup` generates
  reviewer=modelA and reviewer-2=modelB native definitions in all three
  harness formats (parsed YAML/TOML assertions); with three preferences the
  first two are used without error; with one preference both reviewers share
  it; with none the field is omitted (current behavior preserved).
- [ ] The same assignment holds for stack-materialized reviewer definitions,
  with project snapshot models taking precedence over installation
  preferences.
- [ ] Pre-existing model-less native files are preserved without confirmed
  replacement and regenerated with models only after confirmation.
- [ ] Architect instructions require explicit reviewer model resolution at
  launch and disclosure when diversity is unavailable.
- [ ] No MCP tool signature/schema changes; existing selector semantics
  (yes/no/unclear/pending) intact, covered by existing tests.
- [ ] Init-path reviewer materialization behavior unchanged (existing model
  precedence/order/omission tests pass unmodified in expectation).

## Verification

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_init.py tests/test_skill_packaging.py tests/test_mcp_implement_stack.py tests/test_context_review_bootstrap.py`
  — focused perimeter for both axes; expected: all pass.
- `.venv/bin/python -m ruff check src/harpia/engine/use_cases/select_gates.py src/harpia/tasks/gate_selection.py src/harpia/agents/materialization.py src/harpia/engine/use_cases/dev_setup.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/initialize_project.py`
  — expected: clean.
- `.venv/bin/python -m mypy src/harpia/engine/use_cases/select_gates.py src/harpia/agents/materialization.py src/harpia/engine/use_cases/dev_setup.py`
  — expected: clean (strict config).

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — complete suite; architect runs it after
  the implementer perimeter passes and before launching reviewers/gates.
  Every declared test must pass; no waiver by focused-suite success.
- `git diff --check` — expected: clean.

### Other checks

- Use synthetic model identifiers and fake decision services only; no live
  provider calls. Live-provider comparisons remain operator-run experiments.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do
  not rerun repository test suites unless the architect explicitly
  authorizes the exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/HARPIA-GATE-SELECTION-CONTEXT-012/` workspaces
  without modifying the repository.
- Application/test changes after the architect's passing suite invalidate
  that evidence and require the architect to rerun the full suite before
  promotion.

## Optional gate selection

- Operator-selected gates for this cycle (explicit operator choice,
  2026-12-09): `mcp-specialist`, `qa-engineer`. The operator selected them
  directly instead of delegating selection to the `select_gates` tool; that
  selector was therefore not invoked for this launch (recorded here, not
  claimed as a passed check).
- Ollaya gate answers: not applicable (operator selection recorded above).
- Suggested gates: `mcp-specialist`, `qa-engineer` (operator-selected).
- Operator confirmation for unclear results: not applicable.
- The independent reviewer pair and the final context-reviewer remain
  separate and mandatory.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Advisory `harpia_review_findings` run by the
  architect on F-01..F-07 before recording disposition: overall status
  `human_review_required`, zero alerts, every finding diagnostic
  `review_context_unavailable` (model `jev-1.14.0`). No finding was thereby
  cleared or confirmed by the tool; dispositions rest on the four
  independent review reports and probes recorded above.
- Finding-analysis limitations: review context unavailable from the
  provider in this run; treated as unavailable evidence, not as a pass
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer` (role named by future card 012)
- Independent reviewers: `reviewer` and `reviewer-2` (initial reports
  isolated; neither receives the other's report before completing its own)
- Optional gates launched: `mcp-specialist`, `qa-engineer` (operator-selected)
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion. Its handoff also creates/populates this repository's
  `.harpia/context/objectives.md` and aligns index/decisions wording with Q2,
  under architect review of the context diff.
- Model-family diversity disclosure: subagent launch model identity in this
  harness is not guaranteed to match materialized definitions; any
  cross-family claim must be disclosed as unknown unless evidenced. No
  explicit model is forced at launch by the architect in this cycle.

## Worktree plan

Not parallelized. Single session, single worktree, sequential axes
(gate-selection context, then reviewer-model wiring) inside one task.

## Risks and open decisions

- Q1-Q5 are decided and recorded above; no planning questions remain open
  for this task.
- Wording drift between the use-case question text and canonical gate
  descriptions: mitigated by exact-shape tests for all five gates.
- `objectives.md` is project-authored text sent to the decider: bounded
  excerpt, fixed single file, and a template warning keep secrets out by
  construction; no redaction is in scope.
- Pre-bootstrap `objectives.md` skeleton in init-only projects is generic
  starter text (marked unverified like other templates); harmless noise in
  the bounded excerpt.
- Stale model preferences materialize as-is and fail only at launch; this
  task adds no provider validation (accepted in future card 012).
- Refactoring the shared helper must not regress init-path behavior; the
  existing reviewer-model tests are the regression net.

## Completion evidence

Implementer (`backend-developer` role) reported completion within the
whitelist: 18 modified files + 1 new template
(`templates/project/.harpia/context/objectives.md`), TDD RED evidence for
every behavior change, implementer perimeter 136 passed (exit 0), Ruff and
mypy clean on the checked modules, `git diff --check` clean. Full suite not
run by implementer, per contract. No live providers used.

Architect verification on the current repository state (HEAD moved during
the cycle from `8b9ae0d` to `a268c7a` via `42749ae` and `a268c7a`; the
implementer's uncommitted changes sit on top and were verified as-is):

- `.venv/bin/python -m pytest -q` -> exit 0, 909 passed in 320.43s, no
  warnings shown.
- `.venv/bin/python -m ruff check <6 task source files>` -> exit 0, all
  checks passed.
- `.venv/bin/python -m mypy src/harpia/engine/use_cases/select_gates.py src/harpia/agents/materialization.py src/harpia/engine/use_cases/dev_setup.py`
  -> exit 0, no issues in 3 files.
- `git diff --check` -> exit 0.
- Architect spot-inspection: `load_objectives_excerpt` containment and
  4096-char cap, enriched per-gate question data, intent of the remaining
  diff per implementer report, whitelist compliance of changed paths.

Independent reviews launched in parallel (isolated initial reports):
`reviewer`, `reviewer-2`, `mcp-specialist`, `qa-engineer`. Reviewers/gates
were instructed not to rerun repository suites (architect evidence above),
to inspect code/tests/diff directly, and to treat the implementer report as
unproven claims. Model-family identity of subagent launches in this harness
is unknown; no cross-family diversity is claimed.

## Deviation report and operator disposition

Consolidated from four isolated reports (`reviewer`, `reviewer-2`,
`mcp-specialist`, `qa-engineer`), deduplicated and adjudicated against the
code. No Critical or High findings. Finding analysis
(`harpia_review_findings`, advisory) is pending and runs before the operator
disposition is recorded; automatic correction/promotion remain false.

### Medium

- F-01 (QA012-001 = REV1-LOW-001, duplicate merged; confirmed): symlink-loop
  `objectives.md` raises `RuntimeError` from `Path.resolve()`
  (`src/harpia/tasks/gate_selection.py:52`, caught tuple at `:57` lacks
  `RuntimeError`; `is_symlink()` check at `:54` runs after resolve; call site
  `select_gates.py:128` is outside the pending-mapping try). Violates
  acceptance 2 ("symlinked objectives never fails selection") and the
  loader's own "never raises" contract; MCP surface degrades to a generic
  `ToolError`. Two independent probes confirmed. `reviewer-2` did not probe
  loops and rated criterion 2 satisfied; the confirming probes prevail.
  Proposed disposition: corrective fix (add `RuntimeError` to the except
  tuple and/or check `is_symlink()` before resolving, plus loop test cases)
  or explicit operator acceptance as residual.

### Low (confirmed)

- F-02 (QA012-002, also REV2-I-6 in part): `implement_stack.py:96-104`
  applies project snapshot models ignoring `declaration.agent` versus the
  global materialization harness; probe confirmed Codex snapshot models
  emitted into OpenCode definitions on harness mismatch. New behavior from
  model pass-through. Proposed: filter `declaration.agent == harness` plus a
  mismatch test, or recorded acceptance.
- F-03 (REV2-L-1): `select_gates.py:129` concatenates header + excerpt
  without separator guard; a header whose closing `---` lacks a trailing
  newline fuses delimiter and excerpt (`---# Objectives`). State-readability
  only. Proposed: separator guard + shape test, or recorded acceptance.
- F-04 (QA012-003, partly REV1-INF-002/REV2-I-3): objectives fallback matrix
  in repo tests omits empty-file, unreadable-file, and
  intermediate-symlink cases; behavior probe-verified correct today.
  Proposed: add test cases (non-blocking).
- F-05 (QA012-004): repeat `dev setup` idempotency with models emitted is not
  asserted in repo tests (rerun test uses empty preferences); behavior
  probe-verified correct in all three harnesses. Proposed: extend
  preservation test with a no-change repeat run asserting no confirmation
  calls and byte-stable reviewer files (non-blocking).
- F-06 (QA012-005 = REV2-L-3, partly REV1-INF-002): end-to-end harness-format
  coverage for dev setup is OpenCode-only; three-format proof is compositional
  via planner-level tests. Proposed: parametrize e2e or record compositional
  rationale (non-blocking).
- F-07 (QA012-006 = REV2-L-2): bootstrap-contract and architect
  launch-instruction criteria are source-present but only fragmentarily
  test-locked (no "core document"/"confirmed brief" co-location assertion; no
  architect-paragraph assertion). Proposed: phrase-level assertions
  (non-blocking).

### Informational / accepted residuals / out of scope

- I-01 (REV1-INF-001): objectives loader reads whole file before truncating
  to 4096 chars; output bound correct, memory scales with file size.
- I-02 (QA012-007): redundant/unasserted test captures (pre-sliced planner
  case duplicating [A,B]; `options` recorded never asserted; sentinel
  assertions implied by exact equality); scope-less fallback question branch
  unreachable for current five gates and untested for a hypothetical sixth.
- I-03 (QA012-008 = MCP-INFO-001): a credential-shaped secret inside
  `objectives.md` itself is forwarded to the decider verbatim by design
  (fixed single file + template no-secrets warning; no redaction in scope).
- I-04 (REV2-I-1, partly QA012-003): intermediate symlink inside the project
  root can supply objectives (containment still enforced); matches the
  pre-existing header-loader pattern.
- I-05 (REV2-I-2): whitespace-only objectives appended verbatim; only empty
  falls back to header-only.
- I-06 (REV2-I-4): question wording is frozen by exact-shape tests, not
  derived from canonical gate resources; future canonical-text edits would
  not fail tests (accepted design).
- I-07 (REV2-I-5): context-maintenance refresh sentence slightly exceeds its
  "bootstrap paragraph" whitelist note; judged acceptable (permitted file,
  mirrors permitted context-reviewer edit).
- I-08 (MCP-INFO-002, REV2-I-6 in part): pre-existing items untouched by this
  task — generic open MCP output schemas (card-006 territory) and a duplicated
  sentence in `libraries/agents/architect.md:225-226`. Out of scope.
- Environment note: HEAD moved `8b9ae0d` -> `42749ae` -> `a268c7a` during the
  cycle; architect verification ran on the current state. This repository's
  own `.harpia/context/index.md` still lists four core documents by design;
  alignment is part of the final context-reviewer handoff.

### Rejected after verification

- R-01 (MCP-LOW-001, rejected): claimed `implement_stack` generic failure for
  hand-edited snapshots with >2 project model declarations. Rejected by
  evidence: `load_project_config` enforces at most two agent declarations
  (`src/harpia/config/project_config.py:304-305`), so >2 declarations cannot
  reach `_resolve_reviewer_models` through the supported loader; an invalid
  hand-edited file already fails earlier at config validation.

### Post-report architect verification (F-02 harness behavior, F-01 framing)

At the operator's suggestion, Codex runtime behavior was probed in a
disposable Docker image (node:22-slim + `@openai/codex`, Codex v0.175.0) with
the OpenRouter free model `meta/muse-ember-1.1:free` (operator-authorized;
credential never printed), synthetic project under
`/tmp/opencode/task012-codex-probe2/`, repository untouched (19 porcelain
lines before and after):

- Baseline valid `model` in `.codex/agents/reviewer.toml`: session runs,
  replies correctly.
- Unknown field (`bogus_field`): Codex warns "Ignoring malformed agent role
  definition: ... unknown field `bogus_field`" and drops that definition;
  session and other agents unaffected.
- Wrong-namespace `model = "codex-model-a"` with forced spawn: definition
  loads and spawns; the subagent call fails at the provider ("not a valid
  model ID", HTTP 400); parent session survives and reports the error.
- Claude Code (official docs, not installed locally): `model` is a supported
  frontmatter field (aliases/full IDs/`inherit`); unrecognized fields are
  ignored without error; blocked/invalid models fall back per the documented
  model order (allowlist substitution, env, parent model). Known upstream
  bugs report the field sometimes being ignored (inherit) — degradation,
  not breakage.
- OpenCode (local probe in /tmp, `opencode debug agents`): a
  `provider/model`-shaped ID loads parsed; a shapeless ID
  (`codex-model-a`) makes the agent silently absent from the listing.

Conclusion: a wrong-namespace model ID never breaks the harness/session; it
breaks or silently removes that reviewer invocation (silent drop in
OpenCode/Codex-unknown-field, spawn error in Codex, graceful fallback in
Claude Code). Omitting `model` (inherit) is safe on all three. The adapted
multi-harness fix remains: in `implement_stack`, filter project snapshot
declarations by `declaration.agent == harness` before precedence resolution
(global preferences are already bound to the target harness by
construction); no per-harness format/catalog validation is added.

Operator threat-model note on F-01 (recorded 2026-12-09): symlink-loop
`objectives.md` is local and self-inflicted (fail-closed before any read;
an actor with write access to the user's machine needs no Harpia breach).
F-01 is therefore a robustness defect, not a security issue; the one-line
fix is an optional rider if a corrective cycle opens for F-02, otherwise
explicit residual acceptance is reasonable. F-04-F-07 (test-coverage items)
are non-blocking by operator direction: unit tests lock deterministic
function behavior with synthetic fixtures, never real-world/live values.

### Operator disposition

Corrective cycle authorized by the operator on 2026-12-09 ("concordo pode
lancar o ciclo de correcao") for F-01, F-02, and F-03, with F-04-F-07 as
opportunistic non-blocking test additions only. This task is deprecated and
preserved here without history rewrite; the corrective replacement is
`HARPIA-GATE-SELECTION-CONTEXT-012-CORR-001`. Informational findings and
R-01 (rejected) are outside the corrective scope. No promotion of this
original task.
