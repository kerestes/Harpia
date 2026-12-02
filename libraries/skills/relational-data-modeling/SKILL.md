---
name: relational-data-modeling
description: Relational data modeling guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Relational data modeling

Relational modeling represents entities and relationships as tables with
explicit keys, constraints, and transaction semantics. Start from domain
identity, ownership, lifecycle, and invariants—not from a convenient ORM class
shape. This skill is storage-family guidance; choose no database product or
dialect unless the approved stack selects it.

Normalization reduces update anomalies by storing each independently owned
fact once; use denormalization only with an explicit read/consistency reason.

## Entities, keys, and normalization

- Identify stable entity identity. A natural key is appropriate when it is
  immutable, unique, and part of the domain contract; otherwise use a
  surrogate key and enforce the natural uniqueness rule separately.
- Normalize facts that change independently to avoid update anomalies and
  duplicate sources of truth. Denormalize only for a stated read/query reason,
  with an owner and consistency/update strategy.
- Model optionality precisely. `NULL` means unknown/not applicable/absent
  according to the domain; it is not an empty string or zero. Composite
  `UNIQUE` and `CHECK` semantics around NULL vary by engine.
- Represent many-to-many relations with a join table. Promote the join to an
  entity when it has its own attributes, permissions, status, timestamps, or
  lifecycle.
- Choose delete/update behavior explicitly: restrict, cascade, set null, or
  domain-managed deletion. Cascades can cross more rows than a caller expects;
  document which owner is responsible for dependent records.
- Store money with exact decimal semantics and explicit currency/scale rules.
  Store instants separately from calendar dates and define timezone conversion
  at system boundaries.

## Constraints and concurrent invariants

Use database constraints for durable invariants that must hold across every
writer: primary/foreign keys, unique constraints, checks, and not-null where
semantically valid. Application pre-checks alone race when two transactions
create the same value concurrently.

For multi-row invariants, identify the transaction boundary, isolation
requirements, lock order, and expected conflict behavior. A transaction that
reads a value and writes based on it may require a lock, a serializable retry,
or a unique constraint rather than an application-level “check then insert.”
Retries must handle only recognized transient conflicts and repeat the entire
idempotent transaction.

DDL and backfills may lock or rewrite large tables. Plan expand/contract
changes when old and new application versions coexist; do not assume every
engine can roll back DDL atomically.

## Query-driven indexes and physical design

Derive indexes from actual predicates, join keys, ordering, and pagination.
For a composite index, column order affects which prefixes can satisfy a
query; indexes add write amplification, storage, and maintenance work. Use
query plans and representative data before adding an index.

Consider cardinality, hot-key contention, table growth, and write rate. A
foreign key does not guarantee that the referencing side is indexed on every
engine. Indexing every column or copying an index from a different query
workload can make writes and migrations slower.

Keep the conceptual model portable, but mark dialect-specific decisions:
partial/filtered indexes, deferrable constraints, generated columns, identity
syntax, collations, and isolation behavior are not uniformly supported.
Maintain a deliberate boundary for native SQL and document the engine
assumption.

## Evolution and product-specific behavior

SQL engines add features and change compatibility independently. New DDL,
constraint options, generated columns, JSON operators, index types, and
transaction semantics must be checked against the exact engine/version selected
for the project. These product-specific capabilities do not change the
conceptual entity ownership or invariant model described here; use the
corresponding database skill for release-specific behavior and upgrade risks.

## Verification

Review schema constraints, representative queries/plans, migration order,
concurrent operations, and rollback/retry behavior. Use the actual target
engine for semantics that differ by dialect; in-memory or mocked repositories
cannot prove foreign-key, NULL, locking, or DDL behavior. Keep examples and
tests on disposable data.

Version-matched reference starting points:

- [PostgreSQL 19 release notes](https://www.postgresql.org/docs/19/release-19.html)
- [MySQL 9.7 constraints and release notes](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/)
- [SQLite foreign keys](https://www.sqlite.org/foreignkeys.html)
