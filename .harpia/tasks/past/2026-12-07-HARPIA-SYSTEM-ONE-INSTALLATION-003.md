---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-INSTALLATION-003
kind: standard
status: promoted
date: '2026-12-07'
module: install
objective: Allow Harpia installation to complete with explicit provider none and no
  Ollaya interaction.
scope_summary: Add validated provider mode across installer onboarding, continuation,
  finalization, and dry-run planning while preserving existing Ollaya behavior.
keywords:
- continuation
- dry-run
- installer
- ollaya
- provider-none
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented and verified explicit no-decider installer mode; operator
  approved promotion with the Low archive-scope finding accepted as a non-blocking
  residual.
verification_summary: 153 focused installer tests passed; Ruff, mypy (15 source files),
  and diff checks passed; reviewer-2 and QA found no defects; reviewer Low archive-scope
  finding accepted; advisory analysis required human review; final context handoff
  completed.
source_path: .harpia/tasks/current.md
---

# Task: Installation without System One

## Lifecycle events

```yaml
events:
- type: operator-authorization
  date: '2026-12-07'
  summary: >-
    The operator authorized launching the canonical cycle for planned Task 003
    after the architect presented the implementation plan and final
    open-question analysis. The operator approved the suggested prompt wording
    and stated that option ordering is immaterial.
- type: operator-gate-selection
  date: '2026-12-07'
  summary: >-
    The operator requested qa-engineer as the only optional gate. This direct
    gate instruction is recorded and will be respected alongside the required
    selector outcome; any selector limitation or conflict will be recorded
    without presenting a manual choice as selector evidence.
- type: manual-gate-selection
  date: '2026-12-07'
  summary: >-
    Harpia MCP select_gates was called with all five registered optional gates
    and this repository directory, but returned "Unable to select gates for the
    supplied project" without structured answers. Following the operator's
    explicit instruction, qa-engineer is the sole optional gate selected
    manually. This is not a selector result.
- type: operator-approval
  date: '2026-12-07'
  summary: >-
    After receiving the consolidated reports, the operator approved promotion.
    The operator stated that the untracked Task 002 archive is not a problem.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    The operator explicitly authorized retaining
    .harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-DECIDER-002.md and approved
    promotion despite the Low whitelist finding. The override is limited to this
    archive and does not describe the finding as corrected.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    The operator's explicit instruction to promote this task authorizes the
    promotion-only status and evidence-pointer updates in its future card and
    future-task index, in addition to archiving this task record. No application
    scope is expanded.
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator explicitly authorized the canonical development cycle on 2026-12-07.
- Origin task: none
- Replacement task: none
- The previous promoted Task 002 record was preserved as `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-DECIDER-002.md`.

## Objective

Allow the Harpia installer to complete without installing, discovering,
verifying, or configuring Ollaya, while preserving the existing local and remote
Ollaya installation behavior.

## Context and approved decisions

- Planned Tasks 001 and 002 are promoted; their configuration and decider
  contracts are prerequisites and must not be changed by this task.
- Global configuration already accepts `provider: none` only with null endpoint
  and model; the central decider factory avoids constructing an Ollaya client
  for that state.
- The installer currently requires Ollaya onboarding, serializes required
  endpoint/model fields in `ContinuationState`, and finalizes configuration as
  `provider: ollaya`.
- The operator approved this installer choice text: `Install without System One
  (no decider)`. Its option ordering is immaterial.
- `InstallerFlow.plan()` produces the gateway-backed dry-run plan whose
  verification is currently mandatory. The shell `install.sh --dry-run` is a
  separate network-free presentation path; this task changes the typed plan
  representation, not that separate CLI path.
- Relevant context: `.harpia/context/index.md`, `current_state.md`,
  `architecture.md`, `modules.md`, `decisions.md`, and `observability.md`.

## Scope and non-goals

### Included

- Add an explicit provider mode to `InstallRequest`; do not infer `none` from a
  null endpoint.
- Carry the explicit provider, nullable endpoint, and nullable model across
  `ContinuationState`, with closed validation:
  - Ollaya requires endpoint and model.
  - `none` requires null endpoint and model and `compute_target == unknown`.
- Add the approved no-decider onboarding choice and ensure the disabled branch
  skips Ollaya commands and HTTP calls, model download/load, and GPU detection
  used only for model recommendation.
- Persist `provider: none` for the disabled branch while keeping staging,
  launchers, harness registration, MCP registration, and continuation artifact
  validation operational.
- Represent the disabled branch explicitly in `InstallerFlow` dry-run request
  and plan without requiring Ollaya verification.
- Preserve current local and remote Ollaya behavior, including
  `http://172.18.144.1:11435`.

