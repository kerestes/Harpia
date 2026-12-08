---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-JEV-INSTALLATION-ONBOARDING-007
kind: standard
status: promoted
date: '2026-12-08'
module: install
objective: Integrate explicit Jev selection and secure credential enrollment into
  the Linux installation lifecycle while preserving Ollaya, none, and existing staging
  behavior.
scope_summary: Add Jev onboarding with keyring reuse, hidden credential entry, authenticated
  model discovery, explicit model selection, typed readiness, non-secret continuation/configuration,
  and credential-preserving failure behavior.
keywords:
- installation
- jev
- model-selection
- onboarding
- secret-store
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented Jev installer onboarding with fixed reference jev,
  explicit discovered-model selection, authenticated typed readiness, secure
  credential enrollment, non-secret continuation/configuration, and preserved
  Ollaya/none lifecycle behavior; promoted with two accepted Low residual risks.
verification_summary: 168 perimeter tests passed; Ruff, mypy, and git diff check
  passed; independent reviews and security gate completed; final context review
  updated four context documents; advisory finding analysis returned
  human_review_required with finding_malformed diagnostics.
source_path: .harpia/tasks/future/system-one-evolution/007-jev-installation-onboarding.md
---

# Task 007: Jev installation onboarding

## Status and authorization

- Status: promoted.
- Authorization: The operator authorized launching the canonical development
  cycle on 2026-12-08.
- Source plan: `.harpia/tasks/future/system-one-evolution/007-jev-installation-onboarding.md`.
- No implementation, review, promotion, or task-file override was performed
  before this task was signed and written.

## Lifecycle events

```yaml
events:
- type: operator-launch-authorization
  date: '2026-12-08'
  summary: >-
    The operator authorized the canonical cycle for Task 007 after reviewing its
    objective and plan.
- type: operator-decision
  date: '2026-12-08'
  summary: >-
    The operator approved explicit Jev model selection from authenticated model
    discovery without an implicit default. Readiness must send the selected model
    but must accept a valid effective response model that differs from it.
```

## Current facts and approved decisions

- Task 005's `SecretStore` protocol and Linux Secret Service adapter are the
  credential boundary. Do not read process-environment credentials, add a
  plaintext fallback, or change that protocol unless a directly necessary
  integration defect is found and separately recorded.
- Task 006's Jev runtime adapter already supports authenticated
  `/v1/models` and typed `/v1/systemone` calls through injected transport.
  The selected request model and returned effective model are distinct facts;
  readiness must not require string equality between them.
- Global configuration already accepts `provider: jev`, the fixed
  `https://api.typesafe.ai` endpoint, a model, and a non-secret
  `auth_reference`.
- `provider: ollaya` and `provider: none` must retain their current behavior
  and must not access the Jev `SecretStore`.
- The existing staging, promotion, launcher, harness registration,
  continuation, and uninstall boundaries remain in force.
- Keyring persistence and filesystem promotion are separate effects. A
  successfully validated and stored credential is not removed when later
  installation work fails or during uninstall.
- Deterministic tests use synthetic credentials, fake secret stores, and
  mocked HTTP transports. No live Jev/Ollaya request, real keyring, process
  environment credential, or external provider program is permitted.

## Objective

Integrate explicit Jev selection and secure credential enrollment into the
Linux installation lifecycle while preserving Ollaya, `none`, and existing
staging behavior.

## Included behavior

- Add Jev to the explicit installer provider choices alongside Ollaya and
  `none`; Jev runs only when explicitly selected.
- Reuse an existing credential through `SecretStore.lookup`.
- Prompt for a missing credential through the non-echoing secret-input
  boundary.
- Discover Jev models through authenticated `GET /v1/models`.
- Present discovered model identifiers for explicit user selection; do not
  infer a default model.
- Verify the selected request model through a typed `/v1/systemone` readiness
  request. Accept a non-empty effective model identity that differs from the
  selected request model.
- Store a newly entered credential only after discovery and readiness succeed.
- Require explicit confirmation before replacing an existing credential; never
  replace it automatically.
- Persist only provider, fixed endpoint, selected model, compute target, and
  non-secret authentication reference.
- Keep the continuation state free of credential values.
- Fail closed when durable secure credential storage is unavailable, with
  diagnostics that distinguish storage/provider unavailability from invalid
  authentication.
