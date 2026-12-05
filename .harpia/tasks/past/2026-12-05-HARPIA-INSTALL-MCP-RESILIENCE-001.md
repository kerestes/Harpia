---
signature_version: 2
task_id: HARPIA-INSTALL-MCP-RESILIENCE-001
kind: standard
status: deprecated
date: '2026-12-05'
module: Installer and harness MCP registration
objective: Harden Harpia installation packaging, local/remote compute metadata, and
  resilient OpenCode MCP registration
scope_summary: Build clean-wheel installation, pre-promotion MCP import validation,
  local GPU detection with remote endpoint classification, adaptive OpenCode protocol
  verification, and regression coverage.
keywords:
- gpu
- installer
- mcp
- ollaya
- opencode
- packaging
- staging
origin_task: null
replacement_task: HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
  - type: operator_override
    date: '2026-12-05'
    summary: >-
      The operator explicitly authorized deletion of the unrelated active
      HARPIA-HARNESS-CONTAINER-INTEGRATION-001 current task to unblock this
      cycle. The prior task was not archived or promoted; its deletion is a
      governance override and is not evidence of completion.
    skipped:
      - archival of the prior active task
  - type: gate_selection
    date: '2026-12-05'
    summary: >-
      The operator explicitly selected qa-engineer and mcp-specialist. The
      select_gates MCP call returned an unable-to-select error, so no automatic
      Ollaya gate classification is claimed; the gates remain selected by
      direct operator decision.
  - type: review
    date: '2026-12-05'
    summary: >-
      Implementation, architect verification, reviewer, reviewer-2, qa-engineer,
      and mcp-specialist reports were collected. Promotion is blocked pending
      operator disposition of the consolidated deviations below.
  - type: corrective_cycle
    date: '2026-12-05'
    summary: >-
      The operator approved a correction-only cycle for the triaged findings.
      This task is deprecated and replaced by
      HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001. The original implementation,
      evidence, reviews, and deviations remain preserved below.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on
  2026-12-05 with the approved installation, compute-target, and MCP-protocol
  evolution plan, then selected `qa-engineer` and `mcp-specialist` as optional
  gates.
- Origin task: none
- Replacement task: `HARPIA-INSTALL-MCP-RESILIENCE-001-CORR-001`
- Governance override: The operator explicitly authorized deletion of the
  unrelated active `.harpia/tasks/current.md` record before this task was
  created. No archive was created.

## Objective

Prevent stale package build artifacts from entering managed Harpia installations,
reject broken MCP packages before staging promotion, classify compute metadata
according to local versus remote Ollaya placement without remote hardware control,
and make OpenCode MCP registration resilient across protocol modes while preserving
explicit existing protocol choices.

## Context and approved decisions

- `AGENTS.md` requires English maintained content, TDD for behavior changes, and
  isolated tests that do not use real user or project state.
- `.harpia/context/current_state.md`, `architecture.md`, `modules.md`,
  `decisions.md`, and `observability.md` describe the installer lifecycle,
  harness adapters, and logging boundaries.
- The prior incident showed that `pip install .` reused stale generated build
  content, installing an old `harpia.tasks.signing` beside current modules.
- The installer must build from a clean temporary source copy, install a newly
  built wheel, and run an MCP import smoke test before staging promotion.
- `compute_target` is reinterpreted as:
  - `cpu`: local Ollaya with no usable local GPU detected;
  - `gpu`: local Ollaya with a local GPU detected;
  - `remote`: Ollaya endpoint is not loopback; no local hardware probe runs;
  - `unknown`: local hardware detection failed.
- Loopback means `localhost` or `127.0.0.1`. Remote Ollaya hardware is not
  queried or controlled by this task.
- Local detection covers NVIDIA, AMD, and Intel probes when their existing
  inspection tools are available. No driver installation is allowed.
- New OpenCode registrations omit `protocol` initially and use the OpenCode
  default negotiation. An explicit existing `legacy`, `auto`, or `2026-07-28`
  protocol value is preserved.
