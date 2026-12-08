---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-JEV-RUNTIME-006
kind: standard
status: deprecated
date: '2026-12-08'
module: decider
objective: Add Jev as a runtime System One provider behind the provider-neutral decision
  contract, with credentials resolved only through Harpia's secret store.
scope_summary: Add Jev configuration and a TypeSafe HTTP adapter for model discovery
  and typed single/batched decisions; integrate through the central factory, normalize
  failures neutrally, preserve Ollaya/none behavior, and use deterministic mocked
  tests only.
keywords:
- decider
- jev
- provider
- runtime
- secret-store
- typesafe
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/system-one-evolution/006-jev-runtime-provider.md
---

# Task: Jev runtime provider

## Lifecycle events

```yaml
events:
- type: operator-authorization
  date: '2026-12-08'
  summary: >-
    The operator explicitly authorized the canonical development cycle for Task
    006 after agreeing to the implementation plan. The operator's requirements
    are keyring/SecretStore-only runtime credentials, no JEV_API code path, and
    deterministic tests using mocks/fakes without live provider requests or
    external-program dependencies.
- type: operator-review-override
  date: '2026-12-08'
  summary: >-
    After reviewer-2 model launches with minimax/MiniMax-M4 (HTTP 404) and
    bailian-token-plan/qwen3.8-max (access denied) failed before producing
    reports, the operator directed the architect to invoke reviewer-2 directly
    with the current OpenAI GPT-6 model. This accepts same-family reviewer-2 /
    implementer identity as an explicit override; reviewer-2 remains separate
    from reviewer, whose assigned family is MiMo. Failed invocations produced
    no report and no reviewer was given another report.
- type: operator-override
  date: '2026-12-08'
  summary: >-
    After the architect reported that focused and full test suites passed but
    Ruff and mypy failed, the operator explicitly authorized proceeding to
    reviews because the tests pass and prohibited any further backend-developer
    invocation. This override skips fixing or passing the declared Ruff/mypy
    checks before review launch; those failures remain recorded and are not
    represented as successful validation.
- type: operator-process-clarification
  date: '2026-12-08'
  summary: >-
    The operator clarified that all declared hard-gate validation, including
    Ruff and mypy, must pass before review. This supersedes the earlier
    interpretation allowing review progression with failed static checks. The
    operator also prohibited any further backend-developer invocation. The
    cycle is paused; the static-check failures remain unresolved and no
    promotion may proceed.
- type: operator-correction-authorization
  date: '2026-12-08'
  summary: >-
    The operator authorized a corrective cycle for the declared Ruff and mypy
    failures. The correction is limited to static-check fixes and required
    verification reruns; the original Task 006 implementation evidence and
    operator decisions remain preserved.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical Task 006 cycle on 2026-12-08.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001.md` (`HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001`)

## Objective

Add Jev/TypeSafe as a runtime System One provider behind the existing provider-neutral decision contract. Preserve Ollaya and `provider: none` behavior, resolve Jev credentials only through Harpia's `SecretStore`, and do not add Jev-specific branches to application use cases.

## Context and approved decisions

- Task 004's provider-neutral decision/failure boundary and its corrective task are promoted. Task 005 and the `JEV_API` corrective replacement are promoted. Relevant evidence is in `.harpia/tasks/past/`.
- `src/harpia/decider/service.py` already defines the shared client contract for both `decide` and `decide_many`. The latter is used by gate selection and finding review; Jev must implement both.
- `src/harpia/decider/contracts.py` owns neutral results and currently has categories for transport, malformed response, model mismatch, and state truncation.
- `src/harpia/config/global_config.py` currently accepts `ollaya` and `none` only. Global config is strict schema version 1. Existing Ollaya/none documents must remain valid.
- `src/harpia/decider/factory.py` is the provider composition boundary. The current factory constructs Ollaya or reports provider absence.
- `src/harpia/secret_store.py` owns the provider-neutral secret-store protocol and Linux Secret Service adapter. Runtime Jev credentials are retrieved only by its `SecretStore.lookup` boundary. Do not read, add, or use `JEV_API` in code.
- Approved configuration design: `provider: jev` uses the canonical fixed TypeSafe endpoint `https://api.typesafe.ai`, the configured model, and a non-secret `auth_reference`; Task 007 owns enrollment, persistence of that reference, and model-default selection. Task 006 does not choose a default model.
- Approved provider error design: extend the neutral failure taxonomy only for the required authentication, unknown-model, invalid-request, and rate-limit distinctions while retaining existing categories. Provider HTTP/status parsing remains in the Jev adapter; use cases do not branch by provider.
- All deterministic tests use synthetic data, injected/mock HTTP transports, and fake secret stores. No live Jev/Ollaya requests, process-environment credential lookup, real keyring access, or external provider program is permitted or required.
- Preserve the promoted phase-one work already present in this worktree. At task start, the tracked worktree contains approved uncommitted Task 005 correction/context changes in `src/harpia/secret_store.py`, `tests/test_secret_store.py`, `.harpia/context/**`, and Task 005/future records. Do not revert, rewrite, or claim those baseline changes as Task 006 implementation.
- Relevant context: `.harpia/context/index.md`, `current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`.

