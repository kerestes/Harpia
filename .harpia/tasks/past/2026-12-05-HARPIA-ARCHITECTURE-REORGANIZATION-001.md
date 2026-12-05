---
signature_version: 2
task_id: HARPIA-ARCHITECTURE-REORGANIZATION-001
kind: standard
status: promoted
date: '2026-12-05'
module: architecture, agents, scaffolding, catalog, packaging
objective: Clarify Harpia's repository and runtime architecture by consolidating agent
  materialization boundaries, removing empty legacy placeholders, and documenting
  resource ownership without changing application behavior.
scope_summary: Reorganize planner/agent materialization, catalog/resource naming,
  generated artifacts, and architectural documentation while preserving runtime contracts
  and separating catalog, libraries, templates, and project governance.
keywords:
- agents
- architecture
- catalog
- packaging
- planner
- resources
- scaffolding
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Architecture reorganization implemented and promoted with three
  operator-accepted Low residual deviations.
verification_summary: Focused 78 passed; full suite 539 passed; Ruff, mypy, wheel
  build/inspection, and git diff checks passed; independent reviewers and final
  context handoff completed.
source_path: .harpia/tasks/current.md
---

# Task: Clarify repository and runtime architecture

## Lifecycle events

```yaml
events:
  - type: verification-blocked
    date: '2026-12-05'
    summary: >-
      The mandatory full suite returned 537 passed and 2 failed because the
      repository-local .harpia/project.yml marker was absent.
  - type: operator-decision
    date: '2026-12-05'
    summary: >-
      The operator authorized an append-only correction to the same task and
      instructed the same implementer session to restore the bounded repository
      project marker and rerun every declared verification command. Review may
      start only after all declared tests pass.
  - type: review-complete
    date: '2026-12-05'
    summary: >-
      Reviewer and reviewer-2 completed isolated initial reviews. Reviewer
      reported no confirmed deviations. Reviewer-2 reported three Low confirmed
      documentation/consolidation findings and three Informational observations.
  - type: operator-disposition
    date: '2026-12-05'
    summary: >-
      The operator approved promotion with the three Low findings accepted as
      residual deviations. The operator stated that other agents are working on
      their solution; no corrective cycle is authorized for this task.
  - type: context-review
    date: '2026-12-05'
    summary: >-
      The context-reviewer updated only affected context documents, preserved
      the accepted residual findings as not corrected, and reported no index
      update or new context document.
  - type: promotion
    date: '2026-12-05'
    summary: >-
      The task was promoted after passed verification, isolated independent
      reviews, operator approval with accepted residuals, and architect review
      of the context-only diff. No commit or push was performed.
```

## Status and authorization

- Status: promoted; verification, independent reviews, operator disposition,
  and final context handoff are complete.
- Type: standard
- Authorization: The operator explicitly authorized the canonical development cycle by saying “perfeito. pode pegar a task .harpia/tasks/future/019-architecture-reorganization.md e lançar o ciclo canonico de dev.” on 2026-12-05.
- Origin task: none
- Replacement task: none
- Optional gate selection: none; the operator directed progression to the
  independent reviewer pair only after the full suite passed.

## Objective

Make the repository structure communicate the implemented architecture clearly.
The implementation must preserve behavior while removing naming ambiguity between
the planner agent, planner materialization code, scaffolding, catalog resources,
distributable libraries, templates, and generated packaging artifacts.

## Context and approved decisions

- `libraries/agents/` contains canonical harness-neutral agent resources.
- `libraries/skills/` contains canonical portable skills and its strict registry.
- `catalog/stacks/` contains declarative technology-discovery questions and
  technology relationships; it is not an executable workflow catalog.
- `templates/` contains starter project and global-configuration files.
- `.harpia/` contains Harpia's own project context and task governance and must
  remain separate from distributable `libraries/`.
- The current runtime planner code is in
  `src/harpia/planner/materialization.py`, while related agent materialization is
  in `src/harpia/agents/materialization.py`.
- `catalog/workflows/` and `.harpia/workflows/` are empty local directories with
  no tracked files or runtime references.
