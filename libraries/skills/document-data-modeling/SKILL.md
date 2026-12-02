---
name: document-data-modeling
description: Models approved document-oriented data shape, ownership, and consistency without selecting a database product.
---

# Document data modeling

Use this skill only for the active task and approved contract. Choose document boundaries from access and ownership patterns, state embedding/reference tradeoffs, validation, indexes as approved, and consistency limits.

## Procedure

1. Read the active task, approved contracts, relevant architecture, repository policy, and actual project conventions before planning a change.
2. Identify the adapter, typed request, use case, domain rule, persistence or external-effect boundary, and test owner. Preserve dependency direction and keep gates separate from implementation authority.
3. Implement or review only the approved behavior. Require an approved contract before adding an endpoint, schema, migration, queue, retry, permission, or external effect. Inspect actual manifests, lockfiles, runtime configuration, and test scripts when the technology makes them relevant; never invent versions or commands.
4. Use deterministic fixtures and tests. Cover expected failures, invalid input, side effects, repeatability, recovery, and boundary translation appropriate to this skill.
5. Report limitations and unverified external behavior rather than replacing missing evidence with assumptions.

## Stop conditions

- Stop when an approved contract, architecture boundary, data owner, security decision, or task whitelist is missing or contradictory.
- Stop before an unapproved endpoint, schema, migration, queue, retry, permission, dependency, or external side effect.
- Stop when a test cannot distinguish the intended behavior from fixture or environment behavior, or when side effects cannot be inspected safely.

## Evidence and handoff

Report the approved contract and boundary map, changed files, deterministic test commands and exit codes, expected failures and side-effect checks, limitations, and severity-ordered deviations. A gate hands off findings; it does not authorize implementation.
