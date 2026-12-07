---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-DECIDER-002
kind: standard
status: promoted
date: '2026-12-07'
module: decider
objective: 'Centralize decider construction and define safe runtime and MCP behavior
  when provider: none is configured.'
scope_summary: Verify promoted Task 001 evidence, add focused nested-decider strictness
  coverage, centralize provider construction, implement unavailable outcomes for decide_stack/select_gates/review_findings,
  and expose the approved sanitized MCP message.
keywords:
- decider
- mcp
- ollaya
- provider-none
- system-one
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Centralized decision service construction and implemented explicit
  unavailable outcomes for provider: none.'
verification_summary: 36 config tests and 65 focused behavior tests passed; Ruff,
  mypy, and diff checks passed; independent reviews and QA found no deviations; advisory
  findings analysis found none; final context review completed.
source_path: .harpia/tasks/current.md
---

# Task: Central decider factory and unavailable contract

## Lifecycle events

```yaml
events:
- type: operator-authorization
  date: '2026-12-07'
  summary: >-
    The operator authorized the canonical development cycle, conditional on no
    unresolved planning decisions, and requested qa-engineer as the optional
    gate. The approved provider-unavailable MCP message is recorded below.
- type: manual-gate-selection
  date: '2026-12-07'
  summary: >-
    Harpia MCP select_gates was called with all five registered optional gates
    and this repository directory, but returned an error without gate answers.
    The operator had explicitly requested qa-engineer, so only that gate is
    selected manually. This is not a selector result.
- type: operator-approval
  date: '2026-12-07'
  summary: >-
    After receiving the consolidated no-finding reports, the operator approved
    promotion. The required final context-reviewer handoff and architect review
    of its context-only diff remain before promotion.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    The operator explicitly authorized marking future Task 001 as completed.
    The future index/card status synchronization is included in this task. This
    is a governance-record update only and does not change Task 001's code or
    claim new historical evidence.
- type: operator-override
  date: '2026-12-07'
  summary: >-
    After approving promotion, the operator explicitly requested marking
    planned Task 002 complete in the future card/index. This status update is
    limited to the specified planning records and will point to this promoted
    task record.
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-07, conditional on there being no unresolved planning decisions, and requested the QA gate.
- Origin task: none
- Replacement task: none
- The previously promoted Task 001 record was preserved verbatim at `.harpia/tasks/past/2026-12-07-HARPIA-SYSTEM-ONE-CONFIG-001.md` before this task became current.
- The operator explicitly authorized synchronizing the future Task 001 completion status; this limited governance override is recorded above.

## Objective

Centralize decider construction and define safe runtime and MCP behavior when `provider: none` is configured, while preserving current Ollaya request/response behavior and the previously promoted Task 001 configuration contract.

## Context and approved decisions

- Task 001 is promoted. Its verification, independent reviews, QA gate, operator disposition, and final context handoff are recorded in the archived task record listed above.
- Fresh pre-cycle architect verification on 2026-12-07 reran Task 001's exact verification commands: 35 focused tests passed; Ruff passed; mypy passed for 7 source files; `git diff --check` passed.
- Task 001's accepted unresolved Medium endpoint-validation finding and its out-of-scope Low test observation are not reopened or corrected here. This task must not change `src/harpia/config/global_config.py` or broaden into endpoint validation.
- Operator-approved public MCP message for explicitly absent System One: `Function unavailable: no System One provider is configured.` This condition is distinct from network/provider failures when a provider is configured, which retain the existing generic temporary-unavailability message.
- Use the stable provider-neutral finding diagnostic `decider_unavailable`, not `ollaya_unavailable`.
- No Jev support, keyring integration, retries, or Ollaya route changes are included.
- Relevant context: `.harpia/context/index.md`, `current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`; MCP diagnostic boundary in `observability.md`.

## Scope and non-goals

### Included

- Add a central decision-service factory and a typed unavailable condition.
- Ensure `provider: none` creates no HTTP client and makes no HTTP request.
- Remove direct `OllayaClient` construction from `decide_stack`, `select_gates`, and `review_findings`.
- Map unavailable outcomes: explicit error for `decide_stack` without a partial result; `pending` with no selected gates for `select_gates`; `human_review_required` with a stable provider-neutral diagnostic for `review_findings`.
- Map the no-provider `DecisionUnavailableError` to the exact approved MCP message before generic `ValueError` handling. Preserve generic temporary-unavailability mapping for configured-provider transport failures. Expose no traceback or internal exception detail.
- Preserve Ollaya wire routes and existing request/response behavior.
- Add a focused regression test that an unknown nested `decider` field is rejected, closing the one direct-test coverage gap observed during the Task 001 audit without changing the configuration implementation.
- Synchronize Task 001's future card and future index to point to its promoted archived record, as explicitly authorized by the operator.

### Excluded

- Jev support, keyring/secrets integration, retry policy, and Ollaya route changes.
- Changes to `implement_stack`, catalog, skills, status, installer behavior, configuration schema, endpoint validation, or project-origin policy.
- Reopening or correcting findings accepted or marked out-of-scope in promoted Task 001.
- Full-suite verification: the task cards declare focused verification only.

## Permitted files

- `.harpia/tasks/current.md` (this signed active task and its lifecycle evidence)
- `.harpia/tasks/future/README.md` (Task 001 status/index synchronization only)
- `.harpia/tasks/future/system-one-evolution/001-explicit-optional-system-one-configuration.md` (status/evidence pointer only)
- `.harpia/tasks/future/system-one-evolution/002-central-decider-factory-and-unavailable-contract.md` (status/evidence pointer only, per the operator's promotion instruction)
- `src/harpia/decider/service.py`
- A directly related decider availability/factory module
- `src/harpia/engine/use_cases/decide_stack.py`
- `src/harpia/engine/use_cases/select_gates.py`
- `src/harpia/engine/use_cases/review_findings.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/test_project_config.py`
- `tests/test_ollaya_decider.py`
- `tests/test_decide_stack.py`
- `tests/test_gate_selection.py`
- `tests/test_review_findings.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_gate_selection.py`
- `tests/test_mcp_review_findings.py`
- Relevant focused tests directly related to the factory/availability contract

## Acceptance criteria

- [x] No use case constructs `OllayaClient` directly.
- [x] `provider: none` creates no HTTP client and performs no HTTP call.
- [x] Invalid configuration fails closed.
- [x] `decide_stack` raises the typed unavailable condition before returning any result when no provider is configured.
- [x] `select_gates` returns `pending` with no selected gates when no provider is configured.
- [x] `review_findings` returns `human_review_required` with the stable `decider_unavailable` diagnostic when no provider is configured.
- [x] The `decide_stack` MCP response for no configured provider is exactly `Function unavailable: no System One provider is configured.`; it contains no traceback or internal exception details.
- [x] Configured-provider network failures retain the existing generic temporary-unavailability MCP message.
- [x] Existing Ollaya request/response and use-case behavior remains covered and green.
- [x] A focused test directly proves unknown nested `decider` fields are rejected; configuration implementation remains unchanged unless this test reveals a contract failure, in which case stop and request a correction decision.
- [x] Future Task 001 status points to the promoted archived evidence without claiming retroactive verification or promotion.

## Verification

Task 001 dependency baseline (rerun after the focused config-test addition and after implementation):

```bash
.venv/bin/python -m pytest -q tests/test_project_config.py
.venv/bin/python -m ruff check src/harpia/config tests/test_project_config.py
.venv/bin/python -m mypy src/harpia/config
git diff --check
```

Task 002 focused behavior verification:

```bash
.venv/bin/python -m pytest -q \
  tests/test_ollaya_decider.py \
  tests/test_decide_stack.py \
  tests/test_gate_selection.py \
  tests/test_review_findings.py \
  tests/test_mcp_decide_stack.py \
  tests/test_mcp_gate_selection.py \
  tests/test_mcp_review_findings.py
