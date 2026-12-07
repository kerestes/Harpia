---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-BOUNDARY-004
kind: standard
status: deprecated
date: '2026-12-07'
module: decider
objective: Implement a provider-neutral System One decision contract and preserve
  Ollaya runtime behavior.
scope_summary: Extract neutral decision types and normalize Ollaya responses while
  preserving /api/decide; no Jev implementation.
keywords:
- decider
- ollaya
- provider-neutral
- system-one
origin_task: null
replacement_task: HARPIA-SYSTEM-ONE-BOUNDARY-004-CORR-001
accepted_findings:
- r2
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Provider-neutral System One boundary

## Lifecycle events

```yaml
events:
- type: operator-authorization
  date: '2026-12-07'
  summary: >-
    The operator authorized launching the canonical development cycle provided
    no implementation-affecting open questions remained. After reviewing the
    provider documentation and synthetic live API results, the operator approved
    the proposed contract direction and authorized launch.
- type: manual-gate-selection
  date: '2026-12-07'
  summary: >-
    Harpia MCP select_gates was called with the registered optional gate IDs
    available in this project's configured agent inventory and the repository
    directory, but returned an error without gate answers. Based on task scope,
    qa-engineer is selected manually as the relevant acceptance/regression gate.
    No MCP public schema or protocol adapter changes are in scope; this manual
    selection is not represented as a selector result.
- type: verification-blocker
  date: '2026-12-07'
  summary: >-
    The architect full-suite hard gate failed: 684 passed and one unrelated
    installer continuation-state assertion failed because provider is now in
    the serialized mapping. Per canonical policy, review launch and promotion
    are blocked pending explicit operator authorization for a correction and
    passing required tests.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    After the full-suite failure, the operator explicitly authorized appending a
    correction-only scope to this task and re-invoking backend-developer. This
    overrides the normal requirement to deprecate/archive this task and create a
    separately signed corrective task. The task identity and original report are
    preserved; no new signed header is created. The override is limited to
    aligning the stale continuation-state test with the already-approved
    provider field, then rerunning required verification. No installer
    production behavior change is authorized.
- type: operator-corrective-cycle
  date: '2026-12-07'
  summary: >-
    After receiving the consolidated reports and advisory analysis, the operator
    authorized a new corrective cycle for finding R2 only. This task is
    deprecated and replaced by HARPIA-SYSTEM-ONE-BOUNDARY-004-CORR-001. Finding
    R1 remains unresolved and was not included in the replacement scope.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator requested implementation on 2026-12-07, conditional on no remaining open questions, then approved the evidence-based contract direction and authorized the canonical development cycle.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (`HARPIA-SYSTEM-ONE-BOUNDARY-004-CORR-001`)
- Accepted findings: `r2` only. `R1` remains unresolved and is not included in the corrective scope.
- Planned-task source: `.harpia/tasks/future/system-one-evolution/004-provider-neutral-system-one-boundary.md`; that planning card remains unchanged.
- Correction authorization: On 2026-12-07, the operator authorized a correction-only append to this task and a second backend-developer invocation, overriding the separate corrective-task/archive convention for this narrowly bounded correction.

## Objective

Introduce provider-neutral decision result types and a typed normalization boundary so application/use-case contracts no longer import Ollaya-named decision types, while retaining the existing Ollaya runtime route and observable behavior.

## Context and approved decisions

- Dependency Task 002 is promoted and centralizes provider construction and unavailable-provider behavior.
- `DecisionService` currently imports `Decision` and `MultiChoiceDecision` from `ollaya_client.py`; `sequential.py` and use cases also import decision variants from that provider module.
- Ollaya currently calls `/api/decide`; this task must keep that route.
- Official TypeSafe System One documentation describes `choice` criteria as a mapping from choice IDs to descriptions, `score` criteria as an ordered list whose index defines the level, and `noul` as a probability of true/yes. Responses identify the effective model and provide usage counts.
- Official Ollaya documentation describes `/v1/systemone` as TypeSafe-compatible, while `/api/decide` adds native fields such as truncation and timing metadata.
- Exploratory pre-cycle checks on 2026-12-07 used synthetic data only: `POST /api/decide` and `POST /v1/systemone` at `http://100.84.71.9:11435` each returned HTTP 200 for `choice`, `score`, and `noul` using `decider:0.8b`; `POST https://api.typesafe.ai/v1/systemone` returned HTTP 200 for the same synthetic question types, requested as `jev-latest`, and reported `jev-1.14.0` as the responding model. `GET /v1/models` also returned HTTP 200. The `JEV_API` environment variable was present and used only as a bearer credential; its value was not printed, logged, or persisted. These samples are design evidence, not comprehensive provider compatibility or acceptance tests.
- Approved normalization direction:
  - Keep typed question/result semantics internal and provider-neutral; wire-format translation belongs to the provider adapter.
  - Preserve internal choice IDs end to end; map IDs to provider choice keys and map returned keys back to those IDs.
  - Preserve score level ordering; index zero is the first internal level and adapters must not reorder it.
  - Treat the response model as the model that actually answered, allowing it to differ from the requested alias.
  - Normalize input/output token counts when present; keep provider-specific timing/metadata optional and do not invent absent values.
  - Missing optional provider fields do not invalidate otherwise valid responses; malformed answers, missing requested answers, truncation, and choices outside the supplied options remain fail-closed.
  - Do not normalize model quality, confidence meaning, or confidence thresholds across providers.