- A known protocol-negotiation failure may retry with pinned `2026-07-28`.
  Import, module, process, and generic transport failures must not be masked as
  protocol failures.
- A selected harness must pass its adapter-specific health verification or the
  installation must fail and roll back. The planned native checks are:
  - OpenCode: `opencode mcp list`;
  - Codex: `codex mcp list`;
  - Claude Code: `claude mcp get harpia`.
  These commands must be treated as harness adapters, not assumed universal
  behavior; unavailable selected CLIs are failures, not successful verification.
- Harness health checks use a bounded 30-second timeout and one controlled retry
  after configuration reload where the harness supports reload. The exact
  command output is sanitized before any user-facing diagnostic.
- The MCP server itself must also pass the generic import smoke test before any
  harness registration or promotion.

## Scope and non-goals

### Included

- Clean temporary source-copy and wheel build in `StagingLifecycle`.
- Wheel installation into the staging virtual environment with dependency
  resolution and no reuse of checkout build artifacts.
- Managed-interpreter MCP import smoke test before staging promotion.
- Rollback tests for wheel, import, continuation, registration, and health-check
  failures.
- Local compute detection for NVIDIA, AMD, and Intel inspection tools.
- Loopback classification and `cpu`/`gpu`/`remote`/`unknown` configuration values.
- OpenCode registration without a default protocol pin, explicit-protocol
  preservation, protocol-specific retry, timeout-bounded health verification, and
  postcondition validation.
- Adapter-specific health verification contracts for OpenCode, Codex, and Claude
  Code using only the listed native commands.
- Focused regression and isolated lifecycle tests.

### Excluded

- Remote GPU or CPU detection, remote driver installation, or remote processing
  control.
- Any Ollaya API extension for hardware capabilities or compute routing.
- Providers other than Ollaya or API-key-based provider support.
- Database, model-selection policy redesign, or model capability thresholds.
- Shell startup-file changes, arbitrary filesystem cleanup, or service upgrades.
- Inventing fallback commands for harnesses not exposing the approved native
  verification commands.
- Changes to application behavior outside installer, configuration, staging, and
  harness registration boundaries.

## Permitted files

- `src/harpia/install/staging.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/contracts.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/config/global_config.py`
- `src/harpia/adapters/harness/base.py`
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/adapters/harness/codex.py`
- `src/harpia/adapters/harness/claude_code.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_onboarding.py`
- `tests/test_project_config.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- New focused tests under `tests/` only when required by the included behavior.
- `.harpia/tasks/current.md` and `.harpia/context/**` only for governance or
  final context maintenance.

No other application, catalog, template, or maintained documentation files may
be modified.

## Acceptance criteria

- [ ] Staging builds from a clean temporary source copy and does not reuse
  `build/`, `dist/`, `*.egg-info`, or `.venv` contents from the checkout.
- [ ] The newly built wheel is installed into the staging environment before
  continuation or harness registration.
- [ ] The managed MCP import smoke test runs before promotion and prevents
  promotion on import failure.
- [ ] A stale-build regression test reproduces the former mixed-package
  condition and verifies a current, importable installed server.
- [ ] Import, wheel, continuation, registration, and health-check failures
  preserve the previous managed installation and registrations according to the
  existing rollback boundary.
- [ ] Local loopback Ollaya runs the local detector; non-loopback Ollaya skips
  local detection and persists `compute_target: remote`.
- [ ] Successful local no-GPU detection persists `compute_target: cpu`;
  detector failure persists `compute_target: unknown`; detected local GPU
  persists `compute_target: gpu`.
- [ ] NVIDIA, AMD, and Intel detector paths are independently tested with
  synthetic command results and never install drivers.
- [ ] New OpenCode registration omits `protocol`, preserves explicit existing
  protocol values, and validates the stored command/type.
- [ ] Only protocol-specific connection failures trigger one modern-protocol
  retry; import and generic process failures remain their original diagnostics.
