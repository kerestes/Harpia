---
name: review-contract
description: Performs an independent read-only review when an approved changeset needs contract, scope, evidence, and risk assessment.
---

# Review contract

Use this skill for an independent review of implementation, governance content, tests, or an integration handoff.

## Procedure

1. Read the active task, relevant context, permitted files, acceptance criteria, and the final diff without relying on another review.
2. Trace each acceptance criterion to implementation evidence and inspect boundaries, failure paths, tests, and unintended scope.
3. Classify findings by Critical, High, Medium, Low, or Informational severity. Distinguish verified defects, limitations, and questions.
4. Do not change files. Request clarification when the task or contract is contradictory rather than silently accepting a guess.
5. Produce a concise independent report for the architect and preserve the review's evidence boundary.

## Stop conditions

- Stop and report a governance blocker when authorization, task scope, or a required contract is missing.
- Stop calling a finding resolved when no post-change evidence supports it.
- Stop if the review would require implementation authority or filesystem writes.

## Evidence and handoff

Each finding includes source, path and location, criterion, evidence, cause, impact, severity, and possible disposition. State checks run, checks unavailable, and residual limitations.
