---
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-003
kind: corrective
status: promoted
date: '2026-12-03'
module: tests/harness-adapters
objective: Make task-signature tests reproducible from clean checkouts
scope_summary: Replace test reads of ignored local task files with temporary fixtures
keywords:
- clean-checkout
- correction
- task-metadata
- test
origin_task: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
replacement_task: null
accepted_findings:
- harpia-corr2-low-001
result_summary: Corrected the task-signature test to use isolated temporary fixtures;
  accepted HARPIA-CORR2-MED-001 as residual.
verification_summary: 334 tests, the clean-cwd regression, Ruff, mypy, and diff check
  passed.
source_path: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
---
# Task: Make OpenCode task-signature tests portable

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-003
kind: corrective
status: promoted
date: '2026-12-03'
module: tests/harness-adapters
objective: Make task-signature tests reproducible from clean checkouts
scope_summary: Replace test reads of ignored local task files with temporary fixtures
keywords:
- clean-checkout
- correction
- task-metadata
- test
origin_task: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
replacement_task: null
accepted_findings:
- harpia-corr2-low-001
result_summary: Corrected the task-signature test to use isolated temporary fixtures; accepted HARPIA-CORR2-MED-001 as residual.
verification_summary: 334 tests, the clean-cwd regression, Ruff, mypy, and diff check passed.
source_path: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorized
    date: '2026-12-03'
    origin_task: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md
    accepted_findings:
      - HARPIA-CORR2-LOW-001
    accepted_residuals:
      - HARPIA-CORR2-MED-001
    operator_override: >
      The architect implements this test-only correction directly. Skip
      python-implementer, reviewer, reviewer-2, qa-engineer, and
      mcp-specialist. Call only context-reviewer. Promotion is preauthorized
      after the declared tests pass and the architect reviews the context
      handoff.
  - type: implementation_and_review_override
    date: '2026-12-03'
    scope: >
      Architect directly edited only the permitted test file. The independent
      reviewer pair, implementation agent, QA gate, and MCP gate were bypassed
      at the operator's explicit instruction. Context-reviewer remains required
      and is the only delegated review agent for this corrective task.
    skipped_validation:
      - python-implementer delegation
      - reviewer
      - reviewer-2
      - qa-engineer
      - mcp-specialist
  - type: context_handoff_completed
    date: '2026-12-03'
    agent: context-reviewer
    architect_review: >
      Reviewed the context-only diff, verified factual accuracy against the
      implementation/tests and origin disposition, and accepted the handoff.
    skipped_validation:
      - independent reviewer pair
      - qa-engineer
      - mcp-specialist
  - type: task_promoted
    date: '2026-12-03'
    operator_authorization: >
      Operator preauthorized promotion after the declared tests and
      context-reviewer handoff pass.
    residual_disposition:
      HARPIA-CORR2-MED-001: accepted by operator; unresolved and not fixed.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator explicitly authorized the architect to fix
  `HARPIA-CORR2-LOW-001`, run the suite, call only `context-reviewer`, and
  promote after successful verification and context handoff. The operator
  accepted `HARPIA-CORR2-MED-001` as a residual risk.
- Origin task:
  `.harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md`
- Replacement task: none

## Objective

Remove test-suite dependence on gitignored task state so the OpenCode
task-signature test passes from a clean checkout without
`.harpia/tasks/current.md` or a local untracked task archive.

## Context and approved decisions

- Origin task and complete review report:
  `.harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md`.
- The operator accepted `HARPIA-CORR2-MED-001` as residual and authorized
  correction only of `HARPIA-CORR2-LOW-001`.
- `.harpia/tasks/current.md` is deliberately Git-ignored. Tests must not
  require that local task file to exist.
- The new archive from the previous cycle is not a tracked fixture contract;
  tests must not read it as an external file either.

## Scope and non-goals

### Included

- Replace direct reads of `.harpia/tasks/current.md` and the untracked
  `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`
  from the test with minimal temporary task-document fixtures.
- Preserve assertions for valid signature YAML, active/deprecated status
  shape, archived replacement-task metadata, and the deviation-report sections
  using the generated fixtures.
- Demonstrate the test passes from a temporary working directory without any
  `.harpia/tasks/` files present.

### Excluded

- Changes to application code, MCP registration, JSON/JSONC behavior, logging,
  configuration, or the user's home directory.
- Reopening or correcting `HARPIA-CORR2-MED-001`; it is an operator-accepted
  residual risk.
