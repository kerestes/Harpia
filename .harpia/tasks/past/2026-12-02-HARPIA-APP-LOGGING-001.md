---
signature_version: 2
task_id: HARPIA-APP-LOGGING-001
kind: standard
status: deprecated
date: '2026-12-02'
module: application logging
objective: Add shared application logging across Harpia entrypoints, writing to stderr
  and a rotating core-local log file.
scope_summary: Implement shared DEBUG-capable file and stderr logging for the CLI,
  MCP, installer, continuation, and uninstaller while preserving stdout contracts.
keywords:
- cli
- installer
- logging
- mcp
- observability
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md
accepted_findings:
- harpia-app-logging-001-med-001
- harpia-app-logging-001-med-002
- harpia-app-logging-001-med-003
- harpia-app-logging-001-low-001
- harpia-app-logging-001-low-002
- harpia-app-logging-001-low-003
result_summary: null
verification_summary: null
source_path: null
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Correct the six accepted Medium and Low findings. The operator reclassified MED-001 and MED-002 as High; MED-003 and all three Low findings retain their reported severity. Informational findings are excluded."
    replacement_task: ".harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md"
    accepted_findings:
      - HARPIA-APP-LOGGING-001-MED-001
      - HARPIA-APP-LOGGING-001-MED-002
      - HARPIA-APP-LOGGING-001-MED-003
      - HARPIA-APP-LOGGING-001-LOW-001
      - HARPIA-APP-LOGGING-001-LOW-002
      - HARPIA-APP-LOGGING-001-LOW-003
    severity_overrides:
      - finding: HARPIA-APP-LOGGING-001-MED-001
        from: Medium
        to: High
      - finding: HARPIA-APP-LOGGING-001-MED-002
        from: Medium
        to: High
    skipped_stages: []
    reason: "The operator authorized a corrective cycle and explicitly raised the two priority findings to High."
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-02, then authorized this corrective cycle and reclassified MED-001 and MED-002 from Medium to High.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-02-HARPIA-APP-LOGGING-001-CORR-001.md`

## Objective

Provide consistent application logging across Harpia's Python entrypoints. Send
diagnostics to `stderr` and persist them under the managed core's
`runtime/logs/harpia.log`, while preserving all existing `stdout` protocol and
command-output contracts.

## Context and approved decisions

- `.harpia/context/current_state.md`: Harpia has CLI and MCP entrypoints; MCP
  uses stdio, and the managed core is disposable.
- `.harpia/context/architecture.md`: CLI/MCP are adapters; the managed root is
  staged, swapped, and removed as a disposable installation.
- `.harpia/context/modules.md`: current owners of CLI, MCP, config, and installer
  entrypoints.
- `.harpia/context/decisions.md`: path ownership belongs to `config.paths`;
  installer staging and continuation have a machine-readable stdout contract.
- `src/harpia/adapters/mcp/server.py` documents that protocol output stays on
  stdout and diagnostics on stderr, but application logging is not configured.
- The operator approved a shared logging configurator, DEBUG file output,
  INFO stderr output by default, environment-based stderr level override,
  5 MiB rotating files with three backups, and logs under the managed core.
- The operator accepts that logs inside the disposable core are removed by
  reinstall or uninstall.
- During installation, logging must not create or mutate the canonical managed
  root before staging in a way that changes lifecycle detection or rollback.
  The installer begins with stderr logging; once the staging root safely exists,
  file logging may target its `runtime/logs` and move with the promoted root.
  If a staging install fails and its disposable staging root is removed, stderr
  remains the diagnostic record for that failed attempt.
- All maintained task content is in English.

## Scope and non-goals

### Included

- Add a shared, import-safe logging setup module using the Python standard
  library.
- Resolve the active log directory under `<managed-root>/runtime/logs`; allow
  callers with a staging root to target that root explicitly.
- Add a rotating file handler at DEBUG, with a 5 MiB limit and three backups,
  and a stderr handler at INFO by default.
- Support `HARPIA_LOG_LEVEL` to override the stderr threshold. Accept standard
  logging level names case-insensitively; an invalid value falls back to INFO
  and reports a warning to stderr without preventing startup.
- Configure logging at Python process entrypoints, not during module import:
  the main CLI, MCP server, installer dry-run CLI, real installer, managed
  continuation, and uninstaller.
- Preserve stdout contracts, including MCP stdio and the install continuation's
  machine-readable completion JSON.
- Add useful lifecycle/operation/failure diagnostics without logging raw MCP
  arguments, project descriptions, credentials, or model response bodies.
- During installation, use stderr until staging is safely created, then direct
  file output to the staging managed root without creating the canonical root
  early or changing the staging lifecycle's root-presence decision.
- Keep the application operational if file logging cannot be initialized; report
  the file-handler failure to stderr and retain stderr logging.
- Add deterministic tests for configuration, rotation, idempotency, streams,
  failure handling, entrypoint coverage, and sensitive-data exclusion.

### Excluded

- Database, remote logging service, metrics, tracing, or a new logging
  dependency.
- New user-facing CLI flags or global YAML configuration.
- Changes to MCP tool schemas, business behavior, installer authorization, or
  uninstall ownership rules.
- Retaining logs across managed-core reinstall or uninstall.
- Automatically configuring logging merely by importing an application module.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/logging.py`
- `src/harpia/config/paths.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/install/cli.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/continuation.py`
- `src/harpia/install/uninstaller.py`
- `tests/test_logging.py`
- Relevant existing tests under `tests/` for CLI, MCP, installation,
  continuation, and uninstall behavior.
