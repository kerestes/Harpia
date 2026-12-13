---
signature_version: 2
task_id: HARPIA-006-CATALOG-DECIDER-MCP-CUMULATIVE
kind: corrective
status: promoted
date: '2026-12-02'
module: legacy-archive
objective: Represent explicit absence of a primary database and explicit absence of
  an auxiliary store in the declarative catalog. Preserve the distinction between
  an intentional `none` decision and an unresolved `unknown` decision.
scope_summary: explicit no-database selection options
keywords:
- a
- absence
- an
- and
- auxiliary
- between
- catalog
- database
- decision
- declarative
- distinction
- explicit
- in
- intentional
- 'no'
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-005-TYPED-CATALOG-BOUNDARY.md
replacement_task: null
accepted_findings:
- catalog-yaml-high-007
- catalog-yaml-medium-007
result_summary: null
verification_summary: null
source_path: null
---
# Task: explicit no-database selection options

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: operator approved the catalog boundary and requested this
  correction on 2026-11-29
- Origin task: `.harpia/tasks/past/005-typed-catalog-boundary.md`
- Replacement task: none

## Objective

Represent explicit absence of a primary database and explicit absence of an
auxiliary store in the declarative catalog. Preserve the distinction between
an intentional `none` decision and an unresolved `unknown` decision.

## Accepted findings in scope

- **CATALOG-YAML-HIGH-007**: the primary database tree has no explicit
  no-database branch, so a project cannot intentionally choose no primary
  database without confusing that choice with unknown persistence.
- **CATALOG-YAML-MEDIUM-007**: the auxiliary-store question has a static
  `none` option, but its `options_source` returns catalog auxiliary entries
  and can omit that choice.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and the origin task before acting.
- `relational_sql` remains a data-model category and opens PostgreSQL, SQLite,
  or MySQL candidates.
- `document_oriented` remains a single-option branch that may auto-select
  MongoDB.
- `no-primary-database` is an explicit selection sentinel, not a database
  technology and not a complete stack combination.
- `no-auxiliary-store` is an explicit auxiliary selection sentinel, not Redis
  and not a skill-bearing technology.
- `unknown` remains a separate unresolved answer.
- Sentinel options have no database/framework skill references.
- No combinations, domain-to-database mapping, or compatibility evaluation is
  introduced.
- The operator's stage gate remains active: after focused implementation and
  verification, stop for operator evaluation. Independent reviewers, optional
  gates, context handoff, and promotion are deferred.

## Scope and non-goals

### Included

- Add the no-primary-database branch to the approved YAML resources.
- Add the no-auxiliary-store catalog option.
- Add explicit selection-kind metadata needed to distinguish real stores from
  sentinel options.
- Update typed models and loader validation for empty/no-selection branches.
- Update focused catalog tests.

### Excluded

- New real databases, frameworks, runtimes, or skills.
- `decide_stack`, Ollaya, MCP, or compatibility logic.
- Stack combinations or domain inference.
- Filesystem writes, scaffolding, templates, context, or agents.
- Changes outside the permitted files.

## Permitted files

- `catalog/stacks/questions.yml`
- `catalog/stacks/technologies.yml`
- `src/harpia/catalog/models.py`
- `src/harpia/catalog/loader.py`
- `src/harpia/catalog/__init__.py` only when required
- `tests/test_catalog_loader.py`
- `tests/test_catalog_resources.py`

## Acceptance criteria

- [ ] `primary_database_model` offers an explicit
      `no_primary_database` option.
- [ ] The technology catalog represents `no-primary-database` as a
      non-technology selection sentinel with no skill reference.
- [ ] The no-primary-database branch has no concrete database candidates and
      is explicitly auto-selectable as a no-selection outcome.
- [ ] `unknown` remains distinct from `no_primary_database`.
- [ ] `relational_sql` still exposes PostgreSQL, SQLite, and MySQL.
- [ ] `document_oriented` still auto-selects MongoDB as its only concrete
      database.
- [ ] The auxiliary catalog contains `no-auxiliary-store` and Redis as
      distinct options.
- [ ] The auxiliary question resolves `no-auxiliary-store` through its
      catalog source rather than relying on an ignored static `none` choice.
- [ ] The no-auxiliary sentinel has no skill reference and Redis retains its
      cache, session, and queue roles.
- [ ] Loader and tests distinguish sentinel options from real stores without
      generating combinations.
