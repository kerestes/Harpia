---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001
kind: corrective
status: promoted
date: '2026-12-08'
module: decider
objective: Correct the Task 006 Ruff and mypy failures without changing Jev runtime
  behavior.
scope_summary: Fix three Ruff E501 findings and the 19 mypy errors in the Jev configuration/factory/adapter
  typing paths, rerun all hard-gate verification, and preserve the original Task 006
  evidence and accepted operator override.
keywords:
- correction
- jev
- mypy
- ruff
- typing
origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006.md
replacement_task: null
accepted_findings:
- harpia-system-one-jev-runtime-006-med-001
result_summary: Corrected the Task 006 Ruff and mypy failures without changing Jev
  runtime behavior; promoted with three Low record-keeping residuals accepted.
verification_summary: 119 focused tests and 720 full-suite tests passed; Ruff, mypy,
  git diff check, and no-JEV_API search passed. Independent reviews, advisory analysis,
  and final context review completed.
source_path: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006.md
---

# Corrective task: Task 006 static verification

## Lifecycle events

```yaml
events:
- type: operator-correction-authorization
  date: '2026-12-08'
  summary: >-
    The operator authorized this corrective cycle after Task 006 tests passed
    but Ruff and mypy failed. The scope is limited to resolving those static
    failures and rerunning every declared hard gate. No new provider behavior,
    live calls, or out-of-scope implementation is authorized.
- type: operator-approval
  date: '2026-12-08'
  summary: >-
    The operator approved promotion after the corrective hard gates and
    independent reviews. The operator accepts any remaining Low or
    Informational review-record observations as residuals and does not
    authorize another implementation cycle.
```

## Status and authorization

- Status: under-review
- Type: corrective
- Authorization: The operator authorized a corrective cycle for Task 006's Ruff and mypy failures on 2026-12-08.
- Origin task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006.md`
- Replacement task: none
- Accepted finding: `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-MED-001`

## Objective

Make the completed Task 006 implementation pass its declared Ruff and mypy checks without changing its observable Jev, Ollaya, `none`, credential, configuration, or failure-mapping behavior.

## Context and approved decisions

- The origin Task 006 focused suite passed with 119 tests and the full suite passed with 720 tests.
- `git diff --check` and the no-`JEV_API` source/test search passed.
- Ruff failed with three E501 findings at `src/harpia/config/global_config.py:44`, `src/harpia/decider/jev_client.py:162`, and `tests/test_jev_decider.py:171`.
- Mypy failed with 19 errors in `src/harpia/decider/jev_client.py`, covering status-key typing, an `Any` return from model discovery, and broadly inferred common mappings passed to typed decision dataclasses.
- The operator clarified that all declared hard gates must pass before review and prohibited another backend-developer call outside this corrective cycle.
- Preserve the origin task's historical evidence and operator decisions. Do not describe the earlier failed Ruff/mypy commands as passes.

## Scope and non-goals

### Included

- Fix only the listed Ruff formatting errors.
- Fix only the listed mypy typing errors in the Jev adapter/configuration integration.
- Add or adjust type annotations/casts/validation helpers as needed to make existing behavior statically valid.
- Rerun the complete declared verification set after the correction.

### Excluded

- New Jev behavior, API changes, retries, fallback, onboarding, installer changes, or configuration semantics.
- Changes to the SecretStore, Ollaya behavior, public MCP schemas, use cases, context, future cards, or dependencies.
- Live network calls, real credentials/keyring access, external provider programs, or another implementation scope.
- Review before every declared hard gate passes.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-JEV-RUNTIME-006.md` (status/replacement/event/disposition only)
- `src/harpia/config/global_config.py`
- `src/harpia/decider/jev_client.py`
- `tests/test_jev_decider.py`

Do not modify other files.

## Acceptance criteria

- [x] The three reported Ruff E501 findings are corrected without behavior changes.
- [x] All 19 reported mypy errors are corrected without unjustified broad ignores.
- [x] The Task 006 focused tests still pass.
- [x] The full test suite still passes.
- [x] Ruff, mypy, `git diff --check`, and the no-`JEV_API` search pass.
- [x] No live provider, real credential, real keyring, or external program is used.
- [x] Review is not launched until every declared hard-gate command passes.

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

The implementer may run only this focused test command and the static commands below; no full suite.

