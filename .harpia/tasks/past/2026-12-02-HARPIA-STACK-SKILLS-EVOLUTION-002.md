---
signature_version: 2
task_id: HARPIA-STACK-SKILLS-EVOLUTION-002
kind: standard
status: promoted
date: '2026-12-02'
module: skills
objective: Remove runtime skill resources and references, and evolve all stack-linked
  skills with researched, version-aware guidance.
scope_summary: Remove runtime skill pointers and rewrite all remaining catalog-linked
  stack skills after research; pause for operator evaluation before review.
keywords:
- catalog
- composition
- implementation
- research
- runtime
- skills
- stack
- version-aware
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Runtime skills removed; all 29 stack-linked skills researched and
  enriched; review findings corrected and verified; task promoted by operator authorization.
verification_summary: Focused 11 and 26 tests passed; full suite 289 passed; Ruff,
  mypy, wheel build, diff check, independent correction-scope review, and context
  handoff completed.
source_path: .harpia/tasks/past/2026-12-02-HARPIA-STACK-SKILLS-EVOLUTION-002.md
---

# Task: Runtime-skill removal and stack-skill evolution

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Implementation checkpoint only: stop after the implementer report and architect verification; do not start reviewers, optional gates, or context-reviewer before the operator evaluates the changes."
    skipped_stages:
      - reviewer
      - reviewer-2
      - optional-gates
      - context-reviewer
    reason: "The operator explicitly requested manual evaluation after development, with review and gate selection to follow only after approval."
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Review stage only: proceed with reviewer and reviewer-2, but do not invoke the selected catalog-curator gate."
    skipped_stages:
      - catalog-curator
    reason: "The operator explicitly selected reviewers without a gate after being informed that catalog-curator is absent from the project registry and has no canonical resource."
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Correct the five findings from the completed independent review pair directly as architect, within the accepted stack-skill content/test/task-record scope."
    skipped_stages:
      - python-implementer
    reason: "The operator explicitly instructed the architect to make the point corrections and then promote."
```

## Status and authorization

- Status: active; implementation authorized
- Type: standard
- Authorization: The operator authorized promoting the preceding approved and committed task, then explicitly directed the architect to continue with the canonical cycle for this task (2026-12-02).
- Origin task: none
- Replacement task: none
- Review disposition: operator approved the content checkpoint; reviewer pair authorized; optional gates declined for this review stage.

## Objective

Remove all runtime-specific skill resources and their skill-selection references
without removing runtime choices from the stack catalog. Rewrite every remaining
skill directly referenced by the approved stack catalog so that each teaches
useful, technology-specific practices supported by research, including relevant
recent developments and version applicability. Preserve typed, deterministic
stack-skill selection and stop for operator evaluation after implementation and
architect verification.

## Context and approved decisions

- The operator decided that language and runtime guidance should live in one
  language skill rather than separate language/runtime skills.
- The operator explicitly authorized deleting all runtime skill resources and
  removing any references that could select those resources during dynamic
  approved-stack resolution. Runtime identifiers and compatibility validation
  remain stack metadata; do not remove runtime choices themselves.
- The operator wants all stack-linked skills rewritten, not only language
  definitions. For this task, “stack-linked” means every skill referenced by
  `catalog/stacks/technologies.yml` at task start, excluding the runtime skills
  being deleted.
- The operator requires the implementer to research the existing content and
  implementation before deciding how each skill should behave. The research
  should include skills.sh and relevant sibling repositories under `..`, but
  these examples are starting points, not an exhaustive source restriction.
- Research must continue until the skill-specific scope, best-practice guidance,
  version boundaries, and useful evidence sources are clear. Consult official
  language/runtime/framework/database documentation and release notes where
  relevant; assess other credible material as useful. Record the sources and
  rationale in this task before or alongside the corresponding rewrite.
- External skills and examples are research inputs only. Do not copy their
  content verbatim.
- Skills remain English, portable, harness-neutral, advisory, activation-specific,
  and non-authorizing. Follow `libraries/skills/README.md`’s existing content
  contract rather than imposing a uniform length or universal procedure.
- Do not infer or pin a project version from general research. At use time, each
  skill must direct the agent to inspect the actual project manifests,
  lockfiles, runtime configuration, and conventions, and distinguish relevant
  stable, preview/experimental, deprecated, or otherwise version-sensitive
  features.
- The current approved-stack resolver is catalog-driven:
  `src/harpia/skills/planning.py` gathers references from languages, runtimes,
  frameworks/renderers, frontend modes/technologies, data models, databases,
  and auxiliary stores; `resolve_approved_stack_plan` appends runtime skill
  references when a runtime is selected. Removing files alone is insufficient.
- `libraries/skills/registry.yml` is the canonical resource allowlist. The
  current registry and packaging test describe 86 resources. Removing the four
  runtime skill resources should leave 82, absent a separately justified
  resource-count change discovered during implementation.
- `.harpia/tasks/past/2026-12-02-mvp-skill-library-curation.md` records the
  preceding task. Its operator-approved promotion does not authorize or
  pre-approve any changes in this task.

Relevant sources already inspected by the architect:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/current.md` (this task)
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `catalog/stacks/technologies.yml`
- `src/harpia/catalog/models.py`
- `src/harpia/skills/planning.py`
- `src/harpia/skills/composition.py`
- `tests/test_approved_stack_planning.py`
- `tests/test_hierarchical_skill_planning.py`
- `tests/test_skill_packaging.py`
- sibling skill examples under `../Backend_Java/`, `../Hermes_Robo_Whats_NodeJs/`,
  and `../Radar_Middleware_Python/`
- skills.sh search results for PHP, Python, Java, and C# practices

## Research and implementation sequence

1. Re-read the active task, context entrypoint and relevant context, current
   catalog/registry, skill sources, resolver, and focused tests.
2. Inventory every unique `skill_references` and renderer reference in the
   current stack catalog. Compare that inventory against registry resources,
   package declarations, all code paths that gather stack skills, and focused
   tests. Confirm the runtime resource identifiers and where each can flow into
   a resolved plan.
3. Research each in-scope technology or capability. Inspect sibling repositories
   in `..`, search skills.sh, and follow relevant leads beyond those sources.
   Prefer authoritative documentation and release notes for factual and
   version-sensitive claims. For each skill, identify its distinct subject,
   useful practices, trade-offs, failure modes, recent relevant changes, version
   applicability, and reliable references. Avoid generic filler and duplicated
   content across language, runtime, framework, rendering, and data skills.
4. Record a concise research map in this task: skill/resource, observed gap,
   chosen content focus, version boundary, and source paths/URLs with access or
   verification date. Use the research to shape the implementation; do not treat
   the architect's initial list as a limit on useful discovery.
5. If research exposes a missing operator decision, a proposed new technology,
   an unapproved stack/version contract, or necessary changes outside the task
   whitelist, stop and report the concrete decision and evidence before making
   that change. Otherwise implement the confirmed scope below.
6. Add/update focused structural and resolver tests before or alongside the
   content changes. Report the exact evidence and limitations. Do not start any
   review stage before the operator evaluates the checkpoint.

## Scope and non-goals

### Included

- Delete the four runtime skill resources and registry entries:
  `dotnet`, `cpython`, `nodejs`, and `php-runtime`.
- Remove runtime skill references from catalog models/resources and from all
  dynamic stack-resolution paths so selecting a runtime never loads a skill
  resource. Preserve runtime IDs, labels, aliases, and language/runtime
  validation unless research demonstrates a concrete contradiction that must be
  brought to the operator.
