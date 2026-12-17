---
signature_version: 2
task_id: HARPIA-GO-FASTAPI-VUE-CONTENT-007
kind: standard
status: promoted
date: '2026-12-16'
module: stack-catalog-expansion
objective: Wire Go, FastAPI, Vue and the contextual Vue SSR skills into the catalog,
  registry, packaging and tests so the MCP stack functions expose them.
scope_summary: Catalog entities and one relation, four registry entries, pyproject
  data-files, README counts, optional cross-reference paragraphs in python/javascript
  skills, and focused test updates; no engine, schema or MCP contract change. vue-ssr
  is contextual deviation from the original card, by explicit operator instruction.
keywords:
- catalog
- fastapi
- go
- mcp
- packaging
- registry
- skills
- typescript
- vue
- vue-ssr
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Wired Go, FastAPI, Vue and the contextual Vue SSR skills into the
  schema-v2 catalog (27 entities / 11 relations), the 84-skill registry (53 definition,
  15 identity, 16 contextual), wheel packaging data-files, README counts, python/javascript
  cross-references, and focused tests; no engine, schema, or MCP contract change.
  The three review findings (all test-evidence gaps) were corrected by direct test
  pins under explicit operator instruction, followed by a full architect gate rerun
  and the final context-reviewer handoff.
verification_summary: 'Architect gate rerun after correction: uv run pytest -q exit
  0 (1654 passed, 2 pre-existing FastMCP deprecation warnings, 1229s); uv run ruff
  check . exit 0; uv run mypy exit 0 (124 files); uv build --wheel exit 0 with go/fastapi/vue/vue-ssr
  SKILL.md present. Implementer perimeter 149 passed. Reviews: reviewer clean (Informational),
  system-design-reviewer clean (Informational), reviewer-2 Medium and qa-regression
  Medium+Low test-evidence gaps, all corrected by pins and rerun. Operator overrides
  recorded: system-design+qa gates chosen manually over select_gates all-no; direct
  same-task correction instead of formal corrective cycle. Advisory System One architect
  call returned human_review_required/finding_malformed, recorded as limitation, not
  clearance. Reviewer models distinct at resolution, attested unattested (harness
  returned no metadata; reviewer relaunched with exact catalog model id after case
  mismatch).'
source_path: .harpia/tasks/future/stack-catalog-expansion/007-go-fastapi-vue-content.md
---

# HARPIA-GO-FASTAPI-VUE-CONTENT-007 — wiring of Go, FastAPI, Vue and Vue SSR

## Objective

Wire the skill bodies already created and committed (`go`, `fastapi`,
`vue`, contextual `vue-ssr`) into the schema-v2 catalog, skill registry,
packaging, README counts, and focused tests so the existing MCP stack
functions expose them. This completes planned card 007 of the
`stack-catalog-expansion` sequence on the current foundation: flat
schema-v2 graph, skill-side `applies_to`, explicit ordered
`technology_ids` plans, unified `storage`. No engine, schema,
relation-type, or MCP contract change is included.

## Baseline and prior direct steps (operator-authorized)

- Baseline commit `cdec83d` on `dev/kotlin-angular-stack-content`:
  card-006 wiring + CLI/MCP adapter evolution merge (HEAD `6f82b7d`)
  + the four new skill bodies. Operator authorized the commit and the
  canonical cycle on 2026-12-16.
- The `go`, `fastapi`, `vue`, and `vue-ssr` bodies were created
  directly by the architect under explicit operator instruction
  (same recorded pattern as the card-006 skill-creation step),
  informed by official docs/release notes and public skill
  repositories as topic sources only; all bodies are original Harpia
  content. Operator content validation was granted ("ta otimo").
- Recorded deviation from the original card 007: `vue-ssr` is added
  as a task-activated contextual skill (mirroring `angular-ssr`)
  despite the card excluding Vue SSR operations skills. Operator
  instruction 2026-12-15/16. Target counts therefore become 84
  skills (53 definition, 15 identity, 16 contextual), not 83.
- Recorded process override for this turn: the operator asked to see
  the selected gates and validate them before the cycle starts, so
  gate results will be presented before implementer delegation even
  when `select_gates` answers are definite.

## Included

