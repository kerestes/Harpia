---
signature_version: 2
task_id: HARPIA-APP-LOGGING-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: application logging
objective: Correct the six accepted High, Medium, and Low findings from the application-logging
  review.
scope_summary: Secure managed log writes, record safe MCP operation diagnostics, add
  integration/privacy/stream tests, and fix accepted staging, uninstall, and failure-diagnostic
  findings.
keywords:
- logging
- mcp
- security
- staging
- tests
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001.md
replacement_task: null
accepted_findings:
- harpia-app-logging-001-low-001
- harpia-app-logging-001-low-002
- harpia-app-logging-001-low-003
- harpia-app-logging-001-med-001
- harpia-app-logging-001-med-002
- harpia-app-logging-001-med-003
result_summary: >-
  Implemented application logging and the corrective changes; promoted with
  operator-accepted residual findings preserved in this task and project context.
verification_summary: >-
  Architect verification: focused groups 26 and 32 passed; full suite 306
  passed; Ruff, mypy (75 source files), and git diff --check passed.
  Reviewer-2 independently reran the verification suite; QA ran focused tests
  and probes. Context reviewer updated and architect reviewed six context
  documents; final git diff --check passed. Residual findings are accepted, not
  described as corrected.
source_path: .harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001.md
---

# Task: Correct application logging review findings

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized a corrective cycle on 2026-12-02 for all six Medium and Low findings, reclassified MED-001 and MED-002 as High, and approved promotion with the reviewed residual findings accepted.
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001.md`
- Replacement task: none
- Accepted findings: all three original Medium findings and all three original Low findings. The two original Informational findings are excluded and remain unresolved.

## Objective

Correct only the six accepted findings from the original application-logging
review. Preserve the approved logging behavior and protocol boundaries while
ensuring logs cannot escape the managed core through symlinks, adding safe MCP
operation diagnostics, closing the specified integration-test gaps, and
correcting staging, uninstall, and continuation-failure diagnostics.

## Context and approved decisions

- The original task, implementation evidence, independent reviews, gates, and
  complete deviation report are preserved in
  `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001.md`.
- The operator accepted all three Medium and all three Low findings for
  correction. The operator reclassified
  `HARPIA-APP-LOGGING-001-MED-001` (symlink redirection) and
  `HARPIA-APP-LOGGING-001-MED-002` (missing MCP operation logs) from Medium to
  High. This severity override is explicit and applies only to this task.
- `HARPIA-APP-LOGGING-001-MED-003` remains Medium.
  `HARPIA-APP-LOGGING-001-LOW-001`, `LOW-002`, and `LOW-003` remain Low.
- The two Informational findings (`INFO-001` repeated invalid-level warning and
  `INFO-002` no retry after file-handler initialization failure) are excluded;
  they remain unresolved and must not be reported as fixed.
- Preserve the original logging contract: DEBUG rotating file logs under
  `<managed-root>/runtime/logs/harpia.log`, INFO stderr default, configurable
  stderr level, no diagnostics on stdout, and no raw sensitive MCP payloads.
- Preserve installer staging safety: do not create or mutate the canonical root
  before the staging lifecycle determines root presence. Logs for an
  unsuccessful disposable stage must not leave artifacts outside the managed
  core.
- Preserve uninstaller confirmation/removal ordering. Staging and uninstall
  diagnostic changes must not weaken rollback or safe-removal behavior.
- All maintained task and source content must be in English.

## Accepted findings and correction scope

### HARPIA-APP-LOGGING-001-MED-001 — High by operator reclassification

Prevent symlinked managed-root/runtime/logs components or the log file from
redirecting writes or rotation outside the core. File logging must fail closed
to stderr if the destination cannot be safely opened. Apply restrictive
permissions to newly created log directories/files where supported. Add
deterministic tests for symlinked directory and file targets, outside-target
non-modification, and permissions.

### HARPIA-APP-LOGGING-001-MED-002 — High by operator reclassification

Log generic start, completion, and failure events for MCP tool execution through
the shared logger. Do not log tool arguments, descriptions, credentials,
exception messages containing untrusted content, or model response bodies.
Preserve sanitized client-facing errors and the stdio protocol contract.

### HARPIA-APP-LOGGING-001-MED-003 — Medium

Add deterministic tests that exercise logging integration at the relevant
entrypoints, verify diagnostics never leak into stdout, and inspect log content
after representative MCP success/failure calls to prove sensitive values are
excluded.

### HARPIA-APP-LOGGING-001-LOW-001 — Low

After stage promotion, retarget the installer process's file handler to the
canonical root so subsequent rotation uses a valid path. Preserve the staging
root-presence decision and ensure installer/continuation writes remain
serialized or otherwise safe; document any remaining single-writer assumption.

### HARPIA-APP-LOGGING-001-LOW-002 — Low

Keep uninstall diagnostics on stderr without creating a new file under the root
being removed. Do not recreate the managed root solely for logging. Preserve
confirmation, plan validation, and removal behavior.

### HARPIA-APP-LOGGING-001-LOW-003 — Low

Record a useful, bounded continuation failure diagnostic in the persistent log,
such as the exception type or another sanitized cause category, without adding
raw user input or secrets. Preserve the existing stderr presentation and JSON
stdout contract.

## Scope and non-goals

### Included

- Correct only the six accepted findings.
- Add focused deterministic tests for symlink containment, file/directory
  permissions, MCP operation logs, stdout/stderr separation, sensitive-data
  exclusion, post-promotion logging, uninstall side effects, and continuation
  failure diagnostics.
- Use standard-library logging and retain the existing file rotation policy.
- Run all verification commands below and record exact results.

### Excluded

- Correcting the two Informational findings; they remain unresolved.
- Changing logging levels, rotation limits, log location, or accepted log
  retention behavior.
- New dependencies, remote logging, metrics, tracing, databases, CLI flags, or
  global configuration.
- Changes to MCP schemas, business behavior, install authorization, registry
  formats, or unrelated lifecycle behavior.
- Changes outside the whitelist without reporting the need and obtaining
  authorization.
- Starting another corrective cycle without a new explicit operator decision.

## Permitted files

- `src/harpia/logging.py`
- `src/harpia/config/paths.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/uninstaller.py`
- `src/harpia/install/continuation.py`
- `tests/test_logging.py`
- `tests/test_mcp_server.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_check_stack_compatibility.py`
- `tests/test_mcp_task_signing.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_real.py`
- `tests/test_uninstaller.py`
- `tests/test_uninstall_script.py`
- `.harpia/tasks/current.md` for correction evidence and disposition only

Do not modify other application modules, dependencies, context, or task history.
The origin task is archived and must not be rewritten during implementation.

## Acceptance criteria

- [ ] Symlinks in managed-root/runtime/logs path components or at the active log
  file cannot redirect writes or rotation outside the managed core.
- [ ] Unsafe or unsupported log destinations fall back to stderr without
  failing application startup or writing outside the managed root.
- [ ] Newly created log directory/file permissions are restricted to the
  current user where the platform supports permission modes; tests verify the
  supported platform behavior.
- [ ] MCP tools emit generic start/completion/failure records to the Harpia
  logger without arguments, descriptions, credentials, raw exception messages,
  or response payloads.
- [ ] Deterministic entrypoint/integration tests verify stdout remains free of
  diagnostics and MCP protocol/continuation contracts remain intact.
- [ ] Sensitive marker values supplied as MCP inputs do not occur in stderr or
  managed log contents after success and failure paths.
- [ ] After staging promotion, the parent install process can rotate using the
  canonical path; failed staging does not leave logs outside the disposable
  managed core or change the canonical-root presence decision.
- [ ] Uninstaller file logging does not create/recreate files or directories
  inside the root it is about to remove; confirmation and plan checks remain
  unchanged.
- [ ] Continuation failure records include a useful sanitized cause category in
  the log without leaking excluded payloads; stderr and JSON stdout behavior is
  preserved.
- [ ] The six accepted findings are corrected, all changes remain in the
  whitelist, and the two Informational findings remain explicitly unresolved.

## Verification

- `uv run --frozen pytest tests/test_logging.py tests/test_mcp_server.py tests/test_mcp_decide_stack.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_task_signing.py`
- `uv run --frozen pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_uninstaller.py tests/test_uninstall_script.py`
- `uv run --frozen pytest`
- `uv run --frozen ruff check src tests`
- `uv run --frozen mypy`
- `git diff --check`

Use the repository's available Python interpreter with `uv` if the default
interpreter is not selected automatically. Record exact commands, exit codes,
warnings, and limitations; the origin task's verification does not substitute
for fresh corrective-cycle evidence.

## Agents, reviewers, and context

- Implementer: `python-implementer`, limited to this task's whitelist.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer`, `security-reviewer`,
  and `mcp-specialist`.
