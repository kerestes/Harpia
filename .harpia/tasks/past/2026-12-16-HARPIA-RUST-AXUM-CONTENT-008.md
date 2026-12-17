---
signature_version: 2
task_id: HARPIA-RUST-AXUM-CONTENT-008
kind: standard
status: promoted
date: '2026-12-16'
module: stack-catalog-expansion
objective: Wire the validated Rust and Axum skill bodies into the catalog, registry,
  packaging and tests so the MCP stack functions expose them.
scope_summary: Catalog entities rust and axum plus one implemented_under relation,
  two definition registry entries, pyproject data-files, README counts to 86 skills,
  and focused test updates; no engine, schema or MCP contract change. Skill bodies
  were authored directly by the architect, baseline-committed (425707c), and validated
  by the operator; counts corrected from the card projection (85) to 86 by the recorded
  007 vue-ssr deviation.
keywords:
- axum
- catalog
- mcp
- packaging
- registry
- rust
- skills
- tokio
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Wired the operator-validated Rust and Axum skill bodies (baseline
  commit 425707c) into the schema-v2 catalog (29 entities / 12 relations: rust language
  without aliases or runtime entity, axum framework via axum -> rust implemented_under),
  the 86-skill registry (55 definition, 15 identity, 16 contextual; 28 entity selectors;
  rust/axum definition skills for backend-developer, no provenance), wheel packaging
  data-files, README counts, libraries index, and focused tests. No axum-ssr skill:
  templating is conditional guidance inside axum and no templating stack is elected.
  No engine, schema, relation-type, or MCP contract change; questions.yml unchanged.
  This closes the stack-catalog-expansion sequence (006 Kotlin/Angular, 007 Go/FastAPI/Vue,
  008 Rust/Axum). The two Medium reviewer-2 findings against the frozen axum body
  (nonexistent params feature; graceful-shutdown wording) were corrected directly
  by the architect under explicit operator instruction, verified resolved by reviewer-2,
  and the full suite was rerun green before the final context-reviewer handoff (4
  context files, no new conditional document).'
