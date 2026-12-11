---
signature_version: 2
task_id: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
kind: standard
status: deprecated
date: '2026-12-11'
module: reviewer-models
objective: Resolve reviewer models at runtime via MCP and review optional gate taxonomy
  labels, phases A+C of planned card 012 with update lifecycle excluded
scope_summary: Runtime reviewer-model resolver via engine/MCP with project-then-global
  positional source and none semantics; architect launch and session-reuse contract;
  gate label and selection-wording review keeping canonical IDs; directly related
  tests; update lifecycle excluded
keywords:
- gate-taxonomy
- mcp
- reviewer-models
- runtime-resolution
origin_task: null
replacement_task: HARPIA-SPECIFIC-GATE-PALETTE-013
accepted_findings: []
result_summary: 'Blocked/superseded by operator direction, not approved complete and
  not a corrective cycle: runtime reviewer-model resolver and descriptive generic
  gate labels implemented and suite-verified, but taxonomy direction superseded by
  the specific-13 palette experiments and L4 decoupling carried to replacement task
  HARPIA-SPECIFIC-GATE-PALETTE-013; finding R2-RESOLVER-001 operator-rejected as overengineering.
  Promoted via on-disk engine dispatcher because the live MCP server process predates
  promote_task.'
verification_summary: Implementer perimeter 231 passed plus ruff/mypy clean; architect
  complete suite run 1 failed 1 bootstrap wording test, run 2 after wording-only correction
  1335 passed exit 0; reviews consolidated via resume_findings (security and mcp gates
  zero findings), advisory recorded human_review_required/finding_malformed as limitation;
  final context-reviewer handoff completed and diff validated by architect.
source_path: .harpia/tasks/future/012-reviewer-models-update-lifecycle-and-gate-taxonomy.md
---

# Task HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012: runtime reviewer models (A) + gate taxonomy (C)

## Authorization and governing records

- Source card: `.harpia/tasks/future/012-reviewer-models-update-lifecycle-and-gate-taxonomy.md`
  (planned; this signed task is its activation for phases A and C only).
- Operator authorization (2026-12-11, this session): launch the canonical
  cycle for phases **1 (A)** and **3 (C)** only; phase 2 (B, update lifecycle)
  is **excluded** from this cycle by explicit operator override. Acceptance
  criteria B of the source card are not in scope here and are not claimed.
- `sign_task` receipt: outcome `created`, header_sha256
  `253455adb67325c151a55bd669f19c15953531cc3e12a35f03226a3fc634b006`,
  coordination `registered`; file was absent before signing (no overwrite).
- Merge check before signing: HEAD `125b6ca` (promote_task, also on
  `dev/skills`; `main` ahead 1 of origin) is additive in the shared seams
  (architect.md promotion flow, dispatcher/requests, MCP contracts/translator/
  server) and does not change reviewer-model resolution or gate registry/
  selection scopes. Implementer must re-read those seams at HEAD before
  editing. Pre-existing unrelated dirty file `.harpia/tasks/future/README.md`
  is outside this task and must not be touched.

## Operator decisions recorded 2026-12-11

1. **Runtime MCP resolver is the single launch-time source of truth** for the
   reviewer pair's models. Materialized native `model:` fields are generated
   evidence only; drift between materialized files and live resolution must be
   detectable/reported, never silently trusted. The architect contract in
   `libraries/agents/architect.md` must be revised accordingly (replacing the
   current materialized-field-first instruction) with a paragraph stating:
   reviewers are launched only after resolving through the MCP function;
   pass each model explicitly per launch; record requested vs. attested; the
   resolution may be **reused within the same session** (e.g. a corrective
   cycle in the same session does not re-call it when the assignments are
   already known); a new session resolves again.
2. **Precedence (positional, single-source):** 1st model → `reviewer`,
   2nd model → `reviewer-2`. Source order: project declarations
   (`.harpia/project.yml`, harness-filtered) first, global/installation
   preferences (`harness.model_preferences`, at most two) second. If the
   project has **any** local model, resolution stops there — no per-slot
   mixing/fallback to the global/kernel source. Global applies only when the
   project has zero registered models.
