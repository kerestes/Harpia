---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-CONFIG-001
kind: standard
status: promoted
date: '2026-12-07'
module: global-configuration
objective: Allow explicit disabled System One provider configuration while preserving
  valid Ollaya settings.
scope_summary: Validate ollaya and none global decider configurations, document none
  as an explicit alternative, and keep runtime handling out of scope.
keywords:
- global-config
- ollaya
- provider-none
- system-one
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented explicit provider-none configuration and promoted with
  the endpoint-validation Medium finding accepted as unresolved residual risk.
verification_summary: 35 focused tests passed; Ruff and mypy (7 source files) passed;
  git diff check passed; independent reviews, QA, advisory analysis, and final context
  handoff completed; full suite not run.
source_path: .harpia/tasks/current.md
---

# Task: Explicit optional System One configuration

## Lifecycle events

```yaml
events:
- type: operator-approval
  date: '2026-12-07'
  summary: >-
    The operator approved promotion and explicitly accepted
    HARPIA-SYSTEM-ONE-CONFIG-001-MED-001 as residual risk. The operator
    requested promotion; no correction was authorized.
  accepted_residuals:
  - HARPIA-SYSTEM-ONE-CONFIG-001-MED-001
  out_of_scope_observations:
  - HARPIA-SYSTEM-ONE-CONFIG-001-LOW-002
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-07, conditional on there being no unresolved planning questions, and resolved the three open decisions for Task 1.
- Origin task: none
- Replacement task: none
- The previously promoted current task was preserved verbatim at `.harpia/tasks/past/2026-12-05-HARPIA-DEV-SETUP-001-CORR-002.md` before this task became current.
- The operator updated `.harpia/project.yml` to allow subagent spawning. No policy override or skipped validation is needed for delegation.
- The operator authorized an append to this same task to correct an environment-dependent test and explicitly requested reuse of the same `backend-developer` session. Task identity and signed header are preserved.

## Objective

Allow global configuration to represent explicit disabled System One (`provider: none`) while preserving valid Ollaya configuration and leaving runtime availability behavior to a later task.

## Context and approved decisions

- Global configuration is strict schema version 1; unknown fields remain rejected.
- `provider: none` is a loadable configuration state only. It does not claim that runtime/MCP operations are disabled safely. Runtime behavior belongs to a follow-up Task 2 and is a required prerequisite before `none` is offered by the installer.
- For `ollaya`, endpoint validation is syntax/security-structural only and performs no network probe: non-null, non-empty absolute HTTP(S) URL, without embedded credentials, query, or fragment. Reuse existing pure Ollaya endpoint validation where compatible.
- For `ollaya`, model is non-null and non-empty and follows the existing `validate_model_identifier` rules.
- Keep Ollaya as the global template's example/default; document `none` as an explicit alternative with both endpoint and model null.
- The current project policy now allows subagent spawning. The user also explicitly authorized a policy override if needed; no override was necessary after the repository setting changed.
- Relevant context: `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Add `none` to global decider provider values.
- Make endpoint and model nullable but keep their fields required.
- Enforce provider-specific cross-field invariants and fail closed on partial configurations.
- Preserve strict unknown-field rejection and schema version 1.
- Reuse the existing pure Ollaya endpoint/model validators rather than duplicating their rules; apply the approved absolute-URL constraint for global config.
- Update the global config template documentation with a `provider: none` alternative while retaining the Ollaya example as default.
- Add focused configuration regression tests.

### Excluded

- Changing the project-policy schema or `.harpia/project.yml` to accommodate the test.
- Runtime provider factory behavior or runtime handling of `provider: none`.
- MCP unavailable/fallback behavior.
- Installer flow changes or offering `none` through installer prompts.
- Jev configuration or credentials.
- Network availability checks/pings.
- Automatic inference from an empty endpoint.
- Schema migration or a schema-version change.
- Creating or implementing Task 2.

## Permitted files

- `src/harpia/config/global_config.py`
- `templates/global/config.yml`
- `templates/global/README.md`
- `tests/test_project_config.py`
- Directly related configuration fixtures only

## Acceptance criteria

