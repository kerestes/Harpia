---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008
kind: standard
status: deprecated
date: '2026-12-08'
module: decider
objective: Harden and regress-test completed Ollaya, Jev, and disabled System One
  behavior.
scope_summary: Bounded provider retries, retry metadata, secret redaction, provider-none
  isolation, installation regressions, and documented calibration behavior.
keywords:
- calibration
- jev
- ollaya
- provider-none
- redaction
- regression
- retry
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008-CORR-001.md
accepted_findings: []
result_summary: Two Medium findings were accepted for a corrective cycle; the
  Low Retry-After parsing finding was accepted as residual risk.
verification_summary: The original cycle passed 740 tests, Ruff, mypy, and diff
  checks before review findings blocked promotion.
source_path: .harpia/tasks/future/system-one-evolution/008-multi-provider-hardening-and-regression.md
---

# Task 008: Multi-provider hardening and regression

## Status and authorization

- Status: active.
- Authorization: The operator authorized launching the canonical development
  cycle on 2026-12-08 after promoting Task 007.
- Source plan:
  `.harpia/tasks/future/system-one-evolution/008-multi-provider-hardening-and-regression.md`.
- Task 007 was promoted before this task was created; its implementation and
  context changes are the starting repository state for this cycle.
- No implementation, review, promotion, or task-file override was performed
  before this task was signed and written.

## Lifecycle events

```yaml
events:
- type: operator-launch-authorization
  date: '2026-12-08'
  summary: >-
    The operator authorized the canonical development cycle for Task 008 after
    promoting Task 007.
- type: operator-decision
  date: '2026-12-08'
  summary: >-
    Retry policy uses three total provider attempts, retries only connection
    failures before complete request transmission and HTTP 408, 429, and 5xx
    responses, does not retry read timeouts or permanent/semantic failures,
    honors valid Retry-After values with a five-second per-wait cap, and uses
    0.5-second and 1-second fallback waits.
- type: operator-decision
  date: '2026-12-08'
  summary: >-
    Ollaya keeps its existing configured request timeout, currently 120 seconds
    in the template. Jev uses a 30-second generated/default request timeout and
    a five-second connection timeout. Existing explicit configuration values are
    not silently migrated.
- type: operator-decision
  date: '2026-12-08'
  summary: >-
    Retry hardening belongs at provider clients; Jev enrollment receives the
    client behavior, while installer lifecycle/subprocess retries are not
    generalized. Provider-none and non-System-One behavior remain explicit.
- type: operator-decision
  date: '2026-12-08'
  summary: >-
    review_findings retains provider-neutral 0.75 dominant-probability and
    0.20 top-two-margin thresholds. Jev calibration is documented as unverified
    against Ollaya; provider/model-specific thresholds are not introduced.
```

## Current facts and approved decisions

- Tasks 003, 004, 006, and 007 are promoted dependencies.
- `decider.factory` remains the sole provider-construction boundary.
- `provider: none` must construct no HTTP client, access no Jev secret, and
  make no provider request.
- Ollaya and Jev continue to expose provider-neutral decision contracts and
  expected failure categories.
- No automatic Ollaya/Jev fallback, new MCP tool, authentication command, or
  database is in scope.
- Runtime credential lookup remains keyring-only. Synthetic credentials and
  fake stores/transports are mandatory for deterministic tests.
- Ollaya's existing configured request timeout remains authoritative, with the
  current template default of 120 seconds. New/generated Jev installation
  configuration uses 30 seconds for request processing and 5 seconds for
  connection establishment. Existing explicit configuration values are
  preserved; no migration is introduced.
- Retries are provider-client behavior, not a generic installer, subprocess,
  staging, update, or registration retry framework.
- A read timeout after request transmission is terminal because completion may
  be uncertain and a retry could duplicate provider cost. Retry decisions must
  remain observable without exposing credentials, headers, response bodies, or
  sensitive state.
