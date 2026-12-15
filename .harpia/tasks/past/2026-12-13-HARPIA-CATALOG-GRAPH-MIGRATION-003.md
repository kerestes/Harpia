---
signature_version: 2
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
kind: standard
status: deprecated
date: '2026-12-13'
module: stack-catalog
objective: Replace the nested-list stack catalog with a flat schema-v2 entity/relation
  graph loaded into validated adjacency
scope_summary: Catalog YAML v2 and loader graph; list/check/decide over the graph;
  approved-plan adaptation; MCP category contracts; transitional skill_references
  only until card 004
keywords:
- approved-plan
- catalog-graph
- decide-stack
- frontend-technology
- mcp-contracts
- schema-v2
- stack-catalog
origin_task: null
replacement_task: HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001
accepted_findings: []
result_summary: 'Implemented flat schema-v2 catalog graph (20 entities/7 relations),
  loader validation, five-category list/check, graph decide_stack, graph-validated
  approved plans with transitional skill_references, and MCP contracts. Independent
  review: 1 Medium (test evidence), 9 Low, 2 Informational, no Critical/High. Operator
  disposition approved a corrective cycle for the accepted validation/test findings;
  SYS-002/MCP-003 deferred as accepted residual. This task is deprecated in favor
  of the corrective replacement; approval is not claimed for uncorrected seams.'
verification_summary: Implementer perimeter 175 passed; architect gate uv run pytest
  1482 passed, uv run ruff check . clean, uv run mypy clean (round-2 rerun); Jev decide
  battery post-003 preserved baseline top cues; participant review consolidated, advisory
  human_review_required with no severity change.
source_path: .harpia/tasks/future/stack-skill-schema-evolution/003-catalog-graph-migration.md
---
# HARPIA-CATALOG-GRAPH-MIGRATION-003 — Catalog graph migration (schema v2)

## Status and authorization