- `src/harpia/scaffolding/planner.py`,
  `src/harpia/scaffolding/path_policy.py`,
  `src/harpia/decider/stack_resolver.py`, and
  `src/harpia/engine/results.py` currently contain placeholder docstrings and
  have no discovered production callers.
- `src/harpia_framework.egg-info/`, `build/`, and `dist/` are ignored generated
  packaging artifacts. Existing local artifacts are stale and must not be treated
  as canonical source.
- Do not create a generic `config_agentic/` directory, a generic services/functions
  layer, a workflow engine, a database, or a dynamic plugin runtime.
- The previous promoted installer task was archived before this task was opened;
  its pre-existing uncommitted installer application changes are outside this
  task's scope.

## Scope and non-goals

### Included

- Consolidate canonical planner-agent materialization under the `agents` runtime
  boundary, preferably by moving or renaming the current
  `src/harpia/planner/materialization.py` responsibility.
- Update internal imports, focused tests, module documentation, and packaging
  references after the materialization consolidation.
- Remove unreferenced placeholder modules only after confirming that no public
  import or test contract depends on them.
- Document the ownership and purpose of `catalog/`, `libraries/`, `templates/`,
  `.harpia/`, and ignored generated artifacts.
- Reconcile the current README, context module map, package metadata, and wheel
  resource list with the actual repository.
- Remove empty untracked workflow directories if they are still present; do not
  introduce a replacement workflow directory.

### Excluded

- Changing catalog data, technology support, aliases, or stack-selection behavior.
- Moving `catalog/`, `libraries/`, and `templates/` into `config_agentic/`.
- Renaming `catalog/stacks/` without a separate operator decision.
- Creating complete stack manifests, application source scaffolding, or starter
  application folders.
- Changing CLI/MCP contracts, permission semantics, harness behavior, or task
  governance rules.
- Changing the behavior of the bounded project writer.
- Modifying or reinterpreting the previous installer task's application changes.
- Commit, push, or promotion without a later explicit operator decision.

## Permitted files

