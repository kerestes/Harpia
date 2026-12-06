---
type: backlog
id: BACKLOG-INSTALL-RETIRED-HEALTH-CODE
status: open
priority: P3
registered_at: 2026-12-06T00:48:28Z
origin_task: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002
classified_at: 2026-12-06T00:48:28Z
---

## Summary

Review and possibly remove installer-side runtime-health remnants that have no
production caller: `verify_managed_runtime`, the unused `runtime_check`
parameter, and the no-op `_verify_selected_harness` compatibility placeholder.

## Why it matters

The retired code can confuse future maintenance about whether installer
execution is expected to launch the managed MCP server or perform a harness
health check. The implementation is currently outside the installation call
path, so this is a maintenance concern rather than a current installation
failure.

## How to approach

Confirm the production call graph and the intended public adapter API before
editing. If the code is confirmed unnecessary, remove the installer-side
functions, the unused parameter, obsolete tests and monkeypatches, and stale
comments together. Preserve adapter-level `verify_health` APIs unless a
separate contract decision authorizes their removal.

## Closure criteria

- The operator has confirmed the intended removal scope.
- No production installer path references the retired runtime-health code.
- Focused installer and harness tests pass after cleanup.
- The full test suite, Ruff, Mypy, and `git diff --check` pass.
- The task records the final disposition and any retained adapter API.

## Do not do now

- Do not launch the MCP server as an installer health test.
- Do not call `opencode api mcp.list`.
- Do not remove adapter-level `verify_health` solely because the installer no
  longer calls it.
- Do not modify the managed-environment fix, protocol pinning, or unrelated
  harness behavior.
- Do not treat this backlog card as implementation authorization.

## History

- 2026-12-06T00:48:28Z — Registered from the F-04 inherited-residue review
  observation in `HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002`. The operator
  requested the exact locations and deferred cleanup until a later explicit
  action followed by test verification.
