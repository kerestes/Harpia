---
signature_version: 2
task_id: HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006
kind: standard
status: promoted
date: '2026-12-15'
module: stack-skill-schema-evolution
objective: Wire Kotlin, Ktor, Angular, TypeScript and Angular SSR skills into the
  catalog, registry, packaging and tests so the MCP stack functions expose them.
scope_summary: Catalog entities and relations, registry entries, spring-boot Kotlin
  section, pyproject data-files, README counts, and focused tests; no engine, schema,
  or MCP contract changes.
keywords:
- angular
- catalog
- kotlin
- ktor
- mcp
- packaging
- registry
- skills
- typescript
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Promoted with accepted residual findings (3 qa Low + reviewer-2 Informational
  test-evidence gaps). Wired Kotlin, Ktor, Angular, TypeScript and Angular SSR into
  the schema-v2 catalog (24 entities / 10 relations) and the 80-skill registry, added
  the scoped Kotlin section to spring-boot, packaged data-files, updated counts, and
  closed the stack-skill-schema-evolution trail via the final context handoff.
verification_summary: 'Architect gate rerun: uv run pytest -q exit 0 (1644 passed,
  2 pre-existing FastMCP deprecation warnings, 1100.85s); uv run ruff check . exit
  0; uv run mypy exit 0 (102 files); uv build --wheel exit 0 with the five new SKILL.md
  files in the wheel. Implementer perimeter 181+1 passed. Reviews: reviewer PASS (1
  Informational adjudicated), reviewer-2 (1 Informational), qa-regression PASS on
  behavior (3 Low), security PASS 0 findings (empty participant submission rejected
  and disclosed; no persisted report). Advisory System One unavailable (review_context_unavailable),
  recorded as limitation, not a clearance.'
source_path: .harpia/tasks/future/stack-skill-schema-evolution/006-kotlin-angular-stack-content.md
---

# HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006 — wiring of the new skills

## Objective

Wire the operator-validated skill packages created on branch
`dev/kotlin-angular-stack-content` into the catalog, registry, packaging,
and tests so the existing MCP stack functions expose them. This task
completes planned card 006 of the `stack-skill-schema-evolution` trail on
the current foundation (cards 003–005): flat schema-v2 graph, skill-side
`applies_to`, explicit ordered `technology_ids` plans, and unified
`storage`. No engine, schema, relation-type, or MCP contract change is
included.

## Recorded operator override (skill creation step, already executed)

Under explicit operator instruction, the architect created the skill
bodies directly on branch `dev/kotlin-angular-stack-content` (created
from `dev/stack-skill-schema-evolution`) and stopped for operator
content validation, which was granted across review rounds:

- New packages: `libraries/skills/kotlin/SKILL.md`,
  `libraries/skills/ktor/SKILL.md`, `libraries/skills/angular/SKILL.md`,
  `libraries/skills/typescript/SKILL.md` (definition), and
  `libraries/skills/angular-ssr/SKILL.md` (contextual).
- Cross-reference edits: `react`, `nextjs`, `express` intros now name the
  `typescript` definition skill; `angular` composes with `typescript`.
- Skipped for that creation step only: task signing, gate selection,
  delegation, independent review, and the architect full-suite run.
  Structural frontmatter sanity only. This task does not rewrite those
  validated bodies, except the spring-boot Kotlin section below.

## Included

1. Catalog (`catalog/stacks/technologies.yml` only; `questions.yml`
   unchanged): add `kotlin` (language, alias `kotlin language`) after
   `java`; `typescript` (language, alias `ts`) after `javascript`;
   `ktor` (framework) after `spring-boot`; `angular`
   (frontend_technology) after `nextjs`. Relations (+3, inserted next to
   siblings): `spring-boot implemented_under kotlin` after the java edge,
   `ktor implemented_under kotlin`, `express implemented_under
   typescript` after the javascript edge. Final: 24 entities / 10
   relations. No `typescript runs_on nodejs` edge (would make
   `check(language, "node")` ambiguous and break `node -> javascript`).
2. Registry (`libraries/skills/registry.yml`, 75 -> 80 total entries):
   - `kotlin`: definition, activations [approved-plan],
     applies_to [{entity: kotlin}], stack_recipients [backend-developer],
     after `java`.
   - `ktor`: definition, [approved-plan], [{entity: ktor}],
     [backend-developer], after `spring-boot`.
   - `typescript`: definition, [approved-plan], [{entity: typescript}],
     [backend-developer, frontend-developer], after `javascript`.
   - `angular`: definition, [approved-plan], [{entity: angular}],
     [frontend-developer], after `nextjs`.
   - `angular-ssr`: contextual, activations [task], applies_to [],
     compatible_roles [frontend-developer], in the contextual block.
