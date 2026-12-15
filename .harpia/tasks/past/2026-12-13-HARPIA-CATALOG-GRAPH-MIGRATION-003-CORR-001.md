---
signature_version: 2
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001
kind: corrective
status: promoted
date: '2026-12-13'
module: stack-catalog
objective: Correct accepted validation and test-evidence findings from the HARPIA-CATALOG-GRAPH-MIGRATION-003
  independent review
scope_summary: MCP check error attribution; rendering-mode enum seam MCP boundary
  plus single runtime tuple; loader adjacency fail-closed; exact-int catalog schema
  versions; dead constant deletion; QA test strengthening
keywords:
- catalog-loader
- corrective
- mcp
- rendering-mode
- test-evidence
- validation
origin_task: HARPIA-CATALOG-GRAPH-MIGRATION-003
replacement_task: null
accepted_findings:
- harpia-catalog-graph-migration-003-mcp-001
- harpia-catalog-graph-migration-003-mcp-002
- harpia-catalog-graph-migration-003-qa-001
- harpia-catalog-graph-migration-003-qa-002
- harpia-catalog-graph-migration-003-qa-003
- harpia-catalog-graph-migration-003-qa-004
- harpia-catalog-graph-migration-003-sec-001
- harpia-catalog-graph-migration-003-sys-001
- harpia-catalog-graph-migration-003-sys-003
- harpia-catalog-graph-migration-003-sys-004
result_summary: 'Corrective cycle complete: MCP-001 check error attribution, MCP-002+SYS-001
  RenderingMode enum at MCP boundary with RENDERING_MODES tuple and questions.yml
  equality, SYS-004 adjacency fail-closed, SEC-001 exact-int catalog schema versions,
  SYS-003 dead constant deletion, and QA-001..QA-004 test strengthening are implemented.
  Operator approved promotion with one accepted Low residual (CORR-001-QA-001 segment-slicing
  test-evidence gap; production behavior correct) and deferred SYS-002/MCP-003 facade
  literals unchanged.'
verification_summary: 'Architect pre-review verification accepted the diff (perimeter
  independently rerun 124 passed); hard gate uv run pytest 1501 passed, uv run ruff
  check . clean, uv run mypy clean (100 files). Corrective review: reviewer, reviewer-2,
  mcp-protocol and security gates no findings; QA gate one Low residual above. Advisory
  human_review_required (review_context_unavailable), no severity change, no automatic
  correction/promotion. Final context-reviewer handoff reviewed before promotion.'
source_path: .harpia/tasks/past/2026-12-13-HARPIA-CATALOG-GRAPH-MIGRATION-003.md
---
# HARPIA-CATALOG-GRAPH-MIGRATION-003-CORR-001 — Corrective: validation seams and test evidence

## Status and authorization

- Corrective task for origin `HARPIA-CATALOG-GRAPH-MIGRATION-003`, archived
  deprecated on 2026-12-13 with this task as `replacement_task`.
- Operator disposition (2026-12-13): corrective cycle approved for the
  accepted findings below, executed by a **new implementer instance**
  (fresh `python-implementer` session; the origin implementer session is
  not reused).
- Branch: `dev/stack-skill-schema-evolution`. Origin evidence: perimeter
  175 passed; architect gate pytest 1482 passed, ruff clean, mypy clean;
  independent review 1 Medium / 9 Low / 2 Informational, no Critical/High.
- Pre-review rule inherited from the origin cycle (operator adjustment):
  the architect verifies the diff and perimeter evidence before any
  reviewer/gate launch; defects produce append correction rounds in this
  task body sent to the implementer; verification repeats until accepted,
  then the architect runs the full hard gate.

## Objective

Correct only the accepted findings below. No new features, no card-004 work.

## Accepted findings and required outcomes

- MCP-001 (Low, live diagnostic): in the MCP validation middleware, apply
  the category-enumerating message for `check_stack_compatibility` only when
  the failure concerns `category`; missing/wrongly-typed `name` and
  unexpected arguments get the generic sanitized message. Wire tests for
  missing name, non-string name, and extra argument assert no category
  attribution and no echoed values; invalid-category enumeration retained.