- [ ] Existing valid Ollaya global configuration still loads unchanged.
- [ ] `provider: none` with explicitly null endpoint and model loads.
- [ ] For Ollaya, endpoint is non-null/non-empty, absolute HTTP(S), contains no credentials/query/fragment, and validation performs no network request.
- [ ] For Ollaya, model is non-null/non-empty and follows `validate_model_identifier` rules.
- [ ] Ollaya missing either endpoint or model is rejected; `none` with either value non-null is rejected; omitted/partial fields fail closed.
- [ ] Unknown provider and unknown fields remain rejected.
- [ ] Schema version remains 1.
- [ ] The template retains Ollaya as its example/default and README documents `provider: none` with null endpoint/model explicitly.
- [ ] Documentation does not imply runtime/MCP support for the disabled state; it records that runtime handling is a follow-up and required before installer exposure.

## Verification

```bash
.venv/bin/python -m pytest -q tests/test_project_config.py
.venv/bin/python -m ruff check src/harpia/config tests/test_project_config.py
.venv/bin/python -m mypy src/harpia/config
git diff --check
```

## Operator-approved append: isolate project-config test

### Authorization and scope

- On 2026-12-07, the operator authorized a same-task append after the task-declared pytest command failed because `test_repository_project_config_loads` read the ignored, repository-local `.harpia/project.yml`.
- Correct only the test's reliance on the real local project configuration. Use test-owned synthetic configuration and/or a test-owned temporary path to verify `load_project_config` behavior.
- Do not read or depend on environment variables, the developer's `.harpia/project.yml`, or other real local project state for this test.
- Permitted file for this append: `tests/test_project_config.py` only.
- Do not change `src/harpia/config/project_config.py`, `.harpia/project.yml`, or any other production policy contract. Preserve the operator's local policy setting.
- Keep the task identity and signed header; this is an authorized append, not a corrective task or a new task.
- Re-run every command in the task's Verification section exactly. Review and QA remain blocked until the declared pytest command passes.

## Optional gate selection

- Selection status: manual operator selection after selector error.
- Harpia MCP `select_gates` was called with the five registered IDs listed below and the repository directory. It failed with `Unable to select gates for the supplied project`; no structured gate answers were returned.
- Operator decision: select only `qa-engineer` as the optional gate. This is a manual selection, not a selector result.

## Finding analysis

- Finding-analysis status: human_review_required
- Overall status: `human_review_required`; results preserved for both input findings.
- Model: `winnow:e4b`
- Automatic correction: false
- Automatic promotion: false
- HARPIA-SYSTEM-ONE-CONFIG-001-MED-001: status `human_review_required`; alerts `[]`; diagnostics `["review_context_unavailable"]`; dimension choices: evidence `aligned`, scope `within`, reachability `reachable`, solution proportionality `scope_expansion`, criterion relation `mismatch`.
- HARPIA-SYSTEM-ONE-CONFIG-001-LOW-002: status `human_review_required`; alert `SCOPE_CLAIM_INCONSISTENCY` on `scope_relation`; diagnostics `["review_context_unavailable"]`; dimension choices: evidence `inconsistent`, scope `outside`, reachability `unreachable`, solution proportionality `unclear`, criterion relation `missing`.
- Finding-analysis limitations: the analyzer required human review for both findings and reported unavailable review context; its results are advisory and do not change the ordered report or severity.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`, `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Ollaya gate answers: unavailable; selector call failed before returning answers.
- Suggested gates: `qa-engineer` (manual operator selection only)
- Operator confirmation for unclear results: not applicable; operator explicitly selected the sole gate after the selector error.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review, before promotion.
- Model-family diversity: unknown until assigned agent model availability is exposed; do not claim diverse review without evidence.

## Worktree plan

Not parallelized. One bounded configuration change with overlapping files and one implementer.

## Risks and open decisions

- Schema version 1 remains unchanged, but the accepted provider enum expands.
- `provider: none` is not safe runtime behavior in this task; Task 2 must implement explicit runtime outcomes before installer exposure.
- The current worktree had a pre-existing modification to `.harpia/tasks/future/README.md`; it is outside this task and will not be edited.
- No open design questions remain based on the operator's decisions.

## Completion evidence

Implementation and the operator-approved test-isolation append were reported complete by `backend-developer`. The original full test command failed because `test_repository_project_config_loads` read the ignored repository-local `.harpia/project.yml`; the operator authorized replacing that real-state assertion with a synthetic `tmp_path` config in the same task and same developer session. No project-policy schema, local project config, or production contract was changed for the append.

Fresh architect verification after the append:

- `.venv/bin/python -m pytest -q tests/test_project_config.py` — exit 0; 35 passed.
- `.venv/bin/python -m ruff check src/harpia/config tests/test_project_config.py` — exit 0.
- `.venv/bin/python -m mypy src/harpia/config` — exit 0; 7 source files.
- `git diff --check` — exit 0.

