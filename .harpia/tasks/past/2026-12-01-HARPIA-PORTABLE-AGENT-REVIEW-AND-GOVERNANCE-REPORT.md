---
signature_version: 2
task_id: HARPIA-PORTABLE-AGENT-REVIEW-AND-GOVERNANCE-REPORT
kind: standard
status: under-review
date: '2026-12-01'
module: legacy-archive
objective: Replace the placeholder canonical `reviewer` and `reviewer-2` resources
  with portable, read-only, semantically equivalent independent-review contracts and
  materialize them for the selected harness with the correct optional model assignment.
scope_summary: configure portable independent reviewers and dynamic model materialization
keywords:
- '2'
- and
- assignment
- canonical
- configure
- contracts
- correct
- dynamic
- equivalent
- for
- harness
- independent
- materialization
- materialize
- model
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-01-HARPIA-CORRECT-REVIEWER-MATERIALIZATION-AND-FOCUSED-COVERAGE.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: configure portable independent reviewers and dynamic model materialization

## Status and authorization

- Status: under-review
- Type: standard
- Authorization: The operator explicitly authorized the canonical cycle on
  2026-12-01 by requesting that the completed prior task be moved to
  `.harpia/tasks/past/`, this task be written, and the developer be called
  before stopping for operator inspection.
- Origin task: none
- Replacement task: none

## Objective

Replace the placeholder canonical `reviewer` and `reviewer-2` resources with
portable, read-only, semantically equivalent independent-review contracts and
materialize them for the selected harness with the correct optional model
assignment.

## Context and approved decisions

- All maintained agent, task, test, and context content must be written in
  English.
- `reviewer` and `reviewer-2` are the two general independent reviewers used by
  the canonical Harpia cycle.
- Both reviewers must begin by reading the active task and verifying whether the
  requested work was delivered.
- Both reviewers have the same objective, authority, scope, checklist, severity
  vocabulary, and read-only boundary.
- Their wording may differ substantially, but the semantic contract must remain
  equivalent. Differences may vary the order of analysis, examples, and
  investigation prompts; they must not create different roles or capabilities.
- Both reviewers complete their reports independently. Neither reviewer reads,
  receives, or confronts the other reviewer's report. The architect alone
  consolidates independent reports.
- The canonical library resources remain model-neutral. A `model` field must be
  injected only into a native harness artifact during project materialization.
- Reviewer model precedence is:
  1. models declared in the project configuration;
  2. installation `harness.model_preferences` when the project declares none;
  3. no model field when neither source contains a model.
- One available model is assigned to both reviewers. Two available models are
  assigned in declaration order, one to each reviewer.
- The Ollaya decider model is not a reviewer-model fallback.
- OpenCode, Codex, and Claude Code require harness-specific native renderings;
  canonical frontmatter must not be copied as if it were a native contract.
- Existing native reviewer targets are preserved and are not overwritten.
- The prior completed task was moved without rewriting its historical content to
  `.harpia/tasks/past/2026-11-30-portable-agent-roles-and-context-governance.md`.

## Scope and non-goals

### Included

- Replace `libraries/agents/reviewer.md` with the complete portable reviewer
  contract.
- Replace `libraries/agents/reviewer-2.md` with a semantically equivalent
  contract whose wording and analytical presentation are meaningfully varied.
- Add bounded reviewer-agent materialization for OpenCode, Codex, and Claude
  Code.
- Resolve reviewer models from project declarations, then installation
  preferences, while omitting `model` when no model is available.
- Preserve the existing maximum of two project agent declarations. Existing
  initialization behavior that rejects more than two configured project-model
  choices remains unchanged.
- Stop synthesizing `decider.model` as a project agent when no harness model
  preference exists; an initialized project may therefore contain zero project
  agent declarations.
- Integrate reviewer materialization into the existing bounded project
  initialization transaction.
- Add focused tests for equivalent reviewer contracts, model precedence and
  distribution, omission of absent models, all supported native formats,
  preservation of existing targets, and initialization without model
  preferences.
- Keep the existing registry schema and `read_only_review` permission profile.

### Excluded

- Creating additional reviewer roles or different reviewer permission profiles.
- Adding stack-specific reviewer rules for Java, Angular, Python, PHP, or any
  other technology.
