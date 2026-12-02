---
name: project-governance
description: Binds implementation to approved context, operator decisions, active-task scope, and explicit stop conditions when project work is planned or changed.
---

# Project governance

Use this skill when a change crosses project rules, context, task scope, permissions, architecture, or operator authority.

## Procedure

1. Read root instructions, the context index, only relevant context documents, and the active task.
2. Translate operator decisions into explicit constraints. Check task status, authorization, conflicts, open decisions, permitted files, and required gates before planning work.
3. Separate decision and planning from filesystem effects. Keep CLI/MCP translation, engine use cases, deciders, and scaffolding in their declared boundaries.
4. Implement only the approved objective. Ask for a decision when a requirement is absent; do not make a substitute decision.
5. Verify the changed contract with focused checks and report what was actually observed.

## Stop conditions

- Stop on missing or conflicting authorization, context, task, contract, or whitelist.
- Stop when a requested change would broaden permissions, add a stack, alter an adapter contract, or cross an unapproved boundary.
- Stop if an operator override or skipped validation is not recorded.

## Evidence and handoff

Provide changed paths, governing decisions, exact commands and exit codes, unresolved questions, skipped checks, limitations, and severity-ordered deviations. Hand off only an approved, bounded plan or verified changeset.