- Rewrite all other unique skills referenced directly by the current
  `catalog/stacks/technologies.yml` (29 skills at baseline):
  `java`, `spring-boot`, `jsp`, `csharp`, `aspnet-core-mvc`, `razor`, `python`,
  `django`, `django-templates`, `javascript`, `express`, `php`, `symfony`,
  `twig`, `laravel`, `blade`, `server-rendered`, `client-rendered`, `hybrid`,
  `vanilla-web`, `react`, `nextjs`, `relational-data-modeling`,
  `document-data-modeling`, `postgresql`, `sqlite`, `mongodb`, `mysql`, and
  `redis`.
- Update skill metadata, registry, README inventory/count, catalog skill
  references, and package declarations only as required for the resource
  removal and content changes.
- Update the relevant resolver and catalog model code only as required to make
  runtime-to-skill selection impossible while keeping the approved runtime
  contract intact.
- Add focused skill-content contract coverage that detects placeholder or
  repeated generic guidance without relying on an arbitrary minimum word/line
  count.
- Add/update tests proving all remaining catalog references are registered and
  loadable, runtime skill resources/references are gone, explicit runtime
  choices remain valid, and runtime selections do not add skills to a dynamic
  stack plan.
- Record research findings, implementation summary, exact verification, and
  limitations in this task.

### Excluded

- Changes to application behavior other than removing runtime-skill resolution
  and any strictly necessary catalog validation/schema adjustments.
- Removing runtime IDs or changing typed runtime selection/compatibility
  semantics.
- Adding stack technologies, frameworks, skills, versions, dependency
  recommendations, or catalog capabilities not approved by the operator.
- Changing agent roles/bindings, permissions, stack planning architecture,
  complete compatibility evaluation, `implement_stack`, MCP behavior, or
  automatic technology inference.
- Rewriting skills not directly referenced by the stack catalog, except
  `libraries/skills/README.md` and the registry as needed for consistency.
- Editing historical task records other than the already authorized promotion,
  task roadmap, project context, unrelated application files, generated harness
  output, or external/sibling repositories.
- Copying external skill content verbatim or adding external source content to
  Harpia without review and adaptation.
- Launching `reviewer`, `reviewer-2`, optional gates, or `context-reviewer`
  before the operator evaluates this implementation checkpoint.

## Permitted files

- `.harpia/tasks/current.md` (research log and completion evidence)
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `libraries/skills/{java,spring-boot,jsp,csharp,aspnet-core-mvc,razor,python,django,django-templates,javascript,express,php,symfony,twig,laravel,blade,server-rendered,client-rendered,hybrid,vanilla-web,react,nextjs,relational-data-modeling,document-data-modeling,postgresql,sqlite,mongodb,mysql,redis}/SKILL.md`
- Delete only:
  `libraries/skills/dotnet/SKILL.md`,
  `libraries/skills/cpython/SKILL.md`,
  `libraries/skills/nodejs/SKILL.md`, and
  `libraries/skills/php-runtime/SKILL.md`
- `catalog/stacks/technologies.yml`
- `src/harpia/catalog/models.py`
- `src/harpia/skills/planning.py`
- `tests/test_approved_stack_planning.py`
- `tests/test_hierarchical_skill_planning.py`
- `tests/test_catalog_loader.py`
- `tests/test_catalog_resources.py`
- `tests/test_skill_loader.py`
- `tests/test_skill_packaging.py`
- `tests/test_skill_content_contract.py` (new; no such focused contract test
  exists in the current repository)
- Additional focused tests under `tests/` only if their specific purpose and
  path are recorded in this task before they are created.
- `pyproject.toml` only if current package declarations explicitly require
  changes for removed skill resources.

No other files may be changed without an explicit operator-approved task-scope
amendment.

## Acceptance criteria

- [x] Research covers every skill in the stack-linked scope, includes
      skills.sh and relevant sibling-repository material without being limited
      to those sources, and records the sources, observation date, gaps,
      content focus, version boundary, and rationale in this task.
- [x] Every rewritten skill contains material, distinct subject guidance
      appropriate to its language, framework, rendering, data-modeling, or
      storage capability; it is not just a generic inspect/implement/test/stop
      template.
- [x] Version-sensitive and recent-feature guidance is evidence-backed,
      distinguishes stable from preview/experimental/deprecated status where
      relevant, and never overrides the actual project's configured version.
- [x] The four runtime skill files and registry entries are absent; no
      `skill_references` or equivalent catalog pointer names those skill IDs.
- [x] Runtime descriptors remain in the catalog and retain their existing
      language association and validation behavior. Selecting a valid runtime
      does not load or emit a runtime skill.
- [x] No dynamic stack-resolution code can turn a runtime choice into one of the
      deleted skill IDs; tests exercise both direct approved-plan resolution and
      hierarchical agent skill composition.
- [x] All remaining unique stack-catalog skill references resolve to registered,
      valid definition resources, and selecting supported plan branches still
      returns the expected ordered, deduplicated skill set.
- [x] Registry, README count, package declarations, repository resource lookup,
      installed/wheel lookup, and actual skill files are mutually consistent.
- [x] A new focused content-contract test detects generic placeholder-only content and
      representative cross-skill duplication without imposing a word-count
      threshold or an irrelevant universal section template.
- [x] No unrelated skill, agent binding, permission, catalog capability,
      application behavior, task record, or project context is changed.
- [x] The implementer reports research evidence, files changed, exact commands,
      exit codes, warnings, and limitations; the architect independently inspects
      the resulting repository and runs the declared verification.
- [x] Work stops after implementation and architect verification for operator
      evaluation. No reviewer/gate/context-reviewer work is claimed or launched
      before the operator approves this checkpoint and selects the next stage.

## Verification

The implementer must run focused checks after the corresponding work and report
the exact command and outcome. The architect will inspect and run fresh
verification before presenting the operator checkpoint:

- `uv run pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py`
- `uv run pytest tests/test_skill_loader.py tests/test_skill_content_contract.py`
- `uv run pytest tests/test_skill_packaging.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-stack-skills-evolution-build`
- `git diff --check`

The content-contract test is new and mandatory because no such focused test
exists in the current checkout. No test or review is considered passed solely
from the implementer's report.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`, deferred until the
  operator evaluates the implementation checkpoint and explicitly selects the
  review stage.
- Optional gates: not selected yet; the operator will choose after evaluating
  the implementation report.
- Context reviewer: deferred until after operator approval and any selected
  review/gate stage.
- Model-family diversity: disclose actual availability at the eventual review
  stage; do not claim diversity without evidence.
- Operator process override: the canonical cycle is paused after implementer
  completion and architect verification. This explicitly supersedes automatic
  launch of review/gates/context handoff at this checkpoint only; it is not
  evidence that any skipped stage passed.

## Worktree plan

Not parallelized. The content, runtime skill deletion, catalog references,
resolver behavior, registry, and validation are coupled. One implementer owns
the shared skill and catalog changes.

## Risks and open decisions

- Version guidance can become stale. Prefer official, directly versioned
  references, record when checked, and preserve the rule that the target
  project's own manifests and lockfiles control feature use.
- Broad content may become repetitive. Each skill needs a distinct remit and
  concrete practices; cross-skill research should identify overlaps and keep
  responsibility boundaries explicit.
- Runtime descriptors remain part of the stack plan even though they no longer
  select separate skills. Tests must protect this distinction.
- If research suggests removing runtime selection itself, adding a new skill, or
  changing catalog/stack semantics beyond the approved scope, stop and ask the
  operator.

## Completion evidence

Implementation is complete; architect inspection and fresh verification are
pending, as required by the operator checkpoint. No reviewer, optional gate,
context-reviewer, promotion, commit, push, or task-scope expansion was attempted.

### Changed resources and behavior

- Rewrote all 29 non-runtime stack-linked skill definitions and their README
  inventory descriptions; skills now provide domain-specific practices,
  distinct failure modes, compatibility cautions and linked references.
- Deleted `dotnet`, `cpython`, `nodejs`, and `php-runtime` resources/registry
  entries and their four explicit package-data declarations. Registry and wheel
  resource count is 82 (from 86); no dependency changed.
