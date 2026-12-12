---
signature_version: 2
task_id: HARPIA-SPECIFIC-GATE-PALETTE-013
kind: continuation
status: promoted
date: '2026-12-11'
module: agent-roster
objective: Evolve the agent roster and register the specific gate palette with decoupled
  materialized model drift
scope_summary: Complete agent roster improvements already begun in tree (architect
  command recognition, rewritten reviewer pair, validated specific gate agent drafts);
  register specific-13 gate palette and migrate renamed IDs; add feasibility/solution/screen
  explorers and slim design-specialist; align specialists and planner/adopter/context-reviewer;
  L4 model_absent drift decoupling; carried QA test gaps; directly related tests
keywords:
- agent-roster
- gate-palette
- reviewer-models
origin_task: HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012
replacement_task: null
accepted_findings: []
result_summary: 'Agent roster evolution and specific-13 gate palette implemented and
  committed in tree: feasibility/solution/screen explorers, production-only design-specialist,
  aligned specialists/planner/adopter/context-reviewer; 13 gates registered with tested
  wordings and old IDs migrated (legacy reports still resume); L4 model_absent drift
  decoupling; docs/backlog migrated and QA013-001..004 test gaps closed by architect
  direct corrective under recorded operator override. F-01 (retired IDs in pre-migration
  project inventories) disposition: operator-accepted breaking change under declared
  no-backward-compatibility policy, mitigated in this instance by operator migration
  (delete project.yml + update + dev setup, derived instance) and recorded as accepted
  residual with upgrade procedure; no loader tolerance added. M1 remains operator-rejected
  residual.'
verification_summary: Implementer perimeter 244 passed plus grep-discovered batches,
  ruff/mypy clean; architect suite pre-correction 1344 passed, post-correction rerun
  1351 passed exit 0; reviews consolidated (Critical F-01 accepted as above, Medium/Low
  docs corrected, QA lows corrected, security zero; qa-regression submission initially
  rejected by stale live MCP then successor selected by live select_gates after reload);
  final context-reviewer handoff completed and diff validated by architect.
source_path: .harpia/tasks/past/2026-12-11-HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012.md
---

# Task HARPIA-SPECIFIC-GATE-PALETTE-013: agent roster evolution + specific gate palette

## Authorization and governing records

- Continuation of archived `HARPIA-REVIEWER-MODELS-GATE-TAXONOMY-012`
  (promoted blocked/superseded, replacement reserved as this task).
- Operator authorization (2026-12-11): commit eb44aa6 for task 012 is done
  locally (no push). Operator approved the agent-improvement work and the
  validated specific gate drafts and directed the architect to proceed
  without further per-text approval and launch this canonical cycle.
- `sign_task` receipt: outcome `created`, header_sha256
  `75a43cc6361002ec47efc8c0b1f522732ee7cf50abadc7217f5acd7ece10109b`,
  coordination `registered`; current.md was absent (archived 012).
- HEAD is eb44aa6. Already in the working tree and part of this task scope:
  architect Command recognition section + anchor tests, rewritten
  reviewer/reviewer-2 (same function, decorrelated texts/lenses), and the
  12 operator-validated specific gate draft files (unregistered).
  Pre-existing unrelated dirty `.harpia/tasks/future/README.md` is outside
  this task and must not be touched or staged by the implementer.

## Current facts / evidence

- 012 delivered the runtime MCP resolver and generic-5 descriptive labels;
  M1 (malformed YAML delimiter false-match) was operator-rejected as
  overengineering and stays rejected here.
- Jev experiments (stages 5-7, /tmp/opencode/012-gate-exp/, not repo tests):
  specific palette neutral suffix achieved essential recall 28/28 with low
  unnecessary picks; pruning api-contracts/docs and anti-FP scope sentences
  reached 6/268 unnecessary picks; retaining broad security-reviewer caught
  the injection/subprocess essential at defensible FP cost. Best direction:
  specific-13 palette, neutral suffix, asymmetric FP-over-FN criterion.
- Agent review (2026-12-11) found: concept-tester conflates single-hypothesis
  POC with A/B solution exploration; design-specialist conflates visual
  exploration with production design delivery; specialists lack uniform
  inspection sections; planner/adopter duplicate the context handoff and
  have inconsistent frontmatter/registry treatment; reviewer pair texts were
  near-duplicates (batch 1 already rewritten in tree).

## Included

### A. Agent roster evolution (batch 1 in tree + batch 2)

