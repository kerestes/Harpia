---
signature_version: 2
task_id: HARPIA-REUSABLE-PROJECT-WRITER-AND-REGISTRY-ERRORS
kind: corrective
status: promoted
date: '2026-11-29'
module: legacy-archive
objective: Correct the remaining project-materialization and registry error-boundary
  findings while extracting the reusable file-writing transaction into the existing
  scaffolding writer module.
scope_summary: reusable project writer and registry error correction
keywords:
- and
- boundary
- correct
- correction
- error
- existing
- extracting
- file
- findings
- into
- materialization
- module
- project
- registry
- remaining
origin_task: .harpia/tasks/past/2026-11-29-HARPIA-INITIAL-PROJECT-BOOTSTRAP-AND-PROJECT-POLICY-CORRECTION.md
replacement_task: null
accepted_findings:
- harpia-corrective-medium-001
- harpia-corrective-medium-002
result_summary: null
verification_summary: null
source_path: null
---
# Task: reusable project writer and registry error correction

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: Operator explicitly authorized a second corrective cycle on
  2026-11-29
- Origin task: `.harpia/tasks/past/2026-11-29-initial-project-bootstrap-and-project-policy-correction.md`
- Replacement task: none

This task is correction-only. It must not broaden the project initialization,
agent, harness, planner, stack, or MCP business scope.

## Objective

Correct the remaining project-materialization and registry error-boundary
findings while extracting the reusable file-writing transaction into the
existing scaffolding writer module.

The shared writer must be suitable for future MCP write use cases, but no MCP
business tool is implemented in this task.

## Accepted correction findings

- `HARPIA-CORRECTIVE-MEDIUM-001` — project-file write failure leaves partial
  state.
- `HARPIA-CORRECTIVE-MEDIUM-002` — invalid registry encoding bypasses
  normalization.

## Explicitly excluded

- The pre-existing `.harpia/tasks/future/README.md` modification.
- All `.harpia/context/**` changes.
- Planner generation.
- Harness-specific agent or skill rendering.
- Stack selection or implementation.
- MCP `decide_stack` or `implement_stack`.
- Any new MCP business tool.
- Changes to installation-wide global configuration.
- New policy categories, subagent restrictions, or MCP restrictions.
- Automatic `git init`.
- Docker execution.
- Dynamic plugin loading.

## Context and approved decisions

- Project policy is local to the initialized project and registered with the
  installed Harpia core.
- `harpia init` must not modify installation-wide configuration.
- The existing semantic policy interaction and canonical managed-root
  enforcement from the previous corrective cycle must remain intact.
- The future-task README and context files must remain unchanged.
- `src/harpia/scaffolding/writer.py` is the approved home for the reusable
  project-file write transaction because the scaffolding boundary owns safe
  filesystem application and the module currently contains only its intended
  responsibility docstring.
- The writer must preserve unowned existing files and roll back only paths
  created by its own transaction.

## Scope and non-goals

### Included

- A reusable writer abstraction in `src/harpia/scaffolding/writer.py`.
- A typed write plan or equivalent input containing target paths and content.
- Tracking of each newly created file immediately after successful creation.
- Safe directory creation and cleanup for directories created by the writer.
- Atomic replacement where practical for newly generated files.
- Rollback on write failure, including a deterministic recovery report when
  rollback itself cannot remove a path.
- Refactoring `initialize_project.py` to use the shared writer instead of
  maintaining a private write/rollback implementation.
- Normalization of `UnicodeError` from registry reads into
  `ProjectRegistryError` and then `InitializationError`.
- Regression tests for failures at multiple project-file write points and for
  invalid registry encoding.

### Excluded

- General scaffolding planner behavior.
- Overwrite or merge behavior for user-owned files.
- A general transaction framework for unrelated installation operations.
- Context maintenance.
- Future MCP integration beyond making the writer reusable.

## Permitted files

