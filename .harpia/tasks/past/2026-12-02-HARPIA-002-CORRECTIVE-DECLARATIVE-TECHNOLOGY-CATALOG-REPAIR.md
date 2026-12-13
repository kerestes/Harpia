---
signature_version: 2
task_id: HARPIA-002-CORRECTIVE-DECLARATIVE-TECHNOLOGY-CATALOG-REPAIR
kind: corrective
status: deprecated
date: '2026-12-02'
module: legacy-archive
objective: Correct only the six accepted YAML deviations from the origin task so the
  declarative question tree and technology catalog accurately encode the operator-approved
  structure. Preserve the YAML-only scope and stop for operator evaluation after architect
  structural verification.
scope_summary: corrective declarative technology catalog repair
keywords:
- accepted
- accurately
- after
- and
- approved
- architect
- catalog
- correct
- corrective
- declarative
- deviations
- encode
- evaluation
- for
- from
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-001-DECLARATIVE-TECHNOLOGY-CATALOG-RESOURCES.md
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-003-CORRECTIVE-DATABASE-AND-NO-FRAMEWORK-CATALOG.md
accepted_findings:
- catalog-yaml-high-001
- catalog-yaml-high-002
- catalog-yaml-high-003
- catalog-yaml-medium-001
- catalog-yaml-medium-002
- catalog-yaml-medium-003
result_summary: null
verification_summary: null
source_path: null
---
# Task: corrective declarative technology catalog repair

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: operator requested correction on 2026-11-29 after the
  YAML-only stage inspection
- Origin task: `.harpia/tasks/past/001-declarative-technology-catalog-resources.md`
- Replacement task: `.harpia/tasks/current.md` (database and no-framework
  decision-tree correction)

## Objective

Correct only the six accepted YAML deviations from the origin task so the
declarative question tree and technology catalog accurately encode the
operator-approved structure. Preserve the YAML-only scope and stop for
operator evaluation after architect structural verification.

## Accepted findings in scope

- `CATALOG-YAML-HIGH-001`: resolve backend framework questions from the
  selected backend language's nested framework entries.
- `CATALOG-YAML-HIGH-002`: declare score-based technology affinity and do not
  force one language, framework, or database candidate.
- `CATALOG-YAML-HIGH-003`: add explicit domain and interface facts before
  processing and technology affinity.
- `CATALOG-YAML-MEDIUM-001`: align persistence category identifiers between
  questions and technology entries.
- `CATALOG-YAML-MEDIUM-002`: align frontend rendering-mode identifiers.
- `CATALOG-YAML-MEDIUM-003`: declare Node.js/Express server-rendered
  capability without inventing a concrete view engine.

## Context and approved decisions