- Catalog (`catalog/stacks/technologies.yml`): `go` language (alias
  `golang`, appended after `php`), `fastapi` framework after `django`,
  `vue` frontend technology after `angular`; one relation
  `fastapi -> python` (`implemented_under`, after `django -> python`).
  Counts 24 -> 27 entities, 10 -> 11 relations. `questions.yml`
  unchanged.
- Registry (`libraries/skills/registry.yml`): `go` and `fastapi`
  (definition, approved-plan, backend-developer, entity selector),
  `vue` (definition, approved-plan, frontend-developer, entity
  selector), `vue-ssr` (contextual, task activation, frontend-developer,
  `applies_to: []`, placed after `angular-ssr`). No provenance.
- Packaging: 8 new data-file lines in `pyproject.toml` (2 per skill);
  `libraries/skills/README.md` index rows + total 84; root READMEs
  (en/pt-BR/fr) skill count 84.
- Optional cross-reference paragraphs (operator-approved):
  `python/SKILL.md` (FastAPI/Pydantic transport contract) and
  `javascript/SKILL.md` (Vue SFCs in JavaScript plans). The
  `typescript` skill already covers Vue; no change there.
- Focused test updates per the plan map (catalog loader/resources,
  MCP list/compat, decide-stack pins, approved-plan matrix, skill
  content contract, skill loader, contextual planning, packaging),
  after auditing every pinned count/list under `tests/`.

## Non-goals

- No Go framework entity (gin/chi/fiber), no `nuxt` entity, no Vue
  starter templates, no Rust/Axum (card 008), no ML/data frameworks,
  no TypeScript changes beyond existing coverage, and no
  engine/schema/MCP contract change. Pure Go validates by framework
  absence; `decide_stack` already tolerates an empty framework
  segment for a language (verified in code; test expectation only).

## Permitted files

- `catalog/stacks/technologies.yml`
- `libraries/skills/registry.yml`, `libraries/skills/README.md`
- `libraries/skills/go/**`, `libraries/skills/fastapi/**`,
  `libraries/skills/vue/**`, `libraries/skills/vue-ssr/**`
  (bodies already validated; touch only if wiring/review requires)
- `libraries/skills/python/SKILL.md`, `libraries/skills/javascript/SKILL.md`
- `pyproject.toml`, `README.md`, `README.pt-BR.md`, `README.fr.md`
- Focused tests: `tests/test_catalog_loader.py`,
  `tests/test_catalog_resources.py`, `tests/test_mcp_list_stack_catalog.py`,
  `tests/test_check_stack_compatibility.py`, `tests/test_decide_stack.py`,
  `tests/test_approved_stack_planning.py`,
  `tests/test_skill_content_contract.py`, `tests/test_skill_loader.py`,
  `tests/test_contextual_skill_planning.py`, `tests/test_skill_packaging.py`,
  plus any other test file the pre-edit pin audit proves affected
  (record the reason in this task before editing it).
- `.harpia/context/**` only through the final context-reviewer handoff.

## Acceptance criteria

- [ ] `list_stack_catalog` shows `go` under language, `fastapi` under
      framework (`django` unchanged), `vue` under frontend_technology;
      `check_stack_compatibility` resolves `go`, `golang`, `fastapi`, `vue`.
- [ ] Approved plans resolve exactly: pure `go` by framework absence;
      `(python, fastapi)` -> {python, fastapi}; `(python, django)` and
      `(javascript, express)` unchanged; `(typescript, vue)` and
      `(javascript, vue)` resolve language skill + `vue`; mismatched
      pairs (`go+django`, `fastapi` without `python`) rejected with
      graph-declared alternatives.
- [ ] `vue-ssr` never appears in approved-plan resolution; as a
      contextual task-activated skill it resolves only for
      `frontend-developer` (mirroring `angular-ssr`).
- [ ] New packages pass registry/package/content-contract validation
      and load from the wheel; recipients match the plan shapes.
- [ ] Registry, packaging test, and READMEs agree on 84 skills /
      27 entities / 11 relations; no stale pins remain under `tests/`.

## Verification ownership