- Adding a reviewer-to-reviewer comparison or arbitration phase.
- Adding static model identifiers to canonical library resources.
- Translating model identifiers between providers or harnesses.
- Changing the installer model-discovery contract, Ollaya decider behavior, or
  global configuration schema.
- Materializing agents other than `reviewer` and `reviewer-2`.
- Changing planner materialization semantics except where shared bounded-writing
  integration is strictly required.
- Adding native harness permission enforcement beyond the current semantic
  Harpia permission plan.
- Running independent reviews, optional gates, context handoff, promotion,
  commit, or push in this operator-directed phase.

## Permitted files

- `.harpia/tasks/current.md`
- `libraries/agents/reviewer.md`
- `libraries/agents/reviewer-2.md`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `tests/test_agent_registry.py`
- `tests/test_agent_materialization.py`
- `tests/test_init.py`
- affected `.harpia/context/**` files only during the later authorized
  context-reviewer handoff

No permission-profile, registry-schema, installer, catalog, MCP, or unrelated
application file may be changed.

## Acceptance criteria

- [ ] Both canonical reviewer resources are complete, English, portable, and
      read-only.
- [ ] Both resources begin by requiring the reviewer to read the active task and
      verify whether the requested work was delivered.
- [ ] Both resources require inspection of the task, acceptance criteria,
      relevant context, current repository, diff, and fresh verification
      evidence.
- [ ] Both resources use the same objective, authority, scope, evidence
      requirements, severity vocabulary, and non-promotion boundary.
- [ ] The resources differ in wording and analytical presentation without
      becoming different roles or assigning different capabilities.
- [ ] Neither resource instructs a reviewer to receive, compare, or confront the
      other reviewer's report.
- [ ] Findings require objective evidence, file and line references, violated
      criteria, impact, cause, possible solution, and disposition.
- [ ] The canonical resources contain no static `model` field.
- [ ] One project model is emitted to both native reviewer artifacts.
- [ ] Two project models are emitted in order, one per reviewer.
- [ ] Project models take precedence over installation preferences.
- [ ] Installation preferences are used when the project has no declarations.
- [ ] The Ollaya decider model is never used as a reviewer fallback.
- [ ] No `model` field is emitted when both sources are empty.
- [ ] OpenCode, Codex, and Claude Code use their respective native agent
      formats and paths.
- [ ] Existing native reviewer files are preserved without overwriting.
- [ ] Initialization can complete with zero project model declarations when both
      project and installation model sources are empty.
- [ ] Existing registry loading, permission resolution, planner materialization,
      writer rollback, and project policy behavior remain intact.
- [ ] No reviewer, gate, context handoff, promotion, commit, or push is performed
      in this phase.

## Verification

- `uv run pytest tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations in the terminal response. Because the operator requested inspection
immediately after the developer, the architect will not run these verification
commands or start review stages until the operator explicitly authorizes
continuation.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`, deferred by the operator
  until after inspection; their initial reports must remain isolated.
- Optional gates selected by the operator: none
- Gate selections declined by the operator: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `catalog-curator`, and
  `design-reviewer`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred by the operator until a later explicit
  authorization.

The deferred verification, independent reviews, optional gates, context
handoff, and promotion are an explicit operator-directed phase boundary. Their
absence is not evidence that the implementation passed them.

## Worktree plan

Not parallelized. Canonical reviewer text, model selection, native rendering,
and initialization transaction integration share one contract and one
changeset.

## Risks and open decisions

- Model identifiers are passed through unchanged because the selected harness
  owns their provider/model validity. This task does not invent cross-harness
  translation.
- Native renderer syntax must remain separate for OpenCode, Codex, and Claude
  Code; a format accepted by one harness must not be assumed valid for another.
- A one-model configuration intentionally produces the same model assignment for
  both reviewers; textual variation is the mechanism for reducing correlated
  analysis, not a claim of model-family diversity.
- No dynamic filesystem or native harness enforcement guarantee is added beyond
  the existing bounded project writer and semantic permission plan.

## Completion evidence

The implementer must record implementation changes and exact verification
evidence here in a later continuation. This phase ends after the implementer's
terminal report, as explicitly requested by the operator.

## Deviation report and operator disposition

No deviation report or promotion decision exists yet. The architect must stop
after receiving the implementer's report and wait for the operator's inspection
and explicit next decision.

