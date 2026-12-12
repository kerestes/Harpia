---
signature_version: 2
task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
kind: governance
status: deprecated
date: '2026-12-12'
module: migration-review
objective: Review operational integrity of the 001-012 migration seams end to end
scope_summary: Review-only integrative audit of cards 001-012/013/014 seams against
  the card-011 checklist; real-output chain probe in /tmp; no code changes, adoption,
  or permanent E2E suite; operator override recorded
keywords:
- findings
- identity
- integrative-review
- mcp
- migration
- promotion
- search
origin_task: null
replacement_task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001
accepted_findings: []
result_summary: 'Integrative review completed: repository operational, real-output
  chain probes passed across independent participants; 15 findings consolidated (3
  Medium, 9 Low, 3 Informational), no Critical/High. Operator disposition requests
  a corrective cycle for MCP-002, QA-001, QA-002, MCP-003, and R1-002; SEC-001 accepted
  as residual with context guidance; other Lows accepted or deferred as recorded in
  the task body.'
verification_summary: 'Architect baseline on clean HEAD 7db0acb: pytest 1444 passed
  exit 0 in 656.29s (reused unchanged), mypy clean, git diff --check clean, ruff exit
  1 with 3 pre-existing errors in tests/test_reviewer_model_resolution.py (QA-002).
  Five participants present via resume_findings; auth-and-secrets-reviewer zero findings
  with no persisted submission (empty batch rejected); advisory human_review_required/review_context_unavailable
  recorded as limitation. Final context-reviewer handoff added the SEC-001 limitation
  to current_state.md; diff validated by architect.'
source_path: .harpia/tasks/future/mcp_functions/011-end-to-end-adoption-and-migration-closure.md
---

# Task HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015: integrative review of the 001-012 migration

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-12"
    authorized_by: operator
    scope: "Review-only cycle for HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015: implementer code stage, permanent E2E suite, adoption execution, and context closure are excluded from this task"
    skipped_stages:
      - implementer
      - implementer-perimeter-tests
      - permanent-e2e-integration-suite
      - adoption
      - context-closure
    reason: "Operator decided card 011 is guidance, not a fixed rule; the repository is already operational under per-card TDD suites, so a review-only task with real-output /tmp probes verifies the seams. A follow-up task opens only if findings require correction or closure"
