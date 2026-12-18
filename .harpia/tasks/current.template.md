# Task: <short name>

## Signature metadata

```yaml
signature_version: 2
task_id: <stable caller-supplied ID>
kind: <standard | corrective | continuation | governance>
status: active
date: <YYYY-MM-DD>
module: <module>
objective: <objective>
scope_summary: <compact scope>
keywords: []
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
```

After authorization and conflict checks, the architect classifies the resolved
instance's `current.md` and calls Harpia's MCP `sign_task` tool with the
instance `directory` and compact header metadata. The architect never creates
or writes `current.md` itself: absent or at most 5 lines proceeds without
`overwrite`; generated content determined byte-identical authoritatively by
the tool is an identical retry; more
than 5 written lines requires informing the operator with the existing
task_id, objective, and date and asking an explicit overwrite-consent
question — only an explicit yes sets `overwrite=true`, which records declared
consent, not authenticated identity. The tool creates the file containing only
the serialized signed header through the bounded writer and never accepts the
task body; append the first body text at EOF without editing the header. The
sole exception is the narrow recorded `operator-bypass` when the tool call was
attempted and failed or was unavailable under explicit operator authorization.

## Lifecycle events

These machine-readable events are task-body records, separate from the signed
header. Append an event for each corrective cycle or explicitly authorized
operator bypass; do not treat skipped checks as passed.

```yaml
events: []
```

## Status and authorization

- Status: <active | under-review | decision-pending | incomplete | promoted | deprecated>
- Type: <standard | corrective | continuation | governance>
- Authorization: <exact operator authorization and date>
- Origin task: <path or "none">
- Replacement task: <path or "none">

## Objective

<Observable outcome>

## Plan objectives

- OBJ-001: <Short objective>
- OBJ-002: <Short objective>

## Context and approved decisions

<Relevant facts and context paths>

## Scope and non-goals

### Included

- <Specific behavior>

### Excluded

- <Explicit non-goal>

## Permitted files

- <Paths>

## Acceptance criteria

- [ ] <Observable criterion>

## Verification

### Implementer task-perimeter tests

- <Exact focused test command(s), task behavior covered, and expected result>

### Architect full-suite gate

- <Exact complete-suite command and expected result; architect runs it after
  implementer perimeter tests pass and before reviewers/gates are launched>

### Other checks

- <Exact lint/type/build/other command, owner, and expected result>

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless the architect explicitly authorizes the
  exact command in the active task.
- Reviewers/gates may run supplemental task-specific custom tests only in
  isolated `/tmp/opencode/<task-id>/` workspaces without modifying the
  repository.
- Application/test changes after the architect's passing suite invalidate that
  evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Before launch, the architect passes only available registered optional gate IDs
and the repository directory to Harpia MCP `select_gates`; the tool reads this
task's signed header locally. If all answers are definite, launch with `yes`
gates only and do not ask for another selection confirmation. Include each
`unclear` gate as `yes` and ask the operator to authorize launch with the complete
proposed set. A pending result requires manual handling and never means “all
gates” or “no gates.” The independent reviewer pair and final context-reviewer
remain separate.

Reviewers and optional gates inspect architect-recorded verification evidence
and do not rerun repository test suites by default. They may perform supplemental
custom tests in isolated `/tmp/opencode/<task-id>/` workspaces. Any suite run
requires explicit architect authorization recorded in this task.

## Finding analysis

- Finding-analysis status: <analyzed | pending | human_review_required | unavailable | uncertain>
- Finding-analysis results: <per-finding status, alerts, and diagnostics>
- Finding-analysis limitations: <limitations or none>
- Automatic correction: <false>
- Automatic promotion: <false>

## Agents, reviewers, and context

- Implementer: <agent>
- Independent reviewers: <reviewer and reviewer-2; initial reports are isolated>
- Optional gates available to the selector: <registered, currently available gate IDs>
- Ollaya gate answers: <gate ID: yes | no | unclear>
- Suggested gates: <yes and unclear gates>
- Operator confirmation for unclear results: <not required | authorized | declined | pending>
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

<Parent/child tasks, dependencies, file ownership, and integration order, or "Not parallelized">

## Risks and open decisions

<Questions; do not assume answers>

## Completion evidence

<Commands actually run, results, overrides, skipped checks, and limitations>

## Deviation report and operator disposition

<Ordered findings and disposition>
