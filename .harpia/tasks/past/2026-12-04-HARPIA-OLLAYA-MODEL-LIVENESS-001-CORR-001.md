---
signature_version: 2
task_id: HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-04'
module: install
objective: Report a selected Ollaya model's explicit MODEL_NOT_FOUND response as model-not-found
  rather than transport failure.
scope_summary: Correct the installer diagnostic for a missing selected model and add
  a focused regression test.
keywords:
- corrective
- diagnostics
- installer
- ollaya
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-OLLAYA-MODEL-LIVENESS-001.md
replacement_task: null
accepted_findings:
- harpia-ollaya-model-liveness-001-low-001
result_summary: Corrected the selected-model MODEL_NOT_FOUND diagnostic. Operator
  approved promotion and accepted the untested negative-control rejection paths as
  a Low residual.
verification_summary: 18 focused tests and 462 full-suite tests passed; Ruff, mypy
  (81 source files), and git diff --check passed.
source_path: null
---

## Lifecycle events

```yaml
events:
- event: operator-authorized-corrective-cycle
  date: '2026-12-04'
  origin_task: .harpia/tasks/past/2026-12-04-HARPIA-OLLAYA-MODEL-LIVENESS-001.md
  accepted_findings:
  - HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001
  authorization: The operator requested correcting the selected-model error message and then promoting the task after the canonical gates pass.
- event: future-task-overlap-override
  date: '2026-12-04'
  override: Operator's explicit correction/promotion request authorizes this corrective task despite the concurrent planning note in .harpia/tasks/future/README.md that asks not to modify current.md until its planned task is resolved.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator explicitly authorized correction of the selected-model `MODEL_NOT_FOUND` diagnostic and requested promotion after the canonical cycle passes.
- Origin task: `.harpia/tasks/past/2026-12-04-HARPIA-OLLAYA-MODEL-LIVENESS-001.md`
- Replacement task: none

## Objective

Correct the selected-model `MODEL_NOT_FOUND` diagnostic so the installer reports
the actual cause rather than labeling it a transport failure.

## Context and approved decisions

- The original liveness task is archived at
  `.harpia/tasks/past/2026-12-04-HARPIA-OLLAYA-MODEL-LIVENESS-001.md`.
- The operator accepted only finding
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001` for this corrective scope.
- Current behavior is fail-closed: a missing selected model aborts installation,
  but `Installer._verify` reports it as a transport failure. The planning flow
  propagates model-not-found differently.
- The operator requested correcting the message; do not broaden this task into
  changes to the liveness rule or unrelated flow error handling.
- The operator's new explicit correction/promotion instruction overrides the
  planning-only note in `.harpia/tasks/future/README.md` that otherwise asks not
  to modify the current task before its planned overlap is resolved. That
  README change is outside this task and must remain untouched.

## Scope and non-goals

### Included

- Handle `ModelNotFoundError` explicitly in the selected-model branch of
  `Installer._verify`.
- Return a clear `RealInstallError` diagnostic that identifies the selected
  model as not found, not as a transport failure.
- Add a deterministic regression test that distinguishes model-not-found from
  transport failure.

### Excluded

- Changing the negative-control behavior or readiness acceptance contract.
- Changing dry-run flow error mapping or general Ollaya error normalization.
- Changing HTTP/network behavior, model selection, retry logic, or configuration.
- Modifying the concurrent `.harpia/tasks/future/README.md` change or its
  planned task.

## Permitted files

- `src/harpia/install/installer.py`
- `tests/test_install_onboarding.py`

No other application or governance files may be modified in this corrective
cycle.

## Acceptance criteria

- [x] A selected-model `ModelNotFoundError` produces a specific “model not found”
  diagnostic and is not labeled as a transport failure.
- [x] Actual transport errors retain their transport-failure diagnostic.
- [x] Negative-control `MODEL_NOT_FOUND` still permits the selected-model probe;
  no other response qualifies as the negative control.
- [x] Deterministic tests cover both model-not-found and transport-failure
  diagnostics.
- [x] No unrelated readiness or installation behavior changes.
- [x] Every declared test command, including the complete suite, passes before
  review or promotion.

## Verification