- `src/harpia/scaffolding/writer.py`
- `src/harpia/scaffolding/__init__.py` only if required for the approved writer
  boundary
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/config/project_registry.py`
- tests directly covering the shared writer, initialization, and registry
  behavior
- `.harpia/tasks/current.md`

Do not modify `.harpia/tasks/future/README.md`, either archived task,
`.harpia/context/**`, `libraries/**`, unrelated templates, harness renderers,
stack catalogs, or MCP business tools.

## Acceptance criteria

- [ ] Project-file materialization uses the shared scaffolding writer.
- [ ] The writer records each created path as soon as creation succeeds.
- [ ] A failure at any project-file write point rolls back all paths created by
      that attempt, without deleting pre-existing user files.
- [ ] If rollback cannot fully complete, the error identifies every recovery
      path deterministically and does not produce an uncaught traceback.
- [ ] Registry read failures caused by invalid encoding are normalized to the
      existing CLI-handled initialization error boundary.
- [ ] Registry temporary-file cleanup remains safe on write or replace failure.
- [ ] The writer has no dependency on MCP business tools and is reusable by
      future scaffolding/MCP use cases.
- [ ] Existing policy, canonical managed-root, project registration, and
      `.harpia/agents`/`.harpia/skills` exclusion behavior remains intact.
- [ ] Regression tests cover project write failures, rollback failures, and
      invalid registry encoding.
- [ ] The future-task README is unchanged.
- [ ] No context files are modified.

## Verification

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated
- Optional gates selected by the operator: `qa-engineer`
- Gate selections declined by the operator: `security-reviewer`,
  `mcp-specialist`, `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion

## Worktree plan

Not parallelized. The implementer must modify only the reusable writer,
initialization integration, registry error boundary, and their focused tests.

## Risks and open decisions

- The writer must remain a focused safe-write boundary rather than becoming a
  generic transaction framework.
- Rollback must be no-follow and must not remove user-owned files.
- The abstraction must remain usable by future MCP use cases without
  prematurely introducing MCP-specific contracts.
- Context updates are deferred to the final context-reviewer.

## Completion evidence

Architect verification after the second corrective implementation:

- `uv run pytest` — exit code 0; 106 passed in 8.98 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 43 source files.
- `git diff --check` — exit code 0.

The implementer also attempted `python -m compileall`, which returned exit code
127 because `python` is unavailable in the environment. This was not a declared
task verification command; the required `uv` validations passed.

The future-task README hash is unchanged from the corrective baseline:
`692c5e4b8d796e6d23bb4eb226c575258341646736ba4ca83a74d2fcf5b1bb3b`.
No context files were modified. No Git commit or push was performed.

## Deviation report and operator disposition

The independent review pair and selected QA gate completed. No Critical or High
findings were reported. QA found no acceptance findings. One Medium finding was
confirmed by `reviewer`:

### Medium

#### HARPIA-SECOND-MEDIUM-001 — Registry temporary path is not safely owned

- **Source:** `reviewer` independent reproduction.
- **File and line:** `src/harpia/config/project_registry.py:64-77`.
- **Violated criterion:** Registry temporary-file cleanup must remain safe on
  write or replace failure.
- **Evidence:** The implementation uses the predictable
  `.projects.yml.tmp` path. A pre-existing temporary file can be overwritten
  and removed on failure, while a pre-existing symlink can redirect the write.
- **Cause:** The temporary path is not created exclusively and ownership is not
  tracked.
- **Impact:** An extreme edge case can modify or remove unrelated temporary
  content during a registry failure.
- **Potential solution:** Use a unique same-directory temporary file with
  exclusive/no-follow creation and clean up only the path created by the
  current transaction.
- **Disposition:** **Confirmed; accepted residual risk by explicit operator
  approval on 2026-11-29.** The operator authorized promotion without another
  correction for this finding because it is an extreme edge case. It remains
  unresolved and must not be described as fixed.

### Informational

#### HARPIA-SECOND-INFORMATIONAL-001 — Pre-existing future-task README change

- **Source:** `reviewer-2`; duplicate of the archived scope observation.
- **File and line:** `.harpia/tasks/future/README.md:6-17`.
- **Violated criterion:** None; the file is outside the corrective whitelist.
- **Evidence:** Its hash matches the corrective baseline and no correction agent
  modified it.
- **Cause:** Prior operator-authorized governance planning.
- **Impact:** Unrelated pre-existing worktree content remains present.
- **Potential solution:** Preserve it unchanged and handle any Git separation
  through later architect/operator disposition.
- **Disposition:** **Out-of-scope and accepted as pre-existing.**

## Review limitations

- No Critical or High findings were reported.
- The accepted Medium is an unresolved edge-case risk, not a verified fix.
- No real concurrent filesystem or platform-permission testing was performed.
- Reviewer model-family identities were unknown; no cross-family diversity
  claim is made.
- No context files were modified.

## Operator disposition

The operator approved promotion with `HARPIA-SECOND-MEDIUM-001` accepted as
residual risk. This is approval with accepted residual findings, not a
corrective cycle. The final `context-reviewer` handoff is required before
promotion.

## Final promotion

The final `context-reviewer` handoff completed on 2026-11-29. It modified only:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/context/index.md`

The architect reviewed the context diff and confirmed that it accurately
records the implemented initialization flow, project policy and registry,
reusable writer, and the explicitly accepted unresolved registry temporary-file
ownership risk. No source, test, task, future-task, or non-context files were
modified by the context reviewer.

Promotion approved with the documented residual risk.
