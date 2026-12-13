---
signature_version: 2
task_id: HARPIA-003-CORRECTIVE-DATABASE-AND-NO-FRAMEWORK-CATALOG
kind: corrective
status: deprecated
date: '2026-12-02'
module: legacy-archive
objective: Correct the declarative catalog so database selection is a two-level, data-model-to-concrete-database
  decision tree and every backend language offers an explicit no-framework path. Preserve
  all other approved YAML content and stop for operator evaluation after structural
  verification.
scope_summary: database and no-framework catalog correction
keywords:
- a
- after
- all
- an
- and
- approved
- backend
- catalog
- concrete
- content
- correct
- correction
- data
- database
- decision
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-002-CORRECTIVE-DECLARATIVE-TECHNOLOGY-CATALOG-REPAIR.md
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-004-TECHNOLOGY-ALIASES-AND-UNIQUENESS-VALIDATION.md
accepted_findings:
- catalog-yaml-high-004
- catalog-yaml-high-005
result_summary: null
verification_summary: null
source_path: null
---
# Task: database and no-framework catalog correction

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: operator requested two additional corrections on 2026-11-29
- Origin task: `.harpia/tasks/past/002-corrective-declarative-technology-catalog-repair.md`
- Replacement task: `.harpia/tasks/current.md` (technology alias and
  uniqueness-test correction)

## Objective

Correct the declarative catalog so database selection is a two-level,
data-model-to-concrete-database decision tree and every backend language
offers an explicit no-framework path. Preserve all other approved YAML
content and stop for operator evaluation after structural verification.

## Accepted findings in scope

- **CATALOG-YAML-HIGH-004**: `relational_sql` must not directly select a
  database. It must open a concrete relational-database branch containing
  PostgreSQL, SQLite, and MySQL. SQLite must retain desktop, embedded, and
  local-primary roles. A data-model branch with one concrete option, such as
  `document_oriented` with MongoDB, may be declared auto-selectable.
- **CATALOG-YAML-HIGH-005**: every backend language must expose `no-framework`
  alongside its framework choices. Java, C#, Python, and JavaScript must not
  be forced to use their sole listed framework; PHP must offer
  `no-framework`, Symfony, and Laravel.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and the origin task before acting.
- Only the two YAML resources are application files in scope.
- There is no `combinations.yml` and no domain-to-database mapping.
- The question tree must preserve domain/interface facts, backend language
  affinity, nested framework affinity, frontend rendering modes, and
  independent database selection.
- Database data-model categories are not concrete database products.
- A concrete database branch with one option may declare deterministic
  auto-selection; multiple concrete options remain candidates for later
  user/LLM review.
- `no-framework` is a valid explicit backend choice and is not a real
  framework skill.
- Skill references remain identifiers only.
- The operator's stage gate remains active: no independent review, optional
  gate, context handoff, or promotion is launched before operator evaluation.

## Scope and non-goals

### Included

- Correct `catalog/stacks/questions.yml`.
- Correct `catalog/stacks/technologies.yml`.
- Add declarative database branch metadata and auto-selection metadata where
  the branch has one concrete option.
- Add explicit `no-framework` options for all backend languages.
- Preserve the existing language/runtime/framework, frontend, rendering, and
  skill-reference vocabulary.

### Excluded

- Any file outside the two YAML files and this task record.
- Python models, catalog loader, MCP tools, decider calls, or runtime logic.
- New languages, frontend technologies, database products, frameworks, or
  skills.
- Complete stack combinations or compatibility evaluation.
- Application tests, package-data changes, templates, agents, context, or
  documentation changes.

## Permitted files

- `catalog/stacks/questions.yml`
- `catalog/stacks/technologies.yml`

The architect may update this task record for evidence and disposition.

## Acceptance criteria

- [ ] `relational_sql` is a data-model category and does not directly select a
      single database.
- [ ] The relational branch exposes PostgreSQL, SQLite, and MySQL as concrete
      candidates.
- [ ] SQLite declares primary embedded/local roles suitable for desktop or
      embedded projects.
- [ ] `document_oriented` exposes MongoDB and declares deterministic
      auto-selection because it has one concrete option.
- [ ] The question tree references the data-model branch before concrete
      database candidates.
- [ ] Every backend language has a `no-framework` option.
- [ ] Java, C#, Python, and JavaScript retain their existing framework option
      plus `no-framework`.
- [ ] PHP exposes `no-framework`, Symfony, and Laravel.
- [ ] `no-framework` does not claim a framework skill reference.
- [ ] No domain automatically selects a database.
- [ ] No combinations section or new technology is introduced.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run python - <<'PY' ... PY` — parse both YAML files and validate
  database branch references, relational candidates, SQLite roles,
  single-option auto-selection, no-framework entries, skill-reference rules,
  schema versions, unique identifiers, and absence of combinations.
- `git diff --check` — exit code 0.
- `git status --short` — only the two YAML files and the active corrective task
  record are changed.
- Manual architect inspection must confirm that only the two accepted
  corrections were applied.

No application behavior tests are authorized or required for this YAML-only
correction.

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

Not parallelized. The implementer owns only the two YAML files. The architect
owns structural verification and the corrective task record. After a
satisfactory implementation and verification, stop for operator review.

## Risks and open decisions

- The future loader must interpret data-model branches and explicit
  auto-selection metadata without turning them into complete stack
  combinations.
- `no-framework` has no framework skill; the future skill resolver must retain
  language and runtime references only.
- Compatibility between a concrete database and a selected backend remains
  outside this YAML correction.
- The operator's stage gate skips independent review, optional gates, context
  handoff, and promotion until a later explicit decision.

## Completion evidence

The `python-implementer` completed the two accepted YAML corrections and
reported successful YAML parsing, database branching, SQLite roles,
single-option MongoDB auto-selection, no-framework entries, whitespace, and
final-newline validation. No tests, aliases, additional files, commits, or
pushes were added.

Architect verification:

- The exact structural command
  `uv run python - <<'PY' ... PY` validated schema versions, database data-model
  branches, relational candidates, SQLite roles, MongoDB auto-selection,
  no-framework entries without framework skills, and absence of combinations.
  Exit code: 0.
- YAML whitespace and final-newline checks passed.
- `git diff --check` exit code: 0.
- No application behavior tests, Ruff, mypy, wheel build, independent review,
  optional gates, context handoff, or promotion were run.

The two accepted correction findings are resolved. The stage gate is complete
for this task and its record is archived pending the next correction.

## Deviation report and operator disposition

No independent review was launched. No confirmed deviation remains within the
two accepted correction findings. The operator then requested a new,
separate alias-and-test correction, recorded in the replacement task.

## Corrective disposition

On 2026-11-29 the operator requested:

- aliases for catalog technologies so model spellings such as `node`, `nodejs`,
  `mongo`, `mongodb`, `spring`, and `spring-boot` can be resolved;
- a uniqueness test preventing normalized aliases from resolving to multiple
  identifiers.

The replacement task is limited to declarative aliases and their structural
uniqueness test. The completed database and no-framework corrections remain
unchanged.
