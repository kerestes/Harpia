---
name: task-authoring
description: Turns approved work into a bounded, machine-searchable task record with explicit scope, lineage, verification, corrective cycles, and operator bypass events.
---

# Task Authoring

A task is a bounded work contract and lifecycle record. Its content should let
the implementer act without guessing scope, and let later readers distinguish
authorization, task lineage, evidence, and explicitly skipped validation.
Backlog entries and proposals are not authorization.

The operator owns authorization and scope. The architect agent owns the task
creation lifecycle and the timing of the signing-tool call. This skill teaches
how to prepare the task and its metadata; it does not authorize work or grant
permissions.

## Prepare a bounded task

Record one observable objective, relevant approved decisions, included work,
non-goals, exact permitted files, acceptance criteria, verification commands,
risks, and unresolved choices. Keep acceptance criteria observable and
project-specific; do not invent frameworks, budgets, commands, or behavior.

In the task body add `## Plan objectives` with one compact bullet per
objective, using stable unique IDs such as `- OBJ-001: Short outcome.` and
`- OBJ-002: Another outcome.` Keep the normal objective, scope, and detailed
acceptance criteria. IDs are association hints, not evidence or a requirement
for an implementer to declare each objective complete.
The task body **must** contain a literal `## Acceptance criteria` heading with
at least one observable criterion. This exact heading is required by the
participant review-context loader; synonyms such as “Scope and acceptance” are
not accepted, and participant submission may otherwise fail despite a valid
signed header.

## Verification ownership

Every active task separates test ownership explicitly:

- List exact, task-perimeter test commands for the implementer. These cover the
  authorized change and its TDD loop; the implementer does not run the complete
  repository suite.
- List the exact complete-suite command as an architect-owned hard gate to run
  after implementer perimeter verification and before launching reviewers.
- List any lint, type, build, or other checks with their owner where that is not
  obvious.
- State that the architect records the full-suite command and result. Reviewers
  and gates rely on that evidence and do not rerun repository test suites unless
  the architect explicitly authorizes a particular command and records why.
- Reviewers and gates may run task-specific custom tests in isolated
  `/tmp/opencode/<task-id>/` workspaces without changing the repository. Treat
  those checks as supplemental evidence, not as the repository-suite result.
- After the architect's suite passes, application/test files are frozen. Any
  later authorized application/test change invalidates that suite evidence and
  requires the architect to run the full suite again before promotion.

For a parent/child plan, define each child's objective, dependency, exclusive
file ownership, integration order, verification, and relationship to the parent
scope. Do not split work whose decisions or ownership are still shared.

## Harpia task-header contract

The architect follows `libraries/agents/architect.md` for authorization,
conflict handling, and when to call the Harpia MCP tool `sign_task`. This
instance-bound tool resolves the exact local instance from `directory`,
normalizes compact header metadata, and creates `.harpia/tasks/current.md`
containing only the serialized signed header through the bounded writer. It
never accepts the task body, does not authorize the task, and creates no
cryptographic signature. Its receipt carries the task_id, header, resolved
path and identity, outcome, header hash, best-effort coordination state, and
— on overwrite — the previous task identity/hash and archived path.

The architect never creates or writes `current.md` itself. Before calling,
classify the resolved file: absent or at most 5 lines proceeds without
`overwrite`; generated content determined byte-identical authoritatively by
the tool is an identical retry; more
than 5 written lines requires informing the operator with the existing
task_id, objective, and date and asking an explicit overwrite-consent
question — only an explicit yes sets `overwrite=true`. The flag records
declared consent relayed by the architect, not authenticated caller identity.
On consented overwrite the predecessor is archived verbatim in the same
bounded-writer transaction at `.harpia/tasks/past/<date>-<previous_task_id>.md`;
a colliding archive path aborts the whole transaction. Non-regular,
symlinked, unreadable, or non-UTF-8 targets are refused even with
`overwrite=true`. The sole exception to never creating the file is the
narrow recorded bypass: the tool call was actually attempted and failed or
was unavailable, the operator explicitly authorized manual creation, and an
`operator-bypass` lifecycle event records it without claiming tool-signed
evidence.

