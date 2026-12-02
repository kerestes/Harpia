---
name: client-rendered
description: Client Rendered implementation guidance that inspects the actual project contract, configuration, testing, and technology-specific failure boundaries.
---

# Client Rendered

This technology definition is advisory and is selected only by an approved technology plan. It does not grant permission, select a dependency, or invent a project contract.

## Procedure

1. Read the active task, approved architecture, and project conventions. Inspect actual manifests, lockfiles, runtime configuration, and test scripts before making technology-specific assumptions.
2. Inspect the selected client-rendering technology, manifests, lockfiles, browser/runtime configuration, and test scripts. Verify hydration-free client state ownership, navigation, loading/error states, and API failure handling from actual project evidence.
3. Keep the technology boundary compatible with the approved architecture. Separate adapter, application, domain, rendering, and persistence responsibilities as applicable; do not copy external setup or assume a framework that the project has not selected.
4. Implement the smallest approved change, then run the repository's existing deterministic testing and failure-handling procedure. Add no project-specific command, version, budget, threshold, permission, or dependency unless approved.
5. Report what the technology evidence supports and what remains unverified. This definition is advisory and non-authorizing.

## Stop conditions

- Stop when manifests, lockfiles, runtime configuration, test scripts, or the approved technology contract are missing or contradictory for the decision at hand.
- Stop when the requested behavior needs an unapproved version, dependency, framework, migration, permission, external effect, or architecture change.
- Stop when a failure cannot be reproduced or a side effect cannot be inspected safely.

## Evidence and handoff

Report inspected files and relevant lines, technology-specific design choices, deterministic test and failure commands with exit codes, side-effect checks, limitations, and unresolved contract questions. Hand off implementation decisions to the owning role; this advisory skill never authorizes them.
