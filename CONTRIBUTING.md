# Contributing to Harpia

Contributions to Harpia are governed by the Harpia task protocol. A working
Harpia installation is required: pull requests are accepted only when they
reference a Harpia task that was signed and promoted in a contributor
checkout.

## Setup

Install the managed runtime and prepare your checkout:

    ./install.sh --dry-run
    ./install.sh --apply
    harpia dev setup

`harpia dev setup` materializes the curated contributor agent profile and
its skills for the harness configured in your global configuration, and
writes this checkout's local instance identity. That identity is local
state: it is gitignored and must never enter a pull request.

Prerequisites: Linux, Python 3.11–3.15, one supported harness (OpenCode,
Codex, or Claude Code).

## Ground rules

- All content in English: code, comments, tests, tasks, context, commits.
- One task per change. The diff must match the task's declared scope and
  permitted files.
- Never change a confirmed decision silently. If your change requires an
  entry in `.harpia/context/decisions.md` to change, declare it in the pull
  request as a proposed decision change.
- No secrets, real credentials, or live provider calls. Tests use mocked or
  injected transports.

## The cycle

You do not run the cycle by hand. The contributor profile materialized by
`harpia dev setup` includes the agents that operate it: open a session in
your harness with the architect agent and describe the change you want to
contribute. The architect signs the task, selects the gates, delegates the
implementation, runs the independent reviews, and drives the cycle through
to promotion, pausing wherever an operator decision is required from you:
authorizing the task, choosing gates when the selection asks you to, and
disposing of the review findings at the end.

Only a promoted task produces the archived task file and findings bundle
that the pull request must reference.

## The pull request

- Branch: `task/<task-id>`, one task per branch.
- Must contain: the scoped code and test changes; the archived task at
  `.harpia/tasks/past/<date>-<task_id>.md`; the findings bundle at
  `.harpia/tasks/past/findings/<task_id>/`; and the `.harpia/context/**`
  updates from your final context review.
- Must not contain local state: `.harpia/project.yml`,
  `.harpia/tasks/current.md`, `.harpia/tasks/future/*`, or harness
  materialization directories.
- Fill in the pull request template. Everything else — status, scope,
  permitted files, verification, findings, disposition — is already recorded
  in the task signature and archive; the template does not repeat it.

## What the maintainer verifies before merge

The task record you submit is imported evidence produced by your local
instance; it cannot be verified against the maintainer's instance. Before
merge, the maintainer validates the task header and promoted status, checks
the diff against the declared scope, reviews decision and context changes,
re-runs the complete repository test suite on the merge candidate, and
records the disposition. Pull request evidence never substitutes for that
suite run.

## Questions

Open a GitHub issue before starting work.