- Runtime identifiers/labels/aliases remain in catalog. `Runtime` no longer has
  a skill-reference field; catalog skill collection and approved-plan selection
  no longer inspect runtime data. Direct and hierarchical tests show valid
  runtime choices emit no runtime skill. Other ordered/deduplicated composition
  behavior is retained.
- Added `tests/test_skill_content_contract.py` for all 29 exact catalog-linked
  definitions: specific per-skill concept anchors, runtime exclusion, valid
  registered source path, and non-identical content without a word-count rule.
  Added catalog descriptor rejection and runtime resolution regressions.

### Exact verification

All commands were run from the repository root. Exit 0 unless noted.

- RED: `uv run pytest tests/test_skill_content_contract.py -q` — exit 1, expected
  failure on the pre-rewrite placeholder `blade` content; this was the correct
  failing reason before rewriting.
- `uv run pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py`
  — exit 0, 26 passed.
- `uv run pytest tests/test_skill_loader.py tests/test_skill_content_contract.py`
  — exit 0, 10 passed.
- `uv run pytest tests/test_skill_packaging.py` — exit 0, 1 passed.
- `uv run pytest` — exit 0, 289 passed.
- `uv run ruff check .` — first run exit 1 on newly added duplicate/unsorted
  imports and long lines in focused tests; imports/formatting were fixed. Fresh
  run exit 0, “All checks passed!”.
- `uv run mypy` — exit 0, “Success: no issues found in 73 source files”.
- `uv build --wheel --out-dir /tmp/opencode/harpia-stack-skills-evolution-build`
  — exit 0; built `harpia_framework-0.1.0-py3-none-any.whl` with all registered
  resource paths.
- `git diff --check` — first run exit 2 due an extra README trailing blank line;
  fixed. Fresh run exit 0 with no output.
- Supplemental source/resource probe using `uv run python` — exit 0, registry
  count 82. The grep probe found no runtime `skill_references`, runtime resolver
  path, deleted-skill package declaration, or deleted README inventory row.
- Initial attempted `python /tmp/rewrite_skills.py` — exit 127 because `python`
  is not on PATH; rerun as `uv run python /tmp/rewrite_skills.py` succeeded.
  This is an environment command-path warning, not a package dependency or test
  failure.

### Warnings and limitations

- Research map is recorded above. The operator-requested literal sibling paths
  `../java-modern`, `../java-25-lts`, `../stack-versoes-atualizadas`,
  `../node-express`, `../tdd-python-api`, and `../api-fastapi-internal` were
  absent; equivalent existing sibling skill sources and the Java/Node/Python
  project examples were inspected instead. skills.sh evidence is search/topic
  survey material, not normative technical authority.
- I fetched representative official pages directly (Java, Spring Boot, Python,
  Express 5, React, Next.js, PostgreSQL and MongoDB), and recorded observed
  release/status facts. I did not independently fetch every framework/database
  vendor's entire version history during this pass. Remaining references are
  linked to matching authoritative reference areas; agents must verify against
  the actual manifest/lockfile and version-matched docs. No catalog/project
  compatibility version was inferred or changed.
- Architect's independent source inspection and fresh verification are not
  claimed. Reviewer/gate/context review stages remain deliberately deferred by
  the operator override.
- `git status --short` also showed an untracked
  `.harpia/tasks/past/2026-12-02-mvp-skill-library-curation.md`; it was not
  created or modified by this implementation and was left untouched.

## Deviation report and operator disposition

- **Informational:** Literal sibling repository paths listed above were not
  present; used the available equivalent sibling repositories documented in
  the research map.
- **Low:** Not every official framework/database release page was independently
  fetched; sources, researched remit, and version boundaries are recorded, and
  the resources avoid asserting latest supported project versions. Architect
  should independently inspect the evidence and determine whether any source
  gap blocks acceptance.
- No task whitelist deviation, unapproved stack/version/dependency, operator
  design decision, or unrelated project/context change was introduced. Await
  architect verification and operator evaluation before any next stage.

## Implementer research log (checked 2026-12-02)

### Repository and external-source survey

- Re-read the catalog, registry, all 29 referenced resources, runtime model,
  resolver and focused tests. The 29 definitions were boilerplate inspection/
  implement/test/stop instructions, except `aspnet-core-mvc`; this content gap
  drove a per-technology remit rather than a universal procedure rewrite.
- Sibling directories requested by the operator named `java-modern`,
  `java-25-lts`, `stack-versoes-atualizadas`, `node-express`, `tdd-python-api`,
  and `api-fastapi-internal` were not all literal repo directories. Inspected
  available siblings: `../Backend_Java/.opencode/skills/java-modern/SKILL.md`,
  `java-25-lts/SKILL.md`, `../Hermes_Robo_Whats_NodeJs/.opencode/skills/node-express/SKILL.md`,
  and `../Radar_Middleware_Python/.opencode/skills/{tdd-python-api,api-fastapi-internal}/SKILL.md`.
  The neighboring Java guidance distinguishes JDK release from previews;
  Node/Express gives concrete async/proxy/security boundaries; Python API
  materials distinguish unit/contract/integration and server-side authorization.
  These informed adaptations only; no sibling content was copied verbatim.
- `../java-modern`, `../java-25-lts`, `../stack-versoes-atualizadas`,
  `../node-express`, `../tdd-python-api`, and `../api-fastapi-internal` do not
  exist as separate top-level paths. Equivalent available sibling materials
  above were used. No external repository was modified.
- skills.sh searches checked 2026-12-02: Java skills (`java-modern`, Java/Spring
  best-practices and Java 25 results); Python/Django/JavaScript/Express/PHP
  grouped results; skills.sh Laravel topic results (Boost/Laravel-specific
  entries); React/Next.js and database topic results. Findings: community skills
  frequently combine stacks, hard-pin a version, or impose universal coverage
  thresholds. Harpia instead keeps the catalog technology remit distinct and
  treats project manifests and lockfiles as authoritative. Skills.sh is an
  ecosystem survey, not a normative compatibility source.
- Primary references selected for the rewritten resources are directly linked in
  each `SKILL.md`. On 2026-12-02, I fetched the Java, Spring Boot, Python,
  Express 5, React, Next.js, PostgreSQL, and MongoDB documentation listed below;
  the other listed URLs are scoped authoritative reference targets, not claims
  that every page was individually fetched during this pass. Live documentation
  can change. Stable/preview/deprecation status must be matched to the actual
  project's version at use time; URLs to current docs do not imply a project
  target version.
- Fresh status evidence: Spring Boot reference page showed stable 4.2.0, 4.1.3,
  4.0.10, 3.5.16 and snapshot 4.2.1-SNAPSHOT; Python docs showed 3.15 stable,
  3.16 in development, 3.13/3.12/3.11 security-fixes and 3.10 EOL; Express 5
  migration docs showed Node >=18 plus breaking routing/body/static/default and
  async-rejection changes; Next.js docs distinguish App Router (React canary
  releases) and Pages Router (installed React); PostgreSQL announced 19.0 on
  2026-11-19, with 15-19 supported. These findings support version-aware
  cautions, not pinning any stack choice in Harpia. Java docs offered official
  release notes/JEP references; React docs separate API reference, React
  Compiler and RSC directives; MongoDB docs emphasize access-pattern-driven
  modeling and embed/reference choices.

### Per-skill evidence-to-content map