## Scope and non-goals

### Included

- Add `jev` to strict global decider configuration while retaining valid existing schema-version-1 Ollaya and none configuration.
- Add a non-secret `auth_reference` configuration field. Require a non-empty reference for Jev; keep it null/absent for Ollaya and none. The Jev endpoint must be the fixed canonical HTTPS endpoint; the model comes from configuration.
- Add a Jev adapter in `src/harpia/decider/` for authenticated `GET /v1/models` and `POST /v1/systemone`, using injected HTTP transport for deterministic tests.
- Implement both single (`decide`) and batched (`decide_many`) operations using the existing `DecisionClient` semantics.
- Translate internal choice IDs to Jev choice-map keys/descriptions and validate returned IDs; preserve ordered score criteria and map typed score/noul results, effective model identity, and token usage into neutral contracts.
- Accept a responding Jev model ID that differs from a configured alias such as `jev-latest`; do not treat alias resolution as a model mismatch.
- Validate response question IDs/types, required typed values, probabilities and usage values. Missing provider-native Ollaya timing/truncation fields must not make otherwise valid Jev responses malformed; keep absent provider-only metadata optional.
- Translate Jev authentication, unknown-model, invalid-request, rate-limit, malformed-response, model-mismatch, state-truncation if explicitly reported, and transport failures to stable neutral categories with sanitized messages and no secret leakage.
- Update the central factory so only configured Jev performs secret-store lookup and constructs the Jev client. A missing credential or unavailable secret store returns the explicit unavailable-provider condition; no plaintext fallback or provider switch.
- Keep Ollaya on `/api/decide`, and ensure Ollaya/none do not access Jev credentials or construct a Jev HTTP client.
- Add deterministic tests for configuration, factory selection/no-side-effects, secret resolution, TypeSafe request/response mapping, discovery, failure translation, and Ollaya/use-case regression behavior.
- After promotion, update the Task 006 planning card and System One navigation status/evidence pointer only.

### Excluded

- Installer provider selection, Jev credential prompts/enrollment, authenticated readiness checks, and configuration persistence workflow (Task 007).
- Choosing the Jev model default; Task 007 owns that decision. Runtime Task 006 consumes the configured model.
- Configurable Jev endpoints; endpoint configuration is fixed to TypeSafe for this task.
- JEV_API environment lookup, environment override, live API calls, real keyring tests, external provider programs, and external credential access.
- Automatic fallback/retry, provider-specific confidence thresholds, Jev image/box questions, and public MCP schema/tool changes.
- Changing use-case semantics or changing Ollaya's endpoint/request behavior.
- Task 008 multi-provider hardening.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/future/README.md` (Task 006 status/evidence pointer only after promotion)
- `.harpia/tasks/future/system-one-evolution/README.md` (Task 006 status/evidence pointer only after promotion)
- `.harpia/tasks/future/system-one-evolution/006-jev-runtime-provider.md` (status/evidence and approved decision alignment only)
- `src/harpia/config/global_config.py`
- `src/harpia/decider/contracts.py`
- `src/harpia/decider/factory.py`
- `src/harpia/decider/jev_client.py` (new)
- Other files under `src/harpia/decider/` only when directly needed for the provider-neutral adapter integration
- `tests/test_jev_decider.py` (new)
- `tests/test_project_config.py`
- `tests/test_ollaya_decider.py`
- `tests/test_decider.py`
- `tests/test_decide_stack.py`
- `tests/test_gate_selection.py`
- `tests/test_review_findings.py`

Do not modify `src/harpia/secret_store.py`, installer files, public MCP schemas, unrelated use cases, dependencies/lockfiles, Task 007/008 cards, phase-one code/context changes, or any file outside this whitelist.

## Acceptance criteria

- [ ] Existing Ollaya and none configurations continue to validate and retain current behavior.
- [ ] Jev configuration requires the fixed `https://api.typesafe.ai` endpoint, a configured model, and a valid non-secret `auth_reference`; it contains no credential value.
- [ ] Jev requests use HTTPS and Bearer authentication sourced only from `SecretStore.lookup(auth_reference)`.
- [ ] Jev discovery (`GET /v1/models`) and decision (`POST /v1/systemone`) requests are supported behind an injected HTTP transport; no public MCP tool is added.
- [ ] Single and batched internal decision requests are answered through the same provider-neutral `DecisionService` contract.
- [ ] Choice IDs round-trip through TypeSafe criteria, score level ordering is preserved, and choice/score/noul answers validate into existing neutral result models.
- [ ] An effective responding model may differ from the requested alias; usage is normalized; absent Ollaya-native fields remain optional.
- [ ] Authentication, unknown-model, invalid-request, rate-limit, malformed-response, model mismatch, and transport failures map to stable neutral categories without exposing credentials or provider exception details.
- [ ] Secret lookup occurs only for `provider: jev`. Ollaya and none do not access the Jev secret store or issue Jev requests.
- [ ] Missing Jev credential or unavailable secret storage fails explicitly as provider unavailable; there is no plaintext fallback or automatic provider switch.
- [ ] No Jev-specific branching is added to `decide_stack`, `select_gates`, or `review_findings`; existing Ollaya behavior remains covered.
- [ ] No `JEV_API` lookup exists in `src` or tests; all tests are offline deterministic mocks/fakes with synthetic values and no real keyring.
- [ ] Every declared test and static verification command passes before reviewers/gates are launched.

