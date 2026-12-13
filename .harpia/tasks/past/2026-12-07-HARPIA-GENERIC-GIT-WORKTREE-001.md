---
signature_version: 2
task_id: HARPIA-GENERIC-GIT-WORKTREE-001
kind: standard
status: deprecated
date: '2026-12-07'
module: engine
objective: Add a generic Git worktree creation operation shared by the CLI and MCP
  adapters.
scope_summary: Create confirmed Git worktrees through one typed engine use case; exclude
  Harpia registration and harness preparation.
keywords:
- cli
- confirmation
- git worktree
- mcp
- subprocess
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-07-HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001.md
accepted_findings:
- harpia-generic-git-worktree-001-low-001
- harpia-generic-git-worktree-001-low-002
- harpia-generic-git-worktree-001-med-001
- harpia-generic-git-worktree-001-med-002
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/mcp_functions/001-generic-worktree-operation.md
---

# Task: Generic Git worktree operation for CLI and MCP

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorized
    date: '2026-12-07'
    replacement_task: HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001
    accepted_findings:
      - HARPIA-GENERIC-GIT-WORKTREE-001-MED-001
      - HARPIA-GENERIC-GIT-WORKTREE-001-MED-002
      - HARPIA-GENERIC-GIT-WORKTREE-001-LOW-001
      - HARPIA-GENERIC-GIT-WORKTREE-001-LOW-002
    accepted_residuals:
      - HARPIA-GENERIC-GIT-WORKTREE-001-MED-003 (accepted as Informational; no correction)
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on
  2026-12-07 and selected `qa-engineer` and `security-reviewer` as optional
  gates. The operator clarified that the active task in `Harpia_Implement` is on
  another branch and does not block this task in `Harpia_Skills`.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (corrective task `HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001`)
- Source plan: `.harpia/tasks/future/mcp_functions/001-generic-worktree-operation.md`

## Objective

Add a generic Git worktree creation operation usable with Harpia and non-Harpia
repositories, implemented once in the engine and exposed through CLI and MCP
adapters.

## Context and approved decisions

- Harpia CLI and MCP adapters translate inputs to shared typed requests and
  engine use cases.
- Existing project registration, Harpia initialization, and native agent/skill
  materialization are outside this task.
- Git state is authoritative for existing worktrees and checked-out branches.
  Harpia metadata is not introduced as a second Git state store.
- The default target is a sibling of the source worktree:
  `<repository-name>-worktree-<safe-branch-name>`.
- The operator may choose a different target. The exact resolved target must be
  confirmed before creating the worktree.
- CLI obtains confirmation interactively. MCP does not prompt during the tool
  call; its caller must obtain confirmation beforehand and pass the exact target.
- The task supports explicit creation of a new branch and use of an existing
  local branch. It does not infer the mode or implicitly create remote-tracking
  branches.
- The default branch-derived path component uses a readable slug: retain ASCII
  letters, digits, `.`, `_`, and `-`; convert path separators and runs of other
  characters to `-`; trim unsafe leading/trailing punctuation. Reject an
  existing destination rather than silently selecting another path. A caller
  may supply another destination.
- The MCP adapter requires the exact target path as an explicit argument; it
  does not select a default target during the tool call. The caller must obtain
  confirmation before invoking the tool and pass that confirmed path. This is
  an out-of-band caller obligation, not a human-confirmation event that Harpia
  can verify.
- Destinations inside the source worktree are rejected. This task does not edit
  `.gitignore` or any other ignore configuration.
- Harpia preparation and its post-creation recovery behavior belong to the
  dependent worktree-preparation task, not this generic operation.
- The operator approved these clarifications after reviewing the future task
  card. No application files were changed during planning.

## Scope and non-goals

### Included

- Add a typed request and one shared engine use case for worktree creation.
- Add thin CLI and MCP adapters for that use case.
- Validate the source as a Git worktree/repository and derive the default target
  from its Git top-level root.
- Use deterministic branch-derived path normalization and reject collisions.
- Validate source and target paths, existing destinations, and checked-out
  branches before creating a worktree.
- Execute Git using structured arguments, never shell interpolation of
  branch/path text.
- Ensure no Git or filesystem side effect occurs before target confirmation.
- Report the resulting worktree path and branch on success.
- If Git has created a worktree but the operation cannot verify or report the
  result, report the surviving worktree and recovery information; do not claim
  rollback.

### Excluded

- Harpia project registration or agent/skill materialization.
- Project-family or worktree-instance metadata; the dependent metadata task owns
  that behavior.
