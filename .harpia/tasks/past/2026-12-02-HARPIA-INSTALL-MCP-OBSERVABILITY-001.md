---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-OBSERVABILITY-001
kind: standard
status: deprecated
date: '2026-12-02'
module: install
objective: Verify and report installer MCP registration outcomes accurately.
scope_summary: Verify OpenCode registration postconditions and propagate typed per-harness
  outcomes to the installer CLI without warning for unavailable unselected harnesses.
keywords:
- installer
- mcp
- observability
- opencode
- registration
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001.md
accepted_findings:
- HARPIA-INSTALL-MCP-OBSERVABILITY-001-HIGH-001
- HARPIA-INSTALL-MCP-OBSERVABILITY-001-MED-001
- HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-001
- HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-002
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/017-installer-mcp-registration-observability.md
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-INSTALL-MCP-OBSERVABILITY-001
    origin_task: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001.md
    accepted_findings:
      - HARPIA-INSTALL-MCP-OBSERVABILITY-001-HIGH-001
      - HARPIA-INSTALL-MCP-OBSERVABILITY-001-MED-001
      - HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-001
      - HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-002
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-02: “pode lancar o ciclo de dev e como gates vamos de security-reviwer e qa”.
- Origin task: none
- Replacement task:
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001.md`

## Objective

Make installation MCP-registration outcomes trustworthy and visible: verify
OpenCode's persisted registration after its CLI command succeeds, carry typed
per-harness outcomes from the managed continuation to the installer CLI, and
avoid warnings for unavailable harnesses that were not selected.

## Context and approved decisions

- The source plan is `.harpia/tasks/future/017-installer-mcp-registration-observability.md`.
- Task 016 is already promoted as
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-INTEGRATION-001.md`; its dependency
  is satisfied. The current module ownership is in
  `src/harpia/install/registration.py`, `continuation.py`, and `staging.py`.
- At baseline commit `2347f76` (`feat(logging): add shared application diagnostics`),
  logging records installer and continuation lifecycle events, but registration
  outcomes are not logged or carried to `InstallResult.registrations`. The
  operator approved keeping this task's result reporting in the installer CLI;
  persistent per-registration entries in `harpia.log` are out of scope.
- `OpenCodeAdapter._run_registration_command()` currently treats exit code zero
  as completion without rereading the resulting configuration.
- `register_installation()` attempts all supported adapters, currently reduces
  results to warnings, and does not distinguish an unavailable selected harness
  from an unavailable unselected one. `ContinuationState.harness` already
  contains the selected harness.
- The managed continuation currently emits warnings in its JSON completion
  protocol; `StagingLifecycle` parses only warnings, and `Installer.install()`
  returns an empty `registrations` tuple. The installer CLI already has a
  presentation path for registration results.
- Configuration readback proves persisted registration, not a live MCP
  connection. The original observation of missing then later connected
  registration has no established root cause.
- Existing accepted OpenCode limitations remain unresolved unless directly
  verified and corrected within this task: multi-layer rollback, JSONC parsing,
  broad stale-entry matching, and production absolute-command interoperability.

## Scope and non-goals

### Included

- After a successful fresh OpenCode registration command, reread the supported
  `opencode.json` and `opencode.jsonc` layers and verify the effective reserved
  `harpia` entry against the expected managed `harpia-mcp` command.
- Treat absent, conflicting, or unverifiable postconditions as failed
  registration; retain existing failure and rollback behavior and provide a
  useful sanitized diagnostic.
- Carry typed registration outcomes through the managed continuation protocol
  and staging boundary to `InstallResult.registrations` or an equivalent typed
  result; validate protocol data rather than trusting arbitrary JSON.
- Present each harness outcome once in the installer CLI. Do not label persisted
  configuration as live-connected without an actual runtime status check.
- Silently skip an unavailable executable only for an unselected harness.
  Keep an unavailable selected harness visible as skipped; preserve attempts
  and failures for available non-selected harnesses.
