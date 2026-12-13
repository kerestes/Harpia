---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-003
kind: standard
status: promoted
date: '2026-12-13'
module: mcp-adapter
objective: 'Decompose the MCP adapter move-only: extract verbatim output-schema literals
  to schemas.py, isolate the FastMCP/middleware runtime to runtime.py, and extract
  the participant-findings translation/validation block to findings_translator.py,
  leaving server.py as composition root; tool names, inputs, closed output schemas,
  registration order and payloads identical before and after.'
scope_summary: Mechanical move-only decomposition per future card 003. First add an
  identity MCP inventory test (ordered 15 tool names fixed minimally; each explicit
  tool output_schema equals the imported schema constant; no fixture/golden schema
  bodies and no hardcoded schema literals). Move every _..._OUTPUT_SCHEMA constant
  including _review_findings_mode_branch and its anyOf block verbatim to schemas.py.
  Move _log_tool_event, _ValidationErrorBoundary and the shared mcp instance verbatim
  to runtime.py; server.py re-exports the same mcp object. Move translator.py lines
  313-591 (advisory and participant findings helpers plus to_review_findings_request)
  verbatim to findings_translator.py; review_findings_payload stays in translator.py
  until card 005; translator re-exports ParticipantFindingValidationError and to_review_findings_request.
  server.py keeps get_status, main and central registration order; harpia.adapters.mcp.server:main
  unchanged. No domain grouping or register(mcp) (card 005); no schema, payload, engine,
  CLI or installer changes.
keywords:
- card-003
- cli-mcp-adapter-evolution
- decomposition
- mcp-adapter
- mcp-inventory
- move-only
- refactor
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Decomposed the MCP adapter move-only (server.py 1249->612, translator.py
  1017->737) into schemas.py (595; all 10 output-schema constants incl. _review_findings_mode_branch/anyOf
  verbatim), runtime.py (67; shared FastMCP + validation middleware, server re-exports
  same mcp), and findings_translator.py (292; former translator.py lines 313-591,
  review_findings_payload retained in translator.py until card 005). Added identity
  MCP inventory test (ordered 15 names + explicit schema equality; no golden bodies).
  Entrypoint harpia.adapters.mcp.server:main unchanged. Operator approved promotion
  2026-12-13; the sole Informational finding (interim size-band drift) was resolved
  by the final context handoff refreshing recorded bands to delivered sizes, with
  no code change.
verification_summary: 'Implementer perimeter 193 passed (inventory 2 passed pre-move
  and unchanged after each step). Architect gate run once: uv run pytest exit 0 (1453
  passed, 663.95s), uv run ruff check . clean, uv run mypy clean (113 files). Reviewer
  pair: reviewer submitted 1 Informational finding, reviewer-2 zero findings with
  no submission; optional gates none per operator selection; System One advisory human_review_required/finding_malformed
  recorded as limitation. Final context-reviewer diff (modules.md + interim exceptions
  table only) reviewed and validated by the architect before promotion.'
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/003-mcp-adapter-decomposition.md
---

# Task HARPIA-CLI-MCP-ADAPTER-EVOLUTION-003: MCP adapter decomposition (mechanical, move-only)

## Status and authorization

- Status: active
- Type: standard (refactor; no behavior change, no new classes, no tool
  contract change)
- Source: `.harpia/tasks/future/cli-mcp-adapter-evolution/003-mcp-adapter-decomposition.md`
- Dependency: card 002 promoted on `dev/cli-mcp-adapter-evolution`
  (verified: archived task and commit `52de454` on this branch).
- Authorization: operator explicitly launched the canonical dev cycle on
  2026-12-13 and approved the architect proposal, including the three
  decisions below. `current.md` was absent at signing (no overwrite; no
  overwrite consent needed or declared).

## Approved decisions (operator-approved 2026-12-13)

1. Findings-translator boundary: move only `translator.py` lines 313-591
   (advisory helpers, participant helpers/exception, and
   `to_review_findings_request`) to the new module.
   `review_findings_payload` stays in `translator.py` until card 005
   domain colocation. Expected interim `translator.py` size ~740 lines.
2. MCP inventory design: identity inventory, not golden text. Hardcode
   only the minimal contract surface (ordered 15 tool names and the set
   of 10 tools with explicit output schemas). For each explicit tool,
   assert the served `output_schema` equals the schema constant reached
   through `harpia.adapters.mcp.server` attributes (stable before and
   after the move; after the move those attributes are the imported
   `schemas` objects). No fixture, no copied schema bodies, no served-JSON
   snapshot, no hardcoded schema literals. Copy fidelity is proven by
   the verbatim-move diff. The inventory is written and run before any
   move and re-run unchanged after each extraction step; it is never
   weakened or recalibrated to make a move pass.
   (Operator preference recorded: avoid hardcoded tests beyond the
   minimal contract surface above.)
