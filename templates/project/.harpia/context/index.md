# Project context index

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

Start with `current_state.md`, then follow the relevant core documents. Replace
stale current-state facts instead of appending activity history.

## Conditional domain documents

Create a focused document only for a substantial, stable domain that cannot be
kept clear in the core documents. The authoritative candidate catalog below
contains the path, function, creation condition, and status for each candidate.
A new candidate must be proposed with its path, purpose, owner, and evidence and
requires explicit operator confirmation before creation.

## Context document catalog

The catalog is a planning aid, not a manifest. Initialization creates only the
five core documents marked **Core**; it does not create optional candidates.
Each candidate must contain substantial, stable, verified facts that do not fit
clearly in an existing document. Propose a candidate before creating it and
obtain explicit operator confirmation.

| Path | Function | Creation condition | Status |
|---|---|---|---|
| `current_state.md` | Compact verified implementation state and limitations | Always; maintained as the current summary | Core |
| `architecture.md` | Runtime boundaries, ownership, and request flow | Always; record system structure and boundaries | Core |
| `modules.md` | Responsibilities and stable module entrypoints | Always; map implemented modules | Core |
| `decisions.md` | Approved decisions and unresolved questions | Always; record governing choices | Core |
| `feature_map.md` | User-facing capabilities and navigation to their owners | When capabilities need a dedicated map beyond module ownership | Not created |
| `api.md` | API contracts, schemas, integration boundaries, and compatibility promises | When API facts are substantial and cross-cutting | Not created |
| `db.md` | Database schema, storage structures, and database operations | When a database has substantial stable facts | Not created |
| `data.md` | Data ownership, lifecycle, classification, and stewardship | When data responsibilities span modules or stores | Not created |
| `contracts.md` | Internal and external contracts, schemas, and compatibility promises | When contracts are substantial and cross-cutting | Not created |
| `integrations.md` | External services, harnesses, adapters, and integration constraints | When integrations have stable facts beyond architecture | Not created |
| `operations.md` | Deployment, runtime operation, recovery, and maintenance procedures | When operational practice is substantial and stable | Not created |
| `security.md` | Security boundaries, controls, threats, and trust assumptions | When security facts need focused treatment | Not created |
| `observability.md` | Logs, metrics, traces, diagnostics, and alerting | When observability has a stable dedicated design | Not created |
| `testing.md` | Test strategy, test boundaries, and verified coverage | When testing facts exceed concise current state | Not created |
| `design.md` | Product or interaction design principles and decisions | When design guidance is substantial and maintained | Not created |
| `configuration.md` | Configuration sources, defaults, and ownership | When configuration behavior needs focused documentation | Not created |
| `workflows.md` | Repeated contributor, release, or operational workflows | When workflows are stable and cross-cutting | Not created |
| `performance.md` | Performance characteristics, budgets, and measurement evidence | When performance requirements or evidence are substantial | Not created |
| `compatibility.md` | Supported environments, versions, and compatibility constraints | When compatibility promises require focused tracking | Not created |
| `migrations.md` | Data, schema, or configuration migration procedures and history | When migrations exist and need durable operational guidance | Not created |
| `glossary.md` | Shared domain terms, abbreviations, and definitions | When terminology is substantial or ambiguous across documents | Not created |

## Routing and history

Read conditional documents only when their domain is relevant. Keep factual
context separate from approved decisions and from `.harpia/tasks/` history.
Task records describe work; future and backlog records do not authorize
implementation and are not substitutes for current state.

## Source precedence and ownership

When sources conflict, prefer explicit operator decisions and active task
criteria, then repository implementation and focused tests, fresh verification,
existing context, and historical task records. Report unresolved conflicts
rather than guessing. Keep each document within its stated ownership and update
only verified facts.
