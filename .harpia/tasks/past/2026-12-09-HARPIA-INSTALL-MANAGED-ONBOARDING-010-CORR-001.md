---
signature_version: 2
task_id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001
kind: corrective
status: promoted
date: '2026-12-09'
module: installer-lifecycle
objective: Ensure managed onboarding selects a provider before provider-specific imports
  or validation and reports only actionable sanitized failure categories
scope_summary: Fix pre-selection managed imports, preserve provider-neutral staging
  validation, and add deterministic unit coverage for the managed protocol
keywords:
- corrective
- dependencies
- diagnostics
- installer
- managed-runtime
- onboarding
- provider-selection
- unit-tests
origin_task: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010.md
replacement_task: null
accepted_findings:
- every managed-child startup error is currently presented as a provider failure
- managed onboarding can fail before provider selection because provider-specific
  installer imports happen first
- the existing tests do not cover provider=none through the managed onboarding selection
  boundary
result_summary: Corrected managed onboarding provider selection and sanitized failure
  categories. Provider-specific imports are lazy, omitted provider selection is explicit,
  and the affected legacy test fixture now states Ollaya explicitly.
verification_summary: Focused tests and the complete suite passed; Ruff, mypy, and
  diff checks passed. No live provider, real credential, real TTY, network, or external
  program was used.
source_path: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001.md
---
# Task: Correct managed onboarding provider selection and diagnostics

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001
kind: corrective
status: promoted
date: '2026-12-09'
module: installer-lifecycle
objective: Ensure managed onboarding selects a provider before provider-specific
  imports or validation and reports only actionable sanitized failure categories
scope_summary: Fix pre-selection managed imports, preserve provider-neutral staging
  validation, and add deterministic unit coverage for the managed protocol
keywords:
  - corrective
  - dependencies
  - diagnostics
  - installer
  - managed-runtime
  - onboarding
  - provider-selection
  - unit-tests
origin_task: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010.md
replacement_task: null
accepted_findings:
  - managed onboarding can fail before provider selection because provider-specific
    installer imports happen first
  - every managed-child startup error is currently presented as a provider failure
  - the existing tests do not cover provider=None through the managed onboarding
    selection boundary
result_summary: >-
  Corrected managed onboarding provider selection and sanitized failure
  categories. Provider-specific imports are lazy, omitted provider selection is
  explicit, and the affected legacy test fixture now states Ollaya explicitly.
verification_summary: >-
  Focused tests and the complete suite passed; Ruff, mypy, and diff checks
  passed. No live provider, real credential, real TTY, network, or external
  program was used.
source_path: .harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001.md
```

## Lifecycle events

```yaml
events:
  - type: canonical-cycle-authorized
    date: '2026-12-09'
    summary: >-
      The operator explicitly authorized launching the canonical development
      cycle for this corrective managed-onboarding plan.
  - type: operator-test-boundary
    date: '2026-12-09'
    summary: >-
      The operator required deterministic unit tests only. Tests must mock
      prompts, subprocesses, filesystem paths, environment access, and provider
      boundaries; they must not depend on HOME, XDG settings, an installed base
      directory, a real TTY, a network service, real credentials, or external
      programs.
  - type: gate-selection
    date: '2026-12-09'
    summary: >-
      The operator explicitly selected qa-engineer and security-reviewer as the
      optional gates. The Harpia MCP gate-selector tool was unavailable in this
      session, so no selector result is claimed.
    selected_gates:
      - qa-engineer
      - security-reviewer
    skipped_validation:
      - Harpia MCP select_gates invocation was unavailable because the tool
        namespace is not present in the current tool catalog.
  - type: scope-decision
    date: '2026-12-09'
    summary: >-
      The operator authorized updating the four existing MCP-resilience test
      cases that relied on the former implicit Ollaya provider default. The
      provider default remains None and the test fixtures must state Ollaya
      explicitly.
    added_file:
      - tests/test_install_mcp_resilience.py
  - type: operator-promotion
    date: '2026-12-09'
    summary: >-
      The operator approved promotion of this corrective task and authorized a
      follow-up corrective cycle for the remaining High/Medium findings. Accepted
      residuals carry into HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002 as its
      scope; the generic environment-hardening residual is deferred.