3. Content completion: add a clearly scoped "Kotlin applications" section
   to `libraries/skills/spring-boot/SKILL.md` (platform types, final-class
   proxy effects, coroutines). The shared `spring-boot` entity serves
   Java and Kotlin; the section heading scopes relevance to Kotlin plans.
4. Packaging and counts: `pyproject.toml` data-files (+2 lines per new
   package: SKILL.md + references glob); `README.md`, `README.pt-BR.md`,
   `README.fr.md` (75 -> 80); `libraries/skills/README.md` (+5 table rows;
   fix stale "75 schema-version-1" line to 80 / schema v2). `docs/`
   unchanged (no skill counts there).
5. Focused tests (perimeter of the approved proposal):
   - `test_skill_content_contract.py`: 75 -> 80; entity selectors
     19 -> 23 (kotlin, ktor, angular, typescript); `angular-ssr` in the
     explicit-empty block.
   - `test_skill_loader.py`: total 80; contextual list 14 -> 15.
   - `test_skill_packaging.py`: total 80; wheel contains the 5 new
     SKILL.md paths; installed root loads the full registry.
   - `test_catalog_loader.py`: 24 entities / 10 relations; per-category
     order; `kotlin` frameworks [spring-boot, ktor]; `typescript`
     frameworks [express].
   - `test_catalog_resources.py`, `test_mcp_list_stack_catalog.py`:
     expected ids/labels per category.
   - `test_check_stack_compatibility.py`: resolve `kotlin`, `ktor`,
     `spring` -> `spring-boot`, `angular`, `ts` -> `typescript`;
     unsupported: `angularjs`, `jvm`; preserved: `node` -> `javascript`.
   - `test_approved_stack_planning.py`: (kotlin) -> {kotlin};
     (kotlin, ktor) -> {kotlin, ktor}; (kotlin, spring-boot) ->
     {kotlin, spring-boot}; (java, spring-boot) unchanged;
     (java, ktor) and (typescript, django) rejected with graph
     alternatives; (typescript, express) -> {typescript, express};
     (javascript, express) unchanged; (angular) -> {angular};
     (typescript, angular) -> both skills. Recipients rule unchanged.
   - Skills/MCP listing coverage for the 5 new ids (`list_skills`,
     contextual search/load of `angular-ssr`) in the existing test files
     that already pin those surfaces.

## Non-goals

- No engine, loader, schema, relation-type, or MCP contract changes.
- No Go, Rust, C, C++, FastAPI, or Vue additions (separate future
  decision; expansion wave not approved for this task).
- No Android, Kotlin Multiplatform/Native, or server-side template
  renderers for Kotlin/Spring (e.g. Thymeleaf).
- No starter templates in `templates/stacks/` and no application
  generation.

## Permitted files

- `catalog/stacks/technologies.yml`
- `libraries/skills/registry.yml`, `libraries/skills/README.md`
- `libraries/skills/spring-boot/SKILL.md` (Kotlin section only)
- `pyproject.toml`, `README.md`, `README.pt-BR.md`, `README.fr.md`
- Focused tests listed above.
- `.harpia/context/**` only through the final context-reviewer handoff.
- The five already-created skill packages and the react/nextjs/express
  cross-reference edits are pre-existing validated content in this tree;
  the implementer does not rewrite them.

## Acceptance criteria

- [ ] `list_stack_catalog` shows `kotlin` and `typescript` under
      language, `ktor` under framework (one `spring-boot` entry), and
      `angular` under `frontend_technology`.
- [ ] `check_stack_compatibility` resolves `kotlin`, `ktor`, `spring`,
      `angular`, and `ts`; `angularjs` and `jvm` remain unsupported;
      `node` still resolves to `javascript`.
- [ ] Approved plans resolve exactly the skill sets above; pure Kotlin
      validates by framework absence; mismatched framework/language
      pairs are rejected with graph-declared alternatives.
- [ ] Registry, packaging test, and READMEs agree on 80 skills; the wheel
      loads all five new packages from the installed root.
- [ ] `list_skills` exposes the new definitions with their `applies_to`;
      `search_skills` finds `angular-ssr`; `bind_skills` accepts it as a
      non-identity contextual skill.
- [ ] Trail closure at promotion: context-reviewer transfers durable
      facts and deletes the temporary `stack_skill_schema_evolution`
      context document and its index entry.

## Verification

- Implementer perimeter: `uv run pytest` on the focused test files above.
- Architect gate (once, after perimeter passes):
  `uv run pytest`; `uv run ruff check .`; `uv run mypy`;
  `uv build --wheel`; inspect the wheel for the five new SKILL.md paths;
  `git diff --check`.