- Implementer perimeter (focused, TDD loop; implementer does not run
  the full suite): `uv run pytest tests/test_catalog_loader.py
  tests/test_catalog_resources.py tests/test_mcp_list_stack_catalog.py
  tests/test_check_stack_compatibility.py tests/test_decide_stack.py
  tests/test_approved_stack_planning.py
  tests/test_skill_content_contract.py tests/test_skill_loader.py
  tests/test_contextual_skill_planning.py tests/test_skill_packaging.py`
- Architect hard gate (exactly once, after perimeter evidence, before
  reviews): `uv run pytest`; `uv run ruff check .`; `uv run mypy`;
  `uv build --wheel` with inspection of the four new SKILL.md paths in
  the wheel. Record exact commands, exit codes, warnings, duration.
- Reviewers/gates do not rerun the repository suite; supplemental
  custom tests only in isolated `/tmp/opencode/HARPIA-GO-FASTAPI-VUE-CONTENT-007/`.

## Roles

- Implementer: `backend-developer` (single author; shared files).
- Reviewers: `reviewer` + `reviewer-2` (mandatory pair, outside gate
  selection; models via live `resolve_reviewer_models` at launch).
- Optional gates: result of `select_gates` recorded below; the card's
  suggestion was `qa-regression-reviewer` + `security-reviewer`.
- Final handoff: `context-reviewer` (context files only).

## Risks

- Exact-order list pins across the suite (card-006 lesson); audit all
  of `tests/` for count/list expectations before editing.
- decide-stack segment alignment when `go` contributes an empty
  framework segment (test-only expectation change expected).
- The retained `stash@{0}` from the conflicted pop is duplicate of the
  baseline commit `cdec83d`; dropping it is an operator decision and
  does not affect this task.

## Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-15"
  authorized_by: operator
  scope: "Creation of the go/fastapi/vue/vue-ssr skill bodies directly by the architect, before task signing"
  skipped_stages:
    - sign_task (at creation time)
    - select_gates (at creation time)
    - delegation
    - review
  reason: "Explicit operator instruction: architect produces the skill files first, following the card-006 precedent; content validated by operator before wiring."
- type: operator-bypass
  authorized_at: "2026-12-15"
  authorized_by: operator
  scope: "vue-ssr contextual skill added despite card 007 excluding Vue SSR operations skills"
  skipped_stages: []
  reason: "Explicit operator instruction; recorded deviation, counts target 84 skills instead of 83."

## Gate selection record

- Operation: Harpia MCP `select_gates` on the exact resolved instance
  (`fam_ea8842589dfb460ab8c4eb1bddba6c3f` /
  `inst_fcdde3ecbb114856b2296cc61e4cd3e6`), 2026-12-16.
- Available gate IDs supplied: the 13 canonical optional gates.
- Result: `status: selected`, `operator_confirmation_required: false`.
- Answers (all definite): http-api-reviewer=no,
  mcp-protocol-reviewer=no, dba-reviewer=no, screen-design-reviewer=no,
  system-design-reviewer=no, qa-regression-reviewer=no,
  auth-and-secrets-reviewer=no, cli-reviewer=no,
  performance-reviewer=no, concurrency-reviewer=no,
  observability-reviewer=no, filesystem-reviewer=no, security-reviewer=no.
- Suggested gates: none. Unclear gates: none.
- Note: this differs from the card's suggestion (qa-regression-reviewer
  + security-reviewer). Per the operator's explicit instruction this
  turn, the selected set is presented for validation before any
  delegation; the mandatory reviewer pair and final context review
  remain outside optional gate selection.
- Baseline commit before signing: `cdec83d` (operator-authorized).
  `sign_task` receipt: outcome `created`, coordination `registered`,
  header_sha256 `2ad28e7a6e023d4f298a61abff50731bb0a8f81da3ec2530723d2d946b91c2d9`.

## Gate selection amendment (operator decision, 2026-12-16)

- The operator validated the gate presentation and chose the optional
  gates `system-design-reviewer` and `qa-regression-reviewer`.
- This is an explicit operator override of the `select_gates` result
  (`selected`, all 13 answers `no`, no suggested gates) and partially
  diverges from the card suggestion (`qa-regression-reviewer` kept,
  `security-reviewer` replaced by `system-design-reviewer`).