- Relevant context: `.harpia/context/index.md`, `current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`.

## Scope and non-goals

### Included

- Move or define decision/result models under a provider-neutral decider contract module and update direct imports in `DecisionService`, sequential execution, and directly related use cases.
- Keep provider transport, HTTP/wire parsing, and Ollaya-specific failures inside `ollaya_client.py`.
- Translate the existing internal option representation into Ollaya's current wire request without exposing provider wire types through use-case contracts.
- Normalize Ollaya choice, score, noul, model identity, token usage, and optional timing metadata into the neutral result contract.
- Preserve `/api/decide`, configured endpoint/model/timeout behavior, use-case semantics, and existing public MCP result schemas.
- Add deterministic tests for provider-neutral imports/contracts, choice-ID round-tripping, score ordering/semantic mapping, alias-to-effective-model responses, usage/timing presence and absence, and malformed-response fail-closed behavior.

### Excluded

- Implementing a Jev runtime provider or changing global provider configuration.
- Authentication, keyring/secret-store behavior, model discovery, retries, or provider fallback.
- Migrating Ollaya runtime calls to `/v1/systemone`.
- Changing public MCP schemas, confidence thresholds, use-case policies, or catalog semantics.
- Re-running live API calls as part of implementation verification; pre-cycle synthetic evidence is recorded above. Tests must remain deterministic and offline.

## Permitted files

- `.harpia/tasks/current.md` for cycle evidence and disposition.
- `src/harpia/decider/`.
- Directly related imports in `src/harpia/engine/` only where needed to consume neutral decision types.
- `tests/test_ollaya_decider.py`.
- `tests/test_decider.py`.
- Directly related focused tests only when required to verify neutral type integration.

Do not modify configuration, installer, MCP public schemas, catalog resources, or unrelated code/context.

## Acceptance criteria

- [x] Application/use-case code imports decision contracts from a provider-neutral module, not from `ollaya_client.py`.
- [x] `DecisionService` depends only on the provider-neutral client/result contract.
- [x] Ollaya runtime continues to call `/api/decide` with configured endpoint/model/timeout and preserves existing decision behavior.
- [x] Choice option IDs are translated and mapped back without loss or substitution.
- [x] Score list order and internal level semantics are preserved exactly.
- [x] A response may report a model different from the requested alias; the normalized model identifies the responding model.
- [x] Input/output token counts are normalized when supplied, while absent usage/timing/provider metadata remains optional.
- [x] Valid responses do not fail solely because optional provider fields are absent.
- [x] Missing, malformed, truncated, unexpected-type, incomplete, or out-of-options answers fail closed.
- [x] No provider-specific HTTP response/request types or Ollaya-named decision models leak into use-case contracts.
- [x] Public MCP schemas and the explicitly excluded provider/configuration behavior are unchanged.

## Verification

