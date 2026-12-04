---
name: background-worker-development
description: Designs and implements background worker processes, including job execution, concurrency, health, recovery, and graceful lifecycle management.
---

# Background Worker Development

A worker is a process that performs work outside the lifetime of the request or
event that initiated it. Its correctness depends on more than the handler:
startup, ownership of in-flight work, concurrency, process failure, deployment,
and shutdown all affect whether work is lost, duplicated, or left stuck.

Use this skill for worker process behavior and job execution. Use
`queue-processing` for the queue's delivery, acknowledgement, retry, and
dead-letter semantics. These concerns interact, but neither a queue contract
alone nor a handler alone defines a reliable worker.

## Establish execution ownership

- Identify the worker's input source, job types, handler owner, durable state,
  external effects, and downstream systems.
- Pass the smallest stable job identity or reference needed to retrieve work.
  Large or sensitive payloads in messages increase storage, exposure, and
  compatibility costs.
- Validate and version job payloads at the worker boundary. Reject unknown or
  malformed work deliberately; do not silently reinterpret an incompatible
  payload as a valid job.
- Keep transport/queue objects and vendor-specific failures at the adapter
  boundary. Handlers should receive application-level input and report outcomes
  that the queue adapter can classify.
- Define which component owns a job's lifecycle state and what constitutes
  accepted, running, completed, retryable, and permanently failed work.

## Process jobs safely

- Make each handler's side effects explicit and keep a job's state transition
  coherent with its effects.
- Assume a handler can be interrupted after performing an effect but before the
  queue observes completion. Use idempotency or deduplication at the effect
  owner when repeated delivery could cause harm.
- Bound concurrency according to the actual storage and downstream capacity.
  Concurrency limits are part of correctness when shared resources, rate
  limits, ordering, or per-tenant isolation are involved.
- Propagate cancellation and deadlines through cancellable operations. On
  cancellation, leave the job in a state the queue contract can safely recover;
  do not report completion for work that did not complete.
- Keep per-job context isolated. Correlation values may be propagated only as
  required and allowed; clear thread-local, async-local, or logging context
  before a worker handles another job.
- Classify errors by whether another attempt can plausibly succeed. The
  queue-processing contract owns retry policy, but handlers must expose enough
  outcome information to distinguish transient failures from permanent input
  or business failures.
- Prevent one malformed or repeatedly failing job from blocking unrelated work
  unless strict ordering is an intentional requirement.

## Model worker lifecycle

### Startup and readiness

- Validate configuration and required handler registrations before declaring
  readiness.
- Establish connections and subscriptions in an order that avoids accepting
  jobs before their dependencies are usable.
- Distinguish process liveness from processing readiness. Readiness should
  reflect whether this worker can safely accept its assigned work, not
  necessarily whether every optional downstream system is healthy.
- Define behavior for startup failure and reconnect: bounded retry, backoff,
  clear diagnostics, and a state that does not falsely advertise readiness.

### Polling and concurrency

- Ensure one poll loop cannot unintentionally overlap itself beyond the designed
  concurrency.
- Track acquired and active jobs separately so shutdown and health reporting can
  account for both.
- If work uses visibility timeouts, leases, heartbeats, or claims, renew them
  while processing when required and stop acting if ownership is lost.
- Avoid busy loops during empty queues or transient failures. Use the queue
  adapter's established wait/poll mechanism and bounded backoff.
- Make health data useful without exposing job payloads or sensitive identifiers.
  Relevant signals may include readiness, active count, oldest work age,
  failures, and retry volume when those are available and useful.

### Graceful shutdown

On termination or host shutdown:

1. Stop claiming or accepting new jobs.
2. Mark the worker as draining and remove it from readiness when the host uses
   readiness for routing or scheduling.
3. Allow in-flight work to finish within the host's shutdown window.
4. For work that cannot finish, follow the queue contract: release or abandon
   ownership safely, allow a lease to expire, or persist a resumable state.
5. Close queue, database, and external-client resources after job handling has
   stopped.
6. Report timeout and unfinished work honestly; do not mark it complete to
   simplify shutdown.

Shutdown should be idempotent. Repeated stop signals must not start overlapping
cleanup, reacquire jobs, or close a resource while an active handler still uses
it.

## Test worker behavior

Prefer deterministic tests with injected clocks, waits, queue adapters, and
handlers where the worker's behavior—not the external broker—is the claim.
Exercise:

- startup validation and readiness transitions;
- handler selection and unknown job types;
- configured concurrency and non-overlapping poll behavior;
- empty queue and transient acquisition failures;
- interruption, cancellation, lease/ownership loss, and duplicate delivery;
- signal/stop behavior while idle, polling, and processing;
- shutdown timeout and safe recovery of unfinished work;
- context cleanup between jobs;
- resource closure after draining.

Use integration tests against the selected queue when the claim concerns broker
delivery, leases, visibility timeouts, ordering, or redelivery. A fake queue
cannot prove those broker semantics.

## Failure patterns to avoid

- Starting work before validating configuration or registering handlers.
- Acknowledging a job before its required durable effect or durable handoff.
- Claiming exactly-once execution when the system provides at-least-once
  delivery and relies on idempotency.
- Unbounded concurrency, unbounded retry, or immediate retry loops.
- Treating every exception as transient or every failure as permanent.
- Continuing an external side effect after job ownership has expired.
- Exiting immediately on shutdown while claiming that in-flight work completed.
- Logging full payloads, secrets, or sensitive identifiers to diagnose a job.

## Related skills

- `queue-processing` defines delivery, ack, idempotency, retry, and dead-letter
  semantics.
- `backend-development` covers application effects and their ownership.
- `transactions-and-concurrency` covers invariants across concurrent state
  changes.
- `persistence-testing` covers evidence against real storage semantics.