```

## Status and authorization

- Status: promoted.
- Type: corrective.
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-09.
- Origin task: `.harpia/tasks/past/2026-12-09-HARPIA-INSTALL-MANAGED-ONBOARDING-010.md`.
- Replacement task: none.
- The correction is limited to the provider-selection boundary, sanitized
  managed-session diagnostics, the provider default, and deterministic tests.

## Objective

Make production managed onboarding ask for or honor the provider selection
before importing or validating provider-specific code. Preserve the approved
staging order: managed runtime and dependency/import checks still complete
before onboarding begins. Ensure startup and onboarding failures cross the
managed protocol only as fixed, non-secret categories and are mapped to
actionable terminal diagnostics without exposing raw exception text.

## Context and approved decisions

- The origin task requires staging virtual-environment creation, wheel
  installation, dependency validation, package-origin validation, and managed
  MCP import validation before provider onboarding.
- `install.sh --apply` constructs `InstallRequest(provider=None)`, so the
  production path is intended to ask the operator which provider to use.
- `InstallRequest.provider` currently defaults to `"ollaya"`; the default must
  not silently select a provider when callers omit the field.
- `managed_session._managed_onboard()` currently imports installer/Ollaya
  collaborators before calling `select_provider()`. A failure in that import
  path can prevent the provider prompt.
- The child currently emits only `{"status":"error"}` for onboarding failures,
  while the parent maps every non-ready startup response to a provider failure.
  The displayed provider diagnostic therefore does not prove that provider
  selection or provider validation occurred.
- Raw child exception text must not cross the machine-readable boundary.
  Diagnostics must use a fixed internal category-to-message mapping.
- The unit-test boundary is explicit: all external behavior is mocked. No test
  may require a real environment variable, user directory, managed installation
  directory, TTY, subprocess, network, provider, credential, or external CLI.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Move provider-specific imports in managed onboarding after provider selection.
- Preserve the provider-neutral `none` path without importing Ollaya or Jev
  provider-specific collaborators.
- Change the `InstallRequest.provider` default to require explicit selection.
- Add fixed, non-secret managed-session error categories and parent-side
  category-to-diagnostic mapping.
- Preserve the existing staging-before-onboarding order and secret boundary.
- Add deterministic unit tests for provider selection ordering, lazy imports,
  provider `none`, provider-specific dispatch, error-category translation, and
  startup/control handling using mocks and synthetic data.

### Excluded

- Changes to `pyproject.toml`, `uv.lock`, or declared package dependencies.
- Live provider calls, network access, real credentials, real TTY interaction,
  real managed installation directories, or external provider/harness programs.
- Changes to Ollaya or Jev HTTP contracts, retry policies, model readiness rules,
  endpoint semantics, credential storage, or continuation configuration.
- Changes to staging package-origin enforcement, lifecycle rollback, registration,
  uninstall behavior, MCP public tools, or unrelated installer behavior.
- Raw exception forwarding, environment-specific diagnostics, or logging of
  provider/credential data.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/install/contracts.py`
- `src/harpia/install/managed_session.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_real.py`
- `tests/test_install_mcp_resilience.py`

No dependency metadata, context, unrelated application, or unrelated test file
may be changed without an explicit scope decision.

## Acceptance criteria

- [ ] Managed staging and dependency/import validation still occur before the
      managed onboarding process starts.
- [ ] When `provider=None`, the managed onboarding flow reaches provider
      selection before importing provider-specific installer/Ollaya collaborators.
- [ ] A selected `none` provider returns the existing null endpoint/model and
      unknown compute state without importing or invoking Ollaya or Jev
      provider-specific behavior.
- [ ] A selected Jev provider imports and invokes only the Jev enrollment path
      after selection; a selected Ollaya provider imports and invokes only the
      Ollaya path after selection.
- [ ] Omitting `InstallRequest.provider` does not silently select Ollaya.
- [ ] Managed startup/onboarding failures cross the protocol only through fixed
      categories; raw exception text, credentials, paths, and environment values
      never cross the machine-readable boundary.
