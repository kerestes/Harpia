---
name: fastmcp-development
description: Teaches how to build FastMCP protocol adapters that translate validated MCP inputs to shared typed application operations.
---

# FastMCP development

An MCP tool is a protocol adapter around an application capability. Its
declaration, input validation, translation, execution, and serialized result
form one observable contract. The adapter should expose the use case without
reimplementing its business rules or leaking framework objects into the
application.

## Shape the tool boundary

- Give each tool a narrow name and description that tell a client what
  capability it invokes and what result to expect.
- Define input fields with deliberate requiredness, types, defaults, and
  descriptions. Keep protocol input validation at the adapter and validate
  business invariants again at their owning application boundary.
- Translate wire-shaped values into the application's typed request. Do not
  pass a FastMCP request/context object deep into domain or engine code.
- Dispatch the shared use case used by other entrypoints. A protocol-specific
  adapter should not grow a second implementation of a decision already owned
  by the application.
- Translate expected application outcomes into stable MCP results; do not
  return internal exceptions, arbitrary model objects, or implementation
  details that clients cannot safely interpret.

## Preserve protocol and execution semantics

MCP schema acceptance is not proof that the application receives the intended
meaning. Exercise missing, malformed, unsupported, boundary, and valid inputs
through the adapter. Check that the output is serializable and that errors
preserve the distinction between caller mistakes, expected domain outcomes,
and unexpected failures without disclosing secrets or stack traces.

Keep transport lifecycle concerns at the adapter: cancellation, request
context, session-scoped state, and stdio framing should not become hidden
application dependencies. For stdio, protocol messages must remain on stdout
and diagnostics on stderr. A tool annotation or description of read-only or
idempotent behavior is not enforcement; the use case and its effects must
match that claim.

## Keep side effects and ownership visible

Trace persistence, filesystem, network, subprocess, and external-service
effects through the dispatched use case. Protocol translation should not add
unreviewed effects or bypass the application's policy boundary. A result must
not imply atomicity across external systems or report success before required
effects have completed.

## Evidence at the MCP boundary

Use focused adapter tests for schema-to-request translation, expected and
unexpected errors, result serialization, and transport-specific behavior.
Use use-case tests for business rules and integration tests when engine or
transport behavior is material. A direct use-case test alone cannot establish
the MCP wire contract; a schema test alone cannot establish that the real
operation or serializer behaves as declared.