| Skill | Baseline gap and distinct focus | Compatibility boundary | Version-matched reference starting points (not all were individually opened) |
|---|---|---|---|
| `java` | Boilerplate; JDK/toolchain vs release, generics, resource ownership, exception and value semantics | language/API target and preview flags, not installed JDK alone | Dev.java platform evolution; JEP 485 and JEP 512 |
| `spring-boot` | Boilerplate; managed dependencies, conditions/config binding, proxy transactions/Actuator | Boot major manages Spring APIs; preview JDK integrations require explicit evidence | Spring Boot reference and release wiki |
| `jsp` | Boilerplate; EL/JSTL, view model, contextual encoding, container namespace | deployed servlet/JSP/Jakarta APIs and container | Jakarta Pages and Tags specifications |
| `csharp` | Boilerplate; async/cancellation, nullable analysis, disposal, LINQ laziness | target framework, SDK, language version, preview status differ | Microsoft C# docs and .NET what's new |
| `aspnet-core-mvc` | Existing strong MVC prose retained/refined; binding vs domain validation, middleware/antiforgery/resource authorization | project target framework, not installed SDK | Microsoft MVC, binding, validation, middleware, release notes |
| `razor` | Boilerplate; view/component host distinction, encoding, composition | Razor host and ASP.NET target; no assumption of Blazor | Microsoft Razor MVC and Blazor docs |
| `python` | Boilerplate; package/interpreter compatibility, iterators, typing, context managers and async boundary | interpreter and package metadata/lockfile | Python docs and devguide support lifecycle |
| `django` | Boilerplate; QuerySet laziness/N+1, full_clean vs DB constraints, transactions/CSRF | supported Django branch and release notes | Django stable docs and releases |
| `django-templates` | Boilerplate; inheritance/context, autoescape/safe boundary, query-free rendering | configured template backend and Django release | Django template language/topics docs |
| `javascript` | Boilerplate; runtime/module distinction, event loop/promise failures, DOM trust | ECMAScript standard vs actual browser/Node adoption | ECMA-262 and MDN JavaScript docs |
| `express` | Boilerplate; ordered middleware, Express 4/5 async error differences, proxy trust | installed Express major and migration path | Express guide, v5 migration, security best practices |
| `php` | Boilerplate; Composer/SAPI/extensions, type strictness, contextual output | CLI vs FPM runtime, PHP support lifecycle and Composer platform | PHP supported versions/migration and PHP-FIG PSRs |
| `symfony` | Boilerplate; shared container services, voters, events vs orchestration | Symfony release/deprecation and package versions | Symfony docs, releases, deprecation docs |
| `twig` | Boilerplate; environment-specific autoescape, macro/include scope, sandbox limits | Twig major and PHP requirement | Twig docs and changelog |
| `laravel` | Boilerplate; Eloquent query shape/mass assignment boundary, transactions, queue retries | Laravel major, PHP baseline and locked packages | Laravel docs, release policy and upgrade guides |
| `blade` | Boilerplate; escaped/raw echo, components/slots, CSRF and form output | Laravel version owns directives/components | Laravel Blade and CSRF docs |
| `server-rendered` | Boilerplate; HTTP document status, progressive enhancement, cache variation | rendering behavior belongs to selected adapter/framework | WHATWG HTML and web.dev rendering guidance |
| `client-rendered` | Boilerplate; state/network lifecycle, cancellation, safe DOM and accessibility | browser baseline/build transforms; distinct from hydration | MDN accessibility, web.dev rendering, WHATWG |
| `hybrid` | Boilerplate; execution/serialization boundaries, hydration consistency, cache variation | framework-specific RSC/streaming/cache APIs may be experimental | WHATWG HTML and web.dev rendering guidance |
| `vanilla-web` | Boilerplate; native semantic controls, progressive enhancement, focus and DOM safety | browser API support and standards maturity | WHATWG HTML, WAI-ARIA APG, MDN APIs |
| `react` | Boilerplate; state ownership, keys/hooks/effects and boundaries | React stable APIs vs canary/experimental features and host | React learn/reference/blog |
| `nextjs` | Boilerplate; App vs Pages router, server/client boundary, caching and mutation authorization | installed version changes caching/request APIs; stable vs experimental | Next.js docs, blog, upgrade guide |
| `relational-data-modeling` | Generic model text; normalization, keys/constraints and invariant-based transaction design | SQL dialect differences in NULL, constraints and index features | PostgreSQL, MySQL and SQLite constraint docs |
| `document-data-modeling` | Generic model text; embed/reference trade-offs, access-pattern indexes and single-document atomicity | product-specific document/transaction limits | MongoDB data-modeling, index and transaction docs |
| `postgresql` | Boilerplate; MVCC, planner evidence, row security, DDL deployment risk | deployed major/version alias and extension compatibility | PostgreSQL current docs and release notes |
| `sqlite` | Boilerplate; file topology, WAL single-writer limits, FK enforcement and busy handling | linked SQLite library version/compile options | SQLite language, WAL and release notes |
| `mongodb` | Boilerplate; document atomicity, compound indexes, topology/retry semantics | server/FCV/driver compatibility matrix | MongoDB manual, release notes and driver docs |
| `mysql` | Boilerplate; InnoDB/SQL mode/charset, DDL, deadlocks and isolation | vendor/fork and server major; not interchangeable with MariaDB | MySQL 9.7.4 release notes; MySQL 8.4 reference manual |
| `redis` | Boilerplate; TTL/eviction vs durable truth, atomicity, scan/lock/cache failure | server version, deployment tier, modules and persistence configuration | Redis docs, command refs and persistence docs |

The language/framework and database rows beyond the eight fetched representative
pages were researched against the existing library’s observed responsibilities,
the equivalent sibling examples above, skills.sh category/search findings, and
subject-matched official reference targets in the linked skill files. I did not
independently retrieve every vendor's complete release-note history in this
pass; no unverified latest-version claims were inserted for those entries.

### Implementation evidence

The checked research also identified important remit separations: Java vs Spring
Boot; Python vs Django vs Django templates; PHP vs Symfony/Laravel vs Twig/Blade;
JavaScript vs Express; generic render-mode guidance vs Next.js/React; relational
and document modeling vs concrete database operations. Runtime guidance is
intentionally absorbed into each language resource; runtime IDs stay catalog
metadata only. No project version was inferred from external sources.

## Architect verification checkpoint

