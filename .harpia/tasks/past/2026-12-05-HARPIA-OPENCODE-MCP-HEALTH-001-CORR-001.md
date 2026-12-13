---
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-05'
module: install.harness-health
objective: Correct OpenCode MCP health schema handling, layer validation, diagnostics,
  and compatibility retry behavior.
scope_summary: Fix accepted health findings and expose sanitized installation diagnostics
  without broadening the MVP.
keywords:
- api
- error
- health
- mcp
- opencode
- protocol
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001.md
replacement_task: .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md
accepted_findings:
- harpia-opencode-mcp-health-001-high-001
- harpia-opencode-mcp-health-001-high-002
- harpia-opencode-mcp-health-001-low-001
- harpia-opencode-mcp-health-001-medium-002
- harpia-opencode-mcp-health-001-medium-003
result_summary: null
verification_summary: null
source_path: null
---
# Task: Correct OpenCode MCP health verification

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001
kind: corrective
status: active
date: 2026-12-05
module: install.harness-health
objective: Correct OpenCode MCP health schema handling, layer validation, diagnostics, and compatibility retry behavior.
scope_summary: Fix accepted health findings and expose sanitized installation diagnostics without broadening the MVP.
keywords:
  - opencode
  - mcp
  - health
  - api
  - error
  - protocol
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001.md
replacement_task: null
accepted_findings:
  - HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-001
  - HARPIA-OPENCODE-MCP-HEALTH-001-HIGH-002
  - HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-002
  - HARPIA-OPENCODE-MCP-HEALTH-001-MEDIUM-003
  - HARPIA-OPENCODE-MCP-HEALTH-001-LOW-001
result_summary: null
verification_summary: null
source_path: null
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorization
    date: 2026-12-05
    summary: Operator authorized the corrective cycle after the independent review pair.
  - type: operator_process_override
    date: 2026-12-05
    summary: After implementer completion, stop for the operator's real installation test before review launch.
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: `pode lancar o ciclo de correção`
- Origin task: `.harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001.md`
- Replacement task: none

## Objective

Correct the accepted OpenCode MCP health findings so a real installation
reports the actual structured MCP failure, preserves valid dual-layer
registrations, honors the documented V2 response schema, and keeps the bounded
five-attempt readiness behavior without weakening fail-closed validation.

The installer must expose a bounded, sanitized OpenCode error in its terminal
failure output so the operator can diagnose the next real installation attempt.

## Context and accepted findings

- The origin task and its complete independent reports are archived at
  `.harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001.md`.
- The current user-visible failure was:
  `OpenCode MCP API health check failed: malformed Harpia status`.
- A real OpenCode response for a failed local MCP process contains:
  `status: "failed"` and a string `error`; this is valid data, not malformed
  data.
- A connected response may include optional `title`.
- Identical Harpia entries in both supported OpenCode configuration layers are
  valid under the existing adapter contract.
- Existing five-attempt readiness behavior remains approved: five total
  attempts, two seconds between readiness attempts, no delay after the final
  attempt.
- Protocol fallback remains limited to explicit recognized protocol-negotiation
  errors. Pending, empty, failed health status, or a startup timeout must not
  itself force protocol `2026-07-28`.
- Installation diagnostics must use existing bounded sanitization. Raw
  credentials, tokens, prompts, and uncontrolled subprocess output must not be
  emitted.

## Correction blocks

### Block P0 — Correct the parser and expose the real error

- Accept optional string `title` on a server record.
- Accept `error` only as a required string for `failed` and `needs_auth`.
- Return a bounded sanitized diagnostic containing the actual error for those
  terminal states.
- Keep unknown fields, unknown statuses, malformed status objects, and
  malformed envelopes fail-closed.
- Validate the configured protocol type before set membership so malformed
  protocol values cannot raise an uncontrolled `TypeError`.

### Block P1 — Preserve valid registration and retry semantics

- Accept identical valid Harpia entries across `opencode.json` and
  `opencode.jsonc`; reject conflicting entries.
- Keep exactly-one Harpia-record validation for the API `data` array.
- Resolve operation-name compatibility outside the five-attempt readiness budget,
  preserving two-second delays between readiness attempts.
- Do not trigger protocol fallback from readiness failures.

### Block P1 — Complete deterministic evidence and installation diagnostics

