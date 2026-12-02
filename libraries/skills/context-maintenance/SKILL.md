---
name: context-maintenance
description: Reconciles maintained project context with verified final implementation state after an approved change or review handoff.
---

# Context maintenance

Use this skill after implementation and verification when current state, architecture, module ownership, or decisions may have changed.

## Procedure

1. Read the context index and identify the owning core document; load only documents affected by the verified change.
2. Compare the final repository state, tests, task evidence, and existing context. Separate stable facts, approved decisions, and unresolved questions.
3. Replace stale current-state facts instead of adding a chronology. Update module ownership or architecture only when verified responsibility changed.
4. Keep optional context documents uncreated unless the catalog condition and explicit operator confirmation are satisfied.
5. Review the context diff for factual scope, concise wording, English content, and no unsupported claims.

## Stop conditions

- Stop when the final implementation or decision is not verified.
- Stop when ownership is ambiguous or a new optional context document lacks explicit confirmation.
- Stop rather than recording task history, assumptions, or residuals as resolved facts.

## Evidence and handoff

Report the source evidence, document ownership, exact context paths changed, unresolved questions, and the final context diff for architect validation.
