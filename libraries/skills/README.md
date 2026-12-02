# Distributable skill library

These portable capabilities support Harpia's MVP agent roles, catalog-selected
technology stacks, and explicitly selected task contexts. Keep their frontmatter
and guidance harness-neutral; harness adapters handle harness-specific
configuration. The registry at `registry.yml` is the authoritative allowlist
and activation map. Keep the library focused on capabilities used by Harpia's
current roles and initial stack catalog rather than hypothetical future stacks.


## Skill content contract

Every portable skill is harness-neutral, advisory, and activation-specific. Its
frontmatter `description` identifies the capability and the situations where it
is useful. The skill body teaches subject-matter knowledge: concepts, principles,
trade-offs, concrete practices, cautions, and useful references. A skill may
include a workflow when that is part of the capability, but there is no required
universal procedure template.

Skills should provide the details needed for their own domain:

- **Technical skills:** framework/library behavior, idioms, design choices,
  failure modes, and version-sensitive references.
- **Architecture skills:** principles, boundary reasoning, patterns, trade-offs,
  and design smells grounded in actual system constraints.
- **Contract skills:** externally observable semantics, compatibility risks,
  evolution strategies, and ways to verify consumers.
- **Review skills:** what to inspect, how to classify findings, and what
  evidence supports a conclusion.

Agent and project instructions define authorization, task lifecycle, context
loading, delegation, and review policy. Skills supply domain capability and
must not duplicate those agent-control instructions. Identity skills may
describe role capability but never grant permissions. Definition skills teach
technical or architectural knowledge without inventing project versions,
thresholds, dependencies, or commands. Contextual skills supply a focused
capability for a selected subject. Skills do not authorize filesystem or
external side effects.

Every registered skill is indexed below. Identity skills describe role
capabilities, definition skills teach technical or architectural expertise, and
contextual skills are selected for a specific task or invocation. Technology
definitions correspond to catalog choices and remain advisory: they do not
select technologies, grant permissions, or imply complete stack implementation.

