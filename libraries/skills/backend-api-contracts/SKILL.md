---
name: backend-api-contracts
description: Maps an external API contract to backend request, application, and response types while preserving protocol semantics and internal ownership.
---

# Backend API Contracts

An API implementation has at least two contracts: the wire format clients
observe, and the internal request/result shape the application uses. They may
share fields, but should not be assumed to be the same object. This skill
focuses on server-side mapping and boundary behavior. `api-contract-change`
covers deciding whether a wire contract change is compatible for consumers.

## Keep the wire boundary deliberate

- Define transport request/response types for the public shape when that shape
  must remain stable independently of database or domain representation.
- Map public identifiers, enums, dates, numeric values, and optional fields
  explicitly where their wire meaning differs from internal representation.
- Do not serialize persistence entities by default. Doing so can expose
  implementation fields, couple clients to schema changes, or create
  accidental write paths.
- Do not create a second DTO layer mechanically. If the public and internal
  contracts are intentionally identical and have the same owner and lifecycle,
  an extra mapping type may add no protection.
- Keep protocol-specific objects, such as a framework request or response,
  outside reusable application logic.

## Preserve meaning during translation

For each mapped field, check:

- **Presence:** Is omission different from an explicit `null`, empty value, or
  default?
- **Ownership:** Is the value client-supplied, server-generated, derived, or
  immutable after creation?
- **Identity:** Does a public ID map to the correct internal resource without
  trusting a client-supplied owner or tenant field?
- **Representation:** Are time zones, precision, enum unknowns, and numeric
  ranges handled intentionally?
- **Collections:** Are ordering, duplicate behavior, and pagination represented
  consistently?
- **Concurrency:** Does the operation preserve version/precondition semantics
  when the API exposes them?

For writes, use explicit input models that contain only values the caller may
change. Map validated values into a use-case request; do not bind an API body
directly onto an entity with server-owned fields.

## Map application outcomes to protocol outcomes

The adapter should translate application outcomes into the API's established
status and representation. Preserve distinctions that clients rely on, such as
invalid input, missing resource, forbidden action, state conflict, and
unexpected server failure. Do not turn every failure into a generic success
body, and do not let an internal exception or persistence error dictate the
public API accidentally.

Whether an outcome is expected, retryable, or safe to expose belongs to the
application/error policy; use `backend-validation-and-errors` for failure
classification and safe mapping details. Do not invent a status-code policy,
error schema, REST convention, or API versioning scheme for a project that has
not selected one.

## Verify the mapping

Tests should exercise the public adapter boundary for changes to serialization,
deserialization, status, headers, or protocol behavior. Include cases relevant
to the mapped fields: omitted versus `null`, server-owned properties, unknown
enum values, boundary values, and application outcomes. Test application rules
at the application/domain owner rather than proving them only through an
endpoint test.

When a schema or generated client exists, treat it as contract evidence and
check compatibility separately. A unit test of a mapper does not prove that the
framework serializer emits the expected wire representation.

## Further reading

- [Microsoft Azure Architecture Center: web API design](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
