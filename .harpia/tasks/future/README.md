# Future tasks

This directory holds planning-only drafts of not-yet-approved work. This file
instructs agents on how to author cards here. It is not a traceability log and
must not accumulate development-flow history; task history belongs to
`.harpia/tasks/past/`.

## Authority

- Cards here do not authorize implementation, delegation, review, gate
  selection, promotion, or any change to `.harpia/tasks/current.md`.
- Only the architect starts a canonical cycle and calls `sign_task`. Future
  cards stay unsigned (`task_id: <PENDING sign_task>`, `status: future`) until
  the operator authorizes promotion.
- Do not delete or rewrite completed cards without an explicit operator
  decision.

## Authoring a card

1. One file per card: `NNN-short-name.md` in this directory, or a named
   subdirectory for a dependent sequence.
2. Start with the signature-metadata YAML block defined by the
   `task-authoring` skill, using `status: future` and
   `task_id: <PENDING sign_task>`. Never send a card body to `sign_task`.
3. Body sections, in order: Status and authorization; Objective; Context and
   approved decisions; Scope and non-goals (Included/Excluded); Permitted
   files; Acceptance criteria; Verification; Optional gate selection; Agents,
   reviewers, and context; Worktree plan; Risks and open decisions; Completion
   evidence; Deviation report and operator disposition.
4. Record the operator decision that requests the card, its date, and every
   decision that governs the card's scope. Keep open choices explicit; never
   resolve them silently.
5. One observable objective per card. Split work whose decisions or file
   ownership are still shared.
6. Acceptance criteria must be observable and testable; Verification lists
   exact commands.
7. All card content is written in English.
