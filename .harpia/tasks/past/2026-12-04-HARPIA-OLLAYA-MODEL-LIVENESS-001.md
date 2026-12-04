---
signature_version: 2
task_id: HARPIA-OLLAYA-MODEL-LIVENESS-001
kind: standard
status: deprecated
date: '2026-12-04'
module: install
objective: Make installer readiness verification establish only whether the selected
  Ollaya model answers, using a nonexistent-model error as the negative control rather
  than judging answer quality.
scope_summary: Replace subjective choice:ready readiness check with an invalid-model
  control and minimal selected-model response check; add deterministic installer tests.
keywords:
- installer
- model-liveness
- ollaya
- readiness
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001.md
accepted_findings:
- harpia-ollaya-model-liveness-001-low-001
result_summary: null
verification_summary: null
source_path: null
---

## Lifecycle events

```yaml
events:
- event: corrective_cycle_authorized
  date: '2026-12-04'
  replacement_task: HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001
  accepted_findings:
  - HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001
  override: Operator explicitly requested correction of the selected-model error message and promotion after the corrective task passes the canonical gates.
  scope: Correct only the MODEL_NOT_FOUND diagnostic in the selected-model verification path.
- event: future-task-overlap-override
  date: '2026-12-04'
  override: Operator's new explicit correction/promotion request authorizes the standard corrective cycle despite the concurrent planning note in .harpia/tasks/future/README.md that asks not to modify current.md until its planned task is resolved.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-04, selected only `qa-engineer` as the optional gate, and specified that readiness means the selected model responds rather than meeting any answer-quality criterion.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (`HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001`)

## Objective

Make installation verify that the selected Ollaya model responds to a small
typed `/api/decide` request, without interpreting the semantic answer or its
confidence as a readiness judgment.

## Context and approved decisions

- Bare IPv4 endpoints normalize to HTTP port `11435`.
- Current installer readiness requires exactly `choice: ready`. The operator
  overrides that readiness criterion for this task: Harpia must test the
  difference between Ollaya's error for a nonexistent model and a response from
  the selected model; response quality is not part of installation readiness.
- The operator requested a nonexistent-model negative control. A live request
  using a well-formed typed choice payload returned HTTP 404 with
  `{"error":"model ... not found, try pulling it first","code":"MODEL_NOT_FOUND"}`.
  An earlier diagnostic payload with only one choice criterion returned HTTP
  422 `INVALID_REQUEST`; this was a malformed diagnostic request, not a model
  readiness result. The corrected request verified the expected missing-model
  error.
- Live checks to the supplied endpoint found Ollaya running and both
  `winnow:e4b` and `pplx-decider:flash` listed. The Harpia-formatted request to
  `winnow:e4b` returned `choice: unavailable`; a shorter request to that same
  model returned `choice: ready`. `pplx-decider:flash` returned `choice: ready`
  to the original question. These results establish that the subjective
  readiness question can vary; they do not establish answer quality.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Replace subjective readiness judgment in the real installer with a small
  selected-model response check and an explicit nonexistent-model negative
  control.
- Ensure the negative control identifies the Ollaya model-not-found response,
  rather than treating unrelated malformed requests as that control.
- Accept a successful selected-model response regardless of its choice value,
  confidence, or probabilities.
- Add deterministic tests for model-not-found control behavior, successful
  selected-model responses including `choice: unavailable`, and transport or
  malformed-request failures.
- Keep dry-run/readiness semantics consistent with the implemented installer
  contract where those shared paths are affected.

### Excluded

- Evaluating answer quality, confidence, probability, or model capability.
- Multiple retries or three-probe voting.
- Installing or selecting a fallback model automatically.
- Changing model recommendations, download authorization, endpoint selection,
  or global readiness policies beyond this install behavior.
- Live Ollaya calls in automated tests.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/flow.py`
- `src/harpia/install/contracts.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_flow.py`
- `tests/test_install_real.py`

No other application or governance files may be modified. This active task is
the only authorized task-file change.

## Acceptance criteria

- [x] Installer sends a well-formed minimal typed request to a deliberately
  nonexistent model and recognizes Ollaya's explicit model-not-found result as
  the negative control.
- [x] Installer sends a minimal typed request to the selected model and accepts
  a successful response without requiring `choice: ready` or evaluating answer
  content, confidence, or probabilities.
- [x] A `choice: unavailable` response from the selected model does not by itself
  fail readiness.
- [x] Network/transport failures and malformed requests/responses remain
  distinguishable from a successful model response; they are not silently
  converted to readiness success.
- [x] Configuration is persisted only after the selected-model response check
  succeeds.
- [x] Automated tests use fakes and do not call the supplied live Ollaya
  endpoint.
- [x] Existing installer authorization, staging, rollback, and registration
  behavior is unchanged.

## Verification