- [ ] Existing aliases, framework branches, frontend modes, and skill
      references remain intact.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run pytest tests/test_catalog_resources.py tests/test_catalog_loader.py`
  — focused tests pass.
- `uv run ruff check src/harpia/catalog tests/test_catalog_resources.py
  tests/test_catalog_loader.py` — exit code 0.
- `uv run mypy` — exit code 0.
- `git diff --check` — exit code 0.
- Manual architect inspection confirms `none` and `unknown` are distinct and
  no real technology scope was expanded.

No full application suite, wheel build, Ollaya call, MCP test, or independent
review is required for this focused correction unless a regression is found.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator's staged workflow
- Optional gates selected by the operator: none
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred until operator evaluation.

## Worktree plan

Not parallelized. The implementer owns only the permitted YAML, catalog model,
loader, and focused test files. The architect performs focused verification
and reports the implementation before stopping for operator evaluation.

## Risks and open decisions

- The future decider must treat an auto-selected sentinel as an explicit
  no-selection result, not as an empty candidate failure.
- The future MCP result schema must distinguish `none` from `unknown`.
- Skill resolution must not attempt to load a skill for sentinel options.
- The operator's stage gate skips independent review, optional gates, context
  handoff, and promotion until a later explicit decision.

## Completion evidence

The `python-implementer` added explicit database and auxiliary-store
selection sentinels, typed `selection_kind` metadata, loader validation, and
focused tests.

Architect verification:

- `uv run pytest tests/test_catalog_resources.py tests/test_catalog_loader.py`
  — 7 passed in 0.45s.
- `uv run ruff check src/harpia/catalog tests/test_catalog_resources.py
  tests/test_catalog_loader.py` — passed.
- `uv run mypy` — passed with no issues in 45 source files.
- `git diff --check` — exit code 0.
- Manual inspection confirmed:
  - `no-primary-database` has no concrete database, no skill, and explicit
    auto-selection;
  - `unknown` remains a distinct unresolved data-model value;
  - relational SQL still resolves to PostgreSQL, SQLite, and MySQL;
  - document-oriented still resolves to MongoDB;
  - `no-auxiliary-store` is returned from the catalog source alongside Redis;
  - Redis retains cache, session, and queue roles;
  - no combinations or new real technologies were introduced.

No full application suite, wheel build, Ollaya call, MCP test, independent
review, optional gate, or context handoff was run under the focused stage
gate. The correction is decision-pending for operator review.

## Deviation report and operator disposition

No independent review has been launched. To be filled after focused
verification and operator evaluation.

## Operator override: cumulative staged task

On 2026-11-29 the operator explicitly overrode the normal archive-and-promote
boundary between implementation stages. This task must remain the single
active cumulative task until the operator authorizes final review and
promotion.

- Earlier stage evidence and dispositions remain immutable and are not
  rewritten.
- New stages are appended below with their own scope, whitelist, acceptance
  criteria, and evidence.
- The final reviewers must inspect the complete cumulative task, complete
  changeset, all stage evidence, and all approved deviations together.
- No stage is described as promoted before the final cumulative review.
- Independent reviewers, optional gates, and context handoff remain deferred
  until the operator requests the final cumulative review.

## Appended stage 2: typed Ollaya client and sequential decision executor

### Objective

Implement the configured Ollaya `/api/decide` adapter and a reusable,
sequential typed-question executor that consumes the approved catalog without
implementing `decide_stack`, MCP tools, compatibility evaluation, or stack
combinations.

### Included

- Typed Ollaya request and response models for `choice`, `score`, and `noul`.
- HTTP status, model identity, answer shape, probability, duration, and
  `state_truncated` validation.
- Configuration-driven endpoint, model, and timeout handling.
- Sequential state construction from the original project description and
  structured prior answers.
- Catalog question rendering with precise option descriptions and explicit
  contextual sources.
- Preservation of `noul` as a numeric value without boolean conversion or
  invented thresholds.
- Deterministic fake-client tests for valid, malformed, truncated, unknown,
  and ambiguous decision results.

### Excluded

- `decide_stack` engine request/result/use case.
- MCP adapter or tool registration.
- Project-origin resolution.
- Filesystem writes, scaffolding, compatibility decisions, stack combinations,
  skill loading, or agent generation.
- Live Ollaya calls in the standard test suite.

### Stage 2 permitted files

- `src/harpia/decider/ollaya_client.py`
- `src/harpia/decider/service.py`
- `src/harpia/decider/sequential.py`
- `src/harpia/decider/__init__.py` only when required
- `tests/test_decider.py`
- `tests/test_ollaya_decider.py`

No other application files may be changed for stage 2.

### Stage 2 acceptance criteria

- [ ] The client uses the configured `/api/decide` endpoint and never
      hard-codes the development Ollaya address or model.
- [ ] `choice`, `score`, and `noul` responses remain distinct typed outcomes.
- [ ] `score` preserves score, legend, probabilities, and confidence when
      supplied.
- [ ] `noul` preserves its numeric value and is never converted to boolean.
- [ ] Malformed answers, invalid probabilities, wrong model identity,
      non-success HTTP responses, and `state_truncated` are explicit errors.
- [ ] Sequential calls append only structured prior answers to the state;
      raw project descriptions and raw responses are not logged.
- [ ] Question options come from the loaded catalog and contextual branches
      require explicit selected language or data-model context.
- [ ] The executor does not choose a final language, framework, database,
      frontend, or complete stack.
- [ ] Tests use injected deterministic fake transport/client boundaries.
- [ ] No MCP, filesystem, compatibility, or stack-combination behavior is
      added.

### Stage 2 verification

- `uv run pytest tests/test_catalog_resources.py
  tests/test_catalog_loader.py tests/test_decider.py
  tests/test_ollaya_decider.py`
- `uv run ruff check src/harpia/decider
  tests/test_decider.py tests/test_ollaya_decider.py`
- `uv run mypy`
- `git diff --check`

The implementer must report exact commands, exit codes, warnings, and
limitations. After stage 2 verification, append the evidence here and stop
for operator evaluation without archiving or promoting this cumulative task.

### Stage 2 completion evidence

The `python-implementer` implemented the typed Ollaya client and sequential
executor within the Stage 2 whitelist. A wire-contract correction was applied
before evaluation to match the tested Ollaya API shape, including `questions`,
`instructions`, `criteria`, nested `answers`, score legends, and noul
responses without probabilities. A duration-validation correction was also
applied so negative total or evaluation durations are rejected.

Focused verification:

- `uv run pytest tests/test_catalog_resources.py
  tests/test_catalog_loader.py tests/test_decider.py
  tests/test_ollaya_decider.py` — 12 passed.
- `uv run ruff check src/harpia/decider
  tests/test_decider.py tests/test_ollaya_decider.py` — passed.
- `uv run mypy` — passed with no issues in 46 source files.
- `git diff --check` — exit code 0.

Full regression verification requested by the operator:

- `uv run pytest` — 124 passed in 10.20s.
- `uv run ruff check .` — passed.
- `uv run mypy` — passed with no issues in 46 source files.
- `git diff --check` — exit code 0.

No live Ollaya call was made during implementation verification. The earlier
live Ollaya experiments remain exploratory evidence and are not standard test
evidence. No MCP, `decide_stack`, compatibility, filesystem, or stack
combination behavior was added.

The cumulative task remains active and decision-pending. No independent
review, optional gate, context handoff, or promotion was launched under the
operator's cumulative-stage override.

## Appended stage 3: `decide_stack` engine use case

### Objective

Implement the shared engine use case that turns a trusted project directory
and a complete project description into separate, catalog-backed technology
proposals and typed decision evidence. This stage must not expose MCP yet and
must not generate complete stack combinations or write files.

### Included

- Typed `DecideStackRequest` and `DecideStackResult` contracts.
- Engine dispatcher routing for the new request.
- Trusted project-origin resolution using the registered project and canonical
  project metadata.
- Loading the validated catalog and configured global Ollaya settings.
- Orchestration of sequential factual and affinity questions using the Stage 2
  decider boundary.
- Language-to-framework nested evaluation without forcing one language.
- Data-model-to-database nested evaluation, including explicit no-database
  selection and single-option auto-selection.
- Separate frontend mode and frontend technology proposals.
- Separate auxiliary-store proposals.
- Preservation of typed Ollaya evidence, missing information, assumptions,
  and next questions.
- Deterministic result ordering without model confidence thresholds.
- Deterministic tests with fake catalog, origin, and Ollaya boundaries.

### Excluded

- MCP schemas, server tools, or protocol presentation.
- Final compatibility approval or user confirmation.
- Complete stack combinations or domain-to-stack inference.
- Project writes, scaffolding, registry mutation, or context changes.
- Skill loading/materialization or agent generation.
- New catalog technologies or YAML schema changes.
- Live Ollaya calls in the standard suite.

### Stage 3 permitted files

- `src/harpia/engine/requests.py`
- `src/harpia/engine/results.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/decide_stack.py`
- `src/harpia/config/project_origin.py`
- `src/harpia/decider/sequential.py` only when required to expose the
  approved nested-question orchestration without changing the Stage 2 wire
  contract
- `tests/test_decide_stack.py`
- `tests/test_project_origin.py`
- existing Stage 2 tests only when required to preserve their contract

No MCP adapter or other application area may be changed in stage 3.

### Stage 3 acceptance criteria

- [ ] `DecideStackRequest` accepts only the trusted project directory and
      project description; it does not accept arbitrary policy, stack, or
      technology authority from the caller.
- [ ] The origin resolver normalizes the project directory, validates the
      local Harpia project metadata, and requires a matching registered
      project record.
- [ ] The use case returns separate backend language, backend framework,
      frontend mode, frontend technology, data-model, primary-database, and
      auxiliary-store results.
- [ ] Backend framework proposals are evaluated within their language branch.
- [ ] Database proposals are evaluated within their data-model branch.
- [ ] `no-primary-database` and `no-auxiliary-store` remain explicit outcomes,
      distinct from unknown information.
- [ ] A single concrete database branch may be auto-selected without creating
      a complete stack combination.
- [ ] Multiple viable language, framework, frontend, or database options are
      preserved rather than silently reduced to one.
- [ ] Result ordering is deterministic and does not use invented confidence
      thresholds.
- [ ] Typed Ollaya answers and durations remain available as evidence.
- [ ] Missing information and unresolved contextual branches are explicit
      result fields.
- [ ] The use case performs no file writes or global configuration changes.
- [ ] Tests cover registered/unregistered origins, nested framework/database
      branches, sentinel selections, multiple candidates, unknown facts, and
      Ollaya failure propagation.
- [ ] No MCP or final compatibility behavior is added.

### Stage 3 verification

- `uv run pytest tests/test_catalog_resources.py
  tests/test_catalog_loader.py tests/test_decider.py
  tests/test_ollaya_decider.py tests/test_project_origin.py
  tests/test_decide_stack.py`
- `uv run ruff check src/harpia/engine src/harpia/config/project_origin.py
  src/harpia/decider tests/test_project_origin.py
  tests/test_decide_stack.py`
- `uv run mypy`
- `git diff --check`
- `uv run pytest` — full regression suite before architect evaluation, as
  requested by the operator.

After stage 3 verification, append its evidence to this cumulative task and
stop for operator evaluation. Do not archive or promote the cumulative task.

### Stage 3 completion evidence

The `python-implementer` implemented the read-only `decide_stack` engine
boundary, trusted project-origin resolution, nested catalog orchestration,
sentinel handling, independent per-candidate affinity scoring, typed evidence,
and focused tests.

The architect independently reran the full regression verification:

- `uv run pytest` — 126 passed in 9.21s.
- `uv run ruff check .` — passed.
- `uv run mypy` — passed with no issues in 48 source files.
- `git diff --check` — exit code 0.

Focused Stage 3 verification reported by the implementer:

- 14 focused tests passed.
- No live Ollaya calls were made.

Manual inspection confirmed that Stage 3:

- resolves only registered project origins;
- keeps backend, frontend, data-model, database, and auxiliary results
  separate;
- evaluates score affinity independently for each candidate;
- preserves nested language/framework and data-model/database evidence;
- keeps no-database and no-auxiliary sentinels explicit;
- performs no writes;
- adds no MCP, compatibility approval, stack combinations, skills, or
  scaffolding behavior.

Limitations:

- The MCP adapter and final user-confirmation boundary remain outside this
  stage.
- Live Ollaya interoperability remains exploratory evidence only.
- Independent reviewers, optional gates, context handoff, and promotion remain
  deferred under the cumulative-task override.

Stage 3 is decision-pending for operator evaluation.

## Appended stage 4: MCP `decide_stack` adapter and final review

### Objective

Expose the approved engine `decide_stack` use case through one thin MCP tool.
The adapter must accept only the project directory and full project
description, translate them into the existing typed engine request, present a
structured result, and keep all decision and origin logic in the engine.

This is the final implementation stage of the current cumulative task. After
implementation and fresh verification, the architect will launch the approved
review pair and all selected optional gates without requesting another
intermediate operator approval.

### Included

- MCP input schema for:
  - `directory`;
  - `description`.
- Translation to `DecideStackRequest`.
- Dispatch through the existing engine dispatcher.
- Structured serialization of backend, frontend, data-model, database,
  auxiliary-store, evidence, assumptions, missing-information, and next-step
  results.
- MCP error boundary for invalid input, unregistered projects, catalog
  failures, decider failures, and unexpected use-case errors.
- In-memory MCP tests using `fastmcp.Client`.
- Verification that the adapter performs no direct filesystem writes or
  catalog/Ollaya decisions.

### Excluded

- `check_stack_compatibility`.
- `implement_stack`.
- User confirmation or implementation writes.
- New catalog, decider, engine, compatibility, or skill behavior.
- Changes to project registration, scaffolding, templates, or context.
- MCP tools other than `decide_stack`.

### Stage 4 permitted files

- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `tests/test_mcp_decide_stack.py`
- existing MCP tests only when required to preserve their contract

No other application files may be changed in stage 4.

### Stage 4 acceptance criteria

- [ ] The MCP server exposes exactly one new `decide_stack` tool.
- [ ] The tool accepts only `directory` and `description`.
- [ ] The adapter creates the existing typed `DecideStackRequest`.
- [ ] The adapter routes through the shared dispatcher and does not duplicate
      engine or catalog logic.
- [ ] The result is serializable as structured MCP data without losing typed
      evidence, sentinel selections, missing information, or candidate scores.
- [ ] Invalid input and domain failures are mapped to deterministic MCP-visible
      errors without leaking raw internals or secrets.
- [ ] MCP stdout remains reserved for protocol traffic.
- [ ] The adapter performs no project or global filesystem writes.
- [ ] In-memory MCP tests cover valid invocation, structured result output,
      unregistered origin, invalid description, and use-case failure.
- [ ] Existing `harpia_status` behavior remains unchanged.
- [ ] No `check_stack_compatibility`, `implement_stack`, or compatibility
      approval behavior is added.

### Stage 4 verification

- `uv run pytest tests/test_mcp_server.py tests/test_mcp_decide_stack.py`
- `uv run ruff check src/harpia/adapters/mcp
  tests/test_mcp_server.py tests/test_mcp_decide_stack.py`
- `uv run mypy`
- `git diff --check`
- `uv run pytest` — full regression suite before review launch.

The implementer must report exact commands, exit codes, warnings, and
limitations. The architect must inspect the final stage diff and evidence
before launching reviewers and gates.

### Reviewers and selected gates

- Independent reviewers: `reviewer` and `reviewer-2`, launched independently
  with isolated initial reports.
- Optional gates selected by the operator:
  - `qa-engineer`;
  - `security-reviewer`;
  - `catalog-curator`;
  - `mcp-specialist`.
- No optional gate is declined for stage 4.
- Each reviewer and gate must inspect the complete cumulative task, all
  cumulative changes, acceptance criteria, and fresh verification evidence.
- Model-family diversity will be reported if unavailable; it must not be
  claimed without evidence.

### Authorized automatic correction loop

The operator explicitly authorizes one automatic correction cycle after the
initial reviewer and gate reports:

1. The architect consolidates all reports without merging independent reports
   into one another before completion.
2. Medium, High, or Critical findings are assessed for correctness,
   proportionality, repository state, and overengineering.
3. Rejected, defensive-only, duplicate, out-of-scope, and disproportional
   findings are recorded with disposition and are not corrected.
4. Confirmed relevant findings are collected into one bounded correction scope.
5. The architect opens one correction-only append task within this cumulative
   record and delegates one correction cycle.
6. The affected reviewers and gates re-review only that correction scope.
7. No second automatic correction cycle is authorized.

At the end of the initial review or the single correction cycle, the architect
must produce the complete ordered finding report, including all residual
findings and dispositions. Promotion remains blocked until the operator
decides on that report.

### Stage 4 completion boundary

Stage 4 implementation is complete only after the implementer, focused
verification, full regression suite, independent reviews, selected gates, and
the authorized single correction decision have been recorded. The cumulative
task must not be archived or promoted automatically.

### Stage 4 implementation and verification evidence

The `python-implementer` added only the `decide_stack` MCP adapter, its
translation/presentation contracts, and focused MCP tests. The adapter:

- accepts only `directory` and `description`;
- translates to `DecideStackRequest`;
- dispatches through the shared engine;
- serializes structured proposals, evidence, sentinels, assumptions, and
  missing information;
- preserves `harpia_status`;
- sanitizes expected failures;
- performs no writes and adds no compatibility or implementation tool.

Fresh architect verification:

- `uv run pytest tests/test_mcp_server.py tests/test_mcp_decide_stack.py`
  — 5 passed in 2.07s.
- `uv run ruff check src/harpia/adapters/mcp
  tests/test_mcp_server.py tests/test_mcp_decide_stack.py` — passed.
- `uv run mypy` — passed with no issues in 50 source files.
- `git diff --check` — exit code 0.
- `uv run pytest` — 129 passed in 9.55s.

Warnings and limitations:

- No live Ollaya call or real registered-project MCP invocation was performed.
- Independent reviewers and selected gates have not yet reported.
- The cumulative task remains active and is not promoted.

## Consolidated review findings and automatic correction cycle

Initial independent review and gate reports completed on 2026-11-29. Model
family diversity was not demonstrated because the implementer and reviewer
families were unknown; this limitation is recorded rather than inferred away.
Fresh evidence from the reports was consistent with the architect's
verification: 129 tests passed, Ruff passed, mypy passed, and
`git diff --check` passed.

### Consolidated findings before correction

- **MCP-BOUNDARY-MEDIUM-001** — Medium, confirmed: FastMCP schema validation
  occurs before the tool function and can expose raw invalid values and
  framework internals. This consolidates `MCP-ADAPTER-MEDIUM-001` and
  `MCP-INPUT-002`.
- **MCP-SERIALIZATION-MEDIUM-002** — Medium, confirmed: result serialization
  occurs outside the sanitized exception boundary and can expose raw
  serialization failures.
- **DECIDE-UNKNOWN-MEDIUM-003** — Medium, confirmed: `NoulDecision` outcomes
  do not populate explicit missing-information or next-question results.
- **COVERAGE-MEDIUM-004** — Medium, confirmed: required unregistered-origin,
  decider-failure, catalog-failure, and unresolved-decision paths lack
  complete regression coverage. This consolidates the reviewer and QA
  coverage findings.
- **MCP-PATH-LOW-005** — Low, confirmed: `Path.expanduser()` can raise
  `RuntimeError` outside the current translator error boundary.
- **CATALOG-SOURCE-LOW-006** — Low, confirmed: source-backed questions retain
  contradictory static choices that direct consumers could observe.
- **DECIDER-COVERAGE-LOW-007** — Low, confirmed: several malformed nested
  answer and invalid-choice parser branches lack focused tests.
- **SECURITY-INPUT-MEDIUM-008** — Medium, confirmed but pending design:
  unbounded description size and request/state amplification can increase
  resource consumption. No approved input or call-budget contract exists, so
  the architect must not invent thresholds in this automatic cycle.
- **SECURITY-OLLAYA-LOW-009** — Low, rejected for automatic correction:
  extreme numeric `OverflowError` behavior is a pre-existing accepted
  prototype residual documented in project context.
- **OBSERVATION-INFORMATIONAL-010** — Informational, pending decision:
  auxiliary selection is declared multiple while the current result path
  returns one choice; no current acceptance failure was demonstrated with the
  present sentinel/Redis catalog.
- **OBSERVATION-INFORMATIONAL-011** — Informational, pending decision:
  flattened framework proposals do not carry explicit parent-language
  metadata; the current acceptance criteria do not require it.
- **OBSERVATION-INFORMATIONAL-012** — Informational, out of scope:
  live Ollaya and real registered-project MCP interoperability were not
  performed.

### Authorized automatic correction cycle 1

The operator authorized one automatic correction cycle for confirmed,
relevant, and proportional findings. The correction scope includes:

- sanitized MCP validation and serialization boundaries;
- deterministic path-translation error handling;
- explicit unresolved/Noul result handling;
- required origin/catalog/decider failure coverage;
- removal or alignment of contradictory source-backed question choices;
- focused malformed Ollaya response and invalid-choice coverage.

`SECURITY-INPUT-MEDIUM-008` is not delegated because implementing it requires
an unapproved size or request-budget contract. It remains a pending decision
and residual finding. `SECURITY-OLLAYA-LOW-009` remains the accepted context
residual.

The implementer may modify only the Stage 4 adapter, Stage 3 result/use-case
boundary, catalog YAML/model/loader paths needed for source-choice alignment,
and focused tests. No MCP tool expansion, stack behavior, or new technology
is authorized.

After correction, only the affected reviewer/gate scopes will be re-reviewed.
No second automatic correction cycle is authorized. The architect will then
append the final ordered deviation report and wait for the operator's final
disposition.

### Automatic correction 1 whitelist and acceptance

Permitted correction files:

- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/engine/use_cases/decide_stack.py`
- `src/harpia/decider/ollaya_client.py` only for focused validation coverage
  when required by `DECIDER-COVERAGE-LOW-007`