- Preserve existing Ollaya local/remote setup, `none` behavior, staging,
  launcher, harness, MCP registration, and uninstall behavior.

## Explicit non-goals

- Standalone authentication commands.
- Automatic Jev/Ollaya fallback or provider switching.
- Ollaya model download or endpoint behavior changes.
- Jev image/box onboarding.
- Changes to the provider-neutral Jev runtime adapter or public MCP schemas.
- Process-environment credential lookup, including `JEV_API`.
- Plaintext credential persistence or credential removal during uninstall.
- Changes to the Task 005 `SecretStore` contract.
- Changes to the shell dry-run's network-free guarantee.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001.md`
  only for a documented status consistency correction if required before
  promotion; do not rewrite historical evidence.
- `src/harpia/install/contracts.py`
- `src/harpia/install/onboarding.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/flow.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/install/finalization.py`
- `src/harpia/install/cli.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_flow.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_real.py`
- `tests/test_install_mcp_resilience.py`
- Other installer/dry-run test files only when a directly affected existing
  contract requires coverage.

Do not modify `src/harpia/decider/jev_client.py`,
`src/harpia/secret_store.py`, unrelated use cases, dependencies, public MCP
schemas, or files outside this whitelist without recording a blocking scope
decision first.

## Acceptance criteria

- [ ] Jev can be selected without installing or probing Ollaya.
- [ ] Ollaya and `none` do not prompt for, look up, validate, or write a Jev
      credential.
- [ ] Jev discovery uses authenticated `/v1/models`.
- [ ] The user selects a model from the discovered model identifiers; no
      implicit default is introduced.
- [ ] Readiness sends the selected request model and accepts a valid effective
      response model that differs from it.
- [ ] A missing credential is entered without terminal echo and remains only
      in memory until validation succeeds.
- [ ] Existing valid credentials are reused without re-entry.
- [ ] Replacing an existing credential requires explicit confirmation.
- [ ] A newly entered credential is stored only after successful discovery and
      typed readiness.
- [ ] The credential is absent from continuation state, global configuration,
      command arguments, diagnostics, and logs.
- [ ] A successfully stored credential survives later staging, promotion, or
      registration failure and is not removed by uninstall.
- [ ] Jev configuration contains only a non-secret authentication reference.
- [ ] Installation without System One remains available.
- [ ] Existing Ollaya local and remote behavior remains compatible.
- [ ] The shell dry-run remains network-free and non-destructive.
- [ ] All declared verification commands pass before review launch.

## Verification

### Implementer perimeter

```bash
.venv/bin/python -m pytest -q \
  tests/test_install_onboarding.py \
  tests/test_install_flow.py \
  tests/test_install_lifecycle_stage1_stage2.py \
  tests/test_install_real.py \
  tests/test_install_mcp_resilience.py
.venv/bin/python -m ruff check src/harpia/install src/harpia/config tests
.venv/bin/python -m mypy src
git diff --check
```

### Architect hard-gate evidence

The architect reruns every command above from the current repository after
implementation. Any failure blocks review launch and promotion. The architect
also checks that no credential-environment lookup was introduced and records
the exact command and exit code.

## Agents and review

- Implementer: `backend-developer`, one scoped invocation.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Required specialized gate selected by the canonical selector:
  `security-reviewer`. The source plan's `qa-engineer` gate was not selected.
- Final context review: `context-reviewer` after implementation, hard gates,
  and independent reviews.
- Planned model-family allocation, subject to actual invocation availability:
  OpenAI for the implementer, MiMo for `reviewer`, and MiniMax for
  `reviewer-2`. This preserves cross-family reviewer diversity.

### Optional gate selection

- Available registered IDs supplied: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Selector status: `selected`.
- Answers: `qa-engineer: no`, `security-reviewer: yes`,
  `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested and selected gates: `security-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: Harpia MCP `select_gates` returned
  `status=selected` and `operator_confirmation_required=false`.

## Risks and unresolved decisions

- Keyring persistence and filesystem promotion are not one atomic transaction.
- The operator resolved the source plan's unspecified stable non-secret
  `auth_reference` literal as the fixed value `jev`; no user-entered reference
  is used.
- The source plan requires explicit confirmation before replacement but does
  not define whether an invalid existing credential should immediately fail or
  offer a confirmed replacement path. Automatic replacement is prohibited;
  any broader recovery flow requires operator disposition.
