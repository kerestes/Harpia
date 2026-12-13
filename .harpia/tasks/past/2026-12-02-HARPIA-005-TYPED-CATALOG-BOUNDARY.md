---
signature_version: 2
task_id: HARPIA-005-TYPED-CATALOG-BOUNDARY
kind: continuation
status: promoted
date: '2026-12-02'
module: legacy-archive
objective: Implement the typed catalog boundary that consumes the approved declarative
  YAML resources. The boundary must load and validate the question and technology
  catalogs, resolve explicit declarative references, and provide namespace-scoped
  canonical alias lookup for later decision and compatibility workflows.
scope_summary: typed catalog boundary and alias resolver
keywords:
- alias
- and
- approved
- boundary
- canonical
- catalog
- catalogs
- compatibility
- consumes
- decision
- declarative
- explicit
- for
- implement
- later
origin_task: .harpia/tasks/future/002-C-canonical-planner-and-init-integration.md
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-006-CATALOG-DECIDER-MCP-CUMULATIVE.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: typed catalog boundary and alias resolver

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: `Proceed with the canonical cycle` on 2026-11-29
- Origin task: `.harpia/tasks/future/002-C-canonical-planner-and-init-integration.md`
- Replacement task: `.harpia/tasks/current.md` (no-database selection correction)

## Objective

Implement the typed catalog boundary that consumes the approved declarative
YAML resources. The boundary must load and validate the question and
technology catalogs, resolve explicit declarative references, and provide
namespace-scoped canonical alias lookup for later decision and compatibility
workflows.

This is the first implementation stage after the approved YAML and decider
experiments. It must not implement `decide_stack`, MCP tools, Ollaya calls, or
complete stack compatibility.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and the promoted catalog task records in
  `.harpia/tasks/past/` before acting.
- The approved resources are:
  - `catalog/stacks/questions.yml`;
  - `catalog/stacks/technologies.yml`.
- Backend languages are Java, C#, Python, JavaScript, and PHP, with nested
  runtime and framework metadata.
- Frontend modes and technologies are separate from backend technologies.
- Database model categories resolve to concrete database candidates. There are
  no complete combinations.
- Every backend language has a `no-framework` option.
- Aliases are lookup inputs, not canonical identities or skill references.
- Alias normalization is case-insensitive and ignores punctuation and spacing.
- Alias lookup is namespace-scoped and must reject ambiguous mappings.
- The resource boundary must preserve repository, installed-resource, and
  `HARPIA_DATA_DIR` lookup behavior already established by Harpia.
- Package-data changes are permitted only to include the approved YAML files.
- The operator requested staged delivery: after this implementation and
  focused verification, report what changed and stop for operator evaluation.
  Independent reviewers, optional gates, context handoff, and promotion are
  deferred by that explicit stage workflow.

## Scope and non-goals

### Included

- Typed catalog models in `src/harpia/catalog/models.py`.
- YAML loading and cross-reference validation in
  `src/harpia/catalog/loader.py`.
- Namespace-scoped canonical alias resolution through the catalog boundary.
- Explicit resolution of the approved question `options_source` references,
  including the selected-language and selected-data-model contextual paths.
- Tests for loading, validation, reference resolution, alias lookup, unknown
  aliases, and ambiguous aliases.
- Update `tests/test_catalog_resources.py` to use the production normalization
  or alias boundary rather than duplicating its implementation, when needed.
- `pyproject.toml` package-data entries only for the two approved YAML files,
  if required for installed-resource lookup.

### Excluded

- `decide_stack` requests, results, use cases, or MCP adapters.
- Ollaya HTTP calls, sequential decision execution, confidence handling, or
  `choice`, `score`, and `noul` orchestration.
- Final compatibility evaluation between technologies.
- Stack combination generation or domain-to-stack mapping.
- Skill loading, skill materialization, agent generation, or template writes.
- New YAML technologies, questions, aliases, frameworks, databases, or
  rendering modes.
- Changes to installer, project initialization, project registry, or context.
- Dynamic plugin loading or a generic command manifest.

## Permitted files

- `src/harpia/catalog/models.py`
- `src/harpia/catalog/loader.py`
- `src/harpia/catalog/__init__.py` only when required for the public catalog
  boundary
- `tests/test_catalog_loader.py`
- `tests/test_catalog_resources.py`
- `pyproject.toml` only for approved catalog YAML package-data entries

No other application files may be created or modified.

## Acceptance criteria

- [ ] The loader reads both approved YAML files through the existing resource
      lookup boundary.
