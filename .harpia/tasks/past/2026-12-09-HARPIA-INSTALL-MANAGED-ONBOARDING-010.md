---
signature_version: 2
task_id: HARPIA-INSTALL-MANAGED-ONBOARDING-010
kind: standard
status: deprecated
date: '2026-12-09'
module: installer-lifecycle
objective: Prepare the managed runtime before installer onboarding and execute onboarding
  through it
scope_summary: Split disposable staging preparation from commit while preserving protected
  file-secret lifecycle and recovery
keywords:
- fail-fast
- installer
- jev
- managed-runtime
- ollaya
- onboarding
- rollback
- secret-commit
- staging
origin_task: null
replacement_task: HARPIA-INSTALL-MANAGED-ONBOARDING-010-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Prepare the managed runtime before installer onboarding

## Lifecycle events

```yaml
events:
  - type: task-signature-created
    date: '2026-12-09'
    summary: >-
      Harpia sign_task produced the version-2 task header before the active task
      file was created.
  - type: previous-promoted-task-archived
    date: '2026-12-09'
    summary: >-
      The promoted durable-secret path-collision task was preserved at
      .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-002.md
      before this task replaced the current task file.
  - type: canonical-cycle-authorized
    date: '2026-12-09'
    summary: >-
      The operator explicitly authorized launching the canonical development
      cycle for the approved managed-runtime onboarding plan.
  - type: gate-selection
    date: '2026-12-09'
    summary: >-
      Harpia select_gates returned definite answers for all currently
      registered optional gates.
    answers:
      qa-engineer: yes
      security-reviewer: yes
      mcp-specialist: no
      database-reviewer: no
      design-reviewer: yes
    selected_gates:
      - qa-engineer
      - security-reviewer
      - design-reviewer
    operator_confirmation_required: false
  - type: implementation-delegated
    date: '2026-12-09'
    summary: >-
      The authorized backend-developer role was delegated the bounded
      implementation after definite gate selection. The project registry does
      not expose a python-implementer role, so backend-developer is the
      configured implementation capability used for this Python task.
  - type: architect-full-suite
    date: '2026-12-09'
    summary: >-
      The architect-owned complete suite ran exactly once after the
      implementer perimeter evidence and passed.
    command: ".venv/bin/python -m pytest"
    exit_code: 0
    result: "776 passed"
    duration: "98.45 seconds"
    warnings: "none reported"
    limitations:
      - "No live provider call"
      - "No real credential"
      - "No WSL interactive flow"
      - "No native harness interoperability"
  - type: architect-static-verification
    date: '2026-12-09'
    summary: >-
      Architect-owned static and diff checks passed after the complete suite.
    commands:
      - ".venv/bin/python -m ruff check src tests"
      - ".venv/bin/python -m mypy"
      - "git diff --check"
    results:
      ruff: "All checks passed"
      mypy: "Success: no issues found in 87 source files"
      diff_check: "no output"
  - type: application-test-freeze
    date: '2026-12-09'
    summary: >-
      Application and test files are frozen after the architect hard gate.
      Any later authorized application or test change invalidates the suite
      evidence and requires a new complete-suite run.
  - type: independent-review-complete
    date: '2026-12-09'
    summary: >-
      Reviewer, reviewer-2, qa-engineer, security-reviewer, and
      design-reviewer completed isolated read-only reports. The reports found
      confirmed High, Medium, Low, and Informational deviations; no Critical
      deviation was reported.
  - type: architect-review-consolidated
    date: '2026-12-09'
    summary: >-
      The architect consolidated duplicate and independent reports into the
      ordered deviation report below. No finding was corrected or promoted
      automatically.
  - type: operator-disposition
    date: '2026-12-09'
    summary: >-
      The operator requested a corrective cycle for package-origin gating,
      actionable sanitized onboarding diagnostics, and real managed-session
      protocol coverage. The operator also authorized removal of the obsolete
      JEV_API reference as bounded hygiene, without accepting the rejected
      claim that JEV_API is a supported runtime credential path.
    accepted_findings:
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-001
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-005
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-LOW-001
    accepted_residuals:
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-002
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-003
      - HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-004
    rejected_or_resolved:
      - id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-HIGH-001
        disposition: >-
          Rejected as a supported-runtime credential leak; only obsolete source
          reference cleanup is authorized.
      - id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-INFO-001
        disposition: >-
          Pending final context handoff, not a separate correction.
      - id: HARPIA-INSTALL-MANAGED-ONBOARDING-010-INFO-002
        disposition: >-
          Resolved by recording the implementer evidence in this task.
    correction_started: true
```