- Avoid duplicate user-facing output for the same skipped condition.
- Add deterministic adapter, protocol, lifecycle, and CLI tests using injected
  runners/adapters and temporary configuration. Automated tests must not use
  live harnesses or alter real user configuration.

### Excluded

- Persisting per-registration outcomes to `harpia.log`; the approved output
  contract for this task is the installer CLI.
- Changing supported harnesses, selected-harness preference, installation
  authorization, continuation secrets, uninstall ownership/order, or behavior
  for available non-selected harnesses apart from result reporting.
- Claiming live MCP connectivity from configuration readback or prescribing a
  mandatory restart.
- Fixing unrelated accepted OpenCode JSONC, stale-entry matching, multi-layer
  rollback, or real-harness compatibility residuals.
- Changing Ollaya onboarding, model selection, path policy, or staging lifecycle
  behavior beyond transporting and validating registration results.

## Permitted files

- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/install/continuation.py`
- `src/harpia/install/registration.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/installer.py`
- `tests/test_harness_adapters.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`
- `tests/test_install_script.py`

Do not broaden this whitelist without recording an operator decision.

## Acceptance criteria

- [ ] OpenCode CLI exit code zero is not success unless rereading and verifying
      the effective reserved entry and expected managed command succeeds.
- [ ] Missing, conflicting, or unreadable OpenCode postconditions fail
      registration with sanitized diagnostics and follow existing rollback
      behavior.
- [ ] Registration results cross the continuation/staging protocol as validated
      typed outcomes and reach `InstallResult.registrations` or equivalent.
- [ ] CLI presentation distinguishes persisted/verified configuration from
      runtime `connected` state and prints each outcome once.
- [ ] With OpenCode selected, unavailable unselected Codex/Claude Code CLIs do
      not produce warning/conflict output; the selected result remains visible.
- [ ] An unavailable selected harness is reported as skipped, not successful.
- [ ] Available non-selected registrations remain attempted; real failures are
      not suppressed and follow existing failure/rollback semantics.
- [ ] Diagnostics contain no credentials or dumped configuration contents.
- [ ] Tests cover command success with missing postcondition, exact verified
      postcondition, selected and unselected unavailable harnesses, protocol
      validation/propagation, and non-duplicated CLI output.
- [ ] No mandatory restart is prescribed. Existing accepted OpenCode residuals
      are not described as fixed unless directly verified in scope.

## Verification

```bash
uv run pytest tests/test_harness_adapters.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_install_script.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

If OpenCode is available for a manual post-install check, record the exact
`opencode mcp list` result. This is optional environment-specific evidence and
must not be claimed if not run.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated. Prefer distinct model families as required by project policy and
  report limitations if unavailable.
- Optional gates selected by the operator: `security-reviewer` and
  `qa-engineer`.
- Optional gate declined: `mcp-specialist`.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Severity vocabulary: Informational, Low, Medium, High, Critical.

## Worktree plan

Serial task; not parallelized. One `python-implementer` owns the permitted file
list. Task 016 is complete; no preceding implementation task is required.

## Risks and open decisions

- OpenCode's `mcp list` reports runtime status; configuration readback verifies
  persisted registration only. Keep those claims distinct.
- Preserve existing selected-registration failure and rollback behavior.
- Existing multi-layer rollback and real-harness compatibility residuals remain
  outside scope unless this task specifically proves otherwise.
- Persistent registration entries in `harpia.log` were considered after commit
  `2347f76` and explicitly excluded by the operator; CLI reporting is the
  approved output.
- No other unresolved implementation decision is recorded.

## Completion evidence

Implementation was reported by `python-implementer`; the architect inspected the
current diff and independently ran:

- `uv run pytest tests/test_harness_adapters.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_install_script.py` — exit 0, 47 passed.
- `uv run pytest` — exit 0, 313 passed.
- `uv run ruff check .` — exit 0, all checks passed.
- `uv run mypy` — exit 0, 77 source files passed.
- `git diff --check` — exit 0.