- `catalog/stacks/questions.yml` only to remove contradictory static choices
  from source-backed questions
- `src/harpia/catalog/models.py` or
  `src/harpia/catalog/loader.py` only when required by that source-choice
  correction
- `tests/test_mcp_decide_stack.py`
- `tests/test_decide_stack.py`
- `tests/test_project_origin.py`
- `tests/test_catalog_loader.py`
- `tests/test_catalog_resources.py`
- `tests/test_ollaya_decider.py`

Acceptance for the single correction cycle:

- [ ] FastMCP schema-validation failures are mapped to stable sanitized
      messages without echoing raw invalid values or framework diagnostics,
      while the two-field schema remains strict.
- [ ] MCP result serialization is inside the sanitized failure boundary.
- [ ] Path expansion failures become deterministic invalid-directory errors.
- [ ] `NoulDecision` produces explicit unresolved/missing-information or
      next-question evidence where the use case cannot resolve the result.
- [ ] Tests cover actual unregistered-origin MCP invocation and catalog,
      decider, and use-case failure propagation.
- [ ] Source-backed questions no longer expose contradictory static options
      to direct consumers.
- [ ] Invalid choices and malformed nested Ollaya answer shapes have focused
      regression coverage.
- [ ] No threshold, input-size contract, request budget, or unrelated behavior
      is invented during this cycle.