When that agent procedure calls for a new task:

- Send the resolved instance `directory` plus only the supported compact
  metadata: `task_id`, `kind`, `objective`, `scope_summary`, `module`,
  `origin_task`, `accepted_findings`, `keywords`, and `source_path`. The task
  body is authored locally, appended at EOF without editing the header, and
  must never be sent to `sign_task`.
- Supply task identity, kind, objective, and scope as explicit facts; do not
  infer authorization, kind, lineage, or accepted findings from descriptive
  prose.
- Use `standard` for a new task without an origin; use `corrective` only with
  an origin task and accepted finding IDs; use `continuation` with an origin
  and no corrective findings. A governance task must not contain corrective
  findings.
- The tool normalizes/deduplicates keywords and applies its current bounds.
  Keywords aid indexing; they do not replace structured lineage or lifecycle
  events.
- If signing is refused or fails, do not create the task file, apart from the
  narrow recorded bypass above.

The current serialized header is version 2. It contains no
`corrective_loop_subject`: correction history is represented by task lineage,
and bypasses are separate lifecycle events. Historical version-1 task headers
may still contain that unused field; preserve archived records rather than
rewriting them.

An authorized continuation appended to the same current task preserves that
task's identity and header. Do not call `sign_task` to create a second identity
unless the operator authorizes a new task.

## Record corrective cycles

Each corrective task is a distinct task with `kind: corrective`, its immediate
`origin_task`, and the accepted finding IDs it addresses. When the replaced
task is finalized, set its `replacement_task` to the new task. Keep finding IDs
stable and do not count unrelated follow-up work as a correction.

Do not store a mutable cycle count. For future history searches, add one
`corrective-cycle` entry to the task's `Lifecycle events` YAML block:

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-ROOT-TASK
  origin_task: .harpia/tasks/past/HARPIA-ORIGIN-TASK.md
  accepted_findings:
    - FINDING-001
```

`root_task_id` groups the correction chain; `origin_task` remains the immediate
predecessor. The number of cycles can be derived by counting these entries for
the root task. Do not use prose, keywords, or a manually maintained numeric
counter for this purpose.

## Record explicit operator bypasses

A bypass is a deliberate operator decision to skip a named validation,
reviewer, gate, or handoff. Record it as a separate event; omission of evidence
is not evidence that a check passed. Include the authorization date, scope,
skipped stages/checks, and reason:

```yaml
- type: operator-bypass
  authorized_at: "YYYY-MM-DD"
  authorized_by: operator
  scope: "The specific stage or files covered"
  skipped_stages:
    - reviewer
    - context-reviewer
  reason: "Short reference to the explicit operator decision"
```

Record one event per distinct bypass decision. If one decision skips several
stages, list them in `skipped_stages`; do not inflate the bypass count by
counting each stage as a separate authorization. Keep the event in the task
body's `Lifecycle events` block, outside the signed header.

These lifecycle entries are a canonical authoring convention for future
history search. The `sign_task` MCP tool writes only the signed header and
does not validate or index lifecycle events; they remain task-body records
appended without editing the header.

## Further reading

- [Harpia architect procedure](../../agents/architect.md)
- [Harpia task template](../../../.harpia/tasks/current.template.md)


## Optional gate selection

The architect uses Harpia MCP `select_gates` before launching a canonical cycle,
passing only currently available optional gate IDs and the repository directory.
The use case reads the current task's version-2 metadata header locally. A pending
result requires manual handling and must not be converted into an all-gates or
no-gates selection. When all answers are definite, launch with only the `yes`
gates and do not ask for another gate-selection confirmation. Include `unclear`
answers as `yes` and ask the operator “May I launch the cycle with these gates?”
before launching. Record the answers and selected set in the task. The independent
reviewer pair and final context review remain outside optional gate selection.

## Finding analysis evidence

After consolidating review findings, the architect calls
`harpia_review_findings` and records its status, per-finding results, alerts,
diagnostics, and any `pending`, `human_review_required`, unavailable, or
uncertain outcome. The operation is advisory and never authorizes correction,
severity changes, or promotion.