## Status and authorization

- Status: active.
- Type: standard.
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-09.
- Origin task: none.
- Replacement task: none.
- The previous promoted current task was archived without rewriting its history.
- The repository agent registry exposes `backend-developer` as the authorized
  delegated implementation role for this Python backend task. The documented
  `python-implementer` role is not present in the project registry, so it is not
  used as a silent substitute.
- All maintained task content is written in English.

## Objective

Reorder the Linux installer so that the first mutating installation action,
after the host preflight, prepares and validates a uniquely named disposable
managed runtime before provider onboarding. Execute onboarding through the
prepared managed runtime, preserve the protected local-file Jev credential
boundary and deferred `SecretCommit` lifecycle, and keep promotion and recovery
safe for retries.

## Approved decisions and current evidence

- Jev credentials use the protected local file store at the platform data path,
  outside the disposable managed root. The directory is mode `0700`, the
  credential file is mode `0600`, and unsafe, incorrectly owned, symlinked, or
  overlapping paths fail closed.
- The file-store implementation does not require keyring or D-Bus. The runtime
  package already declares `httpx` and `platformdirs`; no dependency metadata
  change is authorized by this task.
- Installer enrollment currently happens before staging. The approved change is
  to prepare the managed runtime first, then execute onboarding through it.
- Continuation state and process arguments remain non-secret. The credential
  must not be transported through arguments, environment variables, files,
  logs, or machine-readable continuation state.
- `SecretCommit` remains in memory until the managed lifecycle commits and must
  compensate a published change if promotion or finalization fails.
- Ollaya authorizations, typed liveness, model selection, optional GPU
  classification, provider `none`, harness validation, and registration
  contracts remain unchanged unless directly required by the new lifecycle
  boundary.
- The current staging lifecycle already uses unique staging roots, promotion
  after staging continuation, backup restoration, and cleanup reporting. The
  change must preserve these guarantees.
- The promoted file-secret correction recorded 773 passing full-suite tests.
  That evidence predates this task and is not evidence for the new change.

## Scope

### Included

- Split disposable staging preparation from the lifecycle commit/promotion
  boundary.
- Create and validate the staging virtual environment and installed package
  before provider onboarding.
- Execute the interactive onboarding session through the managed interpreter
  without exposing credentials across the process boundary.
- Preserve deferred local-file secret publication and compensation.
- Preserve provider-specific onboarding behavior and explicit user
  authorization.
- Preserve cleanup, retry, promotion, registration, and rollback behavior.
- Add focused tests for ordering, managed-session execution, secret boundaries,
  staging cleanup, retry safety, and rollback.

### Excluded

- Changes to the global configuration schema.
- Changes to provider HTTP contracts, retry policies, endpoint semantics, or
  model readiness rules.
- Keyring, D-Bus, `JEV_API`, plaintext environment fallback, or secret CLI
  support.
- Automatic installation of Linux distribution packages.
- Changes to MCP decision caching or unrelated MCP tools.
- Changes to uninstall behavior except where the existing durable-secret and
  managed-root boundaries must remain compatible.
- Same-run Jev invalid-authentication re-entry; the existing open decision
  remains outside this task.
- Live provider calls, real credentials, WSL interactive validation, native
  harness interoperability, or official Ollaya installation in tests.