- [ ] Full regression verification passes after correction.

### Automatic correction 1 completion evidence

The implementer corrected the confirmed MCP boundary, serialization, path,
unresolved-decision, catalog-source, and coverage findings within the
authorized whitelist. The accepted OverflowError residual and the pending
resource-budget decision were not changed.

Fresh architect verification:

- `uv run pytest` — 138 passed in 9.71s.
- `uv run ruff check .` — passed.
- `uv run mypy` — passed with no issues in 50 source files.
- `git diff --check` — exit code 0.

The correction cycle is complete. Affected reviewers and selected gates must
now re-review only the correction scope. No second automatic correction cycle
is authorized.

## Final ordered deviation report

All final reviewers and selected gates completed their correction-scope
re-review on 2026-11-30. No files were modified by reviewers or gates. Model
family diversity was unavailable and is not claimed.

### Critical

None reported.

### High

None reported.

### Medium

- **MCP-SERIALIZATION-MEDIUM-002R**
  - Source: `src/harpia/adapters/mcp/server.py:59-70`;
    `src/harpia/adapters/mcp/translator.py:33-44`.
  - Criterion: Stage 4 criteria 500-503 and correction criterion 701 require
    sanitized structured MCP results and deterministic errors.
  - Evidence: an adversarial result containing an unsupported object reached
    FastMCP's post-return serializer and exposed a framework diagnostic:
    `Could not serialize the return value ... Unable to serialize unknown
    type`.
  - Cause: `_jsonable` leaves unsupported objects unchanged and FastMCP
    performs final serialization after the tool boundary.
  - Impact: malformed internal result shapes can expose framework diagnostics.
    No secret or raw user value was observed; normal typed results serialize
    correctly.
  - Potential solution: enforce strict JSON-safe validation before returning
    or add a framework-level serialization error boundary.
  - Disposition: confirmed residual; not corrected because the one authorized
    automatic cycle is exhausted. Requires a new operator decision.

