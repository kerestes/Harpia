---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-003
kind: corrective
status: promoted
date: '2026-12-05'
module: Supervised installer and harness MCP correction
objective: Close remaining health, protocol, rollback, lifecycle evidence, and compute
  integration defects under supervised implementation
scope_summary: Supervised correction-only cycle for remaining confirmed installer/MCP
  deviations with mandatory post-implementer architect audit and same-session continuation
  on noncompliance.
keywords:
- corrective
- health-check
- lifecycle
- protocol
- rollback
- supervised
origin_task: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002
replacement_task: null
accepted_findings:
- harpia-corr2-high-001
- harpia-corr2-high-002
- harpia-corr2-info-001
- harpia-corr2-low-001
- harpia-corr2-medium-001
- harpia-corr2-medium-002
- harpia-corr2-medium-003
- harpia-corr2-medium-004
- harpia-corr2-medium-005
- harpia-corr2-medium-006
- harpia-corr2-medium-007
result_summary: Corrective implementation completed and promoted after supervised audit and final context review.
verification_summary: >-
  63 resilience tests, 78 related tests, Ruff, mypy for 82 files, and
  git diff --check passed; full suite recorded 537 passed and 2 excluded
  project-fixture failures.
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
  - type: corrective_cycle
    date: '2026-12-05'
    summary: >-
      Correction-only replacement for
      HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002. The origin task was archived
      as deprecated with its evidence and reports preserved.
  - type: operator_decision
    date: '2026-12-05'
    summary: >-
      The operator authorized a supervised corrective cycle. The architect must
      audit the implementer immediately after completion and, if any approved
      criterion is unmet, continue the same implementer session with a precise
      corrective instruction before launching reviewers or gates. The operator
      selected mcp-specialist and qa-engineer gates.
  - type: supervision
    date: '2026-12-05'
    summary: >-
      The architect audited the implementer result, found one remaining
      unguarded entryless OpenCode fallback write, and continued the same
      implementer session. The implementer added the guarded-write regression;
      the architect re-ran the focused and related suites, Ruff, mypy, and
      diff checks successfully. No further in-scope implementation deviation
      remains in the supervised audit.
  - type: context_review
    date: '2026-12-05'
    summary: >-
      The context-reviewer updated only affected context documents with the
      verified installer, compute, health, protocol, rollback, and observability
      contracts. The architect validated the context diff and its retained
      limitations.
  - type: promotion
    date: '2026-12-05'
    summary: >-
      The operator-authorized corrective task was promoted after supervised
      implementation, verification, independent reviews/gates, and final
      context review. No commit or push was performed.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized this supervised correction-only cycle
  on 2026-12-05 and selected `mcp-specialist` and `qa-engineer`.
- Origin task: `HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002`, archived as
  deprecated at
  `.harpia/tasks/past/2026-12-05-HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002.md`
- Replacement task: none
- Supervision rule: only one implementer session may be used. The architect
  must audit its result before review launch and may continue that same session
  until the approved scope is complete. A new implementer session is not
  allowed for a supervisor-requested correction.

## Objective

Close the remaining confirmed defects from CORR-002 without broadening the MVP.
The implementation must be organized into three axes:

1. truthful health parsing and complete diagnostic redaction;
2. effective protocol fallback and complete rollback;
3. managed lifecycle evidence, compute integration, and test-contract cleanup.

Each axis begins with focused failing tests. The implementer must record the
actual RED/GREEN commands and results. The architect audits the implementation
before any reviewer or gate is launched.

## Context and approved decisions

- Read the archived origin tasks before acting; their reports define the
  accepted findings for this correction.
- Health must prove the named `harpia` entry itself, reject unreadable/missing
  configuration, reject negative or ambiguous status, and validate expected
  command/protocol where the harness exposes them.
- Protocol fallback must persist `2026-07-28` before retry verification, update
  every affected OpenCode layer, and use no unsupported CLI flags.
- Rollback must attempt every restoration class before verifying final state;
  intermediate verification errors must not strand launchers or the old root.
- Local compute semantics remain `cpu`, `gpu`, `remote`, and `unknown`;
  remote endpoints never run local hardware probes.
- The task is local, single-user MVP work. It must not introduce a general
  concurrency or transaction framework, remote hardware APIs, or new providers.
- Real native harness interoperability remains environment-dependent and must
  not be claimed when CLIs are absent.

