# Skills, agents, and stack decisions

Forward-impact decisions for the distributable agent/skill libraries, the
technology catalog and stack planning, and stack materialization/binding.
Register rules and cross-cutting decisions live in `decisions.md`, which
also owns the consolidated accepted residual-risk register; structure and
flow detail live in `skills_agents.md`.

## Confirmed

- Keep canonical agent resources portable and harness-neutral, with registry
  metadata defining stable roles and exposure while typed permission plans
  remain the authority for effective access. The feasibility-tester role (and
  the solution/screen explorers sharing its bounded profile) may delegate only
  through parent/child intersections and may write only explicitly bounded
  experiment artifacts, future tasks, or temporary workspaces; they do not
  gain production implementation authority.
- Model harness-enforceable planner capabilities explicitly; compute policy
  degradations and require explicit operator confirmation before writing
  planner files when a restriction is unsupported. Identify colliding planner
  and skill targets and require explicit replacement confirmation. Claude Code
  planner files must include `name: planner` and `description`.
- Materialize only the mode-selected planner/adopter onboarding role,
  `project-discovery` where applicable, the context-reviewer, and the
  independent reviewer pair during `harpia init` for the selected harness.
  The portable skill source uses required `name` and `description` metadata
  and is copied without dynamic frontmatter rewriting. The canonical
  `architect`, `feasibility-tester`, `solution-explorer`, `screen-explorer`,
  `vibe-coder`, and the 13 optional gates remain available to
  `implement_stack`; `harpia dev setup` uses its separate approved pack.
  Codex and Claude Code omit unsupported native mode fields.
- Implement `harpia init` through an explicit typed CLI-to-engine request. It
  targets the invocation directory and stops before interaction or writes if
  `.harpia` or root `CLAUDE.md` exists. Starter content is `.git`,
  README/license files, `.gitignore`, `AGENTS.md`, and supported harness
  directories; any other root content selects adoption mode without stack
  inference. Starter-only mode materializes planner as the onboarding primary;
  adoption mode materializes adopter as the onboarding primary. Both modes
  also materialize the context-reviewer and independent reviewer pair, with
  the selected onboarding agent's role skills and the reviewers' required
  skill packages. `harpia init` does not materialize the canonical
  user-facing agents or the 13 optional gates; `implement_stack` retains that
  canonical project-agent set. The selected onboarding agent reads repository
  evidence through the permissive semantic baseline with generic Harpia MCP
  access; the context-reviewer can write under the same baseline. Project
  policy and hard invocation scopes narrow these plans, while systemic
  secret/credential, installed-core, and system-resource guards remain
  effective. OpenCode materialization emits typed read/edit rules and systemic
  denials without a blanket grep restriction. Codex and Claude Code retain
  semantic permission plans but their per-agent path instructions are
  best-effort, not native enforcement; initialization reports this limit. The
  context-reviewer bootstraps or refreshes facts after stack materialization;
  the selected onboarding agent and architect independently review that
  context read-only. Require explicit confirmation before replacing an
  existing `AGENTS.md` or exact Harpia agent/skill targets, while preserving
  unrelated native files. Decide derivation from the coordination index after
  the repository name: no known family (or an unavailable index) mints a new
  family root; exactly one known same-name family with instances asks whether
  this folder derives from the newest known instance (default No; No or a
  missing interaction fails before writes); multiple same-name families fail
  explicitly and a known empty family fails before writes. The parent is
  `newest_instance_id(family)` — maximum `created_at`, tie-break greatest
  `instance_id`. Registration after local commit is best-effort with no
  rollback. Write local project metadata/context without creating
  `.harpia/agents/` or `.harpia/skills/`.
- Keep `harpia dev setup` separate from normal `harpia init`: validate the
  Harpia checkout before writes, decide identity pre-write from the central
  coordination index (multiple same-name families fail explicitly before
  writes; an unavailable index proceeds locally and reports
  `coordination: unavailable`; a known empty family fails before writes; a
  later Harpia checkout joins family `harpia` with parent
  `newest_instance_id(family)`; index lookup only, no Git common-dir hint),
  create normalized local `.harpia/project.yml` (preserving valid identity
  exactly; explicit checkout-only repair may regenerate otherwise invalid
  metadata when identity validates and its exact integer version is older
  than or equal to the current schema), materialize the curated 14-agent
  contributor profile and registry-backed skills for the configured harness,
  and register best-effort in the central coordination index. Use bounded
  writes, preserve unrelated native files, require explicit replacement
  confirmation unless `--refresh` preauthorizes disclosed changed generated
  targets; no coordination registration outcome rolls back local files. Do
  not create context/task scaffolding or an MCP adapter for this CLI workflow.