- Changes to `pyproject.toml` or `uv.lock`.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/staging.py`
- `src/harpia/install/onboarding.py`
- `src/harpia/install/contracts.py`
- `src/harpia/install/continuation.py`
- `src/harpia/install/managed_session.py`
- `tests/test_install_real.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_script.py`
- `tests/test_secret_store.py`
- `.harpia/tasks/current.md`

The new `managed_session.py` file is optional; if the implementation uses a
different new file, the implementer must stop and report a scope conflict
before writing it. Context updates are reserved for the final
`context-reviewer` handoff.

No other application or test files are authorized without an explicit scope
decision.

## Acceptance criteria

- [ ] Host preflight completes before any provider-specific interaction or
      credential prompt.
- [ ] The first mutating installation action after preflight is creation of a
      uniquely named disposable staging root and its `.venv`.
- [ ] Wheel installation, dependency validation, package-origin validation, and
      the managed MCP import smoke test complete before provider onboarding.
- [ ] Provider onboarding executes through the prepared managed interpreter.
- [ ] No credential appears in process arguments, environment variables,
      temporary files, continuation state, machine-readable protocol output, or
      logs.
- [ ] Jev uses the existing protected local-file store and deferred
      `SecretCommit`; no keyring or D-Bus dependency is introduced.
- [ ] Jev discovery, explicit model selection, typed liveness, replacement
      confirmation, and sanitized failures remain intact.
- [ ] Ollaya explicit authorization, endpoint/model behavior, typed liveness,
      optional GPU classification, and external-installer boundary remain
      intact.
- [ ] Provider `none` avoids Ollaya, Jev, model, and GPU interactions while
      retaining the common managed runtime preparation.
- [ ] A failure before promotion removes only the staging root and leaves the
      previous managed root unchanged.
- [ ] A retry creates a new staging root and does not reuse or overwrite a
      previous incomplete `.venv`.
- [ ] Promotion/finalization/registration failures preserve the existing root,
      reference, and `SecretCommit` compensation behavior.
- [ ] Focused tests cover the changed lifecycle and the complete declared
      focused command passes.
- [ ] The architect-owned complete suite and static checks pass after the
      implementer perimeter evidence.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_script.py tests/test_secret_store.py
```

The implementer must run only this focused task-perimeter command and relevant
TDD subsets. The implementer must not run the complete repository suite.

### Architect hard gate

```text
.venv/bin/python -m pytest
```

The architect runs this exact complete suite once after focused evidence and
before review launch. Record the exact command, exit code, test count, warnings,
duration, and limitations. Any later application or test change invalidates
this evidence and requires a new architect-owned complete-suite run.

### Additional checks

```text
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy
git diff --check
```

No live provider, real credential, WSL interactive flow, native harness CLI,
or external interoperability result may be described as passed unless it is
actually executed and recorded.

## Agents, reviewers, and gates

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Selected optional gates: `qa-engineer`, `security-reviewer`, and
  `design-reviewer`, as returned by `select_gates`.
- `mcp-specialist` and `database-reviewer` were not selected. The
  `design-reviewer` selection is recorded even though the scope has no visual
  surface; the selector returned `yes`.
- Final handoff: `context-reviewer`, after implementation, tests, reviews, and
  operator disposition.
- Model-family diversity is not claimed until the harness exposes and confirms
  the model assigned to each delegated role.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this task before acting.

## Risks and stop conditions

- A managed onboarding process must preserve interactive prompts while keeping
  secrets out of its machine-readable boundary. If that boundary cannot be
  implemented without secret leakage, stop and report rather than weakening the
  file-store contract.
- Ollaya installation or model-download side effects remain external
  authorized effects and are not filesystem-rollback guarantees.
- A prepared staging root must never be treated as the canonical managed root
  before promotion succeeds.
- Any need to modify dependency metadata, add a different new module, change
  provider contracts, or alter accepted secret residuals requires an explicit
  scope decision.