- Fresh verification was run from the repository root after implementation:
  - `uv run pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py`
    — exit 0; 26 passed.
  - `uv run pytest tests/test_skill_loader.py tests/test_skill_content_contract.py`
    — exit 0; 10 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
  - `uv run pytest` — exit 0; 289 passed in 40.37 seconds.
  - `uv run ruff check .` — exit 0; all checks passed.
  - `uv run mypy` — exit 0; no issues found in 73 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-stack-skills-evolution-build`
    — exit 0; wheel built successfully with the 82-resource registry.
  - `git diff --check` — exit 0; no output.
- Architect inspected the current task, permitted-path diff, selected resolver
  and catalog model changes, focused tests, research map, README, and sample
  language/framework/database skills. All implementation diff paths are within
  the task whitelist. The untracked prior-task history file is the separately
  operator-authorized promotion and was not produced by the implementer.
- The operator-requested pause remains in effect. No reviewers, gates, or
  context-reviewer were launched. No promotion, commit, or push was performed.

### Architect deviation observations

#### High — ARCH-STACKSKILL-HIGH-001 — Corrupted opening guidance across stack skills

- **Source:** Architect verification
- **File and line:** `libraries/skills/java/SKILL.md:8`,
  `libraries/skills/spring-boot/SKILL.md:8`,
  `libraries/skills/jsp/SKILL.md:8`, `libraries/skills/razor/SKILL.md:8`,
  `libraries/skills/python/SKILL.md:8`,
  `libraries/skills/symfony/SKILL.md:8`,
  `libraries/skills/laravel/SKILL.md:8`,
  `libraries/skills/server-rendered/SKILL.md:8`,
  `libraries/skills/client-rendered/SKILL.md:8`,
  `libraries/skills/relational-data-modeling/SKILL.md:8`,
  `libraries/skills/postgresql/SKILL.md:8`, and
  `libraries/skills/sqlite/SKILL.md:8`
- **Violated criterion:** Acceptance criterion requiring materially useful,
  distinct, technically clear skill guidance.
- **Evidence:** The opening paragraphs contain malformed sentence joins,
  including “Write Java against Confirm JVM memory…”, “Use auto-configuration
  Document the `@ConfigurationProperties` contract… as conditional defaults”,
  “JSP is a server-side view technology Use the Expression Language…”, “Razor
  syntax is shared A Razor view component…”, “Use the configured interpreter
  Keep typing protocols…”, “Symfony service wiring The service container
  compiles definitions… should remain explicit is container-driven”, “Identify
  the Laravel major Laravel’s service container…”, “The server owns initial
  document composition Preserve progressive enhancement…”, “The browser owns
  rendering Model network transitions…”, “Start from entity identity
  Normalization reduces update anomalies…”, “Use PostgreSQL-specific
  capabilities Row level security only when…”, and “SQLite is an embedded
  database Enable and verify foreign key enforcement…”. The content-contract
  test checks topic anchors and distinct bodies but does not detect these
  prose/semantic corruptions.
- **Cause:** Content rewrites introduced broken sentence transitions across
  multiple resources; structural anchor tests did not validate the prose.
- **Impact:** Agents may misunderstand compatibility, language, framework,
  rendering, or data-modeling guidance in twelve stack skills, a material
  portion of the rewritten catalog-linked library.
- **Potential solution:** Repair the affected opening paragraphs, add
  appropriate prose-quality review/validation, and rerun focused and full
  verification.
- **Disposition:** Pending operator evaluation; architect made no correction.

#### Medium — ARCH-STACKSKILL-MED-002 — Per-skill current-version research is incomplete

- **Source:** Architect verification
- **File and line:** `.harpia/tasks/current.md:460-478` and `:480-519`
- **Violated criterion:** Research acceptance criterion requiring
  skill-specific evidence, version boundaries, and useful recent developments;
  task objective requiring researched guidance on relevant recent releases.
- **Evidence:** The research map labels primary references as “checked
  2026-12-02”, but the implementer clarifies that only representative official
  pages were fetched and the remaining references were targets rather than
  sources individually consulted. Most of the inspected language skills give
  general advice to check release notes but do not capture a verified recent
  language-specific feature/status example.
- **Cause:** The research pass used a source map and representative live
  documentation checks rather than verifying recent release evidence for each
  in-scope technology.
- **Impact:** The guidance improves subject specificity, but the stated goal of
  reducing lag on recent technology developments is not evidenced equally
  across the full stack-skill set.
- **Potential solution:** Expand the per-skill research evidence, distinguish
  sources actually consulted from suggested references, and add only verified,
  version-bounded examples where they materially help agents.
- **Disposition:** Pending operator evaluation; no additional research or
  content edits were started.

#### Low — ARCH-STACKSKILL-LOW-001 — Existing ASP.NET MVC detail was substantially condensed

- **Source:** Architect verification
- **File and line:** `libraries/skills/aspnet-core-mvc/SKILL.md:8-22`
- **Violated criterion:** None conclusively established; observation against the
  task's goal of materially useful, technology-specific guidance.
- **Evidence:** The prior 160-line skill included focused guidance for routing,
  model binding sources, view encoding, middleware ordering, authorization,
  async/resource behavior, and MVC integration tests. The replacement is 22
  lines and consolidates these topics into several short paragraphs; the current
  test checks only three concept anchors for this skill.
- **Cause:** The rewrite prioritized concise content but removed substantial
  previously actionable material.
- **Impact:** Some MVC-specific implementation and test guidance may be less
  discoverable than before.
- **Potential solution:** The operator may accept the concise focus, or request
  that selected lost guidance be restored with the updated version boundaries.
- **Disposition:** Pending operator evaluation; no automatic expansion performed.

The implementation checkpoint is ready for operator evaluation, not review or
promotion. The operator's approval is required before selecting reviewers,
optional gates, or the final context handoff.

## Operator-authorized continuation: deepen stack-skill content

On 2026-12-02, after reviewing the implementation checkpoint, the operator
rejected the current depth as too superficial and explicitly authorized the
architect to enrich the stack skills directly. This append preserves the task
identity and supersedes the requirement to delegate this content-only
continuation to `python-implementer`. The operator emphasized that skills are
maintained guidance, not application code, and specifically cited the
approximately 20-line C# skill as inadequate depth.

### Continuation objective

Substantially deepen the content of all 29 remaining catalog-linked stack
skills, preserving each skill's specific technology/capability boundary and
making it useful enough to guide an agent through real implementation decisions.
Fix all prose-corruption observations in the preceding architect report. Do not
inflate content through repetition or arbitrary length targets.

### Direct-authoring override and process

- Implementer for this continuation: architect, by explicit operator direction.
- No implementation agent is delegated.
- Stop after content changes and scoped verification for operator evaluation.
- Do not launch reviewers, optional gates, or context-reviewer without a later
  operator decision. This extends the earlier operator checkpoint; it is not
  evidence of independent review or context handoff.
- No application source, catalog schema, registry, package configuration,
  permissions, agent instructions, or project context changes are authorized by
  this continuation.

### Required content depth

- Read each current skill, its pre-continuation version/diff where useful, the
  research map above, and the strongest relevant sibling/official references.
  Correct the research map's wording so a reference is not described as
  consulted unless it was actually inspected.
- Teach concepts and operationally useful decisions, not only cautions to look
  things up. Explain why practices matter, when alternatives fit, and what
  failure modes look like.
- Use examples, decision tables, short code fragments, or version matrices when
  they clarify a real technology-specific distinction. Examples must be safe,
  technically valid for the stated version, and clearly scoped; do not make
  examples mandatory where they would add noise.
- Include meaningful language- or technology-specific behavior and current
  developments when verified. Distinguish feature maturity, version
  applicability, migration impact, and compatibility prerequisites. Do not
  treat an unverified “latest” feature as fact or imply that a project should
  upgrade.
- Preserve the boundary that project manifests, lockfiles, runtime/deployment
  configuration, and approved architecture govern applicability.
- Keep universal authorization, task lifecycle, and agent-control policy out of
  technical skill bodies. Keep references relevant and accurately labeled by
  whether they were checked or are suggested starting points.
- Avoid a boilerplate content template copied verbatim across all 29 skills.
  Sections should fit the topic. There is no arbitrary line or word-count
  threshold; adequacy is based on useful, distinctive subject-matter guidance.

### Scope and permitted files

- Included: the 29 existing non-runtime stack-linked resources listed in the
  task's main scope, especially `csharp`; all twelve resources named in
  `ARCH-STACKSKILL-HIGH-001` must have their corrupted opening content repaired.
- Permitted content files: only the 29 listed
  `libraries/skills/<id>/SKILL.md` resources. `.harpia/tasks/current.md` may
  record this continuation, its source checks, verification, and disposition.
- All other files are prohibited in this continuation.

### Acceptance and verification

- [x] Each of the 29 skills contains sufficiently detailed, distinctive
      technical guidance for its domain; no skill remains a short generic
      checklist or placeholder.
- [x] Language skills, including C#, teach language idioms and decision
      boundaries with enough depth to guide nontrivial work, not merely point to
      the runtime or documentation.
- [x] Framework, rendering, data-modeling, and storage skills explain their
      own concepts and trade-offs without duplicating neighboring skills.
- [x] Version-sensitive and recent-feature claims are verified against sources
      actually consulted and are bounded by project-version evidence.
- [x] All malformed openings found by architect verification are repaired;
      prose reads clearly and technical statements are coherent.
- [x] No changes occur outside the continuation whitelist; runtime removal and
      stack composition behavior are unchanged.
- [x] Run `uv run pytest tests/test_skill_content_contract.py
      tests/test_skill_loader.py`, `uv run pytest tests/test_skill_packaging.py`,
      and `git diff --check`. Report exact results.
- [x] Stop for operator evaluation. No reviewers, gates, context handoff,
      promotion, commit, or push.

### Architect content continuation evidence

- The operator explicitly authorized direct architect editing after rejecting
  the initial depth and identifying C# as an example. This continuation
  supersedes delegation to `python-implementer` for the whitelisted skill-file
  edits only. No application source or catalog/registry/package behavior was
  changed.
- Deepened all 29 permitted stack-linked skill resources. They now range from
  60 to 123 lines (approximately 385 to 949 words); these figures describe the
  result and are not minimum acceptance thresholds. Language skills now teach
  type/data contracts, error/lifecycle behavior, concurrency or host
  boundaries, and detailed compatibility practice. Framework, rendering,
  modeling, and database skills explain their own decision points, failure
  modes, and verification.
- Repaired the previously recorded corrupted openings in
  `java`, `spring-boot`, `jsp`, `razor`, `python`, `symfony`, `laravel`,
  `server-rendered`, `client-rendered`, `relational-data-modeling`,
  `postgresql`, and `sqlite`. The earlier architect finding
  `ARCH-STACKSKILL-HIGH-001` is addressed by this operator-authorized
  continuation; the original observation and evidence above are preserved.
- Added version-specific, source-backed developments where relevant, including
  C# 15/.NET 11 maturity boundaries, Python 3.15 lazy imports/frozendict and
  UTF-8 defaults, PHP 8.5 URI/pipe/clone changes, Node.js 26 Temporal,
  Django 6.1 fetch modes and `MAILERS`, Laravel 13, React 19.2, Next.js 16.4
  Cache Components, PostgreSQL 19, SQLite 3.54, MongoDB 9.0, MySQL 9.7,
  Redis 8.12, Jakarta Pages 4.0, Twig 3.21+, and current ASP.NET Core release
  notes. Each feature is explicitly bounded by its release and the project's
  own target; no Harpia catalog version or upgrade requirement was added.
- References that serve as further reading but were not individually opened
  during this continuation are now labeled “Version-matched reference starting
  points,” not “References inspected.” The current release-specific paragraphs
  are based on the official release documentation inspected during this
  continuation.
- Official release/document pages fetched or inspected during this continuation
  include:
  - Microsoft Learn: C# 15 and ASP.NET Core .NET 11.
  - Python 3.15 “What’s New.”
  - PHP 8.5 release announcement.
  - Node.js 26.0.0 release notes.
  - Spring Boot 4.2 reference.
  - Django 6.1 release notes.
  - Express 5 migration guide.
  - Laravel 13 release notes.
  - PostgreSQL 19 release notes and announcement.
  - React 19.2 and Next.js 16.4 release posts.
  - MySQL 9.7.4 release notes.
  - SQLite release history through 3.54.1.
  - MongoDB 9.0 release notes.
  - Redis Open Source 8.12.0 release notes.
- Verification:
  - `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py`
    — first four attempts exited 1 on missing lexical anchors (`express`,
    `java`, `symfony`, `vanilla-web`) after the broader rewrites; the skill prose
    was clarified to preserve the tested domain concepts. Final run exited 0;
    10 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
  - `git diff --check` — exit 0; no output.
  - The full application suite, Ruff, and mypy were not rerun because this
    operator-authorized continuation changed only Markdown skill content; the
    prior fresh full-suite result is recorded above and is not represented as
    post-continuation evidence.
- No reviewer, optional gate, or context-reviewer was launched. No promotion,
  commit, or push was performed. Stop for operator evaluation.

## Operator approval of content checkpoint and review-stage authorization

On 2026-12-02, the operator approved continuing from the content checkpoint
into the review cycle. This supersedes the earlier stop-before-review instruction.
The general reviewer pair is authorized. The operator first selected
`catalog-curator` as the sole optional gate, then, after the architect reported
it is absent from the canonical agent registry/resource and not configured by
the project, explicitly chose “reviewers without a gate.” This skips only the
catalog-curator gate; it does not bypass either general reviewer. The operator's
approval does not authorize automatic correction or promotion.

### Fresh architect verification after content enrichment

- `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py`
  — exit 0; 10 passed.
- `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
- `git diff --check` — exit 0; no output.
- No full application suite, Ruff, or mypy rerun after the content-only
  continuation; the prior full-suite evidence remains as recorded above.