- Verify/complete batch 1 already in tree: architect Command recognition
  (intent table, permissive vs restrictive regimes, English anchors only),
  reviewer (contract traceability lens), reviewer-2 (failure-mode lens),
  bootstrap anchor assertions. Update architect routing/hierarchy for the
  explorers added below and generalized model-launch recording where the
  text currently speaks only of reviewers.
- Rename `concept-tester` to `feasibility-tester` (narrow single-hypothesis
  POC only): file, registry, permission profile use, materialization
  primary-agent handling, skills. Keep scope bounded to disposable
  experiments; never production implementation.
- New `solution-explorer` (user-facing): compares solution alternatives A/B/C
  under criteria fixed before testing, equal inputs/budget, asymmetric
  scoring when the operator states FP/FN preference; returns evidence +
  recommendation; never implements. New skill `solution-exploration`.
- New `screen-explorer` (user-facing): explores screen alternatives A/B with
  rendered disposable prototypes on identical content/viewports; returns
  comparison evidence + recommended direction labeled exploratory. New
  skill `visual-exploration`.
- Slim `design-specialist` to production design delivery only (tokens,
  assets, annotated specs/states for frontend-developer); move exploration
  method to the visual-exploration skill / screen-explorer. Adjust
  `design-specialist` skill accordingly without losing production guidance.
- Specialists: backend-developer and frontend-developer gain explicit
  required-inspection and contract/failure focus sections (keep TDD/perimeter
  rules); frontend receives explorer/design artifacts as named inputs and
  states accessibility/responsive/visual-evidence duties. database-specialist
  gains schema-migrations and transactions-and-concurrency skills, populated
  rollback/idempotent-rerun test duties, and the dba-reviewer gate name.
- planner/adopter: align frontmatter (exposure/permission_profile), register
  planner consistently (preserving any intentional legacy inventory allowance
  only with justification in code), replace adopter's outdated
  "once implement_stack exists" wording, and deduplicate the context-reviewer
  handoff protocol into one owning skill referenced by both.
- context-reviewer: remove materialization-specific leakage from the
  canonical text; keep bootstrap/refresh behavior unchanged.

### B. Specific-13 gate palette registration + ID migration

- Register 13 gates in registry.yml: http-api-reviewer,
  mcp-protocol-reviewer, dba-reviewer, screen-design-reviewer,
  system-design-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer,
  cli-reviewer, performance-reviewer, concurrency-reviewer,
  observability-reviewer, filesystem-reviewer, security-reviewer (retained).
  The 12 draft files in tree are the starting texts (operator-validated);
  verify/adapt only for defects or consistency, do not wholesale rewrite.
- Delete the four superseded gate files (qa-engineer.md, mcp-specialist.md,
  database-reviewer.md, design-reviewer.md) after registration/migration.
- select_gates: labels/scopes for the 13 IDs using the stage 5-7 tested
  wordings (neutral suffix; D-pruned scopes for observability/concurrency/
  filesystem; broad current security scope). No api-contracts/docs gates.
