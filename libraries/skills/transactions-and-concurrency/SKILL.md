---
name: transactions-and-concurrency
description: Teaches invariant-centered transaction design, isolation anomalies, locking, conflict handling, retries, and cross-system consistency.
---

# Transactions and concurrency

Concurrency bugs occur when individually valid operations interleave to create
an invalid combined state. Start with the invariant and the possible
interleaving; only then choose a transaction, constraint, lock, or retry
strategy. A transaction protects only the operations and resources governed by
its database engine.

## Find the race the invariant must prevent

Consider a uniqueness check:

```text
Transaction A: SELECT row for key K -> none
Transaction B: SELECT row for key K -> none
Transaction A: INSERT key K
Transaction B: INSERT key K
```

Putting both steps in a transaction does not necessarily serialize them.
Application pre-checks can improve error messages, but a unique constraint is
the durable protection when uniqueness must hold across all writers. Similar
patterns include:

- **Bounded quantity:** `UPDATE item SET remaining = remaining - 1
  WHERE id = ? AND remaining > 0`; the affected-row result distinguishes a
  successful reservation from a depleted item without a separate
  check-then-decrement race.
- **State transition:** `UPDATE job SET state = 'running'
  WHERE id = ? AND state = 'pending'`; only the caller that changes the row
  owns the transition.
- **Related records:** a foreign key protects referential existence, while a
  transaction may be needed to keep multiple writes for one operation
  together.

These are patterns, not universal SQL recipes. Type, predicates, isolation,
locking, and returned results vary across engines and drivers.

## Match isolation to the anomaly

Isolation labels are not interchangeable promises across engines. Reason about
the failure the invariant permits:

- **Dirty read:** a transaction observes another transaction's uncommitted
  write, where the engine/isolation mode allows it.
- **Non-repeatable read / phantom:** repeated reads observe changed values or
  a changed matching set.
- **Lost update:** two writers compute from the same old value and one
  overwrites the other's change.
- **Write skew:** two transactions read a shared condition and update
  different rows, jointly violating a multi-row invariant while each
  transaction sees a valid snapshot.

Use the narrowest mechanism that prevents the relevant anomaly: a constraint,
conditional update, optimistic version check, explicit row/range lock, or
stronger isolation. Stronger isolation can reject otherwise valid concurrent
work with a serialization failure; callers then need to retry the entire
decision, not just its last SQL statement.

## Bound the transaction around the invariant

Too-short a transaction exposes partial state. Too-long a transaction holds
locks and connections, increases contention, and can deadlock with other lock
orders. Keep all database reads and writes needed for one invariant in a
coherent boundary, but avoid network calls, message publication, file I/O, or
user interaction while holding database locks.

When multiple rows or tables must be locked, use a consistent acquisition
order. A deadlock means the engine detected a cycle and aborted one participant;
it is a normal contention result, not a reason to retry every database error.
Recognize the engine's specific transient conflict signals and distinguish
them from uniqueness, validation, and authorization failures.

## Make retries safe

A lost connection around commit creates an ambiguous result: the commit may
have succeeded even though the caller saw a timeout. Blindly repeating a
non-idempotent operation can duplicate a charge, event, or business record.
Use a stable idempotency key, a uniqueness constraint, deduplication record, or
reconciliation path where the operation must be safely repeatable.

For serialization/deadlock retry, rerun the complete transaction and its
decision from fresh reads. Retrying only the final update can apply a stale
calculation. Bound retries and include delay/deadline behavior appropriate to
the system; unlimited immediate retries amplify contention and overload.

## Understand effects outside the database

A database commit and message publish are separate effects:

```text
commit data -> process fails -> publish never happens
publish message -> transaction rolls back -> consumer sees nonexistent data
```

An outbox can make message intent part of the database transaction, but
delivery remains retryable and consumers need deduplication or idempotent
handling. An inbox, saga, or compensation strategy addresses other cross-system
cases with different trade-offs. None makes a distributed operation
automatically “exactly once.”

## Establish concurrency evidence

Sequential tests cannot establish race safety. Reproduce competing operations
against the relevant database engine, force the conflicting schedule where
possible, and inspect persisted state plus each caller's result. Exercise the
constraint/lock/isolation mechanism and the actual retry path. In-memory
repositories and mocks can test application branching but cannot prove engine
locking, isolation, commit ambiguity, or constraint enforcement.