- Gate selections declined by the operator: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Model-family diversity must be checked before claiming cross-family review;
  report unknown identities or unavailable diversity.
- Context reviewer: required after implementation, tests, and code reviews,
  before promotion.

## Worktree plan

Not parallelized. The secure file-handler, MCP diagnostics, and install lifecycle
changes share logging and stream constraints; one implementer owns the whitelist.

## Risks and open decisions

- Symlink-safe rotation must fail closed on platforms where required no-follow
  behavior cannot be provided safely.
- Preserve startup availability and protocol output when file logging is
  unavailable.
- The operator severity override applies only to MED-001 and MED-002. The
  original review labels remain preserved in the origin task.
- Informational findings are excluded and remain unresolved.
- No other open decisions remain.

## Completion evidence

The `python-implementer` reports a targeted RED run for symlink redirection,
permissions, and MCP logging. It reports that the staging, uninstall, and
continuation regression tests were added after their implementation changes, so
RED was not observed for those three corrections.

The architect independently ran:

- `uv run --frozen pytest tests/test_logging.py tests/test_mcp_server.py tests/test_mcp_decide_stack.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_task_signing.py` — passed, 26 tests.
- `uv run --frozen pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_uninstaller.py tests/test_uninstall_script.py` — passed, 32 tests.
- `uv run --frozen pytest` — passed, 306 tests.
- `uv run --frozen ruff check src tests` — passed.
- `uv run --frozen mypy` — passed, 75 source files.
- `git diff --check` — passed.

