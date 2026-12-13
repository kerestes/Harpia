---
signature_version: 2
task_id: HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-07'
module: engine
objective: Correct the accepted worktree findings and restore a passing full-suite
  verification gate.
scope_summary: Sanitize Git subprocess context, disable hooks, normalize CLI errors,
  and align the stale provider serialization test.
keywords:
- corrective
- git worktree
- hooks
- provider
- subprocess
- tests
origin_task: .harpia/tasks/past/2026-12-07-HARPIA-GENERIC-GIT-WORKTREE-001.md
replacement_task: null
accepted_findings:
- harpia-generic-git-worktree-001-low-001
- harpia-generic-git-worktree-001-low-002
- harpia-generic-git-worktree-001-med-001
- harpia-generic-git-worktree-001-med-002
result_summary: Corrected the four accepted origin findings. Promoted with the Low
  Git config-environment coverage finding accepted as a residual; the destination
  path race remains an accepted Informational residual.
verification_summary: 'Architect verification: 36 focused tests and 703 full-suite
  tests passed; Ruff, mypy (28 source files), and git diff --check passed. Context
  reviewer updated current_state.md, architecture.md, modules.md, and decisions.md;
  architect reviewed the four-file context diff and git diff --check passed.'
source_path: .harpia/tasks/past/2026-12-07-HARPIA-GENERIC-GIT-WORKTREE-001.md
---

# Task: Correct generic Git worktree findings

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized the corrective cycle on 2026-12-07,
  approving correction of the full-suite failure, inherited Git environment
  handling, hook execution, and CLI error-boundary findings.
- Origin task: `.harpia/tasks/past/2026-12-07-HARPIA-GENERIC-GIT-WORKTREE-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-GENERIC-GIT-WORKTREE-001-MED-001`,
  `HARPIA-GENERIC-GIT-WORKTREE-001-MED-002`,
  `HARPIA-GENERIC-GIT-WORKTREE-001-LOW-001`, and
  `HARPIA-GENERIC-GIT-WORKTREE-001-LOW-002`.

## Objective

Correct only the four operator-accepted findings from the origin task. Ensure
Git operations stay bound to the requested repository despite inherited Git
environment, prevent repository hooks from executing during Harpia worktree
creation, normalize Git/path inspection failures at the CLI boundary, and align
the stale continuation-state test with the existing provider serialization
contract so the full suite passes.

## Context and approved decisions

- Preserve the original implementation, verification, and review record in the
  origin task archive; this task changes only accepted findings.
- Git subprocesses must not inherit repository-selecting environment that can
  redirect operations away from the requested source repository.
- The Harpia worktree operation disables repository hooks. Child Git processes
  must not inherit MCP stdio as input.
- Existing Git hook behavior is not offered as an opt-in in this corrective
  task; adding hook opt-in behavior is out of scope.
- The CLI presents Git inspection and path failures through its bounded worktree
  error boundary rather than a raw traceback.
- The existing `ContinuationState` includes the `provider` serialized field.
  Correct the stale test expectation, not the production contract, unless code
  evidence shows the documented contract is different.
- The destination parent/symlink race finding is accepted as an Informational
  residual and is not corrected. No atomic filesystem guarantee is added.
- Origin findings `INFO-001`, `INFO-003`, and `INFO-004` remain out of scope;
  the source-worktree basename interpretation is rejected as a deviation.
- The operator-selected `qa-engineer` and `security-reviewer` gates are carried
  forward from the origin task. The independent reviewer pair remains required.

## Scope and non-goals

### Included

- Sanitize repository-selecting Git environment for commands in the worktree
  subprocess boundary.
- Disable hooks for this Harpia worktree operation and prevent child stdin from
  inheriting the MCP stdio stream.
- Normalize Git inspection and relevant path-resolution errors into the bounded
  `WorktreeError` behavior consumed by the CLI and MCP adapters.
- Correct the provider-field expectation in the existing continuation-state
  regression test.
- Add focused regression tests for environment redirection, hook suppression,
  child stdin behavior, CLI error presentation, and the provider serialization
  expectation.
- Re-run the original worktree perimeter and full suite.

### Excluded

- Any accepted residual or informational finding not listed in accepted
  findings above.
- Changes to project/worktree family metadata, registration, Harpia preparation,
  or `harpia init`.
- Re-enabling repository hooks or adding an opt-in to execute them.
- Fixing the local destination path race or claiming atomic/no-follow creation.
- Changing the production `ContinuationState` contract absent contrary code
  evidence.