- `src/harpia/planner/**` until the consolidation is complete
- `src/harpia/agents/**`
- `src/harpia/scaffolding/**`
- `src/harpia/decider/stack_resolver.py` only if confirmed unreferenced
- `src/harpia/engine/results.py` only if confirmed unreferenced
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/config/resources.py`
- `pyproject.toml`
- `MANIFEST.in`
- `tests/test_planner_materialization.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_registry.py`
- `tests/test_skill_packaging.py`
- `tests/test_catalog_resources.py`
- `tests/test_catalog_loader.py`
- `tests/test_init.py`
- `.harpia/project.yml` for the explicitly authorized repository-marker correction
- `README.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/current_state.md`
- `.harpia/context/decisions.md`

Ignored generated artifacts may be removed or regenerated for verification, but
must not be added as canonical source.

Any additional file requires prior operator approval.

## Acceptance criteria

- [ ] The repository has one clearly documented runtime boundary for canonical
  agent materialization; planner-agent materialization no longer lives in a
  semantically separate duplicate `planner` package unless an explicit
  alternative is approved.
- [ ] No production import or focused test depends on an obsolete planner path,
  removed placeholder module, or empty workflow directory.
- [ ] `scaffolding` remains the bounded file-application boundary and does not
  become a generic service/functions directory.
- [ ] `catalog/` remains declarative data, `libraries/` remains distributable
  agent/skill content, `templates/` remains starter content, and `.harpia/`
  remains project governance/context.
- [ ] No `config_agentic/` directory, workflow engine, database, plugin loader,
  or generic command manifest is introduced.
- [ ] Packaging configuration, resource lookup, README, context module map, and
  generated wheel contents agree with the canonical source tree.
- [ ] Existing application behavior is preserved; no CLI, MCP, catalog,
  permission, harness, writer, or task contract changes are introduced.
- [ ] The focused architecture/materialization tests and the complete declared
  verification suite pass.
- [ ] The missing repository-local `.harpia/project.yml` marker is restored with
  the minimal schema-version-1 Harpia project metadata required by the existing
  project-configuration contract, and the full suite passes afterward.

## Verification

- `uv run pytest tests/test_planner_materialization.py tests/test_agent_materialization.py tests/test_agent_registry.py tests/test_skill_packaging.py tests/test_catalog_resources.py tests/test_catalog_loader.py tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-architecture-build`
- Inspect the wheel for current `libraries/`, `catalog/`, and `templates/`
  resources and confirm that stale deleted resources are absent.
- `git diff --check`

Record exact commands, exit codes, warnings, and environment limitations. The
previous promoted task's verification is not evidence for this task.

## Optional gate selection

- Operator-selected optional gates: none selected yet; pending operator choice.
- Candidate gates for later operator selection: `qa-engineer`,
  `security-reviewer`, and `design-reviewer`.
- The mandatory independent reviewer pair and final context-reviewer remain
  separate from optional gate selection.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must remain isolated.
- Optional gates: pending operator selection.
- Context reviewer: required after implementation, tests, and independent review,
  before promotion.
- Model-family diversity must be disclosed from evidence and must not be assumed.

## Worktree plan

Not parallelized. The planner/agent materialization boundary, packaging
resources, tests, and documentation share imports and ownership contracts.

## Risks and open decisions

- Decide during implementation planning whether the planner materialization code
  is merged directly into `agents/materialization.py` or moved to a clearly named
  `agents` submodule. The recommended direction is to keep it under `agents`.
- Removing placeholder modules may break undocumented external imports; verify
  repository and package references before deletion.
- Rebuilding package artifacts may expose additional stale `pyproject.toml` or
  `MANIFEST.in` entries.

## Completion evidence

### Implementer report

- Consolidated planner materialization under `harpia.agents.materialization`.
- Updated agent exports, initialization imports, the focused planner test, and
  architecture/module/README documentation.
- Removed the confirmed-unreferenced planner, scaffolding-placeholder,
  decider-placeholder, and engine-placeholder source modules.
- No commit or push was made.
- TDD RED: the focused planner test failed with `ImportError`, exit 2.
- TDD GREEN: the focused planner test passed with 6 tests.

### Architect verification

- `uv run pytest tests/test_planner_materialization.py tests/test_agent_materialization.py tests/test_agent_registry.py tests/test_skill_packaging.py tests/test_catalog_resources.py tests/test_catalog_loader.py tests/test_init.py` — exit 0; 78 passed in 19.03s.
- `uv run pytest` — exit 1; 537 passed and 2 failed in 66.85s.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 77 source files.
- `uv build --wheel --out-dir /tmp/opencode/harpia-architecture-build` — exit 0.
- Wheel inspection — pass; 192 entries, current catalog/libraries/templates
  resources present, removed planner package absent, and stale deleted skill
  resources absent.
- `git diff --check` — exit 0; clean.

The full-suite failure is a hard verification blocker. Both failures are in
`tests/test_project_config.py` and require the checkout-local
`.harpia/project.yml`, which is absent from the current repository state and
does not exist in `HEAD`. No out-of-scope fixture or project marker was created
to relabel these failures as passed.

No independent reviewer, optional gate, or context-reviewer handoff has been
launched because the declared full test suite did not pass.

## Deviation report and operator disposition

### Environment-blocked observation — declared full-suite test failure

- **Source:** Architect verification.
- **File and line:** `tests/test_project_config.py:23` and
  `tests/test_project_config.py:85`.
- **Criterion:** Every declared test command, including the full suite, must
  pass before review launch or promotion.
- **Evidence:** `uv run pytest` collected 539 tests and returned exit 1:
  `test_repository_project_config_loads` raised `ProjectConfigError` because
  `.harpia/project.yml` is absent, and
  `test_find_project_root_walks_to_project_marker` returned `None`; 537 tests
  passed.
- **Cause:** The repository checkout has no `.harpia/project.yml`; the path is
  absent from `HEAD`. This is not a failure in the architecture changes.
- **Impact:** The mandatory full-suite gate cannot be certified, so review
  launch and promotion are blocked.
- **Potential solution:** The operator must authorize a bounded correction to
  restore or replace the missing test fixture/marker, or explicitly revise the
  declared verification contract. The architect must not silently waive the
  failure or relabel it as out of scope.
- **Disposition:** Pending at the initial failure; the operator subsequently
  authorized the same-task correction, which restored the marker and cleared
  the full-suite failure as recorded below.

The operator authorized the same-task correction continuation on 2026-12-05:
append the correction scope, use the same implementer session, restore only the
missing bounded repository marker if that is sufficient, rerun all declared
verification commands, and do not launch reviewers or gates until every test
passes.

### Correction continuation evidence

- The same implementer session restored the ignored `.harpia/project.yml` using
  the existing project template contract: schema version 1, project name
  `harpia`, null stack, empty harness/library metadata, and empty inventory.
- No application code, tests, or previous installer changes were modified by
  the correction. No commit or push was made.
- The architect independently reran the complete declared verification:
  - focused suite — exit 0; 78 passed in 19.53s;
  - full suite — exit 0; 539 passed in 68.90s;
  - Ruff — exit 0; all checks passed;
  - mypy — exit 0; no issues in 77 source files;
  - wheel build — exit 0;
  - wheel inspection — pass; 110 resource entries and 192 total entries,
    current resources present, stale deleted modules/resources absent;
  - `git diff --check` — exit 0; clean.
- The environment-blocked observation is resolved as a repository fixture
  restoration. It was not a code deviation and is not described as one.
- Independent reviewer launch is now authorized by the task evidence. No
  optional gates are selected.

## Independent review evidence

- `reviewer`: no confirmed Critical, High, Medium, or Low deviations.
  Informational limitations: reviewer/implementer model-family evidence was not
  available, so no cross-family claim was made; real native harness
  interoperability was not exercised because it was not part of this task's
  verification contract.
- `reviewer-2`: three Low confirmed findings and three Informational
  observations. The initial report was isolated and did not consume the other
  reviewer's report.
- `reviewer-2` identified model family `mimo`; implementer and the other
  reviewer family identities are not established. Cross-family diversity is not
  claimed.

## Consolidated deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

None.

### Low

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-001 — Stale planner ownership wording

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/context/architecture.md:625-628` and
  `.harpia/context/architecture.md:638-641`.