- Keep `reviewer` and `reviewer-2` as the canonical independent, read-only
  reviewer pair, with one shared model-assignment contract: generated
  reviewer definitions are model-free and the assignment is for launch only;
  no automatic migration or backwards compatibility for old projects;
  repeated interactive developer setup requires a fresh selection, and two
  empty answers deliberately select global/harness fallback. Live resolution
  uses project model declarations before installation preferences; one model
  is shared by both reviewers when only one source model exists; declaration
  order is preserved for two models; no model is passed when neither source
  exists. More than two selected models keep the shared helper's `ValueError`
  semantics; init, `dev setup`, and `implement_stack` select the first two
  installation preferences, so valid three-preference installations remain
  usable. The Ollaya decider model is not a reviewer fallback, and Codex uses
  `developer_instructions`. Existing exact native Harpia targets may be
  replaced only after explicit confirmation; unrelated native files are
  preserved. Agent permissions remain semantic; native harness enforcement is
  not guaranteed. In `implement_stack`, project snapshot models are filtered
  by `declaration.agent == harness` before precedence resolution, so a model
  ID captured under one harness is never emitted into another harness's
  reviewer definitions; model IDs remain opaque.
- Make the live MCP `resolve_reviewer_models(directory)` operation the single
  launch-time source of truth for the reviewer pair's models: resolve the
  exact local instance, select its persisted project harness, and apply
  positional single-source precedence (1st model to `reviewer`, 2nd to
  `reviewer-2`); project declarations for that harness win outright with no
  per-slot mixing; installation `harness.model_preferences` sliced to at most
  two apply only when the project declares none; one model is shared by both
  reviewers; no source yields explicit none semantics in both slots. Return
  per-slot source (`project`/`installation`/`none`), distinct/shared/none
  semantics, and per-slot materialized status (`matched`/`drifted`/
  `model_absent`/`absent`/`unparseable`); a parseable model-less native file
  while a live model exists reports `model_absent` as decoupled evidence, not
  drift, and overall drift stays true only for a present-but-different model.
  Materialized native `model:` fields are generated evidence only and drift
  is reported, never silently trusted. One shared resolver
  (`agents.reviewer_models.resolve_reviewer_model_assignment`) backs both
  native materialization and this live operation. The architect contract
  resolves via MCP before launching the pair in a new session (reuse within
  the same session), passes each model explicitly, records requested vs.
  attested, launches with the harness default call on none, and
  discloses/relaunches or records as missing a reviewer session that cannot
  complete its MCP submission; no cross-family claim is made from launch
  parameters alone. The operation is read-only and launches no reviewer;
  model identifiers keep the existing config validation rules (non-empty, no
  whitespace/control) with declared case preserved and no local catalog.
- Card 006 approves CLI-only reviewer model inspection and configuration, one
  or two new model identifiers, local or global mutation, dry-run, and
  read-only System One display; it does not change MCP or automatically
  rematerialize native reviewers. Developer setup explicitly presents the
  reviewer-pair choice, reports the shared resolver's ordered assignment and
  semantics after setup, and emits informational `reviewers_shared` findings
  for shared semantics in both `installation_only` and `checked` diagnostics
  states.
