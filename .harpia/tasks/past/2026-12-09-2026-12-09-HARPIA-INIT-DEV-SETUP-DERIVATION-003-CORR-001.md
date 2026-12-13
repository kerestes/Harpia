---
signature_version: 2
task_id: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003-CORR-001
kind: corrective
status: promoted
date: '2026-12-09'
module: src/harpia/engine
objective: 'Correct the accepted Low findings of derivation task 003: pin edge-branch
  tests, deduplicate coordination helpers, and clarify CLI/engine wording with no
  semantic changes.'
scope_summary: 'Correction only for DEV-003-001 to DEV-003-005, DEV-003-009 and DEV-003-011
  of the origin task: shared coordination helpers, pinning tests, and operator-facing
  wording in init/dev-setup and CLI; no behavior redesign.'
keywords:
- coordination-index
- corrective
- derivation
- dev-setup
- init
origin_task: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003
replacement_task: null
accepted_findings:
- dev-003-001
- dev-003-002
- dev-003-003
- dev-003-004
- dev-003-005
- dev-003-009
- dev-003-011
result_summary: Derivation-aware harpia init and harpia dev setup implemented on the
  schema-v2 coordination index with best-effort registration (no rollback), shared
  coordination helpers, flow-aware CLI wording, and discriminating pinning tests.
  Origin Low findings corrected; CORR-DEV-001 resolved by an operator-authorized architect-direct
  fix; CORR-DEV-002 to 005 remain accepted Informational residuals.
verification_summary: Architect full suite .venv/bin/python -m pytest -q = 995 passed
  exit 0 in 275.92s no warnings after the direct CORR-DEV-001 fix (corrective perimeter
  161 passed and pre-fix rerun 992 passed recorded in the task); ruff and mypy clean
  on the touched scope; corrective reviewers and qa gate approve with findings only;
  final context-reviewer handoff reviewed by the architect before promotion.
source_path: .harpia/tasks/past/2026-12-09-2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003.md
---

## Lifecycle events

```yaml
events:
  - type: previous-task-deprecated-and-archived
    task_id: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003
    archived_at: .harpia/tasks/past/2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003.md
    replacement_task: 2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003-CORR-001
```

## Status and authorization

- Status: promoted corrective task. The combined origin+corrective
  implementation is promoted by this task; the origin task itself remains
  archived as `deprecated` with its full history preserved. Operator approved
  promotion on 2026-12-09 after the passing architect-direct test gate and
  the architect-reviewed final context-reviewer handoff, accepting
  CORR-DEV-002…005 as Informational residuals.
- Type: corrective
- Authorization: Origin task
  `2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003` is archived at
  `.harpia/tasks/past/2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003.md` as
  `deprecated`, with `replacement_task` pointing here and its full deviation
  report preserved. After receiving that report, the operator judged that the
  Low findings collectively justify a corrective cycle and said "pode lancar
  o ciclo de correçao" on 2026-12-09, approving the architect-proposed
  correction scope below. This authorizes only this task's scope.
- Origin task: `.harpia/tasks/past/2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003.md`
- Replacement task: none

## Objective

Correct only the accepted findings DEV-003-001…005, DEV-003-009, and
DEV-003-011 from the origin task's consolidated deviation report, with no
semantic, contract, or decision changes (operator decisions Q1–Q4 and the two
conforming interpretations DEV-003-006/007 remain exactly as implemented):

1. Pin the interpretation/edge branches with discriminating tests (DEV-003-001,
   plus the exact-content oracle strengthening from DEV-003-010 that the
   approved scope folds in).
2. Replace the verbatim-duplicated coordination helpers in both use cases with
   one shared implementation plus unit coverage (DEV-003-002).
3. Clarify operator-facing wording: derivation prompt consequence (DEV-003-003),
   plain-language pending/unavailable output (DEV-003-004), ambiguity error
   count/assurance/recovery (DEV-003-005), and the missing-interaction message
   naming the required capability (DEV-003-011).
4. Remove the unreachable second-master guard in `dev_setup.py` (DEV-003-009).

## Context and approved decisions

