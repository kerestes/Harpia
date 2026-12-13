---
signature_version: 2
task_id: HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001
kind: standard
status: deprecated
date: '2026-12-02'
module: install
objective: Extract Ollaya onboarding and require explicit endpoint selection without
  silently preferring localhost.
scope_summary: Isolate onboarding; make selected endpoints authoritative; preserve
  local bootstrap authorization and typed readiness.
keywords:
- authorization
- endpoint
- installer
- ollaya
- onboarding
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001-CORR-001.md
accepted_findings:
- harpia-onboarding-low-001
- harpia-onboarding-low-002
- harpia-onboarding-low-003
- harpia-onboarding-medium-001
- harpia-onboarding-medium-002
- harpia-onboarding-medium-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/013-selectable-ollaya-onboarding.md
---

# Task: Make Ollaya onboarding source an explicit choice

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Correct the six confirmed Medium and Low findings from the independent review cycle; exclude informational and out-of-scope observations."
    replacement_task: ".harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001-CORR-001.md"
    skipped_stages: []
    reason: "The operator requested a corrective cycle for the findings identified in the review cycle."
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator explicitly authorized launching the canonical development cycle on 2026-12-02 and selected `qa-engineer` and `security-reviewer` as optional gates.
- Origin task: none
- Replacement task:
  `.harpia/tasks/past/2026-12-02-HARPIA-SELECTABLE-OLLAYA-ONBOARDING-001-CORR-001.md`

## Objective

Extract Ollaya discovery and onboarding from the installer orchestrator into
`src/harpia/install/onboarding.py`. Make the chosen Ollaya source authoritative:
never select localhost without an explicit operator choice, and never silently
switch to localhost after another endpoint was selected.

## Context and approved decisions

- Future task: `.harpia/tasks/future/013-selectable-ollaya-onboarding.md`.
- Project context: `.harpia/context/index.md`, `current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`.
- Task 012 is complete in the current repository; shared installer contracts
  live in `src/harpia/install/contracts.py`, and managed paths live in
  `src/harpia/config/paths.py`.
- If localhost responds, present the detected local Ollaya as a choice and let
  the operator choose it or provide another existing endpoint.
- If localhost does not respond, offer local setup or another existing
  endpoint. If the CLI is already installed, choosing local setup must continue
  through the existing local bootstrap/model flow without reinstalling Ollaya.
- An alternate endpoint is usable only with an already-available model.
  Remote model download/load, credentials, authentication, and other providers
  remain unsupported.
- The operator clarified that an entered/provided alternate URL is probed as
  the selected endpoint. If unavailable, report that it is unavailable and
  repeat the choice: use localhost (or local setup if unavailable) or enter
  another URL. Do not silently substitute localhost.
- Running the official Ollaya installer, downloading a local model, and
  setting Harpia's default model retain their existing separate explicit
  authorizations. Endpoint selection is not authorization.
- Keep typed `/api/tags` discovery and typed `/api/decide` readiness. Persist
  configuration only after readiness succeeds.

## Scope and non-goals

### Included

- Extract discovery, source selection, local setup/model bootstrap, default
  model selection, authorization, and typed readiness coordination into
  `src/harpia/install/onboarding.py`.
- Integrate the onboarding result into the existing installer while preserving
  staging, continuation, rollback, and configuration persistence boundaries.
- Repeat the source-choice interaction after an entered alternate endpoint is
  unavailable, with a clear error message and options to use local Ollaya or
  enter another URL.
- Add deterministic tests using injected gateways, prompts, and runners.

### Excluded

- Remote Ollaya model downloads or loads.
- Authentication credentials, secret storage, and other providers.
- Changes to the official installer command, model recommendation policy,
  hardware detection, global configuration schema, or provider support.