- [ ] The parent maps each supported category to an actionable sanitized
      diagnostic and does not report every pre-selection or dependency failure
      as provider unavailability.
- [ ] Unit tests use only mocks/synthetic paths and do not depend on environment
      variables, HOME/XDG directories, a real TTY, network, subprocesses,
      external programs, real credentials, or an installed managed root.
- [ ] The focused tests and all declared architect checks pass.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_install_onboarding.py tests/test_install_real.py
```

The implementer must run this focused command and relevant TDD subsets. Tests
must remain deterministic unit tests with mocked external boundaries.

### Architect full-suite gate

```text
.venv/bin/python -m pytest
```

The architect runs this exact complete suite once after focused evidence passes
and before reviewers and selected gates are launched.

### Other checks

```text
.venv/bin/python -m ruff check src tests
.venv/bin/mypy
git diff --check
```

The architect records exact commands, exit codes, warnings, and limitations.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in this task.
- Reviewers and gates may run supplemental custom tests only in isolated
  `/tmp/opencode/HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001/` workspaces
  without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

- Available optional gates considered: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `catalog-curator`.
- Operator-selected gates: `qa-engineer`, `security-reviewer`.
- `mcp-specialist` and `catalog-curator` were not selected because the task does
  not change public MCP schemas, adapter translation, catalog manifests, or
  templates.
- The Harpia MCP `select_gates` tool was unavailable in this session. The
  operator's direct selection is recorded; no automated selector result is
  claimed.
- Reviewers and gates inspect the architect-recorded verification evidence and
  do not rerun repository suites by default.

## Finding analysis

- Finding-analysis status: human_review_required.
- Finding-analysis results: Independent reviewer, reviewer-2, QA, and Security
  reports were completed in isolation. Findings are consolidated below.
- Finding-analysis limitations: The exact exception from the operator's live
  installer run is unavailable because the child protocol emits only a fixed
  category and discards the original exception text. No live provider,
  credential, TTY, network, or external program was used by verification.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer` and `security-reviewer`.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Model-family diversity is not claimed unless the assigned model families are
  confirmed.

## Worktree plan

Not parallelized. The implementer owns the permitted application and test files
in the current repository. Reviewers and gates are read-only and inspect the
same final repository after the architect verification gate.

## Risks and open decisions

- The exact environmental exception from the reported installation failure
  remains unavailable because the current protocol suppresses it. The correction
  must expose only a safe category, not recover or print the raw exception.
- The operator resolved the provider-default test compatibility scope on
  2026-12-09 by authorizing explicit `provider="ollaya"` in the four affected
  MCP-resilience fixtures.

## Completion evidence

- Implementer changed only the whitelisted application/test files.
- The operator-authorized scope expansion added only
  `tests/test_install_mcp_resilience.py`; its parametrized fixture now passes
  `provider="ollaya"` explicitly.
- `.venv/bin/python -m pytest tests/test_install_onboarding.py tests/test_install_real.py`
  — exit code 0; 63 passed in 77.64 seconds; no warnings.
- `.venv/bin/python -m pytest`
  — exit code 0; 812 passed in 210.94 seconds; no warnings.
- `.venv/bin/python -m ruff check src tests`
  — exit code 0; all checks passed.
- `.venv/bin/mypy`
  — exit code 0; no issues found in 89 source files.
- `git diff --check`
  — exit code 0; no output.
- Verification used mocked/synthetic boundaries only. No live provider, real
  credential, real TTY, network, external program, native harness, or managed
  installation was used.
- The task-authoring MCP signing and automated gate-selector calls were skipped
  because those Harpia tools are unavailable in the current tool catalog; this
  is recorded as a process limitation, not as passing evidence.

## Deviation report and operator disposition

The following report consolidates independent reviewer and selected-gate
findings. Duplicate reports of the same deviation are merged. No finding has
been corrected or promoted automatically.

### High

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-HIGH-001 — Observed installer run fails before provider selection with an opaque diagnostic

- **Source:** Operator reproduction; supported by reviewer inspection.
- **File and line:** `src/harpia/install/managed_session.py:121-127`,
  `164-176`, `451-473`, `548-554`; parent startup handling at `318-343`.