- Migrate every old-ID reference in src, libraries, tests, templates, and
  context-facing code found by grep. Historical past/** reports are never
  rewritten; resume of legacy participant reports must keep working
  (test with a legacy-id fixture) while new submissions use new IDs.
- Architect hierarchy/optional-gates text lists the 13 gates.

### C. L4 decoupled drift semantics

- Add `model_absent` materialized status: parseable native file with no
  model field while a live model exists reports model_absent (decoupled
  evidence), not drifted; overall materialized_drift stays true only for
  present-but-different models. Update MCP output schema enum. Leave
  create_worktree unchanged. This preserves the future provider-setting CLI
  possibility (config-only change, runtime resolution picks it up).

### D. Carried QA test-evidence gaps

- QA-001 remainder: assertions for MCP-first resolution, session reuse /
  new-session re-resolution, none-default call, requested-vs-attested, and
  session-failure procedure clauses in architect.md.
- QA-002: shipped tests for symlink-parent, directory-as-file, and
  malformed/non-string Codex drift branches (adapted to model_absent).
- QA-003: representative-scope selector test claims narrowed to exact
  payload/state plumbing, or a fake keyed on captured question text; record
  that live decider outcomes remain decider-dependent.

## Non-goals / excluded

- M1 parser strictness fix (operator-rejected residual).
- Phase B updater lifecycle; implementing the provider-setting CLI (future
  candidate only, enabled by C).
- Renaming reviewer, reviewer-2, context-reviewer, or security-reviewer.
- Live Jev/provider calls in repository tests; auto-launching reviewers.
- Rewriting historical archived reports or the dirty future README.

## Permitted files

- `libraries/agents/**` (including deleting the four superseded gate files)
- `libraries/skills/solution-exploration/**`, `visual-exploration/**` (new),
  `concept-testing/**`, `design-specialist/**`, `project-discovery/**`
  (only the narrow edits above), `libraries/skills/registry.yml`
- `src/harpia/agents/**` (materialization primary/permission handling for
  renames/explorers; reviewer_models.py for C)
- `src/harpia/engine/use_cases/select_gates.py`,
  `src/harpia/engine/use_cases/resolve_reviewer_models.py` only if C needs it
- `src/harpia/adapters/mcp/server.py` (output-schema enum for C; translator/
  contracts only if a literal type must change)
- `src/harpia/config/project_config.py` only if planner inventory allowance
  must change for the aligned planner identity (justify in report)
- `templates/**` only where old gate IDs are referenced
- Directly related tests (registry/materialization/permissions/gate
  selection/mcp gate selection/review findings/resume/reviewer resolution/
  bootstrap), and this task body's architect-owned sections

Prohibited: `src/harpia/install/**`, `.harpia/tasks/past/**`,
`.harpia/tasks/future/**`, promote_task logic, resolver precedence/semantics.

## Acceptance criteria

- [ ] Batch 1 verified complete; architect routing covers explorers and the
  13 gates; English-only texts throughout (no Portuguese anchors in agent
  files).
- [ ] feasibility-tester, solution-explorer, screen-explorer exist with
  distinct bounded missions and skills; design-specialist is production-only;
  specialists/planner/adopter/context-reviewer carry the recorded improvements.
- [ ] Registry contains exactly the 13 specific gates (security retained);
  old four files deleted; select_gates wording matches stage 5-7 tested texts;
  all old-ID references migrated except historical past/**.
- [ ] Legacy participant reports still resume; new submissions validate only
  new canonical IDs.
- [ ] Parseable model-less materialized files report model_absent, not drift;
  present-but-different still drifts; create_worktree unchanged.
- [ ] QA-001/002/003 gaps closed as described; no live provider in repo tests.
- [ ] No Phase B behavior, M1 parser change, or permission broadening.

## Verification

Implementer perimeter (exact commands; list any additional grep-discovered
old-ID test files in the report before running them):

```bash
.venv/bin/python -m pytest -q tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_permissions.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_resume_findings.py tests/test_reviewer_model_resolution.py tests/test_context_review_bootstrap.py
.venv/bin/python -m ruff check src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp
.venv/bin/python -m mypy src/harpia/agents src/harpia/config src/harpia/engine src/harpia/adapters/mcp
git diff --check
```

Architect-owned complete-suite hard gate (run once after perimeter evidence,
before review launch): `.venv/bin/python -m pytest -q`

## Roles

- Implementer: backend-developer (subject to availability at launch).
- Reviewers: reviewer, reviewer-2 (rewritten decorrelated texts; bootstrap
  explicit passed materialized models, attested unattested, as recorded for 012).
- Optional gates: only those returned by select_gates for this task.
- Final context-reviewer handoff required before promotion.

## Gate selection result (2026-12-11)

`select_gates` (current registered generic IDs) status `selected`, no
`unclear`, no confirmation required. Answers: qa-engineer yes,
security-reviewer yes, mcp-specialist no, database-reviewer no,
design-reviewer no. Launched gates for the eventual review of this task:
qa-engineer, security-reviewer (canonical IDs as registered at selection
time; gate text/ID evolution is part of the work itself).

## Architect-owned complete-suite hard gate (PASSED)

- Command: `.venv/bin/python -m pytest -q`
- Exit code: 0. Result: **1344 passed** in 662.08s; no warnings reported.
- Implementer perimeter evidence: declared list 244 passed in 201.45s;
  ruff clean; mypy success (39 files); git diff --check clean; additional
  grep-discovered batches all passed (139 + 108 + 80 + 23 tests).
  Justified out-of-whitelist touches recorded by implementer:
  permissions/resolver.py (profile rename literals), implement_stack.py
  (companion gate IDs), pyproject.toml + skills README (new skill packaging).
- Application and test files are frozen from this point.
- Gate-selection mapping: selection ran against the pre-migration registry
  and returned qa-engineer + security-reviewer. qa-engineer now resolves to
  its canonical successor qa-regression-reviewer (the retired ID fails
  closed by design); security-reviewer is retained unchanged. Review launch
  uses qa-regression-reviewer + security-reviewer.
- Reviewer bootstrap: reviewer -> mimo/mimo-v2.6-pro (catalog-valid form of
  materialized value), reviewer-2 -> openai/gpt-5.6-luna, explicitly passed;
  attested unattested; gates session-default. Participants: reviewer,
  reviewer-2, qa-regression-reviewer, security-reviewer.

## Review consolidation (resume_findings + advisory, 2026-12-12)

Persisted participants: reviewer (Critical F-01, Low F-02), reviewer-2
(Medium R2-013-OLD-DOC-GATE-IDS; duplicate-related to F-02 for the docs
file). security-reviewer: zero findings, no submission (expected).
qa-regression-reviewer: completed review with 4 Low formulated findings
but submission REJECTED by the stale live MCP registry
(`participant_id invalid` for the successor id); nothing persisted and no
retired-id resubmission made. QA findings below are relayed return text,
not a persisted report. All models unattested.

Advisory harpia_review_findings (with content field): model jev-1.14.0;
all seven consolidated findings dominant-aligned/within/reachable/
proportionate; R2-013 no_suspicion_detected, others human_review_required
(review_context_unavailable except F-01 finding_too_long in participant
metadata). Advisory only; automatic_correction/promotion false.

Open findings awaiting operator disposition:
- Critical F-01 (reviewer): retired IDs in live .harpia/project.yml
  agent_inventory break load_project_config under migrated registry
  (venv-reproduced; latent under stale live MCP until resync).
- Medium R2-013 + Low F-02 (reviewer-2/reviewer, duplicate-related):
  maintained docs/backlog still cite retired gate IDs.
- Low QA013-001..004 (qa gate, relayed unpersisted): MCP-boundary
  model_absent test, per-ID legacy fixtures, architect clause binding,
  architect gate-list assertions. No behavior defect confirmed in QA scope.
Context docs still citing old IDs remain the final context-reviewer
handoff's job at promotion/correction close, per task design.

## Direct corrective override (operator-authorized, 2026-12-12)

- Operator explicitly authorized the architect to perform this corrective
  bundle directly ("pode fazer o override") instead of a separate canonical
  corrective task. Scope: documentation/backlog ID migration (Medium
  R2-013-OLD-DOC-GATE-IDS + Low F-02) and the four QA test-evidence gaps
  (QA013-001..004). No production behavior change.
- F-01 disposition: accepted breaking change under the project's declared
  no-backward-compatibility policy. The operator already migrated this
  instance (deleted .harpia/project.yml, ran harpia dev setup after update;
  derived instance inst_fcdde3ecbb114856b2296cc61e4cd3e6 verified resolving
  via venv and live MCP select_gates). No loader tolerance and no dev_setup
  salvage will be added; the upgrade procedure and residual are recorded
  for the final context handoff. F-01 was correct at review time and is
  closed by operator mitigation + policy acceptance, not by code change.
- Skipped stages under this override: corrective-task deprecation/new task,
  backend-developer delegation for this bundle, and independent re-review
  of the corrective diff. Substitute evidence: focused tests for every
  changed test file plus a fresh architect-owned complete-suite run before
  promotion, full diff presented to the operator before commit.
- Normal finalization still applies: context-reviewer handoff, architect
  validation of the context diff, then promote_task (status promoted) and
  a local commit by the architect as authorized (no push). The unrelated
  dirty .harpia/tasks/future/README.md remains excluded.

## Direct corrective evidence (architect-executed under recorded override)

- Docs/backlog migrated to canonical IDs: docs/ollaya-gate-selection.md
  mapping table; .harpia/tasks/backlog/mcp-decision-resource-budget-P2.md;
  .harpia/tasks/backlog/mcp-post-return-serialization-P1.md.
- QA013-001: MCP-boundary model_absent closure test added.
- QA013-002: all-superseded-IDs legacy resume test + parametrized
  new-submission rejection for qa-engineer/mcp-specialist/
  database-reviewer/design-reviewer/concept-tester.
- QA013-003: full clause-to-subject sentence assertions in the architect
  launch-contract test.
- QA013-004: architect hierarchy/explorer + optional-gate lists asserted
  against the registry gate set.
- Focused: test_context_review_bootstrap + test_resume_findings +
  test_reviewer_model_resolution = 74 passed.
- Architect complete suite rerun: `.venv/bin/python -m pytest -q` exit 0,
  1351 passed in 670.53s.
- Operator also migrated this instance outside the task (deleted
  .harpia/project.yml, harpia update + dev setup, derived instance
  inst_fcdde3ecbb114856b2296cc61e4cd3e6); venv resolve and live MCP
  select_gates verified by architect.
