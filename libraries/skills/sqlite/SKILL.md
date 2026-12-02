---
name: sqlite
description: SQLite guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# SQLite

SQLite is an embedded database library operating on a database file, not a
network server. Deployment topology, filesystem permissions, linked library
build, and process ownership determine concurrency, backup, and recovery
behavior. Inspect the runtime's actual `sqlite_version()`, compile options,
journal mode, connection lifecycle, and filesystem before assuming a feature.

## Transactions, locking, and connection setup

- SQLite serializes writers. WAL mode allows readers to coexist more effectively
  with a writer but still permits one writer at a time and creates `-wal` and
  `-shm` sidecar files. Checkpointing, backup, and process shutdown must account
  for those files.
- Keep write transactions short. A transaction that starts as a reader may
  fail when upgraded to a writer if another connection has modified the
  database. Handle `SQLITE_BUSY`/`SQLITE_LOCKED` with a bounded, observable
  retry policy and retry the full idempotent operation when necessary.
- Enable and verify `PRAGMA foreign_keys = ON` on every connection unless the
  application has an explicitly different contract. The setting is per
  connection and changing it inside a transaction has no effect.
- Do not share a connection concurrently unless the binding and configured
  threading mode explicitly support it. Set transaction boundaries and
  connection ownership in the adapter that opens the database.
- Parameterize values. Validate table/column identifiers before composing
  dynamic SQL; bind parameters generally cannot substitute for identifiers.

## Files, migrations, and testing

Database paths are security and durability boundaries. Resolve them from an
approved root, avoid unexpected symlink/path substitution, and define file
permissions, backup, and restore. A successful `COMMIT` should be understood
against the configured `synchronous` and journal settings; “SQLite is durable”
is not a universal deployment guarantee.

Test process restart, file-backed locking, migration failure, and backup/
restore with disposable files. In-memory databases can differ by connection
and do not reproduce disk locking, WAL sidecars, filesystem permissions, or
crash recovery.

## Recent SQLite releases

SQLite 3.53.0 (April 2026) added constraint changes through `ALTER TABLE`,
`REINDEX EXPRESSIONS`, JSON array insertion functions, and query-planner
improvements. SQLite 3.54.0 followed in October 2026 with further CLI and
planner changes; 3.54.1 included a heap-buffer-overflow fix affecting 32-bit
builds. Check the linked library release and compile options before using newer
syntax or functions; language bindings may ship a different SQLite version
from the system CLI. Do not assume a binding exposes optional extensions such
as percentile or carray unless its build enables them.

## Verification

Use the actual linked SQLite library and file-backed integration tests for
foreign-key enforcement, transactions, lock contention, migrations, restart,
and connection behavior. Test `PRAGMA` values on connections created through
the production path. Avoid using `:memory:` as the only evidence for persistent
database guarantees.

Version-matched reference starting points:

- [SQLite release history](https://www.sqlite.org/changes.html)
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html)
- [Write-ahead logging](https://www.sqlite.org/wal.html)
- [Foreign key support](https://www.sqlite.org/foreignkeys.html)