- MCP-002 (Low) + SYS-001 (Low), one merged rendering-mode seam: declare the
  closed enum at the MCP boundary (`frontend_rendering_mode` typed as
  `RenderingMode` in server parameter and/or `ImplementStackInput`, keeping
  translator defense); define runtime tuple `RENDERING_MODES` beside the
  `RenderingMode` literal in `skills/models.py` and have the translator
  membership-check that tuple instead of the hand-written if/elif chain; add
  a test that `questions.yml` frontend_rendering_mode choice ids equal the
  tuple. Published MCP input schema must show exactly
  `{server-rendered, client-rendered, hybrid}`; invalid values remain
  rejected sanitized and pre-dispatch.
- SYS-004 (Low): make loader `_adjacency` fail closed — raise
  `CatalogValidationError` on unknown relation endpoints instead of silently
  continuing. Load-catalog behavior unchanged; hand-built/unvalidated
  catalogs reaching helpers fail instead of yielding partial neighbors.
  Add a synthetic case.
- SEC-001 (Informational): exact-integer `schema_version` validation on both
  catalog roots (type is int and value 2, mirroring `project_config.py`), so
  `2.0` loads no longer pass. Synthetic `2.0`/`"2"`/`true` cases for both
  files; real catalog still loads.
- SYS-003 (Low): delete dead `ENTITY_CATEGORIES`, `RELATION_TYPES`,
  `TechnologyCategory`, `TechnologySupportCategory`, and the loader's
  `COMPATIBILITY_CATEGORIES` re-export (import + `__all__` entry). No
  consumers exist (grep-verified in review); do not break the canonical
  `CompatibilityCategory`/`COMPATIBILITY_CATEGORIES` imports that are used.
- QA-001 (Medium, test-only): extend the all-noul decide test to assert the
  exact sorted `missing_information` tuple (all five axes).