- `review_findings` keeps its existing provider-neutral thresholds. Documentation
  must not imply that Jev and Ollaya have equivalent calibration evidence.

## Objective

Harden and verify the completed multi-provider behavior so provider choice,
availability, security, retry, and failure semantics remain stable across Ollaya,
Jev, and explicit provider absence.

## Included behavior

- Add bounded provider-client retries:
  - three total attempts;
  - connection failures before complete request transmission;
  - HTTP 408, 429, and 5xx responses;
  - no retry for authentication, validation, model, malformed-response,
    state/context, or read-timeout failures.
- Honor valid provider retry metadata such as `Retry-After`, capped at five
  seconds per wait; use 0.5-second and 1-second fallback waits.
- Make retry waiting injectable so deterministic tests do not sleep.
- Preserve provider-neutral failure categories and sanitized terminal diagnostics.
- Keep Jev runtime and enrollment request timeout behavior at the approved
  30-second generated/default value without changing Ollaya's existing
  configured request timeout.
- Verify credentials are absent from logs, diagnostics, task content,
  subprocess arguments, and continuation state.
- Verify `provider: none` performs no provider HTTP call or secret lookup.
- Verify non-System-One MCP tools remain usable when System One is disabled.
- Verify installation, continuation, update, registration, and harness
  regression paths using synthetic/fake boundaries.
- Document retry cost, privacy, availability, model alias/effective-model
  behavior, and the lack of cross-provider calibration evidence.

## Explicit non-goals

- Automatic provider fallback or provider switching.
- New MCP tools or public MCP result schemas.
- Standalone authentication commands.
- Database storage or a generic retry framework for arbitrary subprocesses.
- Retrying installer lifecycle, staging, update, or registration effects.
- Provider/model-specific `review_findings` thresholds.
- Live Ollaya/Jev requests, real keyrings, or external provider programs.
- Application stack behavior unrelated to System One.

## Permitted files

- `.harpia/tasks/current.md`
- Relevant files under `src/harpia/decider/`
- Directly affected installer, onboarding, configuration, and logging files
- Relevant provider, installer, lifecycle, MCP, update, registration, and
  redaction tests
- Global/template documentation affected by the finalized contract
- Project context files only through the final `context-reviewer` handoff

Do not modify public MCP schemas, unrelated use cases, secret-store behavior,
database files, or unrelated application-stack behavior without recording a
blocking scope decision first.

## Acceptance criteria

- [ ] Transient provider failures have exactly bounded, observable retry
      behavior under the approved policy.
- [ ] Valid `Retry-After` metadata is honored within the five-second wait cap;
      invalid metadata uses the bounded fallback schedule.
- [ ] Authentication, validation, model, malformed-response, state/context, and
      read-timeout failures are not retried.
- [ ] Ollaya retains its existing configured request-timeout behavior.
- [ ] New/generated Jev installation configuration uses a 30-second request
      timeout and a five-second connection timeout.
- [ ] No credential appears in logs, diagnostics, task files, subprocess
      arguments, or continuation state.
- [ ] `provider: none` disables all System-One-dependent functions without
      hidden HTTP or secret-store calls.
- [ ] Non-System-One MCP functions remain usable with `provider: none`.
- [ ] Existing Ollaya configurations and remote endpoints remain compatible.
- [ ] Jev and disabled installation paths are covered by deterministic tests.
- [ ] Installation, continuation, update, and registration regressions pass.
- [ ] Documentation records retry cost, privacy, availability, model alias and
      effective-model behavior, and provider-neutral calibration limits.
- [ ] All declared verification commands pass before review launch.

