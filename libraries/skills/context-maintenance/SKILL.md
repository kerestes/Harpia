---
name: context-maintenance
description: Maintains verified project context by updating facts, removing stale content, and organizing focused domain documents.
---

# Context maintenance

Context maintenance is the application stage after context review. The
`context-reviewer` uses this capability to keep project context accurate,
concise, and selectively readable. It may edit only paths allowed by its
effective permission plan, currently within `.harpia/context/**`.

## Apply the review plan

1. Read the context index when one exists, then read the reviewer's
   evidence-backed maintenance plan, including its health-audit verdicts. If
   this is bootstrap and the index is absent, use the bootstrap plan as the
   initial document map. Recheck relevant repository evidence before applying
   each change.
2. Update the existing document that owns each verified fact. Replace stale
   statements instead of adding a chronology. Every addition must state what
   stale text it replaces or why it records a genuinely new capability, risk,
   or decision; growth by necessity, not by accumulation.
3. Move facts when another document is the clear owner. Keep a concise summary
   and a pointer in a core document when that helps readers find focused detail;
   do not duplicate the full explanation.
4. Remove obsolete claims. If a domain document no longer contains useful
   current facts, remove the document and update its catalog entry after
   preserving any still-valid facts in their proper owner.
5. Report the changed paths, sources, before/after sizes, unresolved questions,
   and final diff. Report explicitly when no context update is warranted.

For bootstrap, create the initial core documents and index from verified
evidence-backed content. Do not copy generic starter claims forward as if they
were facts. Include `objectives.md` as a core document filled from the
confirmed brief and decisions plus repository evidence, with unknown objectives
and risk areas left explicit and never invented.
Preserve `objectives.md` as operator intent in refresh unless confirmed
decisions supersede it. The index must describe only documents that exist after
the maintenance pass and must remove the bootstrap marker when the initial
context is complete.

## Organize focused context

The context reviewer owns the logical decision to create a focused document
when verified facts are stable, substantial, and distinct, and isolating them
will make unrelated context reads more concise. No separate per-document
operator confirmation is required for this delegated maintenance decision.

When creating a document:

- Prefer an existing catalog candidate when it accurately describes the domain.
- If no candidate fits, choose a clear path, add a catalog entry with its
  purpose, owner, and creation condition, and create the document in the same
  maintenance pass.
- Put only verified facts for that domain in the new document. Update relevant
  core documents with a concise pointer instead of duplicating its details.
- Update the index so agents can decide when to load the document. Do not make
  every agent read every domain document by default.

Do not create a document for speculative features, task history, a short detail
that fits clearly in an existing owner, or a duplicate of another context file.
Choose boundaries from the actual facts: for example, queue processing and
caching may deserve separate documents, a combined document, or no new document
depending on their scope and ownership in that project.

## Split, retire, and consolidate

Apply these procedures only from an accepted review plan; size alerts trigger
the semantic review that produces the plan, never an automatic rewrite.

### Split

Split a document only along a domain seam with the review plan's recorded
three-element justification (domain seam, access pattern, absorption check).

1. Create the new document with only that domain's verified facts.
2. Leave a concise pointer in the original document to the new owner.
3. Add or update the index catalog entry for the new document in the same pass.
4. Repoint cross-references that named the moved sections.
5. Apply verify-no-loss: every removed block ends in one documented disposition
   — retained, moved (with pointer), or retired (with reason).

### Retire

Retire content whose recorded validity has ended. Before retiring a
decision, apply the forward-impact test: could a future contributor violate
this decision by following the obvious path, or re-litigate the trade-off
without the record? If either is possible, the decision still has forward
impact; do not retire it without preserving its live constraint.

- **Task-scoped decision records.** Promotion records, dispositions, and
  verification histories belong to `.harpia/tasks/`. Remove them from
  `decisions.md`; migrate any live constraint they carry into the accepted
  residual-risk or open-question sections, or into the owning state document.
- **Superseded decisions.** A decision replaced by a later approved decision is
  removed; record the superseding decision as its replacement in the remaining
  text when readers would otherwise re-litigate the trade-off.
- **Expired trail documents.** A temporary document whose creation/expiry
  condition no longer holds (for example, a closed trail) is deleted together
  with its catalog entry, only after verifying its durable facts were
  transferred to the core or domain documents.
- **Resolved residuals.** An accepted risk that the current implementation has
  corrected or that a later decision closed is removed from the residual list;
  do not mark it fixed without repository evidence.

### Consolidate

Collapse duplicated facts into their owning document; the other locations keep
a pointer. Consolidation reduces the number of places a reader must check
without reducing the number of documented facts.

## Alert policy

Document sizes are governed by the alert-policy lines recorded in the project
index (index, core, domain, and trail documents), or by the fallback defaults
when the index records none. Crossing a line obligates the reviewer to record a
semantic verdict — retain-because-coherent or reorganize-by-domain-seam — in
the handoff. It never obligates an automatic split, and a coherent document
larger than its alert line is legitimate. The purpose of the policy is to
optimize reading and guide development, not to enforce byte counts.

## Evidence and boundaries

- Prefer explicit operator decisions and active task criteria, then current
  implementation and focused tests, fresh verification, existing context, and
  historical task records. Report conflicts instead of guessing.
- Keep current-state documents factual and non-chronological. Do not mark an
  accepted risk or unresolved decision as fixed.
- Update the context index whenever documents are added, removed, or rerouted.
- Do not edit application code, tests, agents, skills, technology catalogs, tasks,
  project configuration, or harness files.
- This skill does not grant filesystem permission. The effective typed
  permission plan and active task scope remain authoritative.