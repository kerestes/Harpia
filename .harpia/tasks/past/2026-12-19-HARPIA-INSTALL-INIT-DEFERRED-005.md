---
signature_version: 2
task_id: HARPIA-INSTALL-INIT-DEFERRED-005
kind: standard
status: deprecated
date: '2026-12-19'
module: engine, cli
objective: Make harpia init and harpia dev setup select a registered harness per project,
  configure System One when undecided through shared use cases, and always collect
  project-local models while keeping global models explicit CLI-only settings.
scope_summary: Share registered-harness selection and deferred System One handling
  between init and dev setup; prompt for local project models; materialize selected
  harnesses; migrate downstream consumers from global harness.name; report detected
  non-registered harnesses without selecting them.
keywords:
- dev-setup
- harness-selection
- init
- project-models
- registered
- system-one
origin_task: null
replacement_task: HARPIA-INSTALL-INIT-DEFERRED-005-CORR-001
accepted_findings: []
result_summary: Original implementation completed and verified, but the operator accepted
  all persisted review findings as pertinent and requested a corrective cycle. The
  task is deprecated without claiming promotion.
verification_summary: Architect full-suite uv run pytest passed with 1762 passed,
  104 skipped, and two existing FastMCP deprecation warnings; uv run ruff check .,
  uv run mypy, and git diff --check passed. Review findings and the missing reviewer
  receipt are archived with the task.
source_path: .harpia/tasks/future/install-init-redesign/005-init-deferred-questions.md
---

# Task: Init and developer setup harness selection

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: The operator authorized launch of the canonical development cycle on 2026-12-19 after approving the refined init and developer-setup plan.
- Origin task: none
- Replacement task: none

## Objective

Make `harpia init` and `harpia dev setup` select a registered harness per
project, configure System One when its provider is `undecided` through the
shared use case, and always collect project-local reviewer models while
keeping global model changes explicit through the existing CLI.

## Context and approved decisions

- `HarnessSettings` records `detected`, `compatible`, and `registered`
  harnesses; it no longer has a single global `name`.
- Only `registered` harnesses are selectable. A detected or compatible
  harness that is not registered is non-operational for this task.
- Init and developer setup share the registered-harness selection behavior.
  Developer setup remains the specialized Harpia-checkout materialization
  workflow after selection.
- When multiple registered harnesses exist, interactive callers prompt only
  among those harnesses. When none exist, the operation fails before project
  writes and explains the non-operational detected state.
- Non-registered detected harnesses may be shown as informational status, but
  init and developer setup must not register or install them.
- `harpia init` and `harpia dev setup` always ask for project-local models
  when using their interactive paths. Global model preferences are suggestions
  or fallback only; they are never configured by init or developer setup.
  Global changes remain explicit through `harpia models set --global`.
- If System One is `undecided`, both initialization flows ask whether to
  configure it. Yes delegates to `set_system_one`; no delegates to the same
  use case with provider `none` and presents the approved `harpia systemone
  set` hint. A decided provider is not asked again.
- The selected project harness is the source for project-scoped
  materialization, stack implementation, skill binding, and reviewer-model
  resolution. The checkout-specific developer profile uses the same selected
  harness.
- Existing identity, derivation, policy, replacement, repair, refresh, and
  bounded-write behavior remain unchanged.
- No project or global configuration schema migration, new provider, MCP
  contract, harness installation, or harness registration is included.

## Scope and non-goals

### Included

- Add a shared, typed registered-harness selection boundary and status
  presentation used by both init entrypoints.
- Extend init and developer-setup interactions for harness selection,
  System One decisions, and project-local model selection.
- Make developer setup perform the harness preflight before metadata planning
  or materialization and use the selected harness throughout its existing
  profile, repair, refresh, preview, and persistence paths.
- Remove project-scoped dependence on `global_config.harness.name` from init,
  developer setup, stack implementation, skill binding, reviewer resolution,
  and diagnostics as applicable.
