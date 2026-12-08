---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009
kind: standard
status: deprecated
date: '2026-12-08'
module: system-one-credentials-and-mcp-runtime
objective: Replace Jev Secret Service credential storage with a protected local file
  and reuse the loaded decision service within the MCP process.
scope_summary: Implement local Jev secret storage, installer integration, process-scoped
  MCP decision-service caching, tests, and documentation without legacy-installation
  compatibility.
keywords:
- credentials
- installer
- jev
- local-file
- mcp-cache
- secret-storage
origin_task: null
replacement_task: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Replace Jev keyring storage with local secret file and MCP cache

## Lifecycle events

```yaml
events:
  - type: previous-promoted-task-archived
    date: '2026-12-08'
    summary: >-
      The previously promoted unrelated task was preserved at
      .harpia/tasks/past/2026-12-06-HARPIA-INIT-ONBOARDING-SCOPE-001.md
      before this new task was created.
  - type: task-signature-created
    date: '2026-12-08'
    summary: >-
      The signed task header was produced by Harpia sign_task before the first
      write of this task file.
  - type: canonical-cycle-authorized
    date: '2026-12-08'
    summary: >-
      The operator explicitly authorized launching the canonical development
      cycle for the approved local Jev secret storage and MCP service-cache
      change.
  - type: gate-selection
    date: '2026-12-08'
    summary: >-
      Harpia select_gates returned definite answers for the currently available
      registered gates: security-reviewer and mcp-specialist selected;
      qa-engineer not selected. No operator confirmation was required.
  - type: architect-full-suite
    date: '2026-12-08'
    summary: >-
      The architect-owned complete suite ran exactly once after perimeter
      evidence: `.venv/bin/python -m pytest` passed with exit code 0,
      754 tests passed in 89.08 seconds, with no warnings reported. No live Jev
      service, WSL interactive credential flow, or native harness interoperability
      was exercised.
  - type: independent-review-complete
    date: '2026-12-08'
    summary: >-
      Reviewer, reviewer-2, security-reviewer, and mcp-specialist completed
      isolated read-only reports. Six consolidated findings remain open.
  - type: advisory-finding-analysis
    date: '2026-12-08'
    summary: >-
      Harpia harpia_review_findings returned human_review_required for all six
      consolidated findings, each with diagnostic review_context_unavailable.
      The MCP boundary finding also returned a SOLUTION_SCOPE_EXPANSION alert.
      The advisory result did not correct, reprioritize, or promote the task.
  - type: operator-disposition
    date: '2026-12-08'
    summary: >-
      The operator requested a corrective cycle. Accepted findings for
      correction are HARPIA-SECRET-LIFECYCLE-001,
      HARPIA-SECRET-PARENT-SYMLINK-002, HARPIA-SECRET-OWNERSHIP-003, and
      HARPIA-MCP-BOUNDARY-005. HARPIA-SECRET-PUBLISH-004 and
      HARPIA-SECRET-REPLACE-006 were accepted as Low residual risks without
      correction in this cycle.
  - type: corrective-cycle
    root_task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009
    origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009.md
    accepted_findings:
      - HARPIA-SECRET-LIFECYCLE-001
      - HARPIA-SECRET-PARENT-SYMLINK-002
      - HARPIA-SECRET-OWNERSHIP-003
      - HARPIA-MCP-BOUNDARY-005
```

## Status and authorization

