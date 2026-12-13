---
signature_version: 2
task_id: HARPIA-PROJECT-POLICY-PERMISSIONS-001
kind: standard
status: promoted
date: '2026-12-07'
module: config, permissions, agents, initialization
objective: Align project-policy defaults, permission resolution, and agent materialization
  so generated Harpia projects permit authorized architect delegation and ordinary
  development/test workflows.
scope_summary: Accept permissive subagent policy; remove blanket secrets denial/fallback;
  verify environment-variable use separately from sensitive-file path guards; test
  init and dev setup generation.
keywords:
- agent permissions
- environment variables
- project policy
- secrets
- subagent spawning
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Project-policy defaults, permission resolution, and init interaction
  contracts now align on permissive secrets and subagent spawning while systemic sensitive-path
  guards remain. F-2-01 was corrected directly by the architect under explicit operator
  override. The operator approved promotion with F-2-02/F-2-03 accepted as Low residuals;
  informational observations were recorded.
verification_summary: 'Focused CLI/init 38 passed; focused policy suite 163 passed;
  correction-focused tests 17 passed; full suite 670 passed. Ruff, mypy (20 source
  files), and git diff --check passed. Context handoff reviewed. Operator-authorized
  skips: implementation subagent and fresh reviewer/reviewer-2/QA after the architect
  correction. No commit/push.'
source_path: .harpia/tasks/future/019-project-policy-and-agent-permission-defaults.md
---

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-07"
    authorized_by: operator
    scope: "Run this task in the default repository worktree instead of creating or using a separate worktree."
    skipped_stages:
      - separate-worktree isolation
    reason: "The operator directed the architect to continue in the default project directory."
  - type: operator-bypass
    authorized_at: "2026-12-07"
    authorized_by: operator
    scope: "Correct the test-gate failures by appending a correction-only addendum to this task."
    skipped_stages:
      - archive original task
      - deprecate original task
      - create separate corrective task
    reason: "The operator explicitly directed the architect to append the correction scope to this task and return it to the developer."
  - type: operator-bypass
    authorized_at: "2026-12-07"
    authorized_by: operator
    scope: "Architect directly corrects F-2-01 in the current repository worktree without delegating the correction."
    skipped_stages:
      - correction implementation agent
      - correction delegation to any other subagent
    reason: "The operator explicitly authorized the architect to make the short, low-impact correction and run the complete test suite."
  - type: operator-bypass
    authorized_at: "2026-12-07"
    authorized_by: operator
    scope: "After the architect-authored F-2-01 correction passes the full suite, proceed directly to the context-reviewer handoff."
    skipped_stages:
      - fresh reviewer
      - fresh reviewer-2
      - fresh qa-engineer gate
    reason: "The operator explicitly authorized proceeding toward promotion with context-reviewer after the full test suite passes."
