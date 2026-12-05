---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-05'
module: Corrective installer and harness MCP lifecycle
objective: Correct installer artifact integrity, selected-harness verification and
  rollback, OpenCode protocol fallback, and local compute classification
scope_summary: Correction-only cycle for accepted installer/MCP deviations, organized
  into artifact integrity, harness transaction, protocol resilience, and local compute
  axes with TDD.
keywords:
- corrective
- installer
- mcp
- opencode
- protocol
- rollback
origin_task: HARPIA-INSTALL-MCP-RESILIENCE-001
replacement_task: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002
accepted_findings:
- harpia-install-high-001
- harpia-install-high-002
- harpia-install-high-003
- harpia-install-low-001
- harpia-install-medium-001
- harpia-install-medium-002
- harpia-install-medium-003
- harpia-install-medium-004
- harpia-install-medium-005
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
      HARPIA-INSTALL-MCP-RESILIENCE-001. The origin task was archived as
      deprecated with its implementation evidence and deviation report
      preserved. This task contains only the operator-approved findings.
  - type: operator_decision
    date: '2026-12-05'
    summary: >-
      The operator approved one sequential corrective task organized into four
      logical axes. TDD must begin independently at the start of each axis.
      The operator selected qa-engineer and mcp-specialist gates.
  - type: gate_selection
    date: '2026-12-05'
    summary: >-
      The corrective-task select_gates MCP call returned an unable-to-select
      error. The operator's explicit qa-engineer and mcp-specialist selection
      is recorded as manual evidence; no automatic Ollaya gate approval is
      claimed.
  - type: review
    date: '2026-12-05'
    summary: >-
      Corrective implementation, architect verification, reviewer,
      reviewer-2, qa-engineer, and mcp-specialist reports were collected.
      Promotion remains blocked by the consolidated deviations below.
  - type: corrective_cycle
    date: '2026-12-05'
    summary: >-
      The operator authorized an additional correction-only cycle for the
      confirmed remaining health-parser, rollback, protocol-fallback, and
      lifecycle-evidence findings. This task is deprecated and replaced by
      HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002. Its implementation evidence
      and reports remain preserved below.
