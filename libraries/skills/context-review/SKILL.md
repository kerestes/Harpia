---
name: context-review
description: Audits maintained project context against verified repository state and proposes precise updates before maintenance.
---

# Context review

Context review is the analysis stage before context maintenance. It determines
what the current context says, what the verified repository supports, and which
facts should be updated, removed, moved, or documented separately. It does not
edit context files.

## Bootstrap when maintained context is absent

Bootstrap applies when `.harpia/context/` or its index is absent, or when the
index contains the exact marker `<!-- harpia-context-bootstrap: pending -->`.
In this mode there is no trustworthy maintained context baseline to review:

- Do not require an index before starting repository inspection.
- Inspect the available source tree, manifests/lockfiles, entrypoints,
  configuration, tests, CI/deployment definitions, and documentation that
  provide evidence about the project.
- Exclude generated, vendored, cached, and dependency directories from broad
  scans. Never expose secret values; record only safe facts about relevant
  configuration.
- Build an initial maintenance plan for the core context documents and index.
- Separate observed implementation, user-provided claims, explicit decisions,
  assumptions, and unknowns. A file declaration is evidence of configuration,
  not necessarily evidence of runtime use.
- Do not execute project code, install dependencies, or modify files during
  this analysis stage.

The initial plan should identify evidence paths for current state, architecture,
module ownership, decisions, and `objectives.md` (objectives and risk areas
from the confirmed brief/decisions). A decision belongs in `decisions.md` only when
it was explicitly made; unresolved stack, design, or compatibility questions
remain open.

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