## Verification

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
```

Deterministic tests use synthetic fixtures and mocked/fake provider, transport,
secret-store, filesystem, command-runner, and harness boundaries. Runtime
credential lookup remains keyring-only. No live Ollaya/Jev request, real
credential store, or external provider program is required to pass the suite.

## Agents and review

- Implementer: `backend-developer`, one scoped invocation.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: selected by the canonical selector from currently available
  registered gate IDs. Security and MCP review are expected candidates based on
  the changed boundaries; no gate is preselected by this task.
- Final context review: `context-reviewer` is required after implementation,
  verification, and independent reviews.

## Risks and unresolved limitations

- Retries can increase provider cost and latency.
- Model aliases can change effective behavior without a configuration change.
- A read timeout may represent an already-processed request; this task fails
  closed rather than retrying that ambiguous completion.
- Existing accepted logging, keyring-concurrency, and real-harness
  interoperability limitations remain outside this task unless a declared
  acceptance criterion is directly affected.
- No operator override or skipped validation is authorized.

## Gate-selection record

- Available registered optional gate IDs: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Harpia MCP `select_gates` result: `status=selected`.
- Answers: `qa-engineer: no`, `security-reviewer: no`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Selected gates: none.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: the result was definite and returned no optional gates;
  the mandatory independent reviewer pair and final context review remain
  required.

## Completion evidence

To be filled only after implementation, architect verification, independent
reviews, advisory finding analysis, operator disposition, and final context
review.

## Operator correction override

- On 2026-12-08, the operator authorized a Task 008-specific process override:
  if any declared verification command, including the full test suite, fails
  after the implementer reports completion, the architect must record the exact
  command, exit code, warnings, and limitation in an append to this task.
- Review launch and promotion remain blocked until the failure is corrected and
  all declared verification commands pass.
- The architect may resume the same `backend-developer` subagent instance for
  the correction, preserving this task identity and whitelist. No new
  corrective task is created for this explicitly authorized failure path.
- This override applies only to the Task 008 verification-failure path. It is
  not evidence that the skipped review or failed command passed.

## Implementer report

- On 2026-12-08, the delegated `backend-developer` reported completion without
  committing or invoking other agents.
- The report states that provider retries, retry metadata, Jev timeout handling,
  redaction, provider-none isolation, installation regression coverage, and
  documentation were changed within the task perimeter.
- Implementer-focused evidence reported:
  - provider/install/review tests: 222 passed;
  - installation/update/registration regressions: 196 passed;
  - Ruff passed;
  - mypy passed;
  - `git diff --check` passed.
- The full repository suite, live providers, real keyrings, and external
  harnesses were not run by the implementer. Architect hard-gate verification
  remains required.

## Architect verification in progress

- `.venv/bin/python -m ruff check src tests`: exit 0; all checks passed.
- `.venv/bin/python -m mypy src`: exit 0; no issues in 84 source files.
- `git diff --check`: exit 0; no output.
- `.venv/bin/python -m pytest -q`: exit 0; 740 passed in 210.08 seconds
  (3 minutes 30 seconds), with no warnings reported by the command.
- Verification used synthetic/fake boundaries only; no live provider, real
  keyring, external provider program, or external harness was used.

## Independent reviewer report: reviewer

- On 2026-12-08, `reviewer` completed an isolated read-only review of the
  complete diff, active task, acceptance criteria, context, and architect
  verification evidence. It did not rerun repository suites.
- Confirmed Medium finding `T008-RETRY-001`: the retry exception allowlist in
  `src/harpia/decider/ollaya_client.py` and
  `src/harpia/decider/jev_client.py` includes write failures, broad
  `OSError`/`ConnectionError`, and raw timeout paths. An isolated probe showed
  an Ollaya `httpx.WriteTimeout` was retried, contrary to the approved
  pre-transmission-only and read-timeout-terminal policy. The report marks
  correction required.
- Confirmed Low finding `T008-RETRY-002`: invalid `Retry-After` parsing can
  raise for Unicode numeric input such as `"²"` instead of using the fallback
  wait. The report marks correction required.
- Reviewer limitations: no live provider, real keyring, external provider
  program, native harness, or registration interoperability check.
- This is an isolated report. No correction or disposition has been applied.

## Independent reviewer report: reviewer-2

- On 2026-12-08, `reviewer-2` completed a separate isolated read-only review of
  the delivery, task, diff, and architect verification evidence. It did not
  rerun repository suites and used only isolated custom checks.
- Confirmed Medium finding `HARPIA-008-REV2-MED-001`: finalization validates an
  existing configuration and then overwrites its explicit timeout values with
  fixed Jev/Ollaya values. An isolated temporary-root check changed existing
  Jev `connect=17/request=43` to `connect=5/request=30`. The report marks this
  unresolved and promotion-blocking.
- Confirmed Medium finding `HARPIA-008-REV2-MED-002`: a generic
  `TimeoutError` is an `OSError` and is retried three times by both provider
  clients, despite the approved read-timeout-terminal policy. The report
  recommends correction before promotion.
- No additional confirmed defects were reported for provider-none isolation,
  Retry-After handling, redaction, model aliases, or non-System-One MCP paths.
- Reviewer limitations: no live provider, real keyring, external provider
  program, or harness CLI.
- This is an isolated report. No correction or disposition has been applied.

## Ordered deviation report

The independent reports remained isolated until this consolidation. The
architect inspected the current repository, active task, complete diff,
acceptance criteria, and fresh verification evidence. The findings below are
ordered by severity and remain pending operator disposition.

### Medium — T008-RETRY-001

- **Source:** `reviewer`.
- **File and line:** `src/harpia/decider/ollaya_client.py:139-148,406-417`;
  `src/harpia/decider/jev_client.py:116-127,464-475`.
- **Violated criterion:** Retry only pre-transmission connection failures;
  read timeouts and semantic failures must not retry.
- **Evidence:** The exception allowlist includes write failures, broad
  `OSError`/`ConnectionError`, and raw timeout paths. An isolated probe showed
  `httpx.WriteTimeout` followed by a successful Ollaya response, causing two
  provider calls and a 0.5-second wait.
- **Cause:** Retry eligibility does not distinguish safe pre-transmission
  connection failures from write/read or ambiguous-completion failures.
- **Impact:** A request may be resent after partial transmission, duplicating
  provider work or cost and violating the approved failure semantics.
- **Potential solution:** Restrict retries to explicit pre-transmission
  connection failures or introduce a transport contract carrying transmission
  phase; exclude write, read, and generic timeout/OSError failures.
- **Disposition:** Confirmed deviation; promotion-blocking pending operator
  correction or explicit residual-risk approval.

### Medium — HARPIA-008-REV2-MED-001

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/finalization.py:83-110`.
- **Violated criterion:** Existing explicit timeout configuration must not be
  silently migrated; existing Ollaya configurations must remain compatible.
