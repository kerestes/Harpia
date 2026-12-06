# Architectural and operational backlog

This directory records points deliberately outside the scope of completed
tasks or not yet ready for promotion into an active task. Each file represents
one independent point. The backlog does not authorize implementation: before
work begins, a card must be promoted into an active task with scope, permitted
files, invariants, tests, gates, and acceptance criteria.

All backlog content is maintained in English.

## Priorities

- `P1`: resolve before relying on the behavior in recurring operation,
  releasing a sensitive surface, or depending on an integrity rule;
- `P2`: resolve when scale, automation, concurrency, dataset, or product
  evolution requires it;
- `P3`: ergonomics, observability, or maintenance improvement without immediate
  integrity impact.

Priority classifies risk and timing; it is not a numeric execution order. The
priority suffix in a filename is informational and must change if the
priority changes.

## Status

Allowed values are:

- `open`: awaiting decision, planning, or implementation;
- `analysis`: investigation or design in progress;
- `blocked`: depends on a decision, contract, or external infrastructure;
- `monitored`: no immediate action, but an explicit review condition exists;
- `resolved`: addressed with evidence recorded;
- `cancelled`: no longer required by explicit decision.

## Required card format

Every card must be self-contained and start with this front matter:

```yaml
type: backlog
id: UNIQUE-BACKLOG-ID
status: open
priority: P1|P2|P3
registered_at: YYYY-MM-DDTHH:MM:SSZ
origin_task: TASK-REFERENCE
classified_at: YYYY-MM-DDTHH:MM:SSZ
```

Registration rules:

- `registered_at` is permanent and records when the point entered the backlog;
- `origin_task` records the task, gate, or decision that revealed the point;
  multiple origins are comma-separated;
- `classified_at` records when the current priority was assigned;
- when priority or status changes, keep the original fields and add a History
  entry with the timestamp, reason, and new classification;
- each card must contain exactly the sections `Summary`, `Why it matters`,
  `How to approach`, `Closure criteria`, `Do not do now`, and `History`;
- filenames must not use execution-order numbers; a `P1`, `P2`, or `P3` suffix
  indicates only the current priority;
- never record secrets, credentials, tokens, personal data, or sensitive
  payloads;
- links must point to the individual card, never to an aggregate that hides
  multiple points;
- a `resolved` card remains for traceability and must not be selected as future
  work;
- when promoting a card, record the created task in History and keep the card
  as a reference until the task is complete.

## Cards

| File | ID | Priority | Status | Origin |
|---|---|---:|---|---|
| [mcp-uninstall-preserved-runtime-P1.md](mcp-uninstall-preserved-runtime-P1.md) | `BACKLOG-MCP-UNINSTALL-PRESERVED-RUNTIME` | P1 | cancelled | `HARPIA-CYCLE3-HIGH-001` |
| [install-retired-health-code-P3.md](install-retired-health-code-P3.md) | `BACKLOG-INSTALL-RETIRED-HEALTH-CODE` | P3 | open | `HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002` |

## Promotion conditions

A card may become a future or active task only when enough decisions exist to
implement it without inventing project behavior. The created task must:

1. reference the card ID;
2. preserve the original scope and record any expansion;
3. define the owning module, permitted files, and dependencies;
4. list invariants, unit tests, and integration tests when applicable;
5. identify required reviewers and optional gates according to impact;
6. update the card History with the promoted task.