3. New module names: `schemas.py`, `runtime.py`, `findings_translator.py`
   under `src/harpia/adapters/mcp/`.

## Included

1. First: new identity MCP inventory test (`tests/test_mcp_inventory.py`)
   enumerating the 15 registered tools in order and comparing each
   explicit tool's declared output schema to the pre-move schema object
   via the stable `server` module attributes; run it green before moving
   anything.
2. Move every `_..._OUTPUT_SCHEMA` constant (including
   `_review_findings_mode_branch` and the `_REVIEW_FINDINGS_OUTPUT_SCHEMA`
   `anyOf` mutation block, in the same relative order) from `server.py`
   verbatim to `schemas.py`. This includes `_WORKTREE_OUTPUT_SCHEMA`,
   currently interleaved between `implement_stack` and `create_worktree`;
   the `create_worktree` decorator and registration order do not move.
3. Move `_log_tool_event`, `_ValidationErrorBoundary`, and the shared
   `mcp` instance verbatim to `runtime.py`. `server.py` re-exports the
   same `mcp` object (`server.mcp is runtime.mcp`); exactly one FastMCP
   instance may exist. Middleware tool-name whitelist unchanged.
4. Move `translator.py` lines 313-591 verbatim to `findings_translator.py`
   together with their now-exclusive imports (`json`, `LEVELS`).
   `translator.py` re-exports `ParticipantFindingValidationError` and
   `to_review_findings_request` (same objects; `server.py` imports and its
   `except ParticipantFindingValidationError` are unchanged).
   `findings_translator.py` must not import `translator.py` (no cycle).
5. `server.py` remains the composition root exporting `main` and
   `get_status`, with all 15 tools still registered centrally in the
   same order and with the same decorators/bodies. `main()` stays in
   place. Temporary facade/re-export style follows cards 001-003; dead
   re-exports are removed only in card 005.

## Non-goals (excluded)

- Domain grouping and `register(mcp)` pattern (card 005).
- Any tool rename, schema edit, input change, payload wording change,
  or engine change. Adding explicit output schemas to the 5 currently
  bare tools (`harpia_status`, `decide_stack`, `implement_stack`,
  `sign_task`, `select_gates`) is a contract change and is excluded;
  they remain bare/inferred exactly as today.
- CLI adapter changes; installer files. The embedded
  `harpia.adapters.mcp.server:main` string must keep resolving.
- Reaching the ~450-line module budget (card 005). Recorded interim
  exceptions after this card: `server.py` ~630-650, `translator.py` ~740,
  `schemas.py` ~575-590, `runtime.py` and `findings_translator.py` small;
  all expire at card 005.
- Context updates by the implementer (final `context-reviewer` handoff
  owns `.harpia/context/**` in the canonical cycle).

## Permitted files (implementer)

- `src/harpia/adapters/mcp/server.py` — imports/re-export and removal of
  moved literals/runtime only; tool bodies, decorators, registration
  order, `get_status` and `main` unchanged.
- `src/harpia/adapters/mcp/translator.py` — removal of lines 313-591,
  re-exports of `ParticipantFindingValidationError` and
  `to_review_findings_request`, pruning of now-unused `json`/`LEVELS`
  imports; `review_findings_payload` and all other translators remain.
- New: `src/harpia/adapters/mcp/schemas.py`
- New: `src/harpia/adapters/mcp/runtime.py`
- New: `src/harpia/adapters/mcp/findings_translator.py`
- New: `tests/test_mcp_inventory.py`
- Focused MCP tests, import targets only and only if strictly needed
  (re-exports/`server` attributes are designed to make test changes
  unnecessary): `tests/test_mcp_server.py`,
  `tests/test_mcp_review_findings.py`, `tests/test_resume_findings.py`,
  `tests/test_review_findings.py`. No assertion changes anywhere.

No other files may change in the implementer step.

## Acceptance criteria

- [ ] MCP inventory test passes before and after, unchanged: same 15
      tools in the same order, same explicit output schemas, same
      registration surface.
- [ ] No schema literal remains in `server.py`; no findings-translation
      body (former `translator.py` lines 313-591) remains in
      `translator.py`; moved code is verbatim (diff shows only
      deletions/additions of identical blocks plus import lines).
- [ ] `server.mcp is runtime.mcp`; `harpia.adapters.mcp.server:main`
      still serves the same tool list; `server._..._OUTPUT_SCHEMA`
      attributes still resolve to the `schemas` constants.
- [ ] Existing MCP suites pass with no assertion changes.
- [ ] No files outside the permitted list changed by the implementer.

## Risks

- `_REVIEW_FINDINGS_OUTPUT_SCHEMA["anyOf"]` mutation must move atomically
  with `_review_findings_mode_branch` and execute at `schemas` import,
  before decoration.
