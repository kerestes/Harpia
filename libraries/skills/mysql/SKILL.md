---
name: mysql
description: MySQL guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# MySQL

“MySQL” alone is not a complete database contract. Confirm server vendor,
release series, storage engine, SQL mode, character set/collation, isolation,
replication topology, and connector versions. MySQL and MariaDB are not
interchangeable, and a local CLI version does not prove the server version.
InnoDB is normally required for transactions and foreign keys; verify actual
table engines.

## Schema and query behavior

- Use explicit primary/foreign/unique/check constraints and understand NULL,
  collation, and comparison semantics. Case and accent sensitivity depend on
  collation; never assume the application's string equality matches SQL.
- InnoDB indexes are B-trees with leftmost-prefix behavior for composite
  indexes. Derive index order from filters, joins, and sort patterns; each
  index consumes storage and adds write cost.
- Use `EXPLAIN`/`EXPLAIN ANALYZE` where available and safe. Check actual row
  estimates and plan shape with representative data; an index existing does
  not mean the optimizer can or should use it.
- DDL can acquire metadata/table locks or implicitly commit. Do not assume a
  schema migration can be rolled back transactionally; plan compatibility
  across mixed app versions.
- Specify engine, charset/collation, and SQL mode rather than relying on
  permissive defaults. Test with production-compatible settings to catch
  coercions and truncations.

## Transactions, locking, and replication

Define isolation, lock ordering, and expected deadlock behavior for concurrent
updates. Deadlocks are normal under contention; retry only recognized
deadlocks/lock timeouts with a bounded policy and a full idempotent
transaction. Do not retry validation or permission errors.

Read replicas introduce lag and read-after-write differences. Route a read to
the primary or wait for replication only when the consistency contract
requires it; do not assume all reads after a write see that write.

## Recent MySQL release lines

The MySQL release notes inspected on 2026-12-02 listed the innovation 9.7
line (9.7.4) and the separate 8.4 line. MySQL 9.7 notes include PBKDF2
storage support with `caching_sha2_password`, a hypergraph optimizer available
in Community Edition, and changes to JSON Duality View DML. These features
are specific to that line and may need a compatible client, configuration, or
edition. MySQL 9.7.4 also changed version identity reporting and fixed issues
where optimizer settings could yield incomplete results; test driver/version
parsing and critical query behavior when upgrading.

Do not treat an innovation-release feature as a support promise or as a
replacement for an existing LTS deployment. Check the vendor's exact version,
support policy, release notes, and upgrade guide; evaluate MariaDB separately.

## Verification

Test migrations and data conversion on an isolated copy using the actual
engine/version. Exercise constraints, SQL mode, collation, lock/deadlock,
replica routing, and explain plans where relevant. Check rollback and
recovery; transaction tests against SQLite or mocks do not prove InnoDB
semantics.

Version-matched reference starting points:

- [MySQL 9.7 release notes](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/)
- [MySQL 8.4 reference manual](https://dev.mysql.com/doc/refman/8.4/en/)
- [InnoDB transaction model](https://dev.mysql.com/doc/refman/9.7/en/innodb-transaction-model.html)
- [MySQL upgrade guidance](https://dev.mysql.com/doc/refman/9.7/en/upgrade-paths.html)
