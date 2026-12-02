# Decisions

## Approved initial decisions

- Use `.harpia/project.yml` as the source of structured project metadata.
- Keep factual context in concise, domain-focused Markdown documents.
- Keep task records under `.harpia/tasks/`; future and backlog records do not
authorize implementation.
- Generate only the canonical root `AGENTS.md` when it is absent.
- Write maintained project instructions and technical context in English.

## Implemented

The bootstrap applies these decisions by creating the local metadata, context,
task structure, and missing canonical `AGENTS.md` without creating
`.harpia/tasks/current.md`.

## Planned

Future architecture, stack, dependency, and integration decisions require
explicit project approval and verification before they are recorded as facts.

## Unresolved

The project stack, application architecture, external interfaces, and optional
domain contracts have not been decided by initialization.
