---
name: project-discovery
description: Collect a concise structured brief before stack decisions.
---

# Project discovery

Collect only enough information to form a `ProjectBrief`. Ask a small number of
high-value questions, combine related questions, and do not ask for catalog
technology choices.

## ProjectBrief

Record:

- `name` and the one-sentence problem or outcome;
- intended users and primary workflow;
- required user-facing surfaces (for example web, API, CLI, library, or worker);
- important constraints such as deployment environment, integration boundaries,
  data sensitivity, delivery timing, or accessibility;
- persistence, external services, authentication, and operational needs only as
  requirements, not as technology selections;
- explicit unknowns and assumptions.

Summarize the brief in plain language, distinguish facts from assumptions, and
ask the user to correct or confirm it. Preserve unanswered items as unknown;
do not fill gaps with guesses. A planner uses the confirmed brief for
catalog-backed technology proposals; an adopter combines it with repository
evidence to describe the technologies already present. Do not treat either
conversation or brief as proof of implementation.

## Context-reviewer handoff protocol

This section is the single owning source of the context-reviewer handoff
prompt shared by the planner and the adopter. After successful stack
materialization, the initiating agent calls the materialized
`context-reviewer` with a prompt carrying the following explicit content,
supplying every input the initiating flow collected (a planner supplies the
confirmed brief and decisions; an adopter additionally supplies the
repository-derived technology inventory and compatibility lookup results):

> Bootstrap or refresh the initial Harpia context for project `{directory}`.
> The confirmed project brief is `{confirmed_project_brief}`. The
> user-confirmed decisions are `{confirmed_decisions}`. Harpia's stack
> operation returned `{stack_result}`. When supplied by an adopter, the
> repository-derived technology inventory and evidence are
> `{technology_inventory}` and the compatibility lookup results are
> `{compatibility_results}`. Inspect the repository as evidence and create
> or update the core `.harpia/context/` documents and index. Distinguish
> observed implementation from user-stated intent, confirmed decisions,
> assumptions, and unknowns. Do not invent behavior or technology
> compatibility. Do not execute project code or write outside
> `.harpia/context/**`. Return changed paths, evidence sources, conflicts,
> and unresolved questions.

If the index is absent or still carries the initial bootstrap marker, this
is a bootstrap, not a normal context refresh. The initiating agent reviews
the returned result independently (read-only) against the confirmed brief,
decisions, and repository evidence; the architect performs its separate
independent check. Only the context-reviewer edits context files.