- Persist one selected harness and the selected local model declarations in
  project metadata without changing the schema.
- Keep `dev setup --check --json` write-free and non-interactive when the
  harness choice is ambiguous: it must fail with a bounded diagnostic rather
  than corrupting JSON with a prompt. Interactive non-JSON flows may prompt
  among registered harnesses.
- Add focused regression and transition tests for both entrypoints and
  downstream project consumers.

### Excluded

- Installing, registering, refreshing, or health-checking harnesses during
  init or developer setup.
- Prompting for or changing global reviewer model preferences from either
  initialization flow.
- Changes to the global configuration schema, MCP tool contracts, provider
  implementations, identity/derivation rules, policy semantics, or unrelated
  installer behavior.
- Documentation changes assigned to the later documentation card.

## Permitted files

- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `src/harpia/engine/use_cases/harness_selection.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/engine/use_cases/bind_skills.py`
- `src/harpia/engine/use_cases/resolve_reviewer_models.py`
- `src/harpia/engine/use_cases/diagnostics.py`
- `src/harpia/adapters/cli/commands/project_lifecycle/**`
- `src/harpia/adapters/cli/commands/models.py`
- `src/harpia/adapters/cli/commands/system_one.py`
- `tests/test_init.py`
- `tests/test_dev_setup.py`
- `tests/test_cli_models.py`
- `tests/test_system_one_set.py`
- `tests/test_reviewer_model_resolution.py`
- `tests/test_mcp_implement_stack.py`
- `tests/test_agent_routing_phase3.py`
- `tests/test_diagnostics.py`
- `tests/test_agent_materialization.py`
- other directly affected focused tests only when required by the transition

## Acceptance criteria

- [ ] With one registered harness, init and developer setup select it without
  asking for a harness.
- [ ] With multiple registered harnesses, interactive init and developer setup
  prompt only among registered harnesses and persist the selected value.
- [ ] With no registered harnesses, both flows fail before project writes and
  report detected/compatible non-operational harnesses without selecting them.
- [ ] Detected harnesses that are not registered are presented only as
  informational state; no registration or installation is attempted.
- [ ] Developer setup performs harness selection before metadata planning and
  uses the selected harness for all generated profile targets, previews, and
  project metadata.
- [ ] Init and developer setup ask for project-local reviewer models on their
  interactive paths even when global model preferences are empty.
- [ ] Neither init nor developer setup changes global model preferences;
  `harpia models set --global` remains the explicit global mutation path.
- [ ] When System One is `undecided`, both flows offer the decision, delegate
  both branches to the shared System One use case, and do not ask again after
  a configured or explicit `none` state.
- [ ] Stack implementation, skill binding, reviewer resolution, and relevant
  diagnostics honor the selected project harness rather than a removed global
  harness name.
- [ ] Existing identity/derivation, policy confirmation, replacement,
  repair, refresh, rollback, and coordination behavior remains preserved.
- [ ] `dev setup --check` remains write-free; `--check --json` does not emit
  an interactive prompt when multiple registered harnesses make selection
  ambiguous.