- `uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

## Optional gate selection

- Operator selected only `qa-engineer`; no other optional gate is selected.
- This is a direct operator selection, so automated Ollaya gate selection is
  not invoked and cannot broaden the selected gate set.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, and `design-reviewer`.
- Ollaya gate answers: not requested; operator selected the gate directly.
- Suggested gates: `qa-engineer`
- Operator confirmation for unclear results: not applicable.
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.

## Worktree plan

Not parallelized. Installer implementation and tests have overlapping
responsibility and will be handled in one task.

## Risks and open decisions

- The operator explicitly overrides the existing `choice: ready` acceptance
  rule to make readiness a liveness check only. This task must not be presented
  as validating model answer quality.
- Do not classify arbitrary HTTP, transport, or malformed-response failures as
  proof that the selected model is alive. Only a successful selected-model
  response qualifies; the negative control must specifically identify
  `MODEL_NOT_FOUND`.
- No numeric confidence/probability threshold is authorized.

## Completion evidence

Fresh verification after the authorized correction:

- `uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py` — exit 0; 79 passed.
- `uv run pytest` — exit 0; 460 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 81 source files.
- `git diff --check` — exit 0.

The earlier full-suite run exited 1 with 457 passed and 3 failures because two
fake gateways did not implement the new negative control. The operator
explicitly blocked progression and authorized the appended correction; those
test fakes were fixed and all declared tests now pass. QA personally reran the
focused suite and full suite and confirmed the results. Reviewer reports did not
rerun tests independently.

The TDD regression initially failed while `choice: ready` was still required,
then passed with the liveness behavior. Ruff initially reported import ordering
in the two appended test files; import-only fixes were applied, and Ruff passed
afterward. No live Ollaya call was made during automated verification.

## Deviation report and operator disposition

### Confirmed deviations

#### HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001 — Selected-model not-found diagnostic is mislabeled

- **Severity:** Low
- **Source:** `reviewer` finding R1; independently corroborated by
  `reviewer-2` finding RV2-01.
- **File and line:** `src/harpia/install/installer.py:591-599`;
  related normalization is in `src/harpia/install/flow.py:223-233`.
- **Violated criterion:** Acceptance criterion 4 requires useful distinction
  among failure responses and successful selected-model responses. The selected
  model's `MODEL_NOT_FOUND` is not accepted as success, but the installer labels
  it as a transport failure rather than a model-not-found failure.
- **Evidence:** `ModelNotFoundError` raised by the HTTP adapter is caught by
  the broad `except Exception` in `Installer._verify` and wrapped as
  `RealInstallError("Ollaya selected-model transport failed")`. The flow path
  propagates model-not-found and transport exceptions differently.
- **Cause:** Selected-model exception handling does not handle
  `ModelNotFoundError` explicitly, and the installer and planning flow have
  separate error-normalization paths.
- **Impact:** A missing selected model still fails closed, but the diagnostic
  misidentifies the cause and the two paths report failures inconsistently.
- **Potential solution:** Handle `ModelNotFoundError` explicitly and align
  installer/flow error mapping without changing the liveness acceptance rule.
- **Disposition:** Pending operator decision; neither reviewer report
  authorizes an automatic corrective change.

### Rejected and out-of-scope observations

- **Rejected reviewer-1 R2 claim:** The requested local architect file does
  contain the full-suite hard gate at `.opencode/agents/architect.md:186-190`.
  The file is Git-ignored by `.gitignore:11`, so it is intentionally absent from
  the tracked diff; the current local file was structurally read and verified.
- **Out-of-scope informational observations from reviewer-2:** The bootstrap
  warm-up prompt still contains old “ready” wording but its answer is not
  evaluated; the negative-control model identifier is duplicated; and
  `_request` error-classification changes affect other Ollaya calls while
  preserving their failure behavior. None is an acceptance blocker.
- The direct governance edit skipped its separate governance review cycle by
  explicit operator direction, as recorded above. This is not reported as a
  passed review.

### Review evidence and limitations

- `reviewer` and `reviewer-2` completed isolated read-only reviews; neither
  received the other's report.
- `qa-engineer` completed the selected gate and independently reran the
  focused 79-test command and full 460-test suite, plus Ruff, mypy, and
  `git diff --check`; all passed.
- `reviewer-2` identified its model as `mimo-v2.6-pro`. Implementer and
  reviewer-1 model-family identities are unknown, so full model-family
  diversity is not claimed.
- The task is awaiting the operator's disposition of finding
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001`. No promotion or context-reviewer
  handoff has occurred.

## Operator-authorized corrective append — 2026-12-04

The operator explicitly directed that failing tests must block progression and
authorized appending this correction scope to the active task and reusing the
same `python-implementer` session. This overrides the normal corrective-cycle
requirement to deprecate this task and create a separate correction-only task;
the original task history above remains unchanged.

### Confirmed verification failure

- `uv run pytest` exited 1: 457 passed, 3 failed.
- Two failures are in `tests/test_install_lifecycle_stage1_stage2.py`; one is in
  `tests/test_mcp_runtime_corrections.py`.
- Their fake gateways return a successful `DecisionVerification` for every
  model and do not simulate `ModelNotFoundError` for the newly required
  `harpia-installer-nonexistent-model` negative control. As a result, the
  installer aborts before the behavior those tests intend to exercise.
- These are not accepted residuals. The full suite must pass before review or
  promotion. The original implementation's test scope was incomplete.

### Appended correction scope

- Extend the permitted test files to include:
  - `tests/test_install_lifecycle_stage1_stage2.py`
  - `tests/test_mcp_runtime_corrections.py`
- Update the relevant fake gateways to simulate the explicit
  `MODEL_NOT_FOUND` negative-control response and preserve success responses for
  selected models.
- Do not alter production behavior, weaken the negative-control requirement, or
  change unrelated tests.

### Appended acceptance and verification

- [x] Both affected fake gateways simulate `MODEL_NOT_FOUND` only for the
  deliberate nonexistent-model control.
- [x] The affected lifecycle and MCP tests reach and verify their intended
  behavior.
- [x] All original acceptance criteria remain applicable.
- [x] The complete test suite passes; no failing test is waived or treated as
  out of scope.

Re-run:

- `uv run pytest tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

### Governance override and validation record

The operator also explicitly authorized direct governance edits to
`libraries/agents/architect.md` and `.opencode/agents/architect.md` to make the
full-suite test gate durable. This governance-only change adds no application
behavior. Its scope is the hard rule that all declared tests, including the
full suite, must pass before reviews or promotion; test failures cannot be
waived because focused checks pass. The separate governance review cycle was
skipped by operator direction. The architect will structurally verify both
agent files and this appended task record. The implementation and its required
independent reviews/gate are not skipped.
