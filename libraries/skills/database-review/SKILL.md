---
name: database-review
description: Reviews database proposals against existing schema invariants, business-rule ownership, concurrency guarantees, migration safety, and evidence.
---

# Database review

A database change is not correct merely because its new table or query is
internally consistent. It must preserve the data contract already relied on by
the application, existing records, concurrent writers, and other consumers.
The most useful review starts by comparing the proposal with the current
system, then follows the changed data through its writers, readers, and
failure states.

## Reconstruct the invariant before judging the change

For each affected table, collection, or key family, determine what the data
means and which facts are authoritative. Use the actual schema and migration
history, constraints, indexes, views, triggers/functions, application
read/write paths, and persistence tests. Separate:

- **Enforced invariants:** database constraints or another mechanism that
  rejects invalid state for every writer.
- **Application invariants:** decisions implemented in use cases or adapters.
- **Conventions and assumptions:** naming, comments, expected sequencing, or
  behavior that may not be enforced anywhere.

Compare the proposed state with established invariants, not only with the
proposal's own description. For example, a new nullable `account_id` column may
be syntactically valid but break an existing ownership rule; changing a
composite unique key to uniqueness on one column may reject valid records or
permit duplicates that were previously impossible.

For the affected data, trace:

- identity and uniqueness, including whether uniqueness is global, per owner,
  per tenant, or conditional on a state;
- nullability, defaults, valid states, and allowed transitions;
- foreign-key/reference ownership and delete/update behavior;
- precision, units, rounding, collation, case sensitivity, timezone, and
  serialization;
- lifecycle, retention, soft deletion, and historical records;
- all writers and readers, including jobs, reports, imports, and direct SQL.

Look specifically for an invariant silently weakened by a migration: a
constraint dropped without an equivalent replacement, a new state that old
code cannot parse, an ownership column that is no longer part of a key, or a
nullable field that consumers still treat as mandatory. A schema can pass its
own constraints while contradicting the domain contract enforced elsewhere.

## Decide where each rule belongs

Constraints are a strong fit for durable facts that must hold regardless of
which writer reaches the database: primary/foreign keys, uniqueness,
not-null requirements, valid row-local states, and suitable checks. An
application pre-check is not a concurrency guarantee: two transactions can
both observe “no matching row” and then both insert. A database uniqueness
constraint closes that race.

Inspect procedural or implicit behavior, not just migration files. It can
live in stored procedures, functions, triggers, event schedulers, rules,
dynamic SQL, generated columns, cascades, and row-level security policies.
Consider whether it:

- implements the same business decision as application code, creating two
  sources of truth;
- can be bypassed by another writer or unexpectedly runs for an unrelated
  write;
- depends on request identity, authorization context, a remote service, or
  multi-step workflow state unavailable inside the database;
- hides write side effects, order of execution, or error behavior from callers;
- is difficult to version, test, observe, or explain during an incident.

Business logic in the database is not automatically wrong. It may be the best
place for an invariant that must be atomic across all writers, a deliberate
security boundary such as row-level security, or a set-based transformation
whose database execution is materially useful. The important questions are
whether ownership is explicit, whether every path gets the same protection,
and whether callers can understand the resulting behavior. Prefer one
authoritative owner for each decision; do not mistake “database-side” for
“enforced” if a privileged role can bypass it.

## Review the data-change and concurrency story

For schema evolution, consider old and new application versions against old,
expanded, partially backfilled, and final data shapes. Check whether old
readers tolerate new values and whether new code works before backfill is
complete. A `down` migration that recreates a column does not restore values
that were discarded or irreversibly transformed.

For every multi-record invariant, find the interleaving that could violate it.
A `SELECT` followed by an `INSERT`, a read-modify-write counter, or two
independently updated rows may race even when each individual statement looks
reasonable. Determine whether a unique/check/foreign-key constraint,
conditional update, version check, lock, or stronger isolation protects the
same invariant the application assumes.

Review lock scope and ordering, expected conflict results, complete-transaction
retry behavior, and whether retries duplicate external effects. A transaction
does not make a broker publish, HTTP request, or filesystem operation atomic
with the database commit.

## Evaluate query and procedural SQL changes

Tie each index and query change to actual predicates, joins, ordering,
pagination, cardinality, and data distribution. Composite index order affects
which query prefixes can use the index; every index also adds storage,
maintenance, and write cost. For a performance claim, a representative plan
and data distribution are stronger evidence than “an index should help.”
`EXPLAIN ANALYZE` executes the statement and can modify data, so it is not
interchangeable with a non-executing plan inspection.

Bound parameters protect values, not usually identifiers or SQL fragments.
Dynamic table, column, sort, or predicate construction therefore needs a
narrow, explicit allowlist; escaping arbitrary fragments does not establish a
safe query contract.

For triggers, functions, and procedures, follow invocation and transaction
semantics: which statement fires them, which rows are visible, whether
recursive/cascading effects occur, what errors propagate, and what locks are
taken. “The SQL passed” does not show that the full calling operation remains
atomic or understandable.

## Match evidence to the claim

A repository fake can demonstrate application branching; it cannot prove the
target engine enforces a constraint, runs a trigger in the expected order,
provides a particular lock/isolation guarantee, or chooses a useful query
plan. A passing test that never crosses the claimed boundary is not evidence
for that claim.

Useful evidence depends on the claim:

- schema invariants: inspect the resulting constraint and attempt both valid
  and invalid writes through relevant writer roles;
- migration correctness: apply from representative old states, include
  boundary/invalid legacy data, and verify resulting values and invariants;
- concurrent correctness: use competing operations against the relevant
  database and inspect persisted outcomes;
- procedural behavior: exercise the real trigger/procedure path, including
  caller permissions, errors, and side effects;
- query performance: inspect plans with representative statistics and
  understand whether plan analysis executes the query.

Keep unknown contract details distinct from demonstrated defects. Do not infer
engine, version, topology, or role behavior from a product name alone.
