---
name: postgresql
description: PostgreSQL guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# PostgreSQL

PostgreSQL provides MVCC transactions, declarative constraints, extensible
types, and a cost-based planner. Confirm the server major/patch, extensions,
client/driver, collation/locale, replication topology, and managed-service
restrictions. “PostgreSQL-compatible” does not guarantee the same extensions,
settings, upgrade window, or superuser capabilities.

## Constraints, transactions, and concurrency

- Use `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK`, and `NOT NULL` to
  enforce durable invariants. Understand three-valued NULL behavior:
  `CHECK` passes when its expression is true or NULL, and ordinary unique
  constraints generally permit multiple NULLs unless a relevant option/version
  changes that behavior.
- MVCC readers use snapshots; writers can wait, deadlock, or fail serialization
  depending on isolation and conflicts. Choose isolation from the invariant,
  not from a blanket “stronger is safer” rule.
- Under `SERIALIZABLE`, retry the entire transaction for a recognized
  serialization failure, with a bounded policy and idempotent external
  effects. Retrying only the last statement can preserve a stale decision.
- Keep transactions short. Never assume a network call is rolled back with SQL.
  Define lock ordering, retry scope, and how the client observes ambiguous
  commit outcomes.
- Row level security (RLS) requires enabled policies, correct role/session identity,
  and safe connection-pool reset behavior. It is not automatically equivalent
  to application authorization; test using the real non-owner roles because
  owners and privileged roles may bypass policies.

## Query and operational design

Create indexes from measured predicates, join/order patterns, and cardinality.
Use `EXPLAIN` for plans; run `EXPLAIN ANALYZE` only where executing the query is
safe, since it actually performs the work. Consider index write amplification,
vacuum/bloat, statistics, and plan stability.

Use `jsonb` when document-like operations are justified, not as a substitute
for relational constraints or modeling. Use `timestamptz` for instants and
keep named business time zones at the application boundary. Understand sequence
gaps and identity allocation; sequence values are not transactional business
numbers.

DDL may acquire strong locks. Plan index creation, constraint validation,
backfills, and expand/contract deployments for mixed application versions.
Monitor autovacuum, replication lag, connection pool behavior, and WAL growth
for operationally significant changes.

## PostgreSQL 19 (released 2026-11-19)

The official 19 release notes inspected on 2026-12-02 describe
`REPACK (CONCURRENTLY)`, standby `WAIT` for an LSN (read-your-writes),
logical replication of sequence values, `INSERT ... ON CONFLICT DO SELECT`,
parallel autovacuum indexes, and new asynchronous-I/O diagnostics.

Important upgrade cautions include: server `standard_conforming_strings` is
forced on; MD5 authentication emits a warning and is deprecated; the
`btree_gist` `inet`/`cidr` opclasses have an upgrade incompatibility; JIT is
disabled by default; and some locale-dependent text-search/trigram indexes
may need reindexing after upgrade. PostgreSQL 19 also changes the default TOAST
compression to LZ4. Check the matching release notes and extension/service
support before using a new feature or planning an upgrade; never assume a
catalog entry's database name implies a major version.

## Verification

Test constraints and concurrent invariants on PostgreSQL, not only SQLite or
mocks. Check query plans with representative statistics and verify migration
locks/data correctness on a disposable environment. Include role/RLS tests,
retry and cancellation paths, and upgrade checks where the task touches those
boundaries.

Version-matched reference starting points:

- [PostgreSQL 19 release notes](https://www.postgresql.org/docs/19/release-19.html)
- [PostgreSQL versioning policy](https://www.postgresql.org/support/versioning/)
- [Constraints](https://www.postgresql.org/docs/19/ddl-constraints.html)
- [MVCC and concurrency](https://www.postgresql.org/docs/19/mvcc.html)
