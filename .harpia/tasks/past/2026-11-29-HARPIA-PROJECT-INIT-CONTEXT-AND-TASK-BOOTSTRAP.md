---
signature_version: 2
task_id: HARPIA-PROJECT-INIT-CONTEXT-AND-TASK-BOOTSTRAP
kind: continuation
status: promoted
date: '2026-11-29'
module: legacy-archive
objective: 'Revise the project initialization bootstrap so a fresh `harpia init` creates
  a usable project control plane: `.harpia/project.yml`, the five core context documents,
  the initial task structure, and the canonical root `AGENTS.md`.'
scope_summary: project init context and task bootstrap
keywords:
- a
- agents
- and
- bootstrap
- canonical
- context
- control
- core
- creates
- documents
- five
- fresh
- harpia
- init
- initial
origin_task: operator-directed process review before the MCP workflow
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: project init context and task bootstrap

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-29)
- Origin task: operator-directed process review before the MCP workflow
- Replacement task: none

## Objective

Revise the project initialization bootstrap so a fresh `harpia init` creates a
usable project control plane: `.harpia/project.yml`, the five core context
documents, the initial task structure, and the canonical root `AGENTS.md`.

The generated context must remain factual and concise. The context index must
describe optional domain documents without creating empty files. Obsolete local
`.harpia/agents/` and `.harpia/skills/` template content must be removed because
native agents and skills are materialized in harness-specific locations.

## Context and approved decisions

- `harpia init` is the project bootstrap boundary.
- `AGENTS.md` is the only generated project instruction entrypoint. No
  `CLAUDE.md` is generated.
- Claude Code compatibility is provided by its support for `AGENTS.md`.
- The five core context files are:
  `.harpia/context/index.md`, `current_state.md`, `architecture.md`,
  `modules.md`, and `decisions.md`.
- The context index lists optional domains such as `api.md`, `data.md`,
  `db.md`, `security.md`, `operations.md`, `testing.md`, and
  `integrations.md` with an initial `Not created` status.
- Optional context files are not created empty during initialization.
- The initial templates are static. `.harpia/project.yml` remains the source
  of structured project metadata.
- Initialization must create the task structure with `current.template.md`,
  `README.md`, and `future/`, `backlog/`, and `past/` README files, but must
  not create `.harpia/tasks/current.md`.
- Existing user-owned `AGENTS.md`, `CLAUDE.md`, harness directories, and
  approved starter files remain preserved.
- Maintained and generated starter technical content is written in English.
- The planner, MCP operations, catalog entries, stack selection, and stack
  implementation are outside this task.
- Operator-directed scope adjustment: the operator removed the two obsolete
  `templates/project/.harpia/agents/` and `.harpia/skills/` package-data
  entries from `pyproject.toml` after the initial wheel verification failed.
  This is the only `pyproject.toml` change authorized for this task.

## Scope

### Included

- Update the project context templates under `templates/project/.harpia/context/`.
- Update `templates/project/AGENTS.md` to route agents to the project context
  and state stable bootstrap rules.
- Materialize the task template structure during `harpia init`.
- Remove obsolete `templates/project/.harpia/agents/` and
  `templates/project/.harpia/skills/` content.
- Extend initialization tests for generated files, content, preservation,
  rollback, and absence of obsolete directories.
- Update affected Harpia context documentation.

### Excluded

- Planner behavior or planner context generation.
- MCP adapter schemas or MCP business tools.
- Stack catalog definitions or stack selection.
- Stack scaffolding and application file generation.
- Generation or modification of `CLAUDE.md`.
- Changes to global configuration or project registry behavior.
- Changes to native harness planner or skill rendering.
- Creation of `.harpia/tasks/current.md` during `harpia init`.
- Dynamic model-generated context.

## Permitted files

- `src/harpia/engine/use_cases/initialize_project.py`
- `templates/project/AGENTS.md`
- `templates/project/.harpia/context/**`
- `templates/project/.harpia/tasks/**`
- deletion of `templates/project/.harpia/agents/**`
- deletion of `templates/project/.harpia/skills/**`
- `pyproject.toml` only for removal of the two obsolete deleted-template
  package-data entries, under the operator-directed scope adjustment above
- `tests/test_init.py`
- tests directly covering project template/bootstrap behavior
- affected `.harpia/context/**`
- this active task file

Do not modify application planner, MCP, catalog, library, or native harness
resources outside the paths listed above.

## Acceptance criteria

- [ ] A fresh `harpia init` creates `.harpia/project.yml`.
- [ ] A fresh `harpia init` creates all five core context documents.
- [ ] `index.md` identifies the core documents and lists the approved optional
      context domains with `Not created` status.
- [ ] `index.md` explains domain-focused context organization and instructs
      maintainers to register new context documents there.
- [ ] `current_state.md` describes only verified initial bootstrap facts.
- [ ] `architecture.md`, `modules.md`, and `decisions.md` explicitly
      distinguish initial, planned, implemented, and unresolved information
      where applicable.