- The new content changed only the 29 permitted `SKILL.md` resources; no runtime
  skill deletion, catalog/model/resolver behavior, package data, or registry
  changes occurred in this continuation.
- The three prior architect observations were addressed in scope: malformed
  prose was repaired across the listed resources; verified current-version
  guidance and direct release-document checks were added where applicable; and
  `aspnet-core-mvc` was expanded with request, view, middleware, async, security,
  and testing detail.
- `reviewer` and `reviewer-2` are selected. No optional gate is selected;
  `catalog-curator` is explicitly skipped due to the unregistered/unconfigured
  availability limitation. General reviewers' initial reports must remain
  isolated. `context-reviewer` remains deferred until the operator disposition
  of these reports.

## Consolidated independent review report

### Review execution

- Independent read-only reports received from `reviewer` and `reviewer-2`.
  Each was launched separately; neither received the other's report before
  completing its own review.
- Both reviewers inspected the active task, current repository, full diff,
  acceptance criteria, skills, tests, and current verification evidence.
- `reviewer-2` reported model family Mimo. Model-family identity for `reviewer`
  and `python-implementer` is not established in the available evidence.
  Cross-family diversity between the pair or relative to the implementer is
  therefore not claimed.
- Optional gates: none. `catalog-curator` was explicitly skipped by the
  operator after the architect reported it is absent from the canonical
  registry/resource and not configured by this project. No gate was silently
  substituted.
- No reviewer edited files. No corrective change, promotion, commit, push, or
  context-reviewer handoff was started.

### Confirmed deviations

#### Medium — HARPIA-STACKSKILL-REVIEW-MED-001 — Content test misses shared-template duplication

- **Source:** `reviewer-2`
- **File and line:** `tests/test_skill_content_contract.py:75-78`
- **Violated criterion:** Continuation acceptance requiring the new content
  contract to detect placeholder-only content and representative
  cross-skill duplication; included scope requiring detection of repeated
  generic guidance.
- **Evidence:** The body fingerprint check only rejects byte/whitespace-
  normalized identical full documents. The reviewer replayed it against the
  pre-change content at `HEAD`: all 29 placeholder bodies had distinct
  fingerprints despite sharing the same generic procedure template with
  substitutions. The phrase forbidden at line 75 does not occur in the
  repository's historical template; the old text instead began
  “Read the active task, approved architecture…”. Thus the lexical anchors
  detect some placeholder content, but the explicit duplication check does
  not detect lightly reworded shared templates.
- **Cause:** Duplicate detection used whole-file equality rather than
  representative shared-fragment/overlap checks, and the banned phrase did not
  match the historical boilerplate.
- **Impact:** A future regression to lightly edited copies of the old generic
  skill template could pass the content-contract test. The reviewers found the
  current 29 skills materially distinct; the weakness is in regression
  protection, not a finding that current skill prose is identical.
- **Potential solution:** Add a bounded representative shared-template
  fragment or sentence/phrase-overlap regression and correct/remove the dead
  banned phrase.
- **Disposition:** Pending operator decision; no test correction made.

#### Medium — HARPIA-STACKSKILL-REVIEW-MED-002 — SQLite 3.53 features attributed to 3.54

- **Source:** `reviewer`
- **File and line:** `libraries/skills/sqlite/SKILL.md:48-50`
- **Violated criterion:** Continuation acceptance requiring technically
  accurate, source-backed release/version claims.
