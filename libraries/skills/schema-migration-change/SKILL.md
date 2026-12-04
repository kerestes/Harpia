---
name: schema-migration-change
description: Teaches how to evolve application mappings and persisted data together without breaking readers, writers, or domain meaning.
---

# Schema migration change

Schema evolution is a cross-layer change: database representation, application
mapping, business meaning, and consumers must agree. Thinking only about the
final DDL misses bugs caused by deployment order, old records, or application
code that interprets the same stored value differently.

## Trace a value through the system

For each changed field or record, trace its lifecycle:

1. What domain fact does it represent, and who owns that fact?
2. Which application operations create or update it?
3. How does the persistence adapter encode and decode it?
4. Which readers consume it: API use cases, jobs, reports, exports, or other
   services?
5. What makes the value valid, and which constraints enforce that validity?
6. How will records written under the old representation acquire the new
   meaning?

This exposes mismatches such as a Java enum accepting a new state that an old
worker rejects, a new non-null database field with no valid value for legacy
rows, or an adapter that writes a new column while a report still reads the
old one.

## Check the application/schema compatibility matrix

For deployments where versions overlap, reason explicitly about:

| Application | Old schema | Expanded schema | Mixed old/new data | Final schema |
|---|---:|---:|---:|---:|
| Old code | existing behavior | Does it tolerate added/changed objects? | Can it parse every value it may read? | Can it still query/write? |
| Bridge code | Is it deployable before DDL? | Can it read/write both forms? | Does it reconcile concurrent changes? | Does it use the new source correctly? |
| New code | Can it wait for DDL? | Does it tolerate pre-backfill values? | Does it interpret both forms? | Is the old form truly unnecessary? |

The matrix is not a mandate to support every cell; remove cells that cannot
occur in the real deployment. It is a way to make deploy ordering and
compatibility assumptions visible. An “additive” migration is not compatible
if old inserts omit required fields, old readers fail on new status values,
or a changed view/query result violates an old mapper's expectations.

## Preserve meaning through transformations

Data conversion must preserve domain semantics, not just SQL types. Resolve
questions such as:

- whether `NULL`, empty text, zero, and “unknown” have different meanings;
- whether decimal conversion rounds, truncates, or rejects excess precision;
- how timestamps, timezone offsets, and date-only values map;
- whether case, collation, normalization, or locale changes identity;
- how duplicate or conflicting old records are resolved;
- whether a default is a real domain value or only a schema convenience.

Do not silently manufacture a plausible replacement for ambiguous legacy
data. The transformation must preserve an authoritative source or make the
loss explicit.

## Coordinate readers, writers, and backfill

If a new representation is introduced alongside an old one, decide which is
authoritative at each rollout stage. Dual-write can bridge versions, but
creates a consistency invariant: a failure between writes may leave the forms
divergent. A single atomic statement, trigger, or outbox-like reconciliation
may address a specific gap, but each adds its own ordering, ownership, and
recovery semantics.

A backfill can race live writes. A cursor that visits each primary key once
does not protect a row updated after the cursor has passed it. A repeated
“needs conversion” scan can overwrite a newer value unless it distinguishes
legacy from already-updated records. Use a compare-and-set condition, stable
version, or another mechanism that preserves concurrent application writes;
verify the full completion condition after the backfill.

## Keep rule ownership explicit

Database constraints are suitable for durable invariants that all writers must
obey. Multi-step business workflow, authorization decisions using request
context, and external effects usually require an application-level owner.
Triggers or procedures may be justified for atomic cross-writer integrity,
security policy, or necessary set-based work, but can hide duplicated business
rules if application and database both decide the outcome.

For database-side logic, account for which statements invoke it, transaction
scope, execution order, permissions, error mapping, observability, and version
compatibility. A migration should not smuggle in a second rule owner merely
because procedural SQL makes the data conversion convenient.

## Reason about partial failure and recovery

The system can stop after schema expansion, halfway through conversion, or
after new code writes values old code cannot understand. Recovery must restore
a valid pairing of application version, schema, and data. Re-adding a dropped
column does not reconstruct its old contents; a `down` migration is not
automatically a recovery strategy.

Validate old and new mappings against representative stored shapes, verify
that concurrent writes survive conversion, and exercise engine-specific DDL
and failure behavior on the target database. A fake mapper proves neither
database constraints nor the production migration's transaction and lock
semantics.