## Correction append 1: configure portable governance gates

### Status and operator override

- Status: active
- Origin task: this task
- Authorization: The operator authorized this append on 2026-12-01 and
  explicitly requested that the developer implement only this append before
  stopping for operator review.
- Process boundary: preserve the prior reviewer implementation history and add
  only the bounded gate and architect-governance changes below.
- Review boundary: do not launch `reviewer`, `reviewer-2`, any optional gate, or
  `context-reviewer`; stop after implementation and the implementer's report.

### Included

- Replace the placeholder `qa-engineer` resource with a portable, read-only
  acceptance and regression gate.
- Replace the placeholder `security-reviewer` resource with a portable,
  read-only threat and unsafe-side-effect gate.
- Replace the placeholder `mcp-specialist` resource with a portable, read-only
  MCP schema, translation, transport, and serialization gate.
- Add `database-reviewer` as a read-only gate while preserving
  `database-specialist` as a delegated implementation agent.
- Replace the placeholder `design-reviewer` resource with a portable,
  read-only visual-evidence gate.
- Delete the distributable `catalog-curator` resource and its registry entry.
  The Harpia catalog implementation and its tests remain unchanged.
- Update the portable `architect` resource with the complete current agent
  hierarchy, gate-selection guidance, and the requirement to verify agent
  availability before delegation.
- Make the architect instructions explicit that the hierarchy is a model, not
  proof that every role is installed or available in every project or harness.
- Require the architect to avoid invoking an unavailable role, such as
  `frontend-developer` in a backend-only project without that agent available.
- Update registry/content tests for the added, removed, and governed resources.

### Excluded

- Any change to the prior reviewer resources or reviewer materialization.
- A `data-reviewer`, `big-data-reviewer`, or data-engineering gate; this is
  deferred as overengineering until Harpia has an approved data-processing
  architecture requiring it.
- Native gate materialization or gate model-assignment policy.
- Permission-profile or permission-resolver changes.
- Application, installer, catalog, MCP business behavior, scaffolding, or
  project initialization changes.
- Stack-specific, harness-specific, or project-specific gate instructions.
- Independent reviews, optional gates, context handoff, promotion, commit, or
  push in this append.

### Correction append 1 whitelist

- `.harpia/tasks/current.md`
- `libraries/agents/architect.md`
- `libraries/agents/qa-engineer.md`
- `libraries/agents/security-reviewer.md`
- `libraries/agents/mcp-specialist.md`
- `libraries/agents/database-reviewer.md`
- `libraries/agents/design-reviewer.md`
- `libraries/agents/catalog-curator.md` (delete only)
- `libraries/agents/registry.yml`
- `tests/test_agent_registry.py`
- new focused agent/content tests under `tests/` only when required

No other file may be changed.

### Correction append 1 acceptance criteria

- [ ] Every configured gate is English, portable, read-only, and uses the
      existing `read_only_review` permission profile.
- [ ] Every gate begins by reading the active task and verifying whether the
      requested work was delivered.
- [ ] Every gate inspects the task, acceptance criteria, relevant context,
      current repository, diff, and fresh verification evidence.
- [ ] Every gate stays within its own selected domain and does not broaden its
      scope into a general implementation role.
- [ ] Every gate reports objective evidence, file and line references, violated
      criteria, impact, cause, possible solution, and disposition using the
      Harpia severity vocabulary.
- [ ] `qa-engineer` covers acceptance behavior, regressions, idempotency,
      recovery, and behavioral test evidence.
- [ ] `security-reviewer` covers relevant authorization, paths, secrets,
      subprocesses, network, data exposure, and unsafe side effects without
      inventing threats unrelated to the task.
- [ ] `mcp-specialist` covers MCP schemas, adapter translation, transport,
      serialization, and protocol error boundaries, and reports when MCP is not
      applicable.
- [ ] `database-reviewer` covers relevant schema, migrations, integrity,
      transactions, concurrency, queries, indexes, isolation, and persistence
      tests without gaining implementation authority.
- [ ] `design-reviewer` covers visual evidence, accessibility, responsive
      behavior, hierarchy, and UI states only when visual scope exists.
- [ ] `database-specialist` remains a delegated implementation agent and is not
      reclassified as a gate.