.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine/use_cases src/harpia/adapters/mcp tests
.venv/bin/python -m mypy src
git diff --check
```

Every declared test command is a hard gate. Record exact commands, exit codes, warnings, and limitations; do not start reviews or promotion after a failed test.

## Optional gate selection

- Selection status: manual operator selection after selector error.
- Harpia MCP `select_gates` was called with `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer` and the repository directory. It returned `Unable to select gates for the supplied project`; no structured gate answers were returned.
- Operator decision: select only `qa-engineer`. This is a manual selection, not a selector result.
- Ollaya gate answers: unavailable; selector returned no answers.
- Suggested gates: `qa-engineer` (manual operator selection only).
- Operator confirmation for unclear results: not applicable; selection is explicit and manual after the selector error.
- The independent reviewer pair and final context-reviewer remain separate.

## Finding analysis

- Finding-analysis status: analyzed
- Finding-analysis results: Harpia MCP `harpia_review_findings` returned overall `no_suspicion_detected`; `finding_results` was empty; `original_findings_preserved: true`; no alerts or diagnostics.
- Finding-analysis limitations: no structured findings were submitted because all independent reviewers/gates reported none. This advisory result does not replace review or gate reports and does not promote the task.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain isolated.
- Optional gate candidates available to selector: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- User-requested gate: `qa-engineer`; final selection is determined by the required selector workflow or explicit manual handling if pending.
- Context reviewer: required after implementation, tests, and code review, before promotion.
- Model-family diversity: current agent artifacts do not expose model assignments; disclose this limitation and do not claim cross-family review without evidence.

## Worktree plan

Not parallelized. One implementer owns the overlapping decider/use-case/MCP/test changes; reviewers and QA inspect read-only. No worktree creation is authorized or needed.

## Risks and open decisions

- No unresolved planning decision remains: the public no-provider MCP message and the behavior for configured-provider network failures are explicit.
- `DecisionUnavailableError` is a `ValueError`-family concern in current mappings; its dedicated branch must precede generic `ValueError` handling to preserve the approved public distinction.
- The accepted Task 001 endpoint-validation Medium finding remains out of scope and unchanged.
- The future Task 001 status/index update is an explicit operator-approved governance override, limited to recording the promoted evidence path.

## Completion evidence

- Task 001 pre-cycle baseline on 2026-12-07: `.venv/bin/python -m pytest -q tests/test_project_config.py` — exit 0, 35 passed; `.venv/bin/python -m ruff check src/harpia/config tests/test_project_config.py` — exit 0; `.venv/bin/python -m mypy src/harpia/config` — exit 0, 7 source files; `git diff --check` — exit 0.
- Implementer-reported TDD: initial focused collection failed because `factory.py` did not exist (exit 4); a subsequent focused test failed before the production change (exit 1); final focused tests passed. Exact RED command strings were not included in the implementer report.
- Fresh architect verification after implementation:
  - `.venv/bin/python -m pytest -q tests/test_project_config.py` — exit 0; 36 passed.
  - `.venv/bin/python -m ruff check src/harpia/config tests/test_project_config.py` — exit 0; all checks passed.
  - `.venv/bin/python -m mypy src/harpia/config` — exit 0; 7 source files.
  - `.venv/bin/python -m pytest -q tests/test_ollaya_decider.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_review_findings.py tests/test_mcp_decide_stack.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py` — exit 0; 65 passed.
  - `.venv/bin/python -m ruff check src/harpia/decider src/harpia/engine/use_cases src/harpia/adapters/mcp tests` — exit 0; all checks passed.
  - `.venv/bin/python -m mypy src` — exit 0; 81 source files.
  - `git diff --check` — exit 0.
- No command emitted a warning. Full-suite and live Ollaya/network verification were not run; they are not declared by this task.
- Final context-reviewer handoff: completed after operator approval. It updated `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and `decisions.md`; no index update was warranted.
- Architect reviewed the context-only diff. It found and corrected context wording that incorrectly said the MCP finding-review adapter maps the typed exception to the public no-provider ToolError; the actual contract is a structured `human_review_required` result with `decider_unavailable`. The remaining context statements match the implementation and accepted Task 001 residual.
- The context-reviewer reported a stale-claim search attempt with unavailable `rg`; the context diff and a targeted search were still checked. Architect reran `git diff --check -- .harpia/context` after the wording correction — exit 0.