The architect also reproduced the determinism issue with
`PATH=/usr/bin:/bin /home/kerestes/.local/bin/uv run pytest tests/test_harness_adapters.py::test_opencode_success_requires_verified_effective_postcondition tests/test_harness_adapters.py::test_opencode_registration_accepts_exact_verified_effective_definition -q`
— exit 1, both tests failed because the OpenCode executable was not discoverable.
No live OpenCode registration or `opencode mcp list` check was run.

Independent reports received from `reviewer`, `reviewer-2`, `qa-engineer`, and
`security-reviewer`. `reviewer-2` independently reran the five verification
commands; QA and reviewer-1 relied on supplied fresh evidence; security-reviewer
independently checked `git diff --check` but did not rerun the test suite. The
reviewer-family identity is only known for reviewer-2 (MiMo); implementer and
reviewer-1 families are unknown, so full model-family diversity cannot be
claimed. No context-reviewer handoff or promotion has occurred.

## Deviation report and operator disposition

Findings are ordered by severity. Review findings from multiple agents on the
same protocol-validation gap are consolidated as one finding.

### High

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-HIGH-001 — New OpenCode adapter tests depend on an installed CLI

- **Source:** `reviewer-2`; independently reproduced by the architect.
- **File and line:** `tests/test_harness_adapters.py:200-239`; availability gate at `src/harpia/adapters/harness/opencode.py:181-198`.
- **Violated criterion:** Automated tests must be deterministic and must not require live harnesses; the two tests must cover missing and exact-success postconditions.
- **Evidence:** The two new tests inject a command runner but do not patch `shutil.which`, so `OpenCodeAdapter.register()` returns `skipped` before invoking that runner if `opencode` is absent. Architect reproduction with PATH excluding `~/.opencode/bin` exited 1 with both tests failing (`skipped` instead of `failed`/`completed`). The normal suite passed in this environment because `/home/kerestes/.opencode/bin/opencode` is installed.
- **Cause:** The adapter's executable-availability check is not isolated in these tests.
- **Impact:** Required verification is environment-dependent and fails on machines without OpenCode, undermining the acceptance evidence for the central postcondition behavior.
- **Potential solution:** Patch `shutil.which` to a deterministic available path in both tests, following the existing adapter-test pattern; rerun focused and full verification.
- **Disposition:** Confirmed deviation; pending operator decision. No correction started.

### Medium

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-MED-001 — Continuation protocol accepts semantically inconsistent registration results

- **Source:** `security-reviewer`; corroborated by `reviewer` and `qa-engineer`.
- **File and line:** `src/harpia/install/staging.py:61-110`; user-facing presentation at `src/harpia/install/installer.py:979-993`.
- **Violated criterion:** Continuation data must be validated as typed outcomes rather than trusted arbitrary JSON; statuses and diagnostics must be accurate and sanitized.
- **Evidence:** The parser checks primitive types and an allowed status set but accepts arbitrary string values for `harness`, `scope`, and `name`, any JSON-compatible definition/target, and a `failed` registration inside a continuation whose top-level status is `completed`. The CLI prints the protocol-provided message directly, including control characters.
- **Cause:** Validation is structural but does not bind the record to supported harnesses, the selected harness, reserved server name, expected managed definition/target, unique outcomes, or coherent top-level/per-registration statuses; message text is not sanitized for terminal presentation.
- **Impact:** A malformed continuation response can present an unsupported or unrelated registration as Harpia's, report installation completion together with a failed registration, or inject terminal control characters.
- **Potential solution:** Validate supported harness/scope and reserved name, bind definition and target to the expected Harpia managed MCP command, reject duplicate/inconsistent outcomes (including `failed` under completed status), and sanitize or constrain displayed diagnostics. Add malformed-protocol tests.
- **Disposition:** Confirmed deviation; pending operator decision. No correction started.

