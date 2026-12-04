---
signature_version: 2
task_id: HARPIA-OPENCODE-WRITE-PROVENANCE-001
kind: standard
status: promoted
date: '2026-12-04'
module: observability-harness-registration
objective: Record privacy-preserving process provenance for Harpia CLI/MCP starts
  and Harpia-owned OpenCode config writes to correlate future changes with Harpia
  actions.
scope_summary: Add safe INFO events for CLI/MCP process origins and Harpia-owned OpenCode
  config mutations; exclude debug toggles and external process tracing.
keywords:
- cli
- logging
- mcp
- observability
- opencode
- process-provenance
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Promoted privacy-preserving Harpia CLI/MCP provenance and OpenCode
  mutation logs; installer lifecycle rollback logging remains an operator-accepted
  unresolved residual.
verification_summary: 'Architect: focused tests 80 passed; full suite 441 passed;
  Ruff, mypy (80 source files), and git diff --check passed. Reviewer reported MED-001;
  operator accepted it unresolved. Context reviewer updated observability.md and architect
  reviewed the diff. reviewer-2 and gates were explicitly bypassed.'
source_path: .harpia/tasks/past/2026-12-04-HARPIA-OPENCODE-WRITE-PROVENANCE-001.md
---

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-04"
    authorized_by: operator
    scope: "This canonical logging task only."
    skipped_stages:
      - optional-gate-selection
      - reviewer-2
    reason: "The operator explicitly selected no optional gates and only reviewer."
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on
  2026-12-04, selected no optional gates, and explicitly requested only
  `reviewer`. The operator approved promotion on 2026-12-04 with
  `HARPIA-OPENCODE-WRITE-PROVENANCE-001-MED-001` accepted as an unresolved
  residual. This is approval with accepted risk, not a corrective cycle.
- Origin task: none
- Replacement task: none
- Gate selection: no optional gates selected by explicit operator decision.
  The selector was not called; no automated gate recommendation was produced.

## Objective

Add low-volume INFO records that identify Harpia CLI/MCP process origins and
every Harpia-owned mutation of OpenCode's global MCP configuration, so future
configuration changes can be correlated with Harpia actions without logging
secrets or configuration contents.

## Context and approved decisions

- `.harpia/context/observability.md` documents that the Harpia logger accepts
  DEBUG records, writes DEBUG and higher to its rotating managed log, and sends
  INFO and higher to stderr by default. Existing code logs a generic CLI startup
  message and generic MCP tool lifecycle events without arguments.
- `src/harpia/adapters/cli/app.py` has a Typer callback exposing the invoked
  subcommand, but `main()` currently logs only `Starting Harpia CLI`.
- `src/harpia/adapters/mcp/server.py` logs generic tool events and MCP server
  startup. Tool arguments and descriptions must remain absent from logs.
- OpenCode registration can write through `OpenCodeAdapter` migration,
  protocol persistence, removal, and delegated `opencode mcp add`. Failed
  installer registration may also restore a captured OpenCode file directly
  through `install.registration._restore_targets`.
- External actors such as an editor, OpenCode itself, and Herdr are outside
  Harpia's application logging boundary. The system audit service currently
  fails with `Operation not permitted`; inotify reports events but not writer
  identity. This task does not claim to attribute external writes.
- No debug command, debug mode toggle, or persistent diagnostic setting is
  approved. The selected behavior is low-volume INFO logging that is always
  active.

## Scope and non-goals

### Included

- Log safe CLI command identity and process metadata: PID, PPID, and the direct
  parent executable basename/comm when available.
- Log MCP server process metadata at startup and correlate MCP tool lifecycle
  events with the process PID.
- Log start, outcome, and failure for Harpia-owned OpenCode configuration
  mutations, including delegated CLI registration and rollback restoration.
- Keep records at INFO level and avoid capturing raw arguments, command lines,
  environment variables, configuration content, or secrets.
- Add focused tests for process metadata, mutation event coverage, redaction,
  and unchanged read-only behavior.
- Update `.harpia/context/observability.md` with the verified logging contract
  and its external-writer limitation.

### Excluded

- A `harpia debug` command, `--on`/`--off` mode, or persistent debug setting.
- OS-level audit/ptrace configuration, `strace` orchestration, or claims that
  Harpia logs identify external file writers.
- Changes to OpenCode configuration behavior, registration/removal semantics,
  MCP tool contracts, or Herdr.