- Operator launched this canonical cycle on 2026-12-13 ("pode lancar o ciclo
  canonico de dev") after approving the final implementation proposal.
- Branch: `dev/stack-skill-schema-evolution` (trail branch; single merge to
  `main` only after card 006). Preconditions verified before launch: the
  `fix/integrative-review-015-corr-001` merge was reconciled and committed as
  `ea52a26` (full suite 1450 passed), and a live Jev `decide_stack` baseline
  battery ran on the pre-003 catalog (script/results in
  `/tmp/opencode/decide-battery/`, supplementary evidence only).
- Type: standard. Source card:
  `.harpia/tasks/future/stack-skill-schema-evolution/003-catalog-graph-migration.md`.
  Design record: `.harpia/context/stack_skill_schema_evolution.md`.
- Implementer (named by this task): `python-implementer`.
- Reviewers: `reviewer`, `reviewer-2` (models resolved live at launch).
  Suggested optional gates: `mcp-protocol-reviewer`, `qa-regression-reviewer`
  (final selection belongs to `select_gates`). Final handoff:
  `context-reviewer` (may edit only `.harpia/context/**`) before promotion.

## Objective

Replace the nested-list catalog with the flat stack-only graph: shallow
entities plus typed relations in YAML (schema v2, clean break, no loader
compatibility shim), loaded into validated adjacency. `list_stack_catalog`,
`check_stack_compatibility`, and `decide_stack` resolve over the graph;
frontend technologies become first-class; `spring-boot` is one canonical
entity shared across languages (Java edge in this card; Kotlin is card 006).

## Approved decisions (operator, 2026-12-13)

- D1 (expanded): substrate runtime names are **not** catalog aliases and not
  entities (`jvm`, `java virtual machine`, `dotnet`, `cpython`, `php-runtime`,
  `php interpreter` all unsupported in `language`). Only selectable runtime
  entities exist — `nodejs` today. This supersedes the design-record and
  card-006 lines that expected substrate aliases / a `jvm` alias on Java and
  Kotlin; `check(language, "jvm")` is unsupported here and in 006.
- D2: in this card, rendering-mode, renderer, and data-modeling skills are
  not selected and impose no validation; they return in card 004 via
  skill-side `applies_to` selectors. Intermediate trail-branch skill sets
  shrink accordingly (accepted, recorded delta).
- D3: `decide_stack` result loses `data_models` and `selection_kind`.
- D4: `src/harpia/decider/sequential.py` and
  `src/harpia/engine/use_cases/implement_stack.py` are inside the perimeter.
- D5: `data_category` literals are `relational` and `document`.
- D6: in this card a plan `frontend_technology` still requires a
  `frontend_rendering_mode`; generic axes revisit this in card 005.
- Cuts from the second pass: no `supported_roles`; question fields `order`,
  `category`, `selection` removed (file order governs); one source for
  category constants; no public graph type (loader-private adjacency plus
  small helpers); alias entries pruned to distinct normalized forms != id;
  `assumptions` removed from the decide result (sole producer was the
  sentinel branch); one shallow entity model instead of a discriminated
  union of six classes.

## Included

### Catalog data (schema v2)

- `technologies.yml`: `entities` + `relations`. Inventory preserved from the
  current catalog: 20 entities (languages `java`, `csharp`, `python`,
  `javascript`, `php`; frameworks `spring-boot`, `aspnet-core-mvc`, `django`,
  `express`, `symfony`, `laravel`; runtime `nodejs`; frontend technologies
  `vanilla-web`, `react`, `nextjs`; primary databases `postgresql`, `sqlite`,
  `mongodb`, `mysql`; auxiliary store `redis`) grouped in that category order,
  and 7 relations (one `implemented_under` framework->language per framework,
  `runs_on` `javascript -> nodejs`). Ids and labels preserved.
- Entity fields: `id`, `category`, `label`, `aliases`,
  `skill_references` (explicit transitional field, removed in card 004), plus
  `data_category` only on `primary_database`. Aliases keep only the first
  alias per normalized form distinct from the normalized id. `nodejs` carries
  no skill references.
- Removed: sentinel entities (`no-framework`, `no-primary-database`,
  `no-auxiliary-store`), data-model entities, substrate runtime entities and
  their aliases, rendering-mode entities, `server_rendering` /
  `renderer_references`, `supported_roles`, legacy `role` fields.
- `questions.yml`: questions in file order with fields `id`, `prompt`,
  `response` (default `choice`), and `options_source` XOR `choices`.
  `primary_database_model` question removed; rendering mode becomes static
  choices of the fixed enum; `primary_database` options are all primary
  database entities; framework options come from the selected language's
  adjacency. Options sources are category-based and closed.

### Models and loader

- One strict shallow entity model; validator requires `data_category` iff
  category is `primary_database` and forbids it otherwise. Relation model:
  `type`, `source`, `target`.
- `load_catalog` fails closed on: non-2 schema versions; duplicate entity ids
  globally; alias hygiene violations (normalized alias equals own id or
  duplicates another alias of the same entity); unknown relation endpoints;
  wrong category pair for the relation type; duplicate relation triples;
  frameworks with zero `implemented_under`; runtimes with zero incoming
  `runs_on`; unknown/empty question options sources; choices+source both set.
- Loader-private adjacency built during validation; public helpers only:
  `entities_by_category` (file order) and outgoing/incoming entity lookup by
  relation type (relation order). No public graph type.
- Category constants live once in `catalog/models.py` (entity categories and
  the five-value public facade); `engine/requests.py` imports/re-exports.
  Removed: duplicate constants, namespace mapping/entries layer, public
  namespace-based `resolve_alias` surface.
- `resolve_technology`: facade `database` maps to `primary_database`;
  `language` resolution also matches id/aliases of runtimes reachable via
  `runs_on` (Node aliases resolve `javascript`); ambiguity across languages
  stays `AmbiguousAliasError`. `list_technology_entries` follows entity file
  order with no deduplication.

### Use cases and adapters

- `list_stack_catalog`: five facade categories, `frontend_technology`
  appended last (result dict and MCP schema `required` together).
- `check_stack_compatibility`: rendering-mode names unsupported in
  `frontend_technology`; sentinels and substrate names unsupported in their
  categories; `available_ids` from the new lists.
- `decide_stack`: languages by category; frameworks via incoming
  `implemented_under` of each scored language; rendering mode from static
  choices; frontend technologies by category; primary databases scored
  directly (no model branch, no auto-select); auxiliary by choice. Result
  fields: `backend_languages`, `backend_frameworks`, `frontend_modes`,
  `frontend_technologies`, `primary_databases`, `auxiliary_stores`,
  `evidence`, `missing_information`, `next_questions`. Evidence captured by
  returned segments/question id, not fragile positional indexing.
- `decider/sequential.py`: iterate questions in file order; drop
  `selected_database_data_model` (simplify the executor context to the
  selected backend language only).
- `skills/models.py` / `planning.py`: `ApprovedStackPlan` loses
  `primary_database_model`; `frontend_rendering_mode` accepts only
  `server-rendered|client-rendered|hybrid`; infrastructure-free validations
  via graph edges (framework<->language, language->runtime); database and
  auxiliary by entity presence (absence = none); sentinel ids are unknown
  entities and fail; skill ids resolve in order language, framework,
  frontend technology, primary database, auxiliary store from transitional
  entity `skill_references` only. Parity examples: pure `python` ->
  `(python,)`; frontend-only client-rendered+`react` -> `(react,)`; Java +
  spring-boot + server-rendered + postgresql + redis ->
  `(java, spring-boot, postgresql, redis)`.
- `engine/use_cases/implement_stack.py`: storage agent selection no longer
  excludes sentinel literals.
- MCP: category enum/message lists the five facade categories everywhere
  (engine request, translator, server schemas incl. list `required`);
  `implement_stack` input loses `primary_database_model`; decide payload
  loses `data_models`/`assumptions` keys.

## Non-goals (excluded)

- Skill registry/packages, `applies_to`, planner/adopter list/bind (004).
- Generic plan axes, solver traces, rendering-mode compatibility constraints
  (005; none added here beyond the retained D6 presence rule).
- Kotlin/Angular or any new technology/skill content (006).
- Starter templates, application generation, packaging changes.
- Any edit under `.harpia/**` by the implementer (lifecycle record belongs to
  the architect; context files belong to the final context-reviewer handoff).

## Permitted files (implementer whitelist)

- `catalog/stacks/technologies.yml`, `catalog/stacks/questions.yml`
- `src/harpia/catalog/models.py`, `src/harpia/catalog/loader.py`,
  `src/harpia/catalog/__init__.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/list_stack_catalog.py`,
  `src/harpia/engine/use_cases/check_stack_compatibility.py`,
  `src/harpia/engine/use_cases/decide_stack.py`,
  `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/skills/models.py`, `src/harpia/skills/planning.py`
- `src/harpia/decider/sequential.py`
- `src/harpia/adapters/mcp/server.py`, `src/harpia/adapters/mcp/translator.py`,
  `src/harpia/adapters/mcp/contracts.py`
- Tests: `tests/test_catalog_loader.py`, `tests/test_catalog_resources.py`,
  `tests/test_check_stack_compatibility.py`,
  `tests/test_mcp_list_stack_catalog.py`,
  `tests/test_mcp_check_stack_compatibility.py`, `tests/test_decide_stack.py`,
  `tests/test_mcp_decide_stack.py`, `tests/test_decider.py`,
  `tests/test_approved_stack_planning.py`,
  `tests/test_hierarchical_skill_planning.py`,
  `tests/test_skill_content_contract.py`, `tests/test_agent_materialization.py`,
  `tests/test_mcp_implement_stack.py`, `tests/test_mcp_server.py`

## Acceptance criteria

- [ ] Real catalog loads under schema v2 (20 entities, 7 relations); no
  sentinel, data-model, substrate-runtime, `supported_roles`, or
  `server_rendering` remains; relation validation fails closed on the
  synthetic cases listed above.
- [ ] `list_stack_catalog` includes `frontend_technology` with
  `vanilla-web`, `react`, `nextjs`; `check_stack_compatibility` accepts that
  category, rejects rendering-mode names there, rejects sentinels and
  substrate names, and still resolves Node aliases to `javascript`.
- [ ] One canonical `spring-boot` entity; pure-language plans validate by
  framework absence; concrete databases carry `data_category`.
- [ ] Approved-plan skill sets match the D2 examples; sentinel selections and
  `primary_database_model` fail closed.
- [ ] Targeted preserved-semantics tests (absorbed ex-card 002) pass with
  only the recorded deltas differing; the Jev battery rerun on the new
  structure keeps the baseline top hits (architect supplement, after gate).

## Verification ownership

- Implementer perimeter (exact): `uv run pytest tests/test_catalog_loader.py
  tests/test_catalog_resources.py tests/test_check_stack_compatibility.py
  tests/test_mcp_list_stack_catalog.py
  tests/test_mcp_check_stack_compatibility.py tests/test_decide_stack.py
  tests/test_mcp_decide_stack.py tests/test_decider.py
  tests/test_approved_stack_planning.py
  tests/test_hierarchical_skill_planning.py
  tests/test_skill_content_contract.py tests/test_agent_materialization.py
  tests/test_mcp_implement_stack.py tests/test_mcp_server.py -q`
  The implementer does not run the complete suite and does not commit.
- Architect hard gate (exactly once, after perimeter evidence, before
  reviewers): `uv run pytest`; `uv run ruff check .`; `uv run mypy`. Record
  command, exit code, and limitations in this task. Reviewers/gates do not
  rerun repository suites.

## Risks

- Intermediate trail state until card 004: reduced approved-plan skill sets
  (D2) and transitional `skill_references` must be removed by 004.
- `data_category` literals lock the card-004 selector vocabulary.
- Label/id preservation is required except recorded removals; do not rename
  `javascript` label or other preserved labels in this card.
- After the architect gate passes, application/test files freeze; any later
  change invalidates the suite evidence.

## Lifecycle events

```yaml
- type: gate-selection
  status: selected
  answers:
    http-api-reviewer: "no"
    mcp-protocol-reviewer: "yes"
    dba-reviewer: "no"
    screen-design-reviewer: "no"
    system-design-reviewer: "yes"
    qa-regression-reviewer: "yes"
    auth-and-secrets-reviewer: "no"
    cli-reviewer: "no"
    performance-reviewer: "no"
    concurrency-reviewer: "no"
    observability-reviewer: "no"
    filesystem-reviewer: "yes"
    security-reviewer: "yes"
  selected_gates:
    - mcp-protocol-reviewer
    - system-design-reviewer
    - qa-regression-reviewer
    - filesystem-reviewer
    - security-reviewer
  unclear_gates: []
  operator_confirmation_required: false
- type: cycle-launch
  authorized_at: "2026-12-13"
  authorized_by: operator
  implementer: python-implementer
- type: operator-adjustment
  authorized_at: "2026-12-13"
  authorized_by: operator
  scope: "Pre-review verification gate for this cycle"
  instruction: >-
    Before any reviewer/gate launch, the architect verifies the implementer's
    diff against this contract and checks the perimeter test evidence. Any
    defect or failing test produces an append correction round in this task
    body (same task identity, header untouched) sent to the implementer;
    verification repeats until the architect accepts the implementation and
    the tests pass. Only then does the architect run the full-suite hard
    gate and launch the review cycle.
- type: pre-review-correction-round
  round: 1
  authorized_at: "2026-12-13"
  authorized_by: architect-pre-review-verification
  findings:
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-PREVIEW-001
- type: pre-review-verification
  round: 1
  authorized_at: "2026-12-13"
  authorized_by: architect
  status: accepted
  summary: >-
    Correction diff matches the append exactly; architect reran
    tests/test_decide_stack.py (7 passed). Implementer perimeter evidence
    after the fix: 175 passed. Proceeding to the architect hard gate before
    any reviewer/gate launch.
- type: architect-hard-gate
  authorized_at: "2026-12-13"
  authorized_by: architect
  commands:
    - "uv run pytest"
    - "uv run ruff check ."
    - "uv run mypy"
  results:
    pytest: "exit 0 — 1482 passed in 684.06s"
    ruff: "exit 0 — All checks passed!"
    mypy: "exit 1 — 12 errors in 4 files (see correction round 2)"
  status: failed-mypy-only
- type: pre-review-correction-round
  round: 2
  authorized_at: "2026-12-13"
  authorized_by: architect-pre-review-verification
  findings:
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-PREVIEW-002
- type: pre-review-verification
  round: 2
  authorized_at: "2026-12-13"
  authorized_by: architect
  status: accepted
  summary: >-
    Correction diff matches the append exactly (loader variable rename,
    explicit re-exports, RenderingMode alias + translator validation,
    redundant cast removed). Implementer evidence: mypy exit 0, scoped ruff
    exit 0, perimeter 175 passed.
- type: architect-hard-gate
  authorized_at: "2026-12-13"
  authorized_by: architect
  commands:
    - "uv run pytest"
    - "uv run ruff check ."
    - "uv run mypy"
  results:
    pytest: "exit 0 — 1482 passed in 721.19s"
    ruff: "exit 0 — All checks passed!"
    mypy: "exit 0 — Success: no issues found in 100 source files"
  status: passed-code-frozen-for-review
- type: reviewer-model-resolution
  authorized_at: "2026-12-13"
  source_tool: resolve_reviewer_models
  semantics: distinct
  materialized_drift: false
  requested:
    reviewer:
      model: "mimo/mimo-V2.6-pro"
      source: installation
      materialized_status: matched
    reviewer-2:
      model: "openai/gpt-5.6-luna"
      source: installation
      materialized_status: matched
  attested: unattested-unless-harness-returns-model-metadata
- type: reviewer-launch
  authorized_at: "2026-12-13"
  authorized_by: architect
  participant_id: reviewer
  requested_model: "mimo/mimo-V2.6-pro"
  launch_outcome: >-
    First explicit launch failed in this harness (model id not available,
    case-sensitive); relaunched same declared participant with the
    harness-available equivalent id mimo/mimo-v2.6-pro.
  launched_model: "mimo/mimo-v2.6-pro"
  attested: unattested-unless-harness-returns-model-metadata
```

## Pre-review correction round 1 (architect verification append)

Architect verification evidence for the initial pass: independent rerun of
the exact perimeter command passed (`174 passed`), and direct contract smoke
checks reproduced the card examples (20 entities / 7 relations; Node aliases
resolve `javascript`; substrate and sentinel names unsupported; planning
examples `python`, frontend-only `react`, and Java/Spring/PostgreSQL/Redis
match the D2 sets). One contract defect was found and must be corrected
before the architect hard gate and any review launch.

### HARPIA-CATALOG-GRAPH-MIGRATION-003-PREVIEW-001 — missing primary-database producer

- Evidence: `src/harpia/engine/use_cases/decide_stack.py` scores primary
  databases directly (lines 202-204) but never appends to
  `missing_information` when the scored proposals are empty, unlike backend
  language, frontend rendering mode, frontend technology, and auxiliary
  store in the same function. Pre-003 behavior surfaced the analogous
  unresolved primary-data state in `missing_information`.
- Required fix: when no primary database proposal results from scoring,
  append `"primary database"` to `missing_information` (same sorted-set
  result semantics as the other axes). No other decide behavior changes.
- Required test: extend the focused decide tests so a service returning
  `noul` for the `primary_database` scoring yields empty
  `primary_databases` and `missing_information` containing
  `"primary database"`, while the scored path remains unchanged.
- Scope for this round only:
  `src/harpia/engine/use_cases/decide_stack.py` and
  `tests/test_decide_stack.py`.
- After fixing, rerun the exact implementer perimeter command from
  "Verification ownership" and report its exit code/count. Stop again for
  architect verification; do not run the full suite.

## Pre-review correction round 2 (architect hard-gate append)

Architect hard gate over the round-1-accepted code: `uv run pytest` passed
(1482 passed in 684.06s) and `uv run ruff check .` passed, but `uv run mypy`
failed with 12 errors in 4 files. Per the operator's pre-review rule, no
reviewer/gate launch happens until this is corrected and re-verified.

### HARPIA-CATALOG-GRAPH-MIGRATION-003-PREVIEW-002 — mypy gate failures

Required fixes (typing only; no behavior change except where noted):

1. `src/harpia/catalog/loader.py` (7 errors, `_validate_references`): the
   question loop reuses the variable name `source` previously typed as
   `TechnologyEntity | None` for relation endpoints. Rename the question
   loop variable (e.g. `options_source`) so endpoint and options-source
   typing are distinct.
2. `src/harpia/engine/requests.py` (3 errors: consumers in
   `list_stack_catalog.py`, `adapters/mcp/translator.py`,
   `adapters/mcp/server.py`): the catalog category names imported into
   requests are not explicit re-exports for mypy. Make the re-export
   explicit (identical-name `as` aliases) so existing imports from
   `harpia.engine.requests` keep working with no behavior change.
3. `src/harpia/adapters/mcp/translator.py` (2 errors):
   - `to_check_stack_compatibility_request`: remove the redundant
     `cast(TechnologySupportCategory, ...)` (membership validation already
     narrows) and drop the now-unused import if it becomes unused.
   - `to_implement_stack_request`: `frontend_rendering_mode` is
     `str | None` but `ApprovedStackPlan` expects the literal enum. Define a
     named `RenderingMode` literal alias in `src/harpia/skills/models.py`
     and use it for the plan field; validate the translator argument against
     the allowed values, raising `ValueError` for any other value before
     constructing the plan (same boundary behavior as today's validation
     error), then pass the typed value.
- Scope for this round only: `src/harpia/catalog/loader.py`,
  `src/harpia/engine/requests.py`, `src/harpia/skills/models.py`,
  `src/harpia/adapters/mcp/translator.py`. No test files should need changes;
  if a test must change, report why instead of expanding scope silently.
- After fixing, run `uv run mypy`, `uv run ruff check` on the touched files,
  and the exact implementer perimeter command from "Verification ownership";
  report exit codes/counts. Stop again for architect verification: the
  architect will rerun the full hard gate (suite + ruff + mypy) before any
  reviewer/gate launch.

## Architect supplement — Jev decide_stack battery post-003

Same 4-description battery as the pre-003 baseline
(`/tmp/opencode/decide-battery/battery_post.py`, results in
`results-post003.json`; supplementary live evidence, not a repository test).
The baseline script initially failed with `AttributeError` because it still
read the removed `data_models`/`assumptions` fields; after adapting the
script to the new result shape, all 4 cases completed in ~5.5s with no
errors and no missing information. Top-scored cues preserved: python/sqlite,
java/spring-boot/server-rendered/postgresql/redis,
javascript/express/mongodb/redis, php/laravel/client-rendered/react/mysql.
Expected deltas vs baseline: evidence count 22 (was 29), mongodb now scored
0.98 (was auto-select null), no sentinel duplicates. Known pre-existing
limitation unchanged: frontend mode/technology and auxiliary store are
forced choices, so auxiliary resolves to redis even when not needed
(absence semantics for choice questions belong to card 005).

## Review consolidation (architect)

- Participants present in `resume_findings`: `mcp-protocol-reviewer` (3),
  `qa-regression-reviewer` (4), `security-reviewer` (1),
  `system-design-reviewer` (4) — 12 findings total: 1 Medium, 9 Low,
  2 Informational; no Critical/High.
- Participants that returned "no findings" without a batch (recorded from
  their returns, not inferred from the bundle): `reviewer`, `reviewer-2`,
  `filesystem-reviewer`.
- Reviewer model launch note: `reviewer` requested `mimo/mimo-V2.6-pro`
  failed availability in this harness and relaunched as the same declared
  participant with `mimo/mimo-v2.6-pro`; `reviewer-2` launched with
  `openai/gpt-5.6-luna`. Attested models: unattested (no harness model
  metadata returned); no cross-family claim is made from launch parameters.
- Participant System One front matter: dispositions `consistent` for
  MCP-001 and QA-004 (raw `no_suspicion_detected`), `human_review_required`
  for the other 10 (diagnostic `review_context_unavailable`); triage tags
  empty on all 12. Advisory only; severities unchanged.
- Architect advisory call after consolidation: first attempt returned
  `finding_malformed` for all 12 because the architect payload omitted the
  advisory `content` field (architect-side payload defect, not a finding
  defect). Retried with structured content: all 12
  `human_review_required`, diagnostic `review_context_unavailable`, no
  alerts, model metadata `jev-1.14.0`, no automatic correction/promotion.
  Advisory outcome recorded as uncertain/human-review; it did not change
  any severity or disposition.
- Status: awaiting operator disposition. No automatic correction or
  promotion. Code remains frozen pending that decision.

## Operator disposition (2026-12-13)

- Decision: **corrective cycle approved** with a new implementer instance.
  Replacement task: `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001`.
- Accepted for correction: MCP-001; MCP-002 + SYS-001 (merged rendering-enum
  seam); SYS-004; SEC-001; SYS-003; QA-001; QA-002; QA-003; QA-004 — plus the
  new tests pinning each production fix.
- Accepted residual / deferred: SYS-002 and MCP-003 (duplicate facade
  literals in server schemas/messages and loader map). No current mismatch;
  revisit when the facade actually changes or card 005 touches those schemas.
- No other findings are carried into the corrective task. This task is to be
  deprecated via `promote_task` after the final context-reviewer handoff;
  approval is not claimed for the uncorrected seams.
