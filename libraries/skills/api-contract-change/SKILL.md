---
name: api-contract-change
description: Evolves existing HTTP API contracts without surprising consumers; use for request, response, error, compatibility, versioning, or deprecation changes.
---

# API Contract Evolution

This skill concerns the **wire contract** that clients observe, not how a server
implements it. Use it when changing an existing HTTP interface, its
compatibility promises, or the artifacts that describe it. For a new endpoint
whose contract is not yet designed, first define the API surface with its
architecture/API owner; implementation patterns belong to the selected backend
technology.

## Contract surface

Evaluate every observable part touched by the change:

- resource identity and URI shape;
- HTTP method semantics, request source/content type, headers, and body schema;
- response status, headers, representation, content negotiation, and empty-body
  behavior;
- validation and error representation, including distinctions clients use to
  recover or decide whether to retry;
- collection ordering, filtering, pagination defaults, and continuation tokens;
- authorization expectations, idempotency, concurrency/version tokens, and
  asynchronous-operation states when present;
- documented schemas, generated clients, examples, fixtures, and consumers
  discoverable in the repository.

Do not treat an implementation DTO as the contract unless the public boundary
actually exposes that DTO shape.

## HTTP semantics and compatibility

- Choose methods by their protocol semantics, not by action names. `GET` is
  safe; `PUT` and `DELETE` are idempotent by definition; `POST` is not
  inherently idempotent. Do not promise retry safety unless the implementation
  and contract support it.
- Define the semantics of `PATCH`, including its media type and how omitted,
  `null`, and unchanged fields differ. Do not make clients guess.
- Use status codes and error bodies consistently with the existing API. A
  malformed request, unauthenticated caller, forbidden operation, missing
  resource, state conflict, and semantically invalid input are distinct cases
  when the API contract distinguishes them.
- Treat changing field meaning, making optional input required, removing
  response fields or enum values, changing authorization, changing pagination
  behavior, or changing method semantics as potentially breaking.
- Even an added response field or enum value can break strict consumers.
  Check real serializers, generated SDKs, and consumer assumptions instead of
  assuming unknown values are ignored.
- Classify a proposed change as compatible, conditionally compatible,
  breaking, or unknown from evidence. State which consumer and behavior support
  that classification.
- Select versioning, migration, and deprecation strategy from the actual
  audience and release model. Do not prescribe a versioning scheme, sunset
  duration, or compatibility window without an owner decision.

## Contract artifacts and verification

When an OpenAPI document, schema registry, or other contract artifact exists,
update it as a source of truth and compare the old and proposed forms. Use the
repository's existing diff/lint tool if present; do not introduce a new tool
or declare generated clients compatible without checking them.

Contract verification should cover the wire behavior, not only the server's
internal type:

- valid and invalid requests, including omitted, `null`, boundary, and unknown
  values relevant to the change;
- response status, headers, shape, and error format;
- consumer behavior for added or removed fields and enum values;
- replay/retry behavior when idempotency is part of the interface;
- pagination, concurrency, or async completion behavior when affected;
- compatibility with old and new representations when both must coexist.

For API review, report the old-versus-proposed contract, affected consumers,
compatibility classification and evidence, unresolved design choices, and the
wire-level checks performed. Keep implementation review separate: this skill
does not dictate controllers, routers, persistence, framework wiring, or
deployment.

## Standards references

- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 5789: PATCH Method for HTTP](https://www.rfc-editor.org/rfc/rfc5789)
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)