verification_summary: 'Implementer perimeter (backend-developer): RED 18 failed/139
  passed, then GREEN 157 passed in 132.38s on the 10 focused files; ruff on changed
  tests exit 0. Architect gate run 1: uv run pytest -q exit 0, 1656 passed, 2 pre-existing
  FastMCP warnings, 1576.99s; ruff check . exit 0; mypy exit 0 (124 files); uv build
  --wheel exit 0 with rust/SKILL.md and axum/SKILL.md in the wheel. Post-correction
  architect gate rerun: uv run pytest -q exit 0, 1656 passed, 2 pre-existing FastMCP
  warnings, 1494.26s; ruff/mypy/wheel exit 0 again. Reviews: reviewer clean (0 findings,
  no submission because participant validation rejects empty batches); qa-regression-reviewer
  clean (0 findings, same no-submission limitation; manually added by operator over
  select_gates all-no); reviewer-2 submitted 2 Mediums (R2-RUST-AXUM-001/002), both
  accepted as correct, corrected in libraries/skills/axum/SKILL.md only, and verified
  resolved by reviewer-2 follow-up. System One advisory (participant and architect
  calls) returned human_review_required (review_context_unavailable / finding_malformed),
  recorded as limitation, never severity-changing. Reviewer models distinct at live
  resolution (mimo/mimo-V2.6-pro requested, launched as catalog-exact mimo/mimo-v2.6-pro
  after case mismatch; openai/gpt-5.6-luna), attested unattested. Operator overrides
  recorded: architect-authored skill bodies validated by the operator before wiring;
  baseline commit 425707c before signing; counts corrected 85 -> 86 per the recorded
  007 vue-ssr deviation; select_gates result presented before delegation and qa-regression-reviewer
  manually added (concurrency-reviewer not forced); direct same-task correction of
  the two axum passages instead of a formal corrective cycle, with full suite rerun.
  Final context-reviewer handoff validated by the architect (diff confined to .harpia/context/**,
  diff-check clean).'
source_path: .harpia/tasks/future/stack-catalog-expansion/008-rust-axum-content.md
---

# HARPIA-RUST-AXUM-CONTENT-008 — wiring of Rust and Axum

## Objective

Wire the skill bodies already created and committed (`rust`, `axum`)
into the schema-v2 catalog, skill registry, packaging, README counts,
and focused tests so the existing MCP stack functions expose them.
This completes planned card 008 of the `stack-catalog-expansion`
sequence (closing the expansion) on the current foundation: flat
schema-v2 graph, skill-side `applies_to`, explicit ordered
`technology_ids` plans, unified `storage`. No engine, schema,
relation-type, or MCP contract change is included.

## Baseline and prior direct steps (operator-authorized)

- Baseline commit `425707c` on `dev/kotlin-angular-stack-content`:
  the two new skill bodies validated by the operator ("ta otimo").
- The `rust` and `axum` bodies were created directly by the architect
  under explicit operator instruction (same recorded pattern as cards
  006/007), informed by official Rust/Axum/Tokio documentation and
  changelogs and public skill repositories as topic sources only; all
  bodies are original Harpia content. No `axum-ssr` skill (operator
  decision, 2026-12-16): templating appears only as a conditional
  subsection inside `axum`; no templating stack is elected canonical.
- Recorded deviation from the original card 008 counts: card 007 added
  contextual `vue-ssr` by operator instruction, so the post-007
  baseline is 84 skills (53 definition, 15 identity, 16 contextual),
  not the projected 83. Targets therefore become 86 skills
  (55 definition), 29 entities / 12 relations, not 85.
- Recorded process overrides for this cycle (operator, 2026-12-16):
  (1) baseline commit of validated bodies before signing (Q1, agreed);
  (2) only `select_gates` decides optional gates — no forced
  `concurrency-reviewer` — and its result is presented to the operator
  before implementer delegation even when answers are definite.

## Included

- Catalog (`catalog/stacks/technologies.yml`): `rust` language (no
  aliases, after `go`), `axum` framework after `fastapi`; one relation
  `axum -> rust` (`implemented_under`). Counts 27 -> 29 entities,
  11 -> 12 relations. No runtime entity. `questions.yml` unchanged.
- Registry (`libraries/skills/registry.yml`): `rust` and `axum`
  (definition, approved-plan, backend-developer, entity selector).
  No provenance. Totals: 86 skills (55 definition, 15 identity,
  16 contextual), 28 concrete entity selectors.
- Packaging: data-file entries in `pyproject.toml` for both packages
  (2 lines per skill, mirroring `go`); `libraries/skills/README.md`
  index/total 86; root READMEs (en/pt-BR/fr) skill count 86.
- Focused test updates per the plan map below, after auditing every
  pinned count/list under `tests/` (card 006 lesson).

## Non-goals

- No `axum-ssr` or templating entity/skill election; no other Rust web
  frameworks (`actix-web`, `rocket`, `warp`), no Tokio or other runtime
  as a catalog entity (Tokio is conditional guidance inside the
  skills); no embedded/`no_std`, WebAssembly, or crates.io publishing
  guidance; no C/C++; no engine, schema, relation-type, or MCP
  contract change. The validated skill bodies are frozen: the
  implementer wires around them and does not rewrite their content.

## Permitted files

- `catalog/stacks/technologies.yml`
- `libraries/skills/registry.yml`, `libraries/skills/README.md`
- `pyproject.toml`, `README.md`, `README.pt-BR.md`, `README.fr.md`
- Focused tests: `tests/test_catalog_loader.py`,
  `tests/test_catalog_resources.py`, `tests/test_mcp_list_stack_catalog.py`,
  `tests/test_check_stack_compatibility.py`,
  `tests/test_approved_stack_planning.py`, `tests/test_decide_stack.py`,
  `tests/test_skill_content_contract.py`, `tests/test_skill_loader.py`,
  `tests/test_skill_binding_mcp.py`, `tests/test_skill_packaging.py`
  (audit all pinned count/list expectations before editing).
- `.harpia/context/**` only through the final context-reviewer handoff.

## Acceptance criteria

- [ ] `list_stack_catalog` shows `rust` under language and `axum` under
  framework; `check_stack_compatibility` resolves `rust` and `axum`.
- [ ] Approved plans resolve exactly: pure Rust -> {rust} (framework
  absence); (rust, axum) -> {rust, axum}; every pre-008 plan shape
  unchanged; `axum` without `rust` rejected with alternative `rust`;
  mismatched pairs (e.g. rust+django) rejected.
- [ ] New skill packages pass registry/package/content-contract
  validation and load from the wheel; recipients: rust/axum ->
  backend-developer.
- [ ] Counts agree on 86 skills / 29 entities / 12 relations in
  registry, packaging tests, and READMEs; no stale pins under `tests/`.
- [ ] Trail closure at promotion: final context-reviewer handoff records
  the expansion decisions (Go stdlib-first, Axum canonical, C/C++ out
  of scope) in permanent context.

## Verification

- Implementer perimeter (focused, TDD loop; implementer does not run
  the complete suite): `uv run pytest <focused files>`.
- Architect gate (once, after perimeter evidence): `uv run pytest`;
  `uv run ruff check .`; `uv run mypy`; `uv build --wheel` (inspect the
  wheel for the two new SKILL.md paths).

## Roles

- Implementer: `backend-developer` (single author; shared files).
- Reviewers: `reviewer` + `reviewer-2` (models via
  `resolve_reviewer_models` at launch). Optional gates: only those
  returned by `select_gates` and presented/authorized per the process
  override above. Final handoff: `context-reviewer`.

## Risks

- Stale count/list pins outside the obvious test files (006 lesson).
- `decide_stack` candidate ordering shifting with the new framework.
- Factual drift in skill content — mitigated by the dated
  anti-training-lag sections and independent review of the bodies.

## Gate selection (recorded before delegation)

- `select_gates` (13 registered optional gates, exact resolved
  instance `fam_ea8842589dfb460ab8c4eb1bddba6c3f` /
  `inst_fcdde3ecbb114856b2296cc61e4cd3e6`): status `selected`,
  definite answers — every gate `no`; suggested set empty;
  `operator_confirmation_required: false`. No gate was forced,
  including `concurrency-reviewer` (operator decision, Q2).
- Process override (operator, 2026-12-16): this result is presented
  to the operator before implementer delegation even though the
  answers are definite. Delegation proceeds only after the operator
  confirms launching with the empty suggested set or names manual
  additions (card suggestion: `qa-regression-reviewer`,
  `security-reviewer`).
- Operator decision (2026-12-16): manually add `qa-regression-reviewer`
  over the empty suggested set; launch authorized. Selected optional
  gates for this cycle: [`qa-regression-reviewer`].

## Architect verification evidence (hard gate, before review)

- Implementer perimeter (inspected by architect; RED 18 failed/139
  passed, then GREEN): `uv run pytest <10 focused files> -q` ->
  157 passed in 132.38s; `ruff check` on changed test files exit 0.
  Diff inspected: 17 permitted files only, no `src/**`, frozen skill
  bodies byte-identical to baseline commit `425707c`.
- Architect full suite (run exactly once): `uv run pytest -q` ->
  exit 0, **1656 passed**, 2 pre-existing FastMCP deprecation
  warnings (`test_stack_integration_phase4.py`), 1576.99s.
- `uv run ruff check .` -> exit 0. `uv run mypy` -> exit 0
  (124 source files). `uv build --wheel` -> exit 0; wheel contains
  `libraries/skills/rust/SKILL.md` and `libraries/skills/axum/SKILL.md`.
- Application and test files are frozen from this point. Any later
  authorized change requires a new architect full-suite run.

## Reviewer model resolution (live, at launch)

- `resolve_reviewer_models` for the exact instance: semantics
  `distinct`, no materialized drift. Requested: `reviewer` ->
  `mimo/mimo-V2.6-pro` (source `installation`, materialized
  `matched`); `reviewer-2` -> `openai/gpt-5.6-luna` (source
  `installation`, materialized `matched`). Attested model: recorded
  only if the harness returns session metadata; otherwise requested
  but unattested. Optional gate `qa-regression-reviewer` receives no
  resolver model.
- Launch incident (recorded): the resolved `mimo/mimo-V2.6-pro` string
  is not available in this harness catalog (case mismatch, same
  incident as card 007); `reviewer` was relaunched with the exact
  catalog id `mimo/mimo-v2.6-pro`. Attested model remains unattested
  (harness returned no session metadata).

## QA regression gate outcome

- `qa-regression-reviewer` completed with **0 confirmed findings**
  (plan matrix, catalog/MCP surface, decide_stack segmentation,
  content-contract/loader/packaging pins, frozen bodies, stale-pin
  sweep all verified against files; supplemental isolated probe in
  `/tmp/opencode/HARPIA-RUST-AXUM-CONTENT-008/` repeated the matrix
  deterministically). It submitted no batch: participant validation
  rejects empty batches. Recorded limitation: no persisted QA report
  exists for this cycle; absence in `resume_findings` is expected and
  is not inferred as a missing participant.

## Review outcomes and deviation report

- `reviewer`: completed, **0 findings**; no submission (empty batch
  rejected by participant validation, same recorded limitation).
  Independently verified criteria trace, frozen bodies, counts, and
  perimeter; did not fact-check frozen body technical content.
- `qa-regression-reviewer`: completed, **0 findings**; see gate
  outcome above.
- `reviewer-2`: submitted 2 findings (receipt `created`), both
  **Medium**, both factual errors in the frozen `axum` body, verified
  by the architect against the text and Axum 0.8.9 facts:
  - `R2-RUST-AXUM-001` (Medium) — `libraries/skills/axum/SKILL.md:12-14`:
    the feature checklist names a nonexistent `params` Cargo feature
    (0.8.9 exposes `query`/`form`, not `params`). Impact: invalid
    Cargo configuration advice. Solution: replace `params` with the
    verified feature list for the documented minor.
  - `R2-RUST-AXUM-002` (Medium) — `libraries/skills/axum/SKILL.md:150-152`:
    lifecycle text implies `axum::serve(listener, app)` provides
    graceful shutdown automatically; 0.8 requires explicit
    `.with_graceful_shutdown(signal_future)`. Impact: deployments
    believing shutdown drains in-flight work when it does not.
    Solution: distinguish the two calls, state the application
    supplies the signal future, require bounded drain tests.
- System One (advisory only, never severity-changing): participant
  submission metadata for both findings is `human_review_required`
  with diagnostic `review_context_unavailable`, no triage tags. The
  architect's post-consolidation advisory call returned
  `human_review_required` / `finding_malformed` for both findings
  (recorded limitation, same pattern as card 007); originals
  preserved, no automatic correction or promotion.
- Disposition: **pending operator decision** (approve / approve with
  accepted residuals / corrective cycle). No correction or promotion
  has been performed.
- Operator disposition (2026-12-16): direct same-task correction
  authorized — the architect fixes `libraries/skills/axum/SKILL.md`
  personally (override of the formal corrective cycle, card-007
  precedent), then reruns the complete suite and promotes. Both
  findings are accepted as correct and in scope of this correction;
  no other files change.
- Correction applied by the architect to
  `libraries/skills/axum/SKILL.md` only: feature checklist now names
  `json`, `query`, `form`, `multipart`, `ws`, `macros`, `tokio`
  (no `params`); serving bullet now states graceful shutdown is
  opt-in via `.with_graceful_shutdown(signal_future)` supplied by
  the application. Post-correction architect gate rerun:
  `uv run pytest -q` -> exit 0, **1656 passed**, 2 pre-existing
  FastMCP warnings, 1494.26s; `ruff check .` exit 0; `mypy` exit 0
  (124 files); `uv build --wheel` exit 0. Targeted re-verification
  of the corrected passages requested from `reviewer-2`.
- `reviewer-2` follow-up verification: **both findings resolved**
  (feature list and opt-in graceful-shutdown wording checked against
  the current file; no residual factual concern).

## Final context-reviewer handoff (validated by architect)

- Refresh-mode handoff confined to `.harpia/context/**` (4 files:
  `current_state.md`, `architecture.md`, `modules.md`, `decisions.md`;
  `git diff --check` clean). Counts updated to the verified final
  state (86 skills / 55 definition / 28 selectors; 29 entities /
  12 relations; `rust`/`axum` present, no `axum-ssr`); dated
  historical snapshots in `decisions.md` deliberately preserved.
  Card-008 decision recorded permanently (Axum canonical, C/C++ out
  of expansion scope, expansion sequence 006→007→008 closed). No new
  conditional document created (routing rationale reported by the
  handoff and accepted). One pre-existing inconsistency flagged by
  the handoff and left untouched as out of scope: `current_state.md`
  MCP paragraph says "five supported categories" vs the four-category
  facade elsewhere.

