# Stack and skill schema evolution (temporary)

- Status: Temporary context document; owner: operator/architect.
- Lifetime: This document lives only while the stack and skill schema
  evolution sequence recorded here is in progress. When the sequence
  closes, transfer durable decisions to `decisions.md`, durable facts to
  `architecture.md`, `current_state.md`, and `modules.md`, then delete
  this file together with its catalog entry in `index.md`. It is not a
  permanent source of current-state facts, and it does not by itself
  authorize implementation: each card in the sequence still requires its
  own explicit operator launch through the canonical cycle.
- Scope of the evolution: replace the nested-tree stack catalog with a
  flat, stack-only technology graph in YAML — shallow entities plus typed
  relations, loaded into a bidirectional adjacency graph — move the
  canonical technology-to-skill link to skill-side `applies_to`
  declarations, and give planner/adopter a validated way to discover and
  bind optional project skills. Canonical ids and the frozen E0 public
  behavior are preserved except where an intentional delta is recorded.
- The target sketches and historical card-003 status below predate card 005:
  the current foundation instead uses unified `storage`, explicit ordered
  technology IDs and component-agent selection, and no rendering-mode plan
  field. See the core documents for current behavior and limitations. This
  temporary record remains open for the wider sequence, including card 006.
- Precondition (operator-reported at the opening of the design
  discussion): the operator's MCP functions refactor is finished,
  committed, and integrated into `main`. This document does not
  independently re-verify branch/commit state.
- Governance record for this file's creation: direct operator instruction
  to create a temporary context document mirroring
  `architectural_migration.md`, outside the canonical cycle. Skipped
  stages: task signing and `.harpia/tasks/current.md`, gate selection,
  delegation, implementation, independent review, the architect-owned
  full-suite run, and the final context-reviewer handoff. Structural
  verification only (read-back and catalog cross-check).
- Design status: the original card-001 design record has progressed through
  the card-004B implementation and the CORR-001/CORR-002 corrections;
  CORR-002 is operator-approved for promotion with five accepted residuals
  (see `decisions.md`). Directions below marked as decided were explicitly
  validated by the operator in the design sequence; items under "Decisions
  still to close" remain open and are not decided facts.

## Governing principles decided

1. The graph is conceptually boxes and wires: entities connected by
   typed relations, navigable in both directions. The YAML source is
   only the inventory used to build it: shallow entities plus relations,
   each relation written once in a canonical direction. The loader
   builds reciprocal adjacency in memory (each entity knows its
   neighbors on both sides), so the stored form never duplicates a
   relation and the two sides can never diverge.
2. The graph is restricted to the stack: entities that compose a stack
   and relations between them. Skills, rendering modes, and project
   facts (application shape, processing profile) are not graph
   entities.
3. The source format is YAML for now. Entities plus relations are
   already shaped like two tables, so a future database would only
   replace the loader's source behind the same graph — but a database
   is a non-goal until a concrete trigger exists (concurrent editing,
   scale beyond dozens of entities, or runtime-generated catalog data).
4. There is no backward-compatibility requirement in this initial phase
   (operator decision): schema breaks and intentional public-contract
   deltas are acceptable when recorded explicitly. Canonical ids are
   preserved unless a recorded delta says otherwise.
5. Skills are instructions, not permissions: binding a skill never
   broadens an agent's effective permission plan. Caller identity for
   MCP operations remains declared, never authentication; the engine
   protects writes by exact-instance resolution and input validation.
6. Optional stack axes are expressed by absence in the final plan, not
   by sentinel entities. The discovery-time distinction between
   "decided none" and "not yet asked" is workflow state, not catalog
   data.

## Catalog graph target

Entities share one shallow schema — `id`, `category`, `label`,
`aliases`, transitional `skill_references` (card 003; removed in card
004), plus `data_category` only on `primary_database` — with globally
unique ids across categories, so a relation endpoint id is never
ambiguous. (`supported_roles` from the early target sketch was cut in
card 003.)

Categories (stack entities only):

- `language` — backend languages.
- `framework` — backend frameworks; a real framework is implemented
  under one or more languages (one shared `spring-boot` entity serves
  Java and Kotlin).
- `runtime` — only selectable runtimes: Node.js today, Bun later. One
  language may gain several runtime relations when alternatives exist.