- Changes to the other active `Harpia_Implement` worktree.

## Permitted files

- `src/harpia/git_worktree.py`
- `src/harpia/engine/use_cases/create_worktree.py`
- `src/harpia/adapters/cli/app.py` only for the accepted error-boundary behavior
- `tests/test_worktree_engine.py`
- `tests/test_cli_worktree.py`
- `tests/test_mcp_worktree.py` only for directly related process/error behavior
- `tests/test_mcp_runtime_corrections.py` only for the accepted stale provider
  assertion
- New directly related tests under `tests/` if needed for Git subprocess safety

Do not edit other application/test files, context, or future task cards. Do not
modify `.harpia/tasks/past/2026-12-07-HARPIA-GENERIC-GIT-WORKTREE-001.md` after
this task begins implementation.

## Acceptance criteria

- [ ] Worktree Git subprocesses cannot be redirected by inherited repository-
  selecting Git environment variables; a deterministic test proves commands use
  the explicitly requested source.
- [ ] The worktree operation suppresses repository hooks; a temporary repository
  with a synthetic checkout hook proves it does not execute.
- [ ] Git child stdin does not inherit the MCP server's stdio input.
- [ ] Git inspection and relevant path-resolution errors are normalized to the
  expected CLI error presentation; no raw traceback escapes these tested paths.
- [ ] The continuation-state test asserts the existing serialized `provider`
  field without changing unrelated production behavior.
- [ ] The original worktree engine, CLI, and MCP perimeter tests still pass.
- [ ] The full repository test suite passes.
- [ ] Ruff, mypy, and `git diff --check` pass.
- [ ] No changes address the accepted Informational path race or other excluded
  observations.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py
