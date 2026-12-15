---
signature_version: 2
task_id: HARPIA-SKILL-PACKAGE-SCHEMA-004A
kind: standard
status: promoted
date: '2026-12-13'
module: skills
objective: Migrate the 75 single-file skills to versioned packages whose extended
  central registry manifest declares skill-side applies_to as the canonical technology-to-skill
  link
scope_summary: Registry schema v2 with technology-only applies_to selectors; catalog
  skill_references removal after parity; package containment and references loading;
  whole-package materialization; wheel packaging; frozen loader metadata projection
  for card 004B
keywords:
- applies-to
- catalog
- packages
- packaging
- parity
- registry-v2
- skill-schema
- skills
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Implemented skill package schema migration (004A): registry schema
  v2 with mandatory explicit technology-only applies_to on all 75 skills (19 entity
  selectors, 2 primary_database category+data_category modeling selectors, explicit
  [] elsewhere incl. rendering/renderer usage-mode skills), conditional all-or-nothing
  provenance model (audit: 0/75 production entries), catalog skill_references fully
  removed, approved-plan resolution through applies_to with declared anchors and fail-closed
  catalog cross-validation, contained package loading (SKILL.md plus optional references/)
  with internal list_all_metadata SkillSummary projection frozen for card 004B, whole-package
  materialization preserving existing targets per file, and wheel packaging with dynamic
  expected-set verification. Operator disposition: approved with accepted residual
  findings DEV-MED-001, DEV-LOW-001..007, DEV-INF-001, DEV-INF-002 (none corrected;
  DEV-INF-003 was a no-deviation record).'
verification_summary: "Implementer perimeter: 133 passed initially; correction round\
  \ (operator-authorized append: schema-v2 synthetic fixtures in tests/test_agent_skill_bindings.py\
  \ + ruff F841 removal) 14 focused passed. Architect gate first run: 2 failed/1523\
  \ passed (stale synthetic fixtures outside original whitelist) + ruff 1 error, mypy\
  \ clean \u2014 blocked before review. Architect gate rerun after correction: uv\
  \ run pytest -q -> 1525 passed exit 0; uv run ruff check . -> clean; uv run mypy\
  \ -> clean (100 files); uv build --wheel -> success. Independent review by reviewer,\
  \ reviewer-2 and gates system-design/qa-regression/filesystem/security: 18 raw findings\
  \ consolidated to 1 Medium, 7 Low, 3 Informational, all accepted as residuals by\
  \ operator; System One advisory recorded human_review_required overall with no alerts\
  \ and no severity effect. Final context-reviewer handoff applied to .harpia/context\
  \ only and validated by the architect before promotion."
source_path: .harpia/tasks/future/stack-skill-schema-evolution/004A-skill-package-schema-migration.md
---

# HARPIA-SKILL-PACKAGE-SCHEMA-004A — Skill package schema migration

Source card: `.harpia/tasks/future/stack-skill-schema-evolution/004A-skill-package-schema-migration.md`
(split from superseded card 004 by operator direction 2026-12-13; MCP
list/bind, the binding store, and planner/adopter contracts are card 004B).

## Objective and current facts

Migrate the 75 single-file skills to versioned packages whose manifest is
the extended central registry: skill-side `applies_to` becomes the canonical
technology-to-skill link, bodies stay single with optional `references/`.
Verified current state: registry schema v1 with 75 entries (46 definition,
15 identity, 14 contextual); catalog schema-v2 flat graph (20 entities,
7 relations) carrying transitional `skill_references` on 19 entities;
`skills/planning.py` resolves approved plans from those references only, in
axis order language, framework, frontend technology, primary database,
auxiliary store; rendering mode selects no skill (card 003); the
enforce code for dependencies/conflicts already exists in composition,
contextual, and materialization while production registry relations are all
empty; `pyproject.toml` declares each SKILL.md individually and
`tests/test_skill_packaging.py` pins schema_version 1.

## Operator decisions recorded for this cycle (2026-12-13)

1. Split: this card owns only the skill schema/package domain. Card 004B
   owns MCP list/bind, the binding store, the bound composition group, and
   planner/adopter contracts.
2. Parity/scope boundary: the stack system is responsible for technologies
   only, not mode of use. Rendering-mode skills (`server-rendered`,
   `client-rendered`, `hybrid`) and renderer template skills (`jsp`,
   `razor`, `django-templates`, `twig`, `blade`) are NOT selected by
   approved-stack planning; they are usage-mode skills captured later by
   planner/adopter through card 004B. They stay in the registry with
   explicit empty `applies_to` and bodies preserved. Sole delta vs. card
   003 sets: when a primary database is selected, `relational-data-modeling`
   / `document-data-modeling` enter approved-plan selection through the
   decided `data_category` tag mechanism (replacement for the removed
   data-model axis), recorded as an intentional delta in the parity tests.