### Low

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-001 — OpenCode failure diagnostics are overly generic

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/harness/opencode.py:116-122, 149-163, 178-185`.
- **Violated criterion:** Failed OpenCode postconditions must produce a useful sanitized diagnostic.
- **Evidence:** Non-zero CLI exit, unreadable configuration, and postcondition mismatch collapse to generic messages; raw command diagnostics are suppressed. The messages avoid configuration dumps/secrets but do not consistently distinguish the actionable failure category.
- **Cause:** Sanitization uses broad constant messages without enough safe reason categorization.
- **Impact:** Users may have difficulty diagnosing a registration failure without exposing sensitive command/configuration output.
- **Potential solution:** Preserve safe categories such as command non-zero, unreadable configuration, missing entry, or mismatched command while continuing to omit raw output and configuration contents.
- **Disposition:** Confirmed limited deviation; pending operator decision.

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-002 — “Verified configuration” overstates some completed adapter results

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/installer.py:986-992`.
- **Violated criterion:** User-facing status must accurately distinguish what was verified from runtime connection state.
- **Evidence:** Every `completed` status is rendered as “verified configuration”, including file-backed Codex/Claude writes and OpenCode stale-entry migration paths that do not perform the new OpenCode CLI postcondition readback.
- **Cause:** CLI wording maps the shared `completed` status to a stronger verification claim than every adapter path establishes.
- **Impact:** The output may overstate readback verification for successful write paths, although it does not claim runtime `connected`.
- **Potential solution:** Use wording that accurately describes each adapter's evidence (for example, successful/persisted registration) and reserve “verified” for paths with explicit postcondition verification.
- **Disposition:** Confirmed limited wording deviation; pending operator decision.

### Informational

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-INFO-001 — Registration definition is not normalized before JSON serialization

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/continuation.py:95-106`.
- **Violated criterion:** None confirmed; this is protocol hardening feedback.
- **Evidence:** `_registration_mapping()` passes `result.definition` directly to `json.dumps`; `staging.py` normalizes/validates the definition on receipt. Current adapters produce JSON-compatible definitions.
- **Cause:** Normalization is performed only on protocol input, not before emitting the protocol.
- **Impact:** A future internal adapter returning a non-JSON-compatible definition would fail continuation serialization rather than yielding a controlled typed-protocol error.
- **Potential solution:** Normalize with `json_compatible_definition()` before serialization if accepted within a future bounded scope.
- **Disposition:** Informational, not a confirmed acceptance deviation; pending operator disposition.

### Other review observations and dispositions

- **Optional environment check not run:** No live `opencode mcp list` was run. It is optional per the task; its absence is an environment-specific limitation, not a confirmed deviation. Real OpenCode persistence shape remains unverified.
- **Out of scope / pre-existing:** Launcher and PATH warnings are copied into both `InstallResult.conflicts` and `warnings`, but the duplicate output is not the skipped-harness condition this task addresses. No change was made; this is not a confirmed task deviation.
- **Coverage observations:** No new dedicated test was identified for every conflicting/unreadable OpenCode postcondition or unavailable selected-harness combination. Existing criteria and implementation behavior were reviewed; absent additional evidence of failure these remain coverage observations, not separate confirmed deviations.
- **Protocol findings are duplicates consolidated above:** Reviewer-1's Low semantic-validation finding and QA's Low failed/unknown outcome finding are represented by `MED-001`, using the higher security-review severity and combining their non-duplicative evidence.

## Operator corrective-cycle disposition

On 2026-12-02, the operator requested a corrective cycle for
`HARPIA-INSTALL-MCP-OBSERVABILITY-001-HIGH-001`,
`HARPIA-INSTALL-MCP-OBSERVABILITY-001-MED-001`,
`HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-001`, and
`HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-002`. These findings are correction
scope, not accepted residual risks. The informational
`HARPIA-INSTALL-MCP-OBSERVABILITY-001-INFO-001` is excluded from this cycle.
The replacement task is
`.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001.md`.