- Keep governance roles explicit in the portable registry as the specific-13
  palette: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`, `qa-regression-reviewer`,
  `auth-and-secrets-reviewer`, `cli-reviewer`, `performance-reviewer`,
  `concurrency-reviewer`, `observability-reviewer`, `filesystem-reviewer`,
  and retained broad `security-reviewer` (enabled to catch injection/
  subprocess-class essentials at defensible false-positive cost) are read-only
  gates using `read_only_review`; there are no api-contracts or docs gates.
  `database-specialist` remains a delegated implementation role using
  `implementation`. The hierarchy is a coordination model and availability
  must be checked before delegation. `select_gates` labels/scopes use the
  stage 5–7 tested wordings under an asymmetric criterion preferring false
  positives over a missed essential gate within a reasonable margin; those
  stage 5–7 Jev experiments remain `/tmp` non-repository evidence, and
  live-Jev routine tests are NOT repository evidence. New participant
  submissions validate only canonical IDs (retired IDs fail closed); legacy
  participant reports under retired IDs still resume. The user-facing roster
  is `architect`, `feasibility-tester` (renamed from `concept-tester`;
  single-hypothesis experiments only), `solution-explorer` (A/B/C comparison
  under pre-fixed criteria/equal budget), and `screen-explorer` (rendered A/B
  prototypes, exploratory recommendation); `design-specialist` is production
  design delivery only. Planner is registered/delegated with consistent
  shared frontmatter, and the planner/adopter context-reviewer handoff
  protocol is single-sourced in the `project-discovery` skill.
- Keep one skill-ready `database-specialist` contract across relational SQL,
  document-oriented, and auxiliary key-value/cache storage. It must identify
  the family and technology, consume approved future skills without inventing
  a loader, stop on missing or contradictory contracts, and use bounded TDD
  and persistence-safety practices. Keep `dba-reviewer` separate as a gate.
- Remove `catalog-curator` from the distributable registry and resources. Do
  not create data or Big Data reviewer roles; catalog implementation and
  validation remain unchanged.
- Keep the context index as the authoritative catalog for optional context
  documents. Initialization creates the five core documents marked Core
  (`current_state.md`, `architecture.md`, `modules.md`, `decisions.md`,
  `objectives.md`). `objectives.md` is created by `harpia init` from template
  and bootstrapped/maintained by the `context-reviewer` like other core
  documents. The context-reviewer owns optional-document routing and may add
  a catalog entry and create a focused document in one maintenance pass when
  verified facts are stable, substantial, distinct, and useful to load
  selectively; no separate per-document operator confirmation is required.
- Keep the skill library as a strict schema-version-2 registry with
  harness-neutral portable packages (one `SKILL.md` body plus optional
  contained `references/` files; `SKILL.md` frontmatter remains
  name/description only; current counts in `modules.md`). Validate metadata,
  activations, classifications, relationships, mandatory `applies_to`
  selectors, and registered source paths; load only explicitly selected
  resources from repository or installed roots. The canonical
  technology-to-skill link is the skill-side `applies_to`; do not infer skill
  IDs from free-form descriptions, aliases, candidate lists, or model output.
- Keep the stack-vs-usage-mode boundary: rendering-mode skills
  (`server-rendered`, `client-rendered`, `hybrid`) and renderer template
  skills (`jsp`, `razor`, `django-templates`, `twig`, `blade`) are NOT
  selected by approved-stack planning and stay in the registry with explicit
  empty `applies_to` and bodies preserved, to be captured later by
  planner/adopter; the data-modeling skills (`relational-data-modeling` /
  `document-data-modeling`) enter approved-plan selection through the
  `data_category` tag when a matching primary database is selected. A
  `frontend_technology` still requires a rendering mode.
- Keep the skill selector model strict: exactly one of `entity`/`category`;
  `data_category` is optional with `category` and allowed only with
  `category: primary_database`; no rendering-mode or other plan-context
  selector exists in the stack schema. Structural validation happens at
  registry load; cross-validation against the catalog is fail-closed at
  approved-plan resolution. `applies_to` is explicit and mandatory in
  registry v2 (exact integer `2`, clean break, no compatibility shim); `[]`
  means not stack-derived, distinct from agent bindability.
- Keep skill provenance honest: record `source`+`license`+`adaptation_note`
  (all-or-nothing) only where external derivation is documented; otherwise
  the field stays absent and provenance is never invented. Verbatim copying
  of external text/code remains prohibited.
- Plural storage remains deferred: a plan holds a single `primary_database`,
  so two simultaneous relational primaries are not representable yet; Redis
  as the only datastore works via `auxiliary_store`; generic/plural storage
  axes belong to future solver work.
- Card 005's permissive stack foundation replaces fixed stack axes with
  explicit ordered technology IDs and a unified `storage` category, permits
  multiple storage selections, and requires explicit component-agent
  selections in addition to the canonical base. Graph-related language
  dependencies are validated, not auto-selected. Automatically selected skills
  route only to declared selected recipients and fail before writes when none
  is eligible; explicit binding remains independent. Native materialization
  uses a shared deterministic contract; pristine target replacement is guarded
  by expected bytes, not atomic compare-and-swap. Complete compatibility
  approval remains unimplemented.
- Keep the catalog boundary declarative and typed, as a clean schema-v2
  break: flat YAML `entities` plus typed `relations` in `technologies.yml`
  and file-ordered questions in `questions.yml`, strict models, loader
  validation (duplicate IDs, alias hygiene, relation endpoints/category
  pairs/triples, framework/runtime relation presence, closed options
  sources), loader-private adjacency (no public graph type), and category
  constants sourced once in `catalog/models.py`. One shallow entity per
  technology; `data_category` (`relational` / `document`) only on
  `primary_database`. Sentinel (`no-framework`, `no-primary-database`,
  `no-auxiliary-store`), data-model, substrate-runtime, and rendering-mode
  entities are removed: optional axes are expressed by absence in a plan,
  substrate names are neither entities nor aliases and are unsupported in
  `language`, and `primary_database_model` is removed from questions, the
  approved plan, and the MCP `implement_stack` input. `RenderingMode` is
  typed at the MCP boundary with the translator membership-checking the
  single `RENDERING_MODES` runtime tuple; the `check_stack_compatibility`
  validation middleware enumerates categories only for a `category` failure;
  loader adjacency helpers fail closed on unknown relation endpoints.
- Stack content decisions (cards 006/007/008, consolidated): `kotlin` (alias
  `kotlin language`), `typescript` (alias `ts`), `ktor`, `angular`, `go`
  (alias `golang`), `fastapi`, `vue`, `rust`, and `axum` are catalog
  entities with `implemented_under` relations `spring-boot -> kotlin`,
  `ktor -> kotlin`, `express -> typescript`, `fastapi -> python`, and
  `axum -> rust`. There is no `typescript -> nodejs` `runs_on` edge,
  preserving `node -> javascript`; `ts` resolves to `typescript`, while
  `angularjs` and `jvm` remain unsupported; C/C++ remain out of expansion
  scope. TypeScript is a language linked to stacks by graph edge (Express)
  and by explicit plan co-selection only (no frontend-to-language graph edge,
  no automatic language selection). Angular SSR and Vue SSR guidance are
  separate contextual, task-activated skills (`angular-ssr`, `vue-ssr`;
  `applies_to: []`, compatible role `frontend-developer`), not part of
  approved-plan resolution. Kotlin-on-Spring guidance lives as a scoped
  section inside the shared `spring-boot` skill (one entity serving Java and
  Kotlin). Axum is the canonical Rust web framework entity; there is no
  `axum-ssr` skill (templating is conditional guidance inside `axum`, and no
  templating stack is elected canonical). The `kotlin`, `ktor`, `typescript`,
  `angular`, `go`, `fastapi`, `vue`, `rust`, and `axum` definition skills are
  approved-plan-activated with `entity` selectors; the `python` skill carries
  a FastAPI/Pydantic transport cross-reference and the `javascript` skill a
  Vue runtime-validator cross-reference.
- Keep runtime identifiers, labels, aliases, language association (the
  `runs_on` relation), and runtime validation in stack metadata. Only
  selectable runtime entities exist (`nodejs` today); substrate runtime names
  are neither entities nor aliases and are unsupported in `language`. Runtime
  selection (validated via `runs_on`) does not select a separate skill
  resource.
- Keep skill selection typed and activation-specific: role bindings resolve
  identity/role definitions, explicit canonical approved catalog plans resolve
  definition skills, task and invocation selections resolve only their
  matching contextual activation, and verification selections form a distinct
  trailing group. Deduplicate while preserving group order, reject
  dependency/conflict violations, and never broaden effective permissions.
- Bind `test-driven-development` as a role-activated definition skill for
  implementation agents. It applies to behavior-changing code, not
  documentation-only or skill-resource edits.
- Keep direct resolved-skill materialization separate from `harpia init`.
  Materialization supports OpenCode, Codex, and Claude Code, copies whole
  packages (body plus contained `references/` files), preserves each existing
  target file independently, and applies new files through the bounded writer
  after source provenance/containment checks.
- Expose contextual skill discovery and explicit loading through MCP as thin
  adapters over typed engine requests and shared use cases. Search is
  restricted to contextual skill descriptions, uses case-insensitive any-
  keyword matching, and returns only ID, name, and description; loading
  returns the selected contextual skill's metadata and full body. Both output
  schemas are closed.
- The skill-binding boundary is project-owned and exact-instance-bound:
  `list_skills` exposes the body-free `SkillSummary` projection without a
  project, while `bind_skills` accepts explicit non-identity definition or
  contextual skills for one target agent. `applies_to` and `compatible_roles`
  are advisory discovery metadata, while declared dependencies and conflicts
  remain composition checks. The binding is stored in `.harpia/project.yml`
  and the selected native target is materialized through the existing bounded
  writer; `implement_stack` is the first phase, binding is the second, and
  the receipt requires a harness restart followed by selection of `architect`.
  `harpia init` and `dev setup` do not consume project bindings. The
  implemented sequential lifecycle permits bindings for distinct agents,
  preserves identical retries, rejects divergent reconfiguration, preserves
  the target's approved-stack inventory during binding, and blocks a later
  `implement_stack` through the persisted completion marker.
- The selective stack-routing design is confirmed: `vibe-coder` is registered
  as a user-facing `express_implementation` agent; `implement_stack` retains
  explicit component agent IDs, uses the nine-agent common base, adds
  `dba-reviewer` only for selected storage and `screen-explorer`/
  `screen-design-reviewer` only for selected frontend technology, and
  preserves unrelated inventory; `dev setup` uses the exact 14-agent Harpia
  development pack. Agent discovery and additive materialization are typed,
  instance-bound operations, and planner/adopter onboarding must obtain fresh
  explicit operator confirmation before each optional write and disclose
  restart/no-hot-reload limits.
