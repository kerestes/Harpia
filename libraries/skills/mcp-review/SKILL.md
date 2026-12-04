---
name: mcp-review
description: Teaches reviewers to evaluate MCP schemas, adapter translation, protocol results, errors, transport behavior, and side-effect claims.
---

# MCP review

An MCP server exposes a protocol contract, not an unrestricted view of the
application. Review the protocol boundary from declared capability through
input, typed application request, execution result, and serialized response.
The host can reason only about what the server actually declares and returns.

## Schema and input semantics

Compare tool/resource/prompt declarations with the implementation:

- Required, optional, nullable, and defaulted inputs must have consistent
  meanings between the schema and translator.
- Reject or deliberately handle missing, extra, malformed, and unsupported
  values. A schema accepted by a client does not guarantee that application
  code receives the intended type or meaning.
- Keep protocol field names and wire types at the adapter. Translate to
  application-owned typed requests rather than leaking MCP-specific objects
  into use cases.
- Do not imply support for capabilities or optional fields that are not
  implemented in the selected transport/runtime.

## Translation, execution, and results

Follow each tool call across the adapter boundary. The adapter should translate
protocol input, dispatch the shared application operation, and map its result
back to the protocol. Business decisions belong to the shared use case, not a
second copy hidden in MCP-only code.

Check that:

- expected application failures map to stable, useful protocol results;
- unexpected internal exceptions do not leak paths, secrets, stack traces, or
  implementation details;
- output serialization handles every supported result shape and does not
  expose arbitrary internal objects;
- content blocks and structured results preserve their intended relationship
  for clients; and
- cancellation, request lifetime, session state, and transport-specific
  behavior do not silently change the operation's contract.

## Side effects and declared properties

Trace filesystem, network, subprocess, persistence, and external-service
effects from the actual use case. Read-only or idempotent hints are descriptive
metadata, not enforcement. A tool advertised as read-only must not mutate
state through hidden adapter behavior, and a mutating tool must make its
effects and failure outcomes understandable to the caller.

Stdout/stderr separation matters for stdio transports: protocol messages must
not be corrupted by diagnostic text. Other transports have their own framing,
connection lifecycle, and error conventions; do not assume stdio behavior
applies to all MCP transports.

## Evidence for protocol claims

Schema validation alone does not prove runtime translation or result
serialization. Exercise the protocol-facing tool with valid, malformed,
unsupported, expected-failure, and serialization-edge inputs. Test the actual
transport when framing, lifecycle, cancellation, or stdout/stderr separation is
part of the claim. A direct use-case unit test cannot prove MCP wire behavior.

Use the protocol and SDK versions actually supported by the server when
checking optional capabilities. Do not infer a feature from a tool name,
annotation, SDK type, or a different server's behavior.