- `frontend_technology` — first-class stack choices (vanilla-web,
  react, nextjs today; angular in card 006).
- `primary_database` — concrete databases carrying a `data_category`
  tag (`relational` / `document` today; the tag is data, not an entity,
  and modeling skills select by tag).
- `auxiliary_store` — auxiliary stores (`redis` today; no
  `supported_roles` field).

Relations in the initial target (closed set, endpoints validated by
category pair; duplicates, self-relations, and unknown ids fail at load):

- `implemented_under`: framework → language (a framework has at least
  one language; a language may have none — absence means pure).
- `runs_on`: language → runtime (zero for languages without a selectable
  runtime entity).

Frontend technologies, primary databases, and auxiliary stores carry no
relations in the initial target; they are stack choices selected by
axis, not by traversal.

Decided removals from the current nested tree:

- No `no-framework` entity: framework is an optional axis, and absence
  in the final plan means pure language. The corresponding public-list
  and `check` deltas are recorded under the public-contract decision.
- No data-model entities and no `no-primary-database` entity: the
  concrete database carries `data_category`; absence of a primary
  database in the plan means no primary database. Card 003 went further
  than this early sketch: the `primary_database_model` question, plan
  field, and MCP input are removed outright (not derived).
- No substrate runtime entities (`jvm`, `cpython`, `dotnet`,
  `php-runtime`): **superseded by card-003 decision D1 (expanded)** —
  substrate runtime names are neither entities nor aliases on the
  language entities. `jvm`, `java virtual machine`, `dotnet`, `cpython`,
  `php-runtime`, and `php interpreter` are all unsupported in
  `language`; `check(language, "jvm")` is unsupported here and in card
  006 (not ambiguous). Only selectable runtime entities exist — `nodejs`
  today, resolved to `javascript` via `runs_on`. This supersedes the
  earlier substrate-alias expectation recorded here.
- Rendering modes are plan context (an enum in the approved plan), not
  graph entities, and there is no framework-to-rendering relation: the
  same language+framework pair serves API-only, server-rendered, and
  client-rendered plans, and renderer skills enter by the plan
  combination, not by a catalog wire.

Ordering: entity order in the file defines per-category list order and
relation order defines per-language option order — the current catalog
ordering semantics, with no ordinal field.

## Skills layer target

Skills live outside the stack graph, in their own layer:

- The canonical technology-to-skill link is skill-side: each applicable
  skill declares `applies_to`. The catalog carries no skill references.
  The registry remains the manifest home (operator accepted): metadata
  stays centralized, `SKILL.md` frontmatter remains name/description
  only for harness portability, and a package is a single body plus an
  optional `references/` directory when a skill needs it.
- Selector reading (recommended, to close in Decision 5): the
  `applies_to` list is OR between entries; selectors within one entry
  are AND. Selector kinds needed by decided cases: concrete entity
  (`mysql`), category plus tag (`primary_database` with relational
  `data_category`), plan context (rendering mode, application shape),
  and combinations (framework + rendering mode for renderer skills;
  language + framework for pair-specific guidance).
- Stack-derived skills stay deterministic: an approved plan's entity
  selections resolve through `applies_to` into the approved-plan
  composition group, exactly as today's catalog skill references do.
- Optional project skills are discovered and bound by planner/adopter
  through the implemented `list_skills` and `bind_skills` MCP operations:
  the former lists body-free metadata, and the latter resolves one exact
  local instance, accepts explicit non-identity definition/contextual skills,
  validates structural relationships, persists `skill_bindings` in the
  project configuration, and materializes the target agent and skill
  packages without broadening permissions. The implemented sequential
  lifecycle uses a persisted completion marker: identical retries are safe,
  divergent reconfiguration is rejected, phase-two binding retains the
  target's approved-stack inventory, and later `implement_stack` is refused.
  It does not provide a general reconfiguration/removal operation.
  CORR-002 corrected the CORR-001 findings: planner/adopter baselines now
  use the dedicated planner/adopter renderers, native and metadata reads
  use descriptor-relative no-follow semantics, replacements carry
  write-boundary `expected_bytes` anchored to the semantic snapshot in one
  combined bounded transaction, the receipt no longer reports the rewritten
  `project.yml` as preserved, the engine reports the one-time-binding rule,
  and composition evidence asserts observable phase-group ordering.
  Five residuals were accepted at CORR-002 promotion (see `decisions.md`):
  `CORR002-SPECIAL-BLOCK-001` (writer/config opens lack `O_NONBLOCK` for a
  swapped-in special file), `CORR002-MCP-DIAGNOSTIC-001` (MCP adapter
  collapses ordinary dispatch `ValueError` diagnostics to `Unable to bind
  skills`; incomplete rollback now has a distinct sanitized recovery error),
  `CORR002-EVIDENCE-INIT-001` (evidence calls the dedicated renderers
  directly, not `initialize_project`), `CORR002-DIAGNOSTIC-PATH-001`
  (native conflicts misreported as config failures), and
  `CORR002-RECEIPT-CHANGED-001` (rewritten paths in neither receipt array).
  General concurrency lock/journal behavior and power-loss/process-kill
  durable recovery remain explicitly outside this corrective cycle; only
  ordinary bounded-writer rollback is available for caught failures, and
  the expected-byte check is not a serialized atomic compare-and-swap.
