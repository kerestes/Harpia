# Architecture

## Initial

The project control plane is file-based. Structured project metadata belongs in
`.harpia/project.yml`; factual human-readable context belongs in `.harpia/context/`;
work records belong in `.harpia/tasks/`.

## Implemented

`harpia init` validates the target, creates the initial control-plane files, and
preserves existing approved starter files and supported harness directories. The
initial context and task documents are static templates.

## Planned

The application architecture, runtime boundaries, external interfaces, and
stack-specific structure will be documented here after they are selected and
verified.

## Unresolved

No stack or application architecture has been established by initialization.
Do not describe recommendations as implemented behavior.