- [ ] Focused tests pass, the complete declared suite passes, Ruff passes,
  mypy passes, and `git diff --check` passes.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_init.py tests/test_dev_setup.py tests/test_cli_models.py tests/test_system_one_set.py tests/test_reviewer_model_resolution.py tests/test_mcp_implement_stack.py tests/test_agent_routing_phase3.py tests/test_diagnostics.py`

### Architect full-suite gate

- `uv run pytest`

### Other checks

- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in this task.
- Reviewers and gates may run supplemental task-specific tests only in isolated
  `/tmp/opencode/HARPIA-INSTALL-INIT-DEFERRED-005/` workspaces.
- Any application or test change after the architect's passing suite
  invalidates that evidence and requires a new architect-owned full-suite run.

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
- The independent reviewer pair and final context reviewer remain required
  outside optional gate selection.

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: The advisory `harpia_review_findings` call was
  first sent with the wrong advisory shape and returned
  `human_review_required`/`finding_malformed` for all positions. A corrected
  advisory retry returned `human_review_required` for all seven consolidated
  findings, with no automatic correction or promotion. Per-finding statuses,
  diagnostics, and System One metadata are retained in the MCP receipt.
- Finding-analysis limitations: the first advisory attempt was malformed;
  the corrected advisory result is advisory only and does not decide severity,
  acceptance, correction, or promotion. `reviewer` found no deviations
  conversationally but has no persisted receipt because Harpia rejects an
  empty participant batch. `reviewer-2`, `cli-reviewer`,
  `qa-regression-reviewer`, and `security-reviewer` persisted reports.
- Automatic correction: false
- Automatic promotion: false

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `cli-reviewer`,
  `qa-regression-reviewer`, `security-reviewer`
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- No operator bypass has been authorized for this cycle.

## Worktree plan

Single worktree. The implementer owns the bounded application and focused test
changes. The architect owns the complete suite gate. Reviewers and optional
gates are read-only after the suite passes. The context reviewer may edit only
`.harpia/context/**`.

## Risks and open decisions

- The installer-recorded harness state can become stale; this task consumes
  the recorded state and does not refresh or register harnesses.
- Registration failure reasons are not persisted in the global lists, so
  non-registered status must not claim a specific failure cause.
- Existing native generated files and model materialization must continue to
  use bounded replacement and expected-byte protections.
- The current future-card text is superseded by the operator-approved plan:
  global model preferences are not prompted or mutated by init/dev setup.

## Completion evidence

- Implementer task-perimeter command:
  `uv run pytest tests/test_init.py tests/test_dev_setup.py tests/test_cli_models.py tests/test_system_one_set.py tests/test_reviewer_model_resolution.py tests/test_mcp_implement_stack.py tests/test_agent_routing_phase3.py tests/test_diagnostics.py`
  exited `0` with `255 passed` and `83 skipped`.
- The implementer also reported scoped Ruff and `git diff --check` success;
  exact scoped command output was not retained.
- Architect full-suite hard gate:
  `uv run pytest` exited `1` after `432.28s` wall-clock
  (`ARCHITECT_DURATION_SECONDS=424.52` from `/usr/bin/time`).
  Result: `1760 passed`, `104 skipped`, `2 failed`, and `2 warnings`.
- The two failures are existing `tests/test_agent_materialization.py` cases
  that construct project metadata with `harnesses: []` and then call
  `implement_stack`; the new project-harness contract correctly rejects that
  metadata before materialization. The warnings are two
  `FastMCPDeprecationWarning` instances for test access to deprecated
  `Tool.inputSchema`/`Tool.outputSchema`.
- Reviewers, optional gates, context handoff, and promotion were not launched
  because the architect hard gate failed.
- The operator authorized a same-task correction: update the two directly
  affected test fixtures to declare the selected `OpenCode` harness, preserve
  the project-harness contract without adding a global fallback, and rerun the
  architect full-suite gate. If that rerun fails, analyze and append the new
  failure before requesting the same implementer session to correct it again.
- After that correction, the architect reran the exact full-suite command
  `uv run pytest`; it exited `0` after `444.14s` wall-clock
  (`ARCHITECT_DURATION_SECONDS=435.52`) with `1762 passed`, `104 skipped`, and
  `2 warnings`. The warnings are the existing FastMCP deprecations for test
  access to `Tool.inputSchema` and `Tool.outputSchema`.
- Post-suite checks: `uv run ruff check .` exited `0` (`All checks passed`);
  `git diff --check` exited `0`; `uv run mypy` exited `1` with four typing
  errors in the new harness-selection and interaction code:
  `harness_selection.py:121` (`no-any-return`), missing return annotations at
  `initialize_project.py:162` and
  `project_lifecycle/interactions.py:47,312`. Reviewers and gates remain
  blocked because the declared mypy check has not passed. The passing suite
  evidence is invalidated by any subsequent application/test change.
- After the typing correction, the architect reran the exact full-suite
  command `uv run pytest`; it exited `0` after `464.15s` wall-clock
  (`ARCHITECT_DURATION_SECONDS=455.59`) with `1762 passed`, `104 skipped`, and
  `2 warnings`. The same two FastMCP deprecation warnings remain.
- Final post-suite checks passed: `uv run ruff check .` exited `0` with
  `All checks passed`; `uv run mypy` exited `0` with no issues in 132 source
  files; `git diff --check` exited `0`.
- Application and test files are now frozen for review. The live reviewer
  resolver returned harness `OpenCode`, distinct installation assignments
  `openai/gpt-5.6-luna` for `reviewer` and `mimo/mimo-v2.6-pro` for
  `reviewer-2`, both `matched` with no materialized drift. The requested
  assignments are resolved; launch attestation will be recorded only if the
  harness returns it.
- The `reviewer` participant reported no deviations but did not submit an
  initial MCP batch. A same-session submission attempt with an empty batch was
  rejected with the sanitized error `field 'findings' must not be empty`; no
  report was written. This participant is therefore missing a persisted
  receipt, and no reviewer pass is inferred from the conversational report.
- The resolver's requested reviewer assignments were distinct, but the
  harness returned no independent model attestation for the launched
  sessions. No cross-family identity claim is made from launch parameters
  alone.
- `resume_findings` returned four persisted participants:
  `cli-reviewer`, `qa-regression-reviewer`, `reviewer-2`, and
  `security-reviewer`. It returned no persisted `reviewer` report.
- Ordered consolidated deviations are recorded below for operator disposition.

## Deviation report and operator disposition

### High

- `REVIEWER2-005-001` — participant `reviewer-2`, source
  `reviewer-2.md`: no focused regression/transition tests cover the new
  init/dev-setup behavior; the full-suite pass cannot distinguish regressions
  in the new acceptance criteria.

### Medium

- `CLI-INIT-LOCAL-MODEL-VALIDATION-001` — participant `cli-reviewer`, source
  `cli-reviewer.md`: invalid project-local model input exposes a traceback in
  init and only a generic non-actionable error in dev setup.
- `REVIEWER2-005-002` — participant `reviewer-2`, source
  `reviewer-2.md`: compatibility fallbacks can let global `harness.name`
  override the persisted project harness and can suppress the dev-setup
  local-model prompt for legacy-shaped doubles.
- `QA-REG-005-001` — primary participant `qa-regression-reviewer`, source
  `qa-regression-reviewer.md`; duplicate `SEC-INIT-DEV-001` from
  `security-reviewer/security-reviewer.md`: non-check `dev_setup` with
  `interaction=None` can write while System One remains undecided.

### Low

- `REVIEWER2-005-003` — participant `reviewer-2`, source
  `reviewer-2.md`: the factory-less System One interaction fallback passes
  `None` instead of the supplied interaction.
- `REVIEWER2-005-004` — participant `reviewer-2`, source
  `reviewer-2.md`: invalid harness input aborts instead of retrying and is
  conflated with cancellation.

### Informational

- `REVIEWER2-005-005` — participant `reviewer-2`, source
  `reviewer-2.md`: System One failures interpolate raw exception text and
  label cancellation as setup failure.

System One metadata is advisory only. The CLI, QA, and security findings
reported `no_suspicion_detected`/`consistent` with no triage tags. Reviewer-2
reported `human_review_required` for findings affected by
`finding_too_long`/`review_context_unavailable`; this does not alter their
severity or disposition. The corrected advisory retry returned
`human_review_required` per finding with no automatic action.

Operator disposition: the operator accepted all reported findings as pertinent
and requested a corrective cycle on 2026-12-19. No finding was classified as
overengineering or excessive defensive development. No correction or promotion
has been performed yet.