- [ ] Selected OpenCode, Codex, and Claude Code registrations each use their
  approved native health command with a bounded timeout and fail closed when
  verification cannot complete.
- [ ] A failed selected-harness health check rolls back the installation and
  external registrations.
- [ ] Unrelated harness configuration and non-Harpia servers remain preserved.
- [ ] Diagnostics contain no credentials, authorization headers, model prompts,
  or raw sensitive payloads.

## Verification

- `uv run pytest -q tests/test_install_real.py`
- `uv run pytest -q tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_install_onboarding.py`
- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- Isolated real lifecycle verification using synthetic HOME/XDG roots and a
  temporary repository copy, including stale-build, import-failure, rollback,
  local/remote compute, and protocol/health-check scenarios.
- No real user home, OpenCode global state, credentials, or remote harness
  installation may be used as test fixtures or mutable state.

## Optional gate selection

- `qa-engineer`: selected by the operator.
- `mcp-specialist`: selected by the operator.
- `security-reviewer`: not selected.
- `catalog-curator`: not applicable and not selected.
- The mandatory independent reviewer pair remains separate from optional gates.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated and each reviewer must inspect the current repository, task, diff,
  acceptance criteria, and fresh verification evidence.
- Optional gates selected: `qa-engineer`, `mcp-specialist`.
- Gate selection evidence: direct operator selection; automatic `select_gates`
  returned an unable-to-select error and was not treated as approval evidence.
- Context reviewer: required after implementation, verification, reviews, and
  operator disposition, before promotion.
- Review-family diversity must be disclosed if distinct model families are not
  available.

## Worktree plan

Not parallelized. The implementation and all selected gates share the installer
and harness adapter boundaries; one implementer owns the permitted files.

## Risks and open decisions

- Codex and Claude Code are unavailable in the current host environment. Their
  native health commands must be exercised through isolated fixtures or an
  explicitly available test environment; no success may be claimed from
  configuration parsing alone.
- Native CLI output may change across harness versions. Parsers must fail closed
  and preserve sanitized diagnostics.
- Temporary source copying must preserve current uncommitted source while
  excluding only generated build artifacts.
- The 30-second health timeout and one retry are task-scoped operational choices;
  they are not a general project-wide model or resource threshold.
- Existing accepted OpenCode multi-layer rollback limitations remain outside
  this task unless directly exercised by the new health-check path.

## Completion evidence

The implementer reported:

- focused installer/MCP tests: 103 passed;
- full suite: 481 passed and 2 pre-existing failures;
- Ruff passed;
- mypy passed for 82 source files;
- `git diff --check` passed.

The architect independently ran:

- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_onboarding.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py` — exit 0; 95 passed;
- `uv run pytest -q` — exit 1; 482 passed, 2 failed;
- `uv run ruff check .` — exit 0; all checks passed;
- `uv run mypy` — exit 0; no issues in 82 source files;
- `git diff --check` — exit 0.

The two full-suite failures are pre-existing environment/fixture failures:

- `tests/test_project_config.py::test_repository_project_config_loads`;
- `tests/test_project_config.py::test_find_project_root_walks_to_project_marker`.

Both require the absent `.harpia/project.yml`, which is not part of this diff.
The full suite is therefore not green and is not claimed as passed.

Independent review evidence:

- `reviewer` reported five Medium promotion-blocking findings;
- `reviewer-2` reported one High, six Medium/Low findings, and informational
  observations; its model family was `mimo`, while the other reviewer family
  was not disclosed, so full reviewer-family diversity is not claimed;
- `qa-engineer` reported one High, one Medium, and one Low finding;
- `mcp-specialist` reported two High and one Medium finding.

All reviewers and selected gates inspected the current task, repository, diff,
acceptance criteria, and fresh verification evidence independently. No reviewer
or gate edited application files.

## Corrective-cycle disposition

The operator approved correction scope for:

- `HARPIA-INSTALL-HIGH-001`
- `HARPIA-INSTALL-HIGH-002`
- `HARPIA-INSTALL-HIGH-003`
- `HARPIA-INSTALL-MEDIUM-001`
- `HARPIA-INSTALL-MEDIUM-002`
- `HARPIA-INSTALL-MEDIUM-003`
- `HARPIA-INSTALL-MEDIUM-004`
- `HARPIA-INSTALL-MEDIUM-005`
- `HARPIA-INSTALL-LOW-001`

The following observations remain outside the corrective scope as accepted or
deferred MVP residuals and are not claims of correction:

- `HARPIA-INSTALL-MEDIUM-006` — offline cache policy;
- `HARPIA-INSTALL-LOW-002` — source-copy smoke-test working directory;
- `HARPIA-INSTALL-INFO-001` — pre-existing missing project fixture;
- `HARPIA-INSTALL-INFO-002` — unused request field;
- `HARPIA-INSTALL-INFO-003` — stale internal method name.

The replacement task is correction-only and must not broaden into remote
hardware control, new Ollaya APIs, or unrelated project-fixture repair.

## Deviation report and operator disposition

### Critical

None reported.

### High

#### HARPIA-INSTALL-HIGH-001 — OpenCode layered rollback is incomplete

- **Source:** `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/install/installer.py:821-845`;
  `src/harpia/install/registration.py:99-110`;
  `src/harpia/adapters/harness/opencode.py:102-158`
- **Violated criterion:** A failed selected-harness health check must roll back
  the installation and all external registrations.
- **Evidence:** In an isolated case with both `opencode.json` and
  `opencode.jsonc`, rollback restored the selected `opencode.json` layer but
  left `opencode.jsonc` pointing to the discarded managed runtime.
- **Cause:** The installer snapshot uses only `OpenCodeAdapter.target`; the
  adapter can mutate both configuration layers.
- **Impact:** A failed installation can leave a stale Harpia registration
  referring to a removed runtime.
- **Potential solution:** Add adapter-level transactional snapshots covering
  every OpenCode layer, restore all layers, and verify post-rollback contents.
- **Disposition:** Confirmed, open, promotion-blocking.

#### HARPIA-INSTALL-HIGH-002 — Selected-harness health can report false success

- **Source:** `mcp-specialist`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/base.py:95-127`;
  `src/harpia/install/registration.py:80-87`;
  `src/harpia/install/staging.py:70-127`
- **Violated criterion:** A selected harness must pass adapter-specific health
  verification and fail closed when verification cannot complete.
- **Evidence:** `verify_health` checks only process exit code and discards
  output. `opencode mcp list` or `codex mcp list` can exit 0 without proving
  that `harpia` is connected. `preserved` and `skipped` registration outcomes
  are also allowed through the selected-harness path.
- **Cause:** No harness-specific output parser or required completed/owned
  registration postcondition was implemented.
- **Impact:** Installation can complete without a valid selected Harpia
  registration.
- **Potential solution:** Require selected registration status `completed` and
  `owned`, parse sanitized native health output for the named `harpia` entry,
  and fail closed on ambiguity.
- **Disposition:** Confirmed, open, promotion-blocking.

#### HARPIA-INSTALL-HIGH-003 — Modern protocol retry uses an unsupported CLI flag

- **Source:** Architect verification
- **File and line:** `src/harpia/adapters/harness/opencode.py:197-224`
- **Violated criterion:** Protocol-specific failure must retry successfully with
  the pinned modern protocol when required.
- **Evidence:** The retry invokes `opencode mcp add ... --protocol
  2026-07-28 ...`; local OpenCode `v2.3.0` output from `opencode mcp add
  --help` exposes no `--protocol` flag.
- **Cause:** The implementation assumes protocol can be supplied as an
  `mcp add` CLI option instead of persisting the documented config field.
- **Impact:** The required modern fallback cannot work on the verified
  OpenCode version and may replace the useful protocol diagnostic with a CLI
  argument error.
- **Potential solution:** Register the command using supported CLI arguments,
  then write/verify the protocol field through the adapter's guarded config
  persistence path; health-check the resulting connection.
