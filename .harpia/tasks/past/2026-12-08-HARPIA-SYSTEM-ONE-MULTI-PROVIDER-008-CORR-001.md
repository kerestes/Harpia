---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008-CORR-001
kind: corrective
status: promoted
date: '2026-12-08'
module: decider
objective: Correct provider retry classification and preserve explicit installation
  timeout values from Task 008.
scope_summary: Exclude ambiguous write/read timeouts from retries and preserve existing
  timeout fields while retaining approved new-provider defaults.
keywords:
- correction
- installation
- jev
- ollaya
- retry
- timeout
origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008.md
replacement_task: null
accepted_findings:
- harpia-008-rev2-med-001
- t008-retry-001
result_summary: 'Corrected the two accepted Medium findings from Task 008: provider
  retry classification is phase-safe and valid existing timeout values are preserved.
  Promoted with the accepted Low Retry-After parsing residual.'
verification_summary: 133 corrective-perimeter tests and 751 full-suite tests passed;
  Ruff, mypy, repository diff checks, two independent corrective reviews, advisory
  analysis, and final context review completed.
source_path: .harpia/tasks/future/system-one-evolution/008-multi-provider-hardening-and-regression.md
---

# Corrective Task 008-CORR-001: Provider retry and timeout preservation

## Status and authorization

- Status: promoted.
- Type: corrective.
- Authorization: The operator authorized a corrective cycle on 2026-12-08 for
  the two confirmed Medium findings from Task 008.
- Origin task:
  `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008.md`.
- Replacement task: none; this corrective task is promoted.
- Accepted corrective findings:
  - `T008-RETRY-001`
  - `HARPIA-008-REV2-MED-001`
- `HARPIA-008-REV2-MED-002` is covered by the retry correction for
  `T008-RETRY-001` and is not duplicated as separate scope.
- `T008-RETRY-002` was accepted by the operator as a residual risk and is
  explicitly excluded from this correction.
- The original task remains archived and deprecated with its full verification,
  review, analyzer, and disposition history preserved.

## Lifecycle events

```yaml
events:
- type: corrective-cycle
  root_task_id: HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008
  origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-MULTI-PROVIDER-008.md
  accepted_findings:
  - T008-RETRY-001
  - HARPIA-008-REV2-MED-001
- type: operator-correction-authorization
  date: '2026-12-08'
  summary: >-
    The operator authorized correction of the retry-classification and timeout
    preservation findings. The low Retry-After parsing finding remains accepted
    residual risk and is outside this corrective task.
- type: operator-promotion-approval
  date: '2026-12-08'
  summary: >-
    The operator approved promotion after the corrective hard gate and
    independent reviews, with the low Retry-After parsing residual accepted.
```

## Context and approved decisions

- Preserve the provider policy from the origin task:
  - three total attempts;
  - HTTP 408, 429, and 5xx retry behavior;
  - valid `Retry-After` capped at five seconds;
  - 0.5-second and 1-second fallback waits;
  - no read-timeout or ambiguous-completion retry.
- Retry exceptions must be limited to failures that are explicitly known to
  occur before complete request transmission. Broad `OSError`,
  `ConnectionError`, `TimeoutError`, write timeout, and read timeout handling
  must not be treated as safe retry evidence without a phase-aware contract.
- New generated configuration retains the approved defaults:
  - Ollaya request timeout: 120 seconds;
  - Jev request timeout: 30 seconds;
  - connection timeout: 5 seconds.
- When a valid existing configuration is re-finalized, its explicit timeout
  values must be preserved rather than silently replaced by provider defaults.
  New configuration may use the approved provider defaults.
- Provider-none behavior, keyring-only credentials, provider-neutral
  `review_findings` thresholds, public MCP schemas, and the accepted low
  `Retry-After` parsing risk remain unchanged.

## Objective

Correct the two accepted Medium deviations from Task 008 without broadening the
provider, installation, or public MCP contracts.

## Included

- Correct the Ollaya and Jev retry exception classification so ambiguous write,
  read, generic timeout, and broad untyped OS failures are not retried.
- Preserve explicit request and connection timeout values from an existing valid
  configuration during finalization.
- Keep approved defaults for newly generated Ollaya and Jev configurations.
- Add deterministic regression tests for:
  - write-timeout and generic-timeout terminal behavior;
  - safe pre-transmission retry behavior;
  - existing timeout preservation;
  - new provider-specific timeout defaults;
  - unchanged provider-neutral error handling.
- Keep the implementation and tests within the corrected findings' perimeter.

## Explicit non-goals

- Fixing `T008-RETRY-002` invalid `Retry-After` parsing; it is an
  operator-accepted residual.
