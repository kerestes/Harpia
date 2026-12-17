---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005
kind: standard
status: promoted
date: '2026-12-14'
module: mcp-adapter
objective: Reorganize the decomposed MCP adapter into lean flat domain modules with
  explicit deterministic registration from server.py, colocated schemas and translators,
  shared dispatch helpers in runtime.py, and dead interim facades removed, with tool
  names, order, inputs, output schemas, and payloads identical before and after and
  the 450-line adapter budget enforced by an MCP layout inventory test.
scope_summary: 'Lean structural MCP-only refactor per revised operator-approved proposal
  (2026-12-14; future cards 005-010 updated beforehand with explicit creation duties,
  no placeholders). Baseline MCP inventory before moves. Flat modules status_catalog,
  implement_stack, worktree, skills, task_authoring, findings with findings_schemas
  and retained findings_translator, task_finalization; runtime absorbs dispatch helpers;
  contracts unchanged; server root only registers in exact inventory order and deletes
  central schemas.py/translator.py; add tests/test_mcp_layout.py (450 lines, empty
  exceptions target). Pause after select_gates for operator confirmation of gates
  before delegating (operator override). Implementer backend-developer; reviewers
  reviewer/reviewer-2; optional gates per select_gates. Implementer perimeter: focused
  MCP tests per step. Architect gate: uv run pytest; uv run ruff check .; uv run mypy.'
keywords:
- card-005
- cli-mcp-adapter-evolution
- facade-removal
- layout-inventory
- lean-structural
- mcp-adapter
- refactor
- registration
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Lean MCP grouping delivered: flat domain modules registered from
  server.py in exact inventory order, dispatch helpers in runtime.py, central schemas/translator
  deleted, contracts unchanged. Operator-authorized direct correction removed server
  compat bindings and retargeted test seams. Accepted residuals: inventory test rename
  follow-up; seam-migration record amended and accepted. Reviews: 3 Low (incl. duplicate
  pair), 2 Informational; no Critical/High/Medium.'
verification_summary: 'Baseline 235 passed; implementer perimeter 210 passed. Architect:
  full suite 1455 passed (807s, pre-correction) and rerun after correction 1455 passed
  in 722.40s, exit 0; altered tests 195 passed; ruff and mypy clean both runs (mypy
  120 files). Inventory unchanged (15 tools/order); pre/post schema identity supported
  by verbatim/AST move evidence plus focused tests, not inventory alone. MCP layout
  test: all modules <=450 (max 439), empty exceptions.'
source_path: null
---

## Authorization

- Operator launch request (2026-12-14): first update the future cards
  (005-010 and the trail README in
  `.harpia/tasks/future/cli-mcp-adapter-evolution/`, gitignored local
  planning material) with the lean guideline — each future card
  explicitly creates the modules/classes/helpers its own commands need;
  no placeholder packages/modules and no speculative shared helpers —
  then launch this canonical cycle and pause after `select_gates` to
  present the gate result for operator confirmation or change before
  any implementation delegation.
- The future-card updates above were applied directly by the architect
  as an authorized governance-only edit (see Lifecycle events); they
  skipped the dev cycle for those documentation edits only. This task
  itself follows the full canonical cycle.
- Pause-after-`select_gates` is an explicit operator override for this
  launch: the gate-selection result is recorded below and presented
  for confirmation/change; no implementer delegation occurs before
  that confirmation, and no gate result is treated as launched.
- Source future card:
  `.harpia/tasks/future/cli-mcp-adapter-evolution/005-mcp-domain-grouping.md`
  (lean-revised 2026-12-14). Dependencies satisfied: card 004 promoted
  on `dev/cli-mcp-adapter-evolution`; card 001 layout decisions in
  `.harpia/context/cli_mcp_adapter_evolution.md`.
- Signing receipt: `sign_task` outcome `created`, coordination
  `registered`, header_sha256
  `856ce750779fe27f2c1be163b8b57fe3fc0d95eb066c675df3ec4929c73db450`
  (exact instance resolved from the repository directory).

## Objective and target layout

Lean structural refactor of the MCP adapter only; no behavior change.
Tool names, registration order, inputs, output schemas, and payloads
are identical before and after.

- `server.py`: composition root only — `mcp` instance from `runtime`,
  deterministic `register_*` calls in exact inventory order, and
  `main()`. `harpia.adapters.mcp.server:main` unchanged. Central schema
  constants and translator re-exports removed.