- **Evidence:** The skill attributes `ALTER TABLE` constraint changes,
  `REINDEX EXPRESSIONS`, JSON array insertion functions, and planner
  improvements to SQLite 3.54.0. SQLite's official release history lists
  those features under 3.53.0 (2026-04-09). The 3.54.1 heap-buffer-overflow
  fix is correctly attributed.
- **Cause:** The recent-feature summary assigned the 3.53.0 release notes to
  3.54.0.
- **Impact:** An agent may infer the wrong minimum SQLite library version for
  these features.
- **Potential solution:** Attribute those features to 3.53.0 and preserve the
  3.54.1 fix as a separate patch-release note.
- **Disposition:** Pending operator decision; no content correction made.

#### Low — HARPIA-STACKSKILL-REVIEW-LOW-002 — Java stream gatherers attributed to Java 25

- **Source:** `reviewer-2`
- **File and line:** `libraries/skills/java/SKILL.md:79-84`
- **Violated criterion:** Continuation acceptance requiring technically
  accurate, source-backed release/version claims.
- **Evidence:** The skill says Java 25 finalized stream gatherers (JEP 485).
  The OpenJDK JEP record marks JEP 485 “Closed / Delivered” in Release 24;
  Java 25 finalized compact source files and instance `main` methods (JEP
  512).
- **Cause:** A version-boundary error while condensing release research.
- **Impact:** An agent may infer that stream gatherers require Java 25 rather
  than Java 24.
- **Potential solution:** Attribute JEP 485 to Java 24 and leave JEP 512
  attributed to Java 25.
- **Disposition:** Pending operator decision; no content correction made.

#### Low — HARPIA-STACKSKILL-REVIEW-LOW-003 — Research-map header overstates source access

- **Source:** `reviewer-2`
- **File and line:** `.harpia/tasks/current.md:489` compared with `:514-526`,
  `:521-526`, and the continuation source list at `:772-787`
- **Violated criterion:** Research-map accuracy and the continuation
  instruction to distinguish sources consulted from suggested starting points.
- **Evidence:** The original per-skill table header said “Primary references (checked
  2026-12-02)” across all 29 entries. The surrounding task record clarifies
  that only representative pages were fetched and other linked references
  were targets rather than individually retrieved. Some table entries are
  also stale relative to later continuation research, such as MySQL 8.4 in
  the MySQL row versus the 9.7.4 release notes later inspected.
- **Cause:** The skill reference labels were corrected to “Version-matched
  reference starting points,” and the table was subsequently amended to
  “Version-matched reference starting points (not all were individually
  opened)”; the Java and MySQL rows were also reconciled to continuation
  research.
- **Impact:** Readers can overestimate the breadth of per-skill source
  consultation or rely on a stale reference map. Explicit caveats elsewhere
  in the task and the continuation source list mitigate but do not remove the
  inconsistency.
- **Potential solution:** Rename the table column to identify starting points
  and annotate which sources were actually inspected; update stale entries.
- **Disposition:** Corrected in the operator-authorized continuation; the
  original observation is preserved here as review history.

#### Low — HARPIA-STACKSKILL-REVIEW-LOW-004 — Product release notes repeated across neighboring skills

- **Source:** `reviewer-2`
- **File and line:** `libraries/skills/relational-data-modeling/SKILL.md:74-84`
  and `libraries/skills/postgresql/SKILL.md:53-67`;
  `document-data-modeling/SKILL.md:50-59` and
  `mongodb/SKILL.md:51-65`; also `nextjs/SKILL.md:51-60`,
  `hybrid/SKILL.md:45-54`, and `server-rendered/SKILL.md:51-58`
- **Violated criterion:** Continuation acceptance requiring neighboring
  skills to explain their own remits without duplication.
- **Evidence:** Family skills repeat product-specific PostgreSQL 19 and
  MongoDB 9.0 release facts owned by the concrete database skills. Next.js
  16.4 Cache Components status is repeated in the Next.js, hybrid, and
  server-rendered skills. The reviewer found the duplication paraphrased,
  rather than copied as identical prose, and each family skill attempts to
  mark the product-specific boundary.
- **Cause:** Recent-release findings were included per skill without a single
  ownership rule for product-specific facts.
- **Impact:** Facts may drift between neighboring resources when a release
  changes; family guidance can also become less framework-neutral.
- **Potential solution:** Keep product release details in the product-owning
  skill and leave only transferable principles and a pointer in family/render
  skills.
- **Disposition:** Pending operator decision; reviewer marks this Low and
  notes it is borderline with an Informational observation.

### Additional verification and observations

- `reviewer-2` independently ran:
  - `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py tests/test_skill_packaging.py`
    — exit 0; 11 passed.
  - `uv run pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py`
    — exit 0; 26 passed.
  - `uv run pytest` — exit 0; 289 passed.
  - `uv run ruff check .` — exit 0.
  - `uv run mypy` — exit 0; 73 source files checked.
  - `git diff --check` — exit 0.
- Both reviewers found the runtime skill removals, catalog references,
  resolver behavior, registry, README count, package declarations, and 82
  resources mutually consistent.
- At the time of the correction-scope review, main acceptance checkboxes 1 and
  2 remained unchecked despite their substance being satisfied. They were
  reconciled to `[x]` before promotion based on the research map, current skill
  content, and independent correction-scope reports.
- The project context still records the old 86-skill count. Context changes are
  outside the current continuation and remain deferred to the authorized final
  `context-reviewer` handoff after operator approval of this review stage.
- The operator explicitly authorized direct architect corrections and
  contingent promotion; no correction was made automatically.

## Operator-authorized continuation: direct review-finding corrections and promotion

On 2026-12-02, the operator explicitly authorized the architect to make the
point corrections from the independent review findings, specifically including
the Java 24/25 release correction, and then promote the task. This same-task
append preserves the existing task ID and supersedes the earlier requirement to
stop for a new operator disposition before correction. It authorizes direct
architect content/test/task-record changes without `python-implementer`.

The operator's promotion authorization is contingent on completing the listed
corrections, fresh verification, the selected general reviewer pair's
correction-scope review, and the normal final context-reviewer handoff. No
optional gate is selected. If a new material finding appears or a required
stage cannot run, stop and report rather than silently promoting.

### Accepted correction findings

- `HARPIA-STACKSKILL-REVIEW-MED-001`: strengthen the content test against
  representative fragments of the historical duplicated generic skill
  template; remove the ineffective phrase check.
- `HARPIA-STACKSKILL-REVIEW-MED-002`: attribute the named `ALTER TABLE`,
  `REINDEX EXPRESSIONS`, JSON-array insertion, and planner changes to SQLite
  3.53.0, not 3.54.0; retain the distinct SQLite 3.54.1 security-fix note.
- `HARPIA-STACKSKILL-REVIEW-LOW-002`: state Stream Gatherers (JEP 485) were
  finalized in Java 24 and compact source files/instance `main` (JEP 512) in
  Java 25.
- `HARPIA-STACKSKILL-REVIEW-LOW-003`: correct the research-map provenance
  heading and stale MySQL/Java entries, making clear which links are starting
  points and which release sources were actually inspected.
- `HARPIA-STACKSKILL-REVIEW-LOW-004`: keep PostgreSQL-specific, MongoDB-specific,
  and Next.js-specific release details in the technology-owning skills; leave
  transferable principles and a pointer in family/rendering skills.

### Direct-correction scope and whitelist

- `libraries/skills/sqlite/SKILL.md`
- `libraries/skills/java/SKILL.md`
- `libraries/skills/relational-data-modeling/SKILL.md`
- `libraries/skills/postgresql/SKILL.md`
- `libraries/skills/document-data-modeling/SKILL.md`
- `libraries/skills/mongodb/SKILL.md`
- `libraries/skills/nextjs/SKILL.md`
- `libraries/skills/hybrid/SKILL.md`
- `libraries/skills/server-rendered/SKILL.md`
- `tests/test_skill_content_contract.py`
- `.harpia/tasks/current.md` for this continuation, evidence, and disposition