- Existing context changes made before this cycle are factual for the current
  file-secret implementation; the final context reviewer must update only
  verified facts after this task.

No unresolved operator decision blocks the approved scope.

## Implementation evidence

- Implementer: `backend-developer`.
- Changed application files:
  - `src/harpia/install/installer.py`
  - `src/harpia/install/onboarding.py`
  - `src/harpia/install/staging.py`
  - `src/harpia/install/managed_session.py`
- Changed test files:
  - `tests/test_install_lifecycle_stage1_stage2.py`
  - `tests/test_install_onboarding.py`
  - `tests/test_install_real.py`
- The implementer reported mandatory TDD RED/GREEN/REFACTOR evidence.
- Focused command:
  `.venv/bin/python -m pytest tests/test_install_real.py
  tests/test_install_onboarding.py tests/test_install_lifecycle_stage1_stage2.py
  tests/test_install_script.py tests/test_secret_store.py`
  — exit code 0; 101 tests passed; warnings and duration were not reported by
  the implementer.
- Additional implementer checks: Ruff, mypy for 87 source files, and
  `git diff --check` passed.
- No complete suite, live provider, real credential, WSL interactive flow, or
  native harness interoperability was run by the implementer.

## Architect verification evidence

- Exact complete-suite command:
  `.venv/bin/python -m pytest`
  — exit code 0; 776 tests passed in 98.45 seconds; no warnings reported.
- Static checks:
  - `.venv/bin/python -m ruff check src tests` — exit code 0; all checks passed.
  - `.venv/bin/python -m mypy` — exit code 0; no issues in 87 source files.
  - `git diff --check` — exit code 0; no output.
- No live provider, real credential, WSL interactive flow, native harness CLI,
  or external interoperability was exercised.
- Application and test files are frozen. Any authorized application/test change
  invalidates the complete-suite evidence and requires a new architect-owned
  complete-suite run before review or promotion.

## Ordered deviation report

### High

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-HIGH-001 — `JEV_API` reaches staging subprocesses

- **Source:** `qa-engineer`, `security-reviewer`, and `reviewer-2`; consolidated
  from QA-010-001, SEC-001, and REV-010-004.
- **File and line:** `src/harpia/install/staging.py:263-270, 446-447`;
  `src/harpia/install/managed_session.py:44-50`.
- **Violated criterion:** Acceptance criterion 5 and the excluded
  `JEV_API` fallback boundary.
- **Evidence:** The staging environment sanitizer removes only `PYTHONPATH` and
  `PYTHONHOME`; an isolated supplemental test observed a synthetic
  `JEV_API` value in wheel-build, install, import-check, and continuation
  environments. The managed-session sanitizer removes it separately.
- **Cause:** Environment sanitization is duplicated and incomplete.
- **Impact:** A credential placed in `JEV_API` can cross into managed package
  subprocesses and may be exposed by diagnostics.
- **Potential solution:** Centralize the managed subprocess environment policy
  and remove `JEV_API` from every staging/package/continuation environment;
  add a regression test for the full staging boundary.
- **Disposition:** Confirmed High; open and blocking. The security report
  classified the same evidence Medium, but the architect consolidates it as
  High because it violates an explicit credential boundary and acceptance
  criterion.

### Medium

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-001 — Package-origin validation is diagnostic only

- **Source:** `qa-engineer`, `reviewer`, and `reviewer-2`; consolidated from
  QA-010-002, MED-001, and REV-010-002.
- **File and line:** `src/harpia/install/staging.py:225-260, 376-390`.
- **Violated criterion:** Acceptance criteria 3 and 4 require package-origin
  validation before onboarding.
- **Evidence:** `_print_managed_package_check()` prints
  `PACKAGE_PRESENT_OUTSIDE_VENV` or `PACKAGE_NOT_PRESENT` but does not fail
  preparation. The import smoke test runs with the clean source copy as its
  working directory, allowing checkout imports to satisfy the smoke test.
