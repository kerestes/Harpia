---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002
kind: corrective
status: deprecated
date: '2026-12-05'
module: Corrective harness health and rollback lifecycle
objective: Correct remaining harness health truthfulness, rollback sequencing, OpenCode
  protocol fallback, diagnostics, and lifecycle evidence
scope_summary: Correction-only cycle for remaining confirmed installer/MCP deviations,
  organized into health, rollback/protocol, and lifecycle evidence axes.
keywords:
- corrective
- health-check
- lifecycle
- opencode
- protocol
- rollback
origin_task: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001
replacement_task: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-003
accepted_findings:
- harpia-corr-high-001
- harpia-corr-high-002
- harpia-corr-high-003
- harpia-corr-low-001
- harpia-corr-medium-001
- harpia-corr-medium-002
- harpia-corr-medium-003
- harpia-corr-medium-004
- harpia-corr-medium-005
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
  - type: corrective_cycle
    date: '2026-12-05'
    summary: >-
      Correction-only replacement for
      HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001. The origin task was archived
      as deprecated with its implementation evidence and reports preserved.
  - type: operator_decision
    date: '2026-12-05'
    summary: >-
      The operator authorized an additional corrective cycle after triaging the
      remaining findings as real MVP defects or required evidence gaps. The
      operator selected mcp-specialist and qa-engineer gates.
  - type: gate_selection
    date: '2026-12-05'
    summary: >-
      The automatic select_gates call returned an unable-to-select error. The
      operator's explicit mcp-specialist and qa-engineer selection is recorded
      as manual evidence; no automatic Ollaya gate approval is claimed.
  - type: corrective_cycle
    date: '2026-12-05'
    summary: >-
      The operator authorized another correction-only cycle because confirmed
      findings remained after this implementation. This task is deprecated and
      replaced by HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-003. Its evidence and
      reports remain preserved below.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator authorized this additional correction-only cycle
  on 2026-12-05 and selected `mcp-specialist` and `qa-engineer`.
- Origin task: `HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001`, archived as
  deprecated at
  `.harpia/tasks/past/2026-12-05-HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001.md`
- Replacement task: `HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-003`

## Objective

Correct only the remaining confirmed defects and evidence gaps from the origin
correction. The implementation is sequential and test-first:

1. truthful selected-harness health and bounded diagnostics;
2. complete rollback sequencing and OpenCode protocol fallback;
3. lifecycle evidence for stale builds, health rollback, compute routing, and
   current test contracts.

Each axis must begin with focused failing tests, then the smallest implementation
needed to pass them. Prior-axis tests must remain green before the next axis
starts. The implementer must record the exact per-axis TDD commands and results;
the order must not be inferred after the fact.

## Context and approved decisions

- `AGENTS.md` requires English maintained content, TDD, isolated tests, and
  exact reporting.
- The archived origin task and
  `.harpia/tasks/past/2026-12-05-HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001.md`
  contain the prior implementation and review evidence.
- Selected health must prove the named `harpia` entry itself is connected;
  whole-output keyword matching is not sufficient.
- Negative states including `disconnected`, `not connected`, `failed`,
  `broken`, and `unsupported` must fail closed.
- A modern OpenCode fallback must persist `protocol: 2026-07-28` before the
  fallback verification and must update every configuration layer containing
  the Harpia entry. No unsupported `opencode mcp add --protocol` flag may be
  used.
- Rollback must attempt all reference restorations before verification and must
  still attempt launcher and old-root restoration after an intermediate
  verification error.
- Compute semantics remain:
  - local confirmed GPU: `gpu`;
  - local clean no-GPU: `cpu`;
  - local detector failure: `unknown`;
  - non-loopback endpoint: `remote`, without local probing.
- Remote hardware control, new Ollaya APIs, offline cache policy, and vendor
  no-device exit-code redesign remain excluded.
- Real native Codex/Claude/OpenCode CLI interoperability is not claimed when
  those CLIs are unavailable.

## Correction axes

### Axis A — Truthful harness health and diagnostics

#### TDD start

Add failing parser fixtures for each adapter covering:

- connected Harpia entry;
- disconnected Harpia entry;
- failed/broken/unsupported Harpia entry;
- another server connected while Harpia failed;
- ambiguous or duplicate Harpia records;
- output containing authorization headers, tokens, and control characters.

#### Implementation

- Parse adapter-specific records rather than searching the whole output.
- Require the named Harpia record to carry a positive status.
- Validate the expected managed command and protocol where exposed.
- Reject negative or ambiguous output.
- Share bounded redaction for URL credentials, authorization headers,
  bearer/basic values, token-like parameters, API keys, passwords, secrets,
  prompts, and control characters.
- Preserve safe failure categories and bounded excerpts only.

#### Exit criteria

No disconnected, failed, unrelated, or ambiguous native output can certify the
selected Harpia registration, and diagnostics cannot expose the tested secret
forms.

### Axis B — Complete rollback and effective OpenCode fallback

#### TDD start

Add failing tests for:

- health failure after promotion with both `opencode.json` and `opencode.jsonc`;
- restoration failure during harness verification;
- restoration of both launchers and the previous managed root after an
  intermediate error;
- protocol negotiation failure followed by a genuinely pinned fallback;
- pinned fallback updating both OpenCode layers;
- generic process/transport failure not retrying.

#### Implementation

- Attempt harness files, launchers, and old-root restoration independently.
- Collect restoration failures and verify final state only after all attempts.
- Ensure old-root recovery is not skipped by a harness verification exception.
- Persist the modern protocol before retry verification.
- Update every layer containing the Harpia entry with guarded writes.
- Re-read and validate command, type, and protocol after fallback.

#### Exit criteria

Health failure cannot leave a launcher or OpenCode layer pointing at the
discarded runtime, and the modern protocol fallback changes the actual
configuration before verification.

### Axis C — Lifecycle evidence and contract coverage

#### TDD start

Add failing integration tests for:

- stale generated package content followed by real wheel installation and
  managed MCP import;
- wheel build, wheel install, and import failure preservation;
- post-promotion health rollback with both OpenCode layers;
- local endpoint detector invocation;
- remote endpoint detector non-invocation;
- detector failure-before-success precedence;
- persistence of `cpu`, `gpu`, `remote`, and `unknown`;
- all selected registration statuses: `preserved`, `conflicting`, and `skipped`.

#### Implementation

- Keep the clean source-copy wheel pipeline.
- Exercise the managed interpreter and actual finalization path in temporary
  isolated roots.
- Rename stale tests so their names match the current no-pin/preserve-pin
  contract.
- Record per-axis TDD evidence in this task.

#### Exit criteria

The original stale-build and rollback incidents have direct regression tests,
compute routing is verified through `Installer.install`, and current test names
describe actual behavior.

## Scope and non-goals

### Included

- The three corrective axes above.
- All accepted findings listed in the task header.
- Existing staging, registration, adapter, and compute boundaries.
- Isolated lifecycle and parser tests.

### Excluded

- Remote hardware APIs or processing control.
- Offline pip cache policy.
- Smoke-test cwd hardening in the current `src/` layout.
- The missing `.harpia/project.yml` fixture.
- Vendor-specific no-device exit-code redesign without verified tool contracts.
- Unrelated API cleanup, database changes, new providers, or concurrency
  framework work.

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

No other application, catalog, template, or maintained documentation files may
be modified.

## Acceptance criteria

- [ ] Axis A parser tests fail first and then prove truthful positive/negative
  health states for all selected harness adapters.
- [ ] Health parsers validate the named Harpia record and expected command or
  protocol where available.
- [ ] Health diagnostics are bounded and redact the approved credential/token
  forms and control characters.
- [ ] Axis B tests prove complete rollback after post-promotion health failure,
  including both OpenCode layers, launchers, and managed root.
- [ ] Rollback attempts all restoration classes before final verification and
  reports any incomplete restoration.
- [ ] Protocol fallback persists the pin before retry verification, updates all
  affected layers, and uses no unsupported CLI flag.
- [ ] Generic process and transport failures do not trigger protocol retry.
- [ ] Axis C contains a real stale-build wheel/import regression.
- [ ] Wheel, install, import, and health failures preserve prior state.
- [ ] Installer-level local/remote detector routing and all compute-target YAML
  values are covered.