- **SECURITY-INPUT-MEDIUM-008**
  - Source: `src/harpia/adapters/mcp/translator.py:19-29`;
    `src/harpia/decider/sequential.py:81-90,134-142`;
    `src/harpia/decider/ollaya_client.py:131-136`.
  - Criterion: untrusted MCP input and repeated decision state require an
    approved resource-boundary contract.
  - Evidence: description size is unrestricted and the description plus
    growing structured state is sent repeatedly to Ollaya.
  - Cause: no approved description, state, or decision-call budget exists.
  - Impact: large inputs can amplify memory, network, latency, and Ollaya
    resource consumption.
  - Potential solution: approve explicit input/state limits and a deterministic
    request budget, then implement them in a separate scoped task.
  - Disposition: confirmed pending design decision; explicitly excluded from
    the automatic cycle to avoid inventing thresholds. Requires operator
    disposition.

### Low

- **DECIDER-COVERAGE-LOW-007R**
  - Source: `tests/test_ollaya_decider.py:118-146`;
    parser branches in `src/harpia/decider/ollaya_client.py:213-221`.
  - Criterion: malformed score and noul nested values should have direct
    focused coverage.
  - Evidence: malformed nested-answer cases use `response_type="choice"`;
    invalid score/noul numeric values are not directly exercised.
  - Cause: the regression loop hard-codes the choice response type.
  - Impact: a future score/noul validation regression could evade focused
    tests.
  - Potential solution: parameterize malformed nested cases for choice, score,
    and noul values.
  - Disposition: confirmed residual coverage gap; non-blocking and not
    corrected because the automatic cycle is exhausted.