- [ ] `catalog-curator` is absent from the registry and its resource is deleted;
      catalog source and validation behavior are untouched.
- [ ] No `data-reviewer` or Big Data gate is created.
- [ ] The architect resource documents user-facing, delegated, general-review,
      specialized-gate, and final-context-review roles.
- [ ] The architect resource instructs the agent to inspect the available
      registry/project/harness roles before delegation and never invoke an
      unavailable agent.
- [ ] The architect resource does not treat the hierarchy as proof of
      installation, project support, harness support, or model availability.
- [ ] Registry metadata and all changed resources remain consistent and
      loadable.
- [ ] No prior reviewer implementation file, materializer, permission file, or
      application file is changed.
- [ ] No reviewer, gate, context handoff, or promotion is performed in this
      append.

### Correction append 1 verification

- `uv run pytest tests/test_agent_registry.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations in the terminal response. The architect must not run independent
verification or launch any review stage before a new explicit operator
authorization.

### Correction append 1 agents and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator; neither reviewer may be
  launched for this append.
- Optional gates selected by the operator: none
- Context reviewer: deferred by the operator.

The skipped verification, reviews, gates, context handoff, and promotion are an
explicit operator-directed boundary and are not evidence that those stages
passed.

### Correction append 1 completion evidence

Implemented only the append whitelist:

- Updated `libraries/agents/architect.md`, `qa-engineer.md`,
  `security-reviewer.md`, `mcp-specialist.md`, `database-reviewer.md`, and
  `design-reviewer.md` with portable, read-only governance contracts.
- Added `database-reviewer` to `libraries/agents/registry.yml` with the
  existing `read_only_review` profile; retained `database-specialist` as a
  delegated implementation agent.
- Removed `catalog-curator.md` and its registry entry.
- Updated `tests/test_agent_registry.py` with registry, contract, hierarchy,
  delegated-role, and prohibited-resource assertions.
- No data or Big Data reviewer was created. Prior reviewer resources,
  materializer, permissions, application behavior, catalog implementation, and
  files outside the append whitelist were not changed by this implementation.

Verification evidence (all commands run in the repository root):

- `uv run pytest tests/test_agent_registry.py` — exit 0 (8 passed).
- `uv run pytest` — exit 0 (188 passed).
- `uv run ruff check .` — first run exit 1 for one test line exceeding 88
  characters; after the scoped formatting fix, rerun exit 0 (`All checks
  passed!`).
- `uv run mypy` — exit 0 (`Success: no issues found in 60 source files`).
- `git diff --check` — exit 0 (no output).
- `uv build --wheel` — exit 0 (`Successfully built
  dist/harpia_framework-0.1.0-py3-none-any.whl`).

Warnings and limitations: the working tree contained pre-existing changes and
untracked files outside this append (including prior reviewer/materializer
work); they were preserved and not modified. No reviewer, gate, context
handoff, promotion, commit, or push was performed. The architect must stop
after receiving this report and wait for operator review.

## Correction append 2: configure the skill-ready database specialist

### Status and operator override

- Status: active
- Origin task: this task
- Authorization: The operator authorized this append on 2026-12-01 and
  requested that the developer implement only the database-specialist resource
  before stopping for operator review.
- Process boundary: preserve all prior reviewer and gate append history and add
  only the bounded database-specialist resource contract and its focused tests.
- Review boundary: do not launch `reviewer`, `reviewer-2`, any optional gate, or
  `context-reviewer`; stop after implementation and the implementer's report.

### Included

- Replace the placeholder `libraries/agents/database-specialist.md` with a
  complete English, portable delegated implementation contract.
- Keep one canonical `database-specialist` role rather than creating separate
  structured and non-structured database agents.
- Make the contract skill-ready: identify the storage family and concrete
  technology first, then use the applicable approved skills when the future
  skill system makes them available.
- Cover the current catalog distinctions between relational SQL,
  document-oriented storage, and auxiliary key-value/cache storage without
  treating them as interchangeable.
- Require the agent to stop and report a missing specialization, missing
  contract, or contradictory project decision rather than inventing vendor
  behavior.
- Preserve `database-specialist` as `delegated` with the existing
  `implementation` permission profile.
- Define bounded responsibilities for schema/data-model work, migrations,
  constraints or document validation, transactions/consistency, concurrency,
  indexes/queries, idempotency, persistence tests, and recovery concerns when
  authorized by the task.
- Require task/component whitelist compliance, production TDD, isolated test
  data, safe handling of secrets, and explicit caution around destructive
  database operations.
- Keep `database-reviewer` as a separate read-only gate.
- Add focused resource-content assertions without introducing skill references
  into the current frontmatter contract.

### Excluded

- Creating `database-structured-specialist`,
  `database-non-structured-specialist`, `data-reviewer`, or Big Data agents.
- Creating or changing database skills.
- Changing the agent metadata skill-reference contract, skill loader, catalog
  resources, or native materialization.
- Adding provider- or vendor-specific claims that are not backed by selected
  skills or project context.
- Changing `database-reviewer`, permissions, application behavior, installer,
  MCP behavior, scaffolding, or project initialization.
- Independent reviews, optional gates, context handoff, promotion, commit, or
  push in this append.

### Correction append 2 whitelist

- `.harpia/tasks/current.md`
- `libraries/agents/database-specialist.md`
- `tests/test_agent_registry.py`
- new focused agent/content tests under `tests/` only when required

No other file may be changed.

### Correction append 2 acceptance criteria

- [ ] `database-specialist` remains a delegated implementation agent with the
      existing `implementation` permission profile.
- [ ] The resource is English, portable, and bounded by the active task,
      permitted files, component scope, project context, and effective plan.
- [ ] The resource requires reading the active task and relevant project
      context before implementation.
- [ ] The resource identifies the storage family and concrete technology before
      proposing or implementing database behavior.
- [ ] The resource distinguishes relational SQL, document-oriented, and
      auxiliary key-value/cache concerns.
- [ ] The resource is explicitly prepared to consume future technology and
      family skills without inventing a skill loader or declaring unsupported
      current skill references.
- [ ] The resource stops and reports a blocker when the required technology
      knowledge, contract, project decision, or skill is unavailable or
      contradictory.
- [ ] The resource covers schema/data-model changes, migrations, integrity,
      validation, consistency, transactions or atomicity, concurrency,
      indexes/queries, idempotency, and persistence tests when applicable.
- [ ] The resource requires production RED, GREEN, and REFACTOR evidence for
      behavior changes and does not silently bypass TDD.
- [ ] The resource requires isolated test data and prohibits destructive
      database operations without explicit task and operator authorization.
- [ ] The resource does not implement unrelated adapters, business features,
      infrastructure, or application code outside its authorized component.
- [ ] The resource keeps implementation authority separate from
      `database-reviewer`'s read-only gate authority.
- [ ] No second database implementation role, data reviewer, or Big Data agent is
      created.
- [ ] The registry remains consistent and the focused content tests pass.
- [ ] No reviewer, gate, context handoff, or promotion is performed in this
      append.

### Correction append 2 verification

- `uv run pytest tests/test_agent_registry.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The implementer must record exact commands, exit codes, warnings, and
limitations in the terminal response. The architect must not run independent
verification or launch any review stage before a new explicit operator
authorization.

