# Project agent instructions

Harpia generated this file as the canonical project instruction entrypoint.
Read `.harpia/context/index.md` first, then only the context relevant to the
task. Register new context documents in that index.

## Project workflow

- Read `.harpia/tasks/current.md` when an active task exists.
- Do not treat `.harpia/tasks/future/` or `.harpia/tasks/backlog/` as
  authorization to implement work.
- Keep changes within the active task's scope and permitted files.
- Keep structured metadata in `.harpia/project.yml`, factual context in
  `.harpia/context/`, and task records in `.harpia/tasks/`.
- Preserve existing user-owned instruction files and approved starter content.

## Authority and language

The operator has final authority over project rules, design, scope, and process.
Record explicit overrides and skipped validation. Higher-priority system and
safety requirements still apply.

Write maintained project code, tests, tasks, agents, skills, and context in
English. This rule does not require translating user-facing product content.

Harness-specific configuration is managed separately from this harness-neutral
project context.