```

Use disposable temporary Git repositories only. Synthetic hooks must only create
isolated test markers and must not access the real environment or user state.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

The architect runs this after perimeter tests pass and before reviewer/gate
launch.

### Other checks

```bash
.venv/bin/python -m ruff check src/harpia/git_worktree.py src/harpia/engine/use_cases/create_worktree.py src/harpia/adapters/cli/app.py tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py
.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters
git diff --check
```

Record exact commands, exit codes, warnings, and limitations.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect authorizes the exact command
  in this task.
- Supplemental custom tests may run only in isolated
  `/tmp/opencode/HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001/` workspaces.
- Any application/test change after the architect's passing full suite
  invalidates that evidence and requires the architect to rerun it.

## Optional gate selection

- Operator-selected gates carried forward from the origin task:
  `qa-engineer`, `security-reviewer`.
- The Harpia MCP `select_gates` call failed for the origin project; no automatic
  selector result is claimed. This cycle uses the operator's explicit selection.
- The independent reviewer pair and final context-reviewer remain separate.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: not run
- Finding-analysis limitations: none recorded
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`, subject to fresh availability and scope
  validation.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer` and `security-reviewer`, carried forward from
  the explicit origin-task selection.
- Context reviewer: required after implementation, tests, and reviews, before
  promotion.
- Model-family diversity is not yet verified.

## Worktree plan

Not parallelized. This correction touches one Git subprocess boundary and its
callers/tests. Work remains in the current `Harpia_Skills` worktree. The
separate `Harpia_Implement` worktree remains untouched.

## Risks and open decisions

- Git environment sanitization must remove only repository-selection overrides
  needed to preserve the requested source while retaining a functional process
  environment.
- Hook suppression must be scoped to this worktree operation and tested without
  executing arbitrary fixture code.
- The accepted destination path race remains a residual; this task must not
  claim atomic creation.
- The full suite must pass before review launch; otherwise record the exact
  failure and stop for architect/operator disposition.

## Completion evidence

### Implementer report

- Implementer: `backend-developer`.
- Changed application/test files:
  `src/harpia/git_worktree.py`,
  `src/harpia/engine/use_cases/create_worktree.py`,
  `tests/test_worktree_engine.py`,
  `tests/test_cli_worktree.py`, and
  `tests/test_mcp_runtime_corrections.py`.
- The original CLI/MCP adapter changes and tests from the origin task remain in
  the working diff; no changes were made to unrelated files, context, task
  records, or the `Harpia_Implement` worktree by the implementer.
- TDD: initial focused tests failed on inherited Git routing, hook execution,
  and the stale provider expectation. The first CLI error-test setup did not
  reach the intended inspection failure; the implementer corrected the setup.
  Final focused tests passed. Exact exit codes for the initial RED runs were
  not supplied.
- Implementer-reported perimeter verification:
  `.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py`
  — exit 0, 36 passed.
- Implementer-reported static checks:
  - `.venv/bin/python -m ruff check src/harpia/git_worktree.py src/harpia/engine/use_cases/create_worktree.py src/harpia/adapters/cli/app.py tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py`
    — passed.
  - `.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters`
    — passed, no issues in 28 source files.
  - `git diff --check` — passed.

### Architect verification

- `.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py`
  — exit 0, 36 passed in 4.84 seconds.
- `.venv/bin/python -m pytest -q`
  — exit 0, 703 passed in 202.12 seconds.
- `.venv/bin/python -m ruff check src/harpia/git_worktree.py src/harpia/engine/use_cases/create_worktree.py src/harpia/adapters/cli/app.py tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py tests/test_mcp_runtime_corrections.py`
  — exit 0, all checks passed.
- `.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters`
  — exit 0, no issues in 28 source files.
- `git diff --check` — exit 0, no output.
- The full suite now passes after correcting the stale `provider` assertion.
  The prior 697-pass/1-fail result is preserved in the origin archive and is
  superseded for current verification only; the original report was not
  rewritten.
- QA reported one possible remaining environment-config redirection finding.
  It did not rerun repository suites or static checks.
- Reviewer reported the same possible environment-config redirection finding
  and did not rerun repository suites or static checks.
- Reviewer-2 independently reported the same possible environment-config
  redirection concern as Low, plus Informational test-coverage and environment
  observations. It did not rerun repository suites or static checks.
- Security reviewer reported no applicable security finding after inspecting
  the corrective changes; it did not rerun suites or static checks.
- The architect ran isolated, disposable Git probes using `GIT_CONFIG_COUNT`
  with `core.worktree` pointing to a second repository. Direct Git inspection
  of both a normal checkout and linked worktree, and the actual Harpia use case,
  continued to use the explicitly requested source; the branch was created
  only in that source. This probe was not a repository test-suite run.
- No review agent modified files. Initial independent reports remained isolated.
- Model-family diversity is unknown. No context-reviewer handoff or promotion
  has occurred.
- On 2026-12-08, the operator approved promotion and accepted
  `HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-LOW-001` as a residual. No further
  corrective cycle was requested. The final context-reviewer handoff is now
  authorized.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

None in the consolidated corrective review. QA initially classified the
environment-config concern below as Medium; the independent reviewer classified
it as Low. The architect consolidated it as Low because the specific
`core.worktree` redirection was not reproduced in isolated normal or linked
worktree probes.

### Low

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-LOW-001 — Git config environment injection is not explicitly sanitized or fully tested

- **Source:** `qa-engineer`, corroborated by `reviewer` and `reviewer-2`
- **File and line:** `src/harpia/git_worktree.py:16-30`;
  `tests/test_worktree_engine.py:242-274, 316-325`
- **Criterion:** Corrective acceptance criterion 1 requires inherited
  repository-selecting Git environment not to redirect worktree commands from
  the explicitly requested source.
- **Evidence:** `run_git` removes a named set of Git environment variables but
  inherits `GIT_CONFIG`, `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`, and
  indexed config key/value variables. Current regression coverage tests
  `GIT_DIR` and `GIT_WORK_TREE`, not Git configuration injected through those
  variables. Architect probes set `GIT_CONFIG_COUNT` to inject
  `core.worktree` pointing at a second repository; direct `rev-parse` on a
  normal checkout and linked worktree, and the actual Harpia create-worktree
  use case, still used the requested repository. No redirect was reproduced.
- **Cause:** The sanitizer uses an explicit denylist of repository/discovery
  variables and does not include environment-provided Git config injection.
- **Impact:** There is a coverage and contract uncertainty for unusual ambient
  Git configuration. A concrete redirect via the tested `core.worktree` value
  was not demonstrated.
- **Potential solution:** Confirm which config-injection variables can
  effectively alter repository selection for supported Git behavior; if any
  can, sanitize those narrowly and add a disposable regression. Alternatively,
  strengthen tests to establish the existing `-C` and explicit source behavior
  for relevant values.
- **Disposition:** Operator approved promotion on 2026-12-08 with this Low
  finding accepted as a residual. No code change was made after review. The
  criterion's direct `GIT_DIR`/`GIT_WORK_TREE` cases pass, while the broader
  environment-injection surface remains a documented limitation.

### Informational

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-INFO-001 — Sanitizer regression test covers only two named variables

- **Source:** `reviewer-2`
- **File and line:** `tests/test_worktree_engine.py:316-325`
- **Criterion:** Coverage of inherited Git environment sanitization.
- **Evidence:** The unit test asserts removal of `GIT_DIR` and `GIT_WORK_TREE`,
  not every name in the implementation denylist.
- **Cause:** The regression test focuses on the two demonstrated repository
  selectors.
- **Impact:** A future typo/removal of another denied variable may lack direct
  regression coverage.
- **Potential solution:** Parameterize the test over the accepted sanitizer
  contract if the operator chooses to expand that contract.
- **Disposition:** Duplicate coverage aspect of LOW-001; no separate behavior
  failure confirmed.

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-INFO-002 — Hook suppression test covers only `post-checkout`

- **Source:** `reviewer-2`
- **File and line:** `tests/test_worktree_engine.py:276-297`;
  `src/harpia/git_worktree.py:32-46`
- **Criterion:** Corrective acceptance criterion 2 requires suppression of
  repository hooks during worktree creation.
- **Evidence:** The test installs a synthetic `post-checkout` hook and verifies
  it does not run. Other possible hook types are not tested individually.
- **Cause:** The regression targets the checkout hook exercised by this Git
  operation.
- **Impact:** The behavior relies on Git propagating the command-level hooks
  configuration to internal Git subprocesses; that propagation was not
  independently runtime-tested for every hook type.
- **Potential solution:** Add broader hook coverage only if evidence shows the
  current command-level override does not suppress all relevant hooks.
- **Disposition:** Informational coverage observation; the stated acceptance
  criterion's synthetic checkout-hook test passes.

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-INFO-003 — Removing `GIT_CEILING_DIRECTORIES` broadens Git discovery

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/git_worktree.py:16-30`;
  `src/harpia/engine/use_cases/create_worktree.py:97-109`
