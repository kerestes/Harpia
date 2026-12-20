---
signature_version: 2
task_id: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
kind: corrective
status: promoted
date: '2026-12-19'
module: engine, cli, tests
objective: Correct all operator-accepted findings from HARPIA-INSTALL-INIT-DEFERRED-005
  by adding focused evidence, removing legacy harness fallbacks, enforcing undecided
  System One interaction requirements, repairing interaction delegation/retry behavior,
  and sanitizing System One diagnostics.
scope_summary: 'Correction-only follow-up for accepted init/dev setup findings: focused
  tests, strict project-harness ownership, non-interactive dev-setup safety, System
  One interaction fallback, prompt retries, model-input validation, and bounded cancellation/error
  diagnostics.'
keywords:
- corrective-cycle
- dev-setup
- harness-selection
- init
- project-models
- regression-tests
- system-one
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-INIT-DEFERRED-005.md
replacement_task: null
accepted_findings:
- cli-init-local-model-validation-001
- qa-reg-005-001
- reviewer2-005-001
- reviewer2-005-002
- reviewer2-005-003
- reviewer2-005-004
- reviewer2-005-005
- sec-init-dev-001
result_summary: Corrective init/dev setup cycle completed. Registered-harness selection,
  project-local models, System One safety, strict project-harness ownership, focused
  evidence, and bounded prompt handling were corrected. The operator approved promotion
  with the remaining review findings accepted as non-blocking residuals; none is claimed
  corrected by that disposition.
verification_summary: 'Implementer perimeter: 356 passed, 50 skipped. Architect full
  suite: uv run pytest exited 0 with 1803 passed, 71 skipped, and two existing FastMCP
  deprecation warnings. uv run ruff check ., uv run mypy, and git diff --check all
  exited 0. Final context-reviewer handoff updated current_state.md, architecture.md,
  modules.md, and decisions.md; context-only git diff check passed.'
source_path: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-INIT-DEFERRED-005.md
---

# Task: Correct init and developer setup harness cycle

## Lifecycle events

```yaml
events:
- type: corrective-cycle
  root_task_id: HARPIA-INSTALL-INIT-DEFERRED-005
  origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-INIT-DEFERRED-005.md
  accepted_findings:
  - REVIEWER2-005-001
  - CLI-INIT-LOCAL-MODEL-VALIDATION-001
  - REVIEWER2-005-002
  - QA-REG-005-001
  - SEC-INIT-DEV-001
  - REVIEWER2-005-003
  - REVIEWER2-005-004
  - REVIEWER2-005-005
```

## Status and authorization

- Status: active
- Type: corrective
- Authorization: The operator requested a corrective cycle and accepted all
  findings from the origin task as pertinent on 2026-12-19. No finding was
  waived as overengineering or excessive defensive development.
- Origin task: `.harpia/tasks/past/2026-12-19-HARPIA-INSTALL-INIT-DEFERRED-005.md`
- Replacement task: none

## Objective

Correct only the accepted findings from
`HARPIA-INSTALL-INIT-DEFERRED-005` while preserving its approved harness,
System One, project-local model, and downstream project-harness contract.

## Context and approved decisions

- The origin task was deprecated with a `created` receipt and its findings
  bundle was archived before this task was signed.
- All eight accepted finding IDs in the signed header are in scope. The
  security finding `SEC-INIT-DEV-001` duplicates `QA-REG-005-001` and will be
  corrected through the same implementation path without duplicating behavior.
- Project-harness ownership is strict: validated project metadata is the only
  project-scoped harness source; no compatibility fallback may read the
  removed global `harness.name`.
- Interactive init and developer setup continue to collect project-local
  models; global model preferences remain suggestions/fallbacks and are not
  mutated by these flows.
- When System One is undecided, non-check developer setup must not write
  without a usable interaction. Check previews remain write-free.
- Existing bounded-write, identity, policy, coordination, repair, refresh,
  and selected-harness behavior remains unchanged except where a listed
  finding requires correction.
- The origin's final verification evidence was `1762 passed`, `104 skipped`,
  two existing FastMCP deprecation warnings, passing Ruff, mypy, and
  `git diff --check`; any correction invalidates that evidence and requires
  a new architect-owned full-suite run.

## Scope and non-goals

### Included

- Add focused tests covering all accepted findings and the new selection,
  System One, model-input, retry, and no-write paths.
