---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: install
objective: Correct the accepted installer MCP registration review findings.
scope_summary: Make OpenCode tests independent of its CLI, validate continuation registration
  outcomes, improve safe diagnostics, and avoid overstating verification in CLI output.
keywords:
- corrective
- installer
- mcp
- opencode
- protocol
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001.md
replacement_task: null
accepted_findings:
- harpia-install-mcp-observability-001-high-001
- harpia-install-mcp-observability-001-low-001
- harpia-install-mcp-observability-001-low-002
- harpia-install-mcp-observability-001-med-001
result_summary: Corrected the four accepted origin findings. Operator approved promotion
  with the target-path observation informational, selected-result omission deferred
  as Low, and pre-existing raw failure output accepted as Low.
verification_summary: Focused 57 passed; OpenCode-absent PATH tests 2 passed; full
  suite 323 passed; Ruff, mypy (77 files), and diff check passed. Context handoff
  reviewed by architect.
source_path: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001.md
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
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Manually create this corrective task header because the task-signing tool is unavailable."
    skipped_stages:
      - sign_task
    reason: "The operator explicitly authorized substituting a manual header."
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested a corrective cycle for the High, Medium,
  and Low findings on 2026-12-02, then explicitly authorized manually creating
  this task header when the signing tool was unavailable.
- Origin task:
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001.md`
- Replacement task: none
- Header override: This version-2 header was authored manually under the
  operator-authorized bypass; it was not produced by `sign_task`.

## Objective

Correct only the four operator-accepted findings from the origin task:
deterministic OpenCode postcondition tests, semantic continuation-protocol
validation, useful sanitized OpenCode failure diagnostics, and accurate CLI
registration wording.

## Context and approved decisions

- The origin task and complete review record are archived at
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MCP-OBSERVABILITY-001.md`.
- The operator accepted exactly:
  `HARPIA-INSTALL-MCP-OBSERVABILITY-001-HIGH-001`,
  `HARPIA-INSTALL-MCP-OBSERVABILITY-001-MED-001`,
  `HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-001`, and
  `HARPIA-INSTALL-MCP-OBSERVABILITY-001-LOW-002`.
- `HARPIA-INSTALL-MCP-OBSERVABILITY-001-INFO-001` is excluded. Do not normalize
  definitions on protocol emission solely to address that informational
  observation.
- Existing project boundaries and the original CLI-only registration reporting
  decision remain in force. Do not add persistent per-registration entries to
  `harpia.log`.
- The implementation baseline is the current uncommitted changeset reviewed
  against commit `2347f76`. The normal suite passes with OpenCode available, but
  the two new adapter tests fail when its executable is removed from `PATH`.
- Registration protocol messages are passed to terminal presentation. Validate
  the protocol before constructing results or printing them; do not expose raw
  subprocess output, credentials, or configuration contents.
- No live OpenCode check is required for this correction. Keep real CLI
  interoperability and existing JSONC, stale-match, and multi-layer rollback
  residuals outside scope.

## Scope and non-goals

### Included

- Make both new OpenCode postcondition tests deterministic by isolating the
  executable-availability check as well as injecting the command runner.
- Validate continuation registration outcomes against the supported harness
  registration contract: supported harness and user scope, reserved name
  `harpia`, expected managed command/definition and valid target, allowed and
  unique outcomes, and consistency with top-level continuation completion.
- Reject a `failed` registration in a continuation marked `completed`, and
  reject malformed or contradictory records rather than presenting them as
  valid results.
- Constrain or sanitize protocol-provided messages before CLI output so control
  characters cannot alter terminal presentation.
- Make OpenCode failure diagnostics distinguish safe failure categories
  (command failure, unreadable/unsafe configuration, postcondition absent or
  mismatched) without emitting raw stdout/stderr or configuration contents.
- Replace the generic “verified configuration” wording for `completed`
  outcomes with wording that does not claim readback verification for adapter
  paths that only completed a write. Do not claim runtime connection.
- Add deterministic tests for each accepted finding, including malformed
  protocol records, and retain existing registration and rollback behavior.

### Excluded

- Addressing `HARPIA-INSTALL-MCP-OBSERVABILITY-001-INFO-001` or other unaccepted
  observations.
- Changing available/unavailable harness selection behavior, supported
  harnesses, registration ownership/order, uninstall behavior, or rollback
  semantics beyond rejecting invalid continuation output.
- Adding per-registration persistent logging or changing the approved CLI-only
  reporting contract.
- Running a real OpenCode registration or invoking `opencode mcp list`.
- Fixing existing JSONC parsing, stale-entry matching, multi-layer rollback, or
  absolute-command interoperability residuals.
- Changing unrelated installer, onboarding, logging, or application behavior.

## Permitted files

- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/install/continuation.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/installer.py`
- `tests/test_harness_adapters.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_script.py`

Do not broaden this whitelist or modify unrelated files without recording an
operator decision.

## Acceptance criteria

- [ ] The two OpenCode postcondition tests pass with `opencode` absent from
      `PATH`, without invoking a live harness.
- [ ] Continuation registration results are accepted only when supported
      harness/scope/name values, managed command/definition, target, status,
      uniqueness, and top-level completion are coherent.
- [ ] A completed continuation cannot contain a failed registration; malformed
      or contradictory registration records fail closed before CLI presentation.
- [ ] Terminal-facing diagnostics cannot contain control characters from
      protocol messages and do not expose raw subprocess/configuration data.
- [ ] OpenCode command, configuration-read, and postcondition failures have
      distinct useful sanitized diagnostic categories.
- [ ] CLI wording does not describe every `completed` result as
      “verified configuration” when its adapter path did not perform readback;
      no result claims live connection without a runtime check.
- [ ] Tests cover the four accepted findings, protocol malformed/contradictory
      cases, and CLI wording; existing behavior outside this correction remains
      unchanged.
- [ ] No changes address the excluded informational finding or other
      out-of-scope residuals.

## Verification

```bash
uv run pytest tests/test_harness_adapters.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_script.py tests/test_install_real.py tests/test_mcp_runtime_corrections.py
PATH=/usr/bin:/bin "$(command -v uv)" run pytest tests/test_harness_adapters.py::test_opencode_success_requires_verified_effective_postcondition tests/test_harness_adapters.py::test_opencode_registration_accepts_exact_verified_effective_definition -q
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Record exact commands, exit codes, results, warnings, and limitations. The
PATH-isolated command must pass; it is specifically intended to verify the
tests do not depend on OpenCode being installed.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated. Prefer distinct model families as required by project policy and
  report limitations if unavailable.
- Optional gates selected by the operator and carried over from the origin:
  `security-reviewer` and `qa-engineer`.
- Optional gate declined: `mcp-specialist`.
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.
- Severity vocabulary: Informational, Low, Medium, High, Critical.

## Worktree plan

Serial corrective cycle; not parallelized. One `python-implementer` owns the
permitted file list. This correction addresses only the four accepted findings
from the origin task.

## Risks and open decisions

- Do not loosen validation in a way that permits a successful response for an
  unexpected harness or command.
- Safe diagnostics must remain useful without forwarding raw subprocess output
  or configuration contents.
- The excluded informational and environment-specific observations remain
  unresolved and must not be described as corrected.
- No other unresolved implementation decision is recorded.

## Completion evidence

The original-cycle implementation and review evidence are preserved in the
origin task. The corrective implementer reported changes within the whitelist;
the architect inspected the current repository and independently ran:

- `uv run pytest tests/test_harness_adapters.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_script.py tests/test_install_real.py tests/test_mcp_runtime_corrections.py` — exit 0, 57 passed.
- `PATH=/usr/bin:/bin "$(command -v uv)" run pytest tests/test_harness_adapters.py::test_opencode_success_requires_verified_effective_postcondition tests/test_harness_adapters.py::test_opencode_registration_accepts_exact_verified_effective_definition -q` — exit 0, 2 passed with `opencode` absent from PATH.
- `uv run pytest` — exit 0, 323 passed.
- `uv run ruff check .` — exit 0, all checks passed.
- `uv run mypy` — exit 0, 77 source files passed.
- `git diff --check` — exit 0.

The independent reviewer pair and both selected gates (`qa-engineer` and
`security-reviewer`) completed read-only reviews. `reviewer-2` independently
reran all six verification commands and reported matching results. The
implementer and reviewer model families are unknown; reviewer-2 reported MiMo,
so full model-family diversity cannot be claimed. No live OpenCode check was
run.