### Excluded

- Jev provider selection, keyring/credential storage, and changes to the Ollaya
  protocol.
- Removing or changing the native Ollaya gateway.
- Changes to the separate shell `install.sh --dry-run` CLI presentation.
- Changes to global configuration schema or decider behavior established by
  Tasks 001 and 002.

## Permitted files

- `src/harpia/install/contracts.py`
- `src/harpia/install/onboarding.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/install/finalization.py`
- `src/harpia/install/flow.py`
- Relevant tests among:
  - `tests/test_install_onboarding.py`
  - `tests/test_install_flow.py`
  - `tests/test_install_lifecycle_stage1_stage2.py`
  - `tests/test_install_real.py`
  - `tests/test_install_mcp_resilience.py`
- `.harpia/tasks/current.md` for this task record only.

`src/harpia/install/continuation.py`, `src/harpia/install/cli.py`, all other
application files, and project context are not permitted unless the operator
approves a scoped task change.

## Acceptance criteria

- [x] Choosing `Install without System One (no decider)` completes an isolated
  installation.
- [x] Disabled mode does not execute `ollaya --version` or other Ollaya
  commands, contact any Ollaya HTTP endpoint, download/load a model, or run
  recommendation-only GPU probes.
- [x] Disabled mode carries a closed, explicit continuation state with null
  endpoint/model and `compute_target == unknown`; malformed provider/state
  combinations are rejected.
- [x] Final configuration contains explicit `provider: none` with null
  endpoint/model and unknown compute target.
- [x] Continuation accepts disabled state and still validates required install
  artifacts and harness registration.
- [x] The disabled mode is represented explicitly in the typed installer
  dry-run plan without Ollaya verification.
- [x] Existing Ollaya local and remote installer scenarios remain unchanged,
  including the specified remote endpoint.

## Verification

```bash
.venv/bin/python -m pytest -q \
  tests/test_install_onboarding.py \
  tests/test_install_flow.py \
  tests/test_install_lifecycle_stage1_stage2.py \
  tests/test_install_real.py \
  tests/test_install_mcp_resilience.py
.venv/bin/python -m ruff check src/harpia/install tests
.venv/bin/python -m mypy src/harpia/install
git diff --check
```

Every declared test command is a hard gate. Record exact commands, exit codes,
warnings, and limitations; do not start review or promotion if a declared test
fails. No full-suite or live Ollaya verification is declared.

## Optional gate selection

- Operator-requested optional gate: `qa-engineer` only.
- Selector status: unavailable/error; manual handling required.
- Available registered gates to pass to `select_gates`:
  `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer`.
- Harpia MCP `select_gates` result: error, "Unable to select gates for the
  supplied project"; no gate answers were returned.
- Ollaya gate answers: unavailable; selector returned no answers.
- Suggested gates: `qa-engineer` by explicit operator instruction only.
- Operator confirmation for unclear results: not applicable; the operator
  explicitly requested QA only.
- Manual selection is QA-only and is not represented as selector evidence.
- The independent reviewer pair and final context-reviewer remain separate.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: not run
- Finding-analysis limitations: none known before review
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gate requested by operator: `qa-engineer` only.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Registered source and permission profiles were checked in
  `libraries/agents/registry.yml`: backend-developer is delegated
  implementation; reviewer, reviewer-2, and QA are read-only review roles.
- No local `.opencode/agents/` materialization is present. The roles are
  registered in the project source and exposed in the available subagent
  hierarchy; model assignments are not exposed, so model-family diversity
  cannot be claimed without further evidence.

## Worktree plan

Not parallelized. One implementer owns the overlapping installer contract,
onboarding, continuation-state, finalization, dry-run, and test changes.
Reviewers and QA inspect read-only. No worktree creation is authorized or
needed.

## Risks and open decisions

- No unresolved planning decision remains: the exact onboarding option text is
  approved, its order is immaterial, and the typed gateway-backed
  `InstallerFlow` plan is the dry-run target.
- Existing tests may encode endpoint/model as mandatory continuation fields;
  update only affected installer tests while preserving strict validation for
  both provider modes.
- The Ollaya-disabled path must not accidentally bypass required staging,
  launcher, registration, or continuation artifact checks.