- A second FastMCP instance (e.g. creating one in `server.py` as well as
  `runtime.py`) would split registration from `main()`; single instance
  only.
- `ParticipantFindingValidationError` identity: `translator.py` must
  re-export the same class object that `findings_translator.py` defines
  and raises, or `server.py`'s `except` clause will not catch it.
- Circular imports if `findings_translator.py` imports from
  `translator.py`; dependency direction is `translator -> findings_translator`.
- Tests monkeypatch `server.dispatcher.dispatch` and `server.mcp.run`;
  keep the `dispatcher` import in `server.py` and the `mcp` re-export.

## Verification ownership

- Implementer (task perimeter; does not run the complete suite):
  1. Before any move: `uv run pytest tests/test_mcp_inventory.py`
  2. After each extraction step: `uv run pytest tests/test_mcp_inventory.py tests/test_mcp_server.py`
  3. Final perimeter: `uv run pytest tests/test_mcp_inventory.py tests/test_mcp_server.py tests/test_mcp_review_findings.py tests/test_mcp_resume_findings.py tests/test_resume_findings.py tests/test_review_findings.py tests/test_mcp_skills.py tests/test_mcp_worktree.py tests/test_mcp_task_signing.py tests/test_mcp_gate_selection.py tests/test_mcp_promote_task.py tests/test_mcp_search_past_tasks.py tests/test_mcp_decide_stack.py tests/test_mcp_decision_cache.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_implement_stack.py tests/test_mcp_runtime_corrections.py`
  4. Verbatim evidence: `git diff --stat` plus `git diff` inspected to
     show moved blocks identical; grep showing no `_OUTPUT_SCHEMA`
     literal definitions in `server.py`/`translator.py`.
- Architect hard gate (run once, after perimeter evidence, before any
  review launch): `uv run pytest`; `uv run ruff check .`; `uv run mypy`.
  The architect records exact commands, exit codes, warnings, duration
  if available, and limitations. Reviewers/gates do not rerun the
  repository suite unless explicitly authorized here (none authorized
  by default).
- After the architect suite passes, application/test files are frozen.
  Any later authorized change invalidates that evidence and requires a
  new architect full-suite run before promotion.

## Roles

- Implementer: `backend-developer` (delegate only after gate selection
  permits launch).
- General reviewers: `reviewer`, `reviewer-2` (independent initial
  reviews; models resolved via MCP `resolve_reviewer_models` at launch).
- Optional gates: result of Harpia MCP `select_gates` recorded below
  before delegation.
- Final context review: `context-reviewer` after operator disposition.

## Unresolved choices

None. The three proposal open questions were resolved by explicit
operator approval of the recommendations on 2026-12-13 (see above).

## Gate selection record

- Operator override (2026-12-13): do NOT auto-launch gates from the
  `select_gates` result. The architect must present the per-gate result
  list to the operator and wait for an explicit gate selection before
  delegating implementation. This overrides the canonical
  definite-answer auto-launch rule for this cycle only; every other
  canonical step is unchanged.
- `select_gates` call: executed with the 13 canonical registered
  optional gates. Result: `status: selected`,
  `operator_confirmation_required: false`, `unclear_gates: []`,
  `suggested_gates: []`. Per-gate answers (all `no`):
  `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`,
  `screen-design-reviewer`, `system-design-reviewer`,
  `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`,
  `performance-reviewer`, `concurrency-reviewer`,
  `observability-reviewer`, `filesystem-reviewer`, `security-reviewer`.
  Note: future card 003 suggested `mcp-protocol-reviewer` and
  `qa-regression-reviewer`; the selector answered `no` for both.
- Per the operator override above, no gate was auto-launched from this
  result. The architect presented the per-gate list to the operator;
  the operator approved proceeding ("concordo, pode seguir",
  2026-12-13). Selected set: **no optional gates**. The general
  reviewer pair (`reviewer`, `reviewer-2`) still launches after the
  architect-owned suite passes; optional gates are outside that pair.
- Delegation: implementer `backend-developer` authorized after this
  selection record.

## Architect hard gate evidence (2026-12-13)

- Implementer perimeter (reported by `backend-developer`; architect
  independently inspected status, diff stat, file sizes, inventory test
  content, absence of schema literals in `server.py`/`translator.py`,
  and object identities): only the 6 permitted files changed/created
  (`server.py` 1249->612, `translator.py` 1017->737, new `schemas.py` 595,
  `runtime.py` 67, `findings_translator.py` 292,
  `tests/test_mcp_inventory.py` 65). Inventory pre-move 2 passed; after
  each extraction step 9 passed; final perimeter 193 passed in 19.19s;
  targeted ruff on changed files clean; `git diff --check` exit 0.
  Identities verified by architect probe: `server.mcp is runtime.mcp`,
  `translator.ParticipantFindingValidationError is
  findings_translator.ParticipantFindingValidationError`,
  `translator.to_review_findings_request is
  findings_translator.to_review_findings_request`, all 10
  `server._..._OUTPUT_SCHEMA` attributes are the `schemas` objects.