- **Violated criterion:** Provider selection must be reached before
  provider-specific validation, and each startup/onboarding failure must map to
  an actionable sanitized diagnostic.
- **Evidence:** The operator ran `./install.sh --apply`; staging and managed MCP
  import completed, no provider prompt appeared, and the installer printed only
  `Managed onboarding failed`. `_ManagedPrompt` requires `/dev/tty`; terminal
  failures become `RealInstallError("Interactive managed onboarding requires a
  terminal")`, but `_failure_category()` has no terminal category and returns
  `unknown`. The child emits that category and the parent displays the generic
  message.
- **Cause:** Interactive prompt access is coupled to a controlling `/dev/tty`,
  while terminal failures are not represented in the fixed diagnostic
  categories. The original exception is intentionally discarded.
- **Impact:** The real installer cannot reach provider selection in the
  operator's environment and gives no actionable explanation or recovery path.
- **Potential solution:** Add a fixed `terminal` category and diagnostic,
  preserve the provider-selection boundary, and add a mocked terminal-failure
  regression. If the supported execution environment requires prompt
  interaction without `/dev/tty`, define a safe interactive channel explicitly;
  do not pass credentials through the protocol pipe.
- **Disposition:** **Confirmed and open.** The exact underlying environment
  exception remains pending because raw child diagnostics are unavailable.

### Medium

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-MED-001 — Unsupported provider is classified as provider unavailability

- **Source:** `qa-engineer` and `reviewer-2`; duplicate reports consolidated.
- **File and line:** `src/harpia/install/onboarding.py:39-41`;
  `src/harpia/install/managed_session.py:451-473`.
- **Violated criterion:** Parent diagnostics must not present selection/input
  failures as provider unavailability.
- **Evidence:** `select_provider()` raises `Unsupported installer provider`;
  `_failure_category()` checks `selection` and `invalid provider`, then matches
  the word `provider` and returns `provider`.
- **Cause:** Substring classification does not recognize the exact selection
  error.
- **Impact:** The operator is told to check provider availability instead of
  correcting the invalid selection.
- **Potential solution:** Map unsupported provider errors structurally or
  explicitly classify the exact error as `selection`, with a regression test.
- **Disposition:** **Confirmed and open.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-MED-002 — Provider input and response errors are classified as protocol errors

- **Source:** `qa-engineer`/`reviewer-2`.
- **File and line:** `src/harpia/install/managed_session.py:454-460`;
  `src/harpia/install/contracts.py:61-90`.
- **Violated criterion:** Failure categories must produce actionable
  diagnostics for provider/input failures.
- **Evidence:** `_failure_category()` labels every non-`RealInstallError`
  `ValueError`, `TypeError`, `KeyError`, or JSON error as `protocol` before
  content checks. `InstallError`, `OllayaResponseError`, and
  `ModelNotFoundError` inherit from `ValueError`, so invalid alternate
  endpoints and malformed Ollaya responses become
  `Managed onboarding returned an invalid response`.
- **Cause:** The protocol category is inferred from a broad exception hierarchy
  instead of the actual machine-readable boundary.
- **Impact:** Invalid user input or provider responses receive an inaccurate,
  non-actionable retry message.
- **Potential solution:** Restrict `protocol` to request/response parsing
  boundaries and classify domain errors structurally as `selection` or
  `provider`.
- **Disposition:** **Confirmed and open.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-MED-003 — Credential-bearing endpoint can enter child argv

- **Source:** `security-reviewer`; also recorded as a residual in the origin
  managed-onboarding review.
- **File and line:** `src/harpia/install/managed_session.py:60-72`,
  `290-309`; endpoint validation at `src/harpia/install/contracts.py:193-196`.
- **Violated criterion:** Credentials must not cross process arguments or
  machine-readable boundaries.
- **Evidence:** `endpoint_url` is serialized into the JSON `--request` argument
  before endpoint validation. User-info or query credentials could therefore
  appear in process listings before rejection.
- **Cause:** Validation occurs after subprocess creation.
- **Impact:** Credential-bearing endpoint input may be visible through
  `/proc/<pid>/cmdline`.
