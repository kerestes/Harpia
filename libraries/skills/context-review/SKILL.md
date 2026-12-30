---
name: context-review
description: Audits maintained project context against verified repository state and proposes precise updates before maintenance.
---

# Context review

Context review is the analysis stage before context maintenance. It determines
what the current context says, what the verified repository supports, and which
facts should be updated, removed, moved, split, retired, or documented
separately. It does not edit context files.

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
from the confirmed brief/decisions). A decision belongs in `decisions.md` only
when it was explicitly made and has forward impact; unresolved stack, design,
or compatibility questions remain open.

## Review the evidence

- Read the context index first, then only the documents relevant to the change.
- Inspect the implementation, focused tests, approved decisions, and fresh
  verification evidence. Do not treat another agent's summary as proof.
- Keep implementation facts, approved decisions, unresolved questions, and task
  history distinct.
- Identify stale, duplicated, unsupported, or misplaced context. Preserve
  accepted limitations and unresolved decisions as such.

## Audit context health

Run this audit on every refresh, in addition to the change-specific review.
It produces alerts and documented verdicts; it never produces automatic
rewrites.

- **Size alerts.** Measure each context document against the alert-policy
  lines recorded in the project index (index, core, domain, and trail
  documents). When the index records no alert policy, use fallback defaults of
  roughly 100 lines for the index, 500 for core documents, 300 for domain
  documents, and 300 for trail documents. Crossing a line is an advisory
  alert, not a violation: it triggers a semantic review of that document with
  one of two verdicts recorded in the handoff:
  - the size reflects a coherent single domain — retain, with the justification
    recorded;
  - the size reflects mixed or accumulated content — propose reorganization by
    domain seam under the split rules below.
- **Decision lifecycle.** Classify every entry in `decisions.md` as active,
  superseded, or retirement candidate using the forward-impact test: could a
  future contributor violate this decision by following the obvious path, or
  re-litigate the trade-off without the record? Task-scoped promotion records,
  dispositions, and verification histories are task history, not decisions:
  they are retirement candidates whose live constraints must migrate to the
  residual-risk or open-question sections rather than disappear. A decision
  whose recorded validity has ended is superseded and a retirement candidate.
- **Creation conditions.** Check every catalogued document against its recorded
  creation/expiry condition. A trail document whose trail has closed, or any
  document whose condition no longer holds, is a retirement candidate; before
  retiring it, verify its durable facts already have a home in the core or
  domain documents, and transfer them first if not.
- **Growth drift.** Additions must replace stale text or record a genuinely new
  capability, risk, or decision. Chronological narration ("the working tree
  registers..."), per-task bullet accumulation in current-state documents, and
  growth without a stated replacement or new fact are drift signals to flag
  with the offending sections named.

## Decide how information should be routed

For each verified fact, identify its current owner and recommend one action:
retain, update, remove, move to an existing owner, split into a focused
document, consolidate, or retire. Consolidation collapses duplicated facts
into the owning document; other locations keep pointers to that owner.
Prefer the existing context taxonomy and candidate catalog where they fit.

Recommend a new document only when the facts are verified, stable, substantial,
and form a distinct domain, and record a three-element justification for every
proposed split:

1. **Domain seam** — which domain question the new document answers and who
   reads it;
2. **Access pattern** — why a session working one domain does not need the
   other domain's document in the same turn;
3. **Absorption check** — why the existing core or domain document cannot keep
   the facts clear without the split.

Size alone never justifies a split, and a document that crossed an alert line
may be retained with its coherence justification instead. Do not split merely
because a technology name is new, and do not propose files for speculative work
or task history.

## Review handoff

Return an evidence-backed maintenance plan with:

- affected facts and their source paths;
- the current and proposed document owner;
- updates, removals, moves, splits, consolidations, or retirements needed;
  for a consolidation, name the owning document that absorbs the duplicated
  facts and the locations that keep only pointers to it;
- for a new document, its proposed path, purpose, owner, stable facts, and the
  three-element split justification;
- for every removal or retirement, its disposition (task-history pointer,
  migrated live constraint, superseded-by reference, or transferred durable
  facts) so maintenance can apply verify-no-loss;
- the health audit result: measured sizes against alert lines, per-document
  verdicts, superseded/retirement candidates, creation-condition failures, and
  named growth-drift sections;
- conflicts, missing evidence, and unresolved decisions.

Do not write files, create tasks, or authorize implementation. The
`context-maintenance` skill applies an accepted, evidence-supported plan within
the context reviewer's permission boundary.