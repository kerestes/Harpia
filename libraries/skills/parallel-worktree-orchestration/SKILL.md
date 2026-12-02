---
name: parallel-worktree-orchestration
description: Plans isolated parallel worktrees when approved tasks have independent ownership, integration order, and verification boundaries.
---

# Parallel worktree orchestration

Use this skill when an authorized parent task may be split into independent child tasks.

## Procedure

1. Read the parent task, permitted files, dependencies, acceptance criteria, and integration constraints.
2. Split only genuinely independent objectives. Give each child a complete bounded objective, exclusive file ownership, stop conditions, and focused verification.
3. State worktree and branch ownership, parent/child dependencies, integration order, conflict handling, and who performs final verification.
4. Create or request worktree operations only through the governing orchestrator; do not edit another worktree.
5. Integrate in the declared order, inspect the combined diff, and re-run checks affected by integration.

## Stop conditions

- Stop splitting when files, decisions, tests, or ordering overlap enough to make isolation unsafe.
- Stop when a child would broaden the parent whitelist or depend on an unmade decision.
- Stop rather than committing, pushing, deleting branches, or silently resolving conflicts outside authority.

## Evidence and handoff

Report the ownership matrix, dependencies, worktree operations, child results, integration conflicts, combined checks, and any task that must remain serial.