- `harpia init` changes.
- Worktree removal or automatic developer-agent launching.
- Worktree destinations inside the source worktree.
- Changes to tracked `.gitignore` or other ignore configuration.
- Automatic tracking or checkout of remote branches.

## Permitted files

- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- New worktree use case under `src/harpia/engine/use_cases/`
- New Git worktree helper under `src/harpia/`
- `src/harpia/adapters/cli/`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- Directly related CLI/MCP tests and new worktree tests

Do not edit `.harpia/tasks/future/README.md`, the future-task cards, or unrelated
files. Do not modify files belonging to the active task in `Harpia_Implement`.

## Acceptance criteria

- [ ] One typed engine use case is shared by CLI and MCP.
- [ ] The operation works with a Git repository without Harpia metadata.
- [ ] The default destination is the deterministic, confirmed sibling path
  described above.
- [ ] A user-selected destination is honored only after validation and explicit
  confirmation.
- [ ] CLI shows the exact resolved target and prompts before any side effect.
- [ ] MCP does not rely on an interactive prompt; the caller supplies the
  confirmed exact target as a required explicit path, with no tool-side default
  and no claim that Harpia verifies the caller's prior interaction.
- [ ] Branch creation and use of an existing local branch are explicit request
  modes and are tested.
- [ ] Remote branch tracking is not inferred or created implicitly.
- [ ] Invalid sources, invalid or nested destinations, existing destinations,
  unsafe branch-derived path collisions, and branches already checked out in
  another worktree fail clearly without unintended creation.
- [ ] Git commands use argv/structured process calls, not shell interpolation.
- [ ] Failure after Git creates a worktree reports its surviving path and
  recovery action rather than claiming rollback.
- [ ] No Harpia registration, harness materialization, or ignore-file mutation
  occurs.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py
```

The tests must use disposable temporary Git repositories only.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

The architect runs this after the implementer's perimeter tests pass and before
reviewer/gate launch.

### Other checks

```bash
.venv/bin/python -m ruff check src/harpia/engine src/harpia/adapters/cli src/harpia/adapters/mcp tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py
.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters
git diff --check
```

Record exact commands, exit codes, warnings, and limitations.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/HARPIA-GENERIC-GIT-WORKTREE-001/` workspaces without
  modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `security-reviewer`.
- The operator selected these gates explicitly; the selection is not inferred
  from a recommendation.
- Harpia MCP `select_gates` was attempted with all five registered optional gate
  IDs for this project directory, but returned `Unable to select gates for the
  supplied project`. No selector result is claimed. The operator's explicit
  selection remains authoritative.
- The independent reviewer pair remains mandatory and separate from optional
  gates.
- Record any MCP `select_gates` result as advisory evidence. It does not
  supersede the operator's explicit gate selection.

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
- Optional gates selected by the operator: `qa-engineer`, `security-reviewer`.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Verify registered roles, worktree scope, permission profile, and availability
  before delegation.
- Model-family diversity is not yet verified.

## Worktree plan

Not parallelized. This task has one shared engine/adapter contract and must be
implemented in the current `Harpia_Skills` worktree. The active task in
`Harpia_Implement` is a separate branch/worktree and remains untouched.

## Risks and open decisions

- Branch-derived path normalization can collide; reject collisions rather than
  silently selecting another destination.
- Custom targets outside the source worktree may still need operator-managed
  cleanup or IDE/indexing configuration.
- Git may create a worktree before a later verification/reporting failure; report
  the surviving path and recovery information.
- No remote branch tracking, Harpia registration, harness copying/materializing,
  or `.gitignore` changes are authorized by this task.

## Completion evidence

### Implementer report

- Implementer: `backend-developer`, selected by the future task card.
- Changed files:
  `src/harpia/engine/requests.py`,
  `src/harpia/engine/dispatcher.py`,
  `src/harpia/engine/use_cases/create_worktree.py`,
  `src/harpia/git_worktree.py`,
  `src/harpia/adapters/cli/app.py`,
  `src/harpia/adapters/mcp/contracts.py`,
  `src/harpia/adapters/mcp/translator.py`,
  `src/harpia/adapters/mcp/server.py`,
  `tests/test_worktree_engine.py`,
  `tests/test_cli_worktree.py`, and `tests/test_mcp_worktree.py`.
- TDD: the initial task-perimeter test run exited 2 during collection because
  `CreateWorktreeRequest` did not yet exist. The implementer then added the
  implementation and focused cases; its final perimeter run passed.
