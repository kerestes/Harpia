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

### Test ownership and suite evidence

- The implementer runs only the exact task-perimeter tests assigned in the
  active task, including focused TDD tests. The implementer does not run the
  complete repository suite.
- After those perimeter tests pass, the architect runs the task-declared
  complete suite once as a hard gate, before reviewer/gate launch. The architect
  records the command and result in the task. A failure blocks review and
  promotion until an authorized correction is complete and the architect reruns
  the suite on the corrected tree.
- Reviewers and gates do not rerun repository test suites unless the architect
  explicitly authorizes a specific command and records the reason in the task.
  They may run task-specific custom tests in isolated
  `/tmp/opencode/<task-id>/` workspaces without modifying the repository.
- Once the architect's suite passes, application/test files are frozen for the
  remaining review and context handoff. Any later authorized change to those
  files invalidates the suite evidence and returns suite verification to the
  architect. Context-reviewer may edit only `.harpia/context/**` and does not
  rerun the suite.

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
