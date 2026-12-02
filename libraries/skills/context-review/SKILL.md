---
name: context-review
description: Audits maintained project context against verified repository state and proposes precise updates before maintenance.
---

# Context review

Context review is the analysis stage before context maintenance. It determines
what the current context says, what the verified repository supports, and which
facts should be updated, removed, moved, or documented separately. It does not
edit context files.

## Review the evidence

- Read the context index first, then only the documents relevant to the change.
- Inspect the implementation, focused tests, approved decisions, and fresh
  verification evidence. Do not treat another agent's summary as proof.
- Keep implementation facts, approved decisions, unresolved questions, and task
  history distinct.
- Identify stale, duplicated, unsupported, or misplaced context. Preserve
  accepted limitations and unresolved decisions as such.

## Decide how information should be routed

For each verified fact, identify its current owner and recommend one action:
retain, update, remove, move to an existing owner, or create a focused document.
Prefer the existing context taxonomy and candidate catalog where they fit.

Recommend a new document only when the facts are verified, stable, substantial,
and form a distinct domain that would make selective context loading more useful.
Consider whether the facts can remain clear in an existing core or domain
document. Do not split context merely because a technology name is new, and do
not propose files for speculative work or task history.

## Review handoff

Return an evidence-backed maintenance plan with:

- affected facts and their source paths;
- the current and proposed document owner;
- updates, removals, or moves needed;
- for a new document, its proposed path, purpose, owner, stable facts, and why
  selective loading is preferable to expanding an existing document;
- conflicts, missing evidence, and unresolved decisions.

Do not write files, create tasks, or authorize implementation. The
`context-maintenance` skill applies an accepted, evidence-supported plan within
the context reviewer's permission boundary.