### Correction append 2 agents and context

- Implementer: `python-implementer`
- Independent reviewers: deferred by the operator; neither reviewer may be
  launched for this append.
- Optional gates selected by the operator: none
- Context reviewer: deferred by the operator.

The skipped verification, reviews, gates, context handoff, and promotion are an
explicit operator-directed boundary and are not evidence that those stages
passed.

### Correction append 2 completion evidence

The implementer must record the changed whitelist, exact verification evidence,
warnings, and limitations here after implementation. The architect must stop
after receiving that report and wait for operator review.

## Review authorization after implementation

### Status and operator decision

- Status: under-review
- Authorization: The operator authorized the review cycle on 2026-12-01 and
  explicitly selected only `reviewer` and `reviewer-2`; no optional gates are
  selected.
- Review scope: inspect the current task, complete changeset, acceptance
  criteria, agent hierarchy, agent convenience for the intended roles,
  pertinence and portability of agent text, registry consistency, reviewer and
  gate boundaries, database-specialist skill readiness, architect availability
  guidance, and the reviewer materialization/init behavior affected by this
  task.
- Review objective: identify confirmed deviations and propose evidence-based
  improvements where the agent roles or instructions are unclear, unsuitable,
  contradictory, overly broad, or missing an important boundary.
- Isolation: the two initial reports must remain independent. Neither reviewer
  may receive, read, or infer the other reviewer's report before completing its
  own initial review.