- `.harpia/context/**` for the final context-reviewer handoff only.

Do not modify package dependencies or unrelated modules unless an acceptance
criterion cannot be met within this whitelist; report and request authorization
before broadening scope.

## Acceptance criteria

- [ ] Shared logging setup uses only the Python standard library and is safe to
  call more than once without duplicating output.
- [ ] Imports alone do not configure handlers or create log directories/files.
- [ ] File output is DEBUG at
  `<managed-root>/runtime/logs/harpia.log`, rotates at 5 MiB, and retains three
  backups.
- [ ] Stderr output defaults to INFO; `HARPIA_LOG_LEVEL` can set a standard
  logging threshold, and invalid values fall back safely with a stderr warning.
- [ ] CLI, MCP, installer, continuation, and uninstaller entrypoints initialize
  the shared logging system.
- [ ] Logging never writes diagnostics to stdout; MCP protocol traffic and
  continuation JSON stdout remain valid.
- [ ] The installer does not create the canonical managed root merely to set up
  logging or otherwise alter the staging lifecycle's root-presence decision.
- [ ] Installer file logs, when a staging root exists, target that staging
  root; failed disposable staging attempts retain stderr diagnostics without
  leaving log artifacts outside the managed core.
- [ ] If file logging fails, stderr diagnostics continue and the application
  does not fail solely because the log file is unavailable.
- [ ] MCP/internal logs do not include raw tool arguments or other excluded
  sensitive payloads; client-facing MCP errors remain sanitized.
- [ ] Focused and full verification commands pass, with exact results recorded
  below.

## Verification

- `uv run --frozen pytest tests/test_logging.py tests/test_mcp_server.py tests/test_mcp_decide_stack.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_task_signing.py`
- `uv run --frozen pytest tests/test_cli.py tests/test_init.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_uninstaller.py tests/test_uninstall_script.py`
- `uv run --frozen pytest`
- `uv run --frozen ruff check src tests`
- `uv run --frozen mypy`
- `git diff --check`

Use the repository's available Python interpreter with `uv` if the default
interpreter is not selected automatically. Do not claim a command passed unless
it was actually run.

## Agents, reviewers, and context

- Implementer: `python-implementer`, limited to the permitted files and this
  task's acceptance criteria.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer`, `security-reviewer`,
  and `mcp-specialist`.
- Gate selections declined by the operator: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code reviews,
  before promotion.
- Model-family diversity must be checked before claiming cross-family review;
  report unavailability or unknown identities.

## Worktree plan

Not parallelized. Logging configuration and entrypoint integration share
contracts and lifecycle constraints; implement and integrate as one bounded
change.

## Risks and open decisions

- File logs are intentionally inside the disposable core and will be removed
  during reinstall or uninstall.
- The installer/staging boundary must not be changed by log-directory creation.
- No other open decisions remain; log level, rotation, and stderr behavior were
  approved by the operator.

## Completion evidence

The `python-implementer` reports a TDD RED run followed by implementation and
GREEN runs. The architect independently reran:

- `uv run --frozen --python /usr/bin/python3 pytest tests/test_logging.py tests/test_mcp_server.py tests/test_mcp_decide_stack.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_task_signing.py` — passed, 18 tests.
- `uv run --frozen --python /usr/bin/python3 pytest tests/test_cli.py tests/test_init.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_uninstaller.py tests/test_uninstall_script.py` — passed, 49 tests.
- `uv run --frozen --python /usr/bin/python3 pytest` — passed, 295 tests.
- `uv run --frozen --python /usr/bin/python3 ruff check src tests` — passed.
- `uv run --frozen --python /usr/bin/python3 mypy` — passed, 75 source files.
- `git diff --check` — passed.