3. Selector micro-syntax (accepted architect recommendation): one strict
   selector model, exactly one of `entity` / `category`; `data_category`
   optional with `category` (no tag matches any entity of the category) and
   only allowed with `category: primary_database`; no rendering-mode or
   other plan-context selector exists in the stack schema. Structural
   validation at registry load; cross-validation against the catalog at
   approved-plan resolution, fail-closed.
4. Empty applicability: `applies_to` is explicit and mandatory in registry
   v2; `[]` means not stack-derived, distinct from agent bindability.
5. Provenance: audit repository evidence (bodies, skills README, git
   history); record source+license+adaptation_note only where external
   derivation is documented; otherwise the field stays absent. Report the
   audit inventory in the implementation report; do not invent provenance.
6. Known limitation explicitly deferred to card 005 (not this cycle): the
   approved plan holds a single `primary_database`, so two simultaneous
   relational primaries (e.g. PostgreSQL plus a second relational store for
   cache/reporting) are not representable yet. Redis as the only datastore
   works via `auxiliary_store`. Generic/plural storage axes belong to the
   card-005 solver work.

## Included

- `libraries/skills/registry.yml` schema v2 (exact integer 2): every skill
  gains explicit `applies_to` — concrete `entity` entries for the 19 current
  catalog technology skills, `category: primary_database` +
  `data_category` selectors for the two data-modeling skills, explicit `[]`
  for everything else (identity, contextual, role-bound generics,
  rendering/renderer usage-mode skills). `SKILL.md` frontmatter remains
  name/description only; bodies unchanged.
- Conditional provenance model (all-or-nothing fields) per decision 5.
- Removal of transitional catalog `skill_references` from
  `catalog/stacks/technologies.yml` and `src/harpia/catalog/models.py`
  after parity; no consumer in `src/`, `catalog/`, or `tests/` remains.
- Approved-plan resolution through `applies_to` in `skills/planning.py`:
  graph validation unchanged; generic selector matching (entity, or
  category+optional tag) over selected entities; fail-closed on unknown
  entity/category/tag; order anchors language, framework,
  frontend_technology, primary-database category (data-modeling),
  primary-database entity, auxiliary store; `frontend_rendering_mode`
  still selects no skill.
- Loader package support: package root derived from the registered source;
  optional contained `references/` files enumerated deterministically,
  regular files only, symlink escapes rejected; single-file skills valid
  with absent references. Internal all-metadata projection (id, name,
  description, classification, activations, compatible_roles,
  applicability summary, dependencies, conflicts; no bodies) for card 004B.
- Whole-package materialization through the bounded writer (OpenCode,
  Codex, Claude Code), preserving existing targets per file.
- Synthetic-package tests proving declared dependencies/conflicts
  enforcement, plus a production-data audit showing no spurious conflict.
- Packaging: `pyproject.toml` data-files so the wheel contains every
  package file; packaging test asserts schema v2 and the complete expected
  file set dynamically.

## Non-goals / excluded

- Any MCP operation, engine request/use case for listing/binding, binding
  store, bound composition group (card 004B).
- Planner/adopter contract changes; binding consumption by init,
  implement_stack, dev setup, worktree preparation (card 004B).
- Selection of rendering-mode/renderer/usage-mode skills by stack planning,
  and any rendering compatibility validation beyond card 003's presence rule.
- Skill content rewrites (metadata migration only) and new skills (card 006).
- Catalog axes/schema changes beyond removing `skill_references`; plural
  storage selections (card 005).
- Dynamic/external skill loading; the allowlist stays closed.

## Permitted files (implementer whitelist)

- `libraries/skills/registry.yml`; `libraries/skills/*/SKILL.md` metadata
  conversion only (no body edits); any new per-package reference files
- `catalog/stacks/technologies.yml`
- `src/harpia/catalog/models.py`
- `src/harpia/skills/models.py`, `loader.py`, `composition.py`,
  `planning.py`, `materialization.py`, `contextual.py`
- `pyproject.toml` (data-files section only)
- Tests: `tests/test_skill_loader.py`, `tests/test_skill_content_contract.py`,
  `tests/test_skill_packaging.py`, `tests/test_skill_materialization.py`,
  `tests/test_approved_stack_planning.py`,
  `tests/test_hierarchical_skill_planning.py`,
  `tests/test_contextual_skill_planning.py`, `tests/test_catalog_loader.py`,
  `tests/test_catalog_resources.py`
