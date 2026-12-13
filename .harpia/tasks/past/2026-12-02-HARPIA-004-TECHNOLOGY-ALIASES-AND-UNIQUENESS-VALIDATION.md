---
signature_version: 2
task_id: HARPIA-004-TECHNOLOGY-ALIASES-AND-UNIQUENESS-VALIDATION
kind: corrective
status: promoted
date: '2026-12-02'
module: legacy-archive
objective: Add declarative aliases to the technology catalog and create a deterministic
  test that prevents ambiguous normalized aliases. The aliases must support common
  model spellings without changing the canonical technology identifiers, question
  tree, compatibility behavior, or application runtime.
scope_summary: technology aliases and uniqueness validation
keywords:
- a
- add
- aliases
- ambiguous
- and
- application
- behavior
- canonical
- catalog
- changing
- common
- compatibility
- create
- declarative
- deterministic
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-003-CORRECTIVE-DATABASE-AND-NO-FRAMEWORK-CATALOG.md
replacement_task: .harpia/tasks/current.md
accepted_findings:
- catalog-yaml-high-006
- catalog-yaml-medium-006
result_summary: null
verification_summary: null
source_path: null
---
# Task: technology aliases and uniqueness validation

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: operator requested alias and uniqueness corrections on
  2026-11-29
- Origin task: `.harpia/tasks/past/003-corrective-database-and-no-framework-catalog.md`
- Replacement task: `.harpia/tasks/current.md` (catalog typed boundary)

## Objective

Add declarative aliases to the technology catalog and create a deterministic
test that prevents ambiguous normalized aliases. The aliases must support
common model spellings without changing the canonical technology identifiers,
question tree, compatibility behavior, or application runtime.

## Accepted findings in scope

- **CATALOG-YAML-HIGH-006**: technology entries lack aliases for common model
  spellings such as `java spring`, `spring`, `spring-boot`, `node`, `nodejs`,
  `mongo`, and `mongodb`.
- **CATALOG-YAML-MEDIUM-006**: no test prevents two canonical entries in the
  same technology namespace from claiming the same normalized alias.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and the origin task before acting.
- Preserve the completed database data-model tree and explicit no-framework
  entries exactly as they are.
- Canonical IDs remain the source of identity. Aliases are lookup inputs only.
- Alias comparison must be case-insensitive and punctuation/spacing tolerant
  so variants such as `spring-boot`, `spring boot`, and `springboot` are
  normalized consistently.
- Uniqueness is checked within each technology namespace/kind. A normalized
  alias may not resolve to different canonical IDs in the same namespace.
- Aliases may be repeated for one canonical entry only if the test treats them
  as the same identity; redundant aliases should preferably be omitted.
- Skill references remain canonical identifiers and must not be replaced by
  aliases.
- The operator's stage gate remains active: after implementation and
  structural/test verification, stop for operator evaluation. No reviewers,
  optional gates, context handoff, or promotion are launched in this stage.

## Scope and non-goals

### Included

- Add `aliases` lists to technology entries in
  `catalog/stacks/technologies.yml`, including backend languages, runtimes,
  frameworks, frontend technologies, data-model categories, primary databases,
  and Redis where applicable.
- Include common aliases for:
  - Spring/Spring Boot spellings;
  - Node/Node.js/NodeJS spellings;
  - Mongo/MongoDB spellings;
  - Java, C#, Python, PHP, PostgreSQL, SQLite, MySQL, Redis, React, Next.js,
    Vanilla Web, framework names, and the no-framework option where useful.
- Add one deterministic catalog-resource test, preferably
  `tests/test_catalog_resources.py`, that loads the YAML and checks normalized
  alias uniqueness.
- Keep aliases English and stable.

### Excluded

- Changing canonical IDs, question order, response types, database branches,
  framework branches, rendering modes, or technology support scope.
- Alias resolution implementation in Python production code.
- MCP, decider, loader, catalog model, scaffolding, skills, or agent changes.
- Adding technologies, combinations, compatibility rules, or view engines.
- Changes to package data, context, templates, or documentation.
- Live Ollaya calls.

## Permitted files

- `catalog/stacks/technologies.yml`
- `tests/test_catalog_resources.py`

The architect may update this task record for evidence and disposition.

## Acceptance criteria

- [ ] Every applicable technology namespace has an `aliases` list without
      changing its canonical `id`.
- [ ] The catalog includes aliases for `java spring`, `spring`,
      `spring-boot`, `node`, `nodejs`, `node.js`, `mongo`, and `mongodb` under
      the correct canonical entries.
- [ ] Alias normalization is case-insensitive and ignores punctuation and
      spacing differences.
- [ ] The test fails when one normalized alias maps to two canonical IDs in
      the same namespace.
- [ ] The test accepts aliases that normalize to the same canonical ID.
- [ ] Canonical IDs and skill references are not resolved through aliases in
      the test.
- [ ] The test loads the actual declarative YAML resource rather than a
      duplicated fixture.
- [ ] Existing database branching and no-framework entries remain intact.
- [ ] No new technology or combination is introduced.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run pytest tests/test_catalog_resources.py` — exit code 0.
- `uv run python - <<'PY' ... PY` — parse the YAML and inspect alias coverage
  and normalized namespace uniqueness independently of the pytest test.
- `git diff --check` — exit code 0.
- `git status --short` — only the YAML, test, and active corrective task
  record are changed.
- Manual architect inspection must confirm aliases map to the intended
  canonical IDs and no prior catalog scope changed.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator's stage gate; not launched
  before operator review
- Optional gates selected by the operator: none
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred until the operator evaluates this correction and
  authorizes continuation.

## Worktree plan

Not parallelized. The implementer owns the YAML and test files in the
whitelist. The architect owns structural verification and the corrective task
record. Stop after satisfactory verification for operator review.

## Risks and open decisions

- Alias normalization is a future lookup contract; production resolution must
  preserve namespace context and must not guess across ambiguous namespaces.
- Composite phrases such as `java spring` may require token-aware lookup in a
  later implementation; this task only records the declarative alias.
- No alias may override canonical IDs or silently broaden technology support.
- The operator's stage gate skips independent review, optional gates, context
  handoff, and promotion until a later explicit decision.

## Completion evidence

The `python-implementer` added aliases to the actual technology catalog and
created `tests/test_catalog_resources.py`. The focused test passed:

- `uv run pytest tests/test_catalog_resources.py` — 1 passed in 0.06s.

Architect verification also passed:

- `uv run python - <<'PY' ... PY` — independent alias coverage and
  namespace-uniqueness checks passed.
- YAML and test whitespace/final-newline checks passed.
- `git diff --check` exit code: 0.
- The required aliases for Spring, Node.js, and MongoDB were found under the
  intended namespaces.
- Alias normalization is case-insensitive and removes punctuation and
  spacing differences.
- Manual inspection confirmed canonical IDs, skill references, database
  branching, no-framework entries, and question definitions were not changed
  by this correction.
- No new technology, combination, production code, or view engine was added.

No full application suite, Ruff, mypy, wheel build, independent review,
optional gate, context handoff, or promotion was run. The operator's stage
gate remains active.

## Deviation report and operator disposition

No independent review was launched under the operator's stage-gated workflow.
No confirmed deviation remains within the alias correction scope. The operator
approved this stage on 2026-11-29 and authorized the next implementation stage.

The independent reviewer pair, optional gates, and context handoff were
explicitly deferred by the operator's staged workflow. This is recorded as a
process limitation, not as evidence that those reviews passed.

No confirmed deviation remains within the alias correction scope. The task is
decision-pending for operator review and has not been promoted.