- Optional gates selected by the operator: none.
- Context reviewer: deferred until the operator decides the consolidated
  deviation report.

### Architect verification evidence

Fresh architect verification was run after implementation, before review:

- `uv run pytest tests/test_agent_registry.py` — exit 0; 9 passed.
- `uv run pytest` — exit 0; 189 passed in 11.45 seconds.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 60 source files.
- `git diff --check` — exit 0; no output.
- `uv build --wheel` — exit 0; wheel built successfully.

No warnings were emitted by the fresh architect verification. Pre-existing
untracked or out-of-scope working-tree files were preserved and are not part of
the task. The implementer-reported earlier focused-test and Ruff failures were
corrected before this fresh architect run.

### Review execution boundary

- Implementer: complete.
- Reviewers: `reviewer` and `reviewer-2`, launched independently.
- Optional gates: none.
- Context handoff: not yet authorized.
- Promotion: not authorized.

## Independent review reports and consolidated deviation report

### Review execution

- `reviewer` completed its independent initial review.
- `reviewer-2` completed its independent initial review using the model declared
  by the local harness file: `mimo/mimo-v2.6-pro`.
- The initial `reviewer-2` attempts using unavailable or cancelled model
  sessions were not treated as review evidence. The successful attempt used the
  configured model after the operator corrected its availability.
- No optional gates were launched.
- The initial reports remained isolated. `reviewer-2` did not read or receive
  the `reviewer` report before completing its own review.
- Reviewer model-family diversity is not claimed. `reviewer-2` identified the
  Mimo family; the implementer and `reviewer` model families were not exposed.
- No reviewer modified files, created tasks, committed, pushed, promoted, or
  performed a context handoff.
- Fresh architect verification before review passed: focused registry tests
  (9), full suite (189), Ruff, mypy, `git diff --check`, and wheel build.

### Reviewer independent report

- `REV-MAT-001` — Medium: OpenCode and Claude Code model values are interpolated
  into YAML frontmatter without string quoting. Valid model identifiers such as
  quoted `true`, `null`, `[foo]`, or `{foo: bar}` can be parsed as non-string
  YAML values or invalid syntax. Source:
  `src/harpia/agents/materialization.py:56-58,72-78`. The reviewer recommended
  explicit YAML-string serialization and special-value tests.
- `REV-TEST-002` — Low: focused coverage does not test reviewer contract
  equivalence, project-over-installation precedence, existing reviewer-target
  preservation, or zero-model end-to-end initialization. Source:
  `tests/test_agent_materialization.py:6-36` and `tests/test_init.py`. The
  reviewer recommended adding those cases.
- `ARCH-TEXT-003` — Informational: the architect availability guidance repeats
  the same sentence. Source: `libraries/agents/architect.md:163-165`.

The reviewer confirmed the role hierarchy, read-only gate contracts,
database-specialist/database-reviewer separation, catalog-curator removal,
reviewer independence, model precedence behavior, and no-data-reviewer
decision. It classified stale local harness copies and historical catalog
references as out of scope.

### Reviewer-2 independent report

- `R2-01` — High: Codex materialization writes `instructions` instead of the
  native required `developer_instructions` key. Source:
  `src/harpia/agents/materialization.py:68`. The reviewer verified the Codex
  custom-agent schema against published documentation and recommended emitting
  `developer_instructions` plus format-specific schema tests.
- `R2-02` — Medium: focused materialization coverage is incomplete. It lacks
  project-over-installation precedence, reviewer contract equivalence,
  existing-target preservation, zero-model initialization, and complete
  per-harness omission/schema assertions. Source:
  `tests/test_agent_materialization.py:1-36` and `tests/test_init.py`. The
  reviewer independently probed the underlying behavior and found those paths
  working, but not protected by the required tests.
- `R2-03` — Low: the architect availability sentence is duplicated and
  wrapping is inconsistent. Source: `libraries/agents/architect.md:163-165`.
