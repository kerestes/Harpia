---
signature_version: 2
task_id: HARPIA-INITIAL-PROJECT-BOOTSTRAP-AND-PROJECT-POLICY-CORRECTION
kind: corrective
status: deprecated
date: '2026-11-29'
module: legacy-archive
objective: 'Correct the three accepted Medium findings from the origin task:'
scope_summary: correct initial project bootstrap and project policy
keywords:
- accepted
- and
- bootstrap
- correct
- findings
- from
- initial
- medium
- origin
- policy
- project
- task
- the
- three
origin_task: .harpia/tasks/past/2026-11-29-HARPIA-INITIAL-PROJECT-BOOTSTRAP-AND-PROJECT-POLICY.md
replacement_task: .harpia/tasks/past/2026-11-29-HARPIA-REUSABLE-PROJECT-WRITER-AND-REGISTRY-ERRORS.md
accepted_findings:
- harpia-init-medium-001
- harpia-init-medium-002
- harpia-init-medium-003
result_summary: null
verification_summary: null
source_path: null
---
# Task: correct initial project bootstrap and project policy

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: Operator explicitly requested a corrective cycle on 2026-11-29
- Origin task: `.harpia/tasks/past/2026-11-29-initial-project-bootstrap-and-project-policy.md`
- Replacement task: `.harpia/tasks/current.md` (second corrective cycle)

This task is correction-only. It must not broaden the original implementation
scope.

## Objective

Correct the three accepted Medium findings from the origin task:

1. Implement semantic policy-group interaction instead of a single fixed
   preset prompt.
2. Prevent production callers from redirecting project registration outside the
   canonical installed Harpia core.
3. Normalize registry write failures and report or recover partial project
   initialization without an uncaught traceback.

## Accepted correction findings

- `HARPIA-INIT-MEDIUM-001` — policy interaction is not staged.
- `HARPIA-INIT-MEDIUM-002` — registry destination can be redirected.
- `HARPIA-INIT-MEDIUM-003` — registry failure can leave a partial project and
  traceback.

## Explicitly excluded

- `HARPIA-INIT-LOW-001` — the future-task README remains unchanged.
- `HARPIA-INIT-INFORMATIONAL-001` — context maintenance remains reserved for the
  final `context-reviewer`.
- Planner generation.
- Harness-specific agent or skill rendering.
- Stack selection or implementation.
- MCP `decide_stack` or `implement_stack`.
- Changes to installation-wide global configuration.
- New permission categories beyond the approved project policy.
- Subagent or MCP restrictions.
- Automatic `git init`.
- Docker execution.
- Dynamic plugin loading.

## Context and approved decisions

- Project policy is local to the initialized project and registered with the
  installed Harpia core.
- Installation-wide global configuration remains schema version 1 and is not
  modified by `harpia init`.
- The policy is semantic and grouped; users must not answer one question per
  shell command.
- The existing `free-with-git-restrictions` preset remains the default.
- The approved semantic groups are filesystem, shell, Git, Docker, network, and
  secrets.
- Unknown or unclassifiable operations fail closed.
- Direct agent access to the canonical managed installation directory remains
  denied, while harness-managed startup of `harpia-mcp` remains possible.
- The future-task README must remain exactly as it is in the current worktree.

## Scope and non-goals

### Included

- Typed interaction methods for the approved semantic policy groups.
- CLI presentation and confirmation of grouped policy choices.
- Construction and validation of the resulting `ProjectPolicy`.
- Canonical managed-root resolution for production initialization.
- Test-only seams that cannot be supplied as an arbitrary production path.
- Registry filesystem error normalization.
- Safe partial-initialization reporting or rollback for registry failures.
- Regression tests for all three correction findings.

### Excluded

