# Future tasks

Local, optional planning only. These files do not authorize implementation and
are not loaded as active context.

## Governance-only reorganization

On 2026-11-30, the operator requested a governance-only reorganization of the
future-task cards. The 2026-11-28 operator override authorizes only future-task
planning artifacts; it does not authorize application changes, delegation,
implementation, review, promotion, or creation or modification of
`.harpia/tasks/current.md`.

Completed or superseded cards were removed from this directory. Their
implementation and review evidence remains in `.harpia/tasks/past/`.

## Current planned sequence

| Order | Task | Status |
|---|---|---|
| 1 | `005-check-stack-compatibility.md` | Promoted; compositional support lookup |
| 2 | `011-agent-role-permission-and-skill-library.md` | Planned; general agent foundation |
| 3 | `006-stack-agent-and-skill-libraries.md` | Planned; stack-selected resources |
| 4 | `007-mcp-implement-stack.md` | Planned; depends on resource resolution |
| 5 | `010-end-to-end-planner-workflow.md` | Planned verification after the implementation workflow |

The canonical planner and the selected-harness planner/discovery materialization
are already implemented. Stack-selected agents and skills are a separate future
scope and must not be confused with the canonical planner resources.

## Removed completed or superseded planning cards

The following cards are represented by promoted or completed records in
`.harpia/tasks/past/` and are no longer active future planning:

- `001-mcp-runtime-and-harness-registration.md`
- `002-A-initial-project-bootstrap-and-project-policy.md`
- `002-B-dynamic-agent-materialization.md`
- `002-canonical-planner-agent.md`
- `002-C-canonical-planner-and-init-integration.md`
- `003-project-registry-and-init.md`
- `005-mcp-decide-stack.md`
- `006-mcp-implement-stack.md`
- `007-opencode-project-integration.md`
- `008-codex-project-integration.md`
- `009-claude-code-project-integration.md`

The old `006-mcp-implement-stack.md` card was replaced by the narrower
`007-mcp-implement-stack.md` card after separating compatibility checking and
stack-selected resource preparation.

The `004-stack-catalog-and-frameworks.md` card was cancelled by the operator on
2026-11-30. Harpia will not pin complete technology combinations. The existing
technology catalog remains the compositional authority for individual
technology relationships; version support is deferred because it would add
unapproved complexity.

The general agent foundation in
`011-agent-role-permission-and-skill-library.md` precedes stack-selected agent
and skill resources. It defines role boundaries and loading; it does not
implement `implement_stack`.

## Direct architect-agent adjustment

On 2026-11-30, the operator explicitly authorized a governance-only adjustment
to `.opencode/agents/architect.md`. The scope includes semantic recognition of
the final open-question command, including minor grammar and typographical
variation, and its English response template for identifying unresolved
decisions before a development cycle. The same adjustment allows clear,
unambiguous semantic equivalents of the canonical-cycle authorization while
retaining the prohibition on ambiguous or generic approval. No application
implementation, task creation, delegation, review, gate, promotion, or context
handoff was performed for this adjustment.

## Skipped stages

No task-authoring skill, implementation agent, independent reviewer, optional
gate, application verification, or context-reviewer handoff was used for this
reorganization. Structural verification of the future planning files is the
only validation performed under the operator override.