The final context handoff updated `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, and `.harpia/context/decisions.md`. The
architect reviewed the complete context diff, requested correction of a stale
historical sentence about the OpenCode postcondition, then reviewed the corrected
diff. `git diff --check` passed after the context changes. Context-reviewer
shell access was unavailable; the architect independently checked the repository
status, complete context diff, and whitespace. No tests were rerun for the
documentation-only context handoff; application code was unchanged after the
fresh verification above.

## Deviation report and operator disposition

The four accepted origin findings are considered corrected by the reviewer pair
and selected gates. The remaining reports identify additional protocol
completeness/target issues and a pre-existing terminal-diagnostic path. These
are not silently added to this correction-only scope.

### Medium

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001-MED-001 — Registration target is not bound to the supported harness path

- **Source:** `reviewer`, `qa-engineer`, and `security-reviewer`; `reviewer-2` classified the same observation as Informational.
- **File and line:** `src/harpia/install/staging.py:76-80, 117-120`.
- **Violated criterion:** Acceptance criterion requiring the target and registration record to be coherent with the supported harness configuration.
- **Evidence:** Validation checks that the target is absolute and that its basename matches an allowed filename. It does not validate the parent path against the harness configuration location. QA supplied `/tmp/unrelated/opencode.json` for an otherwise valid OpenCode record and `_read_continuation()` accepted it; Codex has the analogous same-basename issue.
- **Cause:** Target validation uses basename membership instead of binding the path to the configured per-user target.
- **Impact:** A malformed continuation can propagate and present a registration result for a path the supported adapter does not use. The parser does not write to this target, and no direct filesystem side effect was established.
- **Potential solution:** Validate the full target against the supported adapter path(s) for the harness and user scope, including the two allowed OpenCode layers; add same-basename/wrong-parent negative tests.
- **Disposition:** On 2026-12-03, the operator approved promotion and agreed this is excessive defense for a local installer-to-managed-continuation protocol. Reclassified by operator disposition as an Informational, non-security observation: `target` is metadata, is not used for writes or execution, and is not shown in CLI output. No correction required; retain only as optional contract hygiene.

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001-MED-002 — Completed protocol may omit the selected harness result

- **Source:** `security-reviewer` (Medium) and `qa-engineer` (Low); no separate finding from the reviewer pair.
- **File and line:** `src/harpia/install/staging.py:39-41, 62-67, 134-145`; selected harness is available to the caller at `src/harpia/install/staging.py:182-218`.
- **Violated criterion:** Origin task acceptance requires the selected harness outcome to remain visible; the corrective task requires coherent result reporting.
- **Evidence:** `_read_continuation()` accepts `registrations: []` for a completed final continuation and receives no selected-harness value. The normal registration coordinator includes the selected adapter's result, even if skipped. Staging continuation legitimately does not register, so any completeness check must distinguish staging from final continuation.
- **Cause:** The parser validates individual outcomes but does not validate that the final response contains the selected harness result.
- **Impact:** A malformed completed response can omit the selected registration result and still be accepted, defeating the required selected-harness reporting.
- **Potential solution:** Pass selected harness information into final-continuation validation and require exactly one matching result only for non-staging completion; continue allowing unselected skipped adapters to be omitted.
- **Disposition:** On 2026-12-03, the operator approved promotion with this recorded as a deferred Low-severity completeness observation, not a security finding. The normal in-process producer emits the selected result; no extra validation cycle is authorized.

### Low

#### HARPIA-INSTALL-MCP-OBSERVABILITY-001-CORR-001-LOW-001 — Nonzero continuation errors still forward raw subprocess output

- **Source:** `reviewer-2` (`R2-001`).
- **File and line:** `src/harpia/install/staging.py:42-44, 240-242`; user-facing output at `src/harpia/install/installer.py:961-962`.
- **Violated criterion:** The corrective task says terminal-facing diagnostics must not expose raw subprocess/configuration data.
- **Evidence:** A nonzero managed-continuation result is converted to an error using stripped stderr or stdout verbatim; pip failure likewise embeds raw output. The installer prints the exception text to stderr. These paths are pre-existing and outside the four original accepted findings; they were not changed by the corrective delta.
- **Cause:** Host-side failure handling forwards child-process diagnostics instead of using a safe category or sanitizing them.
- **Impact:** If a failing child process emits control characters or sensitive text, it may reach the terminal. No such output was demonstrated in the test evidence.
- **Potential solution:** Sanitize the host-side detail before terminal presentation or report a fixed failure category while retaining suitable internal diagnostics, with tests for control characters and sensitive markers.
- **Disposition:** On 2026-12-03, the operator approved promotion with this recorded as an accepted Low-severity, pre-existing diagnostic residual outside the original MCP-registration findings. No extra correction is authorized.

### Informational and other review observations

- `reviewer-2` noted the target-path issue as an Informational observation; it is consolidated under `MED-001` with the severity disposition above.
- Reviewer-2 found no other violation of the four accepted correction criteria: deterministic tests pass without OpenCode, protocol checks reject malformed/failed/duplicate records and sanitize messages, OpenCode diagnostics are categorized, and CLI wording no longer overclaims verification.
- Remaining test-coverage observations include no dedicated repository tests for every post-command unsafe/unreadable OpenCode case and the non-list registration branch; reviewer-2's probes found fail-closed behavior. These are not separate confirmed deviations.
- No live OpenCode registration or `opencode mcp list` check was run. Real CLI interoperability and existing JSONC, stale-match, and multi-layer rollback limitations remain unresolved by design.
- The operator-authorized manual task-header bypass remains recorded in this task's lifecycle events; it was not produced by `sign_task`.

## Operator approval and residual-risk disposition

On 2026-12-03, the operator approved promotion (“perfeito, pode promover”) after
clarifying that the installer-to-managed-continuation JSON is a local
application protocol, not an untrusted external MCP input boundary. The operator
approved the completed corrective work with the following dispositions:

- The target-path observation is informational only: the parsed path is metadata
  and is not used for writes, execution, or CLI display. It is not treated as a
  security deviation.
- Omission of the selected harness result is a deferred Low-severity internal
  protocol-completeness observation; it is not treated as an adversarial
  external-input risk.
- Raw subprocess output on nonzero continuation/pip failure remains an accepted,
  pre-existing Low-severity diagnostic residual outside the original accepted
  MCP-registration findings.

The four accepted origin findings are considered corrected, and the approval is
with these residuals recorded, not a request for another corrective cycle. The
required context-reviewer handoff is complete and its diff was reviewed by the
architect. This task is promoted on 2026-12-03; no further corrective cycle was
started.
