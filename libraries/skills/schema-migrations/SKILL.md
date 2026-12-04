---
name: schema-migrations
description: Teaches schema-evolution strategies, migration failure modes, compatibility, backfills, DDL costs, and recovery.
---

# Schema migrations

A migration moves a database from one valid state to another while applications
and data may be in different versions. The target schema is only one state in
that transition. Safety depends on whether every application version that can
run during deployment can read and write every intermediate data shape.

## Model the transition

Before choosing a migration shape, write down the states that can occur:

| State | Application code | Schema/data |
|---|---|---|
| Before deployment | old version | old schema and old data |
| Migration-first window | old version may still run | expanded schema |
| Mixed-data window | old and/or new version | old and transformed records coexist |
| After cutover | new version | new representation is authoritative |
| Cleanup | new version only | obsolete representation removed |

Not every deployment reaches every state, and a single-version offline
deployment may need fewer phases. The point of the matrix is to expose the
states that are possible in the actual rollout. An additive column can still
break old code if a view changes shape, an old `INSERT` names every column, a
constraint rejects old writes, or an enum-like value is unknown to an old
reader.

## Expand, backfill, contract

When old and new versions must overlap, a common transition is:

1. **Expand:** add a nullable or otherwise backward-compatible representation.
   Avoid immediately making old writers populate a new required value.
2. **Bridge:** deploy code that can understand both forms. If necessary, write
   both representations while one remains authoritative.
3. **Backfill:** transform historical records in controlled batches.
4. **Verify:** establish that all records have the new meaning and reconcile
   writes that raced with the backfill.
5. **Cut over:** read and write the new representation as authoritative.
6. **Contract:** remove the old form only after no live code or data consumer
   depends on it.

This is a compatibility pattern, not a mandatory template. If deployments are
atomic and all consumers change together, extra dual-write stages may add
unnecessary states and failure modes.

### Backfill correctness

A backfill needs a precise mapping from old values to new values, including
nulls, defaults, precision/rounding, timezone interpretation, invalid legacy
values, and duplicate resolution. “Fill missing values” is incomplete until
the source of each replacement and behavior for ambiguous records are defined.

Batching limits transaction duration and resource spikes, but introduces
progress and concurrency questions:

- A monotonically increasing key cursor is efficient, but can miss a late
  update to an already-passed key.
- Re-scanning for rows still needing conversion is restart-friendly, but can
  be expensive and must not overwrite newer application writes.
- A timestamp cursor can skip equal timestamps or late-arriving rows unless its
  ordering and tie-breaker are stable.
- Dual writes can keep both forms synchronized, but create a new invariant and
  a partial-failure path of their own.

Choose a progress scheme that cannot silently skip changed records. Establish
completion with a query or invariant over the full target population, not just
the batcher's “last key.”

## Constraints, indexes, and DDL

Before enforcing a new `NOT NULL`, uniqueness, check, or reference constraint,
discover and resolve existing violations. A unique index can fail to build
because old duplicates exist; a new foreign key can reveal orphaned rows.
Concurrent writes can create new violations between cleanup and enforcement,
so the transition needs an engine-appropriate way to close that gap.

DDL may take strong locks, rewrite a table, rebuild an index, consume disk or
write-ahead logs, and delay replicas. Online or concurrent variants have
specific restrictions and failure cleanup. Some engines implicitly commit
particular DDL, so wrapping statements in a transaction does not prove atomic
rollback. Determine behavior from the actual engine and version, including
managed-service restrictions.

Migration runner semantics are separate from SQL idempotence. A versioned
runner usually records that a migration ran and expects each version once;
changing an already-applied migration can make environments disagree. A
separately resumable backfill, however, needs a reliable restart strategy.
Do not treat “safe to rerun” as a substitute for understanding the runner's
failure state.

## Rollback, recovery, and forward repair

Three operations are often conflated:

- **Schema rollback:** restore an earlier structure.
- **Data recovery:** restore values that were deleted or transformed.
- **Forward repair:** complete or correct the new representation while
  preserving writes made after cutover.

A `down` migration may perform the first and be incapable of the second.
Dropping a new column after old code has stopped writing the old column can
discard the only current copy of a value. For destructive conversion, retain a
recoverable source or establish a tested restore/forward-repair path.

Assess recovery from reachable intermediate states: DDL succeeded but deploy
failed; only some backfill batches committed; both representations diverged;
or new code wrote data the old version cannot parse. A clean rollback from
immediately after the first DDL statement is not evidence for those cases.

## Evidence for migration claims

Migration evidence should demonstrate the resulting data meaning and schema,
not merely successful execution. Useful checks include:

- applying against supported starting states, including old and irregular
  records;
- verifying counts, constraints, and semantic equivalence after conversion;
- exercising interrupted/resumed batches and writes concurrent with backfill;
- observing lock duration, rewrite/resource impact, and replica behavior where
  operational risk warrants it;
- testing recovery or forward repair from representative intermediate states.

Mocks can test application decisions but cannot prove DDL locking,
transactionality, index-build behavior, or a database's constraint semantics.