## Deviation report and operator disposition

### Ordered findings

No confirmed deviation was reported. `reviewer`, `reviewer-2`, and the manually
selected `qa-engineer` each reported no finding. No severity-ranked finding is
pending disposition.

### Independent reports and verification

- `reviewer`: completed independently; no findings; independently reran all declared Task 001 and Task 002 commands, all exit 0.
- `reviewer-2`: completed independently; no findings; independently ran `git diff --check` (exit 0); did not rerun tests.
- `qa-engineer`: manually selected after the recorded selector error; no applicable QA finding; independently reran all declared Task 001 and Task 002 commands, all exit 0, with no warnings.
- Verified pytest results: Task 001 config tests, 36 passed; Task 002 focused decider/use-case/MCP tests, 65 passed.
- Ruff passed for both declared scopes. Mypy passed for config (7 source files) and `src` (81 source files). `git diff --check` passed.
- Full suite and live Ollaya/network or external MCP interoperability were not run; they are not declared by this task.
- QA noted the MCP unavailable-message test injects `DecisionUnavailableError` at dispatch rather than testing the entire configuration-to-MCP path in one integration test. The factory/use-case behavior and MCP mapping are tested separately; QA raised no finding. This is recorded as a coverage limitation, not a confirmed deviation.
- Reviewer model-family assignments are not exposed by the available artifacts; cross-family diversity is unknown and is not claimed.
- Initial reviewer reports remained isolated until independently completed; consolidation occurred afterward.

### Advisory finding analysis

- Status: completed.
- Structured findings submitted: none (no reviewer or gate findings).
- Harpia MCP result: `no_suspicion_detected`; `finding_results: []`; `original_findings_preserved: true`; `automatic_correction: false`; `automatic_promotion: false`.
- Alerts and diagnostics: none.
- Limitation: advisory only; no reviewer/gate report was replaced or changed, and no promotion occurred.

### Operator disposition

The operator approved promotion on 2026-12-07 after the consolidated reviews
reported no findings. The QA-reported integrated-path test limitation remains
recorded as a coverage limitation, not a confirmed finding or newly accepted
residual risk. Final context review completed and the architect validated its
context-only diff. The task is promoted with no confirmed deviations.