- Changing retry counts, backoff values, HTTP status policy, or public MCP
  schemas.
- Automatic provider fallback.
- Changes to secret-store behavior, provider-none semantics, installation
  staging/registration compensation, update behavior, or unrelated lifecycle
  code.
- New configuration controls or database storage.
- Live provider, keyring, or external harness verification.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/decider/ollaya_client.py`
- `src/harpia/decider/jev_client.py`
- `src/harpia/install/finalization.py`
- `tests/test_ollaya_decider.py`
- `tests/test_jev_decider.py`
- `tests/test_install_mcp_resilience.py`
- Other directly affected tests only when required to preserve an existing
  contract; record any such path in the implementer report.

Do not modify public MCP schemas, `src/harpia/secret_store.py`, unrelated
provider behavior, or application-stack files.

## Acceptance criteria

- [ ] `httpx.WriteTimeout`, `httpx.ReadTimeout`, generic `TimeoutError`, broad
      `OSError`, and unclassified write failures are terminal unless a
      transport contract explicitly proves safe pre-transmission connection
      failure.
- [ ] Safe pre-transmission connection failures retain the approved bounded
      retry policy.
- [ ] The duplicate `HARPIA-008-REV2-MED-002` behavior is covered by the retry
      regression tests and is not reintroduced.
- [ ] Existing valid configuration timeout values are preserved during
      re-finalization.
- [ ] New Ollaya configuration still uses 120-second request and 5-second
      connection defaults.
- [ ] New Jev configuration still uses 30-second request and 5-second
      connection defaults.
- [ ] The accepted low `Retry-After` parsing residual remains unchanged and is
      not represented as corrected.
- [ ] All corrective task-perimeter tests pass.
- [ ] The architect's full repository suite and declared checks pass before
      review launch.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q \
  tests/test_ollaya_decider.py \
  tests/test_jev_decider.py \
  tests/test_install_mcp_resilience.py
.venv/bin/python -m ruff check \
  src/harpia/decider \
  src/harpia/install \
  tests/test_ollaya_decider.py \
  tests/test_jev_decider.py \
  tests/test_install_mcp_resilience.py
.venv/bin/python -m mypy src
git diff --check
```