## Correction axes

### Axis A — Truthful health and diagnostics

#### TDD start

Add failing tests for:

- unreadable/missing native configuration;
- `connected`, `disconnected`, `failed`, `broken`, `unsupported`;
- duplicate or contradictory Harpia records;
- another server connected while Harpia fails;
- mismatched full command and protocol;
- URL credentials, authorization headers, bare Bearer/Basic, API keys,
  passwords, secrets, prompts, and control characters.

#### Implementation

- Parse one named Harpia record per adapter.
- Fail closed on configuration read errors and ambiguity.
- Require positive status attached to that record.
- Compare complete command/protocol where available.
- Use one shared bounded sanitizer across staging and all harness command/
  health diagnostics.

#### Exit criteria

No invalid or ambiguous native state can certify the selected MCP, and the
tested sensitive diagnostic forms are redacted.

### Axis B — Protocol fallback and rollback

#### TDD start

Add failing tests for:

- protocol negotiation failure with no existing Harpia entry;
- protocol negotiation failure with one or both OpenCode layers;
- JSON-only and JSONC-only valid registrations;
- protocol mismatch after fallback;
- restore failures in each class while later classes still execute;
- health failure restoring both layers, launchers, root, and configuration.

#### Implementation

- Persist the managed modern-protocol entry before any retry.
- Refuse retry if the pin cannot be safely persisted.
- Update and validate every layer containing Harpia.
- Ensure valid JSONC-only configurations do not require `self.target`.
- Attempt harness files, launchers, old root, and cleanup independently;
  collect errors and verify only after all attempts.
- Complete direct registration rollback with error collection.

#### Exit criteria

The fallback actually changes protocol state before verification, and no
rollback failure can skip restoration of later state classes.

### Axis C — Lifecycle evidence, compute integration, and test contracts

#### TDD start

Add failing integration tests for:

- stale generated package plus real managed-venv wheel/install/import;
- wheel, install, import, and post-promotion health rollback;
- both OpenCode layers mutated before health failure;
- local CPU and unknown detector routing;
- remote detector non-invocation;
- failure-before-success vendor ordering;
- persisted `cpu`, `gpu`, `remote`, and `unknown`;
- all selected registration statuses;
- stale test names and assertions.

#### Implementation

- Exercise the real staging/managed-interpreter path in temporary isolated
  roots.
- Prove the installer, not only pure helpers, performs compute routing.
- Rename remaining misleading tests.
- Record the actual per-axis TDD evidence in this task.

#### Exit criteria

The former stale-build incident, health rollback path, and compute routing are
covered by lifecycle tests, and task evidence accurately records execution.

## Scope and non-goals

### Included

- Only the accepted findings listed in the task header.
- Existing staging, registration, harness, configuration, and compute modules.
- Focused regression tests and task evidence.
- Same-session supervised implementation follow-up when the architect audit
  finds an unmet criterion.

### Excluded

- Remote hardware detection/control or Ollaya API changes.
- Offline pip cache policy.
- Symlink hardening not reproduced in the MVP flow.
- Missing `.harpia/project.yml` fixture repair.
- New providers, database changes, concurrency frameworks, and unrelated API
  cleanup.

## Permitted files

- `src/harpia/install/staging.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/registration.py`
- `src/harpia/install/contracts.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/config/global_config.py`
- `src/harpia/adapters/harness/base.py`
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/adapters/harness/codex.py`
- `src/harpia/adapters/harness/claude_code.py`
- `tests/test_install_mcp_resilience.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_onboarding.py`
- `tests/test_project_config.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- New focused tests under `tests/` only for these axes.
- `.harpia/tasks/current.md` and `.harpia/context/**` only for governance or
  final context maintenance.

No other files may be modified.

## Acceptance criteria

- [ ] Health parsers reject unreadable, missing, negative, duplicate, unrelated,
  and mismatched Harpia records.
- [ ] Expected full command and protocol are validated where exposed.
- [ ] All tested credential/token/prompt/control forms are redacted by one
  shared bounded sanitizer.
- [ ] Protocol fallback persists the pin before retry and handles JSON, JSONC,
  and dual-layer configurations correctly.
- [ ] Retry is refused when pin persistence fails.
- [ ] Rollback attempts all restoration classes and verifies final state only
  after restoration attempts complete.
