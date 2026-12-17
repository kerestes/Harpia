# CLI and MCP adapter evolution — temporary design record

Temporary context document for the `cli-mcp-adapter-evolution` trail. It
lives only on `dev/cli-mcp-adapter-evolution` while the trail is active.
At trail closure (card 010) its durable facts transfer to
`architecture.md`, `modules.md`, `current_state.md`, and `decisions.md`,
and this document plus its index catalog entry are deleted. It is the
card 001 design-discussion deliverable and does not authorize
implementation by itself.

Owner: operator/architect (design discussion, 2026-12-13).

## Settled direction

- One serial trail evolves both adapters: mechanical move-only
  decomposition first, one card per adapter (002 CLI, 003 MCP), then
  structural domain grouping, one card per adapter (004 CLI, 005 MCP),
  then single-capability payload cards (006 models, 007 diagnostics,
  008 help/parity, 009 dev-setup resilience), closure and a single
  merge to `main` at card 010. Every numbered card is a real executable
  task with one responsibility; there are no cancelled or absorbed
  placeholder cards. Preservation inventories are written inside the
  decomposition/grouping card they protect.
- Typer stays the CLI parser and the typed engine request boundary stays
  unchanged. The Emporio_cli hand-written parser, YAML command manifest,
  string-argv handler protocol, and dual grammar are not adopted; its
  thin-entrypoint pipeline, one-handler-per-route shape, and declared
  confirmation/write policies inform the layout.
- Composition roots stay at `harpia.adapters.cli.app:main` and
  `harpia.adapters.mcp.server:main` for the whole trail because managed
  launchers embed those strings. Internal import paths may break freely
  on the trail branch (no retrocompatibility inside the trail).
- Adapters remain thin: terminal translation and presentation in the
  adapters, behavior in engine requests/use cases.

## Target layout conventions

- Domain grouping mirrors engine use-case domains in both adapters:
  project lifecycle, diagnostics/models, identity/reconciliation, tasks,
  findings, catalog/decision, skills, worktree, install lifecycle.
  Borderline placements recorded here: `status`/`doctor`/`models` under
  diagnostics/models; `init`/`dev setup` under project lifecycle;
  `reconcile` under identity/reconciliation.
- CLI: Typer apps are created by the `app.py` composition root; domain
  command modules expose registration functions called deterministically
  by the composition root (card 004); interactions and presenters
  colocate with their domain.
- MCP: a runtime module owns the shared `FastMCP` instance and
  middleware; domain modules expose registration functions receiving
  that instance, called in recorded order by `server.py` (card 005);
  schemas and translators colocate with their domain.
- Facades: `app.py`, `server.py`, and `translator.py` re-export moved
  names through the mechanical cards (002–003). The grouping cards
  (004–005) migrate tests/internal imports to owning modules and remove
  dead re-exports on their own side. Only composition-root entrypoints
  remain permanent.

## Adapter module size budget (explicit rule)

Rule: modules under `src/harpia/adapters/cli/**` and
`src/harpia/adapters/mcp/**` target at most **450 lines** after card 005.
The budget is scoped to those two adapter trees. A module above the
target is allowed only as a recorded exception in the table below, with
a reason and an expiry or owning card. Card 004 has added the CLI layout
inventory test (`tests/test_cli_layout.py`), which asserts every module
under `src/harpia/adapters/cli/**` is at most 450 physical lines with an
empty recorded exception set, so no CLI module has a size exception; the
largest CLI module at this verification is
`commands/project_lifecycle/interactions.py` at 273 physical lines.
Card 005 added the MCP counterpart (`tests/test_mcp_layout.py`), which
asserts every module under `src/harpia/adapters/mcp/**` is at most 450
physical lines with an empty recorded exception set; the largest MCP
module at this verification is `task_finalization.py` at 439 physical
lines. The budget is now enforced by test on both adapter trees, not by
convention alone.

Verified inventory (2026-12-13, before decomposition):

In scope, subject to decomposition (not exceptions):

| File | Lines | Disposition |
|---|---|---|
| `adapters/mcp/server.py` | 1,249 | Decompose (003), group (005) |
| `adapters/mcp/translator.py` | 1,017 | Decompose (003), group (005) |
| `adapters/cli/app.py` | 750 | Decompose (002), group (004) |