- Status: deprecated.
- Type: standard.
- Authorization: The operator authorized launching the canonical development cycle on 2026-12-08.
- Origin task: none.
- Replacement task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md`
- Task-authoring skill: loaded before authoring this task.
- Previous promoted task: archived without rewriting its history.
- Operator decisions incorporated:
  - Jev uses a local protected file instead of Secret Service.
  - No compatibility or migration for previous installations is required.
  - The MCP process reads the file once and reuses the loaded decision service.
  - The existing open-question analysis found no unresolved decisions before launch.

## Objective

Make Jev installation and runtime independent of D-Bus/Secret Service while
preserving the existing non-secret configuration and continuation boundaries.
The installer must persist the validated Jev credential in a protected local
file, and the MCP process must load it once per process and reuse the decision
service for Jev-backed tools.

## Context and approved decisions

- The current `SecretStore` implementation constructs the Linux Secret Service
  keyring backend and fails in the observed WSL2 environment when the login
  collection cannot be opened.
- The current installer validates Jev credentials before storing them and writes
  only `auth_reference: jev` to global configuration.
- `ContinuationState` must remain non-secret.
- `decide_stack`, `select_gates`, and `review_findings` already accept an
  injectable `DecisionService`; the MCP dispatcher currently does not provide a
  process-scoped service.
- The local secret path is the Harpia user configuration area:
  `~/.config/harpia/secrets/jev` under the platformdirs-resolved user config path.
- The local secret directory must be mode `0700`; the credential file must be a
  regular, user-owned, non-symlink file with mode `0600`.
- The file contains only the validated credential. It must not be copied to YAML,
  continuation state, logs, arguments, or MCP responses.
- No migration, legacy keyring lookup, environment-variable fallback, or secret
  management CLI is included.
- A successful MCP service/cache is process-scoped. The file is reread after an
  MCP process restart; token rotation during a running process requires restart.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/decisions.md`, and
  `.harpia/context/modules.md`.

## Scope and non-goals

### Included

- Replace the production Jev Secret Service backend with a protected local-file
  `SecretStore`.
- Preserve hidden terminal input, explicit replacement confirmation, Jev model
  discovery, liveness validation, and post-validation persistence.
- Remove the required `keyring` dependency and obsolete production keyring
  implementation/tests because previous-installation compatibility is excluded.
- Reuse a lazily created `DecisionService` within the MCP process for
  `decide_stack`, `select_gates`, and `harpia_review_findings`.
- Preserve no-provider and Ollaya behavior, MCP result schemas, non-secret
  continuation state, installer staging/rollback boundaries, and uninstall
  preservation of user configuration.
- Add focused tests, documentation, and affected factual context updates through
  the final context-review handoff.

### Excluded

- Reading, importing, migrating, deleting, or probing previous keyring
  credentials.
- Environment-variable or command-line credential input.
- A new secret-management CLI or live credential rotation/reload command.
- Encryption of the local file or a database-backed credential store.
- Changes to Jev HTTP contracts, model-selection policy, retry policy, or
  provider decision semantics.
- Changes to Ollaya, no-decider, harness registration, installer staging, or
  uninstall behavior except where regression tests require preservation checks.
- Application source generation, unrelated MCP tools, or unrelated project
  initialization behavior.

## Permitted files

- `src/harpia/secret_store.py`
- `src/harpia/install/onboarding.py`
- `src/harpia/decider/factory.py`
- `src/harpia/decider/runtime.py` (new process-scoped decision-service cache if needed)
- `src/harpia/engine/dispatcher.py`
- `src/harpia/adapters/mcp/server.py`
- `pyproject.toml`
- `uv.lock`
- `README.md`
- `tests/test_secret_store.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_jev_decider.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_gate_selection.py`
- `tests/test_mcp_review_findings.py`
- `tests/test_mcp_decision_cache.py` (new focused cache tests if needed)
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final `context-reviewer`
  handoff.

No other application or test files are authorized without stopping and
reporting a scope conflict.

## Acceptance criteria

- [ ] Jev credential storage no longer imports, requires, or calls Secret
      Service/keyring in the production installation or runtime path.
- [ ] The local secret directory is created with mode `0700` and the credential
      file is created as a user-owned regular file with mode `0600`.
- [ ] Symlinked, non-regular, incorrectly owned, or overly permissive secret
      paths fail closed without exposing credential contents.
- [ ] The credential is written only after Jev model discovery and typed liveness
      validation succeed.
- [ ] Existing hidden input and explicit replacement confirmation behavior remain
      intact.