```

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: The operator requested a final triage, approved correction of
  the confirmed MVP-relevant findings, and authorized the canonical corrective
  development cycle on 2026-12-05 with `qa-engineer` and `mcp-specialist`
  selected as optional gates.
- Origin task: `HARPIA-INSTALL-MCP-RESILIENCE-001`, archived as deprecated at
  `.harpia/tasks/past/2026-12-05-HARPIA-INSTALL-MCP-RESILIENCE-001.md`
- Replacement task: `HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-002`

## Objective

Correct only the confirmed installer and MCP lifecycle defects from the origin
task. The implementation is sequential and test-first:

1. artifact integrity and promotion safety;
2. selected-harness health, registration status, and rollback;
3. OpenCode protocol fallback and diagnostic classification;
4. local compute classification and persistence.

Each axis begins with its own focused failing tests, followed by the smallest
implementation needed to make those tests pass. Tests from earlier axes must
remain green before the next axis starts.

## Context and approved decisions

- `AGENTS.md` requires English maintained content, TDD for behavior changes,
  isolated tests, and exact reporting of verification evidence.
- The origin task documented a real stale-build installation incident in which
  an old `signing.py` was installed beside current modules.
- The origin review confirmed that OpenCode rollback can leave `opencode.json`
  and `opencode.jsonc` inconsistent after a selected-harness health failure.
- The origin review confirmed that exit code alone is insufficient to prove a
  selected `harpia` MCP connection.
- New OpenCode registrations omit `protocol`; an explicit existing `legacy`,
  `auto`, or `2026-07-28` value remains preserved.
- Modern protocol fallback must persist the configuration field through the
  guarded adapter path; it must not pass an unsupported `--protocol` flag to
  `opencode mcp add`.
- Local compute semantics remain:
  - local endpoint with confirmed GPU: `compute_target: gpu`;
  - local endpoint with clean no-GPU result: `compute_target: cpu`;
  - local endpoint with detector failure: `compute_target: unknown`;
  - non-loopback endpoint: `compute_target: remote`, without local probing.
- Remote hardware detection, remote driver installation, remote processing
  control, and new Ollaya APIs remain excluded.
- Selected harness health uses bounded native commands:
  - OpenCode: `opencode mcp list`;
  - Codex: `codex mcp list`;
  - Claude Code: `claude mcp get harpia`.
  Their output must be parsed by adapter-specific fixtures; synthetic tests do
  not constitute real CLI interoperability evidence.

## Correction axes

### Axis A — Artifact integrity and promotion

#### TDD start

Add failing isolated lifecycle tests for:

- a stale generated `build/lib` package beside current source;
- wheel build failure;
- wheel installation failure;
- managed MCP import failure;
- preservation of the old root and registrations after each failure.

The stale fixture must verify the installed managed interpreter imports the
current MCP module, not merely that generated directories are excluded.

#### Implementation

- Keep the clean temporary source copy and wheel build.
- Ensure exactly one wheel is selected.
- Install the wheel before continuation.
- Run the MCP import smoke test before promotion.
- Preserve the previous root on all pre- and post-promotion failures.
- Sanitize and bound new package/continuation diagnostics without exposing
  credentials or raw control characters.

#### Exit criteria

No stale generated module can enter the managed wheel, and each injected
artifact/import failure leaves the prior installation unchanged.

### Axis B — Harness health, registration ownership, and rollback

#### TDD start

Add failing tests for:

- a selected registration with `preserved`, `conflicting`, or `skipped` status;
- a health command returning zero without a connected `harpia` entry;
- ambiguous or failed native health output;
- health failure after promotion with both OpenCode configuration layers;
- exact restoration of the previous managed root, launchers, and every changed
  harness configuration file.

#### Implementation

- Require the selected harness registration to be `completed` and `owned`.
- Add adapter-specific sanitized parsers that confirm the named `harpia`
  connection and expected command/protocol.
- Keep the 30-second bounded health check and one retry boundary.
- Extend the OpenCode snapshot/restore boundary to both `opencode.json` and
  `opencode.jsonc` when present or mutated.
- Verify post-rollback state before reporting failure.
- Preserve unrelated servers and harness settings.

#### Exit criteria

A selected harness cannot silently pass with a missing, conflicting, stale, or
ambiguous Harpia registration, and failed health checks restore all local state.

### Axis C — OpenCode protocol resilience

#### TDD start

Add failing adapter tests for:

- fresh registration without `protocol`;
- preservation of each explicit supported protocol;
- protocol-specific connection failure followed by one modern retry;
- generic process/import/transport failure without retry;
- unsupported CLI flag not being used;
- retention of useful diagnostics across both attempts.

Rename or replace stale tests whose names still claim protocol persistence or
obsolete write-boundary behavior.

#### Implementation

- Keep fresh registration on OpenCode's default negotiation.
- Detect only bounded, known negotiation failures.
- Persist `protocol: 2026-07-28` through the guarded file adapter path when the
  fallback is required.
- Do not add unsupported flags to `opencode mcp add`.
- Re-read and validate the resulting command, type, and optional protocol.

#### Exit criteria

OpenCode works without a pin where supported, retains explicit existing choices,
and uses a valid modern fallback without masking unrelated failures.

### Axis D — Local compute classification

#### TDD start

Add failing tests for:

- local endpoint invoking local probes;
- remote endpoint not invoking any local probe;
- GPU success winning over unrelated vendor-probe failure;
- clean no-GPU result becoming `cpu`;
- detector failure becoming `unknown`;
- all four values surviving continuation and global YAML loading.

#### Implementation

- Preserve NVIDIA, AMD, and Intel inspection-only probes.
- Aggregate vendor results so confirmed GPU detection has priority.
- Distinguish unavailable/no-device results from malformed or failed probes.
- Keep remote classification as metadata only; do not query or control remote
  hardware.
- Persist the resulting `compute_target` through the existing config contract.

#### Exit criteria

The installer classifies only the local host when Ollaya is local, records
`remote` for non-loopback endpoints, and persists reliable local outcomes.

## Scope and non-goals

### Included

- The four correction axes above.
- Regression tests for every accepted finding.
- Existing staging, registration, configuration, and harness adapter boundaries.
- Sanitized, bounded diagnostics for the newly touched subprocess failures.
- Sequential TDD implementation; no parallel file ownership.

### Excluded

- `HARPIA-INSTALL-MEDIUM-006`: offline pip cache policy.
- `HARPIA-INSTALL-LOW-002`: theoretical smoke-test cwd shadowing in the current
  verified `src/` layout.
- `HARPIA-INSTALL-INFO-001`: unrelated missing project fixture.
- `HARPIA-INSTALL-INFO-002`: unused request field API cleanup.
- `HARPIA-INSTALL-INFO-003`: stale internal method name unless renamed as part
  of Axis C without behavioral expansion.
- Remote hardware APIs, remote GPU control, new providers, database changes, and
  unrelated installer or project configuration behavior.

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
- New focused tests under `tests/` only when required by these axes.
- `.harpia/tasks/current.md` and `.harpia/context/**` only for governance or
  final context maintenance.

No other application, catalog, template, or maintained documentation files may
be modified.

## Acceptance criteria

- [ ] Axis A starts with failing tests for stale-build, wheel, install, import,
  and rollback scenarios, then passes with the clean-wheel implementation.
- [ ] A stale generated package cannot affect the installed MCP module.
- [ ] Wheel/import failures occur before promotion and preserve the previous
  root and registrations.
- [ ] Axis B starts with failing selected-status, health-output, and
  multi-layer rollback tests, then passes with adapter-specific verification.
- [ ] Selected harness health requires a completed, owned, correctly connected
  Harpia entry.
- [ ] Failed health restores both OpenCode layers and all prior runtime
  references.
- [ ] Axis C starts with failing protocol-mode and retry tests, then passes
  without using unsupported OpenCode CLI flags.
- [ ] Protocol retry is limited to known negotiation failures and retains
  useful diagnostics.
- [ ] Axis D starts with failing local/remote and vendor aggregation tests, then
  passes with correct `cpu`/`gpu`/`remote`/`unknown` persistence.
- [ ] No remote hardware query or processing control is introduced.
- [ ] All new diagnostics are bounded and sanitized.
- [ ] Unrelated harness servers and settings remain preserved.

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
  temporary source copies, stale generated artifacts, injected subprocess
  failures, both OpenCode configuration layers, and all compute classifications.
- Real Codex/Claude/OpenCode CLI interoperability is not claimed unless those
  CLIs are available in the verification environment.

## Optional gate selection

- `mcp-specialist`: selected by the operator.
- `qa-engineer`: selected by the operator.
- `security-reviewer`: not selected.
- `catalog-curator`: not applicable and not selected.
- The mandatory independent reviewer pair remains separate.
- Automatic `select_gates` classification previously returned an
  unable-to-select result; the selected gates are based on direct operator
  authorization.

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

Not parallelized. The four axes share staging, rollback, registration, and
configuration boundaries. The implementer must complete and verify each TDD
axis before beginning the next.

## Risks and open decisions

- Native Codex and Claude Code commands are not available in the current host;
  synthetic adapter fixtures cannot be presented as real CLI interoperability.
- Harness output formats may vary; parsers must fail closed on ambiguity.
- The original task's two full-suite project-fixture failures remain outside
  this correction.
- The correction must not broaden into concurrency guarantees or a general
  transaction framework.

## Completion evidence

The implementer reported:

- focused axis suites: 20, 11, 21, 30, and 15 tests passed;
- full suite: 493 passed and 2 pre-existing failures;
- Ruff passed;
- mypy passed for 82 source files;
- `git diff --check` passed;
- real Codex, Claude Code, and OpenCode interoperability was not claimed
  because native CLIs were unavailable.

The architect independently ran:

- `uv run pytest -q tests/test_install_mcp_resilience.py` — exit 0; 20 passed;
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_onboarding.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py` — exit 0; 95 passed;
- `uv run ruff check .` — exit 0; all checks passed;
- `uv run mypy` — exit 0; no issues in 82 source files;
- `git diff --check` — exit 0.

Reviewers and gates independently reported:

- `reviewer`: two High, five Medium, one Low, and informational findings;
- `reviewer-2`: two High, seven Medium, three Low, and informational findings;
- `qa-engineer`: one High and four Medium findings;
- `mcp-specialist`: one High and three Medium findings.

The review-family diversity is not fully claimable: `reviewer-2` reported the
`mimo` family, while the other reviewer family was not disclosed.

The full suite result remains:

- `uv run pytest -q` — exit 1; 493 passed, 2 failed.

The two failures are the pre-existing missing `.harpia/project.yml` fixture
failures in `tests/test_project_config.py`; they are outside this corrective
diff and are not claimed as resolved.

## Deviation report and operator disposition

### Critical

None reported.

### High

#### HARPIA-CORR-HIGH-001 — Native health parsers falsely certify Harpia

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/opencode.py:46-65`;
  `codex.py:21-30`; `claude_code.py:24-36`
- **Violated criterion:** Selected health must confirm the correctly connected
  named `harpia` entry and fail closed on ambiguity.
- **Evidence:** Synthetic probes returned healthy for `harpia disconnected`,
  `harpia failed` with another server connected, and JSON with
  `status: broken`; substring matching accepts `connected` inside
  `disconnected` and unrelated positive states.
- **Cause:** Whole-output unanchored keyword matching rather than parsing the
  named entry's own status.
- **Impact:** Installation may promote a disconnected or failed MCP server.
- **Potential solution:** Parse adapter-specific records, reject negative
  states, require one positive `harpia` entry, and validate command/protocol
  when the harness exposes them.
- **Disposition:** Confirmed, open, promotion-blocking.

#### HARPIA-CORR-HIGH-002 — Rollback verification can abort recovery

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/installer.py:851-902`;
  `src/harpia/install/staging.py:415-438`
- **Violated criterion:** Failed health must restore both harness layers and all
  prior runtime references.
- **Evidence:** `_restore_lifecycle_references` verifies harness files before
  restoring external launchers. A verification exception prevents backup-root
  restoration and launcher restoration.
- **Cause:** Verification is interleaved into the restore sequence and can
  short-circuit remaining rollback steps.
- **Impact:** A failed rollback can leave launchers pointing to the discarded
  runtime and the old runtime stranded in backup.
- **Potential solution:** Attempt every restoration first, collect errors,
  restore the old root independently, then verify all final state.
- **Disposition:** Confirmed, open, promotion-blocking.

#### HARPIA-CORR-HIGH-003 — Modern protocol retry is not actually modern

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:205-324`
- **Violated criterion:** Protocol-specific failure must trigger a valid
  `2026-07-28` fallback.
- **Evidence:** Both attempts execute the same `opencode mcp add` arguments;
  the protocol is persisted only after the second attempt succeeds.
- **Cause:** The fallback changes configuration after retry rather than before
  the retry/health verification.
- **Impact:** A persistent negotiation mismatch cannot be corrected by the
  fallback.
- **Potential solution:** Guarded-write the pinned protocol before the fallback
  verification, then re-read and validate all affected layers.
- **Disposition:** Confirmed, open, promotion-blocking.

### Medium

#### HARPIA-CORR-MEDIUM-001 — Dual-layer protocol fallback is incomplete

- **Source:** `mcp-specialist`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:274-324,402-414`
- **Violated criterion:** OpenCode fallback must remain consistent across
  supported configuration layers.
- **Evidence:** Fallback writes only `self.target`; with both layers present,
  the other layer remains unpinned and the subsequent validation reports a
  conflict or missing postcondition.
- **Cause:** Fallback does not update every layer containing the Harpia entry.
- **Impact:** Valid fallback fails or leaves inconsistent local configuration.
- **Potential solution:** Identify every layer containing the entry, update each
  through guarded writes, and validate the resulting set.
- **Disposition:** Confirmed, open.

#### HARPIA-CORR-MEDIUM-002 — Stale-build regression is still incomplete

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_mcp_resilience.py:231-249,414-464`;
  `tests/test_install_real.py:370-394`
- **Violated criterion:** Stale-build test must verify the installed current MCP
  module, not only source-copy filtering.
- **Evidence:** Current test checks excluded directories; it does not build and
  install a wheel with conflicting stale generated modules and import the
  resulting managed package.
- **Cause:** Coverage stops before managed-interpreter verification.
- **Impact:** The original mixed-package incident can regress undetected.
- **Potential solution:** Add an isolated real wheel/install fixture with stale
  generated content and a current-module sentinel.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR-MEDIUM-003 — Dual-layer health rollback lacks lifecycle coverage

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `tests/test_install_mcp_resilience.py:322-343`;
  `tests/test_install_real.py:587-695`
- **Violated criterion:** Health failure must restore both OpenCode layers,
  launchers, and managed root.
- **Evidence:** Tests cover snapshot enumeration and generic registration
  failure, but no post-promotion health-failure scenario with both layers.
- **Cause:** No end-to-end health rollback fixture was added.
- **Impact:** The critical rollback path remains unproven.
- **Potential solution:** Inject selected-harness health failure after promotion
  and assert exact restoration of all prior state.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR-MEDIUM-004 — Installer-level compute routing coverage is missing

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_mcp_resilience.py:30-40,372-411`;
  `src/harpia/install/installer.py:945-961`
- **Violated criterion:** Remote endpoints must skip local probes and all
  compute values must persist through the installer flow.
- **Evidence:** Tests cover pure classification and direct finalization, but
  no sentinel detector proves `Installer.install()` routing for local/remote.
- **Cause:** Missing integration coverage.
- **Impact:** Remote probing or persistence regressions can pass tests.
- **Potential solution:** Add installer-level sentinel-detector tests, including
  failure-before-success vendor ordering and loaded YAML assertions.
- **Disposition:** Confirmed acceptance-coverage gap.

#### HARPIA-CORR-MEDIUM-005 — Health diagnostics lack full credential redaction

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/adapters/harness/base.py:159-164`
- **Violated criterion:** New diagnostics must be bounded and sanitized without
  credentials.
- **Evidence:** Health output redacts URL credentials and controls but preserves
  `Authorization: Bearer ...`, plain tokens, and API-key assignments.
- **Cause:** Health sanitizer is narrower than staging/command sanitizers.
- **Impact:** Native CLI diagnostics can leak credentials.
- **Potential solution:** Share one bounded sanitizer across all subprocess
  diagnostic paths.
- **Disposition:** Confirmed, open.

### Low

#### HARPIA-CORR-LOW-001 — Stale test names and selected-status coverage

- **Source:** `reviewer-2`
- **File and line:** `tests/test_harness_adapters.py` protocol test names;
  `tests/test_install_mcp_resilience.py:278-308`
- **Violated criterion:** Test evidence should accurately describe the current
  contract and cover selected `preserved`, `conflicting`, and `skipped` states.
- **Evidence:** Several names still claim protocol persistence; selected-status
  tests cover only `preserved`.
- **Cause:** Behavior changed without complete test cleanup.
- **Impact:** Minor review/evidence ambiguity.
- **Potential solution:** Rename stale tests and add the two missing status cases.
- **Disposition:** Confirmed, open, non-blocking.

#### HARPIA-CORR-LOW-002 — No-device exit semantics remain ambiguous

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/installer.py:352-427`
- **Violated criterion:** None conclusively; the distinction between clean
  no-device output and tool failure is not established for all vendor tools.
- **Evidence:** Nonzero vendor exits become `unknown`, even when a tool may use
  that code for “no devices found”.
- **Cause:** Vendor-specific exit contracts are not verified in this
  environment.
- **Impact:** Conservative `unknown` instead of `cpu`.
- **Potential solution:** Add vendor-specific no-device fixtures only after
  confirming tool contracts.
- **Disposition:** Pending decision; not promotion-blocking for the MVP.

### Informational

#### HARPIA-CORR-INFO-001 — Full suite remains environment-blocked

- **Source:** architect and all reviewers
- **File and line:** `tests/test_project_config.py:23,85`
- **Violated criterion:** None in this correction.
- **Evidence:** 493 passed, 2 failed because `.harpia/project.yml` is absent.
- **Cause:** Pre-existing fixture/environment state.
- **Impact:** Full-suite green status cannot be claimed.
- **Disposition:** Environment-blocked and out of scope.

#### HARPIA-CORR-INFO-002 — Real native CLI interoperability is unverified

- **Source:** all reviewers/gates
- **File and line:** environment limitation
- **Violated criterion:** None; task explicitly records this limitation.
- **Evidence:** Codex and Claude Code are unavailable; OpenCode success output
  was not captured independently because of a service-port conflict.
- **Impact:** Synthetic parser tests are not real CLI interoperability evidence.
- **Disposition:** Environment-blocked, not a code defect.

#### HARPIA-CORR-INFO-003 — Per-axis TDD order is not reconstructable

- **Source:** `reviewer-2`
- **File and line:** `.harpia/tasks/current.md:362-367`
- **Violated criterion:** Task requested TDD at the beginning of each axis.
- **Evidence:** Final repository state does not prove the historical order of
  failing and passing tests; completion evidence is not yet populated.
- **Cause:** Implementer report did not record per-axis TDD commands/evidence.
- **Impact:** Process evidence is incomplete.
- **Disposition:** Open evidence gap; record actual evidence if available, but
  do not invent it.

#### HARPIA-CORR-INFO-004 — Prior whitelist finding is rejected

- **Source:** `reviewer`
- **File and line:** `src/harpia/install/registration.py`
- **Violated criterion:** None.
- **Evidence:** `registration.py` is explicitly present in the corrective
  task whitelist at `.harpia/tasks/current.md:260-263`.
- **Cause:** Review report used an outdated scope snapshot.
- **Impact:** None.
- **Disposition:** Rejected observation.