Every declared test command is a hard gate. A failure blocks review launch and promotion.

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q \
  tests/test_ollaya_decider.py \
  tests/test_decider.py \
  tests/test_decide_stack.py \
  tests/test_gate_selection.py \
  tests/test_review_findings.py
```

Expected: all tests pass, including the new deterministic neutral-contract and Ollaya compatibility regressions.

### Architect full-suite gate — FAILED

```bash
.venv/bin/python -m pytest -q
```

Actual: failed with 684 passed and 1 failed in 188.19s. Failure:
`tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields` expected
`ContinuationState.as_mapping()` to omit `provider`, but
`src/harpia/install/continuation_state.py` includes it. These files are outside
this task's whitelist and are not changed in this task diff. This is a hard-gate
failure: do not launch reviews/gates or promote until the operator authorizes a
correction and the required test commands pass.

After the explicitly authorized test-only correction, the same full-suite command
was rerun and passed: 685 passed in 192.91s.

### Other checks

```bash
.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine tests
.venv/bin/python -m mypy src
git diff --check
```

Expected: each command exits 0. Record exact output, exit code, warnings, and limitations.

### Post-suite boundary

After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in this task. Supplemental tests may run only in isolated `/tmp/opencode/HARPIA-SYSTEM-ONE-BOUNDARY-004/` workspaces without modifying the repository. Any application/test edits after the passing full suite invalidate that evidence and require the architect to rerun it before promotion.

## Optional gate selection

Harpia MCP `select_gates` was called after this signed task was written with `qa-engineer`, `security-reviewer`, `mcp-specialist`, and `database-reviewer` and the repository directory. It returned an error without gate answers. Manual handling selected only `qa-engineer`, because acceptance behavior and regression verification are directly in scope. This is a manual selection, not a successful selector result; the other gates were not selected.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: R2 and R1 each returned `human_review_required`; both had empty alerts and diagnostic `review_context_unavailable`. See complete advisory output recorded below.
- Finding-analysis limitations: advisory result is uncertain/insufficient to resolve either finding; operator disposition is required.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`.
- Ollaya gate answers: unavailable; selector call errored without answers.
- Suggested gates: manual selection `qa-engineer` only.
- Operator confirmation for unclear results: not applicable; manual selection contains no `unclear` answer.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review, before promotion.
- Check registered resource, project configuration, harness availability, permissions/scopes, and model availability before each agent invocation. The implementer receives only this task's file whitelist; reviewers/gates are read-only.
- If distinct reviewer/implementer model families cannot be verified, disclose that limitation; do not claim model-family diversity.

## Worktree plan

Not parallelized. This task changes a shared decision contract and overlapping import/test surfaces; use the current repository worktree under the active Git policy.

## Risks and open decisions

- No implementation-affecting contract questions remain after the approved documentation/test-based decisions above.
- The live calls were bounded synthetic contract probes, not a broad interoperability, performance, or model-quality evaluation.
- Jev quality/confidence calibration is not interchangeable with Ollaya and remains outside this task.

## Completion evidence

Implementer report: added `src/harpia/decider/contracts.py`; moved application-facing result imports to neutral contracts; allowed effective model identity and missing optional metadata; added deterministic Ollaya tests. No Jev runtime, live API calls, context edits, or task promotion.

Architect verification:

- `.venv/bin/python -m pytest -q tests/test_ollaya_decider.py tests/test_decider.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_review_findings.py` — exit 0; 54 passed in 1.62s.
- `.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine tests` — exit 0; all checks passed.
- `.venv/bin/python -m mypy src` — exit 0; no issues in 82 source files.
- `git diff --check` — exit 0; no output.
- `.venv/bin/python -m pytest -q` — exit 1; 684 passed, 1 failed in 188.19s. Failing test: `tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields` at line 176. It asserts the continuation-state mapping omits `provider`; current `ContinuationState.as_mapping()` includes `provider`. The failing test and implementation are outside the approved whitelist and unchanged by this task. The failure is not waived or reclassified as out of scope.

The reviewer pair and manually selected QA gate completed after the corrected full-suite pass. Advisory finding analysis was still pending at the time of this report; context review and promotion remain blocked on operator disposition.