- **Potential solution:** Validate/canonicalize the endpoint in the parent
  before spawning, or transfer only validated non-secret data through a
  protected channel.
- **Disposition:** **Confirmed pre-existing residual/out of current correction
  scope.** It was not introduced by this diff; operator disposition is required
  if it is to block promotion.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-MED-004 — Managed child inherits credential-bearing environment

- **Source:** `security-reviewer`; also recorded as a residual in the origin
  managed-onboarding review.
- **File and line:** `src/harpia/install/managed_session.py:52-57`.
- **Violated criterion:** Credential-bearing environment values must not cross
  the managed subprocess boundary.
- **Evidence:** `_managed_environment()` copies the complete host environment and
  removes only `PYTHONPATH` and `PYTHONHOME`; any other host variables remain
  available to managed code or child processes.
- **Cause:** The managed environment uses removal-based rather than
  allowlist-based sanitization.
- **Impact:** An inherited credential could be consumed or exposed by provider
  or package code.
- **Potential solution:** Use an allowlisted managed environment and explicitly
  remove credential-bearing variables across staging, onboarding, and
  continuation boundaries.
- **Disposition:** **Confirmed pre-existing residual/out of current correction
  scope.** It was not introduced by this diff; operator disposition is required
  if it is to block promotion.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-MED-005 — Existing fixtures silently moved from Ollaya coverage to `none`

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/contracts.py:141`;
  `tests/test_install_lifecycle_stage1_stage2.py:302-313, 501-512`;
  `tests/test_mcp_runtime_corrections.py:138-148`.
- **Violated criterion:** Test behavior must remain explicit and the recorded
  scope must accurately describe all fixtures affected by the provider-default
  change.
- **Evidence:** These `InstallRequest` constructions omit `provider` while
  carrying Ollaya endpoint/model data. With the new `None` default, their prompt
  stubs return the first option, `none`, so they skip Ollaya onboarding and
  no longer cover gateway, model, verification, or compute behavior. The full
  suite remains green because their assertions are provider-agnostic.
- **Cause:** The default change affected fixture sites beyond the one
  authorized MCP-resilience update.
- **Impact:** Regression coverage silently shrank without a failing test.
- **Potential solution:** Explicitly set `provider="ollaya"` in those fixtures,
  or intentionally rewrite them as `none` tests and remove misleading Ollaya
  fields. Both files require an additional scope decision.
- **Disposition:** **Confirmed and open scope conflict.** No changes were made
  outside the whitelist.

### Low

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-LOW-001 — Focused test launches a real Python subprocess

- **Source:** `qa-engineer`, `security-reviewer`, and `reviewer-2`; duplicate
  reports consolidated.
- **File and line:** `tests/test_install_onboarding.py:804-829`.
- **Violated criterion:** Operator-required tests must mock subprocesses and
  external programs.
- **Evidence:** `test_managed_onboarding_real_protocol_handles_control_boundary`
  calls `ManagedOnboardingSession.start(Path(sys.executable), ...)` with real
  `Popen`.
- **Cause:** Protocol control behavior was covered through a real child process
  rather than a fake process boundary.
- **Impact:** The focused suite depends on the active interpreter and process
  semantics, contrary to the unit-only contract.
- **Potential solution:** Replace it with a fake `Popen`/process fixture covering
  commit and abort.
- **Disposition:** **Confirmed and open.** This test predates the current diff,
  but it is inside the declared focused command and violates the operator's
  explicit boundary.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-LOW-002 — Commit failure diagnostic is unreachable from the parent

- **Source:** `reviewer-2` and `security-reviewer`; duplicate residual
  observation consolidated.
- **File and line:** `src/harpia/install/managed_session.py:314`,
  `372-388`, `538-547`.
- **Violated criterion:** The fixed commit category should produce an actionable
  parent-visible diagnostic.
- **Evidence:** On child commit failure, the child emits the commit diagnostic
  to its own stderr and exits without a protocol category. Parent stderr is
  `DEVNULL`, and `_send()` raises only the generic session failure.
- **Cause:** Post-ready control failures use a one-way stdin/exit-code channel
  without parent-side category propagation.
- **Impact:** Credential commit failures lose their more useful diagnostic.
- **Potential solution:** Add a safe post-control status channel or map the
  bounded child exit state in the parent without forwarding raw text.
- **Disposition:** **Confirmed pre-existing residual; open but outside the
  current provider-selection correction scope.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-LOW-003 — Verification claim overstates test isolation

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/tasks/current.md:299-301`; pre-existing tests
  including `tests/test_install_onboarding.py:804-829`,
  `tests/test_install_real.py:729-760`, and
  `tests/test_install_mcp_resilience.py:1163-1191`.