- `R2-04` — Low: both canonical reviewers expose the same frontmatter
  description, making them indistinguishable in a harness agent picker. Source:
  `libraries/agents/reviewer.md:3` and `libraries/agents/reviewer-2.md:3`.
- `R2-05` — Informational: reviewer resources omit the explicit statement that
  the resolved `read_only_review` permission plan is authoritative. Source:
  `libraries/agents/reviewer.md:14` and `reviewer-2.md:13-14`.
- `R2-06` — Informational: canonical descriptions are interpolated into native
  YAML frontmatter without quoting. Source:
  `src/harpia/agents/materialization.py:56,73-74`.
- `R2-07` — Informational environment limitation: ignored local `.opencode`
  copies are stale relative to canonical resources. This is consistent with
  the documented absence of an import/render command and is outside the task
  whitelist.

Reviewer-2 confirmed the remaining acceptance criteria, including role
hierarchy, availability guidance, database boundaries, catalog removal, gate
scope, model precedence, target preservation, and rollback integration.

### Consolidated findings

#### High

##### HARPIA-CURRENT-HIGH-001 — Codex reviewer artifacts use the wrong instruction key

- **Source:** `reviewer-2` (`R2-01`).
- **File and line:** `src/harpia/agents/materialization.py:68`.
- **Violated criterion:** Native OpenCode, Codex, and Claude Code artifacts must
  use their respective native agent formats.
- **Evidence:** Codex output contains `instructions = ...`, while the documented
  custom-agent schema requires `developer_instructions`.
- **Cause:** The renderer uses a non-native key when mapping the canonical body
  into Codex TOML.
- **Impact:** Codex may reject or ignore generated reviewer agents, leaving one
  of the three supported harnesses without functional reviewers.
- **Potential solution:** Emit `developer_instructions` and add a Codex schema
  assertion to the focused tests.
- **Disposition:** Confirmed deviation; corrective decision pending. Promotion
  must not be inferred from the passing current suite.

#### Medium

##### HARPIA-CURRENT-MEDIUM-001 — Model values are not safely quoted in YAML

- **Source:** `reviewer` (`REV-MAT-001`).
- **File and line:** `src/harpia/agents/materialization.py:56-58,72-78`.
- **Violated criterion:** Configured model identifiers must be emitted correctly
  and unchanged in native artifacts.
- **Evidence:** OpenCode and Claude Code model values are inserted as unquoted
  YAML scalars; YAML-special string values can become booleans, nulls,
  collections, or invalid syntax.
- **Cause:** Direct f-string interpolation instead of explicit YAML scalar
  serialization.
- **Impact:** A valid Harpia model preference can produce an invalid or
  semantically altered reviewer artifact.
- **Potential solution:** Serialize the frontmatter mapping with explicit
  string quoting and test YAML-special identifiers.
- **Disposition:** Confirmed deviation; corrective decision pending.

##### HARPIA-CURRENT-MEDIUM-002 — Required focused test coverage is incomplete

- **Source:** Both reviewers (`REV-TEST-002`, `R2-02`); consolidated at the
  higher reported severity.
- **File and line:** `tests/test_agent_materialization.py:1-36`;
  `tests/test_init.py`; `tests/test_agent_registry.py`.
- **Violated criterion:** The task requires focused tests for contract
  equivalence, model precedence/distribution, absent models, all native
  formats, preservation, and zero-model initialization.
- **Evidence:** The current focused tests do not cover project-over-installation
  precedence, reviewer-text equivalence, existing reviewer-target preservation,
  zero-model initialization, or complete per-harness schema/omission behavior.
  The Codex key defect passed because no native schema assertion exists.
- **Cause:** Tests cover primary paths but not the full declared acceptance
  surface.
- **Impact:** Materialization regressions can pass the suite unnoticed.
- **Potential solution:** Add focused tests for every omitted criterion and
  assert native keys separately for OpenCode, Codex, and Claude Code.
- **Disposition:** Confirmed deviation; corrective decision pending. The
  reviewers' probes indicate several underlying behaviors work, but probes do
  not replace repository regression tests.

#### Low

##### HARPIA-CURRENT-LOW-001 — Architect availability guidance is duplicated

- **Source:** Both reviewers (`ARCH-TEXT-003`, `R2-03`).
- **File and line:** `libraries/agents/architect.md:163-165`.
- **Violated criterion:** The portable architect contract should be clear and
  polished.