- [ ] `preserved`, `conflicting`, and `skipped` selected registration statuses
  fail closed.
- [ ] Stale test names are corrected.
- [ ] Per-axis TDD commands and outcomes are recorded in completion evidence.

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
  temporary source copies, both OpenCode layers, injected health failures,
  and all compute classifications.
- Real native CLI interoperability is recorded only when the corresponding CLI
  is available; synthetic output tests are not claimed as real interoperability.

## Optional gate selection

- `mcp-specialist`: selected by the operator.
- `qa-engineer`: selected by the operator.
- `security-reviewer`: not selected.
- `catalog-curator`: not applicable and not selected.
- The mandatory independent reviewer pair remains separate.
- Gate selection is manual operator evidence because the automatic selector
  returned an unable-to-select result in prior cycles.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected: `mcp-specialist`, `qa-engineer`.
- Context reviewer: required after implementation, tests, reviews, and operator
  disposition, before promotion.
- Review-family diversity must be disclosed if distinct model families are not
  available.

## Worktree plan

Not parallelized. Health, rollback, protocol, and lifecycle tests share the
same installer and adapter boundaries. The implementer must complete and verify
each TDD axis before beginning the next.

## Risks and open decisions

- Native harness CLIs may remain unavailable; no real interoperability may be
  claimed without them.
- Native output formats may vary; parsers must fail closed on ambiguity.
- Full-suite project fixture failures remain outside this correction.
- The task must not broaden into a general transaction or concurrency system.

## Completion evidence

The implementer reported:

- Axis A RED: 6 failed, exit 1; GREEN: 7 passed, exit 0;
- Axis B RED: 2 failed, exit 1; GREEN: 2 passed, exit 0;
- Axis C initial RED exposed a missing `pip` in the test interpreter; the test
  was corrected to use the declared `uv build`/`uv pip install` pipeline, after
  which lifecycle and routing tests passed;
- focused resilience tests: 35 passed;
- real installer tests: 11 passed;
- lifecycle tests: 21 passed;
- harness adapter tests: 30 passed;
- MCP correction tests: 15 passed;
- full suite: 508 passed and 2 pre-existing failures;
- Ruff, mypy for 82 source files, and `git diff --check` passed.

The architect independently ran:

- `uv run pytest -q tests/test_install_mcp_resilience.py` — exit 0; 35 passed;
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py` — exit 0; 77 passed;
- `uv run pytest -q` — exit 1; 508 passed, 2 failed;
- `uv run ruff check .` — exit 0;
- `uv run mypy` — exit 0; no issues in 82 source files;
- `git diff --check` — exit 0.

The two full-suite failures remain the excluded missing
`.harpia/project.yml` fixture failures. Real native Codex, Claude Code, and
OpenCode interoperability was not claimed.

Independent reports were completed by `reviewer`, `reviewer-2`,
`qa-engineer`, and `mcp-specialist`. Initial reports remained isolated.
`reviewer-2` reported the `mimo` family; the other reviewer family was not
disclosed, so full model-family diversity is not claimed.

## Deviation report and operator disposition

### Critical

None reported.

### High

#### HARPIA-CORR2-HIGH-001 — Health verification can still certify invalid Harpia state

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:214-228`;
  `src/harpia/adapters/harness/opencode.py:47-63`;
  `codex.py:21-30`; `claude_code.py:24-36`
- **Violated criterion:** The selected health check must prove the named
  Harpia entry is correctly connected and fail closed on missing, unreadable,
  negative, or ambiguous state.
- **Evidence:** Fresh probes accepted disconnected/failed/ambiguous output,
  and also accepted positive CLI output when the native harness configuration
  was malformed or unreadable.
- **Cause:** Health parsing does not bind the positive status to exactly one
  valid Harpia record after validating configuration readability.
- **Impact:** A broken or unrelated MCP registration can be promoted as
  healthy.
- **Potential solution:** Fail immediately on configuration read errors or
  missing entries; parse exactly one Harpia record; reject negative states;
  validate command and protocol against the stored configuration.
- **Disposition:** Confirmed, open, promotion-blocking.