- **Evidence:** Existing configuration is loaded only for validation and then
  overwritten with fixed timeout values. An isolated temporary-root check
  changed existing Jev `connect=17/request=43` to `connect=5/request=30`.
- **Cause:** Finalization does not preserve existing timeout fields when
  rewriting configuration.
- **Impact:** Re-finalization silently changes operator-selected latency and
  availability behavior.
- **Potential solution:** Preserve existing timeout values for an existing
  configuration; apply 30/5 only to newly generated Jev configuration and
  handle provider changes explicitly.
- **Disposition:** Confirmed deviation; promotion-blocking pending operator
  correction or explicit residual-risk approval.

### Medium — HARPIA-008-REV2-MED-002 (duplicate)

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/decider/jev_client.py:116-123,464-475`;
  `src/harpia/decider/ollaya_client.py:139-146,406-417`.
- **Violated criterion:** Read timeouts must not be retried.
- **Evidence:** Python's built-in `TimeoutError` is an `OSError`; an isolated
  transport raising `TimeoutError("read timeout")` was invoked three times by
  both clients. The `httpx.ReadTimeout` path is terminal, but the generic
  transport boundary is not.
- **Cause:** Broad exception inheritance is used instead of a phase-aware
  connection/pre-transmission contract.
- **Impact:** An already-processed request may be resent, duplicating provider
  cost and violating fail-closed completion semantics.
- **Potential solution:** Use the same explicit phase-aware retry boundary as
  `T008-RETRY-001`.
- **Disposition:** Confirmed duplicate of `T008-RETRY-001`; retained for
  traceability and promotion-blocking until the primary boundary defect is
  resolved or explicitly accepted.

### Low — T008-RETRY-002

- **Source:** `reviewer`.
- **File and line:** `src/harpia/decider/ollaya_client.py:391-403`;
  `src/harpia/decider/jev_client.py:449-461`.
- **Violated criterion:** Invalid `Retry-After` metadata must use the bounded
  fallback waits.
- **Evidence:** `.isdigit()` accepts Unicode superscript `"²"`, but
  `float("²")` raises `ValueError`. An isolated probe confirmed both helpers
  raise instead of returning `None`.
- **Cause:** Numeric conversion is not guarded and does not enforce the
  approved ASCII delay syntax.
- **Impact:** A retryable response with malformed metadata can escape the
  fallback schedule and surface an unexpected exception.
- **Potential solution:** Parse only approved ASCII decimal seconds, catch
  conversion errors, and fall back to 0.5/1.0 seconds.
- **Disposition:** Confirmed deviation; promotion-blocking pending operator
  correction or explicit residual-risk approval.

## Review-finding analyzer status

- The advisory `harpia_review_findings` call is required after this
  consolidation and before operator disposition.
- Per-finding statuses, alerts, diagnostics, and any pending or unavailable
  outcome will be recorded after the call.
- No correction, reviewer bypass, or promotion is authorized by the analyzer.

## Advisory finding analysis

- On 2026-12-08, Harpia MCP `harpia_review_findings` was called after
  consolidation with the four structured findings above.
- Overall analyzer status: `no_suspicion_detected`.
- Analyzer result for `T008-RETRY-001`: status
  `no_suspicion_detected`; alerts `[]`; diagnostics `[]`; model
  `winnow:e4b`; automatic correction `false`; automatic promotion `false`.
- Analyzer result for `HARPIA-008-REV2-MED-001`: status
  `no_suspicion_detected`; alerts `[]`; diagnostics `[]`; model
  `winnow:e4b`; automatic correction `false`; automatic promotion `false`.
- Analyzer result for `HARPIA-008-REV2-MED-002`: status
  `no_suspicion_detected`; alerts `[]`; diagnostics `[]`; model
  `winnow:e4b`; automatic correction `false`; automatic promotion `false`.
- Analyzer result for `T008-RETRY-002`: status
  `no_suspicion_detected`; alerts `[]`; diagnostics `[]`; model
  `winnow:e4b`; automatic correction `false`; automatic promotion `false`.
- `original_findings_preserved: true`; no pending, human-review-required, or
  unavailable analyzer outcome was returned.
- The analyzer result is advisory and does not reject, resolve, reprioritize, or
  promote the reviewer findings. The confirmed reviewer deviations remain
  pending operator disposition.

## Operator disposition and corrective-cycle lineage

- On 2026-12-08, the operator accepted `T008-RETRY-002` as a residual risk;
  it is not included in the corrective scope.
- On 2026-12-08, the operator accepted `T008-RETRY-001` and
  `HARPIA-008-REV2-MED-001` for correction.
- The duplicate `HARPIA-008-REV2-MED-002` is covered by the retry correction
  for `T008-RETRY-001` and is not duplicated as a separate corrective scope.
- The operator authorized a corrective cycle with replacement task
  `.harpia/tasks/current.md`. The original Task 008 is deprecated without
  rewriting its implementation, verification, review, analyzer, or disposition
  history.

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008
  origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008.md
  accepted_findings:
  - T008-RETRY-001
  - HARPIA-008-REV2-MED-001
```
