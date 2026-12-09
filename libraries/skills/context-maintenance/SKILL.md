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
   evidence-backed maintenance plan. If this is bootstrap and the index is
   absent, use the bootstrap plan as the initial document map. Recheck relevant
   repository evidence before applying each change.
2. Update the existing document that owns each verified fact. Replace stale
   statements instead of adding a chronology.
3. Move facts when another document is the clear owner. Keep a concise summary
   and a pointer in a core document when that helps readers find focused detail;
   do not duplicate the full explanation.
4. Remove obsolete claims. If a domain document no longer contains useful
   current facts, remove the document and update its catalog entry after
   preserving any still-valid facts in their proper owner.
5. Report the changed paths, sources, unresolved questions, and final diff.
   Report explicitly when no context update is warranted.

For bootstrap, create the initial core documents and index from verified
evidence-backed content. Do not copy generic starter claims forward as if they
were facts. Include `objectives.md` as a core document filled from the
confirmed brief and decisions plus repository evidence, with unknown
objectives and risk areas left explicit and never invented.
Preserve `objectives.md` as operator intent in refresh unless confirmed
decisions supersede it. The index must describe only documents that exist after the
maintenance pass and must remove the bootstrap marker when the initial context
is complete.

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
