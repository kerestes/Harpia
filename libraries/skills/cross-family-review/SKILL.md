---
name: cross-family-review
description: Coordinates independent read-only reviews across genuinely distinct available model families when the task explicitly selects review diversity.
---

# Cross-family review

Use this skill only when an active task requests cross-family review and the available model families can be identified.

## Procedure

1. Read the task's reviewer selection, isolation requirements, model availability, and review contract.
2. Confirm that each selected reviewer has a known, distinct model family from the implementer and the other reviewer. Do not infer diversity from names.
3. Run independent reviews against the same approved diff and criteria without passing one review's findings to another before it completes.
4. Compare reports only after both initial reviews are complete, preserving disagreements and shared evidence.
5. Report whether diversity was achieved, unavailable, or skipped by authorization.

## Stop conditions

- Stop the diversity claim when families are unknown, unavailable, or not distinct.
- Stop if reviewer isolation is broken or a reviewer lacks read-only authority.
- Stop rather than substituting a model, changing scope, or presenting a single-family review as cross-family.

## Evidence and handoff

Hand off isolated reviewer reports, model-family evidence or its absence, comparison notes, unresolved disagreements, and exact commands or review inputs used.