- Changes to staging, rollback, uninstall, or harness registration behavior.
- Live Ollaya calls, official installer execution, or model downloads in tests.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/flow.py`
- `src/harpia/install/contracts.py`
- New `src/harpia/install/onboarding.py`
- `src/harpia/install/continuation_state.py`, only if the existing typed state
  boundary requires integration changes
- `tests/test_install_onboarding.py`
- `tests/test_install_flow.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`

Do not modify other application, context, task-history, catalog, or
configuration-schema files.

## Acceptance criteria

- [ ] A responding localhost endpoint is never selected without explicit
      operator choice.
- [ ] When localhost responds, the operator can choose it or enter another
      existing endpoint.
- [ ] When localhost does not respond, the operator can choose local setup or
      an existing endpoint.
- [ ] An entered alternate URL is probed as the selected endpoint; if it is
      unavailable, the installer reports that and repeats the choice to use
      localhost/local setup or enter another URL.
- [ ] Selecting an alternate endpoint does not trigger a localhost fallback.
- [ ] An alternate endpoint requires an already-available model; no remote
      pull/load is performed.
- [ ] If the Ollaya CLI is already installed but localhost is unavailable,
      choosing local setup uses the existing local bootstrap/model path without
      reinstalling the binary.
- [ ] Official installer execution, local model download, and default-model
      selection retain separate explicit authorization.
- [ ] The selected local or alternate model passes typed readiness before
      configuration persistence.
- [ ] Declines, invalid models, failed readiness, and final unavailable
      selections do not persist new configuration.
- [ ] Tests use injected gateways/runners and do not contact live Ollaya,
      execute the official installer, or download models.
- [ ] Existing installer lifecycle behavior outside this scope remains
      unchanged.

## Verification

Run each command and record its exact exit code, warnings, and limitations:

```bash
uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer`,
  `security-reviewer`.
- Optional gates declined by the operator: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Serial task 2 of 5; not parallelized. Depends on completed task 012 and precedes
task 014. One implementer owns the permitted files.

## Risks and open decisions

- The selected endpoint must remain authoritative through probe, model
  discovery, readiness, and configuration persistence.
- Re-prompting after an unavailable alternate must not trigger installation,
  download, or fallback without a separate explicit choice and authorization.
- No other unresolved implementation decisions are recorded.

## Completion evidence

The Harpia MCP `sign_task` tool was not available in the exposed tool catalog;
the task header was authored using the repository's existing version-2
task-signature format. No signing tool result is claimed.

- `uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit 0; 40 passed.
- `uv run pytest` — exit 0; 277 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 73 source files.
- `git diff --check` — exit 0; clean.
- `reviewer-2` independently reran all five commands with the same results.
- `reviewer` and `security-reviewer` independently confirmed the main
  interactive retry deviation. `qa-engineer` reproduced it with injected fakes.
  `reviewer-2` also confirmed it and reported additional path and coverage
  findings. No review agent modified files.
- Review diversity limitation: `reviewer-2` reported MiMo
  (`mimo-v2.6-pro`); the implementer and `reviewer` model families are
  unknown. Cross-family diversity for the whole review set is not claimed.

## Deviation report and operator disposition

### Medium

#### HARPIA-ONBOARDING-MEDIUM-001 — Interactive alternate failure omits the available localhost choice

- **Source:** `reviewer`, `qa-engineer`, and `security-reviewer`, independently
  confirmed by `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:37-52, 87-103`.
- **Violated criterion:** Acceptance criteria requiring the operator to choose
  localhost or another endpoint when localhost responds, and to repeat that
  choice after an unavailable alternate URL; approved operator clarification
  recorded above.
- **Evidence:** With no preconfigured `request.endpoint_url`, localhost can
  respond and the operator can choose to enter another URL. If that URL is
  unavailable, the code only prints an error. It then falls into a prompt that
  says localhost is unavailable and offers local setup or another URL, rather
  than repeating a choice that includes the already-available local endpoint.
- **Cause:** The failed alternate entered through the interactive local-
  available branch does not share the retry logic for a preconfigured
  unavailable endpoint.
- **Impact:** The operator is misinformed and cannot select the responding
  localhost on the required retry; the flow can lead to unnecessary local
  bootstrap/download prompts.
