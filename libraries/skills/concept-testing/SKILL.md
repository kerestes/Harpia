---
name: concept-testing
description: Runs a bounded read-only experiment when an approved task needs to test an uncertain concept without treating the result as production approval.
---

# Concept testing

Use this skill for an explicitly authorized single-hypothesis feasibility
experiment with bounded artifacts, inputs, and cleanup. Comparing competing
alternatives under common criteria is solution exploration, not concept
testing.

## Procedure

1. Read the active task, experiment scope, context, repository policy, and allowed artifact or temporary-workspace boundaries.
2. State the hypothesis, observable success and failure conditions, inputs, environment assumptions, and the exact non-production boundary.
3. Use deterministic fixtures and the smallest experiment. Keep generated artifacts in the approved location and avoid production files or external side effects.
4. Record raw observations, command results, limitations, and whether the hypothesis was supported, rejected, or unresolved.
5. Hand the result back as evidence or a future decision; do not silently convert it into implementation approval.

## Stop conditions

- Stop when the experiment lacks an authorized scope, artifact location, or cleanup boundary.
- Stop when it would mutate production files, require unapproved credentials, or call an unapproved external system.
- Stop when evidence cannot distinguish the hypothesis from an unrelated result.

## Evidence and handoff

Report hypothesis, setup, exact commands, artifacts, observations, exit codes, limitations, cleanup, and a non-authorizing conclusion. Identify any decision required before implementation.