- **Cause:** Package-origin checkpoints were retained as diagnostics rather
  than enforced gates.
- **Impact:** Onboarding can proceed against code outside the installed
  managed package.
- **Potential solution:** Make origin verification structured and fail closed
  unless the package resolves under the managed interpreter's `purelib`; run
  the import smoke test from a neutral directory with sanitized import paths.
- **Disposition:** Confirmed Medium; open and blocking.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-002 — Interrupted preparation leaves staging

- **Source:** `qa-engineer` and `reviewer-2`; consolidated from QA-010-003
  and REV-010-001.
- **File and line:** `src/harpia/install/staging.py:318-405`;
  `src/harpia/install/installer.py:1033-1144`.
- **Violated criterion:** Acceptance criteria 11 and 12 require disposable
  staging cleanup and safe retry behavior.
- **Evidence:** Cleanup catches `Exception`, not `BaseException`; isolated
  interruption checks observed a leftover `.managed.staging-*` directory after
  `KeyboardInterrupt`. Managed child shutdown is not guaranteed on interruption.
- **Cause:** Preparation, session ownership, and commit do not have an
  interruption-safe cleanup/finally boundary.
- **Impact:** Ctrl-C or termination can leave incomplete runtimes and orphan a
  managed process holding deferred credential state.
- **Potential solution:** Add interruption-safe staging cleanup and terminate,
  wait for, and close the managed child without touching the canonical root.
- **Disposition:** Confirmed Medium; open and blocking.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-003 — Credential-bearing endpoint can enter argv

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/managed_session.py:53-64, 229-241`;
  `src/harpia/install/contracts.py:193-195`.
- **Violated criterion:** Acceptance criterion 5 and the prohibition on
  credentials in process arguments.
- **Evidence:** `_request_mapping()` forwards `endpoint_url` verbatim into the
  JSON `--request` argument. Endpoint user-info or query credentials are
  rejected only inside the child after the value has entered `argv`.
- **Cause:** Endpoint validation occurs after subprocess creation.
- **Impact:** Credential-bearing endpoint input can be visible through process
  listings such as `/proc/<pid>/cmdline`.
- **Potential solution:** Validate and reject endpoint credentials in the host
  before spawning, or pass only validated non-secret endpoint data through a
  non-argv channel.
- **Disposition:** Confirmed Medium; open and blocking.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-004 — Injected collaborators bypass managed lifecycle

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/installer.py:985-993, 1169-1223`.
- **Violated criterion:** Acceptance criteria 1–4 require the installer
  contract to prepare the managed runtime before onboarding.
- **Evidence:** Non-exact `SubprocessRunner`, `UrllibOllayaGateway`, or
  `CliOllayaDetector` instances route to `_install_legacy()`, where onboarding
  remains before staging. Existing Jev tests primarily use this path; the new
  ordering test injects a managed-session factory.
- **Cause:** Lifecycle selection depends on concrete class identity instead of
  an explicit session boundary.
- **Impact:** Wrappers, subclasses, or supported injected collaborators can
  receive behavior contrary to the new installer contract, and focused Jev
  tests do not exercise the production managed session.
- **Potential solution:** Use the managed lifecycle for all installer calls and
  inject an explicit managed-session factory/test adapter; retain legacy
  behavior only behind an explicitly named compatibility API if required.
- **Disposition:** Confirmed Medium; open. Scope impact requires operator
  disposition before correction.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-MED-005 — Sanitized onboarding failures are hidden

- **Source:** `design-reviewer`.
- **File and line:** `src/harpia/install/managed_session.py:258-260, 343-347`.
- **Violated criterion:** The Jev acceptance requirement that sanitized
  provider failures remain intact and the fail-fast user interaction goal.
- **Evidence:** `_main()` catches every onboarding exception and emits only
  `{"status":"error"}`; the parent raises only `Managed onboarding failed`.
  Authentication and provider-unavailable diagnostics are discarded.
- **Cause:** Exception details are suppressed to protect stdout, but no
  fixed/sanitized terminal diagnostic is emitted.