QA independently ran the two focused test groups (26 and 32 passed),
`git diff --check`, and probes for symlinked rollover targets, promoted-root
rotation, CLI/MCP stream behavior, and uninstaller effects. The MCP gate passed
without findings in its protocol scope. Security review confirmed hard-link
redirection despite the no-follow implementation. Reviewer-2 independently
reran both focused groups, the full suite, Ruff, mypy (75 files), and
`git diff --check`.

The two Informational origin findings remain unresolved and excluded. Independent
review and the selected gates are complete. Context review and promotion are
blocked pending operator disposition of the findings below.

## Deviation report and operator disposition

The task is limited to the six explicitly accepted findings. Any new finding or
required scope expansion must be reported to the operator; do not broaden this
corrective cycle automatically.

- **Informational process deviation:** The implementer did not observe a
  pre-implementation RED result for the staging, uninstall, and continuation
  regression tests. Those tests were added after their behavior changes and now
  pass. No acceptance criterion was reported as skipped; reviewers must assess
  the evidence and any residual coverage risk.

### High

#### HARPIA-APP-LOGGING-001-CORR-001-HIGH-001 — Existing hard-linked active log can modify an external file

- **Source:** `reviewer`, confirmed by `security-reviewer` and `reviewer-2`.
- **File and lines:** `src/harpia/logging.py:86-93`.
- **Criterion:** Accepted `MED-001`, reclassified High by the operator; log
  writes must remain within the managed core.
- **Evidence:** Existing active files are opened with `O_NOFOLLOW` and checked
  for regular-file type, but link count is not checked. A deterministic probe
  created a hard link from `runtime/logs/harpia.log` to an outside file; a log
  write changed the outside file (link count 2).
- **Cause:** No-follow protects against symlinks but not a regular inode with
  another hard link outside the managed directory.
- **Impact:** A log write can modify external data, so the high-priority
  containment criterion remains unmet.
- **Potential solution:** Reject or safely replace an existing active log with
  unexpected link count; test that the external hard-link target remains
  unchanged. Define handling for link-count changes after open.
- **Disposition:** Accepted residual risk by operator approval to promote. The
  symlink case is corrected; hard-link writes outside the core remain possible
  and are not described as fixed.

### Medium

#### HARPIA-APP-LOGGING-001-CORR-001-MED-001 — Uninstaller regression test is non-discriminating

- **Source:** `reviewer-2` finding F-02.
- **File and lines:** `tests/test_uninstaller.py:128-142`.
- **Criterion:** Accepted `MED-003` requires deterministic integration tests;
  accepted `LOW-002` requires uninstall not to create file logs under the root
  being removed.
- **Evidence:** The current test asserts successful uninstall and that the root
  is absent afterward. Reviewer-2 reproduced the prior buggy behavior inside
  the same flow: the log was created under the root and removed by `rmtree`, so
  both assertions still passed.
- **Cause:** The test observes only the end state and does not assert that no
  file handler or log directory was created before removal.
- **Impact:** Reintroducing the uninstall logging side effect would not fail
  this test.