- Provenance is conditional (recommended, to close in Decision 5):
  only skills actually derived from external material record source,
  license, and an adaptation note; Harpia-authored skills carry no
  provenance field. Verbatim copying of external text or code remains
  prohibited regardless.

## Public contract target (Decision 4 adopted in card 003)

Facade over the graph, keeping the two existing tools'
shapes (closed output schemas, `{id, label}` entries,
project-independent single-category lookup):

- Categories: `language`, `framework`, `database`,
  `auxiliary_store`, `frontend_technology` (appended last, including in
  the MCP list schema `required`). Rendering modes and
  runtimes are not public categories.
- Intentional deltas implemented in card 003: the framework
  and auxiliary-store lists lose their sentinels, so
  `check(framework, "no framework")` and the auxiliary equivalent
  become unsupported (absence in a plan replaces them);
  `frontend_technology` is added and rendering-mode names there are
  unsupported; `check(language, "jvm")` is unsupported (D1 substrate
  names are not aliases — superseding the earlier ambiguous-alias
  delta); ordering follows entity order.

## Recreated execution sequence

Precondition 0 (external): the operator's MCP functions refactor is
finished, committed, and integrated into the target branch. The
standalone E0 task is absorbed: its frozen requirements are inputs to
card 001 and implemented natively by card 003.

1. **001 — Schema design decisions (this discussion).** Deliverable is
   recorded decisions, not schema code. No application, catalog, or
   skill files change.
2. **002 — Characterization tests.** Freeze current observable behavior
   (catalog projections and order, lookups and ambiguity, discovery
   options, approved-plan skill sets) so the migration in 003/004 can
   distinguish preserved behavior from recorded intentional deltas.
3. **003 — Catalog graph migration.** Replace the nested YAML tree with
   flat entities plus relations in YAML; the loader builds validated
   bidirectional adjacency; catalog consumers (list/check, discovery
   questions, approved-plan validation) are adapted behind the recorded
   contract, with schema version bumped and no compatibility shim.
4. **004 — Skill package migration.** Add `applies_to` to the registry
   manifest, flip the canonical technology-to-skill link from catalog
   references to skill declarations (same resolved skill sets, proven
   against card 002 expectations), and deliver the planner/adopter
   list/bind operations plus updated planner/adopter contracts.
5. **005 — Generic stack plan and solver.** Plan axes traverse the graph
   generically; compatibility constraints (for example rendering-mode
   combinations) are added only where a concrete stack question
   requires them.
6. **006 — Kotlin/Angular stack content.** Add the Kotlin language, its
   skills, Angular, and related content as new entities, relations, and
   skills on the new schema. By operator decision, the placement of
   Kotlin-on-Spring guidance (delta skill vs. section) is decided in
   that specific task, not here; card 001 records only that the
   combined-selector mechanism exists.

Future storage evolution (not a card): only if a concrete trigger
appears, replace the YAML source with `nodes`/`relations` tables behind
the same loader; no consumer changes.

## Decisions still to close inside their cards

- Decision 2 (versioning): recommended — no version fields in the graph
  in this migration; version predicates, if ever needed, live only in
  skill selectors and enter with a concrete case. No catalog version is
  pinned by the catalog itself.
