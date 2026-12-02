# Harpia repository tasks

- `current.md` is local active work for this checkout or worktree.
- `current.template.md` is the task-authoring template.
- `future/` is local planning and is not automatically loaded.
- `backlog/` contains shared proposals and does not authorize implementation.
- `past/` contains immutable task records, including promoted and deprecated
  tasks.

## Canonical task lifecycle

The architect first proposes a plan without creating `current.md`. Only the
exact operator phrase `Proceed with the canonical cycle` authorizes loading
`task-authoring`, creating the task, and delegating implementation.

After implementation, the architect verifies the current repository and
launches the selected review pair and optional gates. Initial review reports
remain independent. Findings use Informational, Low, Medium, High, or Critical
severity and are consolidated by the architect in descending severity order.

The operator decides whether to approve, approve with accepted residual
findings, or request correction. A corrective decision deprecates the original
task and creates a new task containing only the accepted findings and its
correction scope. The original task is not rewritten.

## Git authority

Only the architect may manage Git state, including creating or removing
branches/worktrees, moving worktrees, merging, rebasing, resetting, fetching,
pulling, tagging, and other integration operations. `git commit` and `git push`
require explicit operator confirmation when requested by the architect. All
other agents have read-only Git access for status, diff, log, show, blame,
revision, listing, ignore, branch-listing, and worktree-listing commands.

For parallel work, the parent task defines each child task and its isolated
worktree. The active task file in each worktree is derived from that child
definition.