## Deviation report and operator disposition

The first full-suite run failed as recorded above. Following the operator-authorized correction-only append, the stale test was corrected and the complete suite passed on rerun. Review, advisory finding analysis, context review, and promotion may now proceed; the original failed run remains recorded as historical evidence.

## Operator-authorized correction-only append (2026-12-07)

### Failure analysis and verified cause

The failing assertion in `tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields` compares the complete set of serialized continuation-state keys against a legacy list that excludes `provider`. The already-promoted Task 003 explicitly added the provider field to `ContinuationState`, requires it to cross the managed continuation boundary, and validates it during deserialization. Current `ContinuationState.as_mapping()` includes `"provider": self.provider`; the failing test's expected set was not updated. The active task diff does not modify either installer production code or this test. The discrepancy is therefore a stale test expectation, not evidence that the neutral decider change altered continuation behavior.

### Authorized correction scope

- Objective: align the single stale regression assertion with Task 003's approved continuation-state contract while retaining its guarantee that credentials/secrets are not serialized.
- Permitted correction file: `tests/test_mcp_runtime_corrections.py` only.
- Non-goals: no changes to `src/harpia/install/`, continuation-state behavior, credentials, configuration, or any unrelated test.
- Acceptance:
  - [x] The continuation round-trip test expects the explicit non-secret `provider` field required by Task 003.
  - [x] The test continues to assert the complete serialized field set and round-trip behavior; no credential or secret field is added or permitted.
  - [x] The focused correction test and all task-perimeter and full-suite verification commands pass.
- Implementer: `backend-developer`, re-invoked after this append.
- QA gate: retain the manually selected `qa-engineer` gate; its review must include this correction-only diff and fresh evidence.
- The normal separate corrective-task/archive step was skipped only under the explicit operator override above. The original task identity and prior failed verification evidence remain preserved.

### Correction verification

Implementer must run the correction test and original task-perimeter tests, but not the full suite:

```bash
.venv/bin/python -m pytest -q tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields
.venv/bin/python -m pytest -q \
  tests/test_ollaya_decider.py \
  tests/test_decider.py \
  tests/test_decide_stack.py \
  tests/test_gate_selection.py \
  tests/test_review_findings.py
```

Architect must rerun the full suite after those pass:

```bash
.venv/bin/python -m pytest -q
```

Also rerun and record the task's declared Ruff, mypy, and `git diff --check` commands. Every declared test command remains a hard gate. Do not start reviews/gates or promotion if any required test fails.

### Architect verification after correction

- `.venv/bin/python -m pytest -q tests/test_mcp_runtime_corrections.py::test_state_round_trip_has_no_secret_or_credential_fields` — exit 0; 1 passed in 0.31s.
- `.venv/bin/python -m pytest -q tests/test_ollaya_decider.py tests/test_decider.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_review_findings.py` — exit 0; 54 passed in 1.63s.
- `.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine tests` — exit 0; all checks passed.
- `.venv/bin/python -m mypy src` — exit 0; no issues in 82 source files.
- `git diff --check` — exit 0; no output.
- Implementer RED/GREEN report: the correction test first failed because the serialized `provider` key was unexpected; after updating the exact expected key set, it passed. No installer production code changed.
- `.venv/bin/python -m pytest -q` — exit 0; 685 passed in 192.91s (3:12).
- The full-suite hard gate passed after correction. The initial failed result remains preserved above and was not waived.
- Independent reviewer pair and manually selected QA gate completed. Consolidated reports and the ordered deviation report are recorded below.

## Independent review reports and consolidated deviation report

### Isolated reports

- `reviewer`: completed independently; no objective findings. Inspected full diff, including the neutral contracts module and test-only append. Reported effective model `openai/gpt-6-luna`; model family was not exposed.
- `reviewer-2`: completed independently; one Low finding, `R1`, recorded below. Reported `GPT-6 Luna`; model family was not explicitly exposed.
- `qa-engineer`: completed; no applicable QA finding. Confirmed the appended correction remains test-only and aligns with promoted Task 003 continuation-state behavior. No tests were rerun by the gate.
- Initial reports were collected independently; no reviewer received another reviewer's report before completing.
- Model-family diversity is not established: model-family identity was unavailable, and no claim of cross-family review is made.