- Decision 3 (plan axes): partially closed by card 003 — `runtime` is a
  plan field validated via `runs_on` (only `nodejs` reachable today),
  `primary_database_model` is removed outright, and rendering-mode
  compatibility lives nowhere in 003 beyond the retained D6 presence
  rule (a `frontend_technology` still requires a rendering mode);
  generic axes and solver-stage constraints remain card 005.
- Decision 4 (public contract): closed by card 003 — the five-category
  facade and recorded deltas above are adopted, including auxiliary-store
  sentinel removal for consistency with the framework axis.
- Decision 5 (skill manifest): selector syntax and version-predicate
  placement, category terminology exposed by the listing operation,
  conditional provenance confirmation, and the binding store's file
  schema and lifecycle details for card 004.
- Decision 6 (Kotlin specifics): deferred by operator decision to card
  006; the shared `spring-boot` entity itself is already decided.
- Data-category multiplicity: today's databases each carry one
  category; whether the tag stays single-valued or becomes a list is
  decided only if a multi-model database enters the catalog.

## Card 003 implementation status and corrective carry

- Card 003 (`HARPIA-CATALOG-GRAPH-MIGRATION-003`) plus corrective cycle
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001` are implemented in the
  `dev/stack-skill-schema-evolution` working tree: schema-v2 flat
  entities/relations (20 entities, 7 relations), loader validation with
  loader-private adjacency, the five-category facade including
  `frontend_technology`, `decide_stack` without
  `data_models`/`assumptions`/`selection_kind`, approved-plan graph
  validation with transitional `skill_references`, and the
  substrate/sentinel/data-model removals above. Architect-recorded
  verification for the corrective tree: perimeter 124 passed (architect
  rerun); full `pytest` 1501 passed; ruff and mypy clean. (The card-003
  tree evidence recorded earlier — perimeter 175 passed; full `pytest`
  1482 passed — predates the corrective cycle.) It is not yet
  promoted/merged to `main` (single trail-branch merge only after card
  006); the operator approved the corrective cycle with one accepted
  residual, and 003 is to be deprecated in its favor after the final
  context handoff.
- Corrective fixes implemented (not pending): `MCP-001` (the MCP
  validation middleware enumerates categories for
  `check_stack_compatibility` only when the failure concerns
  `category`; missing/wrongly-typed `name` and unexpected arguments get
  the generic sanitized message, with no category attribution and no
  echoed values), `MCP-002`/`SYS-001` (merged rendering-enum seam:
  `RenderingMode` typed at the MCP boundary in the server parameter and
  `ImplementStackInput`, the runtime `RENDERING_MODES` tuple beside the
  literal in `skills/models.py`, the translator membership-checking that
  tuple, the published `implement_stack` schema showing exactly
  `{server-rendered, client-rendered, hybrid}`, and a test pinning the
  `questions.yml` `frontend_rendering_mode` choice ids equal to the
  tuple), `SYS-004` (loader `_adjacency` and its helpers fail closed
  with `CatalogValidationError` on unknown relation endpoints instead of
  yielding partial neighbors on unvalidated catalogs), `SEC-001`
  (exact-integer `schema_version` `2` on both catalog roots; `2.0`,
  `"2"`, and `true` rejected), `SYS-003` (dead `ENTITY_CATEGORIES`,
  `RELATION_TYPES`, `TechnologyCategory`,
  `TechnologySupportCategory`, and the loader's
  `COMPATIBILITY_CATEGORIES` re-export deleted; canonical
  `CompatibilityCategory`/`COMPATIBILITY_CATEGORIES` kept), and
  `QA-001`–`QA-004` test strengthening (exact sorted all-noul
  `missing_information`; per-language `backend_framework`
  score-candidate recording; engine-level real-catalog
  `list_stack_catalog` key order/ids with `frontend_technology` last;
  parametrized empty-options-source loader cases over all five sources),
  each production fix pinned by focused tests. Accepted residual:
  `HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001-QA-001` (Low), a
  test-evidence residual on the `QA-002` segment-slicing assertion;
  current production behavior is correct. Deferred unchanged:
  `SYS-002`/`MCP-003` (duplicate five-category facade literals in MCP
  server schemas/messages and the loader map; no current mismatch;
  revisit when the facade changes or card 005 touches those schemas).
- This temporary document is intentionally not transferred or closed by
  the card-003 handoff; durable transfer and deletion remain card 006
  trail closure.
