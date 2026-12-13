---
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-002
kind: corrective
status: deprecated
date: '2026-12-03'
module: adapters/harness/opencode
objective: Close OpenCode configuration integrity and registration lifecycle findings
scope_summary: Prevent JSONC token fusion, concurrent edit loss, and stale-layer continuation;
  add missing safety tests
keywords:
- concurrency
- correction
- jsonc
- mcp
- opencode
- protocol
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-OPENCODE-PROTOCOL-001-CORR-003.md
accepted_findings:
- harpia-opencode-low-001
- harpia-opencode-low-002
- harpia-opencode-medium-001
- harpia-opencode-medium-002
- harpia-opencode-medium-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
---
# Task: Correct OpenCode protocol registration integrity

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-002
kind: corrective
status: deprecated
date: '2026-12-03'
module: adapters/harness/opencode
objective: Close OpenCode configuration integrity and registration lifecycle findings
scope_summary: Prevent JSONC token fusion, concurrent edit loss, and stale-layer continuation;
  add missing safety tests
keywords:
- concurrency
- correction
- jsonc
- mcp
- opencode
- protocol
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
replacement_task: .harpia/tasks/current.md
accepted_findings:
- harpia-opencode-low-001
- harpia-opencode-low-002
- harpia-opencode-medium-001
- harpia-opencode-medium-002
- harpia-opencode-medium-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorized
    date: '2026-12-03'
    origin_task: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
    accepted_findings:
      - HARPIA-OPENCODE-MEDIUM-001
      - HARPIA-OPENCODE-MEDIUM-002
      - HARPIA-OPENCODE-MEDIUM-003
      - HARPIA-OPENCODE-LOW-001
      - HARPIA-OPENCODE-LOW-002
    operator_decision: >
      Correct the confirmed findings from the origin deviation report. For
      previously owned stale conflicting OpenCode layers, prefer a non-success
      registration result that aborts reinstall over proceeding with the old
      launcher. Preserve unrelated configuration and do not broaden into a
      general multi-layer rollback redesign.
  - type: operator_runtime_evidence
    date: '2026-12-03'
    evidence: >
      The operator reports that with OpenCode closed, the global configuration
      changed from an empty mcp.servers map to a Harpia local entry containing
      the managed harpia-mcp command and protocol 2026-07-28. This confirms
      registration while the client is stopped in that trial; it does not yet
      establish persistence after OpenCode starts or identify a later writer.
  - type: selected_optional_gates
    date: '2026-12-03'
    gates:
      - qa-engineer
      - mcp-specialist
    not_selected:
      - security-reviewer
      - catalog-curator
  - type: architect_test_sufficiency_checkpoint
    date: '2026-12-03'
    instruction: >
      Implementer writes extensive tests first. The architect checks test
      sufficiency after implementation and before any review or gate. If tests
      are insufficient, return to the implementer and do not launch reviews or
      gates until accepted.
  - type: architect_test_sufficiency_accepted
    date: '2026-12-03'
    evidence: >
      Architect inspected the expanded protocol-write and stale-migration
      concurrency tests, JSONC malformed-token cases, prior-owned layer
      conflict behavior, unreadable postcondition, and archived/current task
      signature validation, then independently reran all task verification
      commands before any reviews or gates.
  - type: read_only_live_diagnostics
    date: '2026-12-03'
    operator_authorization: >
      The operator asked the architect to inspect OpenCode/Harpia logs, system
      logs, and public reports after the Harpia entry disappeared again.
    scope_and_result: >
      Read-only inspection only. The global configuration remains unchanged
      by the architect; the Harpia MCP entry is absent. The exact file writer
      could not be identified retrospectively because audit logging was
      inactive/unavailable.
  - type: additional_read_only_diagnostics
    date: '2026-12-03'
    scope: >
      Inspect effective config sources, OpenCode and Harpia logs, process
      status, the installed Herdr plugin, and public documentation. No config
      or process was modified.
    evidence: >
      Global opencode.json still has an empty mcp.servers map. Its mtime
      (2026-12-03 00:17:24.586950098 local) precedes config.updated events
      across four locations by less than one second. The running service is
      OpenCode 2.4.3; its connected Harpia entries predate that reload. The
      installed Herdr server plugin reports pane/session state over the Herdr
      socket and has no opencode.json write behavior; Herdr docs identify
      plugin files and cli.json/tui.jsonc as its OpenCode integration files.
      Auditd, ausearch, strace, and file-watch utilities are unavailable or
      inactive, so the historical writer cannot be identified from this host
      snapshot.
  - type: corrective_cycle_disposition
    date: '2026-12-03'
    replacement_task: .harpia/tasks/current.md
    accepted_residuals:
      - HARPIA-CORR2-MED-001
    correction_requested:
      - HARPIA-CORR2-LOW-001
    operator_override: >
      The architect may edit the permitted test file directly and run the
      suite; skip python-implementer, reviewer, reviewer-2, QA, and MCP gate
      for this narrow correction. Call only context-reviewer and promote this
      correction if verification and context handoff pass.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator explicitly authorized a new corrective cycle on
  2026-12-03, accepted the recommended fail-closed handling for previously owned
  stale conflicts, and selected `qa-engineer` and `mcp-specialist`. On
  2026-12-03, the operator accepted `HARPIA-CORR2-MED-001` as a residual risk
  and authorized a test-only correction for `HARPIA-CORR2-LOW-001` with the
  process override recorded above.