### Ordered deviation report

#### Medium

**R2 — Use case still imports and classifies Ollaya-specific failures**

- **Source:** Architect inspection against the task whitelist and included scope.
- **File and line:** `src/harpia/engine/use_cases/review_findings.py:18-23, 219-234`.
- **Violated criterion:** Included scope at `.harpia/tasks/current.md:105`, which places Ollaya-specific failures inside `ollaya_client.py`, and the objective of a provider-neutral application boundary.
- **Evidence:** `review_findings.py` imports `OllayaError`, `OllayaHTTPError`, `OllayaModelError`, and `OllayaStateTruncatedError`, then maps those concrete provider exceptions to use-case diagnostics.
- **Cause:** The change moved decision result types but left the existing error classification coupled to provider-specific exception classes.
- **Impact:** Failure handling in this use case is not provider-neutral; a future adapter would require provider-specific branching or a translation step. This path was not changed by the implementation.
- **Potential solution:** Define provider-neutral decider failure categories at the runtime boundary and preserve the existing externally observed diagnostic mapping at the use-case boundary; verify compatibility before changing diagnostic strings.
- **Disposition:** Pending operator disposition; not corrected or accepted as residual. This is an architect-identified scope deviation, not a finding reported by the independent reviewer pair or QA gate.

#### Low

**R1 — Empty choice-option sets accept arbitrary answers**

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/decider/ollaya_client.py:143-148`.
- **Violated criterion:** Acceptance criterion at `.harpia/tasks/current.md:140`: out-of-options answers fail closed.
- **Evidence:** `allowed` is built from supplied option IDs, but membership is checked only when `allowed` is truthy. With no supplied options, any nonblank choice accepted by `_parse` is returned.
- **Cause:** The guard treats an empty allowed set as disabling validation.
- **Impact:** A `choice` call with no options can return an answer that was not among supplied options, contrary to the approved fail-closed criterion. Review did not establish a current production call path that supplies an empty set; the public client method and direct test usage permit it.
- **Potential solution:** Reject a choice request with no options or always require returned choice membership in the supplied set.
- **Disposition:** Pending operator disposition; not corrected or accepted as residual.

### Other observations and dispositions

- The original full-suite failure was corrected under the operator's explicit same-task append override. The changed assertion now includes the approved non-secret `provider` field while retaining its exact field-set and round-trip checks. This is resolved by the authorized correction; no production installer code changed.
- Live API probes were pre-cycle synthetic evidence only, not comprehensive interoperability verification.
- No other confirmed deviations were reported by reviewer or QA. The reports' limitations remain recorded above.

## Advisory finding analysis

- Finding-analysis status: human_review_required.
- Finding-analysis results:
  - `R2` (position 0): `human_review_required`; alerts `[]`; diagnostic `review_context_unavailable`; dimensions: evidence_relation `aligned` (0.8988 dominant, 0.8308 margin), scope_relation `within` (0.5561, 0.1903), reachability `reachable` (0.8994, 0.8523), solution_proportionality `proportionate` (0.4828, 0.0798), criterion_relation `mismatch` (0.7147, 0.4618). Model `winnow:e4b`; latency 777.4037509952905 ms; timings total 483293500, eval 482728700; token usage null.
  - `R1` (position 1): `human_review_required`; alerts `[]`; diagnostic `review_context_unavailable`; dimensions: evidence_relation `aligned` (0.8756 dominant, 0.8144 margin), scope_relation `within` (0.7457, 0.6045), reachability `reachable` (0.854, 0.7955), solution_proportionality `proportionate` (0.4915, 0.2655), criterion_relation `aligned` (0.803, 0.6412). Model `winnow:e4b`; latency 1325.3583460027585 ms; timings total 456217300, eval 455676300; token usage null.
- Finding-analysis limitations: `review_context_unavailable` leaves both results requiring human review; this advisory operation did not resolve or modify either finding and did not trigger correction or promotion.
- Automatic correction: false.
- Automatic promotion: false.