3. **Single-model semantics:** one resolved model is **shared** by both
   reviewers (recorded as shared; no cross-family diversity claimed).
4. **None semantics:** if no model is registered in project or global, the
   resolver returns explicit none semantics, and the architect launches with
   the harness default call (no explicit model), recording requested as none
   and attested as unattested/default; no cross-family claim.
5. **Failure procedure:** a reviewer session that cannot complete its MCP
   submission (tool failure, loop, cancellation) is disclosed in this record;
   its submission/model are never fabricated or relayed as proof; relaunch
   the same declared participant explicitly (reusing the session resolution
   per decision 1) or record the review as missing with the operator informed.
6. **Taxonomy strategy:** keep canonical gate IDs; change only role
   labels/descriptions and `select_gates` question wording/scopes so names are
   descriptive and unambiguous (visual gate labelled as visual/screen design;
   MCP gate labelled as MCP protocol, never HTTP-on-stdio). No ID rename, no
   aliases in this cycle. Historical reports unchanged (trivially, IDs keep).

## Included

### A. Reviewer model selection guarantee (runtime resolver)

- Single deterministic resolver reused by materialization and exposed through
  engine/MCP (new typed request + use case + dispatcher route + MCP
  contracts/translator/server tool), returning ordered reviewer/reviewer-2
  assignment, per-slot source (`project`/`installation`/`none`), and
  distinct/shared/none semantics, resolved live at call time from the exact
  local instance (project harness-filtered declarations, else global sliced
  to at most two).
- Materialized drift detection/reporting against the native reviewer files
  where parseable for the resolved harness; unparseable/absent materialization
  is reported as such, not assumed.
- Architect contract paragraph and injection-mechanism revision in
  `libraries/agents/architect.md` per decisions 1, 4, 5 (reviewer launch,
  explicit pass, requested vs. attested, session reuse, default call on none,
  session-failure procedure, no cross-family claim from launch parameters
  alone). Adjust `reviewer.md`/`reviewer-2.md` only if strictly needed for
  consistency with that contract.
- Model-ID handling: identifiers are validated/normalized only by rules
  grounded in existing config validation (non-empty, no whitespace/control);
  no invented local catalog. Case differences are preserved as declared
  except where an existing validator already normalizes.
- Tests: project override vs. global fallback (all-or-nothing source),
  harness filtering, 0/1/2/>2 global preferences, shared-single semantics,
  none semantics, materialized drift, resolver/MCP payload closure, and
  materialization parity with the resolver.

### C. Gate taxonomy review (labels/wording, IDs kept)

- Inventory all five `exposure: gate` entries across registry IDs/roles,
  agent focus text, `select_gates` question scopes, materialization,
  permission labels, findings participant IDs, context, and tests, including
  card 007 (design selected for non-visual MCP work) and card 009
  (qa/security/mcp yes; database/design no) selection evidence.
- Record the per-gate decision (keep ID + new label/wording) in this task;
  apply descriptive role labels and sharpened selection scopes so the
  decider-facing wording (which embeds the registry `role`) matches each
  gate's real scope. Visual gate labelled visual/screen; MCP gate labelled
  protocol; QA/security/database labels confirmed descriptive or sharpened.
- Deterministic representative tests with a fake decision service asserting
  the exact question payloads/scopes per gate for representative scopes:
  non-visual MCP/docs, visual UI, database migration, security-sensitive,
  QA/regression.

## Non-goals / excluded

- Phase B entirely: no updater changes, no running-process detection, no
  version/build handshake or provenance in status, no dirty-tree policy.
- No automatic reviewer launching/orchestration inside Harpia MCP; no model
  attestation claim a harness cannot return; no live provider/model calls in
  tests.
- No gate ID renaming or aliases; no renaming `reviewer`, `reviewer-2`, or
  `context-reviewer`; no findings report format change.