- Prohibited: `.harpia/**` (lifecycle record belongs to the architect;
  context belongs to the final context-reviewer), `libraries/agents/**`,
  `src/harpia/engine/**`, `src/harpia/adapters/**`, `catalog/stacks/questions.yml`,
  application code outside the skills/catalog surface above. Stop and report
  if the work appears to need a prohibited file.

## Acceptance criteria

- [ ] All 75 ids preserved with classifications/activations unchanged;
      repository and installed/wheel roots load the same schema-v2 registry
      and every package file.
- [ ] Parity tested: pure language; language+framework; frontend-only;
      each rendering mode selects no skill by itself; relational, document,
      and no-primary-database plans (data-modeling enters only with the
      matching primary); auxiliary-only storage (Redis) loads the redis
      skill and no data-modeling skill; runtime nodejs selects no skill.
- [ ] `skill_references` absent from model, resource, and every
      `src/`/`catalog/`/`tests/` consumer.
- [ ] Selector validation fail-closed: unknown entity/category/tag,
      `data_category` outside `primary_database`, duplicate ids/sources.
- [ ] Package containment: files escaping the package root (including via
      symlinks) are rejected; single-file packages load unchanged.
- [ ] Materialization copies whole packages and preserves existing targets
      per file, never overwriting.
- [ ] Dependencies/conflicts enforced on synthetic packages; production
      registry gains no spurious relation.
- [ ] No MCP tool, engine request/use case, planner/adopter contract, or
      project file changes landed.

## Verification ownership

- Implementer perimeter (exact, TDD: failing tests first where behavior is
  new): `uv run pytest tests/test_skill_loader.py tests/test_skill_content_contract.py tests/test_skill_packaging.py tests/test_skill_materialization.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py tests/test_contextual_skill_planning.py tests/test_catalog_loader.py tests/test_catalog_resources.py -q`
  The implementer does NOT run the complete suite and does not commit.
- Architect hard gate (exactly once after perimeter evidence, before
  reviewers): `uv run pytest`; `uv run ruff check .`; `uv run mypy`;
  `uv build --wheel`. Exact command, exit code, warnings, and limitations
  are recorded in this task by the architect.
- Implementer: `python-implementer`. Reviewers: `reviewer` + `reviewer-2`;
  optional gates per the gate-selection record below. Final handoff:
  `context-reviewer` (context only) before any promotion, after the
  operator disposition. Application/test files freeze after the passing
  architect gate; any later change requires a new full-suite run.

## Risks

- Parity is the silent-failure surface: order and sets are pinned by the
  parity tests above, including the recorded data-modeling delta vs. 003.
- Registry v2/field removal is an intentional clean break on the trail
  branch (no compatibility shim), consistent with card 003 policy.
- Wheel `references/` globs for directories that are empty today must not
  break the build; the dynamic expected-set packaging test is the guard.

## Lifecycle events