- Origin task:
  `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`
- Replacement task: `.harpia/tasks/current.md`

## Objective

Correct the five accepted findings from the origin task while preserving the
operator-approved OpenCode protocol registration:

- prevent a concurrent config edit from being overwritten at the commit
  boundary;
- reject malformed JSONC where comment removal would join adjacent tokens;
- fail rather than proceed with a previously owned stale Harpia registration
  when supported global layers conflict;
- add a focused test for unreadable post-registration configuration; and
- preserve valid YAML task metadata when archiving the origin task.

## Context and approved decisions

- The origin task's ordered deviation report is preserved at
  `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`.
- The operator authorized corrections for
  `HARPIA-OPENCODE-MEDIUM-001`,
  `HARPIA-OPENCODE-MEDIUM-002`,
  `HARPIA-OPENCODE-MEDIUM-003`,
  `HARPIA-OPENCODE-LOW-001`, and
  `HARPIA-OPENCODE-LOW-002`.
- The operator chose fail-closed behavior for `previously_owned=True` when
  conflicting OpenCode layers would otherwise leave a stale managed command:
  registration must fail, not return `preserved` and let reinstall continue.
- The operator reports a manual closed-OpenCode registration changed
  `mcp.servers` from empty to a local Harpia entry with the absolute managed
  launcher and `protocol: "2026-07-28"`. This is operator-provided evidence,
  not an independently observed live test.
- The OpenCode 2.4.2 `server-discover-probe-1` protocol mismatch and upstream
  issue evidence remain recorded in the origin task.
- The operator mentioned new Harpia core logs for later monitoring. This task
  does not add or change core logging; operational monitoring is deferred until
  after this corrective task.

## Scope and non-goals

### Included

- Strengthen OpenCode's structured config write so a detected change at the
  final pre-replacement check is not overwritten; report non-success on
  mismatch.
- Add a deterministic regression test that changes the config immediately
  before the write boundary and proves that the new value is preserved.
- Treat removed JSONC comments as token-separating whitespace and reject
  malformed token fusion before any write.
- For previously owned registrations, return `failed` on divergent global
  Harpia layers so reinstall aborts rather than continuing with an old command.
  Keep the existing preserve behavior for unowned conflicting entries.
- Test that an unreadable post-CLI configuration is not reported as completed.
- Correct the archived origin task's YAML status indentation while preserving
  its report, lifecycle, accepted findings, and disposition.
- Keep protocol persistence at `2026-07-28` and retain existing Harpia entry
  options and unrelated configuration.

### Excluded

- Editing the operator's real `~/.config/opencode/` configuration or running
  live registration/monitoring; the operator will monitor after this task.