- The historical Task 006 corrective report has promoted front matter but an
  older body status of `under-review`; the dependency is treated as promoted
  only from its signed metadata and final evidence, and any record correction
  must preserve history.
- No operator override or skipped validation is authorized.

## Blocked implementation handoff

- On 2026-12-08, the delegated `backend-developer` reported a blocking
  contract decision before the first Jev credential lookup.
- A fresh installation has no existing configuration from which to obtain
  `auth_reference`; `SecretStore.lookup(reference)` cannot determine whether a
  credential exists without that reference.
- `account-main` appears only as synthetic fixture data in
  `tests/test_jev_decider.py` and is not an approved installer contract.
- The implementer did not substitute a fixture value, prompt for a reference,
  add automatic replacement behavior, change application files, or run the
  declared verification commands.
- No live provider, real keyring, process-environment credential, reviewer, or
  optional gate was invoked after this blocker.
- Implementation and progression remain blocked until the operator approves
  the exact non-secret reference used for lookup, storage, and configuration.
- On 2026-12-08, the operator approved the canonical fixed reference
  `jev`. The installer must use that value consistently for lookup, storage,
  and persisted non-secret configuration; it must not prompt for a reference.

## Operator hold before review

- On 2026-12-08, the operator instructed the architect not to call
  `reviewer`, `reviewer-2`, or any specialized gate yet.
- The implementation hard gates have passed, but review launch is intentionally
  paused by operator decision. No reviewer or gate has been invoked.

## Architect verification

The architect reran every declared hard-gate command after implementation and
before review launch:

| Command | Result |
|---|---|
| `.venv/bin/python -m pytest -q tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_install_mcp_resilience.py` | Exit 0; 168 passed in 84.84s. |
| `.venv/bin/python -m ruff check src/harpia/install src/harpia/config tests` | Exit 0; all checks passed. |
| `.venv/bin/python -m mypy src` | Exit 0; no issues in 84 source files. |
| `git diff --check` | Exit 0; no output. |

No warnings were emitted by the declared commands. Verification used the
repository's synthetic/fake test boundaries; no live provider or real keyring
was accessed.

## Review launch authorization

- On 2026-12-08, the operator authorized proceeding after the prior review hold.
- Reviewers and the selected `security-reviewer` gate may now be invoked.
- Initial reviewer and gate reports must remain isolated until consolidation.

### Review invocation limitation

- On 2026-12-08, the `reviewer-2` invocation using
  `minimax/MiniMax-M4` failed before producing a report with provider error
  `HTTP 404: 404 page not found`.
- No implementation, correction, or report substitution was performed.
- The independent `reviewer-2` review remains incomplete; the model-family
  diversity claim remains pending until a successful authorized invocation or
  an operator disposition.

### Security-reviewer report

- The selected `security-reviewer` completed an isolated read-only review.
- Result: no applicable security finding confirmed.
- It rejected concerns about automatic replacement, pre-validation storage,
  credential removal after staging failure, non-Jev credential access, and
  environment credential lookup.
- It recorded the already accepted Task 005 keyring check-before-write race as
  an existing residual, not a new finding.
- It noted that invalid-existing-credential recovery remains unspecified; the
  implementation fails authentication without automatic replacement.
- Its focused evidence included 13 passed synthetic tests, `git diff --check`
  exit 0, and relevant source searches. It did not rerun the full architect
  hard-gate suite.

### Reviewer-2 report

- The retried `reviewer-2` completed an isolated read-only review using
  `openai/gpt-6-luna` after the MiniMax 404 failure.
- Result: no confirmed implementation deviation.
- It independently inspected the task, context, complete available diff,
  explicit Jev selection, provider isolation, fixed `jev` reference,
  authenticated discovery, explicit model selection, differing effective
  response model, readiness-before-store ordering, replacement confirmation,
  non-secret continuation/configuration, staging-failure preservation, dry-run
  behavior, and Ollaya/none compatibility.
- It did not rerun tests, lint, type checks, or additional runtime experiments;
  it relied on the architect's recorded fresh verification evidence.
- The operator's model override is recorded: implementer/reviewer-2 model-family
  diversity is not claimed.

### Operator model override for reviewer-2

- The operator stated that MiniMax is unavailable and authorized retrying
  `reviewer-2` with `openai/gpt-6-luna`.