- **Potential solution:** Preserve the successful local probe result and repeat
  the source choice after an alternate fails, offering the available localhost
  and another URL. Add a deterministic test for this exact path and assert that
  no setup/download begins unless separately chosen and authorized.
- **Disposition:** Confirmed deviation; pending operator decision.

#### HARPIA-ONBOARDING-MEDIUM-002 — Selecting unavailable localhost in the retry loop falls into setup without repeating the source choice

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:67-85, 106-145`.
- **Violated criterion:** The retry requirement to offer localhost/local setup
  when appropriate or another URL, without leaving the operator unable to
  choose another source; task acceptance criterion for retry after an
  unavailable endpoint.
- **Evidence:** When a preconfigured alternate is unavailable, the retry loop
  offers “Use local Ollaya” or “Enter another URL”. If the operator chooses
  local and that probe also fails, the loop breaks and execution enters the
  install/bootstrap path instead of repeating the choice with a local-setup
  option or another URL.
- **Cause:** The retry loop exits unconditionally after the local choice even
  when the local probe failed.
- **Impact:** The displayed choice does not match local availability, and the
  operator loses the option to enter another URL before setup authorization
  prompts.
- **Potential solution:** On local probe failure, report that state and repeat
  with accurate options: local setup or another URL.
- **Disposition:** Confirmed deviation; pending operator decision.

#### HARPIA-ONBOARDING-MEDIUM-003 — Interactive onboarding acceptance paths lack deterministic tests

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_install_onboarding.py:211-351`.
- **Violated criterion:** Included scope requires deterministic tests using
  injected gateways, prompts, and runners for the changed onboarding behavior.
- **Evidence:** Existing coverage exercises an explicitly supplied alternate
  and its retry, but does not exercise the interactive localhost-available
  choice, localhost-unavailable choice, or the local-setup path with an
  already-installed CLI. The uncovered interactive retry contains
  HARPIA-ONBOARDING-MEDIUM-001.
- **Cause:** Tests focus on explicit request URLs rather than the interactive
  source-selection branches.
- **Impact:** The task's defining interactive behavior and local setup
  authorization flow are not established by tests; the confirmed deviation
  passed the current test suite.
- **Potential solution:** Add scripted-prompt/gateway tests for localhost
  responding and unavailable, retrying after alternate failure, and local
  setup with the CLI already installed; assert endpoint probes, choices,
  authorizations, and that setup is not triggered before selection.
- **Disposition:** Confirmed verification gap; pending operator decision.

### Low

#### HARPIA-ONBOARDING-LOW-001 — Legacy terminal alternate path does not retry

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:147-160`.
- **Violated criterion:** Repeat the source choice after an unavailable
  entered alternate URL.
- **Evidence:** In the later setup/bootstrap fallback, a single unavailable
  alternate raises `RealInstallError` instead of re-presenting source choices.
- **Cause:** The legacy fallback was retained outside the new retry loops.
- **Impact:** Inconsistent prompt behavior on an edge path; it fails closed
  before persistence.
- **Potential solution:** Route this path through shared retry behavior or
  explicitly reject it as outside the required flow.
- **Disposition:** Confirmed edge-path deviation; pending operator decision.

#### HARPIA-ONBOARDING-LOW-002 — Onboarding boundary uses `Any` and installer private members

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:5, 17-28` and
  `src/harpia/install/installer.py:671`.
- **Violated criterion:** None directly; maintainability observation against
  the extraction objective.
- **Evidence:** The new coordinator accepts `Any` values, calls installer
  private members, and uses deferred imports back to `installer.py`, so mypy
  does not verify the coordinator's integration contract.
- **Cause:** The extraction moved logic without defining a typed collaborator
  boundary.
- **Impact:** Private-member renames and interface drift may fail only at
  runtime; no present behavior failure was identified.
- **Potential solution:** If accepted as in-scope, establish a small typed
  protocol or explicit collaborators and relocate shared errors/constants to
  avoid the circular dependency.