- QA-002 (Low, test-only): recording-service assertion in the decide test
  capturing per-language `backend_framework` score-candidate ids per segment
  (only that language's frameworks scored).
- QA-003 (Low, test-only): engine-level test calling the real
  `list_stack_catalog` use case on the real catalog asserting key order and
  the five categories' real ids, `frontend_technology` last.
- QA-004 (Low, test-only): parametrize loader empty-options-source synthetics
  over all five sources asserting `CatalogValidationError` per source.

## Explicitly NOT in this correction (accepted residual from origin)

- SYS-002 / MCP-003: hard-coded five-category literals in MCP server
  schemas/messages and the loader facade map. Deferred; revisit when the
  facade changes or card 005 touches those schemas. Do not change them here.

## Non-goals

- No `applies_to`, skill registry/package, planner/adopter binding (004).
- No generic axes/solver work (005), no new technologies (006).
- No behavior change beyond MCP-001 diagnostic attribution, MCP-002/SYS-001
  enum declaration, SYS-004 helper fail-closed on unvalidated catalogs, and
  SEC-001 rejecting non-integer schema versions.

## Permitted files (whitelist)

- `src/harpia/adapters/mcp/server.py`, `src/harpia/adapters/mcp/contracts.py`,
  `src/harpia/adapters/mcp/translator.py`
- `src/harpia/skills/models.py`
- `src/harpia/catalog/loader.py`, `src/harpia/catalog/models.py`
- `src/harpia/engine/requests.py`
- Tests: `tests/test_mcp_check_stack_compatibility.py`,
  `tests/test_mcp_implement_stack.py`, `tests/test_mcp_server.py`,
  `tests/test_catalog_loader.py`, `tests/test_catalog_resources.py`,
  `tests/test_decide_stack.py`, `tests/test_mcp_list_stack_catalog.py`
- No edits under `.harpia/**` by the implementer (architect owns lifecycle;
  context-reviewer owns final context handoff). No commit.

## Acceptance criteria

- [ ] Each accepted finding above is corrected as specified and pinned by a
  focused test; SYS-002/MCP-003 intentionally untouched.
- [ ] Published `implement_stack` schema shows the 3-value rendering enum;
  invalid check arguments no longer misattribute to category.
- [ ] Loader rejects `schema_version` 2.0/"2"/true synthetically and helpers
  fail closed on unknown relation endpoints for unvalidated catalogs.
- [ ] No dead constant aliases remain; used canonical category imports intact.

## Verification ownership

- Implementer (new instance) perimeter, exact: `uv run pytest
  tests/test_catalog_loader.py tests/test_catalog_resources.py
  tests/test_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py
  tests/test_mcp_check_stack_compatibility.py tests/test_decide_stack.py
  tests/test_mcp_decide_stack.py tests/test_approved_stack_planning.py
  tests/test_mcp_implement_stack.py tests/test_mcp_server.py -q`
  plus `uv run mypy` and scoped `uv run ruff check` on touched files as loop
  aids. No full suite by the implementer.
- Architect: pre-review verification (diff vs this contract + perimeter
  evidence; append rounds on defects), then hard gate exactly once over the
  accepted code: `uv run pytest`; `uv run ruff check .`; `uv run mypy`.
  Review (reviewer pair + select_gates-selected gates) only for this
  correction scope, after the gate passes and code is frozen.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
  origin_task: .harpia/tasks/past/2026-12-13-HARPIA-CATALOG-GRAPH-MIGRATION-003.md
  accepted_findings:
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-001
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-002
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-001
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-004
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-SEC-001
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-SYS-003
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-001
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-002
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-003
    - HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-004
- type: cycle-launch
  authorized_at: "2026-12-13"
  authorized_by: operator
  implementer: python-implementer-new-instance
- type: gate-selection
  status: selected
  answers:
    http-api-reviewer: "no"
    mcp-protocol-reviewer: "yes"
    dba-reviewer: "no"
    screen-design-reviewer: "no"
    system-design-reviewer: "no"
    qa-regression-reviewer: "yes"
    auth-and-secrets-reviewer: "no"
    cli-reviewer: "no"
    performance-reviewer: "no"
    concurrency-reviewer: "no"
    observability-reviewer: "no"
    filesystem-reviewer: "no"
    security-reviewer: "yes"
  selected_gates:
    - mcp-protocol-reviewer
    - qa-regression-reviewer
    - security-reviewer
  unclear_gates: []
  operator_confirmation_required: false
- type: pre-review-verification
  authorized_at: "2026-12-13"
  authorized_by: architect
  status: accepted
  summary: >-
    Diff matches the corrective contract for all 10 accepted findings;
    SYS-002/MCP-003 facade literals verified untouched as deferred
    residual. Architect independently reran the exact perimeter command:
    124 passed. Implementer evidence: mypy exit 0 (100 files), scoped ruff
    exit 0. Proceeding to the architect hard gate before review launch.
- type: architect-hard-gate
  authorized_at: "2026-12-13"
  authorized_by: architect
  commands:
    - "uv run pytest"
    - "uv run ruff check ."
    - "uv run mypy"
  results:
    pytest: "exit 0 — 1501 passed in 674.71s"
    ruff: "exit 0 — All checks passed!"
    mypy: "exit 0 — Success: no issues found in 100 source files"
  status: passed-code-frozen-for-review
  reviewer_models: >-
    Reused this session's live resolution (no re-call): reviewer requested
    mimo/mimo-V2.6-pro launched as harness-available mimo/mimo-v2.6-pro;
    reviewer-2 openai/gpt-5.6-luna; semantics distinct; attested
    unattested unless harness returns model metadata.
```

## Review consolidation (architect)

- Participants present in `resume_findings`: `qa-regression-reviewer` (1 Low,
  `...-CORR-001-QA-001`, test-evidence residual on QA-002 segment slicing;
  current production behavior correct per its mutant/subset probes).
- Returned "no findings" without a batch (from their returns, not inferred):
  `reviewer`, `reviewer-2`, `mcp-protocol-reviewer`, `security-reviewer`.
- Participant System One front matter: QA-001 disposition
  `human_review_required`, triage none, diagnostic
  `review_context_unavailable`. Advisory only.
- Architect advisory call (structured content): status
  `human_review_required`, diagnostic `review_context_unavailable`, no
  alerts, model `jev-1.14.0`, no automatic correction/promotion. Severity
  unchanged.
- Status: awaiting operator disposition. No automatic correction or
  promotion; code remains frozen pending that decision.
