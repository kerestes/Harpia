---
signature_version: 2
task_id: HARPIA-INIT-AGENT-ROUTING-001
kind: standard
status: active
date: '2026-12-06'
module: engine.use_cases.initialize_project, engine.use_cases.implement_stack, agents
objective: Correct project-agent materialization so harpia init selects exactly one
  onboarding agent by repository mode and implement_stack always materializes the
  architect.
scope_summary: Materialize only planner for starter-only repositories or adopter for
  repositories with existing project content, add architect to every approved stack
  materialization, and update affected handoff contracts and tests.
keywords:
- adopter
- adoption
- architect
- implement-stack
- init
- planner
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---

# Task: Correct project-agent routing and stack architect materialization

## Lifecycle events

```yaml
events:
  - type: canonical-cycle-authorized
    date: '2026-12-06'
    summary: >-
      The operator authorized the canonical development cycle after approving
      the bounded plan for init agent routing and implement_stack architect
      materialization.
  - type: governance-tool-override
    date: '2026-12-06'
    summary: >-
      The operator stated that Harpia MCP is unavailable and explicitly
      authorized the architect to sign the task manually.
    skipped_stages:
      - harpia sign_task call
      - harpia select_gates call
    limitation: >-
      Manual task metadata is an operator-authorized governance record, not
      evidence that either skipped MCP tool passed.
  - type: optional-gates-selected
    date: '2026-12-06'
    summary: >-
      The operator explicitly selected no optional gates. The mandatory
      independent reviewer pair remains required.
    selected_gates: []
  - type: implementation-complete
    date: '2026-12-06'
    summary: >-
      The named python implementer completed the bounded implementation and
      reported no context changes, commits, or pushes. The architect inspected
      the changed paths and retained the implementation for independent review.
  - type: independent-review-complete
    date: '2026-12-06'
    summary: >-
      Reviewer and reviewer-2 completed isolated read-only reviews of the
      current repository, task, diff, acceptance criteria, and fresh
      verification evidence. No confirmed deviations were reported. Reviewer-2
      reported one informational coverage limitation.
  - type: operator-disposition
    date: '2026-12-06'
    summary: >-
      The operator approved promotion and accepted the informational residual
      coverage limitation R2-INFO-001. No corrective cycle was requested.
  - type: context-review
    date: '2026-12-06'
    summary: >-
      The context-reviewer updated current_state.md, architecture.md, and
      decisions.md with the final agent-routing and architect-materialization
      facts. The index required no change. The architect reviewed the
      context-only diff and found it factual, scoped, and consistent.
  - type: promotion
    date: '2026-12-06'
    summary: >-
      The task was promoted after passing verification, isolated mandatory
      reviews, operator approval with R2-INFO-001 accepted as residual risk,
      and architect validation of the final context-only diff.
```

## Status and authorization

- Status: promoted; implementation, verification, independent review,
  operator disposition, and final context handoff are complete.
- Type: standard.
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-06.
- Origin task: none.
- Replacement task: none.
- Task-authoring skill: loaded before authoring.
- Task-signing MCP: unavailable; task signed manually under the recorded
  operator override.
- Gate-selection MCP: unavailable; no optional gates selected by explicit
  operator instruction.
- Optional gates: none.
- Mandatory reviewers: `reviewer`, `reviewer-2`.
- Context reviewer: required after implementation, verification, and review.
- Context handoff: completed; updated
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, and
  `.harpia/context/decisions.md`; `.harpia/context/index.md` required no change.
- Promotion: approved by the operator on 2026-12-06 with `R2-INFO-001`
  accepted as residual informational coverage risk; no corrective cycle
  requested.

## Objective

Correct the project-agent materialization contract:

1. A starter-only project receives only the primary `planner` onboarding agent.
2. A project containing non-starter project content receives only the primary
   `adopter` onboarding agent.
3. Every approved `implement_stack` operation includes and materializes
   `architect`, with its resolved skills and project inventory entry.

For this task, starter-only means the existing classifier's approved entries:
`.git`, README/license files, `.gitignore`, `AGENTS.md`, and supported native
harness directories. Any other root content remains adoption-mode content.

## Context and approved decisions

- `initialize_project.py` currently plans both planner and adopter, changing
  only which one is primary.
- The requested behavior is to materialize exactly one onboarding agent based
  on the existing `adoption_mode` classification.