#### HARPIA-CORR2-HIGH-002 — Protocol fallback can retry without a pin

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:247-257,306-350`
- **Violated criterion:** Modern protocol fallback must persist the pin before
  retry verification.
- **Evidence:** When the first negotiation failure creates no Harpia entry,
  `_persist_modern_protocol` fails but the code allows an identical second
  command without a persisted pin.
- **Cause:** Missing-entry persistence is treated as recoverable.
- **Impact:** The fallback may never change the negotiation mode and cannot
  resolve the target failure.
- **Potential solution:** Do not retry without a successfully guarded pin, or
  create the managed entry with the pin before retrying.
- **Disposition:** Confirmed, open, promotion-blocking.

### Medium

#### HARPIA-CORR2-MEDIUM-001 — Fallback does not enforce the negotiated protocol/argv

- **Source:** `reviewer`, `reviewer-2`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:214-228`;
  `src/harpia/adapters/harness/opencode.py:47-63`
- **Violated criterion:** Health must validate expected command and protocol
  when exposed.
- **Evidence:** Configured `2026-07-28` with native `legacy`, or mismatched
  command arguments, can pass because only allowed protocol membership and the
  first command element are checked.
- **Cause:** Expected protocol and complete argv are not supplied to the
  parser.
- **Impact:** A different protocol or command can be certified.
- **Potential solution:** Extract the full stored definition and require exact
  equality whenever native output exposes those fields.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR2-MEDIUM-002 — OpenCode fallback can fail on the valid JSONC layer

- **Source:** `qa-engineer`, `mcp-specialist`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:274-350,466-505`
- **Violated criterion:** Every affected OpenCode layer must be handled and
  validated.
- **Evidence:** A valid Harpia entry only in `opencode.jsonc` can fail because
  postcondition verification requires `self.target` (`opencode.json`).
- **Cause:** Verification assumes the precedence-selected layer must contain
  the entry.
- **Impact:** Valid single-layer JSONC registrations fail unnecessarily.
- **Potential solution:** Validate every layer containing Harpia and require at
  least one valid affected entry, without requiring the selected target layer.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR2-MEDIUM-003 — Health diagnostics still have redaction gaps

- **Source:** `reviewer`, `reviewer-2`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:284-297`;
  `src/harpia/adapters/harness/opencode.py:676-691`
- **Violated criterion:** New diagnostics must be bounded and sanitized without
  credentials.
- **Evidence:** OpenCode diagnostics can preserve `x-api-key`, `prompt`,
  `password`, `secret`, and bare `Bearer`/`Basic` values; the shared and
  private sanitizers are inconsistent.
- **Cause:** Duplicated sanitization rules with narrower matching in
  `opencode.py`.