The implementer does not run the complete repository suite.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
```

The architect records every command, exit code, warnings, and limitation.
Application or test changes after a passing full suite invalidate that evidence
and require a fresh architect full-suite run.

## Agents and review

- Implementer: `backend-developer`, one scoped invocation.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: selected by the canonical selector for this corrective task.
- Final context review: `context-reviewer` is required after implementation,
  verification, and independent reviews.

## Risks and open decisions

- Transport libraries may expose different exception types for connection and
  transmission phases; the implementation must not infer safe retryability from
  broad inheritance.
- Preserving an existing timeout is safer for explicit operator configuration,
  while new provider defaults remain deterministic.
- The low invalid-`Retry-After` residual remains accepted and must be reported,
  not silently fixed in this correction.
- No unresolved operator decision remains for this corrective scope.

## Completion evidence

To be filled only after corrective implementation, architect verification,
independent reviews, advisory finding analysis, operator disposition, and final
context review.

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

## Implementer report

- On 2026-12-08, the delegated `backend-developer` reported completion of the
  corrective scope without committing or invoking other agents.
- Corrective TDD evidence:
  - RED: the perimeter suite failed with 11 expected retry/timeout-preservation
    failures before the correction;
  - GREEN: the focused perimeter suite passed with 133 tests;
  - REFACTOR: retry classification and timeout-default constants were clarified;
    the focused suite remained at 133 passed.
- Implementer validation:
  - perimeter pytest: 133 passed;
  - perimeter Ruff: passed;
  - mypy: passed for 84 source files;
  - `git diff --check`: passed.
- The full repository suite, live providers, real keyrings, and harnesses were
  not run by the implementer. The accepted invalid `Retry-After` residual
  remains unchanged.

## Architect verification

- `.venv/bin/python -m pytest -q`: exit 0; 751 passed in 215.34 seconds
  (3 minutes 35 seconds), with no warnings reported by the command.
- `.venv/bin/python -m ruff check src tests`: exit 0; all checks passed.
- `.venv/bin/python -m mypy src`: exit 0; no issues in 84 source files.
- `git diff --check`: exit 0; no output.
- Verification used synthetic/fake boundaries only; no live provider, real
  keyring, external provider program, or external harness was used.

## Independent reviewer report: reviewer

- On 2026-12-08, `reviewer` completed an isolated read-only review of the
  corrective diff, active task, origin findings, acceptance criteria, context,
  and architect verification evidence. It did not rerun repository suites.
- Result: no confirmed corrective finding.
- `T008-RETRY-001` and duplicate `HARPIA-008-REV2-MED-002`: no residual
  confirmed. Isolated checks showed Ollaya and Jev retry only
  `httpx.ConnectError`/`ConnectTimeout`; write/read/generic timeout, broad
  `OSError`, and unclassified write failures were terminal.
- `HARPIA-008-REV2-MED-001`: no residual confirmed. Existing timeout values
  were preserved, while new defaults remained 120/5 for Ollaya and 30/5 for
  Jev.
- `T008-RETRY-002`: remains an accepted residual and was not represented as
  corrected; the Unicode `"²"` behavior remains unchanged.
- Reviewer limitations: no live provider, real keyring, or harness testing;
  only isolated custom checks were run.

## Independent reviewer report: reviewer-2

- On 2026-12-08, `reviewer-2` completed a separate isolated read-only review of
  the corrective task, origin findings, current repository, complete corrective
  diff, and architect verification evidence. It did not rerun repository
  suites.
- Result: no new confirmed corrective defect.
- It independently verified phase-aware retry classification, timeout
  preservation/defaults, corrective regression coverage, and that the accepted
  `Retry-After` residual remains unchanged.
- Reviewer limitation: no live provider, real keyring, external provider, or
  harness verification. It also noted that the working tree has no commit
  boundary separating the origin delivery from the corrective changes, so
  attribution of pre-existing README/template/factory changes cannot be
  independently established.

## Consolidated corrective review report

- The independent corrective reports remained isolated until this
  consolidation.
- Both reviewers found no confirmed residual for `T008-RETRY-001`,
  `HARPIA-008-REV2-MED-001`, or duplicate
  `HARPIA-008-REV2-MED-002`.
- The accepted Low `T008-RETRY-002` remains unchanged and is not described as
  corrected.
- No new deviation is pending from the corrective review. The corrective
  implementation remains subject to advisory finding analysis, operator
  disposition, final context review, and promotion.

## Corrective finding-analysis status

- The advisory `harpia_review_findings` call is required after this
  consolidation and before final operator disposition.
- Per-finding statuses, alerts, diagnostics, and limitations will be recorded
  after the call.
- Automatic correction and automatic promotion remain false.

## Advisory finding analysis

- On 2026-12-08, Harpia MCP `harpia_review_findings` was called after
  corrective-review consolidation with the two corrected finding records.
- Overall analyzer status: `human_review_required`.
- Analyzer result for `T008-RETRY-001`: status
  `human_review_required`; alerts `[]`; diagnostic
  `review_context_unavailable`; model `winnow:e4b`; automatic correction
  `false`; automatic promotion `false`.
- Analyzer result for `HARPIA-008-REV2-MED-001`: status
  `human_review_required`; alerts `[]`; diagnostic
  `review_context_unavailable`; model `winnow:e4b`; automatic correction
  `false`; automatic promotion `false`.
- `original_findings_preserved: true`.
- The analyzer outcome was advisory and context-unavailable; it did not reject
  the corrective evidence or authorize promotion. The limitation and the
  reviewers' independent no-residual reports remain recorded for operator
  disposition.

## Final context-review handoff

- On 2026-12-08, `context-reviewer` completed the required refresh-mode final
  handoff.
- Updated context paths:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/modules.md`
  - `.harpia/context/decisions.md`
  - `.harpia/context/observability.md`
- The context now records provider-owned retry classification, timeout
  preservation/defaults, sanitized provider diagnostics, and the accepted
  `T008-RETRY-002` residual.
- The architect inspected the context-only diff. `git diff --check -- .harpia/context`
  passed with no output.
- No repository tests were rerun by the context reviewer, as required by its
  contract. No application or task files were changed by that handoff.
- Context limitations remain: no live provider, keyring, external harness, or
  network verification.

## Completion evidence and promotion disposition

- Implementer corrective perimeter: 133 passed; Ruff, mypy, and diff check
  passed.
- Architect hard gate: 751 tests passed in 215.34 seconds; Ruff, mypy, and
  `git diff --check` passed.
- `reviewer`: no confirmed corrective finding.
- `reviewer-2`: no new confirmed corrective defect.
- Accepted residual: Low `T008-RETRY-002` invalid Unicode numeric `Retry-After`
  parsing remains unresolved and was explicitly accepted by the operator.
- Advisory analyzer: `human_review_required` with
  `review_context_unavailable` for both corrected records; no alerts, no
  automatic correction, and no automatic promotion. This limitation was
  recorded and did not override the independent review evidence or operator
  approval.
- Operator approval to promote was recorded on 2026-12-08.
