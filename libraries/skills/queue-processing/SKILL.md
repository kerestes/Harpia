---
name: queue-processing
description: Designs asynchronous job delivery and processing semantics, including acknowledgement, idempotency, retry, ordering, and terminal failure handling.
---

# Queue Processing

A queue decouples job production from job execution, but it does not by itself
guarantee that work happens once, in order, or successfully. Producers,
brokers, and consumers can fail at different points, so the queue contract must
describe which states are durable and how duplicate or incomplete work is
recovered.

This skill covers queue and job semantics independently of broker technology.
`background-worker-development` covers the worker process lifecycle and
execution loop.

## Define the job contract

For each job type, specify:

- A stable job type and schema version, with validation for missing, malformed,
  and unknown fields or versions.
- The smallest sufficient payload. Prefer durable identifiers and immutable
  references over large or sensitive objects copied into a message.
- The producer and consumer responsibilities, the authoritative source of
  business state, and the owner of job status.
- Whether order matters globally, per key, or not at all; whether duplicate
  jobs are meaningful; and whether jobs may be scheduled or delayed.
- What acceptance means to the producer. A request accepted for asynchronous
  processing is not equivalent to the job being completed.
- How a caller or operator can observe status and recover from terminal
  failure, if the product exposes that capability.

Do not let queue serialization become an accidental public API or persist
secrets and unnecessary personal data in broker storage.

## Choose and document delivery semantics

- State whether the mechanism behaves as at-most-once, at-least-once, or another
  explicitly supported model under normal operation and failure.
- Assume at-least-once delivery can execute a handler more than once.
  “Exactly once” should be claimed only when the complete business effect and
  delivery state are atomically coordinated by a real mechanism; broker-level
  deduplication alone does not establish exactly-once external effects.
- Define when a message is acknowledged, deleted, committed, or otherwise
  considered consumed. Acknowledge only after the required durable effect or
  durable handoff succeeds.
- If processing has multiple durable steps, define recovery for a crash after
  each step. A transactional outbox/inbox, idempotency record, checkpoint, or
  compensating action may be appropriate, but each protects a specific boundary
  and should not be described as a global transaction.
- If a queue uses visibility timeouts, leases, claims, or locks, define renewal,
  ownership loss, expiry recovery, and whether a late worker may still apply an
  effect.

## Make processing idempotent where needed

An idempotency design needs a stable key, a scope, and a durable outcome:

- Select a key that identifies the intended business operation, not merely a
  worker attempt. Define its uniqueness scope and retention assumptions.
- Store or otherwise enforce the key at the owner of the side effect. A
  process-local cache does not prevent duplicates across restarts or replicas.
- Define behavior for a repeated key with the same input and for a repeated key
  with conflicting input.
- Coordinate recording the idempotency outcome with the effect when possible.
  If they cannot be atomic, describe the crash window and recovery behavior.
- Make downstream requests idempotent too when the downstream system supports
  idempotency keys; do not assume a local queue key makes an external call
  exactly once.

Idempotency must be tested by delivering the same logical job repeatedly and
observing the durable business outcome, not only by asserting that a helper was
called.

## Classify failure and retry deliberately

- Distinguish transient failures (for example, temporary unavailability) from
  permanent failures (for example, invalid payload or a rejected invariant).
  Classification depends on the operation and should be explicit.
- Define a finite retry policy: attempt limit or age limit, delay strategy,
  maximum delay, and how retry metadata is persisted. Use jitter when
  synchronized retries could overload a recovering dependency.
- Avoid immediate, unbounded retry loops and retries that repeat a
  non-idempotent effect.
- Respect downstream rate limits, deadlines, and retry-after information when
  present. Avoid stacking independent retry loops without understanding their
  combined attempt count and delay.
- Decide whether to retry the whole job or resume from a checkpoint. Resumption
  requires durable progress semantics and must tolerate replay around the
  checkpoint boundary.
- Ensure one permanently failing job cannot poison a shared queue or block
  unrelated work unless ordering requires that behavior.

Do not invent attempt counts, timeouts, retention periods, or backoff values
without workload and operational requirements.

## Design dead-letter and recovery behavior

- Define what happens when retries are exhausted or a failure is permanent:
  dead-letter queue, terminal job record, rejection, or another explicit
  outcome.
- Preserve enough safe metadata to diagnose and correlate a failure without
  storing secrets or dumping sensitive payloads.
- Specify ownership, access control, retention, alerting, and cleanup for
  terminal failures.
- Define replay and redrive semantics: whether the original job is replayed,
  transformed, or replaced; how current schema and business state are checked;
  and how duplicate side effects remain safe.
- Do not automatically replay a dead-letter job into a changed handler if its
  payload or business meaning is no longer compatible.

## Concurrency, ordering, and fairness

- Define whether ordering is required and its scope. Global ordering can limit
  throughput; partitioning by a stable key may preserve only the ordering that
  matters.
- Set concurrency in relation to shared state and downstream capacity. More
  consumers do not necessarily mean more useful throughput.
- Define behavior for duplicate claims and concurrent processing of the same
  logical resource. Use storage-level constraints, version checks, locks, or
  serialization only when their semantics fit the invariant.
- Consider starvation, priority inversion, tenant fairness, and large jobs
  monopolizing workers when those are relevant to the workload.
- Keep job handlers bounded by explicit resource and time constraints where
  those constraints are defined; record unknown limits rather than guessing.

## Observe the system

Useful queue signals can include enqueue rate, age of oldest ready job, active
jobs, completion and failure rates, retries, terminal failures, processing
duration, and lease expirations. Choose signals that diagnose the actual
system; avoid high-cardinality labels such as job IDs, user IDs, or raw error
messages.

Logs and traces should correlate a job with its originating operation using
safe identifiers. Do not log full payloads, credentials, personal data, or
untrusted text without a specific data-handling reason.

## Verify queue semantics

Tests should exercise observable delivery outcomes and failure windows:

- producer persistence/acceptance versus consumer completion;
- acknowledgement only after the defined success point;
- duplicate delivery and repeated attempts;
- a crash or exception before and after each durable side effect;
- transient and permanent failure classification;
- retry exhaustion, dead-lettering, and safe replay;
- lease expiration, ownership loss, and concurrent claims;
- ordering or partition guarantees that the contract actually promises;
- payload version rejection and compatibility behavior;
- cancellation and downstream timeouts where processing depends on them.

Use a real selected broker for claims about its delivery, ordering, visibility,
or redelivery semantics. Fakes can test application decisions but cannot prove
broker guarantees. Persistence claims need evidence against the storage
semantics involved.

## Related skills

- `background-worker-development` covers process lifecycle, readiness,
  concurrency loops, draining, and shutdown.
- `transactions-and-concurrency` covers state invariants under concurrent
  operations.
- `persistence-testing` covers real storage guarantees.
- `backend-development` covers application ownership and external effects.