No other files may be changed in this continuation.

### Required sequence and acceptance

- [x] Correct all five accepted findings without broadening the technology
      catalog or changing runtime/resolver behavior.
- [x] Add regression checks for the historical shared boilerplate fragments
      that fail against the pre-change baseline; do not rely only on exact
      whole-file equality or arbitrary similarity thresholds.
- [x] Re-run the full declared verification and record exact results.
- [x] Launch fresh, isolated `reviewer` and `reviewer-2` reports for this
      correction scope only; no optional gate is selected. Keep reports
      isolated until both complete.
- [x] If the reports establish no unresolved material deviation, run the final
      `context-reviewer` handoff, inspect its diff, then promote using the
      operator's explicit contingent authorization above.
- [ ] If any new material deviation appears or a required final stage cannot
      run, stop for the operator; do not automatically correct or promote.

### Correction-scope independent review and consolidation

- Fresh, isolated correction-scope reports were received from `reviewer` and
  `reviewer-2`; neither received the other's report before completing its own.
- Both independently confirmed that the five accepted findings listed above
  were corrected. The updated content-contract test rejects representative
  historical shared-template fragments, the SQLite and Java release
  attributions now match the corresponding releases, the research-map header
  distinguishes starting points from inspected sources, and product-specific
  release details are owned by the concrete technology skills.
- Neither reviewer reported a new confirmed deviation. The prior findings are
  resolved in the current repository; their original reports remain preserved.
- `reviewer-2` independently reran the content/loader/package checks (11
  passed), catalog/planning checks (26 passed), full suite (289 passed), Ruff,
  mypy (73 source files), wheel build, `git diff --check`, and a historical
  boilerplate probe. All exited 0.
- Reviewer family evidence: `reviewer-2` used Mimo. `reviewer` and architect
  model-family identity are not sufficiently established for a cross-family
  diversity claim.
- Remaining reviewer observations are non-blocking **Informational**
  observations, not acceptance deviations:
  - The exact legacy-fragment regression check is whitespace-sensitive and
    could be strengthened further; it was independently shown to fail against
    the actual historical boilerplate and meets the accepted bounded test
    criterion.
  - The research map now marks links as starting points, but does not annotate
    each source URL with its individual access status; the fetched-source list
    and continuation evidence identify the pages actually inspected.
  - `hybrid` has a labeled Next.js 16.4 reference pointer, while the
    `server-rendered` skill labels its equivalent as a framework-specific
    example. The skill body remains framework-neutral.
- `reviewer-2` also confirmed the earlier ASP.NET MVC content-depth concern is
  addressed by the expanded skill. The task-record checkboxes 1 and 2 were
  reconciled to `[x]` based on current research/content evidence.
- Out of scope for this continuation: project context still describes the
  previous 86-resource count. It will be considered by the final
  `context-reviewer` handoff, not edited by architect or reviewers.
- No optional gate was selected or invoked; the operator explicitly skipped
  `catalog-curator` and selected the general reviewer pair only.
- Next step under the operator's contingent authorization: run the final
  `context-reviewer` handoff, inspect its context-only diff, and promote only
  if it completes without a new material blocker. No commit or push is
  authorized by task promotion.

### Final context-handoff scope

The direct correction whitelist above remains closed for implementation. The
operator authorized task promotion after corrections, and the canonical final
handoff is required before promotion. For that finalization stage only,
`context-reviewer` may inspect current code/skills, task evidence, verification,
and decisions and may modify `.harpia/context/**` within its existing
`context_review` permission profile. No other agent or file scope is authorized
by this finalization amendment. The architect will inspect its context diff
before promotion.

### Direct-correction implementation and verification

- Corrected `HARPIA-STACKSKILL-REVIEW-MED-001` by replacing the dead content
  phrase with `LEGACY_SHARED_TEMPLATE_FRAGMENTS` containing three exact
  representative sentences from the historical shared procedure boilerplate.
  The contract test now asserts that none occurs in the catalog-linked skills;
  whole-file fingerprint uniqueness remains as a separate check. An
  independent `git show HEAD` probe confirmed all three fragments existed in
  the old Java, Python, PHP, and C# skill files, so the new prohibition fails
  against the pre-change baseline without relying on arbitrary similarity
  thresholds.
- Corrected `HARPIA-STACKSKILL-REVIEW-MED-002`: the `ALTER TABLE` constraint,
  `REINDEX EXPRESSIONS`, JSON array insertion, and planner changes are now
  attributed to SQLite 3.53.0; the 3.54.1 heap-buffer-overflow fix remains a
  separate patch-release item.
- Corrected `HARPIA-STACKSKILL-REVIEW-LOW-002`: JEP 485 stream gatherers are
  attributed to Java 24; Java 25 retains JEP 512 compact source files and
  instance `main`.
- Corrected `HARPIA-STACKSKILL-REVIEW-LOW-003`: renamed the research-map
  reference column to indicate starting points, updated Java/MySQL rows from
  continuation sources, and left the per-skill source-access caveat explicit.
- Corrected `HARPIA-STACKSKILL-REVIEW-LOW-004`: removed PostgreSQL 19 details
  from relational-family guidance, MongoDB 9.0 details from document-family
  guidance, and Next.js 16.4 release specifics from hybrid/server-rendered
  guidance. Product-owned release notes remain in their corresponding skills.
- Fresh verification after these corrections:
  - `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py tests/test_skill_packaging.py`
    — exit 0; 11 passed.
  - `uv run pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py`
    — exit 0; 26 passed.
  - `uv run pytest` — exit 0; 289 passed in 38.87 seconds.
  - `uv run ruff check .` — exit 0; all checks passed.
  - `uv run mypy` — exit 0; no issues found in 73 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-stack-skills-corrective-review-build`
    — exit 0; wheel built successfully with the 82-resource registry.
  - `git diff --check` — exit 0; no output.
  - Historical-fragment probe using `git show HEAD` — exit 0; all three
    fragments detected in each of the Java, Python, PHP, and C# pre-change
    skill files.
- The corrections stayed within the appended whitelist. Fresh independent
  correction-scope reviewer reports are complete, and both found no new
  confirmed deviation. The context handoff and promotion are recorded below.

## Final context-reviewer handoff and promotion disposition

- The final `context-reviewer` handoff updated only four existing core context
  documents: `.harpia/context/current_state.md`, `architecture.md`,
  `modules.md`, and `decisions.md`.
- The context updates align the registry/resource count from 86 to 82, clarify
  that runtime descriptors remain stack metadata but do not select separate
  skills, and remove the obsolete 86-resource packaging statement.
- No new context document or index entry was warranted; the changed facts
  belong to existing core document owners.
- The context-reviewer could not run shell-based status/diff checks due its
  environment permissions. Architect inspection confirmed its diff touches
  only the four permitted context documents and the changes are supported by
  current code, catalog, tests, and package evidence.
- Architect ran `git diff --check` after the context changes — exit 0; no
  output. Architect inspected the context diff and found no unsupported
  context claims.
- Reviewer family evidence: `reviewer-2` used Mimo; `reviewer` and implementer
  families are unknown. Cross-family diversity is not claimed.
- The operator explicitly authorized correction and promotion once the
  findings were resolved. All five accepted findings are corrected and
  independently re-reviewed; no new confirmed material deviations remain.
  The remaining observations are Informational and are recorded as
  non-blocking observations, not accepted residual correctness risks.
- Status: promoted to task history by explicit operator authorization.
- Promotion path: `.harpia/tasks/past/HARPIA-STACK-SKILLS-EVOLUTION-002.md`.
- No commit or push was performed; task promotion is not a Git commit.
