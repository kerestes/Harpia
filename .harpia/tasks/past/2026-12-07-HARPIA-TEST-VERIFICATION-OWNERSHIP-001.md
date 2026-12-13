---
signature_version: 2
task_id: HARPIA-TEST-VERIFICATION-OWNERSHIP-001
kind: governance
status: promoted
date: '2026-12-07'
module: agent-governance
objective: Define task-scoped test ownership for implementers, full-suite verification
  by the architect, and post-verification review boundaries.
scope_summary: Update canonical architect, implementer, reviewer, and task-governance
  instructions; no application changes or delegated agents.
keywords:
- agent governance
- test scope
- testing ownership
- verification
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Canonical agent and task-governance instructions now assign task-perimeter
  testing to implementers, full-suite verification to the architect, and post-suite
  repository-suite avoidance to reviewers/gates. Reviewers retain permission for supplemental
  custom tests in isolated /tmp/opencode task workspaces.
verification_summary: Structural checks confirmed all four implementation roles, seven
  review/gate roles, context-reviewer, architect, task template, task README, and
  task-authoring guidance carry the required boundaries. git diff --check passed.
  No application tests run per governance-only override.
source_path: null
---

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-07"
    authorized_by: operator
    scope: "Direct governance-only edits to canonical agent and task-governance instructions."
    skipped_stages:
      - implementation agent
      - independent reviewers
      - optional review gates
      - context-reviewer
      - application behavior verification
    reason: "The operator directly requested the architect to change the library agent and testing workflow instructions."
```

## Status and authorization

- Status: promoted after structural verification.
- Type: governance.
- Authorization: The operator requested direct architect edits to define task-perimeter testing by implementers, one full-suite gate owned by the architect, and no routine suite reruns by later reviewers; reviewers may use isolated custom tests in `/tmp`.
- Origin task: none.
- Replacement task: none.

## Objective

Update the canonical architect, developer, reviewer/gate, context-reviewer, and
task-governance instructions so test execution follows this ownership:

1. Implementers run only tests within the authorized task perimeter.
2. The architect runs the task-declared complete suite once after implementer
   perimeter verification and before review.
3. After the architect's full-suite pass, reviewers and gates do not rerun
   repository test suites by default. Reviewers/gates may run task-specific
   custom tests isolated under `/tmp/opencode`; full-suite execution by a
   reviewer requires explicit architect authorization.
4. No post-suite agent changes application/test code. Any later authorized
   application/test change invalidates the previous full-suite evidence and
   requires the architect to rerun the full suite before promotion.

## Scope and non-goals

### Included

- Update canonical architect workflow instructions.
- Update all canonical delegated implementation-agent instructions.
- Update both general reviewers, applicable specialized review gates, and
  context-reviewer instructions.
- Update task-authoring guidance, the active-task template, and task lifecycle
  documentation so each verification owner and command is explicit.

### Excluded

- Application code, application tests, runtime behavior, CI configuration, or
  test-suite implementation.
- Changes to test strategy beyond assigning who runs task-perimeter,
  full-suite, and isolated custom checks.
- Invoking developer, reviewer, gate, or context-reviewer agents for this
  governance-only task.

## Permitted files

- `libraries/agents/architect.md`
- `libraries/agents/backend-developer.md`
- `libraries/agents/frontend-developer.md`
- `libraries/agents/database-specialist.md`
- `libraries/agents/design-specialist.md`
- `libraries/agents/reviewer.md`
- `libraries/agents/reviewer-2.md`
- `libraries/agents/qa-engineer.md`
- `libraries/agents/security-reviewer.md`
- `libraries/agents/mcp-specialist.md`
- `libraries/agents/database-reviewer.md`
- `libraries/agents/design-reviewer.md`
- `libraries/agents/context-reviewer.md`
- `libraries/skills/task-authoring/SKILL.md`
- `.harpia/tasks/current.template.md`
- `.harpia/tasks/README.md`

Preserve all pre-existing worktree changes outside these paths.

## Acceptance criteria

- [x] Each implementer is instructed to run only tests in the task's authorized
  perimeter, including focused TDD tests, and not to run the full suite.
- [x] The task contract distinguishes implementer perimeter tests from the
  architect-owned complete-suite command.
- [x] The architect runs the complete task-declared suite after perimeter tests
  pass and before launching reviews; a failure blocks progression.
- [x] Reviewers and gates are instructed not to run repository test suites by
  default, unless the architect explicitly authorizes a suite run.
- [x] Reviewers/gates may run relevant custom tests only in isolated temporary
  locations under `/tmp/opencode`, without modifying the repository.
- [x] Context-reviewer consumes architect verification evidence and does not
  rerun the suite.
- [x] After the architect's passing full-suite gate, no agent modifies
  application/test code; a later authorized source/test change invalidates the
  suite evidence and returns ownership of a full-suite rerun to the architect.
- [x] No application files or tests are edited.

## Verification

Governance-only structural verification:

- Inspect all permitted documents for consistent, non-contradictory
  responsibility boundaries.
- Confirm each canonical implementer, reviewer/gate, and context reviewer has
  the required test policy.
- Confirm the task template and lifecycle README assign verification ownership
  consistently with the architect instructions.
- Run `git diff --check`.

No application behavior or test-suite execution is required for this
documentation-only governance change.

## Agents, reviewers, and context

- Implementer: architect directly, under the explicit operator governance-only
  override.
- Independent reviewers: skipped by explicit operator governance-only override.
- Optional gates: skipped by explicit operator governance-only override.
- Context reviewer: skipped; this change is itself a direct governance override
  and does not change application context facts.

## Worktree plan

Use the current default repository worktree. Do not create another worktree.

## Risks and open decisions

- Full-suite evidence becomes stale if application or test code changes after
  the architect gate; instructions must make this invalidation explicit.
- Reviewers' custom `/tmp/opencode` checks are optional and must not be
  represented as the project-suite result.
- Preserve the existing active/uncommitted application and context changes.

## Completion evidence

- Direct governance-only update; no implementation or review subagent was
  called. No application source or tests were edited.
- Structural verification confirmed:
  - all four canonical delegated implementer agents prohibit full-suite runs and
    require task-perimeter testing;
  - both general reviewers and all five specialized gates prohibit repository
    suite reruns by default and allow supplemental custom tests in isolated
    `/tmp/opencode/<task-id>/` directories;
  - context-reviewer relies on the architect's recorded suite evidence and does
    not execute suites;
  - architect ownership, task template, task README, and task-authoring guidance
    assign the full-suite gate and invalidate it after later application/test
    edits.
- `git diff --check` — exit 0.
- No application test suite was run; this was a governance-only change and the
  operator explicitly skipped application behavior verification.
- An initial grep probe returned false negatives because of line-wrapped text
  and equivalent wording; the corrected structural checks passed. No document
  defect was found from those probe results.
- Existing modified application/context files and the prior promoted task
  archive were pre-existing work and were preserved.

## Final report and disposition

- Promoted the governance record after structural verification.
- No implementation, review, gate, or context-reviewer handoff was performed,
  per the recorded operator override.
- No commit or push was performed.

## Deviation report and operator disposition

Not applicable; no application behavior or review findings are in scope.