- **Potential solution:** Assert stderr-only configuration during uninstall or
  spy on removal/file setup to prove `runtime/logs` is never created.
- **Disposition:** Accepted residual risk by operator approval to promote.

### Low

#### HARPIA-APP-LOGGING-001-CORR-001-LOW-001 — FIFO at the active log path can block startup

- **Source:** `reviewer-2` finding F-01.
- **File and lines:** `src/harpia/logging.py:86-93`.
- **Criterion:** Accepted `MED-001`; unsafe destinations must fail closed to
  stderr without hanging startup.
- **Evidence:** Opening an existing FIFO for writing blocks before the
  subsequent `S_ISREG` check can reject it. A reviewer probe remained blocked
  until terminated.
- **Cause:** The open flags do not include nonblocking behavior, and regular
  file type is checked only after opening.
- **Impact:** A pre-positioned special file can hang a file-logging entrypoint.
- **Potential solution:** Use nonblocking open and reject non-regular files, or
  otherwise validate safely before opening.
- **Disposition:** Accepted residual risk by operator approval to promote.

#### HARPIA-APP-LOGGING-001-CORR-001-LOW-002 — Single-writer/sequential-handoff assumption is undocumented

- **Source:** `reviewer-2` finding F-03.
- **File and lines:** `src/harpia/logging.py:67-159`;
  `src/harpia/install/staging.py:117-146`.
- **Criterion:** Accepted `LOW-001` requires serialized/safe installer and
  continuation writes and documentation of any remaining single-writer
  assumption.
- **Evidence:** The post-promotion handler is retargeted, but the code/task
  contains no explicit concurrency assumption. Multiple processes can have
  handlers for the same file; writes and rotation have no inter-process lock.
- **Cause:** The fix relies on synchronous install/continuation sequencing but
  does not record that limitation.
- **Impact:** Future concurrent writes could interleave or race rotation without
  maintainers knowing the intended constraint.
- **Potential solution:** Document the sequential handoff/single-writer
  assumption, or implement coordination if concurrent writers are required.
- **Disposition:** Accepted residual risk by operator approval to promote.

#### HARPIA-APP-LOGGING-001-CORR-001-LOW-003 — Continuation success and entrypoint stream tests are incomplete

- **Source:** `reviewer-2` finding F-04; MCP gate and QA reported the same
  in-memory-versus-stdio limitation.
- **File and lines:** `tests/test_install_lifecycle_stage1_stage2.py:427-452`;
  no direct tests for `continuation.main` success or CLI/installer logging
  entrypoints.
- **Criterion:** Accepted `MED-003` requires deterministic entrypoint tests and
  verification of continuation stdout contracts.
- **Evidence:** The continuation test covers failure only, preconfigures the
  logger itself, and does not assert stdout is empty. No success-path test
  asserts the exact completion JSON while logging is enabled. MCP tests use
  FastMCP's in-memory client rather than a spawned stdio server.
- **Cause:** Tests verify records and in-memory stream capture but not every
  process entrypoint or the continuation success protocol path.
- **Impact:** Removing entrypoint setup or routing diagnostics into continuation
  stdout could escape the focused logging tests.
- **Potential solution:** Add a continuation success test for exact JSON stdout,
  assert empty stdout on continuation failure, and add subprocess-level stdio
  coverage or focused entrypoint-configuration tests.
- **Disposition:** Accepted residual risk by operator approval to promote.

#### HARPIA-APP-LOGGING-001-CORR-001-LOW-004 — Failed staging log cleanup lacks a regression test

- **Source:** `reviewer-2` finding F-05.
- **File and lines:** `src/harpia/install/staging.py:117-120`; no corresponding
  assertion in `tests/test_install_lifecycle_stage1_stage2.py`.
- **Criterion:** Accepted `LOW-001` and task acceptance require failed staging
  not to create canonical-root artifacts or leave logs outside the managed core.
- **Evidence:** Promotion success is tested. Existing failed-stage tests predate
  this logging change and do not assert log artifact locations.
- **Cause:** Tests cover the successful promoted-root path but not logger
  cleanup on rollback.
- **Impact:** A regression that leaves a log artifact outside the failed
  disposable stage could pass.
- **Potential solution:** Add a failed-staging test asserting canonical-root
  presence/content is unchanged and no sibling/outside log artifact remains.
- **Disposition:** Accepted residual risk by operator approval to promote.

#### HARPIA-APP-LOGGING-001-CORR-001-LOW-005 — File descriptor leaks if active-file initialization fails