- **Impact:** Harness failure output can expose credentials or prompts.
- **Potential solution:** Use one shared sanitizer for all subprocess paths and
  redact standalone bearer/basic values plus the approved key/token forms.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR2-MEDIUM-004 — Stale-build regression does not use managed venv

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_mcp_resilience.py:708-767`
- **Violated criterion:** Stale-build test must verify the installed managed MCP
  module through the installer lifecycle.
- **Evidence:** The test uses `uv pip install --target` and `sys.executable`,
  not a managed `.venv/bin/python` executing the staging path.
- **Cause:** The fixture validates packaging but not the managed lifecycle.
- **Impact:** The original mixed-package defect can regress in the actual
  installer path.
- **Potential solution:** Build/install into a temporary managed venv and run
  the managed interpreter import.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR2-MEDIUM-005 — Post-promotion health rollback coverage is incomplete

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `tests/test_install_mcp_resilience.py:602-705`;
  `tests/test_install_real.py:587-695`
- **Violated criterion:** Health failure must restore both OpenCode layers,
  launchers, and managed root.
- **Evidence:** Existing test changes managed-root artifacts but leaves both
  OpenCode layers unchanged before the injected health failure.
- **Cause:** Test does not simulate promoted registration mutations.
- **Impact:** The critical dual-layer rollback path remains insufficiently
  proven.
- **Potential solution:** Mutate both layers during simulated promotion, fail
  health, and assert exact restoration of every prior artifact.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR2-MEDIUM-006 — Installer-level compute coverage is incomplete

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `tests/test_install_mcp_resilience.py:809-948`
- **Violated criterion:** All four compute values and local/remote detector
  routing must be proven through `Installer.install`.
- **Evidence:** Integration coverage includes GPU and remote, but CPU and
  unknown remain covered only through pure helpers; failure-before-success
  detector ordering is not exercised.
- **Cause:** Incomplete integration parametrization and detector ordering.
- **Impact:** Local clean no-GPU and detector-failure regressions can pass.
- **Potential solution:** Add installer-level CPU/unknown cases and order
  failure before successful vendor detection, asserting both probes execute.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR2-MEDIUM-007 — Direct registration rollback can stop early

- **Source:** `mcp-specialist`
- **File and line:** `src/harpia/install/registration.py:118-148`
- **Violated criterion:** Registration compensation must attempt all affected
  layers before reporting rollback failure.
- **Evidence:** `_restore_targets` can raise on the first restore/verification
  failure and skip remaining layers.
- **Cause:** Direct registration rollback is not error-collecting like the
  broader staging rollback.
- **Impact:** A direct registration failure can leave later configuration layers
  unrestored.
- **Potential solution:** attempt every target, collect errors, then verify all
  targets.
- **Disposition:** Confirmed, open.

### Low

#### HARPIA-CORR2-LOW-001 — Stale test names remain

- **Source:** `reviewer-2`
- **File and line:** `tests/test_harness_adapters.py:365,417,469`;
  `tests/test_mcp_runtime_corrections.py:445`
- **Violated criterion:** Current test names must describe current behavior.
- **Evidence:** Several names still claim protocol persistence or configuration
  change detection while assertions describe no-write preservation.
- **Cause:** Partial rename during protocol refactor.
- **Impact:** Review evidence is misleading.
- **Potential solution:** Rename the remaining tests.
- **Disposition:** Confirmed, open, non-blocking.

#### HARPIA-CORR2-LOW-002 — Symlink rollback asymmetry

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/installer.py:820-853`
- **Violated criterion:** None conclusively within the local MVP threat model.
- **Evidence:** Symlinked snapshot targets are represented as `None` and are
  skipped by restoration; the exact write-through path was not reproduced.
- **Cause:** Asymmetric symlink treatment.
- **Impact:** Potential incomplete restoration in an unsafe configuration.
- **Potential solution:** Reject and report symlinked harness targets or restore
  their link state.
- **Disposition:** Deferred MVP hardening; not included in the next correction.

### Informational

#### HARPIA-CORR2-INFO-001 — Per-axis TDD evidence is not recorded

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `.harpia/tasks/current.md:327-332`
- **Violated criterion:** Completion evidence must contain exact per-axis TDD
  commands and outcomes.
- **Evidence:** The task still contains placeholder completion text, although
  the implementer reported RED/GREEN counts in its handoff.
- **Cause:** Handoff evidence was not copied into the task record.
- **Impact:** TDD ordering cannot be independently verified from task lineage.
- **Potential solution:** Record only the implementer's actual reported commands
  and outcomes; do not reconstruct missing history.
- **Disposition:** Open evidence gap, not a code defect.

#### HARPIA-CORR2-INFO-002 — Full suite remains environment-blocked

- **Source:** architect and all reviewers
- **File and line:** `tests/test_project_config.py:23,85`
- **Violated criterion:** None in this correction.
- **Evidence:** 508 passed and 2 failed because `.harpia/project.yml` is absent.
- **Cause:** Pre-existing fixture/environment state.
- **Impact:** Full-suite green status cannot be claimed.
- **Disposition:** Environment-blocked and out of scope.

#### HARPIA-CORR2-INFO-003 — Real native CLI interoperability is unverified

- **Source:** all reviewers/gates
- **File and line:** environment limitation
- **Violated criterion:** None; synthetic CLI fixtures are explicitly limited.
- **Evidence:** Codex and Claude are unavailable; OpenCode health probing
  conflicts with an existing managed service port.
- **Cause:** Environment limitation.
- **Impact:** Native harness behavior remains unverified.
- **Disposition:** Environment-blocked, not a code defect.
