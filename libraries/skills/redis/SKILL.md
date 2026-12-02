---
name: redis
description: Redis guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Redis

Redis is an in-memory data structure server, but persistence, durability,
replication, eviction, and available data types depend on product, version,
configuration, and hosting tier. Decide whether a key is authoritative state,
derived cache, coordination state, or queued work before selecting a command.
Keep key ownership, namespace, serialization, TTL, and eviction policy
explicit.

## Key/data lifecycle and performance

- TTL expiry is eventual and expiration is not a durable business invariant.
  Do not rely on a key disappearing at an exact deadline or use TTL alone for
  correctness.
- Define behavior for cache miss, stale data, Redis unavailable, eviction,
  and invalidation. If Redis is only a cache, the system's source of truth
  should remain available or degrade safely.
- Choose data structures from access patterns and bound cardinality and value
  size. Large hashes, lists, sorted sets, and unbounded streams can consume
  memory and make commands slow.
- Every index-like structure, secondary key, or denormalized value adds
  consistency work. Specify which operation updates related keys and how
  partial failure is repaired.
- Avoid `KEYS` in production workloads; it can block the server while scanning
  the keyspace. `SCAN` is incremental but not a snapshot and can return
  duplicates or miss concurrent changes. Consumers must be idempotent.

## Atomicity, locks, and queues

Individual commands are atomic, but a sequence of commands is not. Use a
transaction, Lua script, or supported function only when the full invariant
needs atomic execution; scripts/functions can block the Redis event loop and
must remain bounded.

A lock needs an owner token, expiry/lease strategy, and compare-and-delete
release. A client timeout does not prove the operation stopped or that the
lock owner still holds the lease. Fencing tokens or another downstream
ordering mechanism may be required to prevent a delayed former owner from
writing.

Streams/queues require acknowledgement, retry, consumer-group pending-entry,
poison-message, and idempotency rules. Redis persistence or replication does
not make message delivery exactly-once.

## Redis 8.12 developments (checked 2026-12-02)

Redis Open Source 8.12.0 reached GA in November 2026. Its release notes
describe compressed bitmaps, a B+ tree encoding for large sorted sets,
per-set-member expiration commands, atomic sorted-set move commands, and
additional search/vector capabilities. These are version-specific:
confirm the deployed Redis/Open Source/managed service version and client
command support. A client library may not expose newer commands, and managed
providers can lag or omit modules.

Redis 8 integrates several formerly separate modules, but enabled commands,
ACL categories, persistence, and compatibility remain product/version
dependent. Do not assume module APIs or use new data types without checking
the actual server's command documentation and deployment tier.

## Verification

Test TTL and eviction behavior, serialization compatibility, atomic scripts,
lock expiry/ownership, retry/idempotency, stream pending recovery, restart,
and failover according to the actual contract. Use an isolated server or
disposable namespace; mocks cannot prove Redis command semantics, persistence,
cluster routing, or managed-service feature availability.

Version-matched reference starting points:

- [Redis Open Source 8.12 release](https://github.com/redis/redis/releases/tag/8.12.0)
- [Redis release notes](https://redis.io/docs/latest/operate/oss_and_stack/stack-with-enterprise/release-notes/redisce/)
- [Redis command reference](https://redis.io/docs/latest/commands/)
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