- Remove legacy test-double fallbacks that read `global_config.harness.name`
  or suppress required project-model prompts.
- Require non-check developer setup to fail before writes when undecided
  System One has no interaction.
- Repair factory-less System One interaction delegation.
- Retry invalid harness and project-model input with bounded actionable
  messages, while distinguishing cancellation from invalid input.
- Sanitize unexpected System One failures and use deliberate cancellation
  wording.
- Restore or replace directly relevant skipped card-005 tests so the new
  acceptance behavior is exercised.

### Excluded

- New features or behavior outside the accepted finding IDs.
- Harness installation, registration, refresh, health checks, or global model
  mutation from init/dev setup.
- Schema migrations, new providers, MCP contract changes, or documentation.
- Reworking unrelated accepted residuals from prior tasks.

## Permitted files

- `src/harpia/engine/use_cases/harness_selection.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/requests.py`
- `src/harpia/adapters/cli/commands/project_lifecycle/**`
- `src/harpia/adapters/cli/commands/models.py`
- `src/harpia/adapters/cli/commands/system_one.py`
- `tests/test_init.py`
- `tests/test_dev_setup.py`
- `tests/test_agent_materialization.py`
- `tests/test_cli_models.py`
- `tests/test_system_one_set.py`
- `tests/test_reviewer_model_resolution.py`
- `tests/test_mcp_implement_stack.py`
- `tests/test_agent_routing_phase3.py`
- `tests/test_diagnostics.py`
- other directly affected focused tests required to restore the accepted
  finding evidence

## Acceptance criteria

- [ ] Focused tests directly cover registered-harness auto-selection,
  multi-selection, zero-registered failure, informational non-registered
  reporting, and project-harness precedence.
- [ ] Focused tests cover both System One branches, the no-reask behavior,
  factory-less interaction delegation, and non-check dev setup without
  interaction failing before writes.
- [ ] Focused tests cover project-local model collection with empty global
  preferences and invalid model input with bounded retry/actionable output
  for init and dev setup.
- [ ] Invalid harness answers retry without discarding the flow; cancellation
  remains distinct from invalid input.
- [ ] Unexpected System One errors do not expose raw exception text and
  cancellation is reported distinctly.
- [ ] Legacy test-double fallbacks are removed; all affected doubles use the
  explicit detected/compatible/registered and decider state.
- [ ] Relevant previously skipped card-005 tests are restored or replaced by
  equivalent assertions for the accepted criteria.