- **SECURITY-OLLAYA-LOW-009**
  - Source: `src/harpia/decider/ollaya_client.py:81-89`;
    `.harpia/context/current_state.md:191-194`.
  - Criterion: none newly introduced; this is an accepted prototype residual.
  - Evidence: an extreme numeric payload can raise `OverflowError` during
    float conversion instead of `OllayaResponseError`.
  - Cause: numeric conversion is not overflow-normalized.
  - Impact: extreme malformed Ollaya responses can escape the typed error
    class, although the MCP boundary sanitizes unexpected exceptions.
  - Potential solution: normalize `OverflowError` to
    `OllayaResponseError`.
  - Disposition: accepted pre-existing residual outside this scope; no new
    correction cycle authorized.

### Informational and pending

- **MCP-VALIDATION-INFO-001**
  - Evidence: invalid `harpia_status` arguments use the generic
    `Invalid decide_stack arguments` message while valid status behavior is
    unchanged.
  - Disposition: non-blocking pending future message-specific boundary
    decision.

- **MCP-LIVE-INFO-002**
  - Evidence: no live Ollaya or real registered-project MCP invocation was
    performed; deterministic fakes and temporary fixtures were used.
  - Disposition: environment limitation, not a confirmed defect.

- **DECIDE-AUXILIARY-INFO-003**
  - Evidence: `auxiliary_store` remains declared multiple while the current
    path returns one choice; no current acceptance failure was demonstrated
    with the present Redis/sentinel catalog.
  - Disposition: pending future decision.