- This is an explicit model override. It means `reviewer-2` shares the
  implementer's OpenAI model family; the cycle must not claim
  implementer/reviewer-2 family diversity. The independent `reviewer` remains
  MiMo.

## Consolidated deviation report

The independent initial reports remained isolated until this consolidation.
The architect reviewed the current repository, active task, complete diff,
acceptance criteria, and fresh verification evidence. `reviewer` and
`reviewer-2` found no confirmed implementation deviation. The selected
`security-reviewer` found no applicable security finding. The following
observations from `reviewer` are preserved in severity order and await
operator disposition; none authorizes automatic correction or promotion.

### Low

#### REV-007-01 — Malformed discovery names escape provider-error classification

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/onboarding.py:51-55`, with
  `src/harpia/install/contracts.py:93-102`.
- **Violated criterion:** Fail closed while distinguishing provider/storage
  unavailability from invalid authentication.
- **Evidence:** `validate_model_identifier` can raise `ModelPreferenceError`
  while processing a discovered model name. The surrounding handler catches
  `DecisionFailure`, not that validator error, so a malformed provider response
  surfaces as `"model must be a non-empty identifier"`.
- **Cause:** Discovery validation is performed inside a comprehension without
  provider-response error classification.
- **Impact:** The flow still fails closed and does not expose a credential, but
  the diagnostic can misclassify a malformed provider response as user input.
- **Potential solution:** Catch and translate discovery-name validation errors
  to the bounded invalid-discovery response.
- **Disposition:** Pending operator disposition; no correction started.

#### REV-007-02 — Credential-containment guard is a substring heuristic

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/onboarding.py:54,89`.
- **Violated criterion:** Keep credentials absent from diagnostics, output, and
  persisted configuration.
- **Evidence:** The implementation rejects a model name only when the complete
  credential is a substring. A short credential can cause false rejection,
  while a provider response containing only a credential fragment could pass
  the guard and be displayed or persisted as a model.
- **Cause:** The containment check uses raw `str.__contains__` without a
  minimum credential rule or fragment policy.
- **Impact:** Edge-case false rejection and a theoretical partial-secret
  exposure through a hostile provider response; full-credential echo is
  blocked.
- **Potential solution:** Define an approved credential format/minimum length
  and/or a bounded overlap check for provider-returned model identifiers.
- **Disposition:** Pending operator disposition; no correction started.

### Informational

#### REV-007-03 — Readiness answer value is discarded

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/onboarding.py:59-68`.
- **Violated criterion:** None confirmed; the task requires a synthetic typed
  readiness request, not a semantic `"ready"` answer.
- **Evidence:** The typed decision result is not inspected beyond adapter
  validation.
- **Cause:** Deliberate readiness semantics.
- **Impact:** No current acceptance failure.
- **Potential solution:** Assert the semantic choice only after an explicit
  operator contract requires it.
- **Disposition:** Informational, no action required.

#### REV-007-04 — Jev endpoint literal is duplicated

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/contracts.py:15`,
  `src/harpia/decider/jev_client.py:23`, and
  `src/harpia/config/global_config.py:50`.
- **Violated criterion:** None confirmed; the fixed endpoint values match.
- **Evidence:** Three modules independently contain
  `https://api.typesafe.ai`.
- **Cause:** Task 007 prohibits changing the runtime adapter and global config
  owner.
- **Impact:** Future endpoint drift risk only.
- **Potential solution:** Consolidate the owner in a future authorized change.
- **Disposition:** Informational and out of scope.