- `implement_stack.py` currently selects reviewers, context-reviewer, and
  stack-component agents but not architect.
- `architect` is already registered and has an existing resolved
  materialization path through the developer profile and agent materialization
  library.
- Existing project files and exact native targets must continue to be
  preserved unless the existing explicit replacement contract applies.
- The current Harpia context states that both planner and adopter are
  materialized in both init modes; this fact must be corrected during the final
  context-reviewer handoff.
- The planner and adopter source contracts currently reference the other agent
  for peer review. Since only one onboarding agent will be materialized, that
  handoff must not require an unavailable counterpart. The approved direction
  is to use the architect as the post-stack review counterpart, because
  implement_stack will always materialize it.

## Scope and non-goals

### Included

- Conditional planner/adopter planning and materialization in
  `initialize_project`.
- Conditional collision, preservation, and degradation handling for the
  selected onboarding agent.
- Inclusion of architect in the fixed agent selection of `implement_stack`.
- Architect native agent and skill materialization through the existing
  resolver/writer path for OpenCode, Codex, and Claude Code.
- Merged project inventory coverage for architect.
- Planner/adopter handoff wording needed to avoid requiring an absent peer.
- Focused regression and integration tests for both init modes and stack
  materialization.

### Excluded

- Changing the existing starter-content classifier.
- Deleting or migrating planner/adopter files from already initialized
  repositories.
- Changing `harpia dev setup`.
- Changing MCP schemas, adapters, catalog manifests, or stack compatibility.
- Automatically invoking planner, adopter, or architect.
- Generating application source or stack starter files.
- Adding optional review gates.
- Commit, push, promotion, or context changes before the final
  context-reviewer handoff.

## Permitted files

- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `libraries/agents/planner.md`
- `libraries/agents/adopter.md`
- `tests/test_init.py`
- `tests/test_agent_materialization.py`
- `tests/test_context_review_bootstrap.py`
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final
  `context-reviewer` handoff

No other application, installer, harness-registration, catalog, MCP, or
unrelated agent/skill files are authorized.

## Acceptance criteria

- [ ] Starter-only `harpia init` materializes `planner` as primary and does not
      materialize `adopter`.
- [ ] Adoption-mode `harpia init` materializes `adopter` as primary and does
      not materialize `planner`.
- [ ] The selected onboarding agent's required skills and permission
      materialization remain correct in all supported harness renderers.
- [ ] Reviewers and context-reviewer remain materialized according to the
      existing init contract.
- [ ] `implement_stack` always includes `architect` in selected agent IDs,
      native files, skills, and merged `agent_inventory`.
- [ ] Existing native files remain preserved according to the existing
      no-overwrite and replacement contracts.
- [ ] Repeated stack implementation remains idempotent and preserves unrelated
      project inventory entries.
- [ ] Planner and adopter contracts do not require a counterpart that is absent
      from their initialization mode.
- [ ] Focused and complete verification commands pass.

## Errors and confirmation behavior

- Existing initialization hard conflicts remain unchanged.
- Existing replacement confirmations remain required and are not bypassed.
- Existing unsupported-harness and permission-degradation behavior remains
  unchanged.
- No new implicit confirmation or destructive cleanup is introduced.

## Verification

- `.venv/bin/python -m pytest tests/test_init.py tests/test_agent_materialization.py tests/test_context_review_bootstrap.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/implement_stack.py libraries/agents/planner.md libraries/agents/adopter.md tests/test_init.py tests/test_agent_materialization.py tests/test_context_review_bootstrap.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

Record exact commands, exit codes, warnings, and limitations. Full-suite
verification is a hard gate before review launch or promotion.

## Optional gate selection

- Operator-selected optional gates: none.
- `qa-engineer`, `security-reviewer`, and `mcp-specialist` are not selected.
- The operator's explicit no-gates decision is recorded; it does not waive the
  mandatory independent reviewer pair or verification hard gate.
- Gate-selection MCP was skipped because the operator reported MCP unavailable.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`.
- Optional gates: none.
- Context reviewer: required after implementation, verification, and review.
- Reviewer reports must remain isolated until architect consolidation.
- Model-family diversity is not claimed unless independently established.

## Worktree plan

Not parallelized. Initialization routing, stack selection, agent contracts, and
their tests share one materialization contract and overlapping verification.

## Risks and open decisions

- Existing generated projects with both onboarding agents are outside this
  correction and will retain those files.