- [ ] Existing behavior outside the accepted finding scope remains intact.
- [ ] The focused perimeter, complete suite, Ruff, mypy, and `git diff --check`
  pass.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_init.py tests/test_dev_setup.py tests/test_cli_models.py tests/test_system_one_set.py tests/test_reviewer_model_resolution.py tests/test_mcp_implement_stack.py tests/test_agent_routing_phase3.py tests/test_diagnostics.py tests/test_agent_materialization.py`

### Architect full-suite gate

- `uv run pytest`

### Other checks

- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

### Post-suite boundary

- After a passing architect full suite, application and test files are frozen.
- Reviewers and gates do not rerun repository suites unless explicitly
  authorized by the architect with the exact command recorded here.
- Any later application/test change invalidates the suite and requires a new
  architect-owned full-suite run.

## Optional gate selection

- Selector answers: `cli-reviewer: yes`, `qa-regression-reviewer: yes`,
  `security-reviewer: yes`.
- Suggested and selected gates: `cli-reviewer`, `qa-regression-reviewer`,
  `security-reviewer`.
- Selector status: `selected`; no unclear answer or additional operator
  confirmation was required.
- Selector receipt resolved family
  `fam_be3a9f5f9d7048a88169474eb27c512b`, instance
  `inst_60c124ebfa2345d1a9b3e7ba931c5da4`, and root
  `/home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia`.
- The independent reviewer pair and final context reviewer remain required.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: `resume_findings` returned persisted reports for
  `reviewer`, `reviewer-2`, `cli-reviewer`, `qa-regression-reviewer`, and
  `security-reviewer`. The corrected advisory call returned
  `human_review_required` per consolidated finding; it performed no automatic
  correction or promotion.
- Finding-analysis limitations: System One metadata is advisory only. Several
  reviewer-2 findings were marked `review_context_unavailable` or
  `finding_too_long`; this does not change their severity. No repository suite
  was rerun by reviewers.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Context reviewer: required after corrective implementation, tests, and review,
  before promotion.
- No reviewer, gate, or context-reviewer bypass is authorized.

## Worktree plan

Single worktree. This is a correction-only cycle rooted at the archived origin
task. The implementer owns only the accepted findings and their focused tests;
the architect owns the full-suite gate; reviewers and gates are read-only after
the suite passes.

## Risks and open decisions

- The corrective test expansion must distinguish actual behavior from
  compatibility test doubles.
- System One provider onboarding remains externally side-effecting; tests must
  use bounded injected interactions/collaborators and avoid unapproved live
  provider effects.
- No operator decisions remain open for the accepted correction scope.

## Completion evidence

- Implementer task-perimeter command:
  `uv run pytest tests/test_init.py tests/test_dev_setup.py tests/test_cli_models.py tests/test_system_one_set.py tests/test_reviewer_model_resolution.py tests/test_mcp_implement_stack.py tests/test_agent_routing_phase3.py tests/test_diagnostics.py tests/test_agent_materialization.py`
  exited `0` with `356 passed` and `50 skipped`.
- The implementer changed the corrective application paths and focused tests
  listed by the task; no full repository suite, review, gate, context handoff,
  or promotion has been performed for this corrective task.
- Architect full-suite hard gate:
  `uv run pytest` exited `0` after `467.54s` wall-clock
  (`ARCHITECT_DURATION_SECONDS=454.98`) with `1803 passed`, `71 skipped`, and
  `2 existing FastMCP deprecation warnings`.
- Final post-suite checks passed: `uv run ruff check .` exited `0` with
  `All checks passed`; `uv run mypy` exited `0` with no issues in 132 source
  files; `git diff --check` exited `0`.
- The live reviewer resolver returned harness `OpenCode`, distinct requested
  installation assignments `openai/gpt-5.6-luna` for `reviewer` and
  `mimo/mimo-v2.6-pro` for `reviewer-2`, both `matched` with no materialized
  drift. The harness has not independently attested launch identity.
- Application and test files are frozen for corrective review. No corrective
  finding-analysis, reviewer, gate, context handoff, or promotion has been
  performed yet.
- `resume_findings` returned all five corrective participants with persisted
  reports. The corrected advisory retry returned `human_review_required` for
  the consolidated report and did not correct or promote anything.

## Deviation report and operator disposition

### High

- `QA-REG-CORR-001` — `qa-regression-reviewer`, duplicate evidence from
  `reviewer` (`REVIEWER-CORR-005-001`): public downstream precedence and both
  init/dev setup System One branches remain insufficiently exercised; relevant
  skipped tests remain.

### Medium

- `CLI-CORR-001-SYSTEMONE-CANCEL` — `cli-reviewer`, duplicate
  `REVIEWER2-CORR001-001`: production `click.Abort` is still reported as
  System One failure rather than cancellation.
- `CLI-CORR-002-SYSTEMONE-FACTORY` — `cli-reviewer`, duplicates
  `QA-REG-CORR-002`, `SEC-CORR-INIT-005-001`, and
  `REVIEWER2-CORR001-005`: factory/provider exception paths can expose raw
  diagnostics.
- `REVIEWER2-CORR001-002`: no oracle for cancellation-versus-invalid mapping.
- `REVIEWER2-CORR001-003`: dev-setup invalid-model and init empty-preference
  prompting lack distinguishing tests.

### Low

- `QA-REG-CORR-003`: shared non-Typer harness selection still aborts on an
  invalid custom interaction answer instead of retrying.
- `REVIEWER2-CORR001-004`: legacy-shaped `harness.name` test doubles remain.
- `REVIEWER2-CORR001-006`: bind-skills and reviewer-resolution precedence lack
  active tests.

### Informational

- `REVIEWER2-CORR001-007`: the main init interaction double inherits silent
  no-op protocol stubs.
- `REVIEWER2-CORR001-008`: one card-005 skip marker remains in `test_cli.py`;
  relevance is unresolved.

System One metadata is advisory only. The corrected advisory retry returned
`human_review_required` per finding with no automatic action. Operator
disposition: on 2026-12-19, the operator approved promotion with all listed
findings accepted as residuals. The operator determined that the evidence gaps
and local diagnostic/cancellation risks are non-blocking; no finding is
described as corrected. No promotion has been performed yet.