- **Disposition:** Confirmed, open, promotion-blocking.

### Medium

#### HARPIA-INSTALL-MEDIUM-001 — Required stale-build and failure rollback regressions are missing

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_mcp_resilience.py:155-171`;
  `src/harpia/install/staging.py:187-191,292-344`
- **Violated criterion:** The stale mixed-package incident and wheel,
  installation, import, and selected-health rollback paths require committed
  regression coverage.
- **Evidence:** The new test only checks generated-directory exclusion. No
  lifecycle test builds a stale mixed package, fails wheel/install/import, or
  fails health after promotion while asserting restoration of all prior state.
- **Cause:** Coverage stops at helper/unit level.
- **Impact:** The incident and rollback defects can regress undetected.
- **Potential solution:** Add isolated real-wheel mixed-package coverage and
  parametrized lifecycle failure tests for wheel build, wheel install, import
  smoke, and health verification.
- **Disposition:** Confirmed, open, promotion-blocking acceptance gap.

#### HARPIA-INSTALL-MEDIUM-002 — A valid GPU can be downgraded to unknown

- **Source:** `reviewer`
- **File and line:** `src/harpia/install/installer.py:413-438`
- **Violated criterion:** A detected local GPU must persist `compute_target: gpu`.
- **Evidence:** `LocalGpuDetector` returns failure if any vendor probe fails,
  even when another probe reports an available GPU.
- **Cause:** Failure aggregation happens before successful-device selection.
- **Impact:** A valid NVIDIA, AMD, or Intel GPU can be classified as unknown
  because an unrelated probe failed.
- **Potential solution:** Return a confirmed detected GPU before applying
  unrelated probe failures; use unknown only when no GPU was detected and
  detection could not complete.
- **Disposition:** Confirmed, open.

#### HARPIA-INSTALL-MEDIUM-003 — Compute classification lacks integration/persistence coverage

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `tests/test_install_mcp_resilience.py:25-70`;
  `src/harpia/install/installer.py:598-610`;
  `src/harpia/install/finalization.py:82-106`
- **Violated criterion:** Remote endpoints must skip local detection and
  `cpu`/`gpu`/`remote`/`unknown` values must persist to global configuration.
- **Evidence:** Tests cover only pure `compute_target()` classification; they do
  not assert detector non-invocation for remote endpoints or YAML persistence
  for all values.
- **Cause:** No installer-level and config round-trip tests were added.
- **Impact:** Endpoint routing and persistence regressions can pass.
- **Potential solution:** Add sentinel-detector installer tests and global-config
  round-trip tests for all four values.
- **Disposition:** Confirmed, open.

#### HARPIA-INSTALL-MEDIUM-004 — Protocol retry heuristic is too broad

- **Source:** `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:197-225,529-535`
- **Violated criterion:** Generic process and transport failures must not be
  classified as protocol failures.
- **Evidence:** Any output containing `protocol negotiation`, `unsupported
  protocol`, or `protocol version` triggers the second registration attempt,
  including generic transport text.
- **Cause:** Unanchored substring matching.
- **Impact:** Unnecessary retries and loss of the original diagnostic.
- **Potential solution:** Match a bounded set of known OpenCode negotiation
  diagnostics and retain both attempt outcomes.
- **Disposition:** Confirmed, open.

#### HARPIA-INSTALL-MEDIUM-005 — New subprocess diagnostics are not sanitized

- **Source:** `mcp-specialist`, `reviewer-2`
- **File and line:** `src/harpia/install/staging.py:44,194-200`
- **Violated criterion:** Diagnostics must not expose credentials, authorization
  headers, prompts, raw sensitive payloads, or unsafe terminal control data.
- **Evidence:** Raw child stdout/stderr is interpolated into
  `RealInstallError`; package output can contain credential-bearing index URLs
  or terminal control bytes.
- **Cause:** `_terminal_safe_text` is not applied to package and continuation
  failure details.
- **Impact:** Sensitive or unsafe subprocess diagnostics may reach the user.
- **Potential solution:** Bound and sanitize output, redact credentials in URLs,
  and expose only categorized failure details plus safe excerpts.
- **Disposition:** Confirmed, open.

#### HARPIA-INSTALL-MEDIUM-006 — Wheel cache policy may break offline reinstall

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/staging.py:299-333`
- **Violated criterion:** None directly; compatibility risk for the approved
  installation lifecycle.