- The context documents currently describe the old both-agents behavior and
  require a factual update after implementation.
- The architect's post-stack role is materialized by `implement_stack`, but this
  task does not automatically invoke it.

## Implementation and verification evidence

- Implementer report: `python-implementer` completed the authorized whitelist
  and reported 68 focused tests, 578 full-suite tests, Ruff, mypy, and diff
  checks passing. This report is not treated as proof without fresh architect
  verification.
- Architect inspection: changed application paths are limited to
  `initialize_project.py` and `implement_stack.py`; maintained agent contracts
  and the three affected test files are also changed. No context files,
  commits, or pushes were produced. The task file is ignored by the repository
  policy and is retained as the active governance record.
- Fresh verification:
  - `.venv/bin/python -m pytest tests/test_init.py tests/test_agent_materialization.py tests/test_context_review_bootstrap.py`
    — exit 0; 68 passed in 26.17s; no warnings reported.
  - `.venv/bin/python -m pytest`
    — exit 0; 578 passed in 74.63s; no warnings reported.
  - `.venv/bin/python -m ruff check src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/implement_stack.py libraries/agents/planner.md libraries/agents/adopter.md tests/test_init.py tests/test_agent_materialization.py tests/test_context_review_bootstrap.py`
    — exit 0; `All checks passed!`.
  - `.venv/bin/python -m mypy`
    — exit 0; `Success: no issues found in 77 source files`.
  - `git diff --check`
    — exit 0; no output.
- Verification limitation: no optional gates were run because the operator
  explicitly selected none. Independent review is complete.

## Independent review reports

### reviewer

- Result: no confirmed deviations.
- Scope: inspected the complete diff, task, whitelist, acceptance criteria,
  fresh verification, initialization routing, stack selection, handoff
  contracts, preservation, rollback, architecture, and tests.
- Limitations: no optional gates; no live OpenCode, Codex, or Claude Code CLI
  interoperability run.
- Report remained isolated from `reviewer-2` until both reviews completed.

### reviewer-2

- Result: no confirmed deviations.
- Scope: independently inspected the complete diff, task, whitelist,
  acceptance criteria, fresh verification, contracts, native materialization,
  inventory merging, regressions, and test coverage.
- Limitations: no optional gates; no live native harness runtime enforcement
  run.
- Report remained isolated from `reviewer` until both reviews completed.

## Consolidated deviation report

Findings are ordered by severity. No Critical, High, Medium, or Low findings
were reported.

### Informational

#### R2-INFO-001 — No direct zero-component architect regression test

- **Source:** `reviewer-2`
- **File and line:** `tests/test_agent_materialization.py:466-506`;
  implementation at `src/harpia/engine/use_cases/implement_stack.py:25-30`.
- **Violated criterion:** Acceptance criterion requiring `implement_stack` to
  always include `architect` in selected IDs, native files, skills, and merged
  inventory.
- **Evidence:** The implementation includes `architect` in the fixed selection.
  Existing selection coverage exercises component/domain combinations but does
  not independently execute a no-optional-component plan and assert architect
  materialization, skills, and inventory.
- **Cause:** Existing tests focus on component-agent selection cases.
- **Impact:** A future regression limited to the base/no-component path could
  evade direct behavioral coverage. Current implementation and full suite
  verification are passing.
- **Potential solution:** Add a no-component `ApprovedStackPlan` test asserting
  architect selection, native output, required skills, and merged inventory.
- **Disposition:** Informational residual coverage limitation; not an
  acceptance-blocking deviation. Accepted by the operator on 2026-12-06;
  no corrective cycle requested.

### Rejected, duplicate, out-of-scope, and environment observations

- Stale `.harpia/context/current_state.md` and
  `.harpia/context/architecture.md` descriptions are pending the required
  final context-reviewer handoff, not a current implementation deviation.
- Existing generated projects containing both onboarding agents are explicitly
  outside the correction scope.
- No optional gates were run because the operator explicitly selected none.
- Live native harness CLI interoperability was not run; deterministic renderer
  tests and existing documented limitations cover this environment boundary.
- No duplicate or contradictory reviewer findings were reported.

## Completion evidence

The operator approved promotion on 2026-12-06 and accepted
`R2-INFO-001` as residual informational risk. No corrective cycle was
requested. The final context-reviewer handoff completed with changes limited
to `.harpia/context/**`; the architect reviewed that diff and found no
conflicts or scope violations.