```

## Status and authorization

- Status: promoted by explicit operator approval with accepted residuals.
- Type: standard.
- Authorization: The operator explicitly authorized launching the canonical development cycle and selected `qa-engineer` as the optional gate on 2026-12-07. The operator also explicitly authorized using `python-implementer` instead of the unavailable `backend-developer`, limited to this task's whitelist and acceptance criteria. The operator directed continuation in the default repository worktree; separate-worktree isolation was bypassed.
- Origin task: none.
- Replacement task: none.

## Objective

Align project-policy validation, generated defaults, effective permission
resolution, and canonical agent materialization so generated Harpia projects
allow authorized architect delegation and ordinary development/test workflows
without blanket policy denials.

## Context and approved decisions

- The source policy currently restricts `subagent_spawning` and `secrets` to
  `deny`; `free_with_git_restrictions()` also sets both to `deny`
  (`src/harpia/config/project_config.py`).
- `dev_setup` uses that factory; `initialize_project` inherits those defaults.
- Resolver code has multiple policy translations and fallback values for
  omitted fields. Sensitive-file path protections are separate from the
  semantic `secrets` operation.
- The operator-approved future-task card is
  `.harpia/tasks/future/019-project-policy-and-agent-permission-defaults.md`.
- Preserve the permissive semantic baseline, systemic operation/path guards,
  and harness best-effort disclosures. Do not claim complete native permission
  enforcement.
- Environment-variable access must be verified separately from reading `.env`
  or credential files. Use only a synthetic explicitly injected fixture value;
  do not read host secrets or print/log the value.
- No active task existed before this task was created; the worktree was clean.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Accept `subagent_spawning: allow` and ensure generated policies permit
  authorized delegation in `harpia init` and `harpia dev setup`.
- Remove the blanket project-policy secrets denial and ensure omitted/unmodeled
  relevant values do not become implicit denials where the approved permissive
  baseline applies.
- Trace and test effective architect permissions and deterministic canonical
  materialization; distinguish process environment use from sensitive-file
  reads.
- Add regressions for configuration validation, both generation paths,
  effective permissions, and materialized agent behavior.
- Update only factual context affected by verified changes.

### Excluded

- Ollaya runtime or gate-classification behavior changes.
- Reading real `.env` files, credentials, or host secrets in tests.
- Printing or logging environment-variable values.
- Editing `.opencode/**` or generated harness artifacts directly.
- Broad removal of unrelated path, filesystem, system, destructive-operation,
  network, or credential protections.
- Rewriting existing user project configuration.
- Changes to the active task's future-task README or unrelated dirty files.

## Permitted files

- `src/harpia/config/project_config.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `tests/test_project_config.py`
- `tests/test_dev_setup.py`
- `tests/test_init.py`
- `tests/test_project_origin.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- Relevant factual files under `.harpia/context/**`, only if verified behavior
  changes their claims.

Do not edit `.harpia/tasks/future/README.md`, `.opencode/**`, or unrelated
files. Narrow this whitelist if inspection shows some candidates are
unnecessary.

## Acceptance criteria

- [x] A project configuration with `subagent_spawning: allow` validates.
- [x] `dev setup` emits a loadable policy permitting architect delegation.
- [x] `harpia init` emits a loadable policy consistent with that delegation
  contract.
- [x] The effective architect permission plan preserves permitted
  `subagent.spawn`.
- [x] Generated policy/effective permissions do not impose a blanket
  `secrets: deny`; omission does not become an implicit denial in relevant
  resolution or materialization paths.
- [x] A regression test runs an ordinary test with a non-sensitive,
  explicitly injected fixture environment variable under the effective
  architect plan, without reading host secrets or asserting, printing, or
  logging its value.
- [x] Tests distinguish process environment access from reading `.env` or
  credential files; any retained path protections are tested for their intended
  file boundary only.
- [x] No changes are made to Ollaya selection behavior, unrelated policy
  fields, `.harpia/tasks/future/README.md`, or generated `.opencode/` output.
- [x] Any context/documentation update describes verified semantics and
  best-effort limitations without overstating harness enforcement.

## Verification

Run focused tests first:

```bash
.venv/bin/python -m pytest -q \
  tests/test_project_config.py \
  tests/test_init.py \
  tests/test_dev_setup.py \
  tests/test_project_origin.py \
  tests/test_agent_permissions.py \
  tests/test_agent_materialization.py
```

Then run the full suite as a hard gate:

```bash
.venv/bin/python -m pytest -q
```

Run static checks:

```bash
.venv/bin/python -m ruff check \
  src/harpia/config/project_config.py \
  src/harpia/engine/use_cases/dev_setup.py \
  src/harpia/engine/use_cases/initialize_project.py \
  src/harpia/permissions/resolver.py \
  src/harpia/agents/materialization.py \
  tests/test_project_config.py \
  tests/test_dev_setup.py \
  tests/test_init.py \
  tests/test_project_origin.py \
  tests/test_agent_permissions.py \
  tests/test_agent_materialization.py
.venv/bin/python -m mypy \
  src/harpia/config \
  src/harpia/engine/use_cases/dev_setup.py \
  src/harpia/engine/use_cases/initialize_project.py \
  src/harpia/permissions \
  src/harpia/agents
git diff --check
```

Record exact commands, exit codes, warnings, limitations, and whether an
external service was used. No live Ollaya call is required.

## Optional gate selection

- Operator-selected gate: `qa-engineer` (explicit selection on 2026-12-07).
- Selector attempt: `harpia.select_gates` was called for the repository with
  the five registered optional gates; it failed with
  `Unable to select gates for the supplied project`.
- Manual selection: the operator explicitly selected only `qa-engineer`.
  No other optional gates are selected. This records the manual handling of
  the selector failure; it is not evidence that the selector succeeded.

## Finding analysis

- Finding-analysis status: pending.
- Finding-analysis results: not run; requires consolidated review findings.
- Finding-analysis limitations: none recorded yet.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `python-implementer`, explicitly authorized by the operator on
  2026-12-07 as a substitute because `backend-developer` is unavailable in this
  session. The substitution is limited to this task's whitelist and acceptance
  criteria.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gate: `qa-engineer`, explicitly selected by the operator and
  recorded as manual handling after selector failure.
- Other optional gates: not selected.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Disclose model-family limitations if distinct review families are unavailable.

## Worktree plan

One bounded task in the default repository worktree; no separate worktree is
used, per explicit operator direction. This overrides the future card's
separate-worktree plan. No other validation is waived by this override.

## Risks and open decisions

- Policy values feed capability filtering and operation-level permission
  translation; verify both.
- Delegation permission does not prove a subagent is installed, registered, or
  available in the selected harness.
- Do not infer that environment-variable access requires reading `.env` files.
- Do not weaken path protections absent evidence they block the approved
  workflow.
- Do not silently rewrite existing project configuration.
- No unresolved operator design decision is currently recorded.

## Completion evidence

- Implementer changes are present in the default repository worktree; no commit
  was made.
- Focused command:
  `.venv/bin/python -m pytest -q tests/test_project_config.py tests/test_init.py tests/test_dev_setup.py tests/test_project_origin.py tests/test_agent_permissions.py tests/test_agent_materialization.py`
  — exit 1; 162 passed, 1 failed in 120.21s. Failure:
  `tests/test_project_config.py::test_find_project_root_walks_to_project_marker`
  because this checkout has no root `.harpia/project.yml`.
- Full-suite command: `.venv/bin/python -m pytest -q` — exit 1; 667 passed,
  3 failed in 227.69s. Failures:
  `tests/test_cli.py::test_init_cli_presents_complete_policy_and_rejects_before_writes`
  (expects old `secrets: deny` / `subagent_spawning: deny` values),
  `tests/test_planner_materialization.py::test_unsupported_policy_restrictions_are_explicit`
  (expects a secrets-restriction degradation under the old default), and
  `tests/test_project_config.py::test_find_project_root_walks_to_project_marker`
  (missing root project marker).
- Ruff command from Verification — exit 0 (`All checks passed!`).
- Mypy command from Verification — exit 0 (`Success: no issues found in 18
  source files`).
- `git diff --check` — exit 0.
- No live Ollaya call or other external service was used. No reviewers or
  optional gate were launched because the full-suite hard gate failed.

## Deviation report and operator disposition

### High

- **HARPIA-PROJECT-POLICY-PERMISSIONS-001-HIGH-001**
  - Source: fresh full-suite verification.
  - File and line: `tests/test_cli.py:109`; `tests/test_planner_materialization.py:52`.
  - Violated criterion: the declared full test suite is a hard gate and must
    pass before review.
  - Evidence: both tests fail because they still expect the previous blanket
    secrets denial/degradation; full suite result was 667 passed, 3 failed.
  - Cause: test expectations outside the active task whitelist were not updated
    for the approved permissive policy.
  - Impact: acceptance and review progression are blocked.
  - Potential solution: open a correction-only task with the two test files
    explicitly whitelisted, then rerun the declared hard-gate suite.
  - Disposition: pending operator decision; not corrected.

### Informational

- **HARPIA-PROJECT-POLICY-PERMISSIONS-001-INFO-001**
  - Source: focused and full-suite verification.
  - File and line: `tests/test_project_config.py:102`.
  - Violated criterion: the focused and full test commands must pass.
  - Evidence: `find_project_root_walks_to_project_marker` fails because the
    current checkout has no root `.harpia/project.yml`; the same failure
    occurred in both runs.
  - Cause: the test derives its expected project marker from this checkout,
    which currently lacks that file.
  - Impact: this checkout-state failure independently blocks the required test
    gate; it is not evidence that the policy implementation caused the failure.
  - Potential solution: decide whether the test should construct an isolated
    synthetic project-marker fixture; do not create or alter root project
    configuration as a workaround.
  - Disposition: pending operator decision; classified as an environment/test
    fixture observation, not a confirmed implementation deviation.

Operator disposition is pending. No reviewer/gate review or promotion has
occurred; do not continue until the operator chooses a path and all required
test gates pass.

## Operator-authorized correction addendum — 2026-12-07

The operator directed the architect to append a bounded correction scope to this
task and return it to the developer. This explicitly overrides the normal
corrective-task archival sequence for this correction only. The original task
identity, initial scope, verification evidence, and deviation report above are
preserved unchanged. The task is active only for the correction scope below.

### Correction scope

- Update the CLI policy-summary test to expect the approved permissive defaults
  for `secrets` and `subagent_spawning`; do not change unrelated prompts or
  policy fields.
- Correct the planner materialization test so it tests its intended harness
  degradation behavior under an explicit restrictive secrets policy, rather
  than expecting the new permissive default to generate a secrets restriction.
- Isolate `test_find_project_root_walks_to_project_marker` using a synthetic
  project tree under pytest's temporary directory. The test must verify marker
  discovery without depending on a real repository `.harpia/project.yml`.
- Do not create or alter `.harpia/project.yml` in the repository root.
- Do not change application behavior unless implementation inspection proves
  one of the recorded failures is caused by an application defect; if so, stop
  and request operator scope approval before touching additional application
  files.

### Correction-only permitted-file extension

- `tests/test_cli.py`
- `tests/test_planner_materialization.py`
- `tests/test_project_config.py` (already in the original whitelist)

All other original whitelist limits and non-goals remain in force.

### Correction acceptance and verification

- [x] The CLI test expects the generated policy's `secrets` and
  `subagent_spawning` defaults to be `allow`.
- [x] The planner test explicitly exercises a restrictive secrets value when
  asserting unsupported-harness degradation.
- [x] The project-root test uses only an isolated synthetic temporary project,
  not repository-local project metadata.
- [x] The focused test command, complete test suite, Ruff, mypy, and
  `git diff --check` all pass. Record exact commands and results.

Return to the normal review sequence only after the full-suite hard gate and
all other declared verification commands pass.

### Correction completion evidence

- Implementer corrected only the three permitted test files in the addendum.
  No application code or repository-root `.harpia/project.yml` was changed.
- Architect independently inspected the current diff and reran verification:
  - Original focused suite:
    `.venv/bin/python -m pytest -q tests/test_project_config.py tests/test_init.py tests/test_dev_setup.py tests/test_project_origin.py tests/test_agent_permissions.py tests/test_agent_materialization.py`
    — exit 0; 163 passed in 111.75s.
  - Correction-only focused tests:
    `.venv/bin/python -m pytest -q tests/test_cli.py tests/test_planner_materialization.py`
    — exit 0; 17 passed in 3.12s.
  - Full suite: `.venv/bin/python -m pytest -q` — exit 0; 670 passed in
    460.79s.
  - Ruff, including original and correction-added test paths — exit 0
    (`All checks passed!`).
  - Mypy over the declared source scope — exit 0
    (`Success: no issues found in 18 source files`).
  - `git diff --check` — exit 0.
- No live Ollaya call or other external service was used during implementation
  and test verification. The later advisory `harpia_review_findings` call did
  use configured Ollaya model `winnow:e4b` (see its evidence below). No commit
  was made.
- The previous High finding is resolved by the updated tests and passing
  full-suite evidence. The repository-marker observation is resolved by
  isolating the test in a synthetic `tmp_path` project. Original failure
  evidence above remains preserved as historical evidence.
- Correction acceptance criteria are met; independent review and QA gate
  completed. Operator disposition remains pending.

## Consolidated review reports and deviation findings

### Review execution

- `reviewer`: independent read-only review; no findings. Model family:
  OpenAI.
- `reviewer-2`: independent read-only review; findings and observations below.
  Model family: Mimo (`mimo/mimo-v2.6-pro`).
- `qa-engineer`: QA gate result PASS; no applicable QA finding. Model family:
  OpenAI.
- Initial reports were launched independently and remained isolated.
- The implementer's model family is unknown. Cross-family diversity from the
  implementer cannot be claimed. Reviewer-to-reviewer diversity is evidenced by
  OpenAI and Mimo reports.
- Each reviewer and QA inspected the current task, diff, acceptance criteria,
  and verification evidence. `reviewer-2` independently reran all verification
  checks; QA independently reran focused, correction-focused, full-suite, and
  static checks.

### Medium

- **F-2-01 — Residual deny-only secrets interaction contract**
  - Source: `reviewer-2`.
  - File and line: `src/harpia/engine/requests.py:34`;
    `src/harpia/engine/use_cases/initialize_project.py:106-108`;
    `src/harpia/adapters/cli/app.py:154-156`; `tests/test_cli.py:207`.
  - Violated criterion: remove the blanket secrets denial and keep omitted or
    unrepresented relevant values from acquiring implicit denial.
  - Evidence: `InitInteraction.choose_secrets_policy()` remains typed
    `Literal["deny"]`; the CLI comment describes secrets as a fixed safety
    value; the method has no production call site, while generated policy and
    the policy summary now permit secrets. The CLI test's summary expectation
    says allow while its interaction stub still returns deny.
  - Cause: these files were outside the original and correction-only whitelist,
    and the method is currently unused by the initialization flow.
  - Impact: no current behavioral failure was found; the unused contract is
    misleading and could reintroduce a blanket denial if later wired in.
  - Potential solution: authorize follow-up scope to update/remove the
    deny-only method, comment, and stub, or explicitly accept the dead-contract
    residual.
  - Disposition: pending operator decision; reviewer-2 states this does not
    block the current task's tested acceptance criteria.

### Low

- **F-2-02 — Asymmetric planner-policy fallback**
  - Source: `reviewer-2`.
  - File and line: `src/harpia/agents/materialization.py:991-994`;
    `tests/test_agent_materialization.py:941-951`.
  - Criterion: omitted secrets policy must remain permissive in relevant
    materialization paths.
  - Evidence: `project_planner_policy` uses `getattr(project, "secrets",
    "allow")`, but reads filesystem, shell, and network through direct
    attributes. The fallback is exercised with a duck-typed `SimpleNamespace`;
    a missing filesystem attribute would still raise.
  - Cause: only the secrets fallback was needed for this baseline contract; the
    regression uses a partial object despite the typed ProjectPolicy parameter.
  - Impact: none for valid typed inputs; inconsistent defensive behavior for
    partial duck-typed inputs.
  - Potential solution: accept as a limitation, make all fields use consistent
    defaults, or use a complete typed policy in the regression.
  - Disposition: non-blocking optional cleanup; operator disposition pending.

- **F-2-03 — Symlink-sensitive expected path in project-root test**
  - Source: `reviewer-2`.
  - File and line: `tests/test_project_config.py:105`;
    `src/harpia/config/project_config.py:263-269`.
  - Criterion: correction test must use an isolated synthetic project marker.
  - Evidence: the test creates a synthetic marker under `tmp_path`, but
    compares the resolver's resolved return path with unresolved `project_root`.
    It passes in this Linux run but could mismatch where `tmp_path` contains
    symlink components.
  - Cause: expected value is not explicitly resolved.
  - Impact: potential portability-only test flake; isolation requirement is met.
  - Potential solution: compare against `project_root.resolve()`.
  - Disposition: non-blocking optional cleanup; operator disposition pending.

### Informational

- **F-2-04 — Environment-fixture test observation**
  - Source: `reviewer-2`.
  - File and line: `tests/test_agent_permissions.py:725-727`.
  - Criterion: prove a synthetic injected environment variable is usable without
    exposing or asserting its value, separately from sensitive-file reads.
  - Evidence: the test reads the fixture into a variable and asserts only that
    it exists; it does not assert, print, or log the value. It separately denies
    `.env` and credential-file reads.
  - Cause: no plan-level environment-read API exists; the test exercises the
    process API boundary.
  - Impact: no criterion failure identified.
  - Potential solution: none required; retain this limitation in interpreting
    what the test proves.
  - Disposition: criterion met; informational observation, not a deviation.

- **F-2-05 — Whitespace-only test edits**
  - Source: `reviewer-2`.
  - File and line: `tests/test_dev_setup.py:57,138`.
  - Criterion: keep changes bounded to the task whitelist.
  - Evidence: blank lines were added after `import importlib` in two existing
    tests; Ruff passes and behavior is unchanged.
  - Cause: lint formatting.
  - Impact: none.
  - Potential solution: none required.
  - Disposition: in-scope, non-behavioral; informational observation.

### Rejected and out-of-scope observations

- The resolver's existing `mcp` versus `mcp_access` boundary-translation quirk
  was unchanged and outside this task; no new action is authorized.
- Non-secrets fallback behavior remains restrictive for other fields, consistent
  with the approved scope and non-goal against broad protection removal.
- `tests/test_project_origin.py`, `dev_setup.py`, and `initialize_project.py`
  were unchanged where added assertions elsewhere exercise the applicable
  generation behavior.
- No context update was warranted; reviewer-2 found current context consistent.
- Native harness runtime permission enforcement and live Ollaya behavior were
  not exercised; these are declared limitations, not findings for this task.

### Operator disposition

Historical disposition at initial review: pending. See the later correction
addendum and final operator disposition below.

### Advisory finding-analysis evidence

- Tool: `harpia_review_findings`, called after consolidating the reports.
- Overall status: `human_review_required`.
- Result order corresponds to F-2-01 through F-2-05; every result had
  `status: human_review_required`, diagnostic `review_context_unavailable`,
  model `winnow:e4b`, and `automatic_correction: false` /
  `automatic_promotion: false`.
- F-2-01 dimensions: evidence `aligned` (0.6241, margin 0.4513); scope
  `outside` (0.4418, margin 0.048); reachability `unreachable` (0.5707,
  margin 0.3396); solution `defensive_only` (0.4088, margin 0.1951);
  criterion `aligned` (0.3634, margin 0.0413). No alerts.
- F-2-02 dimensions: evidence `insufficient` (0.4038, margin 0.1267); scope
  `within` (0.4764, margin 0.1426); reachability `evidence_missing` (0.3673,
  margin 0.0555); solution `proportionate` (0.3422, margin 0.1212); criterion
  `unclear` (0.4454, margin 0.1555). No alerts.
- F-2-03 dimensions: evidence `insufficient` (0.6152, margin 0.4097); scope
  `outside` (0.8481, margin 0.7821); reachability `evidence_missing` (0.5521,
  margin 0.3415); solution `scope_expansion` (0.6552, margin 0.512); criterion
  `unclear` (0.4982, margin 0.0632). Alert:
  `SCOPE_CLAIM_INCONSISTENCY`, requesting a check that this claim may be outside
  task scope.
- F-2-04 dimensions: evidence `aligned` (0.9324, margin 0.901); scope
  `within` (0.8739, margin 0.7933); reachability `reachable` (0.8693, margin
  0.7951); solution `proportionate` (0.6284, margin 0.4623); criterion
  `aligned` (0.9533, margin 0.9294). No alerts.
- F-2-05 dimensions: evidence `aligned` (0.6701, margin 0.4812); scope
  `outside` (0.723, margin 0.4931); reachability `evidence_missing` (0.6575,
  margin 0.5375); solution `scope_expansion` (0.2861, margin 0.0269); criterion
  `unclear` (0.6638, margin 0.4391). No alerts.
- The analyzer is advisory only. Its human-review results do not authorize a
  correction, severity change, accepted residual, or promotion. Operator
  disposition remains pending.

## Operator-authorized F-2-01 correction addendum — 2026-12-07

The operator explicitly authorized the architect to make this narrowly scoped
correction directly, without `backend-developer`, `python-implementer`, or any
other subagent performing the correction. This overrides the normal
implementation-agent requirement for this correction only. The original task,
prior review findings, and both prior correction records remain preserved.

### Correction scope

- Align `InitInteraction.choose_secrets_policy` contracts and implementations
  with the approved permissive `secrets` baseline.
- Replace the fixed-deny comment in the terminal interaction and return the
  approved permissive value.
- Align test interaction stubs/expectations with the contract.
- Do not modify the policy resolver, permission semantics, unrelated fields,
  or generated harness artifacts in this correction.

### Correction-only permitted-file extension

- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/adapters/cli/app.py`
- `tests/test_cli.py`
- `tests/test_init.py`

### Acceptance and verification

- [x] Protocol, missing-interaction, and CLI interaction contracts no longer
  encode a deny-only secrets policy.
- [x] Relevant tests assert the permissive value and no longer contain the
  contradictory deny-only stub expectation.
- [x] Run focused tests for CLI/init and the full declared test suite.
- [x] Run the task's Ruff, mypy, and `git diff --check` commands.
- [x] Record exact commands, results, warnings, and any unverified limitations.

The operator authorized a context-reviewer handoff and promotion path
conditional on the full test suite passing. No correction subagent will be
called.

### Architect correction completion evidence

- The architect directly corrected the protocol, missing-interaction
  implementation, CLI interaction, and test stubs to use the permissive
  `Permission` contract and return `allow`. No correction subagent was used.
- TDD red run:
  `.venv/bin/python -m pytest -q tests/test_cli.py::test_permission_empty_answers_preserve_defaults tests/test_init.py`
  — exit 1 as expected before implementation; 1 failed, 29 passed. The
  failure showed the terminal interaction still returned `deny`.
- Focused run:
  `.venv/bin/python -m pytest -q tests/test_cli.py tests/test_init.py`
  — exit 0; 38 passed in 36.73s.
- Full suite: `.venv/bin/python -m pytest -q` — exit 0; 670 passed in
  204.88s.
- Ruff across the original task scope and correction paths — exit 0
  (`All checks passed!`).
- Mypy across the declared source scope plus changed protocol and CLI adapter
  — exit 0 (`Success: no issues found in 20 source files`).
- `git diff --check` — exit 0.
- No live external service was used for this correction or its tests. No commit
  was made.
- By the operator's conditional direction to proceed with the
  context-reviewer after the full suite passed, no fresh `reviewer`,
  `reviewer-2`, or `qa-engineer` review was launched for this narrow correction.
  Prior reports remain evidence for the earlier tree only, not a fresh review
  of these final hunks.
- This bypass is recorded explicitly; passing tests do not constitute fresh
  independent code review.

## Final context-review handoff and disposition update

- Context reviewer updated only `.harpia/context/current_state.md` and
  `.harpia/context/decisions.md`, describing the verified permissive
  `secrets`/`subagent_spawning` defaults, the init interaction's `allow` value,
  and retained systemic secret/credential path guards.
- The architect inspected the context diff and confirmed it matches final code,
  tests, and approved decisions. `index.md`, `architecture.md`, and
  `modules.md` were unchanged; no further context gap was reported.
- The architect ran `git diff --check` after the context handoff — exit 0.
- F-2-01 is resolved by the operator-authorized direct correction; the full
  suite passed afterward. The original reviewer finding remains preserved
  above as history.
- F-2-02 and F-2-03 remain non-blocking Low observations from reviewer-2.
  Their disposition is pending. F-2-04/F-2-05 remain informational and do not
  identify acceptance failures.
- No fresh general review or QA report exists for the architect-authored
  F-2-01 hunks, as explicitly recorded under the operator override.
- The operator authorized proceeding toward promotion after the test suite and
  context-reviewer handoff. At that point, disposition of the two Low
  observations remained pending; see final operator disposition below.

## Final operator disposition and promotion

- On 2026-12-07 the operator approved promotion with accepted residuals after
  the architect's F-2-01 correction passed the full test suite and the
  context-reviewer handoff was completed and reviewed.
- F-2-01 is resolved by the operator-authorized direct correction. The operator
  explicitly authorized this correction without an implementation agent or
  other correction subagent.
- The operator accepted **F-2-02** (asymmetric planner-policy fallback) and
  **F-2-03** (possible symlink-sensitive expected-path test) as Low residual
  risks. They remain unresolved and are not described as fixed.
- F-2-04 and F-2-05 remain informational observations with no acceptance
  failure; no further changes were requested.
- The operator's instruction to proceed with context-reviewer after the passing
  full suite was recorded as an override bypassing a fresh reviewer,
  reviewer-2, and QA gate for the narrow architect-authored correction. Those
  reviews are not claimed as performed on the final correction hunks.
- The context-reviewer updated `.harpia/context/current_state.md` and
  `.harpia/context/decisions.md`; the architect inspected and accepted the
  context diff. No other context changes were made.
- Promoted to `.harpia/tasks/past/2026-12-07-HARPIA-PROJECT-POLICY-PERMISSIONS-001.md`.
- No commit or push was performed.
