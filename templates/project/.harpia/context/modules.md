# Module map

## Initial

| Path | Responsibility | Status |
|---|---|---|
| `.harpia/project.yml` | Structured project metadata | Implemented by initialization |
| `.harpia/context/` | Domain-focused factual project context | Implemented by initialization |
| `.harpia/tasks/` | Active, planned, backlog, and completed task records | Initial structure |
| `AGENTS.md` | Canonical project instruction entrypoint | Implemented by initialization when absent |

## Implemented

`harpia init` materializes the control-plane paths above and does not create an
active task file.

## Planned

Add application folders and stable entrypoints here only after the project stack
and responsibilities are selected and verified.

## Unresolved

No application module map exists yet. The control-plane paths above do not
claim ownership of future application code.