- Do not broaden to Task 004 provider-neutral runtime work, credentials, Jev,
  the native gateway, or the separate shell dry-run CLI.

## Completion evidence

- Implementer report: changes are limited to the permitted installer modules
  and relevant test files. Reported TDD RED/GREEN/REFACTOR; the report did not
  include exact RED/REFACTOR command strings, so those phases are implementer-
  reported and not independently reproducible from the provided report.
- Fresh architect verification after implementation:
  - `.venv/bin/python -m pytest -q tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_install_mcp_resilience.py`
    — exit 0; 153 passed in 84.13s.
  - `.venv/bin/python -m ruff check src/harpia/install tests`
    — exit 0; all checks passed.
  - `.venv/bin/python -m mypy src/harpia/install`
    — exit 0; no issues in 15 source files.
- `git diff --check` — exit 0.
- Fresh repository inspection found modified application/test paths within the
  task whitelist. It also found the untracked Task 002 archive described in
  finding HARPIA-SYSTEM-ONE-INSTALLATION-003-LOW-001 below; this path is outside
  the task whitelist and its disposition is pending.
- Live Ollaya/network verification and the full test suite were not run; neither
  is declared by this task.
- Warnings: none from the four fresh verification commands.
- Final context-reviewer handoff completed. It updated only
  `.harpia/context/architecture.md`, `current_state.md`, `decisions.md`, and
  `modules.md`; no new context document or index change was warranted.
- Architect reviewed the context-only diff against implementation, tests,
  approved decisions, and the task. The facts about provider selection,
  disabled-mode side effects, continuation/configuration, dry-run, and preserved
  Ollaya behavior match verified code and tests. The context diff check passed.

## Deviation report and operator disposition

### Ordered findings

#### HARPIA-SYSTEM-ONE-INSTALLATION-003-LOW-001

- Severity: Low
- Source: `reviewer`
- File and line: `.harpia/tasks/current.md:120-138`; untracked artifact
  `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-DECIDER-002.md:1-28`
- Violated criterion: permitted-files whitelist; only the current task file is
  authorized for task-record changes in this cycle.
- Evidence: `git status --short` shows the archived Task 002 record as
  untracked. The active task whitelist explicitly permits
  `.harpia/tasks/current.md` only for task records.
- Cause: the architect archived the previously promoted current task while
  preparing the new task.
- Impact: an additional task-history artifact is included outside the approved
  task scope.
- Potential solution: obtain explicit operator scope approval for retaining this
  archive in the task deliverable, or direct a separately authorized disposition.
- Disposition: accepted as a non-blocking residual by the operator, who stated
  the archive is not a problem and explicitly authorized retaining this
  artifact. It is not described as corrected.

### Independent reports and verification

- `reviewer`: completed independently; reported the Low scope finding above and
  no confirmed installer-behavior defect; independently reran all four declared
  verification commands successfully.
- `reviewer-2`: completed independently; no confirmed findings; independently
  reran all four declared verification commands successfully.
- `qa-engineer`: completed the operator-requested sole optional gate; no
  applicable QA finding. It independently verified all acceptance criteria
  against tests/code and reran all four declared verification commands
  successfully.
- Initial reviewer reports remained isolated until independently completed.
- The selector error and manual QA-only gate selection remain recorded above;
  QA is not represented as a selector result.
- Cross-family diversity is not claimed because reviewer model-family
  assignments are not exposed.
- No full-suite or live Ollaya/network verification was run; neither is declared
  by this task.

### Advisory finding analysis

- Status: `human_review_required`.
- Structured finding submitted: `HARPIA-SYSTEM-ONE-INSTALLATION-003-LOW-001`.
- Per-finding result: `human_review_required`; alerts: none; diagnostics:
  `finding_malformed`; model/timings unavailable.
- Overall result: `human_review_required`; `original_findings_preserved: true`.
- Limitation: the advisory tool did not analyze the record because it returned
  `finding_malformed`. This is not a successful finding analysis and does not
  replace reviewer or QA reports.
- Automatic correction: false.
- Automatic promotion: false.

### Operator disposition

The operator stated that the archive finding is not a problem and explicitly
approved promotion while authorizing retention of the specific Task 002 archive.
Record this as an accepted non-blocking residual, not as a corrected finding.
The operator also authorized promotion-only synchronization of this future
card/index and archiving this task record. No archive cleanup, application-scope
change, or corrective cycle was authorized. The task is promoted with the
Low finding accepted as a residual.