- [ ] A fresh `harpia init` creates `.harpia/tasks/README.md`,
      `.harpia/tasks/current.template.md`, and README files under `future/`,
      `backlog/`, and `past/`.
- [ ] A fresh `harpia init` does not create `.harpia/tasks/current.md`.
- [ ] A fresh `harpia init` creates the canonical root `AGENTS.md` when it is
      absent.
- [ ] The generated `AGENTS.md` points to `.harpia/context/index.md`, routes
      relevant context reads, and does not contain premature planner, stack, or
      unavailable-reviewer requirements.
- [ ] The generated `AGENTS.md` contains the approved English-language rule
      without requiring user-facing product content to be translated.
- [ ] Optional context files are not created empty.
- [ ] `templates/project/.harpia/agents/` and
      `templates/project/.harpia/skills/` are no longer present.
- [ ] Existing `AGENTS.md`, `CLAUDE.md`, harness directories, and approved
      starter files remain unchanged.
- [ ] Initialization remains bounded, deterministic, and rollback-safe when
      materialization fails.
- [ ] No planner, MCP, catalog, or stack behavior changes are introduced.

## Verification

- `uv run pytest tests/test_init.py tests/test_project_writer.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel --out-dir /tmp/opencode/harpia-init-build`

The architect must record the exact commands, exit codes, warnings, and
environmental limitations after implementation.

## Agents, review, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Selected optional gates:
  - `qa-engineer`
  - `catalog-curator`
- Not selected for this cycle:
  - `security-reviewer`
  - `mcp-specialist`
- Model-family availability and any diversity limitation must be disclosed.
- Context reviewer: required after implementation, tests, and independent
  review, before task promotion.

## Worktree plan

Not parallelized. Initialization code, templates, deletions, and tests share
one contract and should be implemented and reviewed as one changeset.

## Risks and open decisions

- The task structure may be mistaken for authorization; generated README files
  must state that future and backlog files do not authorize implementation.
- Existing user instruction files must remain untouched even when their content
  differs from the generated template.
- Template deletion must not remove canonical libraries or native harness
  materialization resources.
- The initial wheel failure was observed before the operator's package-data
  correction; a fresh wheel build is required and the pre-correction failure
  must remain recorded as historical verification evidence.
- Structural tests should verify the bootstrap contract without making normal
  prose refinements brittle.
- The current project registry and planner materialization behavior must remain
  unchanged.

## Completion evidence

Implementation completed within the approved task scope plus the operator-directed
`pyproject.toml` package-data adjustment recorded above.

Fresh architect verification after that adjustment:

- `uv run pytest tests/test_init.py tests/test_project_writer.py` — exit code 0;
  16 passed in 0.58 seconds.
- `uv run pytest` — exit code 0; 112 passed in 9.60 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 45 source files.
- `git diff --check` — exit code 0.
- `uv build --wheel --out-dir /tmp/opencode/harpia-init-build` — exit code 0;
  wheel created successfully.

The first wheel attempt occurred before the operator removed the obsolete
package-data entries and returned exit code 2 because the deleted
`.harpia/agents/README.md` and `.harpia/skills/README.md` files were still
referenced. That pre-correction failure is retained as historical evidence, not
as a current build failure.

No warnings were emitted by the declared verification commands. Real external
harness and MCP interoperability was not exercised; validation used local
fixtures and temporary directories.

Independent reports received:

- `reviewer`: no functional acceptance defect; reported stale root context,
  incomplete task evidence, and the historical whitelist deviation.
- `reviewer-2`: no functional acceptance defect; reported the historical
  whitelist deviation, stale test-count context, and incomplete task evidence.
- `qa-engineer`: behavioral QA passed; reported the historical whitelist
  deviation and stale test-count context.
- `catalog-curator`: catalog and stack-template boundaries passed; reported the
  historical whitelist deviation and pre-correction packaging evidence.

Cross-family review diversity could not be confirmed. Reviewer 2 identified its
family as OpenAI GPT-5.6 Luna; implementer and reviewer 1 family diversity was
not established.

## Deviation report and operator disposition

The operator approved the context update and promotion after independent review,
QA, catalog review, fresh verification, and the final context handoff on
2026-11-29. No corrective cycle was opened.

### Medium