- Reviewers/gates do not rerun the repository suite.

## Roles

- Implementer: `backend-developer`.
- General review: `reviewer`, `reviewer-2` (models resolved via MCP at
  launch; requested vs attested recorded separately).
- Optional gates: selection result recorded below; operator approval of
  the selected set required before delegation (explicit operator
  condition for this launch).
- Final: `context-reviewer` handoff before promotion.

## Risks and notes

- Count drift across pinned tests and READMEs is the main mechanical
  risk; tail insertions next to sibling entries keep existing
  order-sensitive skill tuples stable.
- The spring-boot Kotlin section also loads for Java+Spring plans; the
  scoped heading is the mitigation, to be checked in review.
- Branch `dev/kotlin-angular-stack-content` was created from
  `dev/stack-skill-schema-evolution` by operator instruction; no push or
  merge is authorized by this task.

## Gate selection record

- MCP `select_gates` called with the 13 registered optional gate IDs on
  the resolved instance (`fam_ea8842589dfb460ab8c4eb1bddba6c3f` /
  `inst_fcdde3ecbb114856b2296cc61e4cd3e6`, root
  `/home/kerestes/Documentos/Emporio_Mkt/git/Harpia`): status
  `selected`; every answer `no`; suggested gates `[]`; unclear gates
  `[]`; `operator_confirmation_required: false`.
- Planned card 006 had suggested `qa-regression-reviewer` and
  `security-reviewer`; the decider answered `no` to both. Recorded as
  returned, not silently overridden.
- Operator condition for this launch: present the chosen gates for
  approval before delegation.
- Operator approval (2026-12-15): the operator approved adding the two
  card-006-suggested gates — `qa-regression-reviewer` and
  `security-reviewer` — overriding the decider's `no` answers for both.
  Final launched set: `qa-regression-reviewer`, `security-reviewer`
  (exactly two, within the two-gate launch rule), plus the mandatory
  `reviewer`/`reviewer-2` pair. Delegation of `backend-developer`
  authorized after this record.

## Architect-owned gate — first run (failed, correction authorized)

- Implementer perimeter evidence inspected: perimeter 181 passed plus
  packaging 1 passed (`uv run pytest`, RED 19 failed -> GREEN); diff
  inspected (24 entities / 10 relations; registry 80 = 50 definition /
  15 identity / 15 contextual; 23 entity selectors; no prohibited
  files).
- Architect complete suite, exact command `uv run pytest -q`: exit 1,
  1 failed, 1643 passed, 2 warnings (pre-existing FastMCP
  `Tool.inputSchema`/`outputSchema` deprecations in
  `test_stack_integration_phase4.py`), duration 1231.45s.
- Failure: `tests/test_storage_catalog_phase1.py::
  test_catalog_preserves_multiple_declared_framework_languages`
  expected spring-boot languages `[java, example-language]` after
  appending a synthetic relation; the real catalog now also declares
  `kotlin`, yielding `[java, kotlin, example-language]`. Stale pinned
  expectation outside the original perimeter list.
- Correction authorized to `backend-developer`: update only that
  expectation. Progression blocked until the correction lands and the
  complete suite is rerun by the architect (any test change invalidates
  this run).

## Architect-owned gate — rerun after correction (passed)

- Correction landed (single-line expectation update in
  `tests/test_storage_catalog_phase1.py`); implementer reran that file
  only: 9 passed.
- Architect rerun, exact commands `uv run pytest -q` (exit 0;
  1644 passed, 2 pre-existing FastMCP deprecation warnings in
  `test_stack_integration_phase4.py`; 1100.85s), `uv run ruff check .`
  (exit 0, all checks passed), `uv run mypy` (exit 0, no issues in 102
  source files), `uv build --wheel` (exit 0;
  `dist/harpia_framework-0.1.1-py3-none-any.whl` includes the five new
  SKILL.md data files under `share/harpia/libraries/skills/`).
- Application and test files frozen at this evidence. Reviewers and
  gates are read-only and do not rerun the suite. Launched participants:
  `reviewer`, `reviewer-2`, `qa-regression-reviewer`,
  `security-reviewer` (operator-approved additions), each submitting
  one independent participant batch via `harpia_review_findings`.

## Reviewer model resolution (MCP, at launch)

- `resolve_reviewer_models` on the exact resolved instance: harness
  OpenCode, semantics `distinct`, source `installation` in both slots,
  materialized drift false.