- **Violated criterion:** The repository must have one clearly documented
  runtime boundary for canonical agent materialization; documentation must
  remove planner ownership ambiguity.
- **Evidence:** The `decider` section still describes planner materialization
  policy projection, and the `scaffolding` section still says planner rendering
  and materialization are implemented there, while the `agents` section now
  correctly claims ownership.
- **Cause:** The consolidation updated the `agents` responsibility text but did
  not remove or reword the stale neighboring descriptions.
- **Impact:** Documentation can still misattribute planner materialization,
  although runtime behavior is unaffected.
- **Potential solution:** Move the planner policy/materialization wording to
  `agents` and state that `scaffolding` only applies bounded file plans.
- **Disposition:** Accepted by the operator as a residual deviation; not
  corrected in this task. Other agents may address it separately.

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-002 — README heading hierarchy

- **Source:** `reviewer-2`.
- **File and line:** `README.md:77-87`.
- **Violated criterion:** Repository documentation must be reconciled and
  coherent after the architecture change.
- **Evidence:** `## Repository resource ownership` was inserted between
  `### Initialize a project` and the remaining `###` sections of `## Quick
  start`, causing model configuration, MCP, and development sections to appear
  nested under the unrelated ownership section.
- **Cause:** The new section was inserted before the existing Quick Start
  subsections were complete.
- **Impact:** Reader navigation and document structure are misleading; runtime
  behavior is unaffected.
- **Potential solution:** Move the ownership section after `### Develop Harpia`
  and before the next top-level section.