- [ ] Direct registration rollback attempts every affected layer.
- [ ] A real managed-venv stale-build test imports the current MCP module.
- [ ] Post-promotion health failure restores both OpenCode layers, launchers,
  managed root, and prior configuration.
- [ ] Installer-level tests cover local CPU, local GPU, local unknown, and
  remote routing/persistence.
- [ ] Failure-before-success vendor ordering is actually exercised.
- [ ] Selected registration statuses `preserved`, `conflicting`, and `skipped`
  fail closed.
- [ ] Misleading test names/assertions are corrected.
- [ ] Per-axis RED/GREEN commands and exact outcomes are recorded.

## Verification

- `uv run pytest -q tests/test_install_mcp_resilience.py`
- `uv run pytest -q tests/test_install_real.py`
- `uv run pytest -q tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- Isolated real lifecycle verification using synthetic HOME/XDG roots,
  managed temporary venvs, both OpenCode layers, injected health failures, and
  all compute classifications.
- Real native CLI interoperability is recorded only when available.

## Optional gate selection

- `mcp-specialist`: selected by the operator.
- `qa-engineer`: selected by the operator.
- `security-reviewer`: not selected.
- `catalog-curator`: not applicable and not selected.
- Mandatory independent reviewers remain separate.
- Automatic gate classification is not claimed; selection is direct operator
  evidence.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated.
- Optional gates selected: `mcp-specialist`, `qa-engineer`.
- Context reviewer: completed after implementation, tests, reviews, and
  disposition; the architect validated its context diff before promotion.
- Review-family diversity must be disclosed if unavailable.

## Worktree plan

Not parallelized. One implementer session is supervised by the architect. The
architect audits after completion and sends corrective continuation to that same
session whenever a criterion is unmet, before launching reviewers or gates.

## Risks and open decisions

- Native harness CLIs may remain unavailable; no real interoperability claim
  may be made.
- Full-suite fixture failures remain outside scope.
- The architect must not invent missing TDD history; absent evidence is
  recorded as a limitation.
- No general concurrency or transaction framework may be introduced.

## Completion evidence

The supervised implementer reported:

- Axis A RED: `uv run pytest -q tests/test_install_mcp_resilience.py -k 'missing_native_configuration or complete_expected_definition or bare_auth_keys'` — exit 1; 4 failures and 3 passes;
- Axis A GREEN: focused parser/sanitizer command — exit 0; 14 passed; final resilience suite passed;
- Axis B RED: focused fallback/rollback command — exit 1; 3 failures;
- Axis B GREEN: same focused command — exit 0; 4 passed;
- Axis C RED: lifecycle command — exit 1 because the managed-import fixture exposed missing dependency installation;
- Axis C GREEN: corrected managed-venv wheel/install/import command — exit 0; 7 passed;
- Continuation RED: `uv run pytest -q tests/test_install_mcp_resilience.py -k 'entryless_layer_change_is_guarded'` — exit 1; an unguarded overwrite was detected;
- Continuation GREEN: the same command — exit 0; 1 passed;
- Guarded fallback regression — exit 0; 2 passed;
- resilience suite: 63 passed;
- related suites: 78 passed;
- Ruff, mypy for 82 files, and `git diff --check` passed.

The architect independently ran:

- `uv run pytest -q tests/test_install_mcp_resilience.py` — exit 0; 63 passed;
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py` — exit 0; 78 passed;
- `uv run pytest -q` — exit 1; 537 passed, 2 failed;
- `uv run ruff check .` — exit 0;
- `uv run mypy` — exit 0; no issues in 82 source files;
- `git diff --check` — exit 0.

The two full-suite failures remain the excluded missing
`.harpia/project.yml` fixture failures. Native Codex, Claude Code, and
OpenCode interoperability was not claimed.

Independent reports were completed by `reviewer`, `reviewer-2`,
`qa-engineer`, and `mcp-specialist`. Initial reports remained isolated.
`reviewer-2` reported the `mimo` family; the other reviewer family was not
disclosed, so full model-family diversity is not claimed.

## Deviation report and operator disposition

### Critical

None reported.

### High

#### HARPIA-CORR3-HIGH-001 — Health can certify an invalid Harpia definition

- **Source:** `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:176-238`;
  adapter health parsers in `opencode.py`, `codex.py`, and `claude_code.py`
- **Violated criterion:** Health must fail closed on unreadable/missing,
  negative, contradictory, ambiguous, or invalid stored Harpia state.
