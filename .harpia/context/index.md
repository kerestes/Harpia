# Harpia context index

This index is the entrypoint for Harpia's project context. Read it first, then
read only the documents relevant to the current task. Context is factual,
concise, and maintained by the owner of each document; it is not a chronology.

## Core documents

| Document | Purpose | Owner |
|---|---|---|
| `current_state.md` | Compact, verified implementation state and limitations | Project maintainers |
| `architecture.md` | Runtime boundaries, ownership, and request flow | Architecture maintainers |
| `modules.md` | Responsibilities and stable entrypoints | Module maintainers |
| `decisions.md` | Approved decisions and unresolved questions | Operator/architect |
| `objectives.md` | Concise project/task objectives and risk areas for decision providers | Operator/architect |

Start with `current_state.md`, then follow the relevant core documents. Replace
stale current-state facts instead of appending activity history.

## Alert policy

Document sizes are governed by advisory alert lines, not hard rules. Crossing
a line obligates a documented semantic review — retain-because-coherent or
reorganize-by-domain-seam — never an automatic split. A coherent document
above its line is legitimate. Alert lines: this index ~100 lines; core
documents ~500 lines; domain documents ~300 lines; trail documents ~300
lines. Reorganization is always by domain seam with a recorded justification
(domain seam, access pattern, absorption check); state documents grow by
necessity (each addition replaces stale text or records a genuinely new
fact); `decisions.md` keeps only forward-impact decisions. The
context-reviewer runs this audit on every refresh; adjustments to these
lines belong in this section.

## Conditional domain documents

Create a focused document only for a substantial, stable domain that cannot be
kept clear in the core documents and benefits from selective reading. The
context-reviewer owns this routing decision during final context maintenance. It
may add a candidate to the catalog and create the document in the same pass
without separate per-document operator confirmation. It must report the path,
purpose, owner, creation condition, and evidence in its handoff.

## Context document catalog

The catalog guides selective context routing; it is not an initialization
manifest. Initialization creates only the five core documents marked **Core**.
The context-reviewer may create an optional document when its verified facts
are substantial, stable, distinct from existing owners, and useful to load only
for relevant work. Prefer updating an existing candidate over creating a
duplicate. Add new candidate entries together with their document. Keep task
history, speculative work, and details that fit clearly in an existing owner
out of optional context files.