- Automatic reconnection or a `harpia reconnect --mcp` command.
- New Harpia core logging or changes to logging configuration.
- A general multi-layer transaction/rollback redesign. If this bounded fix
  cannot safely prevent stale-runtime continuation without that broader
  redesign, stop and report the blocker instead of extending scope.
- New dependencies, generic configuration frameworks, Codex/Claude changes,
  FastMCP changes, or unrelated accepted findings.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`
  (archive lifecycle and the accepted task-YAML repair only)
- `.harpia/tasks/past/2026-11-28-launcher-harness-registration-correction.md`
  (replacement-task lineage correction only)
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/adapters/harness/base.py` (only if needed for an expected-content
  guarded write; no unrelated behavior changes)
- `src/harpia/install/registration.py` (only if a narrow status propagation
  change is needed to ensure previously owned conflict aborts)
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- `tests/test_install_lifecycle_stage1_stage2.py` (only if needed to verify
  reinstall abort/rollback behavior)

No other files may be modified without a new operator decision.

## Acceptance criteria

- [ ] Tests are added and run before implementation changes. The red tests
      reproduce each accepted behavior/coverage finding, including the write
      boundary race and comment-token fusion.
- [ ] A config change injected after the adapter's initial compare but
      immediately before replacement is detected; the new content remains
      intact and registration does not report completion.
- [ ] The implementation documents the exact guarantee and any residual
      limitation; it does not claim race-free protection against writers it
      cannot coordinate with.
- [ ] JSONC comments preserve token separation. Inputs such as
      `{"a":1/*c*/2}` and analogous split literals fail parsing, are not
      rewritten, and do not produce successful registration.
- [ ] With `previously_owned=True`, divergent global entries that would leave a
      stale Harpia launcher produce `failed`; the install path does not treat
      that outcome as a warning and continue. Config layers remain unchanged.
- [ ] Unowned conflicting entries remain preserved without overwrite.
- [ ] An `OSError`/unreadable postcondition after CLI execution returns
      non-success and is covered by a deterministic temporary-home test.
- [ ] The archived origin task and new current task signature blocks parse as
      valid YAML; the origin's report remains preserved and points to this
      replacement task.
- [ ] The `2026-07-28` protocol remains in fresh OpenCode registrations;
      existing Harpia entry options and unrelated settings remain unchanged.
- [ ] Codex/Claude definitions and unrelated registration behavior remain
      unchanged.
- [x] Architect accepts expanded test sufficiency before reviewers and gates.

## Verification

Run and report exact commands, exit codes, test counts, warnings, and limits:

- `uv run pytest tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest`
- `uv run ruff check src/harpia/adapters/harness/opencode.py src/harpia/adapters/harness/base.py src/harpia/install/registration.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run mypy src/harpia`
- `git diff --check`

All tests use temporary homes/configuration. Do not invoke the real user's
OpenCode registration or write to their home configuration.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer`, `mcp-specialist`
- Optional gates recommended but not selected: `security-reviewer`
- Optional gates not relevant: `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Architect test-sufficiency checkpoint: required after implementation and
  fresh verification, before any reviewer or gate. If insufficient, return to
  implementer and rerun verification before launching reviews.
- Context reviewer: required after implementation, tests, and review, before
  promotion.

## Worktree plan

Not parallelized. The OpenCode adapter, guarded file write, and their tests share
the same mutation boundary.

## Risks and open decisions

- A portable filesystem compare-and-swap is not assumed. The implementation
  must describe exactly what it detects and must stop rather than claim a
  stronger guarantee than it provides.
- A global conflict failure must prevent a previously owned reinstall from
  continuing with a stale runtime; verify the existing lifecycle response
  without broadening the accepted multi-layer rollback scope.
- The operator's closed-OpenCode before/after config evidence does not establish
  what happens after OpenCode startup or identify a writer that might later
  alter the config.

## Completion evidence

### Implementer TDD evidence

- The implementer reports the focused pre-change harness run exited `1` with
  5 failed and 20 passed, reproducing comment-token fusion, write-boundary
  edit loss, and previously owned conflict preservation.