- **Disposition:** Accepted by the operator as a residual deviation; not
  corrected in this task. Other agents may address it separately.

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-003 — Duplicate materialization exports

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/agents/materialization.py:685-696` and
  `src/harpia/agents/materialization.py:937-959`.
- **Violated criterion:** The consolidated agent materialization boundary should
  remain clear and maintainable without dead duplicate declarations.
- **Evidence:** The merged module contains two `__all__` declarations. The
  second supersedes the first and is currently a superset, so no export is
  missing today.
- **Cause:** The planner module was mechanically appended without merging its
  export declaration into the existing agent module declaration.
- **Impact:** The first export list is dead and future edits could silently
  diverge from the effective export list.
- **Potential solution:** Remove the first declaration and retain one merged
  `__all__`.
- **Disposition:** Accepted by the operator as a residual deviation; not
  corrected in this task. Other agents may address it separately.

### Informational

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-INFO-001 — Ignored project marker reproducibility

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/project.yml` and
  `tests/test_project_config.py:23,82-85`.
- **Violated criterion:** None; the declared verification passed in the current
  checkout.
- **Evidence:** The marker is ignored and absent from `HEAD`; a fresh checkout
  would not contain it and would reproduce the two project-config failures.
- **Cause:** The repository tests depend on a checkout-local marker that is not
  tracked.
- **Impact:** Reproducibility limitation for fresh checkouts; no architecture
  runtime impact.
- **Potential solution:** Track a fixture/marker or make tests provision their
  own marker in a separate approved task.
- **Disposition:** Informational, inherited and outside this task's correction
  scope; operator-authorized local marker restoration is recorded, not claimed
  as a tracked repository fix.

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-INFO-002 — Stale ignored planner bytecode directory

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/planner/__pycache__/` on disk.
- **Violated criterion:** None for tracked source; the obsolete planner package
  is absent from source and the wheel.
- **Evidence:** Only ignored Python bytecode remains under the deleted planner
  directory; wheel inspection found no planner package.
- **Cause:** Local interpreter cache survived source deletion.
- **Impact:** Cosmetic local clutter only.
- **Potential solution:** Remove the ignored cache directory during workspace
  cleanup.
- **Disposition:** Informational and non-blocking; no correction started.

#### HARPIA-ARCHITECTURE-REORGANIZATION-001-INFO-003 — Prior-task archive outside architecture diff

- **Source:** Architect task lifecycle handling and `reviewer-2`.
- **File and line:** `.harpia/tasks/past/2026-12-05-HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-003.md`.
- **Violated criterion:** None for the architecture implementation; the archive
  is outside the task's application whitelist.
- **Evidence:** The archive preserves the prior promoted task and was created
  before this architecture task's implementation; the implementer did not
  modify it. No installer source file is part of the architecture diff.
- **Cause:** The promoted prior current-task record needed preservation before
  opening a new current task.
- **Impact:** None to the architecture change.
- **Potential solution:** Keep the archive as governance history or handle its
  tracking disposition in a separate governance task.
- **Disposition:** Informational and out of scope; no correction started.

### Operator disposition

The operator approved promotion with the following Low findings accepted as
residual deviations, not corrected in this task:

- `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-001`
- `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-002`
- `HARPIA-ARCHITECTURE-REORGANIZATION-001-LOW-003`

The operator stated that other agents are working on the solutions. That
statement does not constitute evidence that these findings are corrected and
does not expand this task's scope. No corrective cycle is authorized for this
task.

## Final context-reviewer handoff

- The final context-reviewer handoff updated only:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/modules.md`
  - `.harpia/context/decisions.md`
- No `index.md` update was needed and no context document was added or removed.
- The handoff preserved all three accepted Low findings as residuals and did not
  describe them as corrected.
- The architect reviewed the final context-only diff, confirmed that it
  contains no application or task changes, and confirmed `git diff --check`
  remains clean.
- The final context review did not rerun application tests; it relied on the
  architect's fresh verification evidence. Real native harness interoperability
  remains unverified.

## Final promotion

The task was promoted on 2026-12-05 after:

- implementation and same-session verification correction;
- focused and full test suites passing;
- Ruff, mypy, wheel inspection, and diff checks passing;
- isolated `reviewer` and `reviewer-2` reports;
- operator approval with three Low residual deviations accepted;
- final context-reviewer handoff and architect validation.

No commit or push was performed.
