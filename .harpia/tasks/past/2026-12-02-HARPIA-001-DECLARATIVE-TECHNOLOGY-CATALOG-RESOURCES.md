---
signature_version: 2
task_id: HARPIA-001-DECLARATIVE-TECHNOLOGY-CATALOG-RESOURCES
kind: continuation
status: deprecated
date: '2026-12-02'
module: legacy-archive
objective: Create the first English, versioned, declarative catalog resources for
  Harpia's future stack-discovery workflow. This stage produces YAML only. It must
  define the discovery question tree, supported technology vocabulary, natural language-to-runtime/framework
  relationships, frontend rendering modes, database roles, and future skill references
  without implementing catalog loading, MCP tools, decider calls, compatibility logic,
  or file writes.
scope_summary: declarative technology catalog resources
keywords:
- and
- calls
- catalog
- compatibility
- create
- database
- decider
- declarative
- define
- discovery
- english
- file
- first
- for
- framework
origin_task: .harpia/tasks/future/002-C-canonical-planner-and-init-integration.md
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-002-CORRECTIVE-DECLARATIVE-TECHNOLOGY-CATALOG-REPAIR.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: declarative technology catalog resources

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` on 2026-11-29
- Origin task: `.harpia/tasks/future/002-C-canonical-planner-and-init-integration.md`
- Replacement task: `.harpia/tasks/current.md` (corrective declarative catalog repair)

## Objective

Create the first English, versioned, declarative catalog resources for Harpia's
future stack-discovery workflow. This stage produces YAML only. It must define
the discovery question tree, supported technology vocabulary, natural
language-to-runtime/framework relationships, frontend rendering modes,
database roles, and future skill references without implementing catalog
loading, MCP tools, decider calls, compatibility logic, or file writes.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md` before
  acting.
- The current repository has no approved production stack catalog. These YAML
  files establish the initial vocabulary only; they do not authorize claims
  about generated production stacks.
- Backend languages for this stage are Java, C#, Python, JavaScript, and PHP.
- Backend language entries expose runtime metadata and nested framework entries:
  Java/JVM/Spring Boot, C#/.NET/ASP.NET Core MVC, Python/CPython/Django,
  JavaScript/Node.js/Express, and PHP/PHP runtime/Symfony or Laravel.
- Frontend is a separate decision layer. It includes the `server-rendered`
  rendering mode, `client-rendered`, and `hybrid`; client/hybrid frontend
  technologies are Vanilla Web, React, and Next.js.
- Server-rendered capability is declared under backend frameworks and is not
  automatically selected merely because a language was selected. JSP,
  Razor, Django templates, Twig, and Blade may be declared as renderer
  references where approved by the resource content. A concrete Node.js view
  engine is not to be invented in this stage.
- Databases are independent of project domain and frontend choices:
  PostgreSQL, SQLite, MongoDB, and MySQL are primary data-store entries.
  Redis is an auxiliary store for cache, sessions, or queues and must not be
  represented as the default primary database.
- There is no `combinations.yml` and no precomputed domain-to-stack mapping.
  Later proposals are assembled by application code from these resources.
- Skill references are identifiers only. This stage does not create, load, or
  validate skill files.
- The operator requested a stage gate: after the YAML implementer completes,
  the architect performs structural inspection and stops for operator
  evaluation. Reviewers, optional gates, context handoff, and promotion are
  not launched in this stage unless the operator authorizes continuation.

## Scope and non-goals

### Included

- `questions.yml` with a deterministic, ordered, declarative question tree.
- Precise choice labels and descriptions for project facts, avoiding ambiguous
  terms such as `mixed`.
- Declarative affinity-question definitions for backend languages, backend
  frameworks, frontend technologies, and databases.
- `technologies.yml` with:
  - backend language entries and implicit runtime metadata;
  - framework entries nested under their backend language;
  - frontend modes and technologies;
  - server-rendering capability and approved renderer references;
  - primary database entries and roles;
  - Redis auxiliary-store roles;
  - per-language, per-runtime, per-framework, frontend, and database skill
    reference identifiers.
- YAML comments only when they clarify the declarative contract.

### Excluded

- Python, MCP, decider, catalog loader, or catalog model changes.
- `combinations.yml`, generated stack combinations, or domain-to-database
  mappings.
- Adding Angular, MariaDB, a Node.js view engine, or any technology not listed
  in the approved decisions above.
- Compatibility evaluation between a selected language, framework, frontend,
  and database.
- Ollaya calls, confidence thresholds, score interpretation, or boolean
  conversion.
- Skill files, agent files, templates, scaffolding, or project writes.
- Changes to `pyproject.toml` package-data declarations.
- Changes to `.harpia/context/**`, application tests, or runtime behavior.

## Permitted files