- [ ] The global configuration continues to persist only the non-secret
      `auth_reference: jev`; continuation state contains no credential.
- [ ] No migration, keyring lookup, environment fallback, or CLI secret
      argument is introduced.
- [ ] The MCP process lazily reads the local credential once on the first
      Jev-backed decision request and reuses the resulting decision service for
      later Jev-backed tools.
- [ ] Non-decision tools, `provider: none`, and Ollaya do not read the Jev file.
- [ ] A new MCP process rereads the file, while a running process does not
      silently change credentials when the file is modified.
- [ ] MCP output/error schemas and provider-neutral failure mapping remain
      unchanged, and credential contents never appear in diagnostics.
- [ ] Existing installer staging, registration, rollback, and uninstall
      preservation behavior remains covered by regression tests.
- [ ] Focused tests, the complete suite, static checks, and diff checks pass.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_secret_store.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_jev_decider.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_mcp_decision_cache.py
```

The implementer may omit the new test path only if it is not created and must
report the exact focused command actually run. No complete repository suite is
authorized for the implementer.

### Architect full-suite gate

```text
.venv/bin/python -m pytest
```

The architect runs this exact complete suite once after focused evidence passes
and before reviewer or optional-gate launch. The architect records exit code,
warnings, duration if available, and limitations.

### Other checks

```text
.venv/bin/python -m ruff check src/harpia/secret_store.py src/harpia/install/onboarding.py src/harpia/decider/factory.py src/harpia/decider/runtime.py src/harpia/engine/dispatcher.py src/harpia/adapters/mcp/server.py tests/test_secret_store.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_jev_decider.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_mcp_decision_cache.py
.venv/bin/python -m mypy
git diff --check
```

The implementer owns focused perimeter tests and may run these declared static
checks. The architect owns the complete suite hard gate.

### Post-suite boundary

- After a passing architect full-suite gate, application and test files are
  frozen.
- Reviewers and optional gates do not rerun the repository suite by default.
- Supplemental custom tests, if needed, must be isolated under
  `/tmp/opencode/HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009/`.
- Any authorized application/test change after the full-suite gate invalidates
  the suite evidence and requires a new architect-owned full-suite run.

## Optional gate selection

The selector receives only the currently registered and project-configured
optional gates:

- `qa-engineer`
- `security-reviewer`
- `mcp-specialist`

The independent `reviewer`/`reviewer-2` pair and final `context-reviewer` are
outside optional gate selection.

## Finding analysis

- Finding-analysis status: human_review_required.
- Finding-analysis results:
  - `HARPIA-SECRET-LIFECYCLE-001`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-SECRET-PARENT-SYMLINK-002`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-SECRET-OWNERSHIP-003`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-SECRET-PUBLISH-004`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
  - `HARPIA-MCP-BOUNDARY-005`: human_review_required;
    diagnostic `review_context_unavailable`; alert
    `SOLUTION_SCOPE_EXPANSION`.
  - `HARPIA-SECRET-REPLACE-006`: human_review_required;
    diagnostic `review_context_unavailable`; no alerts.
- Finding-analysis limitations: the advisory decider did not provide a
  conclusive human-disposition result and is not evidence of correction,
  severity change, or promotion.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  and `mcp-specialist`.
- Gate selector answers: `qa-engineer: no`, `security-reviewer: yes`,
  `mcp-specialist: yes`.
- Selected optional gates: `security-reviewer`, `mcp-specialist`.
- Operator confirmation for unclear results: not required.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- The project is configured for OpenCode. No model declarations are exposed in
  the project or agent definitions; cross-family diversity must not be claimed
  unless the harness reports it.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this active task before acting.

## Worktree plan

Not parallelized. The storage and MCP cache changes share the `SecretStore`,
factory, dispatcher, and integration tests; one backend implementer owns the
bounded change.

## Risks and open decisions

- The local file is plaintext at rest and therefore weaker than an unlocked
  OS keyring; the task explicitly accepts this trade-off for WSL usability.