## Verification

### Implementer task-perimeter tests

```bash
.venv/bin/python -m pytest -q \
  tests/test_jev_decider.py \
  tests/test_ollaya_decider.py \
  tests/test_decider.py \
  tests/test_project_config.py \
  tests/test_decide_stack.py \
  tests/test_gate_selection.py \
  tests/test_review_findings.py
```

All external HTTP and credential-store behavior must be replaced with injected fakes/mocks. The implementer does not run the full suite.

### Architect full-suite gate

```bash
.venv/bin/python -m pytest -q
```

The architect runs the full suite after perimeter tests pass and before review launch. Any failure blocks progression until an operator-authorized correction is implemented and the required tests pass.

### Other checks

```bash
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
grep -RInE 'JEV_API|read_jev_api_override' src tests
```

Ruff, mypy, and diff check must exit 0. The final grep must have no matches (exit 1 is expected). No live provider checks or external commands are part of verification.

### Post-suite boundary

After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in this task. Reviewers/gates may run supplemental task-specific tests only in isolated `/tmp/opencode/HARPIA-SYSTEM-ONE-JEV-RUNTIME-006/` workspaces. Any application/test edit after the passing full suite invalidates that evidence and requires a fresh full-suite run before review progression.

## Optional gate selection

After the signed task is written, the architect calls Harpia MCP `select_gates` with only currently available registered optional gate IDs and this repository directory. The Task 006 card identifies `security-reviewer` and `mcp-specialist` as specialized gate candidates; the mandatory independent reviewer pair and final context review remain separate.