- [ ] Pydantic or equivalent strict typed models reject unknown fields and
      malformed required values.
- [ ] The catalog models represent backend languages, runtimes, nested
      frameworks, frontend modes and technologies, data-model branches,
      databases, auxiliary stores, questions, aliases, and skill references.
- [ ] Duplicate canonical IDs are rejected within each namespace.
- [ ] Missing language, runtime, framework, frontend, database, data-model, or
      question references are rejected deterministically.
- [ ] `selected_backend_language.frameworks` resolves only from the selected
      language.
- [ ] `selected_database_data_model.concrete_databases` resolves only from the
      selected data-model category.
- [ ] `no-framework` remains valid without a framework skill reference.
- [ ] A single concrete database branch can be identified as auto-selectable
      without generating a complete stack combination.
- [ ] Alias lookup returns canonical IDs within the requested namespace.
- [ ] Alias lookup rejects unknown aliases and ambiguous normalized aliases.
- [ ] Canonical IDs remain distinct from aliases and skill references.
- [ ] Existing alias uniqueness tests use the production boundary or its
      shared normalization behavior.
- [ ] Installed/package resource lookup is covered if `pyproject.toml` is
      changed.
- [ ] No MCP, Ollaya, compatibility, or filesystem-write behavior is added.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run pytest tests/test_catalog_resources.py tests/test_catalog_loader.py`
  — focused catalog tests pass.
- `uv run ruff check src/harpia/catalog tests/test_catalog_resources.py
  tests/test_catalog_loader.py` — exit code 0.
- `uv run mypy` — exit code 0.
- `git diff --check` — exit code 0.
- `uv build --wheel` — exit code 0 when package-data entries are changed.
- Manual architect inspection confirms the implementation only consumes the
  approved YAMLs and does not implement later decision or MCP behavior.

The full application suite is not required for this focused stage unless a
regression is observed.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator's staged workflow; not
  launched before operator evaluation
- Optional gates selected by the operator: none
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred until the operator evaluates this stage and
  authorizes continuation.

## Worktree plan

Not parallelized. The implementer owns only the permitted catalog, test, and
package-data files. The architect performs focused verification and reports
the implementation explanation before stopping for operator evaluation.

## Risks and open decisions

- The YAML schema now has a consumer contract; future schema changes require
  explicit task scope rather than permissive fallback parsing.
- The exact future `decide_stack` result shape remains outside this task.
- Alias lookup must retain namespace context; global alias guessing remains
  prohibited.
- The package-data path must remain aligned with `resource_root`.
- Cross-family reviewer diversity remains unknown and is not claimed because
  independent review is deferred by operator instruction.

## Completion evidence

The `python-implementer` implemented the typed catalog boundary in the
permitted files and reported:

- strict Pydantic catalog models;
- YAML resource loading;
- cross-reference validation;
- contextual question-source resolution;
- namespace-scoped alias normalization and resolution;
- unknown and ambiguous alias errors;
- focused tests and package-data inclusion.

Architect verification:

- `uv run pytest tests/test_catalog_resources.py tests/test_catalog_loader.py`
  — 5 passed in 0.37s after the framework-ID validation correction.
- `uv run ruff check src/harpia/catalog tests/test_catalog_resources.py
  tests/test_catalog_loader.py` — passed.
- `uv run mypy` — passed with no issues in 45 source files.
- `git diff --check` — exit code 0.
- `uv build --wheel` — exit code 0; build output included both
  `questions.yml` and `technologies.yml` under
  `share/harpia/catalog/stacks`.
- Manual inspection confirmed no MCP, Ollaya, compatibility, scaffolding, or
  stack-combination behavior was added.
- The architect identified and corrected one in-scope gap before operator
  review: flattened framework IDs now use the same duplicate-ID validator as
  the other namespaces, while repeated approved `no-framework` entries remain
  allowed. A focused test covers this behavior.

Warnings and limitations:

- No full application suite was run because this is a focused catalog stage.
- No independent reviewers, optional gates, context handoff, or promotion were
  launched under the operator's staged workflow.
- The future `decide_stack` result contract remains outside this task.

The implementation is decision-pending for operator review.

## Deviation report and operator disposition

No independent review was launched under the operator's staged workflow. The
architect corrected the in-scope framework-ID validation gap before reporting.
The operator approved this stage on 2026-11-29 and authorized the next
correction.

The independent reviewer pair, optional gates, and context handoff were
explicitly deferred by the operator's staged workflow. This is a process
limitation, not evidence that those reviews passed.