- **Criterion:** Source selection should remain aligned with the supplied path.
- **Evidence:** The sanitizer removes the environment variable that can limit
  upward repository discovery. If the supplied directory is nested under a
  different repository, Git may discover that ancestor.
- **Cause:** The sanitizer removes a broad set of discovery variables,
  including a variable that restricts discovery rather than selecting another
  repository.
- **Impact:** An operator-provided discovery boundary may no longer be applied;
  no unintended ancestor selection was reproduced in this task's tests.
- **Potential solution:** Preserve the discovery ceiling or explicitly test and
  document the intended behavior for a source path nested in another
  repository.
- **Disposition:** Informational, outside accepted corrective findings; no
  change made.

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-INFO-004 — Git subprocess has no timeout

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/git_worktree.py:32-46`
- **Criterion:** None in the accepted corrective scope specifies a Git command
  timeout.
- **Evidence:** `subprocess.run` has no timeout. Hook execution is disabled and
  stdin is `DEVNULL`, but other Git waits (for example repository locks) remain
  possible.
- **Cause:** No timeout contract or duration was approved.
- **Impact:** An unusually blocked Git command may keep the CLI/MCP operation
  waiting.
- **Potential solution:** Define an operator-approved timeout contract before
  adding timeout behavior.
- **Disposition:** Informational residual; not corrected.

#### HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-INFO-005 — Accepted destination path race remains

- **Source:** Origin `security-reviewer` finding, accepted by the operator
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:82-94,
  135-159`
- **Criterion:** No atomic/no-follow creation guarantee is part of this
  corrective task.
- **Evidence:** Path validation and Git path-based creation remain separate.
- **Cause:** Git accepts a path rather than a descriptor-relative destination.
- **Impact:** A concurrent local actor may race parent-path state.
- **Potential solution:** Revisit only if the threat model requires a stronger
  concurrency guarantee.
- **Disposition:** Accepted Informational residual; explicitly excluded from
  this corrective task.

The four accepted corrective findings were corrected. The operator approved
promotion on 2026-12-08 with `HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001-LOW-001`
accepted as a Low residual. The origin destination path race remains an accepted
Informational residual; other informational observations remain out of scope.

The required final context-reviewer handoff updated `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
`.harpia/context/decisions.md`. The architect reviewed the context diff and
confirmed `git diff --check` passed. No code or tests changed after the passing
full-suite verification. The corrective task is promoted.