- Available registered optional gate IDs supplied: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Selector status: `selected`.
- Answers: `qa-engineer: no`, `security-reviewer: yes`, `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested and selected gate: `security-reviewer`.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: Harpia MCP `select_gates` returned `status=selected` and `operator_confirmation_required=false`.

## Finding analysis

- Finding-analysis status: pending
- Finding-analysis results: not run
- Finding-analysis limitations: none yet
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain isolated. Planned models are `mimo/mimo-v2.6-pro` for `reviewer` and `openai/gpt-6-luna` for `reviewer-2`, per explicit operator override.
- Initial `reviewer-2` launch with `minimax/MiniMax-M4` failed before producing a report (provider HTTP 404); a second launch with `bailian-token-plan/qwen3.8-max` failed before producing a report (model access denied). The `reviewer-2` registry/project role and source are valid and use `read_only_review`; these failures are model-provider availability errors. No other review report was provided to the next independent invocation.
- Operator explicitly overrode reviewer/implementer model-family separation for `reviewer-2`; the reports remain independent, but cross-family diversity from the implementer is not claimed.
- Selected specialized gate: `security-reviewer` (`select_gates` result above).
- Implementer model: `openai/gpt-6-luna`.
- Final context review: required after implementation, tests, and code review.
- Before each invocation, inspect registered roles, project configuration, harness availability, source resource, permission profile, scope, and model availability where exposed. If reviewer model families are unknown or distinct families unavailable, disclose that limitation; do not claim diversity.

## Worktree plan

Not parallelized. Config, factory, provider adapter, and shared neutral failure types form one coupled integration. Preserve all pre-existing promoted Task 005 corrective/context changes in the current worktree; do not split into additional worktrees.

## Risks and open decisions

- Jev quality/confidence is not interchangeable with Ollaya; no thresholds or calibration claims are introduced.
- Token-bearing requests must never leak the credential through errors, logs, reprs, or serialized configuration.
- Task 007 will choose and persist the configured default model and auth reference.
- Phase 1 Task 005 accepted a keyring replacement check-then-write concurrency residual; Task 006 does not modify that boundary.

## Completion evidence

### Implementer reports

- Implementer: `backend-developer`, registered, configured in `.harpia/project.yml`, present in the selected harness tool, and assigned `implementation`.
- Changed Task 006 files: `src/harpia/config/global_config.py`, `src/harpia/decider/contracts.py`, `src/harpia/decider/factory.py`, new `src/harpia/decider/jev_client.py`, and new `tests/test_jev_decider.py`.
- Pre-existing Task 005 corrective/context changes were left untouched.
- TDD iterations: initial adapter perimeter failed (1 failed, 102 passed); a follow-up fixed Noul/legend/usage mapping (final at that iteration: 104 passed); a second audit then added strict usage/model/credential-selector cases (final at that iteration: 113 passed); a third test-only follow-up added status, transport, malformed-response, sanitization, and alias-category coverage (final implementer perimeter: 119 passed). The agent reported no network, keyring, real credential, or provider-program use.

### Architect verification

| Command | Result |
|---|---|
| `.venv/bin/python -m pytest -q tests/test_jev_decider.py tests/test_ollaya_decider.py tests/test_decider.py tests/test_project_config.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_review_findings.py` | Exit 0; 119 passed in 2.23s. |
| `.venv/bin/python -m pytest -q` | Exit 0; 720 passed in 179.31s. |
| `.venv/bin/python -m ruff check src tests` | Exit 1; three E501 findings: `src/harpia/config/global_config.py:44`, `src/harpia/decider/jev_client.py:162`, and `tests/test_jev_decider.py:171`. |
| `.venv/bin/python -m mypy src` | Exit 1; 19 errors in `src/harpia/decider/jev_client.py`, including status type at line 105, `Any` return at line 126, and incompatible unpacked `common` mappings at lines 262, 272, and 273. |
| `git diff --check` | Exit 0; no output. |
| `grep -RInE 'JEV_API|read_jev_api_override' src tests` | Exit 1; no matches, as expected. |

### Operator verification override

The operator explicitly authorized review progression because both test commands passed and expressly prohibited further backend-developer invocations. Ruff and mypy were run and failed as recorded above; the override skips correction/passing of those checks before reviewer launch only. It does not convert them into passes. No implementation or test changes were made after the full-suite run.

### Limitations

- No live Jev/Ollaya requests, real credentials/keyring, external provider programs, or provider-dependent tests were used.
- Reviewer model-family assignments and failed starts are recorded below; implementer family is OpenAI.
- The prior accepted Task 005 replacement race remains outside this Task 006 scope.
- The operator has since clarified that static checks are hard gates and prohibited further implementer calls. Ruff and mypy failures pause this cycle. Security review and reviewer-2 have reported; reviewer-1 was stopped before completing, so canonical review is incomplete.

Independent review consolidation, advisory finding analysis, operator disposition, and final context handoff are paused pending the operator's next instruction.

### Architect pre-verification contract audit

Before running the architect's declared verification commands or launching reviewers, code inspection found that the initial Jev tests did not fully reflect the TypeSafe response contract documented at `https://docs.typesafe.ai/api`: Noul answers may validly omit probabilities; score answers expose `legend`, not a request-side `criteria` field; and response `usage` is a required object. The initial Noul/score/batched fixtures did not exercise these exact response shapes. The architect returned this in-scope implementation gap to the named implementer for a TDD correction. No review or gate has started, and no verification result is claimed from this inspection.

A second inspection after the first focused pass identified additional strict-schema details still missing from the adapter/tests: TypeSafe requires both token counts in `usage`; Choice/Score answers include confidence and probabilities; model-list entries identify models by `name`; and a missing/blank responding model must map to the neutral model-identity failure while valid alias-to-effective-model differences remain accepted. The architect returned these contract details to the named implementer for a second bounded TDD follow-up before running the architect-owned test gates. No review or gate has started.

A third test-coverage audit found the implementation's status-to-neutral-category branches were not exercised for invalid request, unknown model, rate limiting, transport, or malformed HTTP/JSON responses, and the secret-store-unavailable factory path lacked an assertion that the credential-bearing cause is sanitized. These are explicit Task 006 failure/security acceptance criteria; the architect returned the gaps to the implementer for focused deterministic regressions before running the architect-owned test gates. No review or gate has started.

## Deviation report and operator disposition

To be completed after independent review and selected gate reports, ordered by severity. No deviation is presumed resolved or accepted in advance.