- Add schema-accurate tests for connected records with `title`, failed and
  needs-auth records with `error`, disabled status, malformed protocol values,
  identical and conflicting configuration layers, malformed JSON, duplicate
  API records, five-attempt exhaustion, and no protocol fallback on pending
  exhaustion.
- Ensure the installer terminal failure path exposes the sanitized structured
  OpenCode error.
- Preserve the existing full lifecycle and rollback tests.

## Scope and non-goals

### Included

- Correct the accepted parser, layer, operation-budget, and test findings.
- Improve bounded/sanitized terminal diagnostics for the selected OpenCode
  health failure.
- Add or update deterministic tests for the correction blocks.

### Excluded

- Explicit production location threading through `src/harpia/install/staging.py`;
  this is deferred for the local-installation MVP and remains an accepted
  residual from the origin task.
- Stale base-class health aliases; no current caller uses them and the
  observation is deferred.
- OpenCode 1.x support, changes to OpenCode itself, or a new retry framework.
- Changes to Claude Code, Codex, Ollaya onboarding, global configuration,
  registration ownership, or the fresh protocol default.
- Any automatic review, gate launch, context handoff, promotion, commit, or
  push during this correction implementation turn.

## Permitted files

- `src/harpia/adapters/harness/opencode.py`
- `tests/test_harness_adapters.py`
- `tests/test_install_mcp_resilience.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_real.py`

No other application, context, agent, skill, catalog, task, or harness-output
files may be modified by the implementer.

## Acceptance criteria

- [ ] A schema-valid `failed` or `needs_auth` API response is classified as its
      terminal state, not as malformed status.
- [ ] Terminal API errors are bounded and sanitized, and the installer displays
      their diagnostic origin in the terminal.
- [ ] A schema-valid connected response with optional `title` succeeds.
- [ ] A non-string protocol configuration fails through the controlled health
      error path without an uncaught `TypeError`.
- [ ] Identical Harpia registrations across both OpenCode layers pass health;
      conflicting layers fail closed.
- [ ] Operation-name compatibility probing does not consume readiness attempts
      or skip the required two-second readiness delay.
- [ ] Five total readiness attempts remain enforced with no delay after the
      final attempt.
- [ ] Pending/empty readiness exhaustion still does not trigger protocol
      fallback.
- [ ] Tests cover every correction block and all declared acceptance paths.
- [ ] All declared verification commands pass.

## Verification

- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_install_mcp_resilience.py`
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- After implementation, stop and report exact evidence. Do not launch reviewers
  until the operator performs the real installation test and authorizes review.

## Optional gate selection

- No optional gate selected.
- `qa-engineer` and `mcp-specialist` remain available for a later review launch
  only if the operator selects them.
- The Harpia gate-selection tool was unavailable during the origin task and no
  automatic selection is claimed.

## Agents, reviewers, and context

- Implementer: `python-implementer`, the same implementation instance used by
  the origin task.
- Independent reviewers: `reviewer` and `reviewer-2`, deferred until after the
  operator's live installation test and explicit authorization.
- Optional gates: none selected.
- Context reviewer: required only after later implementation, review,
  disposition, and before promotion.
- Process override: the operator explicitly requires the architect to stop after
  implementer completion for manual installation testing; this skips review,
  optional gates, context handoff, and promotion only until a later explicit
  authorization.

## Worktree plan

Not parallelized. The same implementer instance owns the correction whitelist.

## Risks and open decisions

- The OpenCode API remains an upstream experimental contract. Unknown schema
  extensions must fail closed and be reported as bounded diagnostics.
- A real installation may reveal a separate managed-launcher or wheel/runtime
  error after the parser begins exposing the actual OpenCode error. That error
  must be captured in the terminal and preserved as evidence.
- The deferred location-threading and alias observations remain accepted MVP
  residuals and are not claims of correction.
- The task-signing MCP tool was unavailable; signature metadata is manually
  recorded from the repository template and is not signing evidence.

## Completion evidence

To be filled with exact correction commands, results, diagnostics, limitations,
and the required post-implementer operator test handoff.

## Deviation report and operator disposition

No correction implementation evidence exists yet.

## Operator live-test failure and authorized continuation

On 2026-12-05, the operator performed the required real installation test
after the correction implementer stopped. The installation still failed during
selected-harness verification:

```text
Harpia installation failed: OpenCode MCP health verification failed:
OpenCode MCP API health check failed: malformed Harpia status
```

The current correction still validates the status object as exactly
`{"status"}` and expects `error` at the server-record level. The real OpenCode
API places the diagnostic under the status object:

```json
{
  "name": "harpia",
  "status": {
    "status": "failed",
    "error": "Connection closed: MCP server process exited with code 1: ..."
  }
}
```

The OpenCode service log for the live attempt also recorded repeated:

```text
ModuleNotFoundError: No module named 'harpia'
```

The managed root and registration were rolled back after the health failure.
This live evidence is retained as the next correction's primary diagnostic
input.

The operator's prior instruction authorizes appending a correction for a failed
real installation and recalling the same implementer. The new correction scope
is:

### Live-test correction P0

- Parse `status.error` for `failed` and `needs_auth`, sanitize and expose it in
  the terminal failure message.
- Add a regression fixture with the exact nested OpenCode failure shape.
- Preserve the underlying `ModuleNotFoundError` diagnostic instead of labeling
  it only as malformed status.
- Add an installation-path diagnostic or bounded exact managed-launcher smoke
  evidence sufficient to distinguish a broken managed launcher/package from an
  OpenCode stale or cached registration. Do not hide the original child error.
- Preserve the existing no-secret logging and rollback boundaries.

The implementer must run the declared correction verification commands and then
stop again. Reviewers, gates, context handoff, and promotion remain deferred
until the operator reruns the real installation test successfully or authorizes
another review decision.

## Final diagnostic continuation authorized by operator

On 2026-12-06, the operator authorized one final correction continuation before
changing strategy. The manual canonical venv/wheel/launcher sequence and real
OpenCode registration succeeded, while the automated installer still produced
`ModuleNotFoundError: No module named 'harpia'`. The exact automated lifecycle
boundary therefore remains unproven.

Before any `opencode mcp add` or other harness registration, the correction must
now execute and report:

1. an import using the promoted managed interpreter;
2. the resolved `harpia.__file__` from that interpreter;
3. the exact managed `bin/harpia-mcp` launcher process;
4. the interpreter path, launcher path, package path, return code, and bounded
   sanitized stderr in the terminal and Harpia log;
5. only after all checks succeed, the OpenCode registration.

The diagnostic must preserve the original child error, fail before registration
when the managed launcher is invalid, and leave the existing rollback and
secret-sanitization boundaries intact. It must not silently classify a launcher
failure as an OpenCode API or protocol failure.

The correction whitelist is expanded only for this diagnostic boundary to
include:

- `src/harpia/install/finalization.py`
- `src/harpia/install/continuation.py`
- `src/harpia/install/staging.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`

The previously permitted OpenCode adapter and resilience-test files remain
within scope. No reviewer, gate, context handoff, promotion, commit, or push is
authorized during this continuation. The implementer must stop after the
declared verification commands and await the operator's next real installation
test.

## OpenCode compatibility-gate strategy authorized by operator

On 2026-12-06, the operator approved a functional rollback of installer-time
MCP connection verification and authorized a new implementation instance. The
approved strategy is to require an OpenCode release that supports the V2 MCP
configuration and the dated `2026-07-28` protocol, then complete installation
without starting the Harpia MCP process or calling OpenCode MCP health APIs.

Internet research recorded for this task:

- The official OpenCode release page identifies `v2.4.5` as the latest release
  on 2026-12-06, published on 2026-12-04.
- The official `v2.1.0` schema contains the `legacy`, `auto`, and
  `2026-07-28` MCP protocol values and negotiation support.
- The official `v2.0.0` client/schema does not contain the dated protocol
  contract.
- The official MCP documentation describes `2026-07-28` as the explicit
  modern protocol and `legacy` as the older initialize-handshake mode.

The minimum accepted OpenCode version is therefore `2.1.0`. `2.4.5` is the
current recommended release, not the minimum. The installer must use the local
`opencode --version` command and must not query the Internet during
installation.

### Approved objective

Replace selected OpenCode installation-time connection/health verification with
an early local version gate and explicit modern protocol registration:

1. resolve the selected harness;
2. for OpenCode, execute `opencode --version` through the injected subprocess
   boundary;
3. accept only version `>= 2.1.0`;
4. stop with a controlled diagnostic before managed-root creation or any
   registration/configuration write when the executable is missing, exits
   unsuccessfully, or reports an incompatible/malformed version;
5. persist the Harpia OpenCode registration with
   `protocol: 2026-07-28`;
6. do not execute `opencode api mcp.list` or launch `bin/harpia-mcp` as an
   installation health test.

The existing managed wheel import smoke test remains because it validates
package installation rather than an OpenCode connection. Existing rollback,
path-safety, ownership, and diagnostic-sanitization boundaries remain required.

### Functional rollback scope

The implementer must remove the installer-flow dependency on:

- `verify_managed_runtime` launcher execution;
- selected-harness OpenCode health verification;
- OpenCode MCP API readiness/connection success as an installation
  completion condition.

The implementer must not use a Git reset or rewrite prior task history.
Unrelated parser, registration-safety, and rollback corrections remain unless
the new protocol contract requires a bounded adjustment.

### Included behavior

- Typed OpenCode minimum-version constant and controlled compatibility error.
- Version command execution through the existing command-runner abstraction.
- Robust parsing of normal `opencode --version` output, including the installed
  executable's version label format.
- Explicit dated protocol persistence for new, migrated, or already matching
  Harpia OpenCode entries.
- Tests proving early rejection, accepted minimum/baseline versions, protocol
  persistence, no health/API invocation, and preserved rollback.
- OpenCode-only behavior changes. Codex and Claude Code installation behavior is
  unchanged.

### Explicit non-goals

- Do not query GitHub, OpenCode, or another network service for version data.
- Do not require the latest release when `2.1.0` is compatible.
- Do not modify OpenCode itself or install/upgrade OpenCode.
- Do not add a connection test, launcher smoke test, service restart, or cache
  invalidation step.
- Do not change Ollaya onboarding, Python prerequisites, global Harpia schema,
  Codex, Claude Code, or unrelated registration ownership behavior.
- Do not claim that successful installation proves that a later MCP process
  connection will succeed.

### Correction whitelist

- `src/harpia/install/contracts.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/continuation.py`
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/install/registration.py` only when required by the dated
  protocol persistence contract
