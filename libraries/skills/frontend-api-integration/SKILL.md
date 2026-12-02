---
name: frontend-api-integration
description: Integrates browser interfaces with existing APIs by preserving wire semantics, request lifecycles, and meaningful user recovery.
---

# Frontend API integration

The browser is an API consumer, not an authority on server rules. Integration
translates a documented request/response contract into UI data and user-visible
outcomes; it must not silently define server behavior.

## Establish the wire contract

Find the strongest available contract evidence: an authoritative schema,
generated client, maintained API documentation, or existing tested integration.
Record uncertainty if sources disagree. Map each operation end to end:

- User intent and validated input to method, path, query encoding, headers, and
  body. Preserve distinctions among absent, `null`, empty, and default values.
- Response shape to the view model. Preserve identifiers, ordering,
  pagination, units, precision, and optional-field meaning; parse untrusted
  payloads instead of trusting a static type or cast.
- Documented success, validation, authentication, authorization, conflict,
  missing-resource, throttling, and server-failure outcomes to separate UI
  states when the contract distinguishes them.
- Request identity and authorization to server-confirmed results. A hidden
  control, cached role, or prior page check is not authorization for a new
  request.

Do not invent fields, status meanings, retry rules, defaults, or success
conditions. If the contract does not define a case needed by the interface,
surface that missing decision rather than disguising it with a fabricated
fallback.

## Own the request lifecycle

- Model each request's state explicitly. Distinguish not-yet-requested,
  pending, success-with-data, success-with-no-results, and failure when those
  outcomes are possible. Do not collapse independent requests into one global
  loading/error flag.
- Tie a response to the inputs that produced it. For changing search, filters,
  or selected records, ignore or cancel obsolete reads so late responses do
  not replace current results. Preserve prior content during refresh only if
  stale data remains safe and understandable.
- Treat cancellation accurately: it can stop or ignore client-side work but
  does not prove the server did not commit a mutation.
- Make retry behavior depend on operation semantics. Reads may often be
  repeated; a mutation with uncertain completion must not be blindly repeated
  unless the API provides a documented idempotency or reconciliation mechanism.
- Prevent accidental duplicate interaction as a usability measure, but do not
  mistake a disabled button for server-side duplicate protection.
- Keep credentials and privileged decisions on the server. Use the existing
  client/API boundary when present; introduce an abstraction only when it owns
  meaningful shared behavior or lifecycle.
- Treat returned strings and links as untrusted display data. Use safe text
  rendering and validate navigation destinations where user-controlled URLs
  are involved.

## Present useful states and recovery

- Preserve user input after correctable validation failures and associate
  field-level messages with the fields they describe.
- Explain what happened in terms a user can act on. Distinguish a rejected
  input from an unavailable service; do not expose stack traces, internal
  diagnostics, tokens, or raw server details.
- Offer retry only when retry is safe; otherwise provide a way to check current
  status or direct the user to a supported recovery path.
- Handle empty successful responses as an intentional state, not as a transport
  failure or missing screen.
- Keep authorization outcomes distinct from empty data when the contract
  distinguishes them.

## Verify the mapping

Test request serialization and response mapping, including omitted versus
`null` values, validation failures, permission outcomes, malformed or
unexpected payloads, and relevant network/timeout behavior. Test the rendered
state and recovery path, not only that a mock was called.

A fixture proves how the frontend handles that fixture, not that a live service
matches documentation. An integration test proves only the environment,
identity, and operation it exercised. State what was mocked and what remains
unverified. Do not infer server rollback, durable ordering, authorization, or
availability from a client-side observation.