- **Disposition:** Non-blocking design observation; operator may accept or
  defer.

#### HARPIA-ONBOARDING-LOW-003 — Default endpoint constant is duplicated

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/installer.py:42` and
  `src/harpia/install/onboarding.py:14`.
- **Violated criterion:** None directly; maintainability observation.
- **Evidence:** The same localhost endpoint URL is independently defined in
  both modules.
- **Cause:** Extraction copied the constant instead of preserving one shared
  owner.
- **Impact:** The values could drift and cause inconsistent local endpoint
  behavior.
- **Potential solution:** Keep one canonical constant in a shared contract
  module and import it from both locations.
- **Disposition:** Non-blocking design observation; operator may accept or
  defer.

### Informational

#### HARPIA-ONBOARDING-INFO-001 — Existing raw URL comparison retained

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:121`.
- **Violated criterion:** None; behavior predates this task and is outside the
  onboarding-selection change.
- **Evidence:** Installer detection-failure handling compares raw
  `request.endpoint_url` with the normalized default URL.
- **Cause:** Existing expression moved with the onboarding logic.
- **Impact:** Some equivalent URL spellings may not trigger the specialized
  detection-failure message; no new regression was identified.
- **Potential solution:** Consider normalized URL comparison in a separately
  scoped task.
- **Disposition:** Out-of-scope observation; not a confirmed deviation.

#### HARPIA-ONBOARDING-INFO-002 — Review-family diversity is not established

- **Source:** `reviewer-2`.
- **File and line:** Not applicable.
- **Violated criterion:** None; process limitation.
- **Evidence:** `reviewer-2` identified its model family as MiMo
  (`mimo-v2.6-pro`), while implementer and `reviewer` families are unknown.
- **Cause:** Model-family identity was unavailable for those agents.
- **Impact:** Cross-family diversity for the complete review set cannot be
  claimed.
- **Potential solution:** None required for this disposition; disclose the
  limitation.
- **Disposition:** Recorded process limitation; no implementation deviation.

#### HARPIA-ONBOARDING-INFO-003 — Invalid/blank URL does not retry

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/onboarding.py:44-45, 76-78, 95-97`.
- **Violated criterion:** None explicitly; the retry requirement covers an
  unavailable endpoint, not malformed URL input.
- **Evidence:** `OllayaEndpoint.from_url` raises on empty/invalid input and
  that error propagates instead of re-presenting the source choice.
- **Cause:** URL parsing is not caught in the prompt loop.
- **Impact:** The installation attempt ends safely without persistence but
  does not offer a retry for malformed input.
- **Potential solution:** Consider catching validation errors and re-prompting
  in a separately approved scope.
- **Disposition:** Out-of-scope observation; not a confirmed deviation.

#### HARPIA-ONBOARDING-INFO-004 — Existing leading-hyphen model identifier residual

- **Source:** `security-reviewer`.
- **File and line:** `src/harpia/install/contracts.py:39-48` and
  `src/harpia/install/installer.py:605-616`.
- **Violated criterion:** None in this task; the behavior is pre-existing and
  explicitly outside the onboarding scope.
- **Evidence:** Model validation permits leading-hyphen identifiers, which may
  be passed as an argument to `ollaya pull`; invocation uses argv, not shell
  interpolation. The residual is already documented in project context.
- **Cause:** Existing model-identifier contract.
- **Impact:** An option-like model name could be interpreted by the Ollaya CLI;
  no new shell-injection path or change in this task was found.
- **Potential solution:** Address separately if the operator authorizes a
  change to model identifier validation/CLI argument handling.
- **Disposition:** Out-of-scope accepted residual; not a confirmed deviation.

**Operator disposition:** The operator requested a corrective cycle on
2026-12-02 for the confirmed Medium and Low findings listed in
`accepted_findings`. Informational and out-of-scope observations were excluded.
This original task and its reports are preserved as the correction origin.