- The stale-migration write-boundary test was added before that implementation
  change: `uv run pytest tests/test_harness_adapters.py::test_opencode_stale_migration_preserves_edit_at_write_boundary -q`
  exited `1` because the concurrent edit was overwritten and migration reported
  `completed`; after the change the same test exited `0`.
- Implementer reports 52 focused tests and all 334 full-suite tests passed,
  plus Ruff, mypy, and `git diff --check`.

### Architect verification and test-sufficiency checkpoint — 2026-12-03

- `uv run pytest tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit 0; 52 passed in 1.68s.
- `uv run pytest` — exit 0; 334 passed in 36.08s.
- `uv run ruff check src/harpia/adapters/harness/opencode.py src/harpia/adapters/harness/base.py src/harpia/install/registration.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit 0; all checks passed.
- `uv run mypy src/harpia` — exit 0; no issues in 77 source files.
- `git diff --check` — exit 0.
- Test coverage accepted before reviewers/gates. It covers both protocol
  persistence and stale migration at the final guarded-write boundary, comment
  token fusion and JSONC preservation, previously owned and unowned layer
  conflicts, unreadable postconditions, install failure propagation, task
  metadata parsing, idempotency, ownership, and unrelated-entry preservation.
  The remaining non-atomic-CAS limitation is explicitly documented; no
  race-free guarantee is claimed against uncoordinated writers.

### Independent review and gate reports — 2026-12-03

- `reviewer`: no confirmed findings; all declared verification commands exited
  0, with 52 focused and 334 full-suite tests passing.
- `qa-engineer`: pass; no deviations; all declared verification commands
  exited 0.
- `mcp-specialist`: no blocking findings; all declared verification commands
  exited 0.
- `reviewer-2`: confirmed findings D1 (Medium), D2 (Low), and D3
  (scope-ambiguous removal-path observation); all declared verification
  commands exited 0, with 52 focused and 334 full-suite tests passing.
- Reviewer-family limitation: reviewer-2 reported the Mimo model family.
  Implementer and reviewer model families are unknown; full cross-family
  diversity cannot be confirmed.

### Live incident evidence — read-only

- `opencode --version` reports `v2.4.3`. A background
  `/home/kerestes/.opencode/bin/opencode serve --service` process was active
  after the operator closed the UI; the v2.4.3 release notes document that the
  app can remain running in the background.
- The operator's Harpia entry was present and four OpenCode locations logged
  `mcp connected server=harpia tools=4` between
  `2026-12-02T23:03:53Z` and `2026-12-02T23:05:02Z`.
- `~/.config/opencode/opencode.json` mtime is
  `2026-12-02T23:17:24.586950098Z`. At
  `2026-12-02T23:17:24.995Z` through `23:17:26.267Z`, OpenCode logged
  `config.updated` across Harpia_Logs, Front_Angular, Harpia_Historico, and
  Harpia, with provider/model updates. The current global `mcp.servers` is
  empty, `opencode debug config` sees no Harpia entry in loaded global
  documents, `opencode mcp list` reports no servers, and no Harpia MCP process
  is running.
- Harpia's core log confirms installer completion and four MCP process starts,
  then only generic `Starting Harpia CLI` entries around the reload window; it
  does not record command arguments, configuration writes, or stop reasons.
- The installed `herdr-agent-state.js` is integration version 13. Its source
  uses `node:net` to report pane/session lifecycle over the Herdr socket; local
  source inspection found no OpenCode config path or file-write operation.
  Official Herdr docs say the integration writes its plugin/TUI files and V2
  `cli.json`, not `opencode.json`. No process named `plex` was found. There is
  no evidence Herdr directly erased `mcp.servers`; its background/session
  behavior can explain why OpenCode stayed running, not who wrote the config.
- The available system journal had no entries for the incident interval; its
  listed boot history did not reach the current date. `auditd` was inactive,
  `ausearch` and file-watch tools were unavailable, and no current process held
  the config open. No actor can therefore be attributed from available
  retrospective logs.
- The architect ran one read-only `opencode mcp list`; the global file mtime
  did not change during that command. No config, process, or application file
  was modified as part of this investigation.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

#### HARPIA-CORR2-MED-001 — Previously owned stale migration race can still continue the reinstall