- Architect gate (each command run once by the architect after the
  implementer perimeter evidence, before review launch):
  - `uv run pytest` -> exit 0, 1453 passed in 663.95s.
  - `uv run ruff check .` -> exit 0, "All checks passed!".
  - `uv run mypy` -> exit 0, "Success: no issues found in 113 source files".
- Application/test files are frozen from this point. Any later
  authorized application/test change invalidates this evidence and
  requires a new architect full-suite run before promotion.
- Optional gates: none launched (operator selection above). General
  reviewer pair next; models resolved via MCP
  `resolve_reviewer_models` immediately before launch (recorded below).
- Reviewer model resolution (MCP `resolve_reviewer_models`, 2026-12-13,
  immediately before launch): `semantics: distinct`,
  `materialized_drift: false`, harness `OpenCode`.
  - `reviewer`: requested `mimo/mimo-V2.6-pro`, source `installation`,
    materialized `matched`.
  - `reviewer-2`: requested `openai/gpt-5.6-luna`, source
    `installation`, materialized `matched`.
  Attested model: recorded only if the harness returns launch metadata;
  otherwise requested-but-unattested. No cross-family claim is made from
  launch parameters alone.
- Launch attempt 1 for `reviewer` with the resolver string
  `mimo/mimo-V2.6-pro` failed before any session started:
  `Model "mimo/mimo-V2.6-pro" is not available.` No submission was
  fabricated and no model is attested for that attempt. The harness
  model catalog lists the same provider/model under the exact ID
  `mimo/mimo-v2.6-pro` (lowercase). Relaunching the same declared
  participant `reviewer` with that catalog-exact reference to the same
  provider/model; the resolver-requested string above remains the
  recorded requested assignment, and this case normalization is
  disclosed here rather than silently substituted. `reviewer-2`
  launched successfully with resolver model `openai/gpt-5.6-luna`.

## Review consolidation and advisory analysis (2026-12-13)

- `reviewer-2` (requested `openai/gpt-5.6-luna`, source `installation`):
  completed an independent review with an explicit zero-findings
  statement; no participant submission was made (an empty participant
  batch is invalid by design). Model attested: requested-but-unattested
  (harness returned no model metadata). No optional gates were launched
  (operator selection: none).
- `reviewer` (requested `mimo/mimo-V2.6-pro`; launched with catalog-exact
  `mimo/mimo-v2.6-pro` after the disclosed attempt-1 failure): completed
  an independent review and submitted one participant batch — receipt
  `outcome: created`, `finding_count: 1`, report
  `.harpia/tasks/findings/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-003/reviewer.md`,
  `submission_sha256:
  2df16c1f2431e2560bc1c4693984f712e5dd610f5f7c38d37c87f3c7f94ae3f6`.
  Model attested: requested-but-unattested.
- `resume_findings(directory)` returned only the `reviewer` participant
  actually present (no expected/missing participant inference), with 1
  finding at level Informational. Stored System One metadata for that
  finding (advisory only, separate from severity): raw status
  `human_review_required`, disposition `human_review_required`, triage
  tags none, alerts none, diagnostics `[finding_too_long]`.
- Consolidated deviations: 1 Informational finding
  (`interim-size-drift-vs-recorded-exceptions`, participant `reviewer`):
  delivered sizes drift from recorded approximate interim bands
  (`server.py` 612 vs ~630-650; `schemas.py` 595 vs ~575-590;
  `translator.py` 737 matches ~740). No acceptance criterion violated;
  all over-budget modules remain covered by recorded interim exceptions
  expiring at card 005. Secondary limitation noted by `reviewer` (not a
  finding): the inventory test does not assert the 5 bare tools stay
  bare, per the approved minimal-surface design.
- Advisory `harpia_review_findings` (no `participant_id`, writes
  nothing): `mode: advisory`, `status: human_review_required`;
  per-finding status `human_review_required`, diagnostics
  `[finding_malformed]`, alerts `[]`, model `null`,
  `original_findings_preserved: true`, `automatic_correction: false`,
  `automatic_promotion: false`. Recorded as a limitation of the advisory
  pass only; it changed no severity and decided nothing.
- Operator disposition (2026-12-13): **approved for promotion**
  ("pode promover"). The single Informational finding
  (`interim-size-drift-vs-recorded-exceptions`) is to be addressed by
  the final context handoff refreshing the recorded interim size bands
  to the delivered sizes (no code change; architect suite evidence
  unaffected). Final `context-reviewer` handoff follows, scoped to
  `.harpia/context/**` only, then `promote_task`.