The earlier pytest failure is retained as historical evidence and is resolved by the authorized test isolation change. Task-declared verification now passes; independent review and the manually selected QA gate may proceed. The full suite was not declared by this task and was not run.

## Deviation report and operator disposition

### Ordered findings

#### HARPIA-SYSTEM-ONE-CONFIG-001-MED-001 — Medium — Invalid absolute endpoint forms are accepted

- **Source:** Consolidated from `reviewer` (MED-001), `reviewer-2` (LOW-001), `qa-engineer` (QA-001), and architect direct reproduction.
- **File and line:** `src/harpia/config/global_config.py:46-50`; shared checks at `src/harpia/install/contracts.py:189-197`.
- **Violated criterion:** Acceptance criterion 3 requires a structurally valid absolute HTTP(S) endpoint with no embedded credentials, query, or fragment.
- **Evidence:** Direct, no-network construction of `DeciderSettings` accepted `http://:80`, `http://@host`, `http://host?`, and `http://host#`. The config validator requires a scheme and non-empty `netloc` but does not require `parsed.hostname`; the shared validator checks username/password/query/fragment values by truthiness, so empty delimiters/user-info pass.
- **Cause:** Validation relies on non-empty parsed values instead of validating hostname presence and delimiter/user-info presence.
- **Impact:** Malformed or explicitly prohibited endpoint forms can be loaded as valid and fail or form unintended request targets when used by runtime code.
- **Potential solution:** Reject missing hostname and any user-info/query/fragment delimiter even when its parsed value is empty; add focused negative regression cases without network calls.
- **Disposition:** Confirmed deviation; unresolved and awaiting operator disposition. Reviewer severity differed (Medium vs Low); consolidated as Medium because an explicit endpoint acceptance criterion is not met.

#### HARPIA-SYSTEM-ONE-CONFIG-001-LOW-002 — Low — Existing project-root test depends on checkout-local marker

- **Source:** `qa-engineer` (QA-002).
- **File and line:** `tests/test_project_config.py:99-102`.
- **Violated criterion:** `.harpia/context/decisions.md:396-400` requires synthetic/test-owned temporary roots and prohibits dependence on real local project state. The authorized append specifically replaced the local-config loading test but did not change this separate pre-existing test.
- **Evidence:** `test_find_project_root_walks_to_project_marker` starts from `REPOSITORY_ROOT / "src" / "harpia"` and expects the actual checkout's `.harpia/project.yml` marker.
- **Cause:** The test uses the real checkout rather than creating a synthetic project tree under `tmp_path`.
- **Impact:** Its result depends on local checkout state, independent of the global-config behavior being implemented.
- **Potential solution:** Build a synthetic project tree and marker under `tmp_path`, then assert discovery from a nested test-owned directory.
- **Disposition:** Out-of-scope, pre-existing observation relative to the approved append, not corrected; operator disposition pending.

### Independent reports and verification

- `reviewer`: completed independently; reported MED-001 above.
- `reviewer-2`: completed independently; reported the same endpoint contract gap as LOW-001.
- `qa-engineer`: completed; reported QA-001 (consolidated above) and QA-002 (out-of-scope observation above).
- Fresh architect verification after the authorized test-isolation append: focused pytest 35 passed; Ruff passed; mypy passed for 7 source files; `git diff --check` passed.
- Full suite: not run; it is not declared by this task.
- Advisory `harpia_review_findings` was called after consolidation with both findings and the repository directory. It returned overall `human_review_required`; each finding also returned `human_review_required`. Finding 1 had no alerts; Finding 2 had `SCOPE_CLAIM_INCONSISTENCY`. Both reported `review_context_unavailable`. The outcome is not a successful independent review and did not correct findings, alter severity, or promote the task.

### Operator disposition

The operator approved promotion on 2026-12-07 and explicitly accepted `HARPIA-SYSTEM-ONE-CONFIG-001-MED-001` as residual risk. It remains unresolved and is not described as corrected. `HARPIA-SYSTEM-ONE-CONFIG-001-LOW-002` remains a pre-existing, out-of-scope observation, not an accepted task deviation or a corrected finding.

Final context handoff completed by `context-reviewer`. It updated `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, and `.harpia/context/decisions.md`; no index or module-map update was warranted. The architect reviewed the context-only diff and confirmed the updates accurately describe the config-only `none` state, Task 2 prerequisite, and accepted unresolved endpoint residual without claiming a fix. `git diff --check -- .harpia/context` passed. The task is promoted; no correction was authorized.