- `runtime.py` (existing shared module): shared `FastMCP` instance and
  validation middleware unchanged, plus `_decision_service` /
  `_dispatch_decision` moved verbatim (four real current callers:
  decide, select_gates, review_findings, search_past_tasks). No new
  `shared/` package.
- New flat domain modules under `src/harpia/adapters/mcp/`:
  - `status_catalog.py`: `harpia_status` (with `get_status`),
    `decide_stack`, `list_stack_catalog`, `check_stack_compatibility`;
    catalog/compatibility schemas; decide/compatibility/catalog
    translators including `_jsonable`.
  - `implement_stack.py`: `implement_stack` tool and translator.
  - `worktree.py`: `create_worktree`, its schema and translator.
  - `skills.py`: `search_skills`, `load_skill`, their schemas and
    translators.
  - `task_authoring.py`: `sign_task`, `select_gates`, translators.
  - `task_finalization.py`: `promote_task`, `search_past_tasks`, their
    schemas and translators.
  - `findings.py`: `harpia_review_findings`, `resolve_reviewer_models`,
    `resume_findings`, including the small resume/resolve translators.
  - `findings_schemas.py`: review/resume/resolve output schemas
    (~338 lines; separate only because findings as one module would
    exceed the budget). The review `anyOf` mode-branch block moves
    intact.
  - `findings_translator.py` (retained from card 003): absorbs
    `review_findings_payload` from `translator.py`.
- Registration order in the root (exact card-003 inventory):
  status/catalog/decision, stack implementation, worktree, task
  authoring, findings, task finalization, skills. Tasks use two
  registration functions because findings interleaves between
  sign/select and promote/search in the frozen order.
- Deleted after moves: `schemas.py`, `translator.py` (central interim
  modules). `contracts.py` unchanged and central.
- No new packages/directories, no placeholder modules for cards
  006-010, no new helper module. If a moved file measures over 450
  lines, only that file is split by kind, after measuring.
- `tests/test_mcp_layout.py` (new, mirroring card 004): every module
  under `adapters/mcp/**` within 450 physical lines, empty recorded
  exception set as target; interim exceptions in the design document
  expire here (renewal only by explicit recorded decision before
  promotion).

## Non-goals

- No new/renamed tools, no schema or payload changes, no engine,
  installer, harness, catalog, or CLI changes; payload deltas belong to
  their owning capability cards (006-010 create their own modules).
- No `domains/` package tree, no `shared/` package, no split of
  `contracts.py`, no removal of the root `mcp` attribute used by MCP
  tests via `server.mcp`.
- No context-document edits by the implementer (final context-reviewer
  handoff owns context after review).

## Permitted files

- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/runtime.py`
- `src/harpia/adapters/mcp/status_catalog.py` (new)
- `src/harpia/adapters/mcp/implement_stack.py` (new)
- `src/harpia/adapters/mcp/worktree.py` (new)
- `src/harpia/adapters/mcp/skills.py` (new)
- `src/harpia/adapters/mcp/task_authoring.py` (new)
- `src/harpia/adapters/mcp/task_finalization.py` (new)
- `src/harpia/adapters/mcp/findings.py` (new)
- `src/harpia/adapters/mcp/findings_schemas.py` (new)
- `src/harpia/adapters/mcp/findings_translator.py`
- `src/harpia/adapters/mcp/schemas.py` (delete after moves)
- `src/harpia/adapters/mcp/translator.py` (delete after moves)
- `tests/test_mcp_layout.py` (new)
- `tests/test_mcp_inventory.py` (schema import targets only; expected
  tool order/names unchanged)
- `tests/test_mcp_server.py` (`get_status` import target only)
- `tests/test_review_findings.py`,
  `tests/test_mcp_review_findings.py`,
  `tests/test_mcp_search_past_tasks.py`,
  `tests/test_reviewer_model_resolution.py`,
  `tests/test_worktree_preparation.py` (translator import targets only)

## Acceptance criteria

- [ ] MCP inventory from card 003 passes unchanged: same 15 tools in
      the same order with equal output schemas (comparison target is
      the owning module after migration, never a copied literal).
- [ ] Every MCP module is within 450 physical lines; interim exceptions
      from cards 003-004 are resolved (empty exception set) or
      explicitly renewed in the design document before promotion.
- [ ] Registration is explicit and deterministic from `server.py`; no
      tool registered twice or missing; `server:main` still resolves
      and `import harpia.adapters.mcp.server` succeeds.
- [ ] No new package/directory, placeholder module, or speculative
      shared module was created; `contracts.py` unchanged.
- [ ] No files outside `adapters/mcp/**` and the listed focused MCP
      tests changed, except test import targets above.
- [ ] Moved bodies are verbatim: tool signatures, docstrings, error
      handling, schema literals, and translator logic unchanged.

## Verification ownership

- Baseline (before moves): card-003 MCP inventory plus focused MCP
  suites, by the implementer.
- Implementer perimeter (per domain step and final):
  `uv run pytest tests/test_mcp_inventory.py tests/test_mcp_layout.py tests/test_mcp_server.py tests/test_mcp_decide_stack.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_implement_stack.py tests/test_mcp_worktree.py tests/test_mcp_task_signing.py tests/test_mcp_gate_selection.py tests/test_mcp_review_findings.py tests/test_mcp_resume_findings.py tests/test_mcp_promote_task.py tests/test_mcp_search_past_tasks.py tests/test_mcp_skills.py tests/test_reviewer_model_resolution.py tests/test_review_findings.py`
  The implementer does not run the complete repository suite.
- Architect-owned hard gate (once, after implementer perimeter and
  before reviewers/gates): `uv run pytest`, then `uv run ruff check .`
  and `uv run mypy`, recording exact command, exit code, warnings, and
  duration. Status at signing: not run (paused before implementation
  for gate confirmation).
- Reviewers and gates use the architect's recorded suite evidence and
  do not rerun repository suites unless explicitly authorized here.

## Risks

- Registration order: tasks split around findings; root call order
  above is the only order-preserving grouping.
- Duplicate/missing registration during per-domain moves: remove the
  central definition in the same step the `register_*` call lands.
- `runtime.py` importing the decider runtime cache: use an explicit
  alias for `harpia.decider.runtime`; no import cycle (domains import
  `runtime`, never `server`).
- Measured size overruns (closest estimates: task_finalization,
  findings_schemas): split only the measured file, by kind.
- Forgotten re-export consumers: grep for
  `adapters.mcp.(translator|schemas)` in `src/` and `tests/` before
  finishing; only the permitted test files may change.

## Roles

- Implementer: `backend-developer`.
- General reviewers: `reviewer`, `reviewer-2` (models resolved via
  `resolve_reviewer_models` at launch, per architect contract).
- Suggested optional gates in the future card:
  `mcp-protocol-reviewer`, `system-design-reviewer` — the selector
  decides; see Gate selection below.

## Lifecycle events

```yaml
- type: operator-bypass
  authorized_at: "2026-12-14"
  authorized_by: operator
  scope: "Governance-only edits to future cards 005-010 and the trail README (.harpia/tasks/future/cli-mcp-adapter-evolution/**) applying the lean creation-duty guideline before card 005 activation"
  skipped_stages:
    - implementation
    - delegation
    - reviewer
    - reviewer-2
    - optional gates
    - application verification
  reason: "Operator explicitly directed the architect to update the future tasks first, outside the canonical cycle; structural verification only (grep for false placeholder references and creation duties). This bypass covers those documentation edits only, not this task's implementation."
```

## Gate selection (recorded; awaiting operator confirmation)

- Tool: Harpia MCP `select_gates`, called 2026-12-14 with all 13
  currently registered optional gate IDs and the exact resolved
  instance directory. Result status: `selected` (definite; no
  `pending`, no `unclear`).
- Answers: `mcp-protocol-reviewer=yes`, `qa-regression-reviewer=yes`;
  `http-api-reviewer=no`, `dba-reviewer=no`, `screen-design-reviewer=no`,
  `system-design-reviewer=no`, `auth-and-secrets-reviewer=no`,
  `cli-reviewer=no`, `performance-reviewer=no`,
  `concurrency-reviewer=no`, `observability-reviewer=no`,
  `filesystem-reviewer=no`, `security-reviewer=no`.
- Suggested/selected set per tool: `mcp-protocol-reviewer`,
  `qa-regression-reviewer`. Note: `system-design-reviewer` (suggested
  in the future card) answered `no`; `qa-regression-reviewer` (not in
  the card's suggestion, but in card 003's) answered `yes`.
- Tool reported `operator_confirmation_required: false`. Per the
  operator's explicit launch instruction for this cycle, launch is
  nevertheless paused here: the result is presented for confirmation
  or change, and **no implementer delegation has occurred**. The
  confirmed (possibly amended) gate set and the confirmation itself
  will be recorded in this task before delegation.
- Identity on the selection receipt matches the signing receipt
  (same family/instance/resolved root for task
  `HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005`).
- State at this pause: task signed (`created`) with body appended;
  future cards updated; no application/test files changed; architect
  full-suite gate not run; reviewers/gates not launched; context
  handoff and promotion not started.

## Gate confirmation

- Operator confirmed the selected gate set unchanged on 2026-12-14:
  `mcp-protocol-reviewer` and `qa-regression-reviewer` (the definite
  `yes` answers from `select_gates`; no gate added, removed, or
  substituted by the operator). The pause is lifted.
- Launch proceeds with only those `yes` gates as optional gates, plus
  the general reviewer pair (`reviewer`, `reviewer-2`) and the final
  `context-reviewer` handoff, which are outside gate selection.
- Next step authorized by this confirmation: delegate implementation
  to the named implementer (`backend-developer`) within the permitted
  files above. Architect full-suite gate still runs after the
  implementer perimeter evidence and before any review launch.

## Architect gate result (partial; stopped on operator instruction)

- Implementer perimeter evidence inspected by the architect before the
  gate: baseline 235 passed; final delegated perimeter 210 passed in
  27.09s; adjacent worktree-preparation/decision-cache/migration-chain
  27 passed; all MCP modules ≤450 lines (largest
  `task_finalization.py` 439); no stale
  `adapters.mcp.translator`/`adapters.mcp.schemas` imports remain.
- Accepted recorded deviations (seam migrations only, zero assertion
  or behavior changes; subject to reviewer scrutiny): three test
  files outside the originally listed permitted set changed only in
  import/monkeypatch targets (`tests/test_mcp_decide_stack.py`,
  `tests/test_mcp_resume_findings.py`, `tests/test_migration_chain.py`),
  consistent with the card's "except test import targets" acceptance;
  `server.py` retains `dispatcher`/`runtime`/`_decision_service`/
  `_dispatch_decision` compat bindings in `__all__` because untouched
  tests across the suite patch those seams via `server.*` (schema and
  translator re-exports are removed).
- Architect-owned complete suite, run exactly once after the
  implementer perimeter:
  `uv run pytest` — **exit 0, 1455 passed in 807.09s** (wall 808s),
  no warnings matched in the captured log
  (`/tmp/opencode/card005-pytest.log`).
- Stopped immediately after the suite on explicit operator instruction
  ("depois que os testes terminarem pare"). Not yet run: `uv run ruff
  check .`, `uv run mypy`, reviewer-model resolution, and launch of
  `reviewer`, `reviewer-2`, `mcp-protocol-reviewer`,
  `qa-regression-reviewer`. No application/test change was made by
  the architect gate run itself.

## Architect gate completion and review launch

- Resumed on operator instruction ("pode seguir", 2026-12-14).
- `uv run ruff check .` — exit 0, all checks passed.
- `uv run mypy` — exit 0, no issues in 120 source files.
- Application and test files are frozen from this point. Any later
  authorized application/test change invalidates the suite evidence
  and requires a new architect-owned full-suite run before promotion.
- Review launch set: `reviewer`, `reviewer-2`, plus the operator-confirmed
  optional gates `mcp-protocol-reviewer` and `qa-regression-reviewer`.
  Initial reports must remain isolated; no participant reads a peer
  report before its own initial submission.
- Reviewer-model resolution (`resolve_reviewer_models`, this session,
  immediately before launching the pair): semantics `distinct`,
  materialized drift `false`; `reviewer` requested
  `mimo/mimo-V2.6-pro` (source `installation`, materialized `matched`);
  `reviewer-2` requested `openai/gpt-5.6-luna` (source `installation`,
  materialized `matched`). Harness catalog check before launch:
  `mimo/mimo-V2.6-Pro`-family is listed exactly as
  `mimo/mimo-v2.6-pro` (lowercase; same correction as card 004), so
  `reviewer` is launched with that catalog ID while the requested
  (resolver) value remains `mimo/mimo-V2.6-pro`; `reviewer-2` launched
  with `openai/gpt-5.6-luna` unchanged. Attested models recorded only
  where the harness returns session model metadata, otherwise
  requested-but-unattested; no cross-family claim is made from launch
  parameters alone. Optional gates receive no model from this resolver.

## Review consolidation (resume_findings + advisory)

- Participants launched independently with isolated initial reviews:
  `reviewer`, `reviewer-2`, `mcp-protocol-reviewer`,
  `qa-regression-reviewer`.
- Outcomes: `reviewer` submitted 2 findings (both Low; report
  present); `qa-regression-reviewer` submitted 3 findings (1 Low,
  2 Informational; report present); `reviewer-2` returned zero
  findings and its attempted empty batch was rejected by participant
  validation, so no report exists; `mcp-protocol-reviewer` returned
  zero findings and submitted nothing, so no report exists. No
  finding was fabricated for either zero-finding participant.
- `resume_findings(directory)` for the exact resolved instance
  returned only the two participants actually present (`reviewer`,
  `qa-regression-reviewer`); this is not an expected/missing-participant
  claim.
- Reviewer-model attestation: both reviewers were launched with the
  explicitly passed resolved models recorded above; the harness
  returned no session model metadata in either launch result, so both
  remain requested-but-unattested. No cross-family claim is made.
- Consolidated findings (ordered Low, then Informational; no Critical,
  High, or Medium):
  1. Low `test-seam-migrations-exceed-recorded-scope` (reviewer) —
     confirmed record-accuracy deviation. Architect record amended
     here: monkeypatch-seam retargets (not only import targets) landed
     in five test files: `tests/test_mcp_review_findings.py`
     (`_decision_service` -> runtime, plus review schema import),
     `tests/test_mcp_search_past_tasks.py` (four `_decision_service`
     retargets, plus schema/translator imports),
     `tests/test_mcp_decide_stack.py` (`result_payload` ->
     `status_catalog`), `tests/test_migration_chain.py`
     (`_decision_service` -> runtime), and
     `tests/test_mcp_resume_findings.py` (schema constant ->
     `findings_schemas`). Assertions unchanged; acceptance reading
     recorded as architect-accepted pending operator disposition.
  2. Low `server-compat-bindings-beyond-composition-root` (reviewer)
     and Low `qa-005-server-compat-seam` (qa-regression-reviewer) —
     overlapping duplicate pair on the same retained server compat
     bindings (`dispatcher`, `runtime`, `_dispatch_decision`,
     `_decision_service`): confirmed latent seam trap, no live defect
     (no current test patches `server._decision_service`; dispatcher/
     runtime patches remain effective via shared module objects;
     `_dispatch_decision` is directly called by
     `tests/test_mcp_decision_cache.py`). Record correction: the
     gate-record justification holds for dispatcher/runtime/
     _dispatch_decision but not for `_decision_service`, which is a
     dead re-export seam.
  3. Informational `qa-005-inventory-schema-scope` (qa) — confirmed
     evidence-calibration limitation: the inventory proves order and
     schema wiring; pre/post schema identity for this card rests on
     the verbatim-move diff/AST comparisons and focused schema/payload
     tests, and the promotion summary must say so.
  4. Informational `qa-005-inventory-test-name` (qa) — confirmed stale
     test name (`..._match_server_constants`) after migration to
     owning-module constants; no assertion impact.
- System One (advisory only, never merged into severity): in
  participant mode all five findings carry disposition
  `human_review_required` with triage tags `[]` (none) and diagnostics
  `review_context_unavailable` (one finding also `finding_too_long`).
  The architect's post-consolidation advisory call first returned all
  five as `finding_malformed` because the architect's initial records
  lacked the recognized `content` alias; that attempt is recorded as
  an architect input error, not a review result. The corrected
  write-free advisory call (with `content`) returned
  `human_review_required` for all five findings, no alerts,
  diagnostics `review_context_unavailable`, model `jev-1.14.0`,
  `automatic_correction=false`, `automatic_promotion=false`. System
  One changed no severity, accepted/rejected nothing, and corrected
  nothing.
- Disposition: awaiting operator decision (approve / approve with
  accepted residual findings / corrective cycle). Files remain frozen;
  no context-reviewer handoff or promotion has started.

## Operator disposition and direct-correction override

- Finding 1 (`test-seam-migrations-exceed-recorded-scope`, Low):
  operator ACCEPTED on 2026-12-14 with the architect's record
  correction above (all five test files and both change classes
  itemized). No code change for this finding.
- Findings 2/3 (compat bindings, Low pair): operator judged the
  retained `server.py` compat bindings a workaround ("gambiarra") and
  directed on 2026-12-14 that, if the correction is only those lines,
  the architect himself makes the corrections, runs the tests that
  were altered, promotes if nothing breaks, and stops and reports if
  anything breaks. Scope of this direct correction ONLY:
  retarget test seams from `server.dispatcher` / `server.runtime` /
  `server._dispatch_decision` / `server._decision_service` to their
  canonical owners (`harpia.engine.dispatcher`,
  `harpia.decider.runtime`, `harpia.adapters.mcp.runtime`), remove
  those four bindings and imports from `server.py` so `__all__` is
  `main`/`mcp` only (the `mcp` root instance stays), then run the
  altered tests; any code/test change invalidates the previous suite
  evidence, so the architect full suite is re-run before promotion.
  The inventory-test rename (Informational) is NOT in this correction
  scope and remains an accepted follow-up residual.
- Skipped by this override (recorded, not claimed as done): the
  canonical corrective cycle (deprecate + replacement corrective task
  + re-delegation) and re-review of the correction. The final
  `context-reviewer` handoff still runs before `promote_task`, as in
  a normal approval. If any altered test or the re-run suite breaks,
  the override stops here and reports without promoting.

```yaml
- type: operator-bypass
  authorized_at: "2026-12-14"
  authorized_by: operator
  scope: "Direct architect correction of the server compat bindings (finding 2/3 pair) and test seam retargets under this task; promotion after passing altered tests, stop-and-report on any breakage"
  skipped_stages:
    - corrective-cycle
    - delegation
    - re-review
  reason: "Operator explicitly directed the architect to make the few-line correction personally instead of opening a corrective cycle; context-reviewer handoff before promotion is not skipped"
```

## Direct correction result (operator-authorized)

- Architect applied ONLY the scoped correction: removed
  `dispatcher`/`runtime`/`_decision_service`/`_dispatch_decision`
  imports and bindings from `server.py` (`__all__` now `main`, `mcp`),
  and retargeted the 16 affected test files' seams to canonical
  owners (`harpia.engine.dispatcher`, `harpia.decider.runtime` as
  `runtime`, `harpia.adapters.mcp.runtime as mcp_runtime`). No other
  application/test change; the inventory-test rename was not included.
- Altered tests run: 18 focused files (16 retargeted plus inventory
  and layout) — **195 passed in 41.20s**. Nothing broke.
- Because the correction changed application/test files, the previous
  suite evidence was invalidated and the architect re-ran the gate:
  `uv run pytest` — **exit 0, 1455 passed in 722.40s** (wall 724s);
  `uv run ruff check .` — exit 0; `uv run mypy` — exit 0, 120 files.
- Pre-cororrection evidence stands as recorded above (first full
  suite 1455 passed in 807.09s, ruff/mypy clean).
- Remaining accepted residuals for promotion: inventory-schema
  evidence-calibration wording (handled in the verification summary,
  citing verbatim/AST evidence alongside the inventory) and the
  stale inventory test name as a follow-up. Finding 1 is accepted
  with the amended record. Next: final `context-reviewer` handoff,
  architect validation of its diff, then `promote_task`.

## Context handoff validation

- Final `context-reviewer` handoff completed 2026-12-14; architect
  validated its diff before promotion: only
  `.harpia/context/modules.md` (MCP row rewritten to the final flat
  layout; `test_mcp_layout.py` added to the tests row) and
  `.harpia/context/cli_mcp_adapter_evolution.md` (card 005 outcome;
  interim MCP exceptions expired/resolved; budget enforced on both
  adapters) changed. No update warranted for `current_state.md`,
  `architecture.md`, `decisions.md`, `objectives.md`, or `index.md`
  (the reviewer flagged a pre-existing index wording inconsistency,
  trail record deletion "card 008" vs card 010 elsewhere; not edited
  in this task).
- Operator disposition for promotion: approve with accepted residual
  findings — Finding 1 accepted with the amended record; the compat
  bindings Low pair corrected by the operator-authorized direct
  correction above; inventory test-name Informational remains a
  follow-up residual; inventory evidence-scope Informational handled
  by citing verbatim/AST evidence alongside the inventory in the
  verification summary below.