- **DECIDE-PARENT-INFO-004**
  - Evidence: flattened framework proposals do not carry explicit
    parent-language metadata.
  - Disposition: pending future result-schema decision; not required by the
    current acceptance criteria.

### Resolved, duplicate, and out-of-scope dispositions

- MCP schema boundary, path translation, Noul unresolved results, origin and
  failure coverage, source-backed catalog choices, and MCP function-level
  serialization were resolved by the single correction cycle.
- The original MCP validation reports were consolidated as duplicates.
- The original catalog Low finding was corrected and closed.
- The live interoperability observation remains an environment limitation.

### Final process disposition

- The one authorized automatic correction cycle is complete.
- No second automatic correction cycle is authorized.
- The cumulative task remains active and unpromoted.
- Context handoff and promotion remain blocked until the operator disposes of
  the two Medium residuals and the remaining Low residuals.

## Operator final disposition

On 2026-11-30 the operator requested that the two Medium residuals be
registered as backlog cards and accepted the remaining Low findings as
residual risk:

- `BACKLOG-MCP-POST-RETURN-SERIALIZATION` records
  `MCP-SERIALIZATION-MEDIUM-002R`.
- `BACKLOG-MCP-DECISION-RESOURCE-BUDGET` records
  `SECURITY-INPUT-MEDIUM-008`.