- Selected optional gates for launch: `system-design-reviewer`,
  `qa-regression-reviewer` (two-gate rule satisfied). The mandatory
  `reviewer`/`reviewer-2` pair and final `context-reviewer` remain
  outside optional gate selection.
- Canonical cycle authorized by the operator on 2026-12-16; this
  amendment is the launch confirmation for the corrected gate set.

## Architect hard gate evidence (2026-12-16)

- Implementer perimeter (backend-developer report, inspected by
  architect): RED 18 failed / 130 passed on new expectations before
  wiring; GREEN exact perimeter command exit 0, 149 passed in 22.36s;
  extra `tests/test_decider.py` exit 0, 1 passed. Extra file reason:
  line 50 pinned Python framework options to {"django"}; now
  {"django", "fastapi"} — audit-proven affected pin, recorded here.
  Ruff on changed test files: exit 0.
- Architect complete suite (exactly once, before reviews):
  `uv run pytest` — exit 0, 1654 passed, 2 warnings
  (pre-existing FastMCPDeprecationWarning on Tool.inputSchema/
  outputSchema in test_stack_integration_phase4.py), 1546.00s
  internal / 1548s wall clock.
- `uv run ruff check .` — exit 0, all checks passed.
- `uv run mypy` — exit 0, no issues in 124 source files.
- `uv build --wheel` — exit 0; wheel contains
  libraries/skills/go/SKILL.md, fastapi/SKILL.md, vue/SKILL.md,
  vue-ssr/SKILL.md under share/harpia data.
- Counts verified by parsing: 27 entities / 11 relations; 84 skills
  (53 definition, 15 identity, 16 contextual); 26 entity selectors.
- Application/test files frozen from this point; any later change
  requires a new architect full-suite run before promotion.

## Reviewer model resolution (2026-12-16, same session)

- Live MCP `resolve_reviewer_models` on the exact instance: harness
  OpenCode, semantics `distinct`, materialized_drift false, both
  slots matched materialized files.
- Requested assignment: reviewer = mimo/mimo-V2.6-pro (source:
  installation); reviewer-2 = openai/gpt-5.6-luna (source:
  installation). Passed explicitly per launch.
- Attested: recorded only if the harness returns model metadata for
  the launched sessions; otherwise requested-but-unattested, and no
  cross-family diversity claim is made from launch parameters alone.
- Optional gates (system-design-reviewer, qa-regression-reviewer)
  receive no model from this resolver.

## Reviewer launch failure disclosure (2026-12-16)

- Launch of declared participant `reviewer` with explicitly resolved
  model mimo/mimo-V2.6-pro failed at the harness model check:
  "Model mimo/mimo-V2.6-pro is not available." No session ran and no
  submission exists for `reviewer` yet; nothing is fabricated.
- reviewer-2 (openai/gpt-5.6-luna) and the selected gates
  (system-design-reviewer, qa-regression-reviewer) launched
  successfully in parallel.
- Action: verify the actually available mimo model identifier in
  this harness and relaunch the same declared participant `reviewer`
  explicitly, reusing the session resolution; record requested vs
  attested honestly. If no mimo model is available, disclose and
  record the reviewer review as missing (or an explicitly available
  alternative only with disclosure, never a silent substitution).
- Relaunch note: the harness model catalog lists the exact id
  `mimo/mimo-v2.6-pro` (lowercase v); the resolver returned
  `mimo/mimo-V2.6-pro`. Relaunching the same declared participant
  `reviewer` with the exact catalog id of the same model. Requested
  (resolver): mimo/mimo-V2.6-pro; launched: mimo/mimo-v2.6-pro;
  attested: only if harness metadata returns it, otherwise
  requested-but-unattested. No different model was substituted.

## Consolidated review outcome (2026-12-16)

Participants present via `resume_findings` (no expected-participant
registry; only actually-present participants returned):
reviewer (REVIEWER-007-INFO-001, Informational, clean),
reviewer-2 (R2-007-001, Medium), qa-regression-reviewer
(QA-007-RECIPIENT-PIN Medium; QA-007-README-COUNT-PIN Low),
system-design-reviewer (SD-007-INFORMATIONAL-001, Informational,
clean). No Critical or High findings.