- `uv run pytest tests/test_install_onboarding.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

## Optional gate selection

- The operator previously selected only `qa-engineer` for this liveness task;
  carry that explicit selection into this narrow corrective cycle.
- No other optional gate is selected.
- This is a direct operator selection; automated Ollaya gate selection is not
  invoked.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gate: `qa-engineer`
- Context reviewer: required after correction, tests, and reviews, before
  promotion.

## Worktree plan

Not parallelized. The correction and its focused regression test share the same
behavior boundary.

## Risks and open decisions

- The correction must preserve the existing fail-closed behavior and only make
  its diagnostic accurate.
- The original finding is limited to error classification/message. The broader
  flow-normalization inconsistency remains out of scope unless separately
  authorized.
- The concurrent future-task README change remains untouched; its overlap note
  was explicitly overridden only to permit this corrective task.

## Completion evidence

Fresh verification after correction:

- `uv run pytest tests/test_install_onboarding.py` — exit 0; 18 passed.
- `uv run pytest` — exit 0; 462 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 81 source files.
- `git diff --check` — exit 0.

The implementer used TDD: the regression first reproduced the misleading
transport diagnostic, then passed after the explicit `ModelNotFoundError`
handling. Ruff initially reported one overlong test line; formatting was
corrected and all declared checks passed afterward. No live Ollaya call was
made.

## Deviation report and operator disposition

### Confirmed deviations

#### HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001 — Negative-control rejection paths lack deterministic coverage

- **Severity:** Low
- **Source:** `reviewer-2` finding F-03.
- **File and line:** `src/harpia/install/installer.py:578-589`;
  corresponding planning-flow guard is `src/harpia/install/flow.py:214-221`.
- **Related criterion:** Acceptance criterion 3 says no response other than
  `MODEL_NOT_FOUND` qualifies as the negative control. The implementation meets
  this behavior by inspection; the finding is specifically a test-coverage gap.
- **Evidence:** Existing fakes raise `ModelNotFoundError` for the control model,
  exercising the expected pass path, but no deterministic test asserts that a
  successful response or a different error from the control fails closed and
  prevents the selected-model probe.
- **Cause:** The corrective task only added tests for selected-model error
  diagnostics; negative-control rejection coverage was not included.
- **Impact:** Current code fails closed by inspection, but a future regression
  that accepts an invalid control response could weaken readiness without a
  focused test catching it.
- **Potential solution:** Add a fake-gateway regression for a successful or
  non-`MODEL_NOT_FOUND` control response and assert the selected-model call is
  not made.
- **Disposition:** Pending operator decision. No additional correction has been
  authorized.

### Informational and out-of-scope observations

- **CORR-001-INFO-001 — Corrective delta is combined with origin changes.**
  Source: `reviewer-2` F-01. The origin and corrective changes remain uncommitted
  in one worktree, so Git alone cannot prove a corrective-only delta.
  Reviewer-2 found file modification-time ordering consistent with the task
  whitelist, but noted that timestamps are corroborating, not tamper-proof,
  evidence. Disposition: informational limitation recorded; no fix requested.
- **CORR-001-INFO-002 — Transport assertion regex is broad.**
  Source: `reviewer-2` F-04. The parametrized transport test matches
  `"transport failed"` rather than the full selected-model diagnostic. The
  paired `not found` case still distinguishes the regression under review.
  Disposition: accepted as non-blocking; optional tightening only.
- **CORR-001-INFO-003 — Planning-flow error typing remains different.**
  Source: `reviewer-2` F-05. The planning flow propagates
  `ModelNotFoundError`, whereas the real installer maps it to `RealInstallError`.
  The corrective task explicitly excludes flow normalization. Disposition:
  out of scope; no change authorized.
- **Rejected attribution claim from reviewer-2 F-02:** The
  `OllayaResponseError` selected-model mapping was already present before this
  corrective cycle; the correction added only the explicit
  `ModelNotFoundError` handler. It is not a corrective-scope expansion.
- **Concurrent out-of-scope change:** `.harpia/tasks/future/README.md:71-86`
  remains modified in the worktree and was not changed by this corrective task.
  The task records the operator's explicit override of its note about modifying
  `current.md`; no part of that future-task planning change is included here.

### Review evidence and limitations

- `reviewer` and `reviewer-2` completed isolated read-only reviews; neither
  received the other's report.
- `qa-engineer` completed the selected gate with no applicable QA finding and
  independently reran the focused and full test suites, Ruff, mypy, and
  `git diff --check`; all passed.
- `reviewer-2` independently reran `git diff --check`; it did not rerun
  pytest/Ruff/mypy. `reviewer-1` did not independently rerun the verification
  commands. Fresh test evidence is from the architect and QA gate.
- Reviewer-2 identified its model as `mimo-v2.6-pro`; implementer and
  reviewer-1 model-family identities are unknown. Full model-family diversity
  is not claimed.
- At the initial review report, the task awaited operator disposition of
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001`; the disposition and
  subsequent promotion are recorded below.

### Operator disposition — 2026-12-04

- The operator approved promotion and accepted
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001` as a residual test
  coverage gap.
- This finding is accepted, not corrected. The negative-control failure
  behavior is verified by code inspection and remains fail-closed; a focused
  regression test for invalid negative-control responses is deferred.
- At approval time, the context-reviewer handoff and architect diff review
  remained required; their completion is recorded below.

### Final context handoff and promotion

- `context-reviewer` updated `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, and `.harpia/context/decisions.md` to
  reflect the liveness-only verification contract, the corrected missing-model
  diagnostic, and the accepted Low coverage residual. It reported no
  deviation.
- The architect inspected the context diff and confirmed the facts match the
  implementation, approved liveness behavior, verification evidence, and
  operator disposition. `git diff --check` passed after the handoff.
- The operator approved promotion while accepting
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-CORR-001-LOW-001` as a residual coverage
  gap. It remains accepted and not corrected.
- Task promoted on 2026-12-04. The independent Low finding
  `HARPIA-OLLAYA-MODEL-LIVENESS-001-LOW-001` is resolved by this correction.