- Requested: `reviewer` = `mimo/mimo-V2.6-pro` (materialized matched);
  `reviewer-2` = `openai/gpt-5.6-luna` (materialized matched). Passed
  explicitly at launch. Attested model is recorded only if the harness
  returns session model metadata; otherwise requested-but-unattested.
  Optional gates receive no resolver model.
- Launch disposition: the resolver's `mimo/mimo-V2.6-pro` string was
  rejected by the harness as unavailable; the models lookup shows the
  harness-available id `mimo/mimo-v2.6-pro` (lowercase v), with which
  `reviewer` was relaunched as the same declared participant. Requested
  assignment remains the resolver value; launched id is the
  harness-available form; attestation stays unattested unless session
  metadata is returned. `reviewer-2` launched explicitly with
  `openai/gpt-5.6-luna`; both gates launched with no explicit model.

## Participant submissions (in progress)

- `security-reviewer`: completed PASS with zero findings. Its
  participant-mode submission was rejected by the engine
  (`field 'findings' must not be empty`); the gate disclosed the exact
  failure and no report was persisted or fabricated. Recorded here as a
  completed review with disclosed submission failure, not as a
  materialized participant report.
- `reviewer-2`: submitted, receipt outcome `created`, 1 Informational
  finding (report path and hash in the submission receipt; consolidated
  via `resume_findings` once all participants finish).
- `qa-regression-reviewer`: submitted, receipt outcome `created`,
  3 Low test-evidence-gap findings, no current product defect found;
  aggregate status `human_review_required`. Consolidated via
  `resume_findings` once all participants finish.
- `reviewer`: submitted, receipt outcome `created`, 1 Informational
  finding (permitted-files enumeration drift), PASS verdict otherwise;
  aggregate status `human_review_required`.

## Consolidation and System One advisory (2026-12-15)

- `resume_findings` present participants: `qa-regression-reviewer`,
  `reviewer`, `reviewer-2` (5 findings: 3 Low, 2 Informational;
  `security-reviewer` absent as disclosed above). The reviewer-2
  Informational overlaps the qa angular-ssr Low (broader MCP surface vs
  engine public boundary); both retained, overlap noted.
- Advisory `harpia_review_findings` (no participant_id, write-free):
  first attempt returned `finding_malformed` on all 5 positions due to
  input field shape; well-formed retry reached the analyzer and
  returned all 5 as `human_review_required` with diagnostic
  `review_context_unavailable`, model `jev-1.14.0`, no alerts.
  Recorded as an unavailable-advisory limitation, not a clearance; no
  severity was changed and nothing was corrected or promoted.
- Persisted participant System One dispositions in the reports: the qa
  angular-ssr finding is `consistent`; the other four are
  `human_review_required` (diagnostics `review_context_unavailable`,
  except reviewer's `finding_too_long` with no model/dimensions).
  Triage tags: none on all five.
- Perimeter adjudication (reviewer Informational): the three extra test
  files (`test_skill_binding_mcp.py`, `test_contextual_skill_planning.py`,
  `test_decide_stack.py`) are recorded as an architect-adjudicated
  perimeter extension — forced catalog-expectation updates and
  named-surface pins, no behavioral broadening.
- Operator disposition (2026-12-15): **promote with accepted residual
  findings**. Accepted residuals: the 3 qa Low test-evidence gaps
  (exact `stack_recipients` unpinned; `angular-ssr` public
  search/load not exercised in a permanent suite test; spring-boot
  Kotlin section unpinned) and the reviewer-2 Informational MCP-boundary
  coverage gap (partially overlapping the qa angular-ssr Low). The
  reviewer Informational (perimeter enumeration) is resolved by the
  adjudication record above. The security gate's missing persisted
  report (empty-submission rejection, disclosed) is noted, not counted
  as a finding. Suggested follow-up (not this task): pin the accepted
  evidence gaps in a later cycle when the suite runs anyway.
- Final `context-reviewer` handoff launched after this disposition;
  promotion follows its validated context diff (trail closure:
  temporary `stack_skill_schema_evolution` document removal).

## Final context handoff — validated by architect

- Context-reviewer edited only `.harpia/context/**`: durable facts
  transferred to `decisions.md`, `current_state.md`, `modules.md`, and
  numeric-only updates in `architecture.md`; temporary
  `stack_skill_schema_evolution.md` deleted and its single index row
  removed.
- Architect validation: diff inspected (102 insertions / 393 deletions
  across 6 context files, deletion-dominated; architecture hunks are
  numeric only — 80 packages, 23 entity selectors, 0/80 provenance,
  24-entity catalog); no `stack_skill_schema_evolution` reference and
  no stale 75-skill/20-entity counts remain under `.harpia/context/`;
  application/test files untouched by the handoff.
- Promotion follows with the operator disposition above.