- **Evidence:** The sentence about documented hierarchy entries not proving
  availability appears twice consecutively.
- **Cause:** Duplicate insertion during the governance update.
- **Impact:** No functional impact; reduced clarity.
- **Potential solution:** Remove one copy and normalize wrapping.
- **Disposition:** Confirmed non-blocking editorial deviation; operator
  disposition pending.

##### HARPIA-CURRENT-LOW-002 — Reviewer descriptions are identical

- **Source:** `reviewer-2` (`R2-04`).
- **File and line:** `libraries/agents/reviewer.md:3`;
  `libraries/agents/reviewer-2.md:3`.
- **Violated criterion:** No explicit acceptance failure; this concerns
  harness-visible role distinguishability.
- **Evidence:** Both descriptions are `Independent read-only implementation
  reviewer.` while the body text differs.
- **Cause:** Description normalization removed the second-review distinction.
- **Impact:** Harness selectors may display two indistinguishable reviewer
  entries even though their bodies are intentionally varied.
- **Potential solution:** Use semantically equivalent descriptions that identify
  the first and second independent reviewer.
- **Disposition:** Non-blocking improvement; operator decision pending.

#### Informational

##### HARPIA-CURRENT-INFO-001 — Reviewer permission anchoring is implicit

- **Source:** `reviewer-2` (`R2-05`).
- **File and line:** `libraries/agents/reviewer.md:14`;
  `libraries/agents/reviewer-2.md:13-14`.
- **Violated criterion:** No explicit acceptance failure; consistency with other
  read-only resources.
- **Evidence:** The reviewer texts prohibit edits but do not repeat that the
  resolved `read_only_review` plan is authoritative.
- **Cause:** The resource rewrite focused on workflow and evidence.
- **Impact:** Slightly weaker textual anchoring; typed permissions still enforce
  the actual boundary.
- **Potential solution:** Add the standard permission-authority sentence.
- **Disposition:** Informational improvement; operator decision pending.

##### HARPIA-CURRENT-INFO-002 — Native descriptions are not YAML-quoted

- **Source:** `reviewer-2` (`R2-06`).
- **File and line:** `src/harpia/agents/materialization.py:56,73-74`.
- **Violated criterion:** No current acceptance failure for the existing
  descriptions; future materialization robustness.
- **Evidence:** Descriptions are interpolated as unquoted YAML scalars.
- **Cause:** Direct string interpolation.
- **Impact:** A future description containing YAML-sensitive syntax could
  invalidate frontmatter.
- **Potential solution:** Use explicit YAML scalar serialization.
- **Disposition:** Informational hardening suggestion; operator decision pending.

### Rejected, out-of-scope, and environment observations

- Stale ignored `.opencode` copies are an existing harness import/render
  limitation, not a deviation in the canonical tracked resources.
- Historical references to `catalog-curator` in past/future task records are
  preserved history and outside the append whitelist.
- No Critical finding was reported.
- No optional gate was selected or launched.
- Model-family diversity between implementer and reviewers could not be
  established; this is an environment limitation, not a code finding.

### Operator disposition required

The consolidated report contains confirmed High and Medium deviations.
Correction, acceptance with residual risk, or another disposition remains the
operator's decision. No correction, context handoff, or promotion has started.

## Operator correction authorization

- Status: deprecated
- Authorization: The operator authorized a corrective cycle on 2026-12-01
  after reviewing the consolidated independent reports.
- Replacement task: `.harpia/tasks/current.md`, the correction-only task created
  from this archived record.
- Accepted correction findings:
  `HARPIA-CURRENT-HIGH-001`, `HARPIA-CURRENT-MEDIUM-001`, and
  `HARPIA-CURRENT-MEDIUM-002`.
- Correction boundary: only the Codex native instruction-key defect, YAML model
  serialization defect, and the directly related missing focused tests are
  accepted into the corrective scope.
- Deferred residual observations:
  `HARPIA-CURRENT-LOW-001`, `HARPIA-CURRENT-LOW-002`,
  `HARPIA-CURRENT-INFO-001`, and `HARPIA-CURRENT-INFO-002` are not included in
  the correction task and are not described as resolved.
- No correction was applied to this archived record. Its prior history,
  independent reports, and consolidated disposition are preserved.
