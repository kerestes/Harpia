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

After authorization and conflict checks, the architect calls Harpia's MCP
`sign_task` tool with compact header metadata. Use its returned header as the
first task content; author the task body locally. The tool does not authorize or
write the task, and the complete task body must not be sent to it.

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

- <Exact command and expected result>

## Optional gate selection

Before launch, the architect passes only available registered optional gate IDs
and the repository directory to Harpia MCP `select_gates`; the tool reads this
task's signed header locally. If all answers are definite, launch with `yes`
gates only and do not ask for another selection confirmation. Include each
`unclear` gate as `yes` and ask the operator to authorize launch with the complete
proposed set. A pending result requires manual handling and never means “all
gates” or “no gates.” The independent reviewer pair and final context-reviewer
remain separate.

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