- Implementer-reported verification:
  - `.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py`
    — exit 0, 16 passed.
  - `.venv/bin/python -m ruff check src/harpia/engine src/harpia/adapters/cli src/harpia/adapters/mcp tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py`
    — exit 0.
  - `.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters`
    — exit 0, no issues in 28 source files.
  - `git diff --check` — exit 0.

### Architect verification

- Fresh perimeter run:
  `.venv/bin/python -m pytest -q tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py`
  — exit 0, 16 passed.
- Full-suite gate:
  `.venv/bin/python -m pytest -q`
  — exit 1, 697 passed and 1 failed in 178.52 seconds.
  Failure: `tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields`;
  expected serialized state fields omit `provider`, but actual state includes
  `provider`.
- The failing test and `src/harpia/install/continuation_state.py` are unchanged
  from HEAD (`git diff --exit-code HEAD -- tests/test_mcp_runtime_corrections.py src/harpia/install/continuation_state.py`
  — exit 0). The changed task files do not include either path. This is a
  preliminary out-of-scope/baseline observation; reviewer disposition is
  pending, and no claim is made that the full suite passed.
- `.venv/bin/python -m ruff check src/harpia/engine src/harpia/adapters/cli src/harpia/adapters/mcp tests/test_worktree_engine.py tests/test_cli_worktree.py tests/test_mcp_worktree.py`
  — exit 0, all checks passed.
- `.venv/bin/python -m mypy src/harpia/engine src/harpia/adapters`
  — exit 0, no issues in 28 source files.
- `git diff --check` — exit 0, no output.
- Harpia MCP `select_gates` had returned
  `Unable to select gates for the supplied project`; the operator's explicit
  selection of `qa-engineer` and `security-reviewer` was recorded instead.
- QA engineer: no applicable QA finding. It independently inspected the diff
  and task evidence, did not rerun repository tests, and did not verify live
  CLI/MCP interoperability.
- Reviewer: no objective finding. It inspected the diff and evidence but did
  not rerun tests; it could not independently establish the full-suite failure's
  baseline status.
- Reviewer-2: reported one Low error-boundary finding, one Low full-suite
  baseline/gate observation, and Informational observations about porcelain
  parsing, default path naming, a weak remote-tracking assertion, and recovery
  details/test coverage. It independently confirmed the full-suite failure was
  unchanged from HEAD and traced the stale assertion to earlier installer
  behavior.
- Security reviewer: reported three Medium observations concerning Git hooks,
  destination path races, and inherited repository-selecting Git environment
  variables.
- Reviewers and gates did not modify files. Initial review reports were isolated.
- Model-family diversity between implementer/reviewers is unknown.
- No context-reviewer handoff or promotion has occurred.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

#### HARPIA-GENERIC-GIT-WORKTREE-001-MED-001 — Inherited Git environment can redirect repository operations

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/git_worktree.py:13-20`
- **Criterion:** Source validation and worktree creation must operate on the
  requested Git repository.
- **Evidence:** The subprocess uses `git -C <repository>` but inherits
  repository-selecting environment variables such as `GIT_DIR` and
  `GIT_WORK_TREE`. Those variables can override normal repository discovery.
- **Cause:** `run_git` does not sanitize repository-selecting Git environment
  variables.
- **Impact:** Inspection or mutation may address a different repository from
  the requested source path.
- **Potential solution:** Remove or explicitly set repository-selecting Git
  environment variables at the subprocess boundary, retaining only an
  explicitly approved environment.
- **Disposition:** Pending operator decision; security finding, not corrected.

#### HARPIA-GENERIC-GIT-WORKTREE-001-MED-002 — Worktree creation may execute repository hooks

- **Source:** `security-reviewer`; corroborating subprocess observation from
  `reviewer-2`
- **File and line:** `src/harpia/git_worktree.py:13-24`;
  `src/harpia/engine/use_cases/create_worktree.py:145-153`
- **Criterion:** The generic operation's external side effects must be
  understood and safely bounded.
- **Evidence:** `git worktree add` checks out files and may run a configured
  `post-checkout` hook. The subprocess inherits stdin and has no timeout;
  reviewer-2 noted a hook could read from the MCP stdio stream or hang.
- **Cause:** The operation invokes Git with inherited environment and default
  hook behavior without a hook policy or disclosure.
- **Impact:** A selected repository may execute hook code with Harpia's
  privileges, interfere with MCP stdio, or block the call. No hook execution was
  exercised in verification.
- **Potential solution:** Disable hooks for this operation using a controlled
  hooks path and prevent child stdin from consuming MCP protocol input; or
  explicitly disclose hook execution and require separate authorization.
- **Disposition:** Pending operator decision; security finding, not corrected.

#### HARPIA-GENERIC-GIT-WORKTREE-001-MED-003 — Destination path validation has a concurrent replacement race

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:79-90, 132-153`
- **Criterion:** The created worktree should use the exact validated and
  confirmed destination.