### Architect hard gates

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check src tests
.venv/bin/python -m mypy src
git diff --check
grep -RInE 'JEV_API|read_jev_api_override' src tests
```

The first four commands must exit 0. The final grep must exit 1 with no matches. Any failure blocks review and promotion.

## Optional gate selection

After this signed corrective task is written, the architect calls Harpia MCP `select_gates` with only currently available registered optional gate IDs and this repository directory. The mandatory reviewer pair remains separate.

- Available registered optional gate IDs supplied: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Selector status: `selected`.
- Answers: `qa-engineer: no`, `security-reviewer: no`, `mcp-specialist: no`, `database-reviewer: no`, `design-reviewer: no`.
- Suggested and selected gates: none.
- Unclear gates: none.
- Operator confirmation: not required.
- Selector evidence: Harpia MCP `select_gates` returned `status=selected` and `operator_confirmation_required=false`.

## Agents and review

- Implementer: `backend-developer`, one corrective invocation only.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain isolated. Planned models are `mimo/mimo-v2.6-pro` for `reviewer` and `openai/gpt-6-luna` for `reviewer-2`.
- Specialized gates: result of the canonical selector.
- Final context review: required after implementation, tests, and reviews.
- No reviewer or gate may launch before all hard gates pass.

## Risks and open decisions

- Static-only changes can still accidentally alter runtime behavior; focused and full tests must detect this.
- No live provider evidence is part of this correction.
- The origin Task 006 review reports and operator override remain historical evidence; this corrective task does not rewrite them.

## Completion evidence

### Implementer report

- Implementer: `backend-developer`, one corrective invocation as authorized.
- Changed files: `src/harpia/config/global_config.py`, `src/harpia/decider/jev_client.py`, and `tests/test_jev_decider.py`.
- The changes are static typing/formatting corrections only; no runtime behavior change was reported. No TDD behavior cycle was applicable.
- Implementer focused tests: 119 passed. Ruff passed. Mypy passed for 84 source files. `git diff --check` passed. The no-`JEV_API` search returned no matches. Full suite was not run by the implementer, as required.

### Architect verification

| Command | Result |
|---|---|
| `.venv/bin/python -m pytest -q` | Exit 0; 720 passed in 173.07s. |
| `.venv/bin/python -m ruff check src tests` | Exit 0; all checks passed. |
| `.venv/bin/python -m mypy src` | Exit 0; no issues in 84 source files. |
| `git diff --check` | Exit 0; no output. |
| `grep -RInE 'JEV_API|read_jev_api_override' src tests` | Exit 1; no matches, as expected. |

Review launch is now permitted. No implementation or test changes were made after these hard-gate results.

### Review reports

- `reviewer`: no confirmed findings in the corrective code changes. It independently inspected the correction and did not rerun repository tests.
- `reviewer-2`: reported three Low record-keeping findings and Informational observations. It independently reran Ruff, mypy, diff check, and the no-`JEV_API` search; it did not rerun pytest.
- No optional specialized gate was selected by the canonical selector.
- Reviewer reports remained isolated until consolidation.

### Consolidated findings

#### Low

- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-LOW-001`: the accepted origin Medium finding lacks a complete definition in a preserved report. This is a traceability gap, not a code defect.
- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-LOW-002`: the corrective task did not fully record the implementer model family and the explicit same-family reviewer-2 override. This prevents a claim of implementer/reviewer family diversity.
- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-LOW-003`: the original and corrective authorization records do not state the single corrective implementer invocation with identical wording, creating an authorization-trail ambiguity.

#### Informational

- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-INFO-001`: Jev files are untracked, so a complete line-by-line corrective Git diff is unavailable.
- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-INFO-002`: no direct test asserts the split disabled-provider message text.
- `HARPIA-SYSTEM-ONE-JEV-RUNTIME-006-CORR-001-INFO-003`: a narrow `type: ignore[arg-type]` remains in a deliberately incomplete test transport.

### Operator disposition before advisory analysis

The operator approved promotion on 2026-12-08 and accepted the three Low observations as unresolved residual documentation/governance risks, not as corrected findings. The Informational observations require no action. No code correction is authorized or required by this disposition.

## Deviation report and operator disposition

### Advisory finding analysis

- Operation: Harpia MCP `harpia_review_findings`, called after consolidating the independent reports.
- Overall status: `human_review_required`.
- `original_findings_preserved`: true.
- `automatic_correction`: false.
- `automatic_promotion`: false.
- Model: `winnow:e4b`.
- All six findings returned `human_review_required` with diagnostic `review_context_unavailable`; no advisory correction or promotion was performed.

### Final operator disposition

The operator determined that no reported finding justifies another corrective cycle. The three Low observations are accepted as residual record-keeping limitations, not code defects; the Informational observations require no action. Promotion is approved after the hard gates, independent reviews, and advisory analysis. No additional backend-developer invocation is authorized or required.

### Final context-review handoff

- Context reviewer completed the final handoff after verification, reviews, advisory analysis, and operator approval.
- Updated context paths: `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.
- The architect inspected the context-only diff and confirmed it accurately documents the Jev provider, fixed TypeSafe endpoint, SecretStore-only lookup, neutral failure categories, deterministic verification, and the absence of `JEV_API` runtime access.
- `git diff --check -- .harpia/context` passed. The context reviewer did not rerun repository tests and did not modify task or application files.