- **Source:** `reviewer-2`; independently reproduced by the architect in a
  disposable home.
- **File and line:** `src/harpia/adapters/harness/opencode.py:103-135`;
  warning-and-continue behavior at `src/harpia/install/registration.py:78-82`.
- **Violated criterion:** The corrective objective is to stop a previously
  owned reinstall from continuing while Harpia still points to an old managed
  launcher.
- **Evidence:** On a stale registration with `previously_owned=True`, a
  concurrent edit between the parsed-layer check and the byte snapshot makes
  `_migrate_stale_layers` return `preserved`. `register_installation` reports a
  warning and continues; the stale command remains pointed at `/old/...`.
  The distinct final-write-boundary path correctly returns failure.
- **Cause:** Three pre-write exits in `_migrate_stale_layers` hardcode
  `preserved` and do not receive or check `previously_owned`.
- **Impact:** A narrow concurrent-change window during reinstall can strand
  OpenCode on a replaced managed launcher while installation proceeds.
- **Potential solution:** Thread `previously_owned` into the stale migration
  helper and return `failed` for its pre-write abort paths when the entry was
  previously owned; add a regression test that checks install aborts and leaves
  the config unchanged.
- **Disposition:** Confirmed deviation; pending operator decision. No code
  correction has been started.

### Low

#### HARPIA-CORR2-LOW-001 — Test suite depends on gitignored active task file

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_harness_adapters.py:830-852`;
  `.gitignore:21-23`.
- **Violated criterion:** Verification must be reproducible from a clean
  checkout.
- **Evidence:** `git check-ignore` confirms `.harpia/tasks/current.md` is
  ignored. The test reads that file directly, so it will fail with
  `FileNotFoundError` in a clean clone without local task state.
- **Cause:** The test uses mutable, untracked working-tree metadata rather than
  a fixture.
- **Impact:** A clean CI checkout cannot run the full suite reliably.
- **Potential solution:** Validate the active task signature with a temporary
  fixture, and separately validate only the tracked archived task, or move this
  check out of the committed test suite.
- **Disposition:** Confirmed portability deviation; pending operator decision.

### Informational

#### HARPIA-CORR2-INFO-001 — OpenCode removal still uses an unguarded write

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/harness/opencode.py:445-465`.
- **Violated criterion:** None in the registration-focused corrective task;
  concurrent removal was not an accepted finding in this cycle.
- **Evidence:** `remove()` rechecks parsed layers and then calls `write_json`
  without `expected_content`, leaving a similar lost-update window during
  uninstall/removal.
- **Cause:** The new guard was applied to registration and stale migration,
  not removal.
- **Impact:** A concurrent edit during removal could be overwritten.
- **Potential solution:** Explicitly defer this to a separate uninstall-safety
  task or authorize a narrowly scoped extension.
- **Disposition:** Out of current scope; not represented as fixed.

#### HARPIA-CORR2-INFO-002 — No exact public report found for this config-erasure sequence

- **Source:** Architect web research and local logs.
- **File and line:** Environment observation; `~/.config/opencode/opencode.json`
  and `~/.local/share/opencode/log/opencode.log`.
- **Violated criterion:** None; this is operational diagnosis, not an
  implementation acceptance criterion.
- **Evidence:** Public reports cover the separate 2.4.2 protocol probe race
  (#66577), cold-location `mcp list` results (#54192/#63053), and config-update
  reconciliation (#37421). The current machine shows a real global-file mtime
  change immediately before `config.updated`, but no audit record naming the
  writer.
- **Cause:** Available logs record the config reload, not the process that
  performed the file write.
- **Impact:** The disappearing entry is explained by current file state and
  reload behavior, but the writer remains unidentified.
- **Potential solution:** Enable narrowly scoped file-write auditing before the
  next controlled reproduction; do not infer the writer from timestamp
  correlation alone.
- **Disposition:** Environment/forensics limitation; no system audit service
  was installed or enabled.

### Reviewer-family limitation

`reviewer-2` reported the Mimo model family. The implementer's and `reviewer`
model families are unknown; full cross-family diversity cannot be confirmed.