- `tests/test_harness_adapters.py`
- `tests/test_install_mcp_resilience.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`

The implementer must not modify other application, context, agent, skill,
catalog, template, or harness-output files.

### Acceptance criteria

- [ ] OpenCode `2.1.0` is accepted.
- [ ] OpenCode `2.0.x`, missing executable, nonzero version command, malformed
      output, and unsupported version forms fail closed with a diagnostic that
      states `OpenCode >= 2.1.0` is required and includes only bounded safe
      detected output.
- [ ] The version gate runs before managed-root creation and before any Harpia
      or OpenCode registration/configuration write.
- [ ] A successful OpenCode registration contains
      `"protocol": "2026-07-28"` for the Harpia entry.
- [ ] New, stale-migrated, and already matching Harpia entries cannot silently
      remain in legacy protocol mode under this installation path.
- [ ] The installation path does not call `opencode api mcp.list`.
- [ ] The installation path does not launch `bin/harpia-mcp` as a health/smoke
      check after promotion.
- [ ] Package wheel construction and managed import validation remain active.
- [ ] Existing rollback restores the prior managed root, external launchers,
      and harness configuration when registration or protocol persistence fails.
- [ ] Codex and Claude Code behavior remains unchanged.
- [ ] All declared verification commands pass.

### Verification

The implementer must run and report exact exit codes, warnings, and
limitations for:

- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_install_mcp_resilience.py`
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

Tests must use synthetic command output and fixture-owned temporary HOME/XDG
roots. No real user configuration or managed installation may be a test
fixture.

### Risks and evidence boundary

The version gate proves only that the installed OpenCode executable advertises
the minimum V2/date-protocol contract. Removing connection verification means
the installer can report completion while a later OpenCode connection still
fails because of a Harpia runtime or launcher defect. The final implementation
and report must state this limitation and must not describe it as a proven MCP
runtime connection.

### Agents and process

- Implementer: a new `python-implementer` instance, not the previous
  implementer session.
- Independent reviewers: `reviewer` and `reviewer-2` remain deferred.
- Optional gates: none selected. `mcp-specialist` and `qa-engineer` remain
  available for later explicit operator selection.
- Context reviewer: required only after implementation, review, disposition,
  and before promotion.
- The implementer must stop after the verification commands and report exact
  evidence. No reviewer, optional gate, context handoff, promotion, commit, or
  push is authorized in this implementation turn. The operator must perform
  the next real installation test before any later review launch.

### Implementation evidence — blocked verification

The new implementer completed an implementation pass, but the architect's fresh
verification found the hard test gate blocked. No live installation, MCP launch,
OpenCode health API call, reviewer, optional gate, context handoff, promotion,
commit, or push was performed.

Fresh command evidence:

- `uv run pytest -q tests/test_harness_adapters.py` — exit 1; 22 passed, 8
  failed.
- `uv run pytest -q tests/test_install_mcp_resilience.py` — exit 1; 69 passed,
  6 failed.
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit 0; 34 passed.
- `uv run pytest -q tests/test_mcp_runtime_corrections.py` — exit 1; 14 passed,
  1 failed.
- `uv run pytest` — exit 1; 575 passed, 15 failed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0; 77 source files checked.
- `git diff --check` — exit 0.

The failing tests include stale expectations that conflict with the approved
dated-protocol contract, but also expose implementation defects requiring an
operator-authorized correction: the registration path can synthesize a
successful dated entry when the OpenCode CLI reports success without creating
one, and stale migration does not itself assign the dated protocol before
postcondition validation. The version-gate fixtures also do not consistently
provide a compatible `opencode --version` result. Review and promotion are
blocked until a corrective implementation pass makes every declared test
command pass.

### Subsequent live diagnostic evidence

On 2026-12-06, the operator reported OpenCode's pinned-protocol error:

```text
Version negotiation failed: the connection closed during the server/discover
probe before the server offered pinned protocol version 2026-07-28
(no fallback in pin mode)
```

The current user registration is:

```json
{
  "type": "local",
  "command": ["/home/kerestes/.config/harpia/bin/harpia-mcp"],
  "protocol": "2026-07-28"
}
```

The local executable reports `opencode v2.4.5`. Direct inspection of the
registered managed runtime found:

- the launcher command is syntactically valid and points to
  `/home/kerestes/.config/harpia/.venv/bin/python`;
- importing `harpia` with that exact interpreter fails with
  `ModuleNotFoundError: No module named 'harpia'`;
- executing the launcher-equivalent command fails with the same exception;
- the managed virtual environment contains FastMCP and its dependencies but no
  `harpia` package directory or Harpia distribution metadata.

Therefore the reported negotiation error is a secondary OpenCode symptom of
the managed child process exiting before it can answer `server/discover`; the
launcher line is the failure boundary, but its shell syntax is not the root
cause. The immediate root cause is that the promoted managed interpreter does
not contain the Harpia package. No source change or live repair was made from
this diagnostic.

A separate clean temporary wheel/venv probe installed the current wheel and
used the same launcher shape with FastMCP 4.2.6. Both explicit
`2026-07-28` and `legacy` client modes connected and listed eight tools. This
isolates the current failure from the launcher syntax and from the protocol
choice: the registered managed environment is incomplete.

### Operator direct-debug override

On 2026-12-06, the operator explicitly authorized the architect to add
temporary, English diagnostic prints directly to the installer and run one
real clean installation without delegating to the implementation agent. The
diagnostic scope is limited to checking whether the `harpia` package is present
in the managed virtual environment immediately after wheel installation,
after staging continuation, after promotion, and after final continuation.
Each checkpoint must print a simple present/not-present result and a bounded
package path or child diagnostic; it must not print credentials or launch the
MCP server as a connection test.

This override skips the implementation agent, independent reviewers, optional
gates, context handoff, and promotion for this debugging pass. The changes and
the real-install output remain diagnostic evidence only and do not constitute
completion or review approval.

The first direct real-install debug run produced the decisive checkpoint:

```text
package check 1 after wheel installation:
package is here: .../Harpia_Launch/src/harpia/__init__.py
package check 2 after staging continuation:
package is here: .../Harpia_Launch/src/harpia/__init__.py
package check 3 after promotion:
package is here: .../Harpia_Launch/src/harpia/__init__.py
package check 4 after final continuation:
package is here: .../Harpia_Launch/src/harpia/__init__.py
```

The managed interpreter was importing the checkout source, not the installed
wheel. `install.sh` exports `PYTHONPATH=<checkout>/src`, and managed
subprocesses inherited that environment because their runner calls passed
`env=None`. This made every import smoke pass while the managed
`site-packages` remained without `harpia`. The direct-debug change now removes
`PYTHONPATH` and `PYTHONHOME` and disables the user site for managed
interpreter commands, and classifies a source-checkout import as
not-present-in-venv.

The operator then authorized and completed a real uninstall with:

```text
printf 'y\n' | ./uninstall.sh --apply
```

The managed root, user-local launchers, and reserved OpenCode registration were
removed successfully.
