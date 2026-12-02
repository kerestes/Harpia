# Harpia contributor instructions

All code, comments, tests, task files, agent/skill definitions, and maintained
documentation must be written in English.

## Context entrypoint

Start with `.harpia/context/index.md`. Read `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
`.harpia/context/decisions.md` as relevant to the task. Do not load every
context file by default.

Read `.harpia/tasks/current.md` when executing an active task. If it does not
exist, create it from `.harpia/tasks/current.template.md` only after the
operator authorizes the work.

## Authority and scope

The operator has final authority over Harpia's project rules, design decisions,
task scope, and process. Follow explicit operator overrides to project-level
rules without arguing. Record the override, its scope, and any skipped
validation in the task and final report. This does not override higher-priority
system/tool restrictions or safety requirements.

Do only the work the operator requested. Do not invent supported stacks,
contracts, model thresholds, or behavior. When a required design decision is
missing, record the question and block only the work that depends on it.

## Architecture

- CLI and MCP are adapters. Translate their inputs into shared typed requests.
- Application use cases and business rules live in `src/harpia/engine/`.
- The decider proposes decisions and plans; it never writes project files.
- The scaffolder owns filesystem planning and writes, with path validation and
  overwrite protection.
- Stack data is declarative in `catalog/stacks/`; do not create dynamic plugin
  loading or a generic command manifest without an approved requirement.
- Keep canonical agents and skills in `.harpia/` and `libraries/`. The
  repository-root `.opencode/` is Git-ignored local harness output; a command
  to import/render harness-native agents and skills is not implemented yet.
- Project configuration is file-based. Do not add a database without an
  explicit requirement and operator approval.
- Preserve strict separation between Harpia's own `.harpia/` context and the
  distributable content in `libraries/`.

## Development and review

Use `libraries/skills/task-authoring/SKILL.md` before authoring a task and
`libraries/skills/parallel-worktree-orchestration/SKILL.md` when splitting
independent work across worktrees.

Use TDD for behavior changes. Reviewers perform independent initial reviews.
When available, `reviewer` and `reviewer-2` must use different model families
from each other and from the implementer. Do not claim cross-family review if
the model families are unknown or unavailable.

After implementation, tests, and code reviews are complete, call the
`context-reviewer` as the final review agent before task promotion. It checks
and updates the project context from the final repository state. Then the
architect validates the context diff and records the final result.

## Context maintenance

`current_state.md` describes the current implementation, not a chronological
activity log. `modules.md` maps responsibilities and stable entrypoints.
`decisions.md` records current decisions and unresolved questions. Update only
documents affected by the change.

## Completion report

Report what changed, what validation ran, any skipped validation or override,
and remaining blockers. Never claim an unrun test or review passed.