- The credential remains in the MCP process memory until that process exits.
- Token rotation requires an MCP restart; automatic reload is out of scope.
- POSIX mode enforcement may be unavailable on mounted Windows filesystems;
  unsafe paths must fail closed rather than claim protection.
- Removing the keyring dependency is intentionally a breaking change for
  previous installations and must not be presented as a migration.
- No unresolved operator decision remains at launch.

## Completion evidence

### Implementer perimeter evidence

- TDD red phase: focused collection failed with exit code 2 because the new
  `harpia.decider.runtime` module was not yet present.
- TDD green phase: 10 focused tests passed.
- Refactor/perimeter validation: 123 perimeter tests passed with exit code 0.
- Declared Ruff check: exit code 0.
- Declared mypy check: exit code 0.
- `git diff --check`: exit code 0.
- No complete repository suite was run by the implementer.

### Architect hard gate

- Exact command: `.venv/bin/python -m pytest`
- Exit code: 0.
- Result: 754 tests passed.
- Duration: 89.08 seconds.
- Warnings: none reported in the captured pytest output.
- Limitations: no live Jev service, WSL interactive credential flow, or native
  harness interoperability call was exercised.

Application and test files are now frozen for review. Any authorized
application/test change invalidates this suite evidence and requires a new
architect-owned full-suite run.

## Deviation report and operator disposition

### High

#### HARPIA-SECRET-LIFECYCLE-001

- Source: `reviewer-2`; confirmed by review of the current implementation.
- File and line: `src/harpia/secret_store.py:138-152`;
  `src/harpia/install/installer.py:1020-1027`;
  `src/harpia/install/staging.py:421-425,489-493`;
  `src/harpia/install/uninstaller.py:325-332`.
- Violated criterion: Durable Jev credentials must survive staging promotion,
  reinstall, and uninstall preservation boundaries.
- Evidence: The credential is stored under `managed_installation_path()/secrets`,
  while that root is disposable. Enrollment stores it before staging; promotion
  can remove the prior root and uninstall removes the managed root. An isolated
  synthetic lifecycle reproduced credential disappearance.
- Cause: Durable secret storage is colocated with the disposable managed runtime.
- Impact: A successful install/reinstall or uninstall can leave
  `provider: jev` configured while deleting the credential, breaking later MCP
  Jev requests.
- Potential solution: Move the durable secret path outside the disposable
  managed root and preserve it explicitly across staging and uninstall, or
  change lifecycle ownership with an authorized whitelist expansion.
- Disposition: Confirmed deviation; operator decision required. Blocks promotion.

### Medium

#### HARPIA-SECRET-PARENT-SYMLINK-002

- Source: `security-reviewer`, `reviewer`, and `reviewer-2`; duplicate reports
  consolidated.
- File and line: `src/harpia/secret_store.py:138-152,165-172`.
- Violated criterion: Symlinked secret paths and ancestors must fail closed.
- Evidence: Only the final `secrets` directory is checked. `mkdir(parents=True)`,
  `stat`, and replacement follow a symlinked ancestor from
  `managed_installation_path()`. Isolated probes wrote the credential through a
  symlink to an outside target.
- Cause: Parent components are not validated with no-follow semantics and no
  stable descriptor-relative directory is held.
- Impact: Credential reads or writes can escape the intended configuration
  directory and inherit unintended controls.
- Potential solution: Validate every ancestor before use and use stable
  descriptor-relative no-follow operations, or reject symlinked/resolved
  ancestors before storage.
- Disposition: Confirmed deviation; operator decision required.

#### HARPIA-SECRET-OWNERSHIP-003

- Source: `security-reviewer`.
- File and line: `src/harpia/secret_store.py:133-135,149-151`.
- Violated criterion: Unsupported ownership environments must fail closed.
- Evidence: The fallback uses the observed file/directory owner as the expected
  owner when `os.getuid` is unavailable. An isolated probe simulated a foreign
  owner and accepted it.