- **Evidence:** `--no-cache-dir` is used for wheel build and install, removing
  warm-cache support while the clean source copy already prevents stale
  checkout artifacts.
- **Cause:** Cache disabling was used as an additional stale-build safeguard.
- **Impact:** Offline or air-gapped reinstalls may fail unnecessarily.
- **Potential solution:** Keep the clean source isolation and remove
  `--no-cache-dir` where cache reuse is safe, or explicitly accept the
  connectivity requirement.
- **Disposition:** Pending operator decision.

### Low

#### HARPIA-INSTALL-LOW-001 — Test names and one concurrency test are stale

- **Source:** `reviewer-2`
- **File and line:** `tests/test_harness_adapters.py:215,263,453-460,745-796`;
  `tests/test_mcp_runtime_corrections.py:445`
- **Violated criterion:** None directly; test evidence must accurately describe
  the current contract.
- **Evidence:** Names still claim protocol persistence or write-boundary
  detection while assertions now expect no protocol write or no boundary read.
- **Cause:** Tests were edited without renaming/replacing obsolete assertions.
- **Impact:** Reviewers may overestimate concurrency/protocol coverage.
- **Potential solution:** Rename tests and rewrite/remove vacuous assertions.
- **Disposition:** Confirmed, open, non-blocking but should be corrected.

#### HARPIA-INSTALL-LOW-002 — Import smoke working directory can shadow the wheel

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/staging.py:335-344`
- **Violated criterion:** Import smoke should validate the installed wheel.
- **Evidence:** The smoke command runs with the clean source copy as cwd, which
  is first on `sys.path`; a top-level `harpia/` directory could shadow the
  installed wheel.
- **Cause:** Smoke cwd is the source copy.
- **Impact:** A future source layout could produce a false-positive import.
- **Potential solution:** Run the smoke test from the staging root or another
  directory outside the source copy.
- **Disposition:** Confirmed hardening gap, open.

### Informational

#### HARPIA-INSTALL-INFO-001 — Full suite remains red for a pre-existing fixture

- **Source:** Architect and all reviewers
- **File and line:** `tests/test_project_config.py:23,85`
- **Violated criterion:** The declared full-suite command must have its exact
  result recorded.
- **Evidence:** `uv run pytest -q` returned 482 passed and 2 failures because
  `.harpia/project.yml` is absent and untracked.
- **Cause:** Pre-existing repository fixture/environment state.
- **Impact:** Full-suite green status cannot be claimed.
- **Potential solution:** Restore or fixture-isolate the project marker in a
  separate approved task.
- **Disposition:** Environment-blocked and out of scope; not evidence against
  this diff.

#### HARPIA-INSTALL-INFO-002 — Dead compute-target request field

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/contracts.py:132`;
  `src/harpia/install/installer.py:930-946`
- **Violated criterion:** None directly.
- **Evidence:** `InstallRequest.compute_target` is accepted but ignored after
  automatic classification.
- **Cause:** The interactive override was removed without removing/deprecating
  the input field.
- **Impact:** Callers may believe their requested target is honored.
- **Potential solution:** Remove the field or document/deprecate it in a
  separate contract change.
- **Disposition:** Informational, open.

#### HARPIA-INSTALL-INFO-003 — Stale internal method name

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/opencode.py:312-391`
- **Violated criterion:** None directly.
- **Evidence:** `_persist_and_verify_protocol` no longer persists a protocol and
  only verifies the stored definition.
- **Cause:** Method name was not updated after behavior changed.
- **Impact:** Minor maintainability confusion.
- **Potential solution:** Rename in a correction cycle.
- **Disposition:** Informational, open.