#### HARPIA-INIT-MEDIUM-001 — Root project context has stale verification facts

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer`.
- **File and line:** `.harpia/context/current_state.md:104-110`.
- **Violated criterion:** Maintained project context must remain factual; the
  affected context must reflect the verified current state.
- **Evidence:** The context states that the full suite passed with 111 tests
  and that wheel packaging passed, while the fresh task verification collected
  112 tests. The first wheel attempt failed before the operator's package-data
  correction; the current wheel build passes.
- **Cause:** The root Harpia context was not updated after the new test and the
  packaging correction.
- **Impact:** Maintainers may rely on an outdated test count and an incomplete
  description of the packaging verification history.
- **Potential solution:** Update the affected root context with the current
  112-test result and the corrected wheel verification, retaining the
  pre-correction failure only as historical limitation evidence.
- **Disposition:** Resolved by the final `context-reviewer` handoff. The root
  context now records 112 tests and the corrected wheel verification, including
  the pre-correction failure as historical evidence. No runtime defect was
  found.

#### HARPIA-INIT-MEDIUM-002 — Operator package-data change exceeded the original whitelist

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, and
  `catalog-curator`.
- **File and line:** `pyproject.toml:45-61`; original whitelist at
  `.harpia/tasks/current.md:76-89` before the operator-directed amendment.
- **Violated criterion:** The original task whitelist did not include
  `pyproject.toml`.
- **Evidence:** The diff removes the two obsolete package-data entries for
  `templates/project/.harpia/agents/README.md` and
  `templates/project/.harpia/skills/README.md`.
- **Cause:** The operator made the packaging correction after the initial wheel
  build failed because those deleted files were still referenced.
- **Impact:** The original changeset exceeded its initial file whitelist, even
  though the correction was technically required to package the approved
  template deletion.
- **Potential solution:** Record the operator override, amend the active task
  whitelist to permit only those two package-data removals, and rerun all
  verification commands.
- **Disposition:** Accepted operator override. The narrow whitelist amendment is
  recorded in this task, and fresh verification passes. No corrective cycle is
  requested.

#### HARPIA-INIT-MEDIUM-003 — Completion evidence was not initially persisted

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer`.
- **File and line:** `.harpia/tasks/current.md:174-180` before this
  consolidation.
- **Violated criterion:** The architect must record exact verification
  commands, exit codes, warnings, limitations, and review dispositions.
- **Evidence:** The task initially retained placeholder completion and
  deviation sections after implementation and review reports were available.
- **Cause:** The verification and review evidence had not yet been copied into
  the active task record.
- **Impact:** The task record was temporarily not auditable from the repository.
- **Potential solution:** Persist the fresh verification evidence, historical
  packaging limitation, review reports, model-family limitation, and ordered
  deviation report in the task.
- **Disposition:** Resolved by recording the evidence and ordered report in this
  task. No corrective cycle is requested.

### Informational

#### HARPIA-INIT-INFORMATIONAL-001 — Catalog boundaries remained unchanged

- **Source:** `catalog-curator`.
- **File and line:** No changed catalog file.
- **Violated criterion:** None.
- **Evidence:** No files under `catalog/` or `templates/stacks/` were changed.
- **Cause:** The task stayed within project bootstrap templates and
  initialization.
- **Impact:** None.
- **Potential solution:** None.
- **Disposition:** Non-finding; accepted.

#### HARPIA-INIT-INFORMATIONAL-002 — Review-family diversity was unavailable

- **Source:** `reviewer-2` and architect process evidence.
- **File and line:** Not applicable.
- **Violated criterion:** None; this is a disclosed review limitation.
- **Evidence:** Reviewer 2 identified the OpenAI GPT-5.6 Luna family, while
  implementer and reviewer 1 family diversity was not established.
- **Cause:** Distinct model-family availability was not confirmed.
- **Impact:** Independent review occurred, but cross-family diversity cannot be
  claimed.
- **Potential solution:** Use independently confirmed distinct model families in
  a future cycle when available.
- **Disposition:** Environment limitation; no correction requested.

#### HARPIA-INIT-INFORMATIONAL-003 — Initial wheel failure was pre-correction evidence

- **Source:** `qa-engineer`, `reviewer`, `reviewer-2`, and
  `catalog-curator`.
- **File and line:** Historical `pyproject.toml` package-data entries at the
  original lines 48-49.
- **Violated criterion:** None in the current tree.
- **Evidence:** The first wheel attempt returned exit code 2 because it
  referenced deleted template files; the fresh post-correction wheel build
  returned exit code 0.
- **Cause:** The operator's package-data correction occurred between the two
  verification runs.
- **Impact:** None in the current artifact; the historical failure documents
  why the scope adjustment was necessary.
- **Potential solution:** Retain the pre-correction result as historical
  evidence and use the post-correction result for promotion.
- **Disposition:** Environment/process observation; accepted as recorded.

#### HARPIA-INIT-INFORMATIONAL-004 — Inherited task README skill reference

- **Source:** `reviewer-2`.
- **File and line:** `templates/project/.harpia/tasks/README.md:10-11`.
- **Violated criterion:** None; the reference predates this task and is outside
  the acceptance criteria.
- **Evidence:** The README references `parallel-worktree-orchestration`, which
  is not part of the current distributable project template resources.
- **Cause:** Inherited template text.
- **Impact:** A future project workflow may reference a skill that is not
  materialized locally.
- **Potential solution:** Review task-workflow references in a separate,
  explicitly authorized task.
- **Disposition:** Rejected as out of scope for this task; no correction
  requested.