Independent code reviews and selected gates are pending. Promotion and context
review are not yet complete.

## Deviation report and operator disposition

### Medium

#### HARPIA-APP-LOGGING-001-MED-001 — Symlinked log path can write outside the managed core

- **Source:** `security-reviewer` gate.
- **File and lines:** `src/harpia/logging.py:72-84`.
- **Criterion:** File logs must remain under `<managed-root>/runtime/logs`.
- **Evidence:** `RotatingFileHandler` opens the path without rejecting symlinked components or the log file. The security gate's deterministic probe confirmed that a symlinked `harpia.log` is followed and that the target outside the core receives log data.
- **Cause:** Path creation/opening is path-based and has no symlink/no-follow validation.
- **Impact:** A pre-positioned symlink can redirect writes and rotation effects to an unintended file outside the core.
- **Potential solution:** Reject symlinked path components and use a race-resistant no-follow creation/open strategy; review restrictive permissions.
- **Disposition:** Accepted for the corrective task; operator reclassified this finding from Medium to High.

#### HARPIA-APP-LOGGING-001-MED-002 — MCP tool calls and failures are not logged

- **Source:** `mcp-specialist` gate.
- **File and lines:** `src/harpia/adapters/mcp/server.py:110-116`; tool handlers at lines 62-142.
- **Criterion:** Approved scope requires useful operation/failure diagnostics throughout the application.
- **Evidence:** Only server startup is logged. A deterministic failing `check_stack_compatibility` call left the Harpia log file empty; FastMCP emitted only a generic tool error.
- **Cause:** Logging was added at the server entrypoint but not around tool execution/failure paths.
- **Impact:** Local debugging cannot correlate tool operations or diagnose failures from Harpia's managed log.
- **Potential solution:** Log generic tool start/completion/failure events without arguments, descriptions, exception messages, or response payloads.
- **Disposition:** Accepted for the corrective task; operator reclassified this finding from Medium to High.

#### HARPIA-APP-LOGGING-001-MED-003 — Integration/privacy/stream test coverage is missing

- **Sources:** `reviewer` finding HARPIA-APP-LOGGING-001-R1 and `reviewer-2` finding R2-01; treated as one duplicate finding.
- **File and lines:** `tests/test_logging.py:10-81`; related entrypoints are listed in the task scope.
- **Criterion:** Scope requires deterministic tests for streams, entrypoint coverage, and sensitive-data exclusion.
- **Evidence:** Tests cover the configurator, rotation, idempotency/import behavior, file failure, and invalid levels, but do not assert setup at each entrypoint, stdout purity during logging/entrypoint execution, or absence of representative sensitive MCP payloads in logs.
- **Cause:** Tests exercise the shared configurator directly, while integration/privacy checks were left to code inspection and reviewer probes.
- **Impact:** Future regressions could route diagnostics to stdout or add payload logging without being caught by the committed test suite.
- **Potential solution:** Add focused entrypoint tests, assert stdout remains protocol/functional-only, and inspect log contents after MCP success and failure using representative sensitive values.
- **Disposition:** Accepted for the corrective task; severity remains Medium.

### Low

#### HARPIA-APP-LOGGING-001-LOW-001 — Promoted staging handler retains the obsolete staging path

- **Source:** `reviewer-2` finding R2-02.
- **File and lines:** `src/harpia/install/staging.py:117-120,141`; `src/harpia/logging.py:29-35`.
- **Criterion:** Rotating file output must remain usable at the managed core path.
- **Evidence:** The installer configures the rotating handler with the staging path, then renames that directory to the canonical root. The open descriptor continues appending, but rollover later uses the obsolete path. Parent and continuation processes may also rotate the same file without cross-process coordination.
- **Cause:** Handler configuration is not refreshed after stage promotion; standard rotating handlers do not coordinate multiple processes.
- **Impact:** Rotation or concurrent install logging may fail or race, though the reviewer considered ordinary install volume unlikely to reach the rotation threshold.
- **Potential solution:** Reconfigure to the canonical root after promotion and assess/document the single-writer assumption.
- **Disposition:** Accepted for the corrective task; severity remains Low.

#### HARPIA-APP-LOGGING-001-LOW-002 — Uninstaller creates a short-lived log file inside the root being removed