- No changes to `promote_task` behavior from HEAD `125b6ca` beyond additive
  seams; no touching the unrelated dirty `.harpia/tasks/future/README.md`.

## Permitted files

- `src/harpia/agents/` (materialization and directly related resolver home)
- `src/harpia/config/global_config.py`, `src/harpia/config/project_config.py`
  (only decided resolver inputs, if any change is truly required)
- `src/harpia/engine/requests.py`, `dispatcher.py`, new resolver use case
  under `src/harpia/engine/use_cases/`, `use_cases/select_gates.py`
  (question scopes/wording only for C)
- `src/harpia/adapters/mcp/contracts.py`, `translator.py`, `server.py`
- `libraries/agents/registry.yml`, the five gate agent files,
  `libraries/agents/architect.md`, `reviewer.md`, `reviewer-2.md`
- Directly related tests, including new
  `tests/test_reviewer_model_resolution.py`
- This task file's body (architect-owned sections: gate-selection result,
  suite evidence, review disposition)

Prohibited: `src/harpia/install/**`, `.harpia/tasks/future/**`,
`.harpia/tasks/past/**`, central coordination index internals, `promote_task`
use-case logic.

## Acceptance criteria

- [ ] A launch-time MCP resolver deterministically returns the reviewer pair
  from live precedence (project single-source > global, harness-filtered,
  positional 1→reviewer / 2→reviewer-2, at most two), with per-slot source
  and distinct/shared/none semantics; zero sources yield explicit none.
- [ ] Materialized-file drift is detectable/reported; materialization and
  the resolver agree (single shared resolution logic, no divergent copies).
- [ ] `architect.md` requires resolving via the MCP function before launching
  reviewers, passing models explicitly, recording requested vs. attested,
  session reuse without re-calling, default call on none, and the
  session-failure procedure; no cross-family claim when unavailable,
  duplicated, shared, or unattestable.
- [ ] Recorded taxonomy decision covers all five gates (IDs kept, labels/
  wording per gate) based on inventory + 007/009 evidence; selector wording
  matches decided scopes in deterministic fake-decider tests for the five
  representative scopes.
- [ ] No live provider claim, payload leak, permission broadening, ID
  rename, or Phase B behavior is introduced.

## Verification

Implementer perimeter (TDD loop; focused tests only, not the full suite):

```bash
.venv/bin/python -m pytest -q tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_reviewer_model_resolution.py
.venv/bin/python -m ruff check src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp
.venv/bin/python -m mypy src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp
git diff --check
```

Architect-owned complete-suite hard gate (run once by the architect after
perimeter evidence, before any review launch):

```bash
.venv/bin/python -m pytest -q
```

## Roles

- Implementer: `backend-developer` (subject to availability check at launch).
- Reviewers: `reviewer`, `reviewer-2`. Bootstrap note: this cycle's own
  reviewer pair is launched by explicitly passing the materialized models
  (the resolver lands during this cycle and the live harness MCP process may
  predate it); record requested vs. unattested and disclose any session
  failure per decision 5. If materialized models are absent, use the default
  call per decision 4.
- Optional gates: only those returned by `select_gates` for this task.
- Final `context-reviewer` handoff required before promotion.

## Gate selection result (2026-12-11)

