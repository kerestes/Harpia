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