- `catalog/stacks/questions.yml`
- `catalog/stacks/technologies.yml`

No other files may be created or modified.

## Acceptance criteria

- [ ] Both YAML files are written in English and declare `schema_version: 1`.
- [ ] YAML identifiers are stable, lowercase, and unique within their
      respective namespace.
- [ ] The question tree orders project facts before technology affinity.
- [ ] Choice options use precise descriptions that distinguish relational SQL,
      document-oriented, embedded persistence, asynchronous processing, and
      rendering modes.
- [ ] Backend language, runtime, and framework are represented as nested
      declarative levels without presenting runtime as a separate user-facing
      language choice.
- [ ] JavaScript is displayed as `JavaScript (Node.js)` while retaining
      separate language and runtime identifiers.
- [ ] Java, C#, Python, JavaScript, and PHP are represented with their approved
      framework entries.
- [ ] Frontend is a separate layer containing `server-rendered`,
      `client-rendered`, and `hybrid` modes.
- [ ] Vanilla Web, React, and Next.js are represented as frontend technologies.
- [ ] Server-rendering capability is declared under backend framework metadata
      and is not inferred from backend language alone.
- [ ] PostgreSQL, SQLite, MongoDB, and MySQL are represented as primary
      database choices.
- [ ] Redis is represented only as an auxiliary store with cache, session, or
      queue roles.
- [ ] No YAML section precomputes complete stack combinations.
- [ ] No entry maps `ecommerce`, `erp`, or another domain directly to a
      database or framework.
