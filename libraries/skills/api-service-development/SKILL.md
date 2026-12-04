---
name: api-service-development
description: Designs and implements a new API service, from its externally observable contract through application boundaries, operational behavior, and verification.
---

# API Service Development

An API service is a long-lived application boundary that accepts requests from
other systems and returns protocol-defined outcomes. A correct endpoint is not
enough: the service must preserve meaning across transport, application rules,
owned state, and external effects. This skill concerns creating a service or a
substantial new API surface; use `api-contract-change` for compatibility
decisions on an existing API and `backend-api-contracts` for mapping an
established wire contract to backend types.

## Define the service boundary

Before choosing implementation structure, establish the service's role in the
system:

- Identify its callers, the capabilities it exposes, the data it owns, and the
  systems it depends on.
- Decide whether the service is a new deployable boundary or an API surface
  inside an existing application. A separate process adds network, deployment,
  failure, and operational costs; an API alone is not evidence that a separate
  service is needed.
- Define which component owns each invariant and state transition. Transport
  handlers translate protocol input and output; application operations
  coordinate use cases; domain logic owns reusable invariants; persistence and
  integration adapters own I/O details.
- Keep framework request/response types, ORM entities, vendor SDK objects, and
  transport exceptions out of application contracts unless the project has a
  deliberate reason to expose them.
- Model authentication (who is calling) separately from authorization (which
  operation and resource that caller may use). Resource ownership must be
  checked at the server boundary, not inferred from a client-supplied ID.

These are responsibilities, not mandatory layers, folders, or interfaces. Use
the smallest structure that makes ownership, consistency, and failure behavior
clear.

## Shape the protocol surface

Treat the API as a consumer-facing contract:

- Define resources or operations, request sources, required and optional fields,
  response shape, status/result meanings, and error representation.
- Make omission, explicit `null`, defaults, empty values, and server-generated
  values distinguishable wherever that distinction affects behavior.
- Validate syntax and representation at the transport boundary; enforce
  business invariants in their domain/application owner.
- Use explicit input models containing only fields the caller may set. Do not
  bind a request directly to a persistence entity or allow clients to assign
  server-owned identity, ownership, authorization, or lifecycle fields.
- Preserve protocol semantics for safety, idempotency, concurrency, pagination,
  and asynchronous completion where the API uses them. Do not claim that a
  request is retry-safe merely because the handler can be called more than once.
- Return stable, useful errors without exposing stack traces, SQL, credentials,
  internal paths, or implementation details. Keep expected validation,
  authentication, authorization, not-found, conflict, and unexpected failure
  outcomes distinct when callers need to respond differently.
- Keep API schemas, examples, generated clients, and documentation aligned with
  the behavior the service actually emits.

Do not prescribe REST, RPC, GraphQL, a versioning strategy, status-code
conventions, error schema, or compatibility window without the API's actual
protocol and consumer requirements.

## Coordinate state and effects

For each operation, trace the full path:

1. Decode and validate transport data.
2. Establish caller identity and operation/resource authorization.
3. Translate into an application request with explicit ownership.
4. Apply domain rules and coordinate persistence or external integrations.
5. Translate the application outcome into the protocol response.

For operations with durable effects:

- Identify the transaction boundary and the exact point at which success may be
  reported. A database write and a remote call are not one atomic transaction
  unless a concrete mechanism makes them so.
- Define behavior for timeouts and uncertain completion. Use idempotency,
  deduplication, an outbox, compensation, or a status resource only when those
  mechanisms fit the contract and system; explain what each guarantees and does
  not guarantee.
- Bound remote calls with the project's established timeout, cancellation, and
  response-size practices. Translate integration failures rather than leaking
  vendor-specific errors.
- Keep secrets out of responses, logs, traces, and diagnostic output. Treat
  upstream data as untrusted even when it arrives over a private connection.
- Make configuration explicit and validate required configuration at startup.
  Keep credentials in the project's secret-management boundary.

For asynchronous operations, the response must accurately distinguish
acceptance from completion. Define how clients learn status and what happens
when processing fails; queue delivery and worker mechanics belong to
`queue-processing` and `background-worker-development`.

## Service lifecycle and operations

Consider the operational contract alongside request behavior:

- Separate liveness (the process can run) from readiness (the service can
  fulfill its role) when the host platform uses those probes. Do not make a
  dependency outage restart a process indefinitely unless that is the intended
  recovery policy.
- Define startup and shutdown behavior for servers, connection pools, and
  background work. Stop accepting work before closing resources needed by
  in-flight requests.
- Expose only diagnostics that are safe and useful. Logs should identify
  operation outcomes and relevant correlation context without recording
  credentials, request secrets, or unnecessary personal data.
- Make resource limits, rate limits, timeouts, and capacity settings explicit
  when requirements or the deployment contract define them. Do not invent
  traffic assumptions or numeric budgets.
- Keep deployment, secret injection, network exposure, and data retention
  consistent with the service's trust boundaries.

## Verify behavior at boundaries

Choose checks that exercise the contract and the actual owners of behavior:

- Unit tests distinguish domain and application outcomes, including invariants
  and state transitions.
- Protocol-boundary tests exercise decoding, validation, serialization,
  status/result mapping, headers, and safe error output.
- Integration tests exercise the real persistence or adapter semantics that the
  claim depends on, especially transactions, constraints, authorization, and
  migrations.
- Failure tests cover denied callers, malformed or boundary inputs, dependency
  timeouts, partial effects, duplicate requests, and recovery where applicable.
- Tests for retries or idempotency must demonstrate the observable effect is
  not duplicated under the contract's retry conditions.
- A mock can verify a translation or interaction; it cannot establish a real
  database, identity provider, network policy, or deployment guarantee.

Report the service's protocol and ownership boundaries, the behavior each check
actually exercises, and any unverified operational or external assumptions.

## Related skills

- `backend-development` covers implementation flow through backend boundaries.
- `backend-architecture` covers broader ownership and service/process choices.
- `backend-api-contracts` covers wire-to-application mapping.
- `api-contract-change` covers compatibility and evolution of an existing
  contract.
- `backend-validation-and-errors` covers failure classification and safe error
  translation.
- `security-sensitive-change` and `security-review` cover security-sensitive
  implementation and adversarial assessment.
