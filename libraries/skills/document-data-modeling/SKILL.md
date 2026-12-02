---
name: document-data-modeling
description: Document data modeling guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Document data modeling

Document modeling chooses aggregates and document boundaries around ownership,
access patterns, and consistency—not by translating each relational table into
a document. Keep data that is owned and commonly read/changed together in one
aggregate when the selected store's atomicity model supports it. Do not select
MongoDB or assume its limits from this family skill.

## Embed or reference

- Embed small, bounded data that is owned by the aggregate, read with it, and
  updated under the same consistency rule. Embedding can reduce round trips
  and make one-document updates atomic.
- Reference independently owned, high-cardinality, or frequently changing
  data when embedding would create unbounded growth, duplicate updates, or
  unclear ownership. References trade storage duplication for extra reads,
  partial-failure paths, and consistency coordination.
- Avoid unbounded arrays and append-only histories in a single document.
  Consider document growth, hot aggregate contention, and maximum document
  size before choosing the shape.
- Define whether a copied field is a snapshot, cached projection, or
  authoritative fact. Assign an update owner and reconcile stale copies
  explicitly.
- Model optional fields and schema evolution. Old/new readers may coexist
  during deployment; use tolerant reads and staged backfills when the
  compatibility contract requires it.

## Indexes and atomicity

Design indexes from concrete filter, sort, and cardinality patterns. Compound
field order matters; each index increases storage and write cost. Include
tenant/partition keys and uniqueness requirements where the store supports
them, and inspect explain output with representative data.

Atomicity is often per document but can differ by product and deployment.
Multi-document transactions have coordination and throughput costs; they do
not replace choosing a coherent aggregate boundary. If a business operation
crosses documents, define consistency, idempotency, and recovery behavior.

Validation rules can protect stored shape, but enforcement modes and bypass
paths vary. Treat application validation as useful feedback and database
validation as a durable guardrail where configured. Do not assume schema
validation handles authorization or multi-document invariants.

## Product and version boundary

Document-size limits, schema validation levels, transaction guarantees,
index types, encryption, and query operators vary by product and release.
Consult the selected database skill and matching server/driver documentation
for those details. A feature in one document database must not be assumed to
exist in another; preserve a portable model unless the approved stack permits
product-specific design.

## Verification

Test representative access patterns, atomic updates, validation, uniqueness,
document growth bounds, and migration/backfill behavior against the selected
store. Test duplicate/retried operations for idempotency. A relational fake
or in-memory map cannot prove document atomicity, index plans, transaction
limits, or feature compatibility.

Version-matched reference starting points:

- [MongoDB data modeling](https://www.mongodb.com/docs/manual/data-modeling/)
- [MongoDB indexes](https://www.mongodb.com/docs/manual/indexes/)
- [MongoDB transactions](https://www.mongodb.com/docs/manual/core/transactions/)
- [MongoDB 9.0 release notes](https://www.mongodb.com/docs/manual/release-notes/9.0/)