- Logging arbitrary CLI/MCP arguments, full command lines, environment values,
  project file contents, or OpenCode configuration payloads.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/context/observability.md`
- `src/harpia/logging.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/install/registration.py`
- `src/harpia/install/uninstaller.py`
- `tests/test_logging.py`
- `tests/test_cli.py`
- `tests/test_mcp_server.py`
- `tests/test_harness_adapters.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_uninstaller.py`

Do not modify other paths.

## Acceptance criteria

- [x] Harpia CLI records the invoked command and process PID/PPID; the direct
  parent identity is recorded when available, with a safe unknown fallback.
- [x] Harpia MCP startup records process PID/PPID and available direct-parent
  identity; tool lifecycle records contain a PID for correlation while
  continuing to omit tool inputs and descriptions.
- [ ] Every Harpia-owned OpenCode configuration mutation path in scope emits
  start and terminal outcome/failure records with operation, target basename,
  and PID, including delegated `opencode mcp add` and installer rollback.
- [x] Read-only OpenCode observations and read-only MCP operations do not emit
  configuration-write events.
- [x] Logs contain no raw CLI arguments, command line, environment, config
  content, or secret values.
- [x] Logging failures do not change CLI/MCP operation outcomes or cause
  configuration mutation behavior to change.
- [x] The focused tests verify event coverage and redaction, and observability
  context accurately states that external writers are not attributed.
- [x] No `harpia debug` command or debug toggle is added.

## Verification

- `uv run pytest -q tests/test_logging.py tests/test_cli.py tests/test_mcp_server.py tests/test_harness_adapters.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py`
- `uv run pytest -q`
- `uv run ruff check`
- `uv run mypy`
- `git diff --check`

Record exact commands, exit codes, warnings, and limitations.

## Optional gate selection

- Optional gates: none, explicitly selected by the operator.
- `select_gates` was not called because the operator selected no gates directly.
- The mandatory context-reviewer handoff remains required after implementation,
  tests, and review.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewer selected: `reviewer`
- Skipped independent reviewer: `reviewer-2`, by explicit operator decision;
  its independent review evidence is absent.
- Optional gates: none, by explicit operator decision.
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.
- Model-family diversity: report only if identities are known.

## Worktree plan

Not parallelized. CLI/MCP provenance, OpenCode write paths, and installer
rollback logging share the logging contract and tests.

## Risks and open decisions

- Parent process identity may be unavailable or platform-dependent; log a
  non-sensitive unknown marker rather than failing the application.
- Low-volume INFO records are always enabled; do not turn this into raw argument
  or content logging.
- These records attribute Harpia-owned actions only. External editors, OpenCode,
  and Herdr still require separate process-level evidence.
- The operator explicitly bypassed the optional gate selector and
  `reviewer-2`; record these as skipped validation, not passed validation.

## Completion evidence

- Implementer report: logs were added for Harpia CLI/MCP process provenance,
  OpenCode adapter mutations, and install-registration rollback.
- Architect verification:
  - `uv run pytest -q tests/test_logging.py tests/test_cli.py tests/test_mcp_server.py tests/test_harness_adapters.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py` — exit 0, 80 passed.
  - `uv run pytest -q` — exit 0, 441 passed.
  - `uv run ruff check` — exit 0, all checks passed.
  - `uv run mypy` — exit 0, 80 source files.
  - `git diff --check` — exit 0.
- Reviewer performed an independent code review and did not rerun verification.
- `reviewer-2` and optional gates were skipped by explicit operator decision;
  no evidence from those stages is claimed.
- The operator approved promotion on 2026-12-04 with
  `HARPIA-OPENCODE-WRITE-PROVENANCE-001-MED-001` accepted as an unresolved
  residual. This approval does not mean the installer rollback path was fixed
  or that the corresponding acceptance criterion passed.
- Context reviewer updated `.harpia/context/observability.md`; the architect
  reviewed its diff and confirmed the operator-accepted rollback limitation is
  stated as unresolved.

## Deviation report and operator disposition

Findings are ordered by severity. The operator approved promotion with the
Medium finding accepted as an unresolved residual; it is not described as
corrected. The context-reviewer handoff is complete.

### Medium

**HARPIA-OPENCODE-WRITE-PROVENANCE-001-MED-001 — Installer lifecycle rollback is not logged**

- **Source:** `reviewer`; independently confirmed by the architect.
- **File and line:** `src/harpia/install/installer.py:715-724` and `759-765`.
- **Violated criterion:** Acceptance criterion 3 requires logging every
  Harpia-owned OpenCode config mutation, including installer rollback.
- **Evidence:** `_restore_harness_files()` unlinks or restores snapshotted
  harness files directly; `_restore_lifecycle_references()` invokes it from the
  staging-install rollback callback. These writes are separate from the
  instrumented `install.registration._restore_targets()`.
- **Cause:** `src/harpia/install/installer.py` contains this mutation path but
  was omitted from the task whitelist, so it was not instrumented.
- **Impact:** A failed installer lifecycle can restore `opencode.json` or
  `opencode.jsonc` without a Harpia provenance event.
- **Potential solution:** In an explicitly authorized corrective task, add
  payload-free start/outcome/failure events for OpenCode targets in
  `_restore_harness_files()` and add focused rollback coverage.
- **Disposition:** Confirmed deviation, explicitly accepted by the operator as
  an unresolved residual on 2026-12-04. It is not corrected; the installer
  rollback path remains without provenance events. No correction cycle was
  requested or started.

### Low

**HARPIA-OPENCODE-WRITE-PROVENANCE-001-LOW-001 — Observability context handoff is pending**

- **Source:** `reviewer`; independently confirmed by the architect.
- **File and line:** `.harpia/context/observability.md:20-48`.
- **Violated criterion:** Task acceptance criteria 6 and 7 require documenting
  the verified provenance logging contract and its external-writer limitation.
- **Evidence:** The reviewer observed that the initial implementation diff
  lacked the required context update. The context reviewer subsequently added
  the process provenance fields, payload-free OpenCode mutation events, external
  writer boundary, and the accepted rollback residual.
- **Cause:** The context update was intentionally deferred to the required
  context-reviewer handoff after operator approval.
- **Impact:** Before the final handoff, maintainers lacked the updated logging
  contract and attribution boundary.
- **Potential solution:** Update the observability context from final code and
  evidence, then have the architect inspect the diff.
- **Disposition:** Resolved by the final context-reviewer handoff; architect
  reviewed the diff. No other context files changed.