- Changes to other tests or adding dependencies.
- Re-running reviewers or QA/MCP gates; the operator explicitly selected only
  the context-reviewer for this test-only correction.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-002.md`
  (archive lifecycle and operator disposition only)
- `tests/test_harness_adapters.py`

No other files may be modified.

## Acceptance criteria

- [x] Before editing the test, run the current test from a clean temporary
      working directory and capture its expected failure due to missing
      ignored task files.
- [x] The revised test creates all task Markdown/YAML fixtures under `tmp_path`;
      it performs no reads of `.harpia/tasks/current.md` or untracked archives.
- [x] The task-signature, replacement pointer, and deviation-report assertions
      remain covered by those fixtures.
- [x] The revised test passes when run from a temporary current directory with
      no `.harpia/` tree.
- [x] The focused and full test suites, Ruff, mypy, and diff check pass.
- [x] No application or user configuration changes occur.
- [x] Context-reviewer is the only review agent called. Reviewer pair and
      optional gates are explicitly skipped under the operator override.
- [x] The architect reviews the context handoff and records promotion only
      after all declared verification succeeds.

## Verification

- `REPO="$(pwd)" && (cd /tmp && uv run --project "$REPO" pytest "$REPO/tests/test_harness_adapters.py::test_active_and_archived_opencode_task_signatures_are_valid_yaml" -q)`
- `uv run pytest tests/test_harness_adapters.py`
- `uv run pytest`
- `uv run ruff check tests/test_harness_adapters.py`
- `uv run mypy src/harpia`
- `git diff --check`

The temporary-working-directory check must be run both before and after the
test change to demonstrate red/green behavior. No live OpenCode registration
or monitoring is part of this task.

## Agents, reviewers, and context

- Implementer: architect, by explicit operator override.
- Skipped by operator: `python-implementer`, `reviewer`, `reviewer-2`,
  `qa-engineer`, and `mcp-specialist`.
- Optional gates selected: none.
- Context reviewer: required and explicitly selected as the sole review agent.
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Model-family diversity: no independent reviewer pair is used under the
  operator override; no diversity claim is applicable.

## Worktree plan

Not parallelized. This is a one-test-file correction.

## Risks and open decisions

- The test fixture validates task metadata shape and relationships, not the
  actual current ignored task file. The architect will separately validate
  active/archived task YAML structure before promotion.
- The operator-accepted Medium risk from the origin task remains unresolved and
  is not corrected by this test-only task.

## Completion evidence

### Architect TDD evidence

- Before the test edit, ran
  `REPO="$(pwd)" && (cd /tmp && uv run --project "$REPO" pytest "$REPO/tests/test_harness_adapters.py::test_active_and_archived_opencode_task_signatures_are_valid_yaml" -q)`
  — exit 1 with `FileNotFoundError` for `.harpia/tasks/current.md`.
- After replacing the live-file reads with `tmp_path` fixtures, ran the same
  command from `/tmp` — exit 0; 1 passed.

### Architect verification — 2026-12-03

- `uv run pytest tests/test_harness_adapters.py` — exit 0; 27 passed.
- `uv run pytest` — exit 0; 334 passed in 52.97s.
- `uv run ruff check tests/test_harness_adapters.py` — exit 0; all checks passed.
- `uv run mypy src/harpia` — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0.
- Only `tests/test_harness_adapters.py` was changed for this correction. The
  test now parses synthesized active/archive task fixtures under `tmp_path` and
  passes from a working directory without a `.harpia/` tree.
- Accepted residual: `HARPIA-CORR2-MED-001`. The removal-path concurrency
  observation remains out of scope and is not described as fixed.
- Independent reviewers and optional gates were skipped at the operator's
  explicit request. `context-reviewer` updated the three core context documents;
  the architect inspected that diff and found it factual and within ownership.
- The task is promoted with the accepted residual recorded above. No commit was
  made.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

#### HARPIA-CORR2-MED-001 — Previously owned stale migration may continue after a concurrent change

- **Source:** `reviewer-2`; independently reproduced by the architect in a
  disposable home.
- **File and line:** `src/harpia/adapters/harness/opencode.py:103-135`;
  `src/harpia/install/registration.py:78-82`.
- **Violated criterion:** The origin correction sought to stop a previously
  owned reinstall from continuing when Harpia can remain pointed at an old
  managed launcher.
- **Evidence:** A stale registration with `previously_owned=True` can return
  `preserved` after a detected pre-write concurrent change; the installer
  treats this as a warning and continues.
- **Cause:** `_migrate_stale_layers` does not receive `previously_owned` and
  hardcodes `preserved` for pre-write aborts.
- **Impact:** A narrow race during reinstall can leave OpenCode pointing at a
  replaced managed launcher.
- **Potential solution:** Thread ownership state into the helper and fail the
  reinstall on those abort paths for previously owned registrations.
- **Disposition:** Explicitly accepted by the operator as a residual risk;
  not corrected by this test-only task.

### Low

#### HARPIA-CORR2-LOW-001 — Test depended on gitignored task files

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_harness_adapters.py:830-852`;
  `.gitignore:21-23`.
- **Violated criterion:** Test suite must be reproducible from a clean checkout.
- **Evidence:** The former test read `.harpia/tasks/current.md`, which is
  gitignored, and an untracked archive file.
- **Cause:** Test assertions read machine-local task state.
- **Impact:** The test failed with `FileNotFoundError` in a clean working
  directory.
- **Potential solution:** Use isolated temporary task-document fixtures.
- **Disposition:** Resolved. The test now creates both documents under
  `tmp_path`, and passed from a temporary working directory without `.harpia/`.

### Informational

#### HARPIA-CORR2-INFO-001 — OpenCode removal retains an unguarded write path

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/harness/opencode.py:445-465`.
- **Violated criterion:** None in this test-portability corrective scope.
- **Evidence:** `remove()` rechecks parsed layers and then calls `write_json`
  without the expected-content guard.
- **Cause:** The guard was applied to registration and stale migration, not
  removal.
- **Impact:** A concurrent edit during removal could be overwritten.
- **Potential solution:** Consider a separate uninstall-safety task.
- **Disposition:** Out of scope; not represented as fixed.