| Path | Function | Creation condition | Status |
|---|---|---|---|
| `current_state.md` | Compact verified implementation state and limitations | Always; maintained as the current summary | Core |
| `architecture.md` | Runtime boundaries, ownership, and request flow | Always; record system structure and boundaries | Core |
| `modules.md` | Responsibilities and stable module entrypoints | Always; map implemented modules | Core |
| `decisions.md` | Approved decisions and unresolved questions | Always; record governing choices | Core |
| `objectives.md` | Concise project/task objectives and risk areas for decision providers | Always; record operator-confirmed objectives and risk areas | Core |
| `feature_map.md` | User-facing capabilities and navigation to their owners | When capabilities need a dedicated map beyond module ownership | Not created |
| `api.md` | API contracts, schemas, integration boundaries, and compatibility promises | When API facts are substantial and cross-cutting | Not created |
| `db.md` | Database schema, storage structures, and database operations | When a database has substantial stable facts | Not created |
| `data.md` | Data ownership, lifecycle, classification, and stewardship | When data responsibilities span modules or stores | Not created |
| `contracts.md` | Internal and external contracts, schemas, and compatibility promises | When contracts are substantial and cross-cutting | Not created |
| `integrations.md` | External services, harnesses, adapters, and integration constraints | When integrations have stable facts beyond architecture | Not created |
| `operations.md` | Deployment, runtime operation, recovery, and maintenance procedures | When operational practice is substantial and stable | Not created |
| `security.md` | Security boundaries, controls, threats, and trust assumptions | When security facts need focused treatment | Not created |
| `observability.md` | Logging behavior, diagnostic boundaries, and verified limitations (owner: application maintainers) | When logging and diagnostics have a stable cross-module contract | Created |
| `windows_portability.md` | Temporary planning record for operating-system decoupling and native Windows 11 support (owner: operator/architect) | While the `windows-portability` trail is active; transfer verified durable facts and remove this entry at trail closure | Created (temporary) |
| `testing.md` | Test strategy, test boundaries, and verified coverage | When testing facts exceed concise current state | Not created |
| `design.md` | Product or interaction design principles and decisions; current content is the CLI presentation standard (owner: CLI adapter maintainers) | When design guidance is substantial and maintained | Created |
| `configuration.md` | Configuration sources, defaults, and ownership | When configuration behavior needs focused documentation | Not created |
| `workflows.md` | Repeated contributor, release, or operational workflows | When workflows are stable and cross-cutting | Not created |
| `performance.md` | Performance characteristics, budgets, and measurement evidence | When performance requirements or evidence are substantial | Not created |
| `compatibility.md` | Supported environments, versions, and compatibility constraints | When compatibility promises require focused tracking | Not created |
| `migrations.md` | Data, schema, or configuration migration procedures and history | When migrations exist and need durable operational guidance | Not created |
| `glossary.md` | Shared domain terms, abbreviations, and definitions | When terminology is substantial or ambiguous across documents | Not created |
| `decisions_installation.md` | Forward-impact installation, lifecycle, harness-registration, onboarding, credential, and release decisions (owner: operator/architect) | Created by the 2026-12-30 domain split of `decisions.md`; load only for installation work | Created |
| `decisions_skills_agents.md` | Forward-impact skills, agents, libraries, catalog, stack-planning, and materialization/binding decisions (owner: operator/architect) | Created by the 2026-12-30 domain split of `decisions.md`; load only for library/catalog work | Created |
| `decisions_task_engine.md` | Forward-impact task-signing, gate-selection, finding-review, promotion, past-task-search, and worktree decisions (owner: operator/architect) | Created by the 2026-12-30 domain split of `decisions.md`; load only for task-engine work | Created |
| `installation.md` | Installation, lifecycle, harness-registration, credential-boundary, and update flow detail (owner: application maintainers) | Created by the 2026-12-30 domain split of `architecture.md`; load only for installer work | Created |
| `task_engine.md` | Task signing, gate selection, finding review/resume, promotion, past-task search, and worktree flow detail (owner: application maintainers) | Created by the 2026-12-30 domain split of `architecture.md`; load only for task-engine work | Created |
| `skills_agents.md` | Stack implementation, agent/skill materialization, reviewer-model resolution, decision, and catalog flow detail (owner: application maintainers) | Created by the 2026-12-30 domain split of `architecture.md`; load only for library/catalog work | Created |

## Routing and history

Read conditional documents only when their domain is relevant. Keep factual
context separate from approved decisions and from `.harpia/tasks/` history.
Task records describe work; future and backlog records do not authorize
implementation and are not substitutes for current state.

Read `observability.md` for the shared logging contract, setup boundaries, and
accepted logging-specific limitations. Read `design.md` for the CLI
presentation standard and the pinned FORCE_COLOR clamp contract.
Domain decisions and flow detail load selectively: `installation.md` /
`decisions_installation.md` for installer work, `task_engine.md` /
`decisions_task_engine.md` for task-engine work, and `skills_agents.md` /
`decisions_skills_agents.md` for library/catalog work.
Read `windows_portability.md` for the proposed two-block portability trail,
its evidence inventory, dependencies, and unresolved platform decisions.

## Source precedence and ownership

When sources conflict, prefer explicit operator decisions and active task
criteria, then repository implementation and focused tests, fresh verification,
existing context, and historical task records. Report unresolved conflicts
rather than guessing. Keep each document within its stated ownership and update
only verified facts.