- Origin implementation is present as the uncommitted 9-file working-tree diff
  on HEAD `4a0c5ca`; this corrective continues in the same tree. The origin
  architect suite evidence (965 passed) is **invalidated by any change here**
  and must be rerun before re-review; it does not carry over.
- Origin deviation report (in the archived task) is the source of the accepted
  findings; reviewers' supplemental probes already confirmed the current
  behavior of every branch this task pins — this task changes evidence,
  structure, and wording, not decisions.
- Explicitly out of scope: DEV-003-006/007 behavior (accepted conforming
  interpretations; only tests are added), DEV-003-008 (MCP protocol note;
  carried in the archived record for card 006, no code), fixture renames from
  DEV-003-010 beyond the exact-content assertion strengthening.

## Scope and non-goals

### Included

- One shared implementation of the derivation-source and
  registration-outcome-mapping helpers for both use cases, located in
  `src/harpia/config/coordination_index.py` (this corrective expressly
  authorizes that module beyond the origin task's lookup-only limit); both
  private copies deleted; unit tests covering the full mapping table and the
  Q3 source selection (master known; master unknown → smallest `instance_id`).
  Callers keep their existing empty-family guards; helper behavior on a family
  with instances is unchanged.
- Pinning tests: empty-family explicit failure before writes in both flows
  (init does not ask the derivation question); subdir-locator heal in
  `dev setup`; pre-seeded legacy `projects.yml` byte-untouched by init and
  dev setup; CLI-level `pending` success output; dev-setup Q3 fallback
  derivation with master unknown; dev-setup post-write `pending`
  (write-failure) and unsupported-schema `unavailable` mapping; exact-content
  assertion for kept replacements.
- Wording: derivation prompt states both answer consequences before asking
  (default still No); pending/unavailable CLI output maps every diagnostic
  token to a plain-language phrase (token retained), states the local result
  is valid, and gives a next step without promising automatic healing for
  conflict/duplicate outcomes; ambiguity and no-known-instance errors in both
  flows include the match count where applicable, a nothing-was-written
  assurance, and the per-flow recovery direction; the missing-interaction
  derivation guard/message names the derivation confirmation.
- Removal of the unreachable found-instance second-master guard in
  `dev_setup.py`; the reachable not-found second-master protection and its
  tests remain.

### Excluded

- Any identity, derivation, registration, or coordination semantics change;
  any change to decisions Q1–Q4 or interpretations DEV-003-006/007.
- Result-contract changes (`coordination` / `coordination_diagnostic` fields
  stay as-is), `InitInteraction` protocol changes, MCP changes, legacy
  registry changes, new CLI flags/options.
- Informational findings DEV-003-006/007/008/010 beyond the test pinning and
  exact-content oracle stated above.

## Permitted files

- `src/harpia/config/coordination_index.py` (shared helpers only)
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/adapters/cli/app.py` (wording/output only)
- `tests/test_init.py`
- `tests/test_dev_setup.py`
- `tests/test_coordination_index.py`
- `tests/test_cli.py`

Prohibited: `requests.py`, `project_config.py`, `project_registry.py`,
`paths.py`, `project_origin.py`, MCP adapters/dispatcher and all other engine
use cases, install/catalog/libraries content, and every context file (the
final context-reviewer may edit only `.harpia/context/**`). If a permitted
change appears to require editing a prohibited file, stop and report instead.

## Acceptance criteria

- [ ] Both use cases use one shared derivation-source/outcome-mapping
      implementation from the coordination module; the verbatim private copies
      are gone; unit tests pin the full mapping (registered/already/healed →
      `registered`; unavailable+corrupt/unsupported → `unavailable`;
      write-failed/conflict/duplicate → `pending`, diagnostic preserved) and
      Q3 source selection.
- [ ] Empty-family (no master, no instances) init and dev setup fail
      explicitly before writes with nothing created; init never asks the
      derivation question in this case; index unchanged.
- [ ] Dev setup with an indexed locator inside the current root preserves the
      identity and heals (no duplicate-copy failure); a true other-root copy
      still fails pre-write (existing test remains).
- [ ] A pre-seeded legacy `projects.yml` is byte-identical after both init and
      dev setup; replaced-file assertions compare exact expected content.
- [ ] Dev-setup derivation with master unknown uses the smallest known
      `instance_id` as `derived_from`; dev-setup write-failure registration
      reports `pending` without rollback and unsupported-schema index reports
      `unavailable` with the corrupt/unsupported file preserved.
- [ ] CLI renders a truthful `pending` success line; every diagnostic token
      (`index_corrupt`, `unsupported_schema_version`, `index_write_failed`,
      `identity_family_mismatch`, `identity_role_mismatch`,
      `second_master_for_family`) and the no-diagnostic pending case render a
      plain-language phrase with the token retained where present, a
      local-valid statement, and a next step.
- [ ] The derivation prompt states, before the `[y/N]` choice, that No cancels
      initialization writing nothing and Yes creates this folder as a derived
      worktree instance; default remains No.
- [ ] Multiple-family and no-known-instance errors in both flows state the
      match count where applicable, that nothing was written, and the
      recovery direction for that flow.
- [ ] Missing-interaction derivation failures name the derivation
      confirmation as the required capability.
- [ ] The unreachable found-instance second-master guard is removed; the
      not-found second-master protection and all origin acceptance behaviors
      remain intact (origin focused suites pass unchanged except for the
      wording/helper updates above).

## Verification

Use temporary checkout copies and isolated registry/index roots; never the
installed index or real user checkouts.

### Implementer task-perimeter tests

- `.venv/bin/python -m pytest -q tests/test_init.py tests/test_dev_setup.py tests/test_coordination_index.py tests/test_cli.py`
  — focused coverage of the contracts above; all must pass.

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — architect reruns the complete suite
  exactly once after the implementer's perimeter evidence passes and before
  reviewers/gates are launched (the origin 965-pass evidence is invalidated
  by this correction). Exact command, exit code, warnings, and duration are
  recorded in this task.

### Other checks

- `.venv/bin/python -m ruff check src/harpia/engine src/harpia/config src/harpia/adapters/cli/app.py tests/test_init.py tests/test_dev_setup.py tests/test_coordination_index.py tests/test_cli.py`
- `.venv/bin/python -m mypy src/harpia/engine src/harpia/config src/harpia/adapters/cli/app.py`
- `git diff --check`

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/2026-12-09-HARPIA-INIT-DEV-SETUP-DERIVATION-003-CORR-001/`
  workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Before delegation, the architect passes only available registered optional gate
IDs and the repository directory to Harpia MCP `select_gates`; the tool reads
this task's signed header locally. The origin task's gate selection does not
carry over. If all answers are definite, launch with `yes` gates only and do
not ask for another selection confirmation. Include each `unclear` gate as
`yes` and ask the operator to authorize launch with the complete proposed
set. A pending result requires manual handling and never means “all gates” or
“no gates.” The independent reviewer pair and final context-reviewer remain
separate.

Reviewers and optional gates inspect architect-recorded verification evidence
and do not rerun repository test suites by default. They may perform
supplemental custom tests in isolated `/tmp/opencode/` workspaces. Any suite
run requires explicit architect authorization recorded in this task.

_Agent-registry verification (architect, before `select_gates`): the canonical
registry registers exactly the five optional gates `qa-engineer`,
`security-reviewer`, `mcp-specialist`, `database-reviewer`, and
`design-reviewer`; the harness exposes matching subagent types
(`backend-developer`, `reviewer`, `reviewer-2`, and the five gates)._

- Optional gates available to the selector: qa-engineer, security-reviewer,
  mcp-specialist, database-reviewer, design-reviewer
- Ollaya gate answers: qa-engineer: yes; security-reviewer: no;
  mcp-specialist: no; database-reviewer: no; design-reviewer: no
  (Harpia MCP `select_gates`, status `selected`, no unclear gates)
- Suggested gates: qa-engineer
- Operator confirmation for unclear results: not required (all answers
  definite; launch proceeds with the `yes` gates only)

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: advisory Harpia MCP `harpia_review_findings`
  called by the architect after consolidation with the 5 findings
  CORR-DEV-001…005 (directory = repository root). Overall status
  `human_review_required`; every per-finding status is
  `human_review_required` with diagnostic `review_context_unavailable`;
  alerts empty except CORR-DEV-005 (`SCOPE_CLAIM_INCONSISTENCY` on
  scope_relation — consistent with its out-of-scope disposition); model
  `jev-1.14.0`, no automatic correction or promotion.
- Finding-analysis limitations: recorded verbatim as a limitation; the
  advisory result is not a successful review, changed no severity, bypassed
  no reviewer/gate, and created no corrective work. Disposition rests
  solely with the operator.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: backend-developer (available in this harness; registered in
  `libraries/agents/registry.yml`)
- Independent reviewers: reviewer and reviewer-2; initial reports are isolated
- Optional gates available to the selector: qa-engineer, security-reviewer,
  mcp-specialist, database-reviewer, design-reviewer
- Ollaya gate answers: qa-engineer: yes; security-reviewer: no;
  mcp-specialist: no; database-reviewer: no; design-reviewer: no
- Suggested gates: qa-engineer (selected; launched after the architect
  full-suite rerun passes)
- Operator confirmation for unclear results: not required (all definite)
- Severity vocabulary: Critical, High, Medium, Low, Informational
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. Single serial corrective task continuing the origin task's
uncommitted working-tree diff; no worktree or branch creation is part of this
task. Do not start another corrective cycle without a new explicit operator
decision.

## Risks and open decisions

- Helper extraction must preserve byte-for-byte behavior of both copies
  (reviewer probes pinned the mapping); the empty-family guards stay in the
  callers, so the shared derivation helper is only called with a derivable
  family.
- Diagnostic plain-language mapping is CLI-adapter presentation only; engine
  diagnostic tokens and result fields do not change.
- Origin suite evidence (965 passed) is invalidated by design; promotion
  requires the corrective architect rerun.

## Completion evidence

- Implementer (backend-developer, corrective perimeter only, TDD recorded in
  its report): `.venv/bin/python -m pytest -q tests/test_init.py
  tests/test_dev_setup.py tests/test_coordination_index.py tests/test_cli.py`
  → 161 passed, exit 0; ruff on the touched engine/config/CLI/test scope →
  all checks passed; mypy `src/harpia/engine src/harpia/config
  src/harpia/adapters/cli/app.py` → success, 24 source files;
  `git diff --check` → exit 0. `requests.py` untouched in this round.
- Architect diff inspection (before the rerun): single shared
  `derived_from_instance_id` / `coordination_outcome` implementations in
  `coordination_index.py` (grep confirms no private copies remain in `src/`);
  prompt consequence sentences precede the `[y/N]` choice with default No;
  diagnostic phrase table covers all six tokens plus the no-diagnostic case
  with flow-appropriate next steps and no automatic-healing promise for
  conflict outcomes; ambiguity/empty-family errors in both flows state count,
  nothing-written, and recovery; missing-interaction messages name
  `confirm_derived_instance`; unreachable found-instance second-master guard
  removed with the reachable protection intact.
- Architect full-suite rerun (exactly once, before review launch; replaces
  the invalidated origin evidence): `.venv/bin/python -m pytest -q` →
  **992 passed in 307.51s, exit 0, no warnings reported**. Application/test
  files are frozen from this point; any later authorized change requires a
  new architect rerun.
- Origin evidence (perimeter 136 passed; full suite 965 passed in 336.51s)
  remains preserved in the archived origin task and does not carry over.
- Limitations: no live CLI run against a real user coordination index or real
  checkout (isolated temporary roots only); model-family diversity of
  delegated sessions is not exposed by this harness and is not claimed.
- Architect-direct micro-fix for CORR-DEV-001 (operator override, 2026-12-09:
  "sem subagentes" for the implementation; implementer delegation and
  reviewer/gate relaunch skipped for this fix and recorded as skipped
  validation): `_echo_coordination_state` gained keyword-only
  `retry_on_rerun` (default `False`); `dev setup` passes `True` ("rerunning
  dev setup will retry coordination"), `init` passes `False` ("will not be
  registered automatically" for unavailable/write-failed). Focused tests
  `tests/test_cli.py tests/test_dev_setup.py` → 53 passed; ruff/mypy on the
  touched files clean; `git diff --check` exit 0. Architect full-suite rerun
  after the fix: `.venv/bin/python -m pytest -q` → **995 passed in 275.92s,
  exit 0, no warnings reported**. CORR-DEV-001 is resolved by this fix;
  CORR-DEV-002…005 remain recorded Informational residuals. Final
  context-reviewer handoff launched per operator instruction after the
  passing tests.
- Final context-reviewer handoff completed and architect-reviewed: context
  updates limited to `.harpia/context/current_state.md`, `architecture.md`,
  `modules.md`, `decisions.md`, and a minimal status note in the temporary
  `architectural_migration.md` (document and catalog entry retained for
  card 011); `index.md` and `observability.md` deliberately unchanged and no
  conditional document warranted. Architect verified the diff against code,
  tests, and recorded evidence; the two stale-candidate bullets flagged by
  the context-reviewer are historical accepted-residual records correctly
  left untouched, and the same-name selection UX remains genuinely open.
  Final promotion disposition (accepting CORR-DEV-002…005 Informational
  residuals) pending operator approval.

## Deviation report and operator disposition

Consolidated by the architect from three isolated corrective reports —
reviewer (approve with findings), reviewer-2 (approve with findings),
qa-engineer (approve with findings). No Critical, High, or Medium findings.
All accepted origin findings DEV-003-001…005, DEV-003-009, and DEV-003-011
were verified resolved with discriminating tests and no semantic change.
Model-family diversity across delegated sessions is not exposed by this
harness and is not claimed.

### Low

#### CORR-DEV-001 — "will retry coordination" next step is unfulfillable for `init`

- Source: reviewer (CORR-REV-01), reviewer-2 (REV2-CORR-01), qa-engineer
  (QA-CORR-01) — independently confirmed by all three.
- File/line: `src/harpia/adapters/cli/app.py:326-359` (esp. 335-344), shared
  renderer called from both commands with no flow parameter.
- Violated criterion: corrective acceptance that pending/unavailable CLI
  output gives a truthful next step, and the architect Completion-evidence
  claim of flow-appropriate next steps.
- Evidence: for `unavailable` and `index_write_failed` the renderer promises
  "a later Harpia operation in this project will retry coordination". The
  only registration callers are one-shot `initialize_project.py:575` and the
  rerunnable `dev_setup.py:375`; rerunning `init` in an initialized folder
  fails pre-write (already-initialized conflict), and no other operation
  currently re-registers an initialized folder (`coordination_state_for`
  has no production caller). All three reviewers reproduced the exact
  rendered sentences by probe for init-produced states.
- Cause: one diagnostic-keyed next-step table shared by both flows; the
  retry wording is correct for `dev setup` and was carried into `init`.
- Impact: wording-only; local identity remains valid, no false registration
  claim, repair/writable first clause true. An `init` user may wait for an
  automatic retry that no current operation performs, leaving coordination
  pending indefinitely. The opportunistic retry described in the migration
  record is design intent for a later card (004), not current behavior.
- Potential solution: make the next step flow-aware (retry wording only for
  `dev setup` — e.g. "rerun dev setup" — and a non-promissory repair/manual
  step for `init`), or accept as a documented limitation until card 004
  wires opportunistic reconciliation. Any wording change invalidates the
  frozen 992-pass evidence and requires an architect rerun.
- Disposition: operator decided (2026-12-09) to correct this finding with a
  small architect-direct, flow-aware wording fix (~20 lines, no subagents for
  the implementation), explicitly overriding the canonical
  delegate-to-implementer step for this micro-fix; skipped validation is
  recorded here (no implementer delegation and no reviewer/gate relaunch for
  this fix), while the architect test gate and the final context-reviewer
  handoff still run per the operator's instruction. CORR-DEV-002…005 remain
  recorded residuals for the final promotion disposition.

### Informational

#### CORR-DEV-002 — Legacy-interaction `getattr` guard branch unpinned by a repo test

- Source: reviewer (CORR-REV-02), reviewer-2 (REV2-CORR-02, part),
  qa-engineer (QA-CORR-04).
- File/line: `src/harpia/engine/use_cases/initialize_project.py:425-430`;
  repo test at `tests/test_init.py:1029-1066` goes through
  `_MissingInteraction` (`interaction=None`) only.
- Violated criterion: evidence completeness for DEV-003-011 acceptance
  (behavior correct on all three paths per reviewer probes; pinning partial).
- Evidence: no repo test passes a structural interaction object lacking
  `confirm_derived_instance`; removing the guard (→ `AttributeError`) would
  pass current tests. The identical message literal is duplicated at the two
  sites (`:124-127`, `:427-430`).
- Cause: the canonical `_MissingInteraction` path was pinned; the defensive
  legacy-interactor guard was not.
- Impact: negligible today (terminal path always provides the method);
  future message-regression risk only.
- Potential solution: one test with a legacy stub interaction object
  (repository name supplied) asserting the named message and no writes.
- Disposition: proposed accept/defer (or fold into a micro-correction).

#### CORR-DEV-003 — No end-to-end `init` CLI `pending` rendering test

- Source: reviewer-2 (REV2-CORR-02, part), qa-engineer (QA-CORR-03).
- File/line: `tests/test_cli.py:290-333` (init CLI *unavailable*),
  `tests/test_dev_setup.py:867-898` (dev-setup CLI *pending*),
  `tests/test_cli.py:336-401` (renderer table), `tests/test_cli.py:391,401`
  (one near-tautological stub assertion in the table test).
- Violated criterion: none substantively — CLI-level pending is covered for
  dev setup end-to-end and for init by chaining (engine-pending test +
  renderer rows + init-unavailable e2e).
- Evidence: all three reviewers verified the chain; the init pending branch
  wiring specifically is the only unexercised end-to-end path.
- Cause: shared renderer pinned once for both flows.
- Impact: negligible residual wiring risk.
- Potential solution: one init CLI write-failure end-to-end test.
- Disposition: proposed accept/defer.

#### CORR-DEV-004 — Mapping table pins the 10 producible combos, not all 42 type-legal ones

- Source: qa-engineer (QA-CORR-02).
- File/line: `tests/test_coordination_index.py:1215-1240`;
  `src/harpia/config/coordination_index.py:316-338`.
- Violated criterion: none substantively — acceptance defines the mapping by
  outcome groups and all producible combinations are pinned with diagnostic
  preservation; qa probe over all 42 combinations confirms group behavior.
- Evidence: `CoordinationRegistrationResult` imposes no outcome/diagnostic
  pairing invariant, so non-producible combinations exist only for a future
  caller constructing them invalidly.
- Cause: producible-combination enumeration at the card-002 return sites.
- Impact: negligible.
- Potential solution: optionally parametrize catch-all rows.
- Disposition: proposed accept.

#### CORR-DEV-005 — Two pre-existing inequality oracles remain in an unrelated starter test

- Source: qa-engineer (QA-CORR-05).
- File/line: `tests/test_init.py:405-406`.
- Violated criterion: none within the folded DEV-003-010 scope — the
  specified kept-replacement test now compares exact bytes and modes.
- Evidence: garbage replacement content would pass those two assertions;
  exact planner content is elsewhere only substring-checked.
- Cause: pre-existing oracle outside the corrective scenario.
- Impact: negligible.
- Potential solution: exact-content compare via clean-init fixture bytes.
- Disposition: proposed accept/defer.

### Operator disposition

Operator approved promotion on 2026-12-09 ("pode promover"), accepting
CORR-DEV-002…005 as Informational residuals after the architect-direct
CORR-DEV-001 fix passed the focused tests and the architect full-suite rerun
(995 passed) and after the architect reviewed the final context-reviewer
handoff diff. No further corrective cycle was started.