Architect adjudication after reading report bodies and verifying
references: all three substantive findings are confirmed
test-evidence gaps (no current wiring/behavior defect found; counts,
recipients and README values are currently correct by direct parse):
- R2-007-001: tests/test_skill_binding_mcp.py:239 tuple still lists
  only the four card-006 definition IDs; treated as an incomplete
  inventory for the binding/list surface (subset loop, not an
  exhaustive assertion), hence an evidence gap against the
  no-stale-pins criterion.
- QA-007-RECIPIENT-PIN: no exact stack_recipients pin for
  go/fastapi/vue (generic nonempty/known-agent assertion only).
- QA-007-README-COUNT-PIN: README numeric 84 counts correct but
  unpinned.

System One (from participant submissions, advisory only, kept
separate from severity): R2-007-001 and QA-007-README-COUNT-PIN
disposition `consistent`, triage none; QA-007-RECIPIENT-PIN
disposition `human_review_required` (diagnostic
review_context_unavailable), triage none; both Informational clean
records `human_review_required` (diagnostic finding_too_long),
triage none. No finding carried triage tags.

Architect advisory `harpia_review_findings` call (no participant_id,
after consolidation, write-free): status `human_review_required`;
all three findings returned `finding_malformed` diagnostics with no
dimensions. Recorded as an uncertain/unavailable advisory outcome —
not a clearance, no severity change, no correction, no promotion.

Reviewer model attestation: reviewer requested
mimo/mimo-V2.6-pro (resolver), launched with exact catalog id
mimo/mimo-v2.6-pro after case-mismatch failure; reviewer-2 requested
openai/gpt-5.6-luna. Harness returned no model metadata in the
completion messages, so both are recorded requested-but-unattested;
no cross-family diversity claim is made from launch parameters
(recorder semantics was `distinct` at resolution time).

Status: awaiting operator disposition (approve / approve with
accepted residuals / corrective cycle). Files remain frozen; no
correction or promotion performed.

## Operator disposition and direct-correction override (2026-12-16)

- Operator disposition: correct the three test-evidence findings
  directly (architect-authored), then promote. This replaces the
  formal corrective-cycle archival/new-task flow for these
  test-only pins.
- Scope of direct correction: test pins only —
  (1) add go/fastapi/vue to the definition inventory in
  tests/test_skill_binding_mcp.py; (2) pin exact stack_recipients
  for go/fastapi/vue; (3) pin the numeric 84 counts in the root
  READMEs and libraries/skills/README.md. No production code,
  catalog, registry, packaging, or documentation text change.
- Skipped stages under this override: formal corrective task
  (deprecated archival + replacement task) and a new reviewer round
  over the pin-only correction. Retained: perimeter rerun, full
  architect gate rerun (suite invalidation rule), final
  context-reviewer handoff, and promote_task archival.
- After correction and gate rerun, operator authorized promotion
  (status promoted) without further disposition round.

## Direct correction evidence (architect, 2026-12-16)

- Pins added: test_skill_binding_mcp tuple +go/fastapi/vue;
  EXPECTED_STACK_RECIPIENTS exact pin in test_skill_content_contract;
  README numeric-count assertions (registry-length-derived) and
  vue-ssr row equality + go/fastapi/vue classification column in
  test_skill_loader. One real defect caught by the new pin: the
  vue-ssr index row in libraries/skills/README.md paraphrased the
  frontmatter description instead of reproducing it — corrected to
  the exact frontmatter text. No production code/catalog/registry
  change.
- Perimeter after correction: exit 0, 51 passed
  (test_skill_binding_mcp, test_skill_content_contract,
  test_skill_loader); ruff on changed files exit 0.
- Full architect gate rerun (suite evidence invalidated by test
  changes, rerun exactly once): `uv run pytest -q` exit 0,
  1654 passed, 2 pre-existing FastMCP deprecation warnings,
  1229.06s; `uv run ruff check .` exit 0; `uv run mypy` exit 0
  (124 files); `uv build --wheel` exit 0 with go/fastapi/vue/
  vue-ssr SKILL.md in wheel. Build artifacts removed after
  inspection.
- All three findings (R2-007-001, QA-007-RECIPIENT-PIN,
  QA-007-README-COUNT-PIN) addressed by the pins above.
