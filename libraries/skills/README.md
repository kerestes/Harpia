# Distributable skill library

These portable capabilities are versioned content installed into initialized
projects. Keep their frontmatter and guidance harness-neutral where
possible; harness adapters handle harness-specific configuration. The registry
at `registry.yml` is the authoritative allowlist and activation map.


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
contextual skills are selected for a specific context. Technology definitions
remain advisory resources and do not select or grant permissions.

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
| `frontend-development` | identity | Implements an approved frontend surface while preserving visual context, contracts, and user-visible states. |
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
| `document-data-modeling` | definition | Models approved document-oriented data shape, ownership, and consistency without selecting a database product. |
| `fastmcp-development` | definition | Implements approved FastMCP tools as thin adapters over shared typed application requests. |
| `frontend-accessibility` | definition | Verifies and improves an approved frontend surface when keyboard, semantic, visual, or non-pointer access is in scope. |
| `frontend-api-integration` | definition | Connects an approved frontend surface to an existing API contract with explicit request states and safe failures. |
| `frontend-architecture` | definition | Plans framework-neutral frontend structure, state ownership, and rendering boundaries for an approved surface. |
| `frontend-ssr-csr-hybrid` | definition | Reviews server, client, and hybrid rendering boundaries for an approved frontend surface without selecting an unapproved framework. |
| `frontend-testing` | definition | Tests frontend behavior through user-visible states, interactions, and integration boundaries without coupling assertions to component internals. |
| `harness-adapters` | definition | Converts Harpia's canonical agent and skill content into harness-specific configuration without coupling the core engine to a harness. |
| `persistence-testing` | definition | Verifies persistence behavior against the real storage semantics that matter, using isolated data and explicit limits on test doubles. |
| `test-driven-development` | definition | Develops behavior in small test-first Red–Green–Refactor cycles, using tests that observe public outcomes rather than implementation details. |
| `testing-strategy` | definition | Selects test evidence by behavioral risk and boundary, and designs assertions that can distinguish correct behavior from plausible defects. |
| `relational-data-modeling` | definition | Models approved relational entities, keys, constraints, and relationships without selecting a database product. |
| `safe-scaffolding` | definition | Plans and applies approved project files with previews, path validation, overwrite protection, and rollback evidence. |
| `schema-migrations` | definition | Plans bounded approved schema or data-shape evolution with compatibility and rollback reasoning. |
| `transactions-and-concurrency` | definition | Analyzes approved persistence changes for transaction boundaries, consistency, retries, and concurrency behavior. |
| `api-contract-change` | contextual | Evolves existing HTTP API contracts without surprising consumers; use for request, response, error, compatibility, versioning, or deprecation changes. |
| `context-maintenance` | contextual | Reconciles maintained project context with verified final implementation state after an approved change or review handoff. |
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
| `java` | definition | Java implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `jvm` | definition | Jvm implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `spring-boot` | definition | Spring Boot implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `jsp` | definition | Jsp implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `csharp` | definition | Csharp implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `dotnet` | definition | Dotnet implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `aspnet-core-mvc` | definition | ASP.NET Core MVC expertise for controllers, model binding, validation, Razor views, filters, middleware, security, async request handling, and MVC tests. |
| `razor` | definition | Razor implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `python` | definition | Python implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `cpython` | definition | Cpython implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `django` | definition | Django implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `django-templates` | definition | Django Templates implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `javascript` | definition | Javascript implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `nodejs` | definition | Nodejs implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `express` | definition | Express implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `php` | definition | Php implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `php-runtime` | definition | Php Runtime implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `symfony` | definition | Symfony implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `twig` | definition | Twig implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `laravel` | definition | Laravel implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `blade` | definition | Blade implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `server-rendered` | definition | Server Rendered implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `client-rendered` | definition | Client Rendered implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `hybrid` | definition | Hybrid implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `vanilla-web` | definition | Vanilla Web implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `react` | definition | React implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `nextjs` | definition | Nextjs implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `postgresql` | definition | Postgresql implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `sqlite` | definition | Sqlite implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `mongodb` | definition | Mongodb implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `mysql` | definition | Mysql implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |
| `redis` | definition | Redis implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries. |

## Packaging and provenance

The registry contains exactly 84 schema-version-1 resources. The repository and installed/package roots must load the same registry and every registered `SKILL.md`; Wheel verification checks the packaged README, registry, and resources. The library is maintained content, not an external skill source mirror: external material may inform a bounded adaptation but must not be copied verbatim without an approved reference and adaptation.