- **Evidence:** The target is resolved and checked before confirmation; Git uses
  the path later. A concurrent change to a parent directory or symlink can occur
  between these operations. The race was not exercised.
- **Cause:** Validation and Git's path-based filesystem creation are separate
  operations without an atomic/no-follow boundary.
- **Impact:** A concurrent local actor may redirect creation after the
  destination was confirmed.
- **Potential solution:** Revalidate immediately before creation, use a
  protected parent where feasible, and document any residual race that Git's
  path-based interface cannot eliminate.
- **Disposition:** Pending operator decision; the task did not specify an
  atomic concurrency guarantee.

### Low

#### HARPIA-GENERIC-GIT-WORKTREE-001-LOW-001 — Git inspection errors can escape the CLI error boundary

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:39-65, 132-134`;
  `src/harpia/git_worktree.py:9-31`; `src/harpia/adapters/cli/app.py:406-418`
- **Criterion:** Invalid or unverifiable Git state should fail clearly.
- **Evidence:** `_worktree_branches`/`_validate_branch` can propagate
  `GitWorktreeCommandError`, which is not a `WorktreeError`; the CLI catches
  only `WorktreeError`. A Git inspection failure can therefore escape as a
  traceback. `Path.cwd()` can also raise for a deleted current directory when
  resolving a relative target.
- **Cause:** Validation-phase errors are not normalized at the use-case
  boundary.
- **Impact:** Rare Git-state or deleted-working-directory failures have poorer
  CLI diagnostics; no worktree creation is shown for these paths.
- **Potential solution:** Normalize Git inspection and path-resolution failures
  to `WorktreeError` and add a focused regression.
- **Disposition:** Pending operator decision; limited error-presentation
  deviation, not corrected.

#### HARPIA-GENERIC-GIT-WORKTREE-001-LOW-002 — Full-suite gate failed on an unrelated baseline test

- **Source:** Architect verification; independently analyzed by `reviewer-2`
- **File and line:** `tests/test_mcp_runtime_corrections.py:166-183`;
  `src/harpia/install/continuation_state.py:60-94`
- **Criterion:** The task's architect full-suite gate is expected to pass.
- **Evidence:** `.venv/bin/python -m pytest -q` exited 1 with 697 passed and one
  failure, because the test's expected mapping omits `provider`. The test and
  implementation file are unchanged from HEAD; reviewer-2 traced the provider
  field to ancestor commit `dc4f1e8`, which did not update that assertion.
- **Cause:** An earlier installer change added the serialized provider field
  without updating the test expectation.
- **Impact:** The full-suite verification gate is not green, although the
  failing code is outside this task's changed files and no causal relation to
  this worktree change was identified.
- **Potential solution:** Accept as a pre-existing, out-of-scope baseline
  residual, or authorize a separate corrective task for the stale assertion.
- **Disposition:** Pending operator decision. The full-suite result is failed,
  not passed.

### Informational

#### HARPIA-GENERIC-GIT-WORKTREE-001-INFO-001 — Porcelain verification is fragile for newline-containing paths

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:109-123`;
  `src/harpia/git_worktree.py:27-31`
- **Criterion:** Post-creation failure must report surviving worktree recovery.
- **Evidence:** `git worktree list --porcelain` is parsed line-by-line; a path
  containing a newline may not parse correctly.
- **Cause:** The parser uses non-NUL porcelain output.
- **Impact:** Verification may report failure for an unusual valid path, but the
  failure reports the surviving target and manual recovery guidance.
- **Potential solution:** Consider NUL-delimited porcelain parsing if support
  for newline-containing paths is required.
- **Disposition:** Informational; no acceptance failure confirmed.