- **Source:** `reviewer-2` finding R2-03.
- **File and lines:** `src/harpia/install/uninstaller.py:414-417`; `src/harpia/logging.py:72-84`.
- **Criterion:** Uninstall preserves safe removal behavior and logs remain inside the managed core.
- **Evidence:** After confirmation, the uninstaller creates and holds a log file under the root before removal. If removal fails, this can leave a newly-created runtime/log artifact; a narrow race can recreate a vanished root for logging. A reviewer probe confirmed the current plan-equality guard remains unaffected and `rmtree` succeeds with the open handler.
- **Cause:** File logging is enabled immediately before removal although the file is short-lived and removed with the root.
- **Impact:** Unnecessary mutation of the disposable root during uninstall; no outside-root write or current plan-guard failure was confirmed.
- **Potential solution:** Keep the uninstaller stderr-only, or close/avoid file logging when the root is about to be removed.
- **Disposition:** Accepted for the corrective task; severity remains Low.

#### HARPIA-APP-LOGGING-001-LOW-003 — Continuation failure log lacks the cause

- **Source:** `reviewer-2` finding R2-05.
- **File and lines:** `src/harpia/install/continuation.py:259-260`.
- **Criterion:** Include useful failure diagnostics without logging excluded payloads.
- **Evidence:** The persistent log records only a static failure message; the exception detail is printed to transient stderr.
- **Cause:** Failure logging omits safe diagnostic context.
- **Impact:** Post-mortem inspection of the managed log cannot identify the continuation failure category.
- **Potential solution:** Log exception type or a bounded sanitized diagnostic while keeping raw inputs and sensitive payloads excluded.
- **Disposition:** Accepted for the corrective task; severity remains Low.

### Informational

#### HARPIA-APP-LOGGING-001-INFO-001 — Invalid log-level warning can repeat

- **Source:** `reviewer-2` finding R2-04.
- **File and lines:** `src/harpia/logging.py:17-26`.
- **Criterion:** Invalid levels fall back safely with a stderr warning.
- **Evidence:** The warning is emitted on each configuration call; the review probe observed duplicates in multi-configuration flows.
- **Cause:** Warning emission occurs during each threshold resolution.
- **Impact:** Duplicate stderr noise only.
- **Potential solution:** Emit once per process or only when the invalid configuration changes.
- **Disposition:** Excluded from the corrective scope by the operator's selection of Medium and Low findings; remains unresolved.

#### HARPIA-APP-LOGGING-001-INFO-002 — Transient file-handler failures are not retried

- **Source:** `reviewer-2` finding R2-06.
- **File and lines:** `src/harpia/logging.py:76-85`.
- **Criterion:** File logging failure must not stop application operation; this criterion is met.
- **Evidence:** The configuration key is cached even when file-handler creation fails, so a later identical call returns without retrying.
- **Cause:** The cache records the attempted configuration rather than successful file-handler state.
- **Impact:** A transient failure leaves the process on stderr-only logging until the configuration key changes or the process restarts.
- **Potential solution:** Cache successful file-handler setup separately or retry a failed setup on a later call.
- **Disposition:** Excluded from the corrective scope by the operator's selection of Medium and Low findings; remains unresolved.

### Review and verification summary

- QA gate: pass, no findings; ran 28 focused tests, `git diff --check`, and import/CLI/MCP/dry-run/rotation probes. Real install/uninstall was not run by QA.
- MCP gate: the Medium tool-logging finding above; protocol stdout and sanitized responses were otherwise verified.
- Security gate: the Medium symlink finding above; no raw sensitive payload logging was observed.
- Reviewer and reviewer-2: independent reports received. Reviewer-2 independently reran the architect's 18/49/295 test groups, Ruff, mypy (75 files), and `git diff --check`.
- Architect verification: focused groups passed (18 and 49 tests), full suite passed (295 tests), Ruff passed, mypy passed (75 source files), and `git diff --check` passed.
- Model-family diversity: reviewer-2 declared MiMo. The reviewer and implementer did not declare model identities in their agent resources, so full reviewer/implementer family diversity is not claimed.
- **Operator disposition:** The operator authorized a corrective cycle for the six Medium and Low findings. MED-001 and MED-002 were reclassified as High. The two Informational observations remain unresolved and outside the corrective scope. The original task is deprecated and preserved here; the corrective task is `.harpia/tasks/current.md`.

## Corrective-cycle disposition

The original review report is preserved above. The operator authorized correction
of all three Medium and all three Low findings; MED-001 and MED-002 are High by
explicit operator reclassification. INFO-001 and INFO-002 are excluded from this
corrective task and remain unresolved, not fixed.

The corrective cycle uses the lifecycle event recorded above. No implementation
or review stage was skipped.