- **Violated criterion:** Completion evidence must distinguish verified facts
  and limitations.
- **Evidence:** The task claims only mocked/synthetic boundaries were used,
  while the declared suites include pre-existing real subprocess/CLI/venv
  tests. The new tests comply with the operator boundary, but the complete
  command is not entirely unit-only.
- **Cause:** The task evidence described the new correction tests and the
  complete suite as if they had the same isolation boundary.
- **Impact:** Verification evidence is less precise than required.
- **Potential solution:** Narrow the claim to no live provider, credential,
  TTY, network, harness, or managed-installation run; separately record the
  pre-existing subprocess-based tests.
- **Disposition:** **Confirmed documentation/evidence deviation; open.**

### Informational

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-INFO-001 — Category mapping remains string-heuristic

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/managed_session.py:451-473`.
- **Violated criterion:** None directly; this is a maintainability observation
  related to the diagnostic criterion.
- **Evidence:** Categories are derived from exception text such as `storage`,
  `model`, and `provider`, which caused the confirmed misclassification above.
- **Cause:** No structural domain failure category is carried by installer
  exceptions.
- **Impact:** Future message changes can silently alter user-facing diagnostics.
- **Potential solution:** Introduce structural internal failure categories in a
  later bounded correction.
- **Disposition:** **Informational; covered in part by MED-001 and MED-002.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-INFO-002 — Parent category coverage is partial

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_install_onboarding.py:560-615`.
- **Violated criterion:** None directly.
- **Evidence:** Parent translation tests cover dependency and provider, but not
  startup, protocol, selection, authentication, authorization, control,
  commit, or unknown end-to-end.
- **Cause:** Focused coverage was added for only two categories.
- **Impact:** Future mapping regressions may go undetected.
- **Potential solution:** Add deterministic unit cases for every fixed category
  in a later correction.
- **Disposition:** **Informational.**

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-INFO-003 — Jev dispatch isolation is not fully asserted

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_install_onboarding.py:340-372`;
  `src/harpia/install/managed_session.py:177-184`.
- **Violated criterion:** None directly.
- **Evidence:** The Jev test asserts enrollment but does not assert that Ollaya
  collaborators remain unimported, although source inspection confirms the
  branch is lazy.
- **Cause:** Test coverage is narrower than the `none` branch coverage.
- **Impact:** A future eager-import regression in Jev could pass the tests.
- **Potential solution:** Add an import-isolation assertion in a later bounded
  test correction.
- **Disposition:** **Informational.**

### Review summary and limitations

- `reviewer`: no confirmed findings.
- `reviewer-2`: findings consolidated above; no repository suites rerun.
- `qa-engineer`: findings consolidated above; no repository suites rerun.
- `security-reviewer`: findings consolidated above; no repository suites rerun.
- Architect verification independently recorded 63 focused tests and 812 full
  suite tests passing, Ruff passing, mypy passing for 89 source files, and
  `git diff --check` passing.
- No live provider, real credential, real TTY, network, external program, native
  harness, or integration test was used by the verification. The operator's
  live installer reproduction is the only external runtime evidence.
- No model-family diversity claim is made; assigned model families were not
  confirmed.

## Operator disposition

Promoted by explicit operator decision on 2026-12-09. The High TTY finding and
Medium/Low findings MED-001, MED-002, MED-003, MED-005, LOW-001, and LOW-002
are carried into HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-002. MED-004
(generic environment allowlist hardening) is deferred, and the operator-only
test variable name was removed from live context and code references by
operator instruction. Informational items remain deferred.
