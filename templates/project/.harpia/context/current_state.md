# Current state

Initialization created the project's local control plane:

- `.harpia/project.yml` stores structured project metadata.
- The five core context documents are present in `.harpia/context/`.
- The task bootstrap is present in `.harpia/tasks/`; no active `current.md` was
  created.
- Optional domain documents are not created until the project has verified
  information for that domain.

This file is starter content, not an audit of the repository. No stack,
application architecture, or domain implementation is established by
initialization alone. After project discovery or adoption, the
`context-reviewer` replaces this file with facts verified from repository
evidence. Existing approved starter files and supported harness folders remain
user-owned.