`select_gates` status `selected`, no `unclear`, no operator confirmation
required. Answers: `qa-engineer: yes`, `security-reviewer: yes`,
`mcp-specialist: yes`, `database-reviewer: no`, `design-reviewer: no`.
Launched gates: `qa-engineer`, `security-reviewer`, `mcp-specialist`.
Bootstrap reviewer models: launched by explicitly passing the materialized
models from `.opencode/agents/reviewer.md` / `reviewer-2.md` if present
(live harness MCP predates this cycle's resolver); requested vs. attested
recorded at launch, attestation expected unattested; default call if a
materialized model is absent.

## Implementation log

- Implementer session `ses_d99f7f5c2ffeTsQx4ETQoU0Hmj` was cancelled without
  a report. Inspection found a partial diff in the permitted perimeter
  (new `agents/reviewer_models.py` and `engine/use_cases/resolve_reviewer_models.py`,
  MCP/engine seams, architect + gate agent files, gate-selection scopes, and
  related tests) with **no perimeter-test evidence**. Partial state is not
  accepted as completion. The same implementer session was relaunched
  explicitly to inspect the partial diff, complete any missing acceptance
  items, run the declared perimeter commands, and report; the architect
  full-suite hard gate remains pending until that evidence exists.

## Architect-owned complete-suite hard gate — run 1 (FAILED, correction required)

- Command: `.venv/bin/python -m pytest -q`
- Exit code: 1. Result: **1334 passed, 1 failed** in 444.57s; no warnings
  reported in the summary.
- Failure:
  `tests/test_context_review_bootstrap.py::test_objectives_is_a_core_document_in_bootstrap_contracts`
  asserts the exact phrase `pass the resolved model explicitly for each
  reviewer instead of relying on the session default` exists in
  `libraries/agents/architect.md`; the new MCP-resolver contract paragraph
  paraphrases it, so the bootstrap contract test fails. This test file was
  outside the implementer's declared perimeter list.
- Disposition: progression blocked. Return to the implementer for a minimal
  authorized correction (preferred: restore the exact contractual phrase in
  `architect.md` within the new resolver contract, without weakening the
  test). Any application/test change invalidates this run; the architect
  reruns the complete suite before review launch.

## Architect-owned complete-suite hard gate — run 2 (PASSED, post-correction)

- Correction: wording-only in `libraries/agents/architect.md` restoring the
  two exact contractual phrases inside the new MCP-first contract; no test
  edited. Implementer focused evidence: `test_context_review_bootstrap.py`
  5 passed; `git diff --check` clean.
- Command: `.venv/bin/python -m pytest -q`
- Exit code: 0. Result: **1335 passed** in 574.44s; no warnings reported.
- Application and test files are frozen from this point. Any later
  authorized change invalidates this evidence and requires a new
  architect-owned full-suite run before promotion.

## Review launch assignments (bootstrap)

- Live harness MCP predates this cycle's resolver, so per the recorded
  bootstrap the reviewer pair is launched with explicitly passed
  materialized models: `reviewer` → `mimo/mimo-V2.6-pro`,
  `reviewer-2` → `openai/gpt-5.6-luna` (materialized `.opencode/agents/`
  fields; global preferences identical; project declares no agents).
  Launch-API catalog check: `mimo/mimo-v2.6-pro` exists with lowercase v, so
  reviewer is launched with that catalog-valid form of the materialized
  value; reviewer-2 launched as `openai/gpt-5.6-luna` (exact).
  Requested = those values; attested = unattested (harness returns no
  model metadata); no cross-family claim is made from launch parameters
  alone. Gates launched with the session default model, recorded as such.
- Participants (isolated initial reports, one-batch submission each):
  `reviewer`, `reviewer-2`, `qa-engineer`, `security-reviewer`,
  `mcp-specialist`.


## Review consolidation (resume_findings, 2026-12-11)

Present participants (persisted reports only): `reviewer` (3 findings),
`reviewer-2` (1), `qa-engineer` (4). `security-reviewer` and
`mcp-specialist` completed with zero confirmed findings and correctly
submitted no empty batch; their absence from resume is expected, not a
missing participant. All models unattested; no cross-family claim.
Bootstrap launches: reviewer `mimo/mimo-v2.6-pro`, reviewer-2
`openai/gpt-5.6-luna`, gates session-default.

Advisory `harpia_review_findings` (no participant_id): status
`human_review_required`, every finding diagnostic `finding_malformed`,
no alerts/dimensions/model, automatic_correction/promotion false. Recorded
as a limitation/uncertain outcome; not treated as a successful review and
not used to accept, reject, or alter any finding.

Implementer perimeter evidence (transcribed from implementer report):
focused pytest (8 declared files incl. test_reviewer_model_resolution.py)
231 passed in 112.28s; ruff clean; mypy success (39 files); git diff --check
clean; no warnings. Post-correction focused: test_context_review_bootstrap
5 passed. Architect suite run 2 remains the hard-gate evidence above.

### Recorded per-gate taxonomy decision (cure for taxonomy record findings)

Keep all canonical IDs and registry roles; descriptive labels/wording only.
Basis: inventory across registry/agent frontmatter/select_gates scopes/
materialization/permissions/participant IDs/context/tests, plus card 007
(design-reviewer yes for non-visual MCP work => over-selection) and card 009
(qa/security/mcp yes, database/design no => correct) evidence in source card.

| Gate ID kept | Decided label | Evidence/rationale |
|---|---|---|
| qa-engineer | QA acceptance and regression | Scope = observable behavior/repeatability/recovery; 009 yes correct |
| security-reviewer | security threat and unsafe side effect | Confirmed descriptive; 009 yes correct |
| mcp-specialist | MCP protocol | Protocol/stdio scope, never HTTP; addresses 007 under-selection |
| database-reviewer | database integrity and persistence | YAML schema alone is not a database change; no in 007/009 correct |
| design-reviewer | visual/screen design | Requires rendered visual evidence; excludes non-visual MCP/docs; addresses 007 over-selection |

### Open findings awaiting operator disposition

- Medium R2-RESOLVER-001 (reviewer-2): malformed YAML closing delimiter
  `---junk` falsely classified matched in reviewer_models.py:110-129.
- Low QA-001/QA-002/QA-003 (qa-engineer): architect-contract phrase guards,
  drift-branch shipped tests, representative-scope test claim narrowing.
- Low worktree-reviewer-model-parity (reviewer): pre-existing out-of-perimeter
  create_worktree.py:302 input gap newly visible via drift.
- Taxonomy-record Medium + QA-004 + perimeter-evidence Informational are
  cured as records by this section, subject to operator acceptance.
- Security/MCP gates: zero findings (residuals noted in their returns).

## Operator disposition inputs (2026-12-11, post-review)

- **M1 (R2-RESOLVER-001) REJECTED by operator as overengineering.**
  Malformed closing delimiter `---junk` falsely matching is an accepted
  residual; no parser change. Live resolution is unaffected (models come
  from config, not materialized files).
- **M2 experiment (Jev, /tmp program):** `/tmp/opencode/012-gate-exp/experiment.py`
  (+ `stage4.py`) using Harpia's configured Jev `create_decision_service()`
  (credential resolved internally by the secret store; never read, copied,
  or printed). 126 `answer_many` calls: wording variants (old HEAD,
  label-only, scope-only, current, enhanced yes-threshold combinations,
  refined) x 7 synthetic scenarios with single-theme gold sets x 2 runs.
  Results JSON: `/tmp/opencode/012-gate-exp/results-stage{1,2,3,4}.json`.
  Scores (correct/70): old 58, label_only 56, scope_only 58, current 54,
  enhanced(current) 59, enh2_scopeonly 58, enh2_labelonly 59,
  enh2_old 60 (FN: mcp-specialist missed on nonvisual-mcp-007like x2),
  refined 60 (FN: none). Runs were identical except 2 divergences.
  Findings: (1) descriptive labels/scopes alone do not improve Jev
  selection (label_only worse; scope_only identical to old); (2) current
  implemented label+scope interaction caused the only thematic FN
  (mcp-specialist on the 007-like non-visual MCP scenario, both runs);
  (3) a global enhanced yes-threshold cuts false positives but creates
  that same MCP FN across wording bases; (4) design correctly rejected
  on non-visual MCP in every variant (007 over-selection did not
  reproduce on the synthetic state, which explicitly excludes rendered
  UI); (5) qa-engineer false-positives on most behavior-change scenarios
  under single-theme gold (arguably legitimate regression demand).
  **Corrected taxonomy decision:** keep IDs; adopt the refined wording
  combination (security label plain, MCP label "MCP protocol and adapter"
  with the pre-012 broader scope plus an explicit backend
  submission/persistence/resume-through-an-MCP-tool sentence, QA scope
  plus central-risk threshold sentence, design/db scopes as current).
  This supersedes the earlier per-gate table wording for mcp/security/qa.
- **L4 direction (operator):** decouple from the materialized model. The
  correction should NOT pass installation-model snapshots into
  `create_worktree` materialization (that re-couples generated files to a
  creation-time snapshot). Preferred correction: a parseable materialized
  file with no model field is reported as decoupled/model-absent evidence,
  not drift, when the live model exists; a present-but-different model
  still drifts. This leaves room for a future CLI that sets the provider
  via local/global terminal config only, with runtime resolution picking
  it up and no false-drift storm from model-less generated files.

## Operator methodology correction + specific-palate experiment (supersedes refined decision)

Operator correction (2026-12-11): gate selection is not exact-match math.
Criterion is asymmetric — a missed essential gate (e.g. dba on a migration)
is dangerous; an extra defensible gate (e.g. QA on a behavior task) is
acceptable. False positives are preferred over false negatives within a
reasonable margin. The stage 1-4 single-theme exact-match experiment is a
first analysis only and its "refined" recommendation is superseded.

Stage 5-7 (`/tmp/opencode/012-gate-exp/stage5_specific.py`, `stage6_pruned.py`,
`stage7_security.py`; Jev via factory, key never handled): 14 scenarios rated
Essential/Reasonable per gate, utility penalizing missed Essentials heavily.
- A current generic-5 palette: essential 10/12 (mcp-specialist missed on
  007-like x2), unnecessary picks 29/128; no equivalents for http/system/
  performance/concurrency/observability/filesystem/cli essentials.
- B specific-14 neutral suffix: essential 28/28, reasonable 34/44,
  unnecessary 18/320 (5.6%).
- C specific-14 FP-biased suffix: essential 28/28, reasonable 40/44, but
  unnecessary picks explode to 65/320 — global FP-bias suffix rejected;
  specific scopes alone already achieve essential recall.
- D specific-12 pruned (drop api-contracts/docs, anti-FP sentences):
  essential 26/26 covered, unnecessary 6/268 (2.2%).
- E specific-12 + broad security-reviewer (13 gates, +injection scenario):
  essential 28/28 incl. injection/subprocess picked both runs;
  unnecessary 24/318 concentrated in the broad security gate, mostly
  defensible under the operator's FP-over-FN margin.
Corrected taxonomy direction (pending operator approval of the correction
plan): adopt a specific palette — http-api-reviewer, mcp-protocol-reviewer,
dba-reviewer, screen-design-reviewer, system-design-reviewer,
qa-regression-reviewer, auth-and-secrets-reviewer, cli-reviewer,
performance-reviewer, concurrency-reviewer, observability-reviewer,
filesystem-reviewer, plus retained broad security-reviewer (13 total);
drop api-contracts/docs as separate gates (folded into http/mcp/system and
general review). Neutral suffix kept; asymmetry comes from specific scopes.

## Operator final disposition for this cycle (2026-12-11)

- This cycle is **not** a corrective cycle and is **not approved as
  complete**. Operator direction: promote/archive this task as
  blocked/superseded, then create a NEW standard task in the same context
  (specific gate palette + L4 decoupling) after the operator commits this
  state locally (no push). New task id reserved:
  `HARPIA-SPECIFIC-GATE-PALETTE-013`.
- Tool encoding: `promote_task` status `deprecated` with
  `replacement_task=HARPIA-SPECIFIC-GATE-PALETTE-013` (the tool accepts only
  promoted/deprecated; "blocked" has no literal status). Result summary
  must state blocked/superseded, not success.
- Residuals carried into the new task context: specific-13 palette
  implementation (M2 superseded direction), L4 decoupled drift semantics,
  QA-001/002/003 test-evidence gaps. M1 remains operator-rejected.