```

## Status and authorization

- Status: active
- Type: governance
- Authorization: operator launch on 2026-12-12 ("pode lancar o ciclo que acabamos de decidir"), after the architect's state analysis and adapted proposal in the same session.
- Origin task: none; guiding record `.harpia/tasks/future/mcp_functions/011-end-to-end-adoption-and-migration-closure.md` (orientation, not a fixed rule, per operator decision).
- Replacement task: none.

## Objective

Verify, by independent review, that the migrated workflow (cards 001-010 plus
012/013/014 successors) is operational end to end at its seams, and classify
any deviation for operator disposition. No code is implemented in this task.

## Context and approved decisions

- `AGENTS.md`; `.harpia/context/index.md`, `current_state.md`, `decisions.md`,
  `architecture.md`, `modules.md` as relevant.
- `.harpia/context/architectural_migration.md` (temporary; parts describing the
  former stored-role model are superseded by `current_state.md`/`decisions.md`).
- Card 011 (guidance), past lineage headers for 001-010, 012 (deprecated;
  phases A+C only), 013 and 014 (promoted).

## Architect state evidence (pre-launch, same session, clean tree at 7db0acb)

Existing per-card TDD evidence mapped to the card-011 checklist:
local identity/discovery `tests/test_project_origin.py` (14 tests),
coordination index `tests/test_coordination_index.py` (49),
reconciliation `tests/test_instance_reconciliation.py` (23),
`init` `tests/test_init.py` (37), `dev setup` `tests/test_dev_setup.py` (29),
worktree preparation `tests/test_worktree_preparation.py` (19) plus generic
worktree tests, `decide_stack` `tests/test_decide_stack.py` (6),
`select_gates` `tests/test_gate_selection.py` (21),
`implement_stack` `tests/test_mcp_implement_stack.py` (6),
`sign_task` `tests/test_mcp_task_signing.py` / `tests/test_task_signing.py`,
participant findings + resume `tests/test_mcp_review_findings.py` (includes the
compositional participant->resume test at line 441) and
`tests/test_resume_findings.py` (12), `promote_task`
`tests/test_mcp_promote_task.py` (5), `search_past_tasks`
`tests/test_search_past_tasks.py` (16), reviewer-model resolver
`tests/test_reviewer_model_resolution.py` (24).
CLI exposes init/update/uninstall/worktree/reconcile/dev; MCP exposes 15 tools
including resolve_reviewer_models, resume_findings, promote_task, and
search_past_tasks.

Known seam gap motivating the probe: no committed test chains
sign_task -> participant submit -> resume -> promote -> search using real
producer outputs; promote tests hand-write a HEADER constant and search tests
hand-write past/ archives.

Known limitations recorded, not assumed resolved: card 012 part B (update
lifecycle vs long-running MCP / dirty tree) was excluded from 012 and lands
nowhere yet; `harpia_status` preflight returned only version 0.1.1 with no
build provenance; the real coordination index currently shows two
instance_ids per locator for Harpia_Skills and Harpia (adoption deferred);
card 008 remains deferred by earlier operator decision.

## Scope and non-goals

### Included

- Review the seams between cards against every "Included" bullet of card 011:
  climb-to-nearest-root discovery, no-Git operation, clone-without-identity,
  branch-change irrelevance, manual derivation (init prompt + dev setup),
  automatic derivation (prepared worktree), generic worktree creation,
  project-independent decide_stack, local select_gates/implement_stack,
  sign_task creation, findings submission + resume_findings, promote_task
  archive, search_past_tasks ranking, and best-effort central behavior
  (index absent/corrupt -> pending, moved folders heal, copied folders
  report duplicates).
- A real-output chain probe in `/tmp/opencode/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/`:
  sign_task -> participant findings submission -> resume_findings ->
  promote_task -> search_past_tasks on one temporary instance/task_id, using
  real producer outputs (not hand-written predecessor fixtures).
- Verify-only items: legacy `src/harpia/config/project_registry.py` presence
  and non-use; 012 part B status; real-index anomaly via read-only
  `harpia reconcile --check` evidence only (no writes to the real index).

### Excluded

- Any repository code, test, library, or context change (reviewers/gates are
  read-only; controlled writes are only the MCP participant report for this
  task and architect appends to this task body).
- Permanent E2E/integration suite additions (operator override above).
- Adoption execution on real checkouts, context transfer, and deletion of
  `architectural_migration.md` (follow-up task after disposition).
- Re-reporting residual risks already accepted in `decisions.md` (Accepted
  residual risks and per-card promotion residuals) as new findings, unless
  seam evidence contradicts their recorded acceptance scope.
- Card 008 (deferred), live provider calls as evidence, and any automatic
  correction or promotion.

## Permitted files (read/inspect perimeter)

- `src/harpia/config/project_config.py`, `project_origin.py`,
  `coordination_index.py`, `instance_reconciliation.py`, `paths.py`,
  `project_registry.py` (verify-only)
- `src/harpia/engine/use_cases/` (`initialize_project.py`, `dev_setup.py`,
  `reconcile_instances.py`, `create_worktree.py`, `decide_stack.py`,
  `implement_stack.py`, `sign_task.py`, `select_gates.py`,
  `review_findings.py`, `resume_findings.py`, `promote_task.py`,
  `search_past_tasks.py`, `resolve_reviewer_models.py`, plus shared
  dispatcher/requests), `src/harpia/tasks/` (`signing.py`, `review_report.py`,
  `review_sources.py`, `promotion.py`, `past_search.py`, `gate_selection.py`)
- `src/harpia/adapters/mcp/` (contracts/translator/server), `src/harpia/agents/`
  (`reviewer_models.py`, `materialization.py`, registry/loader), gate
  selection wording, `src/harpia/install/updater.py` (verify-only for 012-B)
- `libraries/agents/registry.yml` and gate/reviewer/architect agent files;
  `.harpia/context/**`; the test files listed in the evidence map above;
  `.harpia/tasks/past/**` headers for lineage only
- Supplemental probes only under `/tmp/opencode/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/`

## Acceptance criteria

- [ ] Every card-011 "Included" bullet is mapped to existing test evidence
      (file/line), a real-output probe result, or a finding.
- [ ] The real-output chain probe (sign -> submit -> resume -> promote ->
      search) succeeds on one temporary instance/task_id, or a finding
      explains the break with evidence.
- [ ] CLI and MCP identity/discovery/derivation rules are verified consistent
      by inspection and probe; branch changes alter no identity outcome.
- [ ] Central absence/corruption degrades to disclosed pending in probe or
      existing tests, with no local operation blocked.
- [ ] Each participant submits exactly one complete batch through
      `harpia_review_findings` in participant mode (never direct report
      writes, never reading peer reports before its own submission); a
      participant with no findings submits an empty batch if accepted,
      otherwise records the limitation without fabricating a report.
- [ ] No repository file changes result from review activity; application and
      test files remain frozen at the recorded baseline.
- [ ] The consolidated deviation report classifies each finding as:
      operational break, seam fragility without a break, context drift,
      adoption item, or known/deferred — ordered by severity with System One
      disposition/triage advisory only.

## Verification

### Implementer task-perimeter tests

- None: skipped by recorded operator bypass (no implementer stage).

### Architect full-suite gate

- `.venv/bin/python -m pytest -q` — run once by the architect in this session
  on the clean tree at HEAD 7db0acb immediately before signing this task:
  **1444 passed in 656.29s, exit 0** (real 10m57.550s). Reused as baseline
  for this review-only task because no application/test file changed between
  that run and review launch; any later repo change invalidates it.
- Reviewers and gates do not rerun the repository suite.

### Other checks

- `.venv/bin/python -m ruff check src/harpia tests` (architect, baseline)
- `.venv/bin/python -m mypy src` (architect, baseline)
- `git diff --check` (architect, baseline)
- Supplemental participant probes only in
  `/tmp/opencode/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/`.

### Post-suite boundary

- Application/test files are frozen for this task. Any later authorized
  change requires a new architect full-suite run before promotion.

## Optional gate selection

- Available registered gate IDs passed to `select_gates`:
  http-api-reviewer, mcp-protocol-reviewer, dba-reviewer,
  screen-design-reviewer, system-design-reviewer, qa-regression-reviewer,
  auth-and-secrets-reviewer, cli-reviewer, performance-reviewer,
  concurrency-reviewer, observability-reviewer, filesystem-reviewer,
  security-reviewer.
- Ollaya gate answers: mcp-protocol-reviewer: yes; qa-regression-reviewer: yes;
  auth-and-secrets-reviewer: yes; security-reviewer: yes; http-api-reviewer: no;
  dba-reviewer: no; screen-design-reviewer: no; system-design-reviewer: no;
  cli-reviewer: no; performance-reviewer: no; concurrency-reviewer: no;
  observability-reviewer: no; filesystem-reviewer: no.
- Suggested gates: mcp-protocol-reviewer, qa-regression-reviewer,
  auth-and-secrets-reviewer, security-reviewer (all definite; unclear: none;
  operator confirmation not required per selector result).
- Selector identity disclosed: family fam_ea8842589dfb460ab8c4eb1bddba6c3f,
  instance inst_a763d60a7246407492d2cce234ea14d7, resolved root this checkout.

## Finding analysis

- Finding-analysis status: human_review_required (advisory limitation recorded)
- First advisory call with structured participant fields returned
  human_review_required/finding_malformed for all 15 findings (unrecognized
  record shape); retry in the flexible content shape returned five-dimension
  results (model jev-1.14.0) with every finding still human_review_required
  and diagnostic review_context_unavailable, no alerts. Advisory results do
  not change severity, correctness, or disposition.
- Participant-stored System One: disposition human_review_required for all
  15 findings; triage needs_attention only on QA-005 (alert
  SCOPE_CLAIM_INCONSISTENCY); all other findings triage none. Disposition
  and triage are presented separately from severity and never merged into it.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: none (recorded operator bypass above)
- Independent reviewers: reviewer and reviewer-2, launched independently with
  models resolved live via `resolve_reviewer_models`; initial reports isolated
- Reviewer model resolution (live, this session): semantics distinct;
  reviewer requested mimo/mimo-V2.6-pro (source installation, materialized
  matched); reviewer-2 requested openai/gpt-5.6-luna (source installation,
  materialized matched); materialized_drift false. Attested models: pending
  harness metadata at launch (requested but unattested unless the harness
  returns model metadata; no cross-family claim beyond requested distinct
  launch parameters). Resolution may be reused within this session.
- Launch record: first reviewer launch with the resolved string
  `mimo/mimo-V2.6-pro` was rejected by the harness (model not available;
  catalog ID is lowercase). The same declared participant `reviewer` was
  relaunched explicitly with catalog ID `mimo/mimo-v2.6-pro`; reviewer-2
  launched with `openai/gpt-5.6-luna` as resolved. Gates launched with no
  resolver model. Attested models remain requested-but-unattested unless
  the harness returns session model metadata.
- Relaunch record: the first relaunched reviewer session (catalog ID
  `mimo/mimo-v2.6-pro`) ended in error (output truncated after two
  continuations) with no participant submission present in resume_findings.
  Per procedure the same declared participant is relaunched explicitly once,
  reusing this session's resolution, with concise-output instructions; if it
  fails again the review is recorded as missing with the operator informed.
- Submission limitation recorded: auth-and-secrets-reviewer completed with
  zero findings but participant mode rejected an empty findings array
  ("field 'findings' must not be empty"); no report was persisted and no
  finding was fabricated. resume_findings therefore lists only participants
  actually present and never claims missing ones.
- Optional gates: only the `select_gates` result for this task
- Context reviewer: excluded from this task by the same bypass; a follow-up
  closure task owns context transfer after operator disposition

## Worktree plan

Not parallelized. Single instance (`inst_a763d60a7246407492d2cce234ea14d7`,
resolved root this repository checkout).

## Risks and open decisions

- Reused suite baseline depends on the tree remaining unchanged; verified by
  `git status` at launch and recorded below.
- MCP server provenance is limited to version 0.1.1 (no build handshake);
  required tools were inventoried present in the live server surface.
- Real coordination-index anomaly and 012 part B are verify-only here;
  disposition belongs to the operator, not this review.

## Completion evidence

- sign_task receipt: outcome created, task HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015,
  header_sha256 d611999a6fbe8e09d6e61d15c8c6e9a71f5b654edb4ec89428654fc38b79873f,
  coordination registered (best-effort identity-only), family
  fam_ea8842589dfb460ab8c4eb1bddba6c3f, instance inst_a763d60a7246407492d2cce234ea14d7.
- Git status at signing: clean; HEAD 7db0acb; current.md was absent before signing.
- Full suite baseline: see Verification (1444 passed, exit 0).
- `.venv/bin/python -m ruff check src/harpia tests`: exit 1, 3 pre-existing
  errors in tests/test_reviewer_model_resolution.py (I001 import sorting at
  line 1; E501 at lines 77 and 81). Recorded as baseline evidence for
  reviewers; no fix in this review-only task (files frozen).
- `.venv/bin/python -m mypy src`: exit 0 (99 source files, no issues).
- `git diff --check`: exit 0.

## Deviation report and operator disposition

Consolidated from resume_findings (participants actually present: reviewer,
reviewer-2, mcp-protocol-reviewer, qa-regression-reviewer,
security-reviewer; 15 findings). auth-and-secrets-reviewer completed with
zero findings and no persisted submission (empty batch rejected; recorded
above). No Critical or High findings. Ordered by severity:

### Medium

- SEC-001 (security-reviewer) — Same-day sign-overwrite archive blocks later
  promotion of same task_id (divergent destination refusal, no supported
  recovery). Refs sign_task.py:257, promotion.py:537. Category
  operational-break, conditional on same-date overwrite reuse.
- MCP-002 (mcp-protocol-reviewer) — Relative MCP directory arguments bind
  through server cwd, differing by launch directory; mutating tools can act
  on unintended instance before receipt disclosure. Refs translator.py:171,
  translator.py:971, project_origin.py:61. Category seam-fragility.
- QA-001 (qa-regression-reviewer) — No committed test chains real
  sign->submit->resume->promote->search outputs; /tmp probes passed but no
  regression guard. Refs test_mcp_promote_task.py:16,
  test_search_past_tasks.py:67, promotion.py:142. Category seam-fragility.

### Low

- SEC-002 (security-reviewer) — sign_task accepts task_ids downstream path
  derivation rejects (poisoned current.md blocks chain; search eligibility
  disagrees). Refs signing.py:145, review_report.py:205, promotion.py:95.
- SEC-003 (security-reviewer) — Deeply nested YAML escapes typed handling in
  project-config/task-header parsers (raw RecursionError). Refs
  project_config.py:337, gate_selection.py:94, review_sources.py:101.
- SEC-004 (security-reviewer) — Search ranks never-finalized active
  sign-overwrite predecessors alongside promoted history. Refs
  sign_task.py:251, past_search.py:101, promotion.py:447.
- MCP-001 (mcp-protocol-reviewer) — Five MCP tools publish no closed output
  schema (open inferred schema vs ten closed). Refs server.py:736, :920, :978.
- MCP-003 (mcp-protocol-reviewer) — sign_task overwrite accepts coerced
  non-boolean wire values (strict-bool gap). Refs server.py:932,
  translator.py:173.
- R1-001 (reviewer) — Participant submission rejects header-only current.md
  with misattributed signed-task diagnostic; body-append precondition
  undocumented in participant contract. Refs review_findings.py:628,
  review_sources.py:75.
- R1-002 (reviewer) — decide_stack absent-config path returns
  description-domain error instead of approved absence message. Refs
  server.py:764, factory.py:23, global_config.py:112.
- R2-001 (reviewer-2) — Temporary migration context retains superseded
  stored-role/schema-v1 guidance. Refs architectural_migration.md:107,
  decisions.md:85. Category context-drift.
- QA-002 (qa-regression-reviewer) — Ruff baseline fails 3 pre-existing
  errors in tests/test_reviewer_model_resolution.py (:1, :77, :81);
  pytest/mypy/diff-check pass. Category known-deferred.

### Informational

- QA-003 (qa-regression-reviewer) — Branch irrelevance evidence structural,
  no switch-and-re-resolve behavioral test. Refs project_origin.py:52.
- QA-004 (qa-regression-reviewer) — Legacy project_registry dormant,
  deletion deferred to closure. Refs project_registry.py:1, decisions.md:138.
- QA-005 (qa-regression-reviewer) — Card 012 part B lands nowhere yet;
  System One triage needs_attention on this finding only. Refs
  current_state.md:54, card 011:106.

Full evidence, violated criteria, cause/impact/solution per finding are in
the participant reports under .harpia/tasks/findings/HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015/.

### Operator disposition

Operator disposition on 2026-12-12: request a corrective cycle for accepted
findings MCP-002, QA-001, QA-002, MCP-003, and R1-002 only. MCP-002 decision:
absolute directory is required at the MCP boundary (safer; server cwd is not
caller-controlled). QA-001 is non-blocking for this review but important if a
correction cycle exists, so the committed chain test enters the corrective
scope. SEC-001: no code correction — re-signing the same task_id on the same
day is not a sensible workflow (distinct task_ids never collide); at most the
context/guidance is improved. Accepted residuals not corrected here:
SEC-001 (above), SEC-002, SEC-003, SEC-004, MCP-001, R1-001. Deferred to
migration closure: R2-001, QA-004, QA-005. This task is deprecated with
replacement_task HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015-CORR-001.