#### HARPIA-GENERIC-GIT-WORKTREE-001-INFO-002 — Default path uses source worktree directory name

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:68-72`;
  `tests/test_worktree_engine.py:38-58`
- **Criterion:** Default target is a deterministic sibling of the source
  worktree.
- **Evidence:** The implementation uses `source_root.name` for the sibling
  prefix. This is the source worktree directory name.
- **Cause:** “Repository name” in the future card is interpreted as the
  top-level source worktree directory.
- **Impact:** A linked worktree may produce a prefix different from the main
  checkout directory name.
- **Potential solution:** No change unless the operator intended the canonical
  main checkout's name rather than the source worktree's name.
- **Disposition:** Rejected as a deviation: the approved task specifies the
  sibling of the source worktree; this remains a documented interpretation.

#### HARPIA-GENERIC-GIT-WORKTREE-001-INFO-003 — Remote-tracking test assertion is weak

- **Source:** `reviewer-2`
- **File and line:** `tests/test_worktree_engine.py:186-198`
- **Criterion:** Remote tracking must not be inferred or created implicitly.
- **Evidence:** The assertion searches for a remote ref in `git show-ref
  --heads`, which only lists local heads; the fixture does not establish a
  remote-tracking branch.
- **Cause:** The test's assertion does not directly exercise an existing remote
  ref.
- **Impact:** Test coverage is weaker than its stated intent. Implementation
  inspection shows existing mode checks `refs/heads/<name>` and does not request
  remote tracking.
- **Potential solution:** If revisited, create a temporary remote-tracking ref
  and assert no tracking branch is created.
- **Disposition:** Informational coverage gap; no behavior failure confirmed.

#### HARPIA-GENERIC-GIT-WORKTREE-001-INFO-004 — Recovery message does not mention a potentially surviving new branch

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/engine/use_cases/create_worktree.py:145-167`;
  `tests/test_worktree_engine.py:215-238`
- **Criterion:** Recovery reporting after a partial Git operation.
- **Evidence:** Git may create a new branch before worktree checkout completes;
  an error reports a surviving path but does not state whether the branch also
  remains. The no-target/no-interaction error path lacks a direct test.
- **Cause:** Recovery guidance focuses on the worktree path and does not
  distinguish a surviving branch from a surviving worktree.
- **Impact:** The operator may need additional Git inspection after a partial
  creation failure. The task's required surviving-path recovery criterion is
  satisfied.
- **Potential solution:** Include branch-state guidance and test the
  non-interactive missing-target engine path if more complete recovery
  information is desired.
- **Disposition:** Informational; no acceptance failure confirmed.

#### HARPIA-GENERIC-GIT-WORKTREE-001-INFO-005 — Model-family diversity is unknown

- **Source:** Architect process evidence; reviewer reports
- **File and line:** Not applicable; delegated model identities are not exposed
  in the available project configuration.
- **Criterion:** Disclose review-family limitations rather than claim diversity.
- **Evidence:** Model-family identity for the implementer and reviewers could
  not be verified.
- **Cause:** Delegation/tool configuration does not expose model assignments.
- **Impact:** Cross-family diversity cannot be claimed.
- **Potential solution:** Use explicitly distinct families if they are available
  and exposed in a future cycle.
- **Disposition:** Environment/process limitation; disclosed, not a code
  deviation.

No finding has been corrected. The three Medium findings and two Low findings
remain pending operator disposition. The informational observations are
recorded separately; the default-path interpretation is rejected as a
deviation. No context-reviewer handoff or promotion has occurred.


## Corrective-cycle disposition — 2026-12-07

The operator authorized a corrective-only cycle and approved correction of only
these findings: `HARPIA-GENERIC-GIT-WORKTREE-001-MED-001` (sanitize inherited
repository-selecting Git environment), `HARPIA-GENERIC-GIT-WORKTREE-001-MED-002`
(disable repository hooks for the Harpia worktree operation and prevent child
stdin from inheriting MCP stdio), `HARPIA-GENERIC-GIT-WORKTREE-001-LOW-001`
(normalize Git inspection/path failures for the CLI), and
`HARPIA-GENERIC-GIT-WORKTREE-001-LOW-002` (align the stale continuation-state
test expectation with the existing `provider` field so the full suite can pass).
The replacement task is
`.harpia/tasks/current.md`, `HARPIA-GENERIC-GIT-WORKTREE-001-CORR-001`.

The operator rejected Medium severity for
`HARPIA-GENERIC-GIT-WORKTREE-001-MED-003` as disproportionate for the local
concurrency scenario and accepted it as an Informational residual; it is not in
the corrective scope. The newline-path porcelain observation, weak
remote-tracking test assertion, partial-branch recovery detail, and unknown
review-model-family identity remain informational/out of scope. The default
source-worktree directory naming interpretation was rejected as a deviation.

QA and security gates selected for the origin task are carried into this
corrective-only cycle. The mandatory independent reviewer pair remains selected.
The original findings and verification evidence above are preserved; no
correction or promotion is implied by this archive entry.