- `DECIDER-COVERAGE-LOW-007R` is accepted as a non-blocking test-coverage
  residual.
- `SECURITY-OLLAYA-LOW-009` remains accepted as the pre-existing prototype
  residual.
- Informational observations remain non-blocking and do not authorize scope.

The operator authorized promotion after the final context handoff. No
correction cycle remains authorized for this task.

## Promotion evidence

The operator requested promotion after:

- registration of the two Medium residuals as backlog cards;
- acceptance of the remaining Low residuals as risk;
- completion of the context-reviewer handoff;
- architect review of the context diff;
- completion of the single authorized correction cycle;
- final reviewer and gate reports.

The context reviewer changed only `.harpia/context/**` and recorded the
implemented catalog, decider, engine, MCP, tests, and residual boundaries.
The architect reviewed that context diff and found it factual and aligned with
the final repository state.

The task is promoted with the two Medium residuals tracked in:

- `BACKLOG-MCP-POST-RETURN-SERIALIZATION`;
- `BACKLOG-MCP-DECISION-RESOURCE-BUDGET`.

The accepted Low residuals remain in the final deviation report and project
context. No commit or push was performed.

## Promotion clarification

The earlier Stage 4 final-process statement that the task was active and
unpromoted was recorded before the operator's final disposition. The operator
disposition and promotion evidence above supersede that interim state. The
task is now promoted and archived; the two Medium residuals remain backlog
items and the accepted Low residuals remain risks.
