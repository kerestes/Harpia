---
name: mongodb
description: MongoDB guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# MongoDB

MongoDB stores BSON documents and provides atomicity at the single-document
write boundary. Model collections around aggregate ownership and observed
access patterns; a multi-document transaction is not a substitute for a
coherent document boundary. Confirm server version, Feature Compatibility
Version (FCV), topology, edition/deployment, driver version, and enabled
features; server and driver support matrices are distinct.

## Document operations and schema

- Embed data that is read/changed atomically with its owner and has bounded
  growth. Reference independently owned or high-cardinality data where
  duplication/update fan-out would dominate.
- Define schema validation for durable shape where approved. Validation level
  and action affect whether existing documents are checked and whether
  violations warn or reject; test migration of existing data before enforcing
  a stricter policy.
- Avoid unbounded arrays and large hot documents. Document growth can cause
  relocation, contention, and operational limits; use an explicit history or
  child collection when the ownership/access model calls for it.
- Design compound indexes from filter/sort order and selectivity. Indexes add
  write/storage costs and have collation/partial/unique semantics. Use
  `explain()` with representative values and confirm which plan stage is used.
- Use projections to limit retrieved fields and pass cancellation/timeouts to
  the driver where supported. Do not expose internal documents wholesale as
  an API response.

## Transactions, retries, and topology

Multi-document transactions require replica-set/sharded deployment support and
have higher coordination cost than single-document operations. Define read and
write concern for the consistency contract; default concerns are not a promise
of every durability/visibility property.

Retryable writes and transaction retry helpers have specific driver/server
requirements. An application retry can still duplicate an external side
effect. Use idempotency keys or an outbox and understand commit ambiguity,
write conflicts, and retry labels before claiming exactly-once behavior.

Shard-key selection affects routing, uniqueness constraints, hot spots, and
future resharding. Choose it from tenant/access distribution and expected
growth, not solely from a convenient lookup field. Change streams and
pre/post-images have retention and resource costs that must be configured.

## MongoDB 9.0 developments (checked 2026-12-02)

MongoDB 9.0 release notes identify a per-operation memory limit, new
schema-validation `constraint` level, and general availability for prefix,
suffix, and substring queries in Queryable Encryption. These are subject to
server/FCV and driver compatibility. The memory limit can now fail a workload
that previously consumed unbounded memory; inspect aggregation plans, disk
spill, and explicit error handling. Queryable Encryption requires supported
drivers/libraries and encrypted-schema design; do not treat it as a drop-in
replacement for ordinary indexes or as available in public-preview format.

Before upgrading, read the matching compatibility changes and FCV procedures.
The MongoDB 9.0 docs also describe changes to server-side JavaScript and
Queryable Encryption compatibility; never carry preview data formats into a
new major without the documented migration path.

## Verification

Test atomicity, validation, query/index plans, idempotent retries, concerns,
and sharding assumptions against the deployed topology or a representative
test deployment. A standalone local server cannot prove replica-set,
transaction, change-stream, or sharding behavior. Keep integration data
isolated and disposable.

Version-matched reference starting points:

- [MongoDB 9.0 release notes](https://www.mongodb.com/docs/manual/release-notes/9.0/)
- [Data modeling](https://www.mongodb.com/docs/manual/data-modeling/)
- [Indexing](https://www.mongodb.com/docs/manual/indexes/)
- [Transactions](https://www.mongodb.com/docs/manual/core/transactions/)
- [Driver compatibility](https://www.mongodb.com/docs/drivers/)