- **Evidence:** Contradictory text such as `harpia connected, failed` and
  `harpia connected not connected` passes. A stored OpenCode/Codex/Claude
  definition with wrong type or command can pass when native output exposes
  only `harpia connected`.
- **Cause:** Text status extraction takes only the first positive token and
  stored definition validation is conditional on fields exposed by native
  output.
- **Impact:** A disconnected, malformed, or unrelated Harpia registration can
  be promoted as healthy.
- **Potential solution:** Reject contradictory status remainder; validate the
  stored adapter definition before parsing output; require exact expected
  transport, command, and protocol.
- **Disposition:** Confirmed, open, promotion-blocking.

### Medium

#### HARPIA-CORR3-MEDIUM-001 — Cross-stream contradictory health output is ignored

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/base.py:185-195`
- **Violated criterion:** Contradictory health records must fail closed.
- **Evidence:** The parser uses stdout or stderr, not both; `stdout="harpia
  connected"` and `stderr="harpia failed"` can pass.
- **Cause:** Only one stream is parsed.
- **Impact:** A failure emitted on stderr can be ignored.
- **Potential solution:** Parse both streams together and require exactly one
  consistent Harpia record.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-002 — OpenCode fallback writes entryless layers without CAS bytes

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:324-381`
- **Violated criterion:** Fallback must use guarded writes for all affected
  layers.
- **Evidence:** Existing layers without a Harpia entry receive
  `expected_content=None`, disabling the expected-content comparison.
- **Cause:** Expected bytes are captured only for layers already containing
  Harpia.
- **Impact:** A changed layer can be overwritten or become partially pinned.
- **Potential solution:** Capture expected bytes for every affected existing
  layer and pass them to each guarded write.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-003 — JSONC-only registration/removal lifecycle asymmetry

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:420-640`
- **Violated criterion:** OpenCode lifecycle must handle supported JSON and JSONC
  registrations consistently.
- **Evidence:** Registration can succeed with Harpia only in `opencode.jsonc`,
  while `observe()` requires the precedence target and `remove()` preserves
  the same JSONC-only entry.
- **Cause:** Registration validates every containing layer, but observation and
  removal still require `self.target`.
- **Impact:** Uninstall can leave a valid JSONC-only Harpia registration.
- **Potential solution:** Make observe/remove use the same all-containing-layer
  rule as registration.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-004 — Health sanitizer misses structured credential forms