- Any unrelated refactoring.
- Any modification of future-task planning documentation.
- Any context-document update.
- Any implementation from `002-B` or `002-C`.

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/config/project_config.py`
- `src/harpia/config/project_registry.py`
- tests directly covering initialization, policy, project configuration, and
  project registry behavior
- `.harpia/tasks/current.md`

Do not modify `.harpia/tasks/future/README.md`, the archived origin task,
`.harpia/context/**`, `libraries/**`, templates unrelated to the findings,
harness renderers, stack catalogs, or MCP business tools.

## Acceptance criteria

- [ ] `harpia init` asks policy questions by semantic capability group.
- [ ] The grouped interaction can produce the approved project policy without
      requiring per-command Bash decisions.
- [ ] The resulting policy remains strictly typed and fail-closed for unknown
      operations.
- [ ] Production initialization always registers against the canonical managed
      Harpia installation.
- [ ] Test seams cannot redirect production registry writes through a public
      arbitrary path.
- [ ] Registry filesystem failures are converted into initialization errors
      handled by the CLI.
- [ ] Registry failure does not leave an unexplained traceback.
- [ ] Partial project creation is either rolled back safely or reported with a
      deterministic recovery state.
- [ ] Regression tests cover all three accepted findings.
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

Not parallelized. The implementer must correct only the three accepted
findings. Reviewers and QA will inspect only the resulting correction scope.

## Risks and open decisions

- The grouped policy interaction must preserve the approved preset semantics
  while allowing the agreed semantic choices.
- The production/test boundary must not make deterministic tests impossible.
- Rollback must not delete pre-existing user files or hide partial failures.
- The context reviewer may decide that no context update is warranted, but that
  decision occurs only after the correction review.

## Completion evidence

Architect verification after corrective implementation:

- `uv run pytest` — exit code 0; 97 passed in 9.29 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 43 source files.
- `git diff --check` — exit code 0.

The implementer reported the same results. The future-task README was not
modified during the corrective implementation, but it contains the pre-existing
governance-only change from the origin cycle. No context files were modified.
No Git commit or push was performed.

Independent corrective review evidence:

- `reviewer`: one confirmed Medium finding for partial project-file
  materialization failure.
- `reviewer-2`: one confirmed Medium finding for malformed registry encoding
  and the same partial project-file materialization failure.
- `qa-engineer`: no findings; acceptance-ready for the selected criteria.
- Reviewer model-family diversity is unknown; no diversity claim is made.

## Deviation report and operator disposition

The architect consolidated the independent corrective reports. The two reports'
partial-project findings are duplicates of the same underlying defect.

### Medium

#### HARPIA-CORRECTIVE-MEDIUM-001 — Project-file write failure leaves partial state

- **Source:** `reviewer` HARPIA-CORRECTIVE-MEDIUM-001 and `reviewer-2`
  R2-CORR-002; duplicate evidence consolidated.
- **File and line:** `src/harpia/engine/use_cases/initialize_project.py:194-224`
  and `328-331`.
- **Violated criterion:** Partial project creation must be rolled back safely
  or reported with deterministic recovery state.
- **Evidence:** Injecting a write failure while creating `AGENTS.md` or a
  context file leaves `.harpia/project.yml` and previously written context
  files. The `created` tuple is assigned only after the writer returns, so the
  caller cannot roll back the paths already created.
- **Cause:** Rollback is implemented for registry failures but not for
  failures during project-file materialization.
- **Impact:** Initialization can leave an incomplete project that causes the
  next invocation to report an existing `.harpia` conflict without recovery
  guidance.
- **Potential solution:** Stage files before promotion or make the materializer
  track created paths during failure and invoke the same rollback/recovery
  reporting used for registry failures.
- **Disposition:** **Confirmed; acceptance-blocking.**

#### HARPIA-CORRECTIVE-MEDIUM-002 — Invalid registry encoding bypasses normalization

- **Source:** `reviewer-2` R2-CORR-001.
- **File and line:** `src/harpia/config/project_registry.py:45-48`;
  caller `src/harpia/engine/use_cases/initialize_project.py:314-326`.
- **Violated criterion:** Registry filesystem and read failures must become
  CLI-handled initialization errors without an unexplained traceback.
- **Evidence:** A registry containing invalid UTF-8 raises uncaught
  `UnicodeDecodeError` instead of `ProjectRegistryError` and
  `InitializationError`.
- **Cause:** `load_registry()` catches `OSError`, YAML, and Pydantic validation
  errors but not `UnicodeError`.
- **Impact:** Initialization can bypass the CLI error boundary and emit a
  traceback.
- **Potential solution:** Catch `UnicodeError` during registry reads and
  normalize it to `ProjectRegistryError`.
- **Disposition:** **Confirmed; acceptance-blocking.**

### Informational

#### HARPIA-CORRECTIVE-INFORMATIONAL-001 — Pre-existing future-task README change

- **Source:** `reviewer`, `reviewer-2`, and QA scope checks.
- **File and line:** `.harpia/tasks/future/README.md:6-17`.
- **Violated criterion:** None in the corrective delta; the file is explicitly
  outside the corrective whitelist.
- **Evidence:** The file differs from `HEAD`, but it was present from the
  operator-authorized governance-only planning work and was not modified during
  correction.
- **Cause:** Prior future-task planning activity.
- **Impact:** The worktree contains an unrelated governance change.
- **Potential solution:** Keep it unchanged during correction; any separation
  is an architect/operator Git disposition, not an implementation correction.
- **Disposition:** **Out-of-scope, pre-existing; not counted against the
  corrective implementation.**

## Review limitations

- No Critical or High findings were reported.
- QA reported no findings for the selected corrective criteria.
- Reviewer model-family identities were unknown; no cross-family diversity
  claim is made.
- No context files were modified.

## Operator disposition

On 2026-11-29, the operator authorized a second corrective cycle for the two
confirmed Medium findings:

- `HARPIA-CORRECTIVE-MEDIUM-001` — partial project-file materialization.
- `HARPIA-CORRECTIVE-MEDIUM-002` — invalid registry encoding normalization.

The operator also explicitly authorized extracting the reusable project-file
write and rollback boundary into the existing `src/harpia/scaffolding/writer.py`
module so future MCP write use cases can reuse it.

The pre-existing future-task README observation remains out of scope and must
remain unchanged. Context maintenance remains reserved for the final
`context-reviewer`.

This task is deprecated without rewriting its implementation, verification, or
review history. The replacement task is the active second corrective task at
`.harpia/tasks/current.md`.