- **Source:** `reviewer-2` finding F-06.
- **File and lines:** `src/harpia/logging.py:70-75,198-205`.
- **Criterion:** Accepted `MED-001` requires safe fail-closed initialization.
- **Evidence:** If `_open_active()` raises after `_open_directory()` succeeds,
  the partially constructed handler's directory descriptor is not closed before
  `configure_logging` falls back to stderr. A reviewer probe measured one leaked
  descriptor per failed configuration attempt.
- **Cause:** The handler constructor does not close its directory descriptor
  when active-file opening raises.
- **Impact:** Repeated failed setups with changing configuration keys can
  consume file descriptors.
- **Potential solution:** Close the directory descriptor in constructor
  exception cleanup and add a deterministic leak regression test.
- **Disposition:** Accepted residual risk by operator approval to promote.

### Informational and out-of-scope observations

#### HARPIA-APP-LOGGING-001-CORR-001-INFO-001 — Parse failures before continuation logging setup are stderr-only

- **Source:** `reviewer-2` finding F-07.
- **File and lines:** `src/harpia/install/continuation.py:232-262`.
- **Evidence:** Invalid JSON/state can fail before the managed root is
  established and before `configure_logging`; the cause is sent to stderr but
  not a managed log.
- **Disposition:** Accepted unresolved limitation at promotion; failures before
  state parsing/configuration remain stderr-only.

#### HARPIA-APP-LOGGING-001-CORR-001-INFO-002 — Three out-of-whitelist files are inherited origin changes

- **Source:** `reviewer-2` finding F-08 and reviewer scope observation.
- **Files:** `src/harpia/adapters/cli/app.py`,
  `src/harpia/install/cli.py`, and `src/harpia/install/installer.py`.
- **Evidence:** The diff against HEAD includes these origin-task entrypoint
  changes. Architect's pre-corrective implementation status already showed the
  same files modified before the corrective implementer was delegated; the
  implementer reports leaving them unchanged. Their hunks are within the
  original task's whitelist.
- **Disposition:** Rejected as a corrective-scope violation; retained as
  inherited, uncommitted origin-task work. No corrective edits to these files
  are evident.

### Review summary and operator disposition

- Reviewer-1 confirmed the hard-link escape and the six accepted behavior
  fixes; noted that the three origin files above were outside the corrective
  whitelist in the combined diff.
- Reviewer-2 confirmed the hard-link escape, identified the Medium
  non-discriminating uninstall test and the Low findings above, and reproduced
  the full verification set.
- Security gate confirmed hard-link writes to an outside target. It did not
  establish containment against a concurrent same-user rename of an opened log
  directory; no concurrent rename probe was run.
- MCP gate passed with no MCP behavior findings; it noted the absence of a
  subprocess-level stdio test.
- QA gate passed with no observed behavior failure; it independently verified
  symlink rejection, modes, rotation after promotion, uninstall behavior, and
  continuation failure logging.
- Reviewer-2 declared MiMo; reviewer-1 declared GPT-6 Luna/OpenAI. The
  implementer's model identity is unknown, so cross-family review diversity
  against the implementer is not claimed.
- **Operator disposition:** The operator authorized promotion after reviewing
  the reports and residual findings. This is approval with accepted residual
  risks; it does not mean unresolved findings were corrected.
- Accepted residuals: the High hard-link write escape; the Medium
  non-discriminating uninstall test; the Low FIFO startup hang, undocumented
  writer-serialization assumption, incomplete continuation/entrypoint and
  failed-staging tests, and possible file-descriptor leak; the Informational
  continuation parse-failure logging boundary; and the two unresolved
  Informational findings inherited from the origin task.
- Resolved behavior: symlink rejection, generic payload-free MCP operation
  logs, post-promotion handler retargeting, stderr-only uninstaller logging, and
  sanitized continuation failure-category logging.
- No review or gate was skipped. The implementation's lack of a pre-change RED
  run for staging, uninstall, and continuation tests remains a recorded process
  deviation, not evidence that those tests failed.
- Final context handoff: the context reviewer updated
  `.harpia/context/observability.md`, `index.md`, `current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`. The architect reviewed
  the final context diff, checked links/ownership and residual claims, and ran
  `git diff --check` successfully after the handoff. The context reviewer could
  not run shell-based diff/status or tests; the architect supplied that
  verification.
- Task promoted with the accepted residuals above. No Git commit was made or is
  authorized by this disposition.