#### REV-007-05 — Credential format gate is narrower than the task contract

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/onboarding.py:89`.
- **Violated criterion:** None confirmed; the task does not define a provider
  credential alphabet.
- **Evidence:** Spaces and non-ASCII characters are rejected for stored and
  newly entered credentials.
- **Cause:** Implementation-chosen printable-ASCII validation.
- **Impact:** Potential rejection of an exotic provider-valid key.
- **Potential solution:** Confirm the provider key alphabet and document or
  revise the validation rule in a future authorized change.
- **Disposition:** Informational and pending provider-format confirmation.

#### REV-007-06 — End-to-end Jev staging and uninstall coverage is limited

- **Source:** `reviewer`.
- **File and line:** `tests/test_install_real.py:356-466` and
  `tests/test_install_real.py:729-737`.
- **Violated criterion:** No confirmed deviation; credential preservation is
  directly tested for staging failure and structurally preserved for uninstall.
- **Evidence:** The Jev staging test replaces the staging method with a fake,
  and uninstall has no direct credential-retention assertion.
- **Cause:** Deterministic isolation of staging failure and the absence of a
  delete operation in the current SecretStore boundary.
- **Impact:** Future regressions in real continuation/uninstall integration may
  lack direct test detection.
- **Potential solution:** Add isolated end-to-end or uninstall retention
  coverage in a future testing scope.
- **Disposition:** Informational coverage observation.

#### REV-007-07 — Invalid existing credential fails without same-run re-entry

- **Source:** `reviewer`.
- **File and line:** `src/harpia/install/onboarding.py:82-91`.
- **Violated criterion:** None confirmed; automatic replacement is prohibited
  and the task left recovery behavior unresolved.
- **Evidence:** Authentication failure aborts while preserving the old
  credential; a confirmed replacement is available on a subsequent run.
- **Cause:** Conservative implementation of the unresolved recovery choice.
- **Impact:** Less convenient recovery UX, with no silent replacement.
- **Potential solution:** Add a confirmed same-run re-entry loop only after
  explicit operator approval.
- **Disposition:** Pending operator decision; no correction started.

### Other review outcomes

- Accepted residual `HARPIA-SYSTEM-ONE-CREDENTIAL-STORAGE-005-LOW-001`
  (keyring check-before-write race) was not reopened or duplicated.
- No Critical, High, or Medium finding was confirmed.
- No reviewer or gate authorized a correction or promotion.

## Advisory finding analysis

- Operation: Harpia MCP `harpia_review_findings`, called after consolidating
  the isolated reviewer and security-gate reports.
- Overall status: `human_review_required`.
- `original_findings_preserved`: true.
- `automatic_correction`: false.
- `automatic_promotion`: false.
- Per-finding results for `REV-007-01` through `REV-007-07`: each returned
  `status=human_review_required`, no alerts, no dimensions, no model/timing
  evidence, and diagnostic `finding_malformed`.
- The advisory call did not successfully analyze the findings. Its result is
  recorded as unavailable/uncertain evidence, not as a successful review,
  correction, reprioritization, or promotion.
- Progression is stopped at operator disposition. No corrective task,
  implementation change, context review, or promotion was started.

## Operator disposition

- On 2026-12-08, after receiving the complete consolidated deviation report,
  the operator authorized promotion.
- The two Low observations `REV-007-01` and `REV-007-02` are accepted
  residual risks, not resolved findings and not a corrective cycle.
- Informational observations `REV-007-03` through `REV-007-07` require no
  action for this promotion.
- No implementation correction is authorized or required by this disposition.
- Final context review was completed before promotion.

## Final context review

- `context-reviewer` completed the required final handoff after implementation,
  hard-gate verification, independent reviews, advisory analysis, and operator
  disposition.
- It edited only:
  `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.
- The updates accurately record Jev provider selection and enrollment,
  authenticated discovery, explicit model selection without a default,
  differing effective response models, non-secret continuation/configuration,
  provider isolation, host dependency limits, synthetic coverage limits, and
  the two accepted Low residuals.
- No update was warranted for `.harpia/context/index.md` or
  `.harpia/context/observability.md`.
- Architect context validation: `git diff --check` exited 0; the context diff
  contains only the four permitted context documents. No application, test,
  task, review-report, or future-card file was changed by the context reviewer.

## Promotion evidence

- Application/test verification remained frozen after the architect hard gates:
  168 perimeter tests passed; Ruff, mypy, and `git diff --check` passed.
- Independent reviewer pair and selected security gate completed. No Critical,
  High, or Medium finding was confirmed.
- `REV-007-01` and `REV-007-02` remain accepted Low residual risks, not
  corrected findings. Informational observations require no action.
- The advisory `harpia_review_findings` result remained
  `human_review_required` with `finding_malformed` diagnostics for all seven
  findings; it was not treated as successful analysis.
- Operator approval to promote was recorded on 2026-12-08.
- No commit or remote write was performed.

## Completion evidence

- Implementation completed within the permitted application/test files.
- Architect hard gates passed: 168 perimeter tests, Ruff, mypy, and
  `git diff --check`.
- Independent reviewer pair and selected security gate completed.
- Consolidated findings and advisory-analysis limitation were recorded.
- Operator accepted the two Low residual risks and approved promotion.
- Final context review completed and its four-file context diff was validated.