- Cause: The fallback is tautological rather than rejecting unverifiable
  ownership or using a platform-specific ownership check.
- Impact: A foreign-owned secret path can be accepted on a platform without a
  reliable user-owner primitive.
- Potential solution: Fail closed when owner verification is unavailable, or
  implement a reliable platform-specific owner/ACL check.
- Disposition: Confirmed deviation; operator decision required.

#### HARPIA-SECRET-PUBLISH-004

- Source: `reviewer`.
- File and line: `src/harpia/secret_store.py:97-111`.
- Violated criterion: Unsafe secret paths must fail closed without leaving
  exposed credentials.
- Evidence: The temporary credential is published with `os.replace` before
  final metadata validation. An isolated metadata-race probe left a `0644`
  credential file after `store()` failed.
- Cause: Post-publication validation has no rollback/removal of the published
  destination.
- Impact: A metadata race or unsupported filesystem can leave the credential
  persisted with unsafe permissions.
- Potential solution: Validate the temporary inode before publication, reject
  unsupported mode enforcement before writing, and remove or recover the
  published inode if final validation fails.
- Disposition: Confirmed deviation; operator decision required.

### Low

#### HARPIA-MCP-BOUNDARY-005

- Source: `mcp-specialist`; confirmed by independent review.
- File and line: `src/harpia/engine/dispatcher.py:53-77`;
  `src/harpia/adapters/cli/app.py:23`.
- Violated criterion: MCP-specific process caching must not alter the shared
  engine/CLI boundary.
- Evidence: Shared `dispatcher.dispatch()` injects `_mcp_decision_service()`
  for all decision requests, and the CLI imports the same dispatcher. Current
  CLI commands do not presently dispatch decisions, but the boundary is
  broader than MCP.
- Cause: MCP lifetime behavior was placed directly in the shared dispatcher
  instead of an MCP-specific boundary or explicit dependency.
- Impact: Non-MCP callers can receive cached service/configuration/credentials
  for the process lifetime.
- Potential solution: Keep generic dispatcher behavior unchanged and pass the
  cached service through an MCP-specific dispatch boundary or explicit
  dispatcher dependency.
- Disposition: Confirmed deviation; operator decision required. Advisory alert:
  `SOLUTION_SCOPE_EXPANSION`.

#### HARPIA-SECRET-REPLACE-006

- Source: `security-reviewer`.
- File and line: `src/harpia/secret_store.py:81-109`.
- Violated criterion: Explicit replacement confirmation must remain intact under
  concurrent activity.
- Evidence: Existing credential detection and confirmation occur before
  unconditional `os.replace`. A race probe created a credential between the
  check and replacement and observed replacement without confirmation.
- Cause: There is no atomic no-replace or compare-and-swap boundary.
- Impact: Concurrent activity can overwrite a credential without the required
  confirmation.
- Potential solution: Use an atomic no-replace operation when confirmation is
  false, or compare the observed inode/state at the replacement boundary.
- Disposition: Confirmed deviation; operator decision required.

### Overall disposition

The implementation suite passed, but the High lifecycle finding blocks
promotion. The Medium and Low findings remain open. No corrective changes are
authorized automatically; the operator must approve, approve with explicitly
accepted residual findings, or request a corrective cycle.

### Operator disposition

The operator requested a corrective cycle on 2026-12-08. The replacement task
must correct only the following accepted findings:

- `HARPIA-SECRET-LIFECYCLE-001`
- `HARPIA-SECRET-PARENT-SYMLINK-002`
- `HARPIA-SECRET-OWNERSHIP-003`
- `HARPIA-MCP-BOUNDARY-005`

The operator accepted these residual risks without correction in this cycle:

- `HARPIA-SECRET-PUBLISH-004` — Low residual; publication-race hardening is
  not required for this corrective scope.
- `HARPIA-SECRET-REPLACE-006` — Low residual; concurrent replacement hardening
  is not required for this corrective scope.

The original implementation and review evidence are preserved in this
deprecated task. No application or test correction has started in this task.