Recorded interim exceptions (expired at card 005; resolved, none remain):

| Module (interim shape) | Expected size | Reason | Expiry |
|---|---|---|---|
| `adapters/mcp/server.py` after schema extraction | ~612 | Tools stay registered centrally until domain registration exists | Card 005 |
| `adapters/mcp/translator.py` after findings extraction | ~737 | Remaining translators colocate by domain only in 005 | Card 005 |
| `adapters/mcp/schemas.py` central module | ~595 | Interim home for all output schemas before colocation | Card 005 |

All three interim exceptions expired at card 005 and are resolved: the
MCP adapter is flat domain modules (`status_catalog`, `implement_stack`,
`worktree`, `task_authoring`, `findings` with `findings_schemas`,
`task_finalization`, `skills`) registering deterministically from the
`server.py` composition root (`__all__` is `main`, `mcp`) over the shared
`runtime.py` instance, middleware, and dispatch helpers;
`findings_translator.py` absorbs `review_findings_payload`, `contracts.py`
is unchanged, and the central `schemas.py`/`translator.py` are deleted.
The `harpia.adapters.mcp.server:main` entrypoint is unchanged and the
15-tool inventory (names, order, explicit output schemas) was preserved at
card 005. The integrated tree adds `skill_binding` after `skills` and
the ordered inventory now contains 17 tools, including `list_skills` and
`bind_skills`. No MCP module has a size exception after card 005. Any new
exception must be added to this table with reason and expiry before the
card that creates it is promoted, and the layout inventory tests must
match this table.

Out of scope (budget does not apply; listed so the rule's scope is
explicit, verified 2026-12-13): `adapters/harness/opencode.py` (1,014)
and `harness/base.py` (487) belong to the harness-adapter tree, which
this trail does not cover. Large modules elsewhere in the codebase
(`install/installer.py` 1,437, `agents/materialization.py` 1,276,
`permissions/resolver.py` 943, `engine/use_cases/review_findings.py` 870,
`install/managed_session.py` 764, `tasks/review_report.py` 696,
`install/staging.py` 669, `tasks/promotion.py` 649,
`engine/use_cases/create_worktree.py` 649,
`engine/use_cases/initialize_project.py` 608,
`config/coordination_index.py` 571, `decider/jev_client.py` 466,
`install/updater.py` 459, `config/instance_reconciliation.py` 456) are
governed by responsibility-based review, not by this adapter budget.
Extending the budget to those trees would require a separate recorded
decision.

## Preservation inventories (explicit rule)

Cards 002–005 must prove no observable surface changed, using identity
inventories, not golden text:

- CLI: root/group/command `--help` succeeds, expected commands and
  option names are present, `--version` output is unchanged, and known
  exit codes (usage errors, `uninstall` without `--apply`) are unchanged.
- MCP: the registered tool names are exactly the pre-move set (15 at card 005)
  and each tool's declared output schema equals the pre-move schema
  object. Registration count and order are part of the inventory.
- Payload cards 006–009 extend these inventories only for their recorded
  deltas; weakening an inventory to make a move pass is not permitted.

## Transferred decisions (decided at the owning card, not here)

- Exact module/file names within the recorded taxonomy and any size
  exceptions beyond the table above (cards 002–005).
- Card 006 decided that new set operations accept one or two models,
  existing three-preference global configurations remain valid with the
  first two used by reviewer-pair consumers, local changes do not
  rematerialize native files, and decider configuration stays read-only.
  The operator authorized promotion with residual limitations recorded in
  `decisions.md`; those limitations are not corrected.
- Whether `dev setup --repair` deletes listed orphaned retired-agent
  files or only reports them (card 009).
- Whether `worktree` becomes a `create/list` subgroup in this trail
  (placement decided in card 004; payload is out of scope).
- pt-BR/fr documentation synchronization batching at closure (card 010).

## Governance record

- This document is the deliverable of card 001, resolved by operator
  design discussion on 2026-12-13. The operator agreed to the recorded
  recommendations for the general architecture questions and deferred
  the transferred decisions above to their owning cards.
- Skipped stages for card 001: dev cycle, implementation, delegation,
  independent review, optional gates, and application verification.
  Structural verification only.
