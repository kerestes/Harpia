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
| `solution-exploration` | identity | Compares solution alternatives A/B/C under criteria fixed before testing with equal inputs and budgets, returning evidence and a recommendation without implementing. |
| `visual-exploration` | identity | Explores rendered screen alternatives with disposable prototypes on identical content and viewports, returning comparison evidence and an exploratory recommendation. |
| `context-review` | identity | Audits maintained project context against verified repository state and proposes precise updates before maintenance. |
| `database-review` | identity | Reviews database tasks for data integrity, migration safety, concurrency, and evidence quality. |
| `design-review` | identity | Evaluates interface hierarchy, interaction clarity, responsive behavior, accessibility, and evidence. |
| `design-specialist` | identity | Develops coherent visual direction and interaction systems grounded in content, user decisions, and accessibility. |
| `frontend-development` | identity | Implements maintainable web interfaces by connecting user actions, view state, and rendered behavior to existing application contracts. |
| `mcp-review` | identity | Reviews MCP schemas, adapter translation, protocol results, errors, transport behavior, and side-effect claims. |
| `project-governance` | identity | Binds implementation to approved context, operator decisions, active-task scope, and explicit stop conditions when project work is planned or changed. |
| `qa-gate` | identity | Assesses whether observable behavior, failure handling, regressions, and test evidence support the stated quality claim. |
| `review-contract` | identity | Evaluates change claims against observable contracts, affected paths, consumer impact, and evidence. |
| `security-review` | identity | Analyzes trust boundaries, attacker-controlled data, exploit paths, security invariants, and evidence. |
| `backend-api-contracts` | definition | Maps an external API contract to backend request, application, and response types while preserving protocol semantics and internal ownership. |
| `backend-architecture` | definition | Reasons about backend ownership boundaries, request flow, consistency, and integration choices across transport, application, domain, and persistence. |
| `backend-validation-and-errors` | definition | Separates backend decoding, input validation, domain invariants, and operational failures, then maps them safely at the owning boundary. |
| `cli-cross-platform` | definition | Designs and verifies CLI behavior across explicitly supported operating systems without assuming a particular shell, filesystem, or platform configuration. |
| `document-data-modeling` | definition | Document boundaries, embedding/reference tradeoffs, validation, index shape, and atomicity limits. |
| `frontend-accessibility` | definition | Evaluates and improves whether people can perceive, understand, navigate, and operate web interfaces across input methods and assistive technologies. |
| `frontend-api-integration` | definition | Integrates browser interfaces with existing APIs while preserving wire semantics, request lifecycles, and meaningful user recovery. |
| `frontend-architecture` | definition | Reasons about frontend component boundaries, state ownership, navigation, and lifecycle from actual application change pressures. |
| `frontend-ssr-csr-hybrid` | definition | Analyzes how server/client execution boundaries affect frontend security, consistency, caching, and navigation. |
| `frontend-testing` | definition | Tests frontend behavior through user-visible states, interactions, and integration boundaries without coupling assertions to component internals. |
| `persistence-testing` | definition | Verifies persistence behavior against the real storage semantics that matter, using isolated data and explicit limits on test doubles. |
| `test-driven-development` | definition | Develops behavior in small test-first Red–Green–Refactor cycles, using tests that observe public outcomes rather than implementation details. |
| `testing-strategy` | definition | Selects test evidence by behavioral risk and boundary, and designs assertions that can distinguish correct behavior from plausible defects. |
| `relational-data-modeling` | definition | Relational ownership, normalization, keys, constraints, transactions, and query-driven indexes. |
| `safe-scaffolding` | definition | Plans and applies bounded generated-file changes with deterministic previews, path containment, conflict handling, overwrite protection, and recoverable writes. |
| `api-contract-change` | contextual | Evolves existing HTTP API contracts without surprising consumers; use for request, response, error, compatibility, versioning, or deprecation changes. |
| `api-service-development` | contextual | Designs and implements a new API service, from its externally observable contract through application boundaries, operational behavior, and verification. |
| `background-worker-development` | contextual | Designs and implements background worker processes, including job execution, concurrency, health, recovery, and graceful lifecycle management. |
| `cli-application-development` | contextual | Designs command-line applications with coherent command structure, predictable input/output, explicit side effects, and testable application boundaries. |
| `context-maintenance` | definition | Maintains verified project context by updating facts, removing stale content, and organizing focused domain documents. |
| `fastmcp-development` | contextual | Builds FastMCP adapters that translate validated MCP inputs to shared typed application operations. |
| `parallel-worktree-orchestration` | contextual | Plans isolated parallel worktrees when approved tasks have independent ownership, integration order, and verification boundaries. |
| `performance-investigation` | contextual | Investigates observed performance behavior through repeatable workload measurements, bottleneck evidence, and correctness-preserving experiments without inventing budgets. |
| `playwright-browser-testing` | contextual | Exercises frontend behavior in a real browser with Playwright, using stable user-facing locators, state-based waits, and isolated browser contexts. |
| `angular-ssr` | contextual | Configures Angular server-side and hybrid rendering, from server entry and per-route modes through hydration, transfer state, caching, and deployment verification. |
| `vue-ssr` | contextual | Configures and operates Vue server-side and hybrid rendering, from per-request app creation and streaming render through hydration, serialized state, caching, deployment, and production verification. |
| `project-discovery` | definition | Collect a concise structured brief before stack decisions. |
| `queue-processing` | contextual | Designs asynchronous job delivery and processing semantics, including acknowledgement, idempotency, retry, ordering, and terminal failure handling. |
| `schema-migration-change` | contextual | Teaches how to evolve application mappings and persisted data together without breaking readers, writers, or domain meaning. |
| `schema-migrations` | definition | Teaches schema-evolution strategies, migration failure modes, compatibility, backfills, DDL costs, and recovery. |
| `security-sensitive-change` | contextual | Implements security-sensitive behavior by translating trust-boundary risks into concrete controls, failure behavior, and boundary-level verification. |
| `task-authoring` | contextual | Turns approved work into a bounded, machine-searchable task record with explicit scope, lineage, verification, corrective cycles, and operator bypass events. |
| `transactions-and-concurrency` | definition | Teaches invariant-centered transaction design, isolation anomalies, locking, conflict handling, retries, and cross-system consistency. |
| `verification` | contextual | Evaluates whether fresh, scoped evidence actually supports a software-quality claim, including what the evidence cannot establish. |
| `visual-regression-testing` | contextual | Detects unintended visual changes by comparing the same approved UI states under controlled viewport, data, and rendering conditions. |
| `java` | definition | Java release compatibility, type design, resource ownership, and exception semantics. |
| `kotlin` | definition | Kotlin/JVM null safety, Java platform types, coroutine structured concurrency, and final/open interop effects. |
| `go` | definition | Go toolchain and module versions, goroutine and channel ownership, consumer-side interfaces, error wrapping, and stdlib HTTP boundaries. |
| `rust` | definition | Rust edition, toolchain, and MSRV pinning, ownership and borrowing, traits and generics, error and async ownership boundaries, and unsafe safety contracts. |
| `spring-boot` | definition | Spring Boot configuration, auto-configuration, proxy/transaction boundaries, and managed dependency compatibility. |
| `ktor` | definition | Ktor module/plugin composition, coroutine handler lifecycle, engine choice, and pipeline-aware verification. |
| `jsp` | definition | Servlet JSP view composition, EL/JSTL, contextual escaping, and container compatibility. |
| `csharp` | definition | C# language/runtime compatibility, nullable analysis, async cancellation, and disposal. |
| `aspnet-core-mvc` | definition | MVC request binding, validation, middleware, antiforgery, authorization, and integration tests. |
| `razor` | definition | Razor view/component boundaries, output encoding, composition, and rendering states. |
| `python` | definition | Python package/interpreter compatibility, typing, iterators, context management, and async boundaries. |
| `django` | definition | Django request flow, QuerySet evaluation, migrations, constraints, CSRF, and transaction limits. |
| `fastapi` | definition | FastAPI routing and dependency ownership, Pydantic transport contracts, ASGI boundaries, and HTTP-level verification. |
| `axum` | definition | Axum routing and extractors, Tower layer composition, State ownership, IntoResponse error mapping, and router-level HTTP verification. |
| `django-templates` | definition | Django template inheritance, autoescape, context ownership, and rendered behavior. |
| `javascript` | definition | JavaScript runtime/module boundaries, promises/event loop, cancellation, and browser safety. |
| `typescript` | definition | TypeScript strictness and configuration, erased types at runtime boundaries, and declaration alignment. |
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
| `angular` | definition | Angular major-version compatibility, standalone components and signals, forms and HTTP by era, and strict templates. |
| `vue` | definition | Vue major and build-tool compatibility, Composition API and `<script setup>` ownership, typed props and emits, and single-file-component boundaries. |
| `postgresql` | definition | PostgreSQL MVCC, constraints, query plans, row security, migrations, and major-version compatibility. |
| `sqlite` | definition | Embedded deployment semantics, foreign-key enforcement, WAL, busy handling, and file-based integration tests. |
| `mongodb` | definition | MongoDB document atomicity, index/query design, retry semantics, topology, and feature compatibility. |
| `mysql` | definition | MySQL engine/SQL-mode/charset contract, locking, DDL, isolation, and deadlock behavior. |
| `redis` | definition | Redis TTL/eviction, command atomicity, cache failure policy, lock safety, and persistence configuration. |

## Packaging and provenance

The registry contains exactly 86 schema-version-2 resources. The repository and installed/package roots must load the same registry and every registered `SKILL.md`; Wheel verification checks the packaged README, registry, and resources. The library is maintained content, not an external skill source mirror: external material may inform a bounded adaptation but must not be copied verbatim without an approved reference and adaptation.
