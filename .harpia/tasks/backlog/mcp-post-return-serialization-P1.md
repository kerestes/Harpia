---
type: backlog
id: BACKLOG-MCP-POST-RETURN-SERIALIZATION
status: open
priority: P1
registered_at: 2026-11-29T23:03:56Z
origin_task: current cumulative task, MCP-SERIALIZATION-MEDIUM-002R
classified_at: 2026-11-29T23:03:56Z
---

## Summary

FastMCP can expose framework diagnostics when an unexpected unsupported object
reaches its post-return serializer after the Harpia tool boundary.

## Why it matters

Normal typed `decide_stack` results serialize correctly, but malformed internal
result shapes can produce framework-specific error details instead of a stable
sanitized MCP error. This weakens the error-boundary contract on a sensitive
protocol surface.

## How to approach

Define an approved protocol-safe result boundary that validates or converts
every returned value before FastMCP's final serialization. Add adversarial
in-memory MCP tests for unsupported nested objects and verify that no
framework diagnostics or sensitive values are exposed.

## Closure criteria

- All `decide_stack` return paths are JSON-safe before the framework serializer.
- Unsupported internal result values produce a stable sanitized MCP error.
- Focused adversarial tests pass.
- Full regression verification passes.
- A security-reviewer and mcp-protocol-reviewer re-review the correction.

## Do not do now

- Do not add MCP tools.
- Do not broaden result semantics or invent stack compatibility behavior.
- Do not change the Ollaya, catalog, or scaffolding contracts.

## History

- 2026-11-29T23:03:56Z — Registered from the final Stage 4 Medium residual;
  correction was not included in the single authorized automatic cycle.