- **Source:** `reviewer`, `reviewer-2`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:327-347`;
  `opencode.py` command diagnostics
- **Violated criterion:** New diagnostics must redact credentials, tokens,
  prompts, and control characters.
- **Evidence:** JSON-quoted keys and compound names such as
  `{"password":"..."}`, `OPENAI_API_KEY`, `client_secret`, and bare
  `Bearer`/`Basic` values can survive sanitization.
- **Cause:** Regexes cover only selected plain-text forms.
- **Impact:** Failure diagnostics may expose secrets or prompts.
- **Potential solution:** Extend the shared sanitizer to quoted/compound keys
  and standalone auth schemes, with bounded output and tests.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-005 — Direct registration rollback omits launchers

- **Source:** `mcp-specialist`
- **File and line:** `src/harpia/install/registration.py:99-160`
- **Violated criterion:** Registration compensation must restore all affected
  local references.
- **Evidence:** Direct registration snapshots harness files only; launcher
  writes are not included in its compensation snapshot.
- **Cause:** Launcher rollback is delegated only to the broader staging path.
- **Impact:** Direct registration failure can leave launchers pointing at a
  new/uncommitted runtime.
- **Potential solution:** Include launcher snapshots, restoration, and
  verification in direct registration rollback.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-006 — Direct selected-status failure is delayed

- **Source:** `mcp-specialist`
- **File and line:** `src/harpia/install/registration.py:80-87`
- **Violated criterion:** Selected non-success registration must not be exposed
  as successful completion.
- **Evidence:** Direct registration raises only for `failed`; `skipped`,
  `preserved`, and `conflicting` can be returned until staging later rejects
  them.
- **Cause:** Status enforcement exists only in continuation parsing.
- **Impact:** Direct callers can observe misleading success semantics.
- **Potential solution:** Reject selected non-completed/non-owned results at the
  registration boundary or emit non-completed continuation status.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR3-MEDIUM-007 — Managed-venv stale-build evidence is incomplete

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `tests/test_install_mcp_resilience.py:708-767`
- **Violated criterion:** Stale-build regression must exercise the managed
  interpreter lifecycle.
- **Evidence:** The test uses a target install and `sys.executable`, not the
  managed venv interpreter through the production staging path.
- **Cause:** Packaging regression test is not wired to the managed lifecycle.
- **Impact:** The original mixed-package incident can regress in production
  while the test remains green.
- **Potential solution:** Build/install into a temporary managed venv and run
  that interpreter's MCP import.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR3-MEDIUM-008 — CPU/unknown installer integration coverage is incomplete

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `tests/test_install_mcp_resilience.py:809-948`
- **Violated criterion:** Installer-level routing and persistence must cover all
  compute values and failure-before-success ordering.
- **Evidence:** Integration cases cover GPU and remote; CPU/unknown and the
  failure-before-success detector ordering are not fully exercised.
- **Cause:** Incomplete integration parametrization.
- **Impact:** Local clean no-GPU and detector-failure regressions can pass.
- **Potential solution:** Add installer-level CPU/unknown cases and order a
  failing vendor probe before a successful probe.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR3-MEDIUM-009 — Per-axis TDD evidence is not recorded

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `.harpia/tasks/current.md:327-332`
- **Violated criterion:** Exact RED/GREEN commands and outcomes must be in task
  completion evidence.
- **Evidence:** The implementer reported the commands, but the active task still
  contains placeholder completion evidence.
- **Cause:** Handoff evidence was not transcribed into the task record.
- **Impact:** TDD ordering cannot be independently verified from task lineage.
- **Potential solution:** Record only the implementer's actual reported commands
  and outcomes; do not reconstruct history.
- **Disposition:** Confirmed evidence gap.

### Low

#### HARPIA-CORR3-LOW-001 — Unprotected fallback write window

- **Source:** `reviewer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:324-381`
- **Violated criterion:** None conclusively within the single-user MVP threat
  model.
- **Evidence:** Empty-entry layers can receive `expected_content=None`.
- **Impact:** Potential last-writer-wins behavior under concurrent local edits.
- **Potential solution:** Capture expected bytes for all existing layers.
- **Disposition:** Confirmed hardening gap, non-blocking; may be fixed with the
  related Medium fallback change.

#### HARPIA-CORR3-LOW-002 — Symlink rollback ambiguity

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/installer.py:820-870`;
  `registration.py:101-160`
- **Violated criterion:** None within this MVP correction scope.
- **Evidence:** Unreadable/symlinked targets can be represented as absent during
  snapshot and verification.
- **Impact:** Potential unsafe-state rollback ambiguity.
- **Disposition:** Deferred MVP hardening, excluded from the next cycle.

### Informational

#### HARPIA-CORR3-INFO-001 — Full suite remains environment-blocked

- **Source:** architect and all reviewers
- **File and line:** `tests/test_project_config.py:23,85`
- **Violated criterion:** None in this correction.
- **Evidence:** 526 passed, 2 failed because `.harpia/project.yml` is absent.
- **Impact:** Full-suite green status cannot be claimed.
- **Disposition:** Environment-blocked and out of scope.

#### HARPIA-CORR3-INFO-002 — Real native CLI interoperability is unverified

- **Source:** all reviewers/gates
- **File and line:** environment limitation
- **Violated criterion:** None; synthetic interoperability is explicitly not
  claimed.
- **Evidence:** Codex/Claude are unavailable and OpenCode live probing conflicted
  with an occupied service port.
- **Impact:** Native CLI behavior remains unverified.
- **Disposition:** Environment-blocked, not a code defect.

## Final supervised audit disposition

The architect continued the same implementer session once after finding the
unguarded entryless-layer fallback write. The continuation added expected-byte
capture for every existing OpenCode layer and a RED/GREEN regression; the final
architect audit passed the requested in-scope criteria and all declared focused
quality checks.

No further in-scope implementation deviation remains for this supervised
cycle. The remaining limitations are:

- the two pre-existing `.harpia/project.yml` full-suite fixture failures;
- unavailable real native Codex/Claude interoperability and blocked live
  OpenCode probing;
- deferred symlink rollback hardening outside this MVP scope.

The task remains under review and has not been promoted. Operator disposition is
required before context-reviewer handoff and promotion.