| Skill | Classification | Use |
|---|---|---|
| `software-architecture` | identity | Applies software architecture principles, SOLID, modularity, dependency direction, and design-pattern tradeoffs to real systems. |
| `backend-development` | identity | Builds backend behavior by following a request through transport, application logic, and owned side effects without coupling rules to a framework. |
| `concept-testing` | identity | Runs a bounded read-only experiment when an approved task needs to test an uncertain concept without treating the result as production approval. |
| `context-review` | identity | Reviews maintained project context against verified final implementation state. |
| `database-gate` | identity | Evaluates persistence contracts, migrations, and data safety as a read-only gate. |
| `database-specialist` | identity | Implements approved storage work after identifying the selected data family and technology without inventing a loader or stack. |
| `design-gate` | identity | Performs a read-only visual and interaction review of an approved frontend surface. |
| `design-specialist` | identity | Develops approved visual direction and prototypes before frontend implementation. |
| `frontend-development` | identity | Implements maintainable web interfaces by connecting user actions, view state, and rendered behavior to existing application contracts. |
| `mcp-gate` | identity | Evaluates an approved MCP adapter as a read-only protocol gate while preserving shared engine boundaries. |
| `project-governance` | identity | Binds implementation to approved context, operator decisions, active-task scope, and explicit stop conditions when project work is planned or changed. |
| `qa-gate` | identity | Assesses whether observable behavior, failure handling, regressions, and test evidence support the stated quality claim. |
| `review-contract` | identity | Performs an independent read-only review when an approved changeset needs contract, scope, evidence, and risk assessment. |
| `security-gate` | identity | Evaluates security boundaries and adversarial risks as a read-only gate. |
| `backend-api-contracts` | definition | Maps an external API contract to backend request, application, and response types while preserving protocol semantics and internal ownership. |
| `backend-architecture` | definition | Reasons about backend ownership boundaries, request flow, consistency, and integration choices across transport, application, domain, and persistence. |
| `backend-validation-and-errors` | definition | Separates backend decoding, input validation, domain invariants, and operational failures, then maps them safely at the owning boundary. |
| `catalog-authoring` | definition | Defines reviewable, validated stack manifests and their supported project conventions. |
| `cli-cross-platform` | definition | Builds a predictable Harpia CLI that behaves consistently on supported operating systems. |
| `data-modeling` | definition | Models approved data ownership, lifecycle, relationships, and integrity without selecting an unapproved storage product. |
| `document-data-modeling` | definition | Document boundaries, embedding/reference tradeoffs, validation, index shape, and atomicity limits. |
| `fastmcp-development` | definition | Implements approved FastMCP tools as thin adapters over shared typed application requests. |
| `frontend-accessibility` | definition | Evaluates and improves whether people can perceive, understand, navigate, and operate web interfaces across input methods and assistive technologies. |
| `frontend-api-integration` | definition | Integrates browser interfaces with existing APIs while preserving wire semantics, request lifecycles, and meaningful user recovery. |
| `frontend-architecture` | definition | Reasons about frontend component boundaries, state ownership, navigation, and lifecycle from actual application change pressures. |
| `frontend-ssr-csr-hybrid` | definition | Analyzes how server/client execution boundaries affect frontend security, consistency, caching, and navigation. |
| `frontend-testing` | definition | Tests frontend behavior through user-visible states, interactions, and integration boundaries without coupling assertions to component internals. |
| `harness-adapters` | definition | Converts Harpia's canonical agent and skill content into harness-specific configuration without coupling the core engine to a harness. |
| `persistence-testing` | definition | Verifies persistence behavior against the real storage semantics that matter, using isolated data and explicit limits on test doubles. |
| `test-driven-development` | definition | Develops behavior in small test-first Red–Green–Refactor cycles, using tests that observe public outcomes rather than implementation details. |
| `testing-strategy` | definition | Selects test evidence by behavioral risk and boundary, and designs assertions that can distinguish correct behavior from plausible defects. |
| `relational-data-modeling` | definition | Relational ownership, normalization, keys, constraints, transactions, and query-driven indexes. |
| `safe-scaffolding` | definition | Plans and applies approved project files with previews, path validation, overwrite protection, and rollback evidence. |
| `schema-migrations` | definition | Plans bounded approved schema or data-shape evolution with compatibility and rollback reasoning. |
| `transactions-and-concurrency` | definition | Analyzes approved persistence changes for transaction boundaries, consistency, retries, and concurrency behavior. |
| `api-contract-change` | contextual | Evolves existing HTTP API contracts without surprising consumers; use for request, response, error, compatibility, versioning, or deprecation changes. |
| `api-service-development` | contextual | Guides task-scoped design and implementation of a new API service, distinct from changing an existing contract. |
| `background-worker-development` | contextual | Guides task-scoped implementation of a background worker's lifecycle and processing behavior. |
| `cli-application-development` | contextual | Guides task-scoped implementation of a project's command-line application interface. |
| `context-maintenance` | definition | Applies evidence-backed context updates, removes obsolete facts, and creates focused domain documents when selective reading warrants them. |
| `cross-family-review` | contextual | Coordinates independent read-only reviews across genuinely distinct available model families when the task explicitly selects review diversity. |
| `database-review` | contextual | Provides a repeatable persistence review procedure for approved data and schema changes. |
| `design-review` | contextual | Provides a repeatable visual and interaction review procedure for approved frontend work. |
| `mcp-review` | contextual | Reviews approved MCP protocol boundaries and thin adapters over typed requests without filesystem or permission authority. |
| `parallel-worktree-orchestration` | contextual | Plans isolated parallel worktrees when approved tasks have independent ownership, integration order, and verification boundaries. |
| `performance-investigation` | contextual | Guides task-scoped investigation of performance behavior without inventing budgets or thresholds. |
| `playwright-browser-testing` | contextual | Exercises frontend behavior in a real browser with Playwright, using stable user-facing locators, state-based waits, and isolated browser contexts. |
| `project-discovery` | contextual | Collect a concise structured brief before stack decisions. |
| `queue-processing` | contextual | Designs approved asynchronous job behavior with explicit delivery, retry, idempotency, and failure boundaries. |
| `schema-migration-change` | contextual | Implements an explicitly approved persistent schema or data-shape change with bounded migration evidence. |
| `security-review` | contextual | Performs an independent adversarial review of approved changes and trust boundaries without implementation authority. |
| `security-sensitive-change` | contextual | Implements and verifies an approved change crossing a security-sensitive trust boundary. |
| `task-authoring` | contextual | Turns approved work into a bounded, machine-searchable task record with explicit scope, lineage, verification, corrective cycles, and operator bypass events. |
| `verification` | contextual | Evaluates whether fresh, scoped evidence actually supports a software-quality claim, including what the evidence cannot establish. |
| `visual-regression-testing` | contextual | Detects unintended visual changes by comparing the same approved UI states under controlled viewport, data, and rendering conditions. |
| `java` | definition | Java release compatibility, type design, resource ownership, and exception semantics. |
| `spring-boot` | definition | Spring Boot configuration, auto-configuration, proxy/transaction boundaries, and managed dependency compatibility. |
| `jsp` | definition | Servlet JSP view composition, EL/JSTL, contextual escaping, and container compatibility. |
| `csharp` | definition | C# language/runtime compatibility, nullable analysis, async cancellation, and disposal. |
| `aspnet-core-mvc` | definition | MVC request binding, validation, middleware, antiforgery, authorization, and integration tests. |
| `razor` | definition | Razor view/component boundaries, output encoding, composition, and rendering states. |
| `python` | definition | Python package/interpreter compatibility, typing, iterators, context management, and async boundaries. |
| `django` | definition | Django request flow, QuerySet evaluation, migrations, constraints, CSRF, and transaction limits. |
| `django-templates` | definition | Django template inheritance, autoescape, context ownership, and rendered behavior. |
| `javascript` | definition | JavaScript runtime/module boundaries, promises/event loop, cancellation, and browser safety. |
| `express` | definition | Express middleware ordering, routing, async errors, proxy trust, and HTTP-boundary validation. |
| `php` | definition | PHP/Composer/SAPI compatibility, types, autoloading, parameterization, and contextual output safety. |
| `symfony` | definition | Symfony service-container lifetimes, HTTP boundaries, voters, events, and versioned deprecations. |
| `twig` | definition | Twig escaping strategy, macro/include scope, sandbox limits, and rendered-output verification. |
| `laravel` | definition | Laravel major compatibility, Eloquent query shape, authorization, transactions, and queue idempotency. |
| `blade` | definition | Blade escaping, component/slot contracts, CSRF, and rendered form behavior. |
| `server-rendered` | definition | Server HTML response contracts, progressive enhancement, caching variation, and full-page states. |
| `client-rendered` | definition | Browser-owned state, network lifecycle, safe DOM updates, accessibility, and runtime support. |
| `hybrid` | definition | Server/client execution and serialization, hydration consistency, cache semantics, and navigation tests. |
| `vanilla-web` | definition | Native HTML behavior, progressive enhancement, DOM safety, focus, and browser platform compatibility. |
| `react` | definition | React state ownership, keys, hooks/effects, boundaries, and stable-versus-experimental APIs. |
| `nextjs` | definition | App/Pages Router distinction, server/client boundaries, caching, mutations, and version-specific APIs. |
| `postgresql` | definition | PostgreSQL MVCC, constraints, query plans, row security, migrations, and major-version compatibility. |
| `sqlite` | definition | Embedded deployment semantics, foreign-key enforcement, WAL, busy handling, and file-based integration tests. |
| `mongodb` | definition | MongoDB document atomicity, index/query design, retry semantics, topology, and feature compatibility. |
| `mysql` | definition | MySQL engine/SQL-mode/charset contract, locking, DDL, isolation, and deadlock behavior. |
| `redis` | definition | Redis TTL/eviction, command atomicity, cache failure policy, lock safety, and persistence configuration. |

## Packaging and provenance

The registry contains exactly 82 schema-version-1 resources. The repository and installed/package roots must load the same registry and every registered `SKILL.md`; Wheel verification checks the packaged README, registry, and resources. The library is maintained content, not an external skill source mirror: external material may inform a bounded adaptation but must not be copied verbatim without an approved reference and adaptation.