- [ ] Skill references exist at the language, runtime, framework, frontend, and
      database levels as identifiers only.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run python - <<'PY' ... PY` — parse both YAML files with PyYAML and
  validate required top-level sections, schema versions, unique identifiers,
  declared parent references, and the absence of a combinations section.
- `git diff --check` — exit code 0.
- `git status --short` — only the two permitted YAML files and this active task
  file are changed.

The implementer must not run or claim application behavior tests for this
YAML-only stage.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: not launched; stage-gated by explicit operator
  instruction after YAML implementation
- Optional gates selected by the operator: none for this stage
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred until the operator evaluates this stage and
  authorizes continuation.

## Worktree plan

Not parallelized. The implementer owns only
`catalog/stacks/questions.yml` and `catalog/stacks/technologies.yml`.
The architect owns `.harpia/tasks/current.md` and the structural verification.
After implementation and structural verification, stop for operator evaluation.

## Risks and open decisions

- The YAML schema is being established before its Python models and loader; the
  later implementation task must preserve these namespaces or obtain a new
  operator decision.
- The concrete Node.js server-side view engine remains intentionally unresolved.
- The exact future skill file locations and metadata schemas remain unresolved;
  current references must remain identifiers, not paths.
- Package-data inclusion for the new YAML resources is deferred to the later
  catalog loader/resource task.
- Server-rendered, client-rendered, and hybrid are declarative frontend modes;
  final compatibility is intentionally outside this stage.
- The operator's stage-gate instruction skips independent review, optional
  gates, context handoff, and promotion after implementation until a later
  decision. This is an explicit process override, not evidence of review.

## Completion evidence

The `python-implementer` completed the YAML-only stage and reported:

- `catalog/stacks/questions.yml` parsed successfully with PyYAML.
- `catalog/stacks/technologies.yml` parsed successfully with PyYAML.
- No application behavior tests were run.

Architect structural verification:

- `uv run python - <<'PY' ... PY` — exit code 0; both YAML files parsed,
  `schema_version: 1` was present, identifiers and orders checked by the
  structural script, frontend references resolved, and no `combinations`
  section was present.
- `git diff --check` — exit code 0. Because the YAML files are untracked,
  this command does not inspect their content; the architect separately ran
  trailing-whitespace and final-newline checks, which passed.
- `git status --short` — only the two permitted YAML files were untracked.
- An initial combined shell verification emitted a `printf` option warning;
  the affected command was rerun separately and passed. This warning did not
  come from the YAML files.

The stage gate is now active. No reviewer, optional gate, context handoff, or
promotion was launched. The application suite, Ruff, mypy, wheel build, and
runtime behavior were not run because this task is YAML-only.

## Deviation report and operator disposition

No independent review has been launched. The architect found the following
confirmed deviations during the requested structural inspection.

### High

- **CATALOG-YAML-HIGH-001**
  - Source: architect inspection.
  - File and line: `catalog/stacks/questions.yml:42-47`;
    `catalog/stacks/technologies.yml:4-101`.
  - Violated criterion: framework questions must resolve frameworks nested
    under the selected backend language.
  - Evidence: the question uses `options_source: backend_frameworks`, but the
    technology YAML has no `backend_frameworks` collection; frameworks exist
    only below each `backend_languages` entry.
  - Cause: the question source was authored as a global collection instead of
    a language-dependent source.
  - Impact: a future loader cannot implement the approved language-to-framework
    nesting from these references.
  - Potential solution: reference the selected language's nested frameworks
    and define the dependent question semantics.
  - Disposition: pending operator evaluation; no correction authorized.

- **CATALOG-YAML-HIGH-002**
  - Source: architect inspection.
  - File and line: `catalog/stacks/questions.yml:36-75`.
  - Violated criterion: technology affinity questions must declare the
    approved score-based response and preserve multiple candidates.
  - Evidence: `backend_language`, `backend_framework`, and `primary_database`
    are marked `technology_affinity` but omit a response type and use
    `selection: single`.
  - Cause: the YAML does not encode the agreed distinction between factual
    choices and independent technology affinity scores.
  - Impact: a future decider cannot know whether to issue `choice`, `score`,
    or binary-choice requests and may incorrectly force one technology.
  - Potential solution: declare score response semantics and use the
    language-dependent framework source without preselecting one candidate.
  - Disposition: pending operator evaluation; no correction authorized.

- **CATALOG-YAML-HIGH-003**
  - Source: architect inspection.
  - File and line: `catalog/stacks/questions.yml:5-35`.
  - Violated criterion: the discovery sequence must begin with domain and
    interface facts before backend technology affinity.
  - Evidence: the file begins with `application_shape` and
    `processing_profile`; it has no explicit domain question or interface
    question before `backend_language`.
  - Cause: the initial question tree used broad application categories rather
    than the approved domain/interface sequence.
  - Impact: the decider lacks the approved project context needed before
    evaluating backend and frontend technologies.
  - Potential solution: add precise domain and interface facts before
    processing and technology-affinity questions.
  - Disposition: pending operator evaluation; no correction authorized.

### Medium

- **CATALOG-YAML-MEDIUM-001**
  - Source: architect inspection.
  - File and line: `catalog/stacks/questions.yml:77-85`;
    `catalog/stacks/technologies.yml:145-158`.
  - Violated criterion: question choice identifiers must match technology
    category identifiers.
  - Evidence: the question uses `document_database` and
    `embedded_database`, while the technology catalog uses
    `document_oriented` and `embedded_persistence`.
  - Cause: independently authored vocabulary values were not aligned.
  - Impact: future catalog lookup cannot reliably map selected data semantics
    to database entries.
  - Potential solution: choose one canonical identifier per data category and
    use it in both files.
  - Disposition: pending operator evaluation; no correction authorized.

- **CATALOG-YAML-MEDIUM-002**
  - Source: architect inspection.
  - File and line: `catalog/stacks/questions.yml:48-63`;
    `catalog/stacks/technologies.yml:103-125`.
  - Violated criterion: frontend rendering mode references must use stable
    identifiers shared by the question tree and technology catalog.
  - Evidence: questions use `server_rendered`, `client_rendered`, and
    `hybrid`; technology entries use `server-rendered`, `client-rendered`,
    and `hybrid`.
  - Cause: inconsistent underscore and hyphen naming.
  - Impact: server-rendered and client-rendered branches can fail to resolve.
  - Potential solution: normalize the identifiers in both YAML files.
  - Disposition: pending operator evaluation; no correction authorized.

- **CATALOG-YAML-MEDIUM-003**
  - Source: architect inspection.
  - File and line: `catalog/stacks/technologies.yml:68-75`.
  - Violated criterion: server-side rendering must be available as an explicit
    frontend mode for supported Node.js backend paths.
  - Evidence: Express declares `server_rendering.supported: false`.
  - Cause: the unresolved Node.js view-engine decision was represented as a
    disabled capability rather than an unresolved renderer reference.
  - Impact: the declarative catalog contradicts the approved requirement that
    server-rendered frontend is possible for Node.js.
  - Potential solution: declare the mode as supported while leaving the
    concrete renderer unresolved, or obtain a separate decision to exclude
    Node.js server rendering.
  - Disposition: pending operator evaluation; no correction authorized.

The operator's explicit stage gate remains in force: stop after this report
and await evaluation. This task was not corrected, reviewed, or promoted.

## Corrective disposition

On 2026-11-29 the operator requested correction and accepted the following
findings for the replacement task:

- `CATALOG-YAML-HIGH-001`
- `CATALOG-YAML-HIGH-002`
- `CATALOG-YAML-HIGH-003`
- `CATALOG-YAML-MEDIUM-001`
- `CATALOG-YAML-MEDIUM-002`
- `CATALOG-YAML-MEDIUM-003`

The replacement task is correction-only and must preserve the original YAML
scope. No application behavior, catalog loader, MCP, skill, or context work is
authorized by this deprecation.