- **Impact:** Users receive no actionable recovery reason and may repeat the
  staging process without knowing the missing or invalid requirement.
- **Potential solution:** Emit only approved sanitized `RealInstallError`
  categories/messages to terminal stderr while keeping protocol stdout
  credential-free.
- **Disposition:** Confirmed Medium; open and blocking for the fail-fast
  interaction criterion.

### Low

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-LOW-001 — Real managed-session path lacks focused coverage

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/installer.py:985-993`;
  `tests/test_install_real.py:244-314`;
  `tests/test_install_onboarding.py:315-350`.
- **Violated criterion:** Focused coverage of managed execution and secret
  boundaries.
- **Evidence:** Most installer tests use fake collaborators and enter
  `_install_legacy()`. No focused test invokes the real
  `ManagedOnboardingSession.start()` subprocess path with commit/abort and
  environment/argument assertions.
- **Cause:** New tests use an injected factory or monkeypatch the child
  function rather than a real subprocess fixture.
- **Impact:** Regressions in the production protocol, sanitization, or child
  lifecycle could pass the suite.
- **Potential solution:** Add an isolated subprocess regression fixture for
  startup, commit/abort, argv/environment sanitization, and process cleanup.
- **Disposition:** Confirmed Low evidence gap; open but non-blocking by itself.

### Informational

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-INFO-001 — Context awaits final handoff

- **Source:** `reviewer`.
- **File and line:** `.harpia/context/current_state.md:90-105`;
  `.harpia/context/architecture.md:563-577`;
  `.harpia/context/decisions.md:218-227`.
- **Violated criterion:** Maintained context must reflect verified current
  behavior.
- **Evidence:** The context still states that Jev enrollment occurs before
  staging and that the approved reordering is not implemented, while the
  current installer prepares staging and launches managed onboarding first.
- **Cause:** Context maintenance was intentionally reserved for the final
  context-reviewer handoff.
- **Impact:** Future implementers may rely on a stale lifecycle description.
- **Potential solution:** Have `context-reviewer` update only verified context
  facts after operator disposition and any authorized correction.
- **Disposition:** Informational, pending final context handoff; not a runtime
  correction.

#### HARPIA-INSTALL-MANAGED-ONBOARDING-010-INFO-002 — Focused command result absent from task

- **Source:** `reviewer-2`; implementer report.
- **File and line:** `.harpia/tasks/current.md:251-258`.
- **Violated criterion:** Verification evidence must record the exact focused
  command and result.
- **Evidence:** The implementer reported 101 focused tests passed, but the task
  did not record the command result, warnings, or duration before consolidation.
- **Cause:** The completion report was not copied into the active task before
  review.
- **Impact:** The architect suite is valid, but the specifically declared
  perimeter evidence is less auditable.
- **Potential solution:** Record the implementer command, exit code, count,
  warnings, duration if available, and limitations; no rerun is required.
- **Disposition:** Informational evidence gap; recordable without application
  changes.

## Review limitations and non-findings

- No reviewer or gate reran the repository suite.
- No live provider, real credential, WSL interactive flow, native harness CLI,
  or external interoperability was exercised.
- Provider `none`, unique staging preparation, non-secret managed-session
  result data, and deferred secret compensation had no additional confirmed
  deviation beyond the findings above.

## Advisory finding analysis

- Tool: `harpia_review_findings`.
- Directory: `/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`.
- Overall status: `human_review_required`.
- Original findings preserved: `true`.
- Automatic correction: `false`.
- Automatic promotion: `false`.
- Per-finding status: all nine supplied findings returned
  `human_review_required`.
- Per-finding diagnostics: `finding_malformed` for every supplied finding;
  no alerts, dimensions, model metadata, or timing data were returned.
- This result is advisory only and does not correct, reprioritize, waive, or
  promote any finding. The malformed-input diagnostic is recorded as a tool
  limitation, not as successful finding analysis.
