---
type: backlog
id: BACKLOG-MCP-DECISION-RESOURCE-BUDGET
status: blocked
priority: P2
registered_at: 2026-11-29T23:03:56Z
origin_task: current cumulative task, SECURITY-INPUT-MEDIUM-008
classified_at: 2026-11-29T23:03:56Z
---

## Summary

The MCP `decide_stack` request has no approved limit for project-description
size, accumulated decision state, or total Ollaya decision calls.

## Why it matters

The description and structured prior state are sent repeatedly while scoring
multiple candidates. An oversized request can amplify memory use, network
traffic, latency, and Ollaya resource consumption.

## How to approach

First approve the resource contract: maximum description size, maximum state
size, and deterministic decision-call budget. Then enforce those limits at the
MCP/engine boundary with stable errors, accounting for the catalog-driven
number of candidate evaluations. Add focused abuse and boundary tests and
review the limits against supported project workflows.

## Closure criteria

- The operator-approved size and call-budget contract is recorded.
- MCP and engine boundaries enforce the contract deterministically.
- Boundary, abuse, and regression tests pass.
- Security, QA-regression, and MCP-protocol reviews approve the change.

## Do not do now

- Do not invent numeric thresholds.
- Do not silently truncate project descriptions or Ollaya state.
- Do not change catalog technology scope or decision semantics before the
  resource contract is approved.

## History

- 2026-11-29T23:03:56Z — Registered as a blocked Medium residual from the
  final Stage 4 review; implementation awaits an approved resource contract.