- Read `AGENTS.md`, `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and
  `.harpia/tasks/past/001-declarative-technology-catalog-resources.md`.
- The original task's YAML files remain the only application artifacts in
  scope.
- Backend languages are Java, C#, Python, JavaScript, and PHP.
- Frameworks remain nested under their backend language.
- Frontend remains a separate layer with `server-rendered`,
  `client-rendered`, and `hybrid` modes, plus Vanilla Web, React, and Next.js.
- Server-rendered capability is a frontend option exposed through backend
  framework metadata. Express may declare the capability while its concrete
  view engine remains unresolved.
- PostgreSQL, SQLite, MongoDB, and MySQL are primary stores. Redis remains an
  auxiliary cache/session/queue store.
- There is no `combinations.yml`, no domain-to-stack mapping, and no complete
  precomputed stack.
- Skill references remain identifiers only.
- The operator requested a stage gate: after correction, the architect must
  inspect the YAMLs and only then present the satisfactory result for operator
  review. No reviewer, optional gate, context handoff, or promotion is
  launched automatically in this corrective stage.

## Scope and non-goals

### Included

- Correct `catalog/stacks/questions.yml`.
- Correct `catalog/stacks/technologies.yml`.
- Preserve all approved technologies and skill-reference levels.
- Preserve the absence of complete combinations.

### Excluded

- Any file outside the two YAML files and this task record.
- Python models, catalog loader, MCP tools, decider client, or runtime logic.
- New languages, frameworks, databases, view engines, or skills.
- Application tests, package-data changes, templates, agents, context, or
  documentation changes.
- Compatibility decisions between a complete backend/frontend/database choice.

## Permitted files

- `catalog/stacks/questions.yml`
- `catalog/stacks/technologies.yml`

The architect may update this task record for evidence and disposition.

## Acceptance criteria

- [ ] Backend framework question references the selected language's nested
      frameworks and has no unresolved `backend_frameworks` source.
- [ ] Backend language, framework, and primary database affinity questions
      declare the approved score response and preserve multiple candidates.
- [ ] Domain and interface questions precede processing and technology
      affinity questions.
- [ ] Persistence choice identifiers exactly match technology category
      identifiers.
- [ ] Frontend rendering-mode identifiers exactly match between both YAMLs.
- [ ] Express declares server-rendered capability without a fabricated view
      engine identifier.
- [ ] All origin-task acceptance criteria not covered by the six findings remain
      true.
- [ ] No combinations section or domain-to-technology mapping is introduced.
- [ ] No files outside the whitelist are changed.

## Verification

- `uv run python - <<'PY' ... PY` — parse both YAML files and validate schema
  version, unique identifiers, question ordering, source references, nested
  framework references, aligned category/mode identifiers, frontend references,
  skill-reference presence, Express server-rendered capability, and absence of
  a combinations section.
- `git diff --check` — exit code 0.
- `git status --short` — only the two YAML files and the active corrective task
  record are changed.
- A manual architect inspection must confirm that all six origin findings are
  resolved and no new scope has appeared.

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

- The YAML schema still precedes its future Python loader and models.
- The concrete Node.js server-side view engine remains unresolved by design.
- Future skill paths and metadata remain outside this correction.
- Package-data inclusion remains deferred.
- The operator's stage gate skips independent review, optional gates, context
  handoff, and promotion until a later explicit decision.

## Completion evidence

The `python-implementer` completed the corrective YAML stage and reported that
all six accepted corrections were applied. It also reported successful PyYAML,
structural, whitespace, and final-newline checks. No application behavior
tests were run.

Architect verification:

- The exact structural command
  `uv run python - <<'PY' ... PY` validated schema versions, ordered domain and
  interface facts, score-based multi-candidate affinity, nested framework
  source, aligned persistence categories, aligned rendering identifiers,
  Express server-rendered capability, skill references, and absence of a
  combinations section. Exit code: 0.
- The exact whitespace and final-newline loop for both YAML files passed.
- `git diff --check` exit code: 0.
- `git status --short` showed the two YAML resources and the archived
  governance task record. The active task record is local task state and is
  not shown by the repository status configuration.
- Manual inspection found no remaining deviation within the six accepted
  correction findings. No combinations, domain-to-technology mapping, new
  technology, view engine, or application file was introduced.

The operator's stage gate remains active. No independent reviewers, optional
gates, context handoff, promotion, application tests, Ruff, mypy, or wheel
build were launched.

## Deviation report and operator disposition

No independent review has been launched. No confirmed deviation remains
within the accepted correction scope. The result is decision-pending for the
operator's review; it has not been promoted.

## Corrective disposition

On 2026-11-29 the operator requested two additional corrections after
reviewing the satisfactory YAML-only result:

- database category selection must open a database-specific tree, must not
  infer PostgreSQL or MySQL from `relational_sql`, must preserve SQLite's
  desktop/embedded roles, and may auto-select a category with one concrete
  option;
- every backend language must expose `no-framework` alongside its framework
  options, including languages with only one currently listed framework.

The replacement task is limited to these two declarative corrections. The
previous correction evidence and stage-gate disposition remain immutable in
this archived record.