```yaml
- type: gate-selection
  status: selected
  answers:
    http-api-reviewer: "no"
    mcp-protocol-reviewer: "no"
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
  suggested_gates: [system-design-reviewer, qa-regression-reviewer, filesystem-reviewer, security-reviewer]
  unclear_gates: []
  operator_confirmation_required: false
  launch: all definite yes gates launch without further confirmation
- type: delegation
  implementer: python-implementer
  scope: this task whitelist only; perimeter tests only; no commit
- type: architect-gate
  status: failed-blocked-before-review
  suite:
    command: "uv run pytest -q"
    exit_code: 1
    result: "2 failed, 1523 passed in 797.80s"
    failures:
      - tests/test_agent_skill_bindings.py::test_unknown_agent_skill_reference_fails_closed
      - tests/test_agent_skill_bindings.py::test_contextual_or_non_role_skill_cannot_be_an_agent_binding
    cause: "synthetic registries in that non-whitelisted test file still declare schema_version 1 without applies_to; the v2 model now rejects them (expected clean-break behavior, fixture migration owed)"
  ruff:
    command: "uv run ruff check ."
    exit_code: 1
    result: "1 error F841 unused local by_id in tests/test_skill_content_contract.py:54 (whitelisted file)"
  mypy:
    command: "uv run mypy"
    exit_code: 0
    result: "Success: no issues found in 100 source files"
  wheel_build: "deferred until after correction; packaging test inside the suite passed"
  progression: "blocked before reviewer/gate launch per canonical cycle; correction requires explicit operator authorization (one file is outside the signed whitelist)"
- type: correction-authorization
  operator_direction: "2026-12-13: create an append in this task, have the developer correct the architect-gate failures, then continue with testing and review"
  authorized_correction_scope:
    - "tests/test_skill_content_contract.py: remove the unused by_id assignment (F841) — already whitelisted"
    - "tests/test_agent_skill_bindings.py: migrate synthetic skill registries to schema v2 — _skill_entry gains applies_to: [] and the synthetic skills registry dict uses schema_version 2; the synthetic AGENTS registry stays schema_version 1 (its schema did not change) — WHITELIST EXPANSION authorized by this append"
  excluded_from_correction: "no production code changes expected or authorized; libraries/skills/README.md stale schema mention remains a known Low wording residual, not part of this correction"
  after_correction: "implementer runs only the focused correction perimeter; architect then reruns the complete suite once plus ruff/mypy/wheel build as a new gate (previous gate evidence invalidated by the test changes); if green, files freeze and reviewer/reviewer-2 plus the selected gates launch"
- type: architect-gate-rerun
  status: passed-files-frozen
  suite:
    command: "uv run pytest -q"
    exit_code: 0
    result: "1525 passed in 874.22s"
  ruff:
    command: "uv run ruff check ."
    exit_code: 0
    result: "All checks passed!"
  mypy:
    command: "uv run mypy"
    exit_code: 0
    result: "Success: no issues found in 100 source files"
  wheel_build:
    command: "uv build --wheel"
    exit_code: 0
    result: "Successfully built dist/harpia_framework-0.1.1-py3-none-any.whl"
  correction_perimeter: "uv run pytest tests/test_agent_skill_bindings.py tests/test_skill_content_contract.py -q -> 14 passed (implementer)"
  freeze: "application and test files frozen after this passing gate; any later change invalidates this evidence and requires a new architect full-suite run before promotion"
- type: reviewer-model-resolution
  source_function: "resolve_reviewer_models (live, exact instance, harness OpenCode)"
  semantics: distinct
  materialized_drift: false
  slots:
    - agent_id: reviewer
      requested_model: mimo/mimo-V2.6-pro
      source: installation
      materialized_status: matched
    - agent_id: reviewer-2
      requested_model: openai/gpt-5.6-luna
      source: installation
      materialized_status: matched
  attested_model: "recorded only where the harness returns session model metadata; otherwise requested but unattested — no family claim is made from launch parameters alone"
  launch: "reviewer pair plus selected gates system-design-reviewer, qa-regression-reviewer, filesystem-reviewer, security-reviewer; independent initial submissions, no peer-report reads before submitting"
- type: reviewer-launch-note
  participant_id: reviewer
  requested_model_config_value: mimo/mimo-V2.6-pro
  launch_outcome: "first launch attempt rejected by harness: model not available under that exact ID; catalog lookup shows the same model as mimo/mimo-v2.6-pro (lowercase v)"
  relaunched_with: mimo/mimo-v2.6-pro
  attested_model: "requested but unattested unless the harness returns session model metadata"
- type: review-consolidation
  participants_present: [reviewer, reviewer-2, system-design-reviewer, qa-regression-reviewer, filesystem-reviewer, security-reviewer]
  raw_findings: 18
  consolidated_groups: 11
  by_level_consolidated: {Medium: 1, Low: 7, Informational: 3}
  advisory_system_one:
    mode: advisory
    overall_status: human_review_required
    per_finding: "DEV-MED-001 no_suspicion_detected; DEV-LOW-001..007 and DEV-INF-001..003 human_review_required (diagnostic review_context_unavailable); no alerts"
    effect: "advisory only; severity, correction, and promotion decisions unaffected"
  attested_models: "reviewer requested mimo/mimo-v2.6-pro (catalog ID for resolved mimo/mimo-V2.6-pro), reviewer-2 requested openai/gpt-5.6-luna; harness returned no session model metadata in receipts, recorded as requested but unattested"
  disposition: "awaiting operator: approve, approve with accepted residual findings, or request corrective cycle (no automatic correction or promotion)"
- type: operator-disposition
  decision: "approved with accepted residual findings; promote"
  accepted_residuals: [DEV-MED-001, DEV-LOW-001, DEV-LOW-002, DEV-LOW-003, DEV-LOW-004, DEV-LOW-005, DEV-LOW-006, DEV-LOW-007, DEV-INF-001, DEV-INF-002]
  rationale_recorded: "operator judged no corrective cycle justified: symlink package-root substitution requires write access to the trusted library (no privilege gain), recursion needs ~1100+ crafted levels, wheel nested-references gap is latent with zero production references and guarded by the packaging test, forged-Skill/hardlink items have no delivery path, test gaps pin no wrong behavior; DEV-INF-003 was a no-deviation record"
  next: "final context-reviewer handoff, architect validation of the context diff, then promote_task"
```
