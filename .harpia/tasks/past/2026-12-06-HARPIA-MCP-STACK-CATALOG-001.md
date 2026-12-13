---
signature_version: 2
task_id: HARPIA-MCP-STACK-CATALOG-001
kind: standard
status: deprecated
date: '2026-12-06'
module: catalog, engine.use_cases.check_stack_compatibility, adapters.mcp
objective: Expose the validated stack catalog through MCP and make check_stack_compatibility
  categories, identifiers, and diagnostics discoverable and consistent.
scope_summary: Add list_stack_catalog, declare the compatibility category enum, improve
  unsupported-technology diagnostics, document tool boundaries, and add focused regression
  coverage.
keywords:
- compatibility
- discovery
- mcp
- schema
- stack-catalog
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001-CORR-001.md
accepted_findings:
- harpia-mcp-stack-catalog-001-med-001
result_summary: null
verification_summary: null
source_path: null
---

# Task: Expose the stack catalog through MCP

## Lifecycle events

```yaml
events:
  - type: canonical-cycle-authorized
    date: '2026-12-06'
    summary: >-
      The operator authorized the canonical development cycle after approving the
      bounded plan for stack catalog discovery, compatibility schema clarity, and
      diagnostic improvements.
  - type: prior-task-archived
    date: '2026-12-06'
    summary: >-
      The previously promoted HARPIA-INIT-AGENT-ROUTING-001 record was moved from
      current.md to the past-task archive before creating this unrelated task.
  - type: task-signature-created
    date: '2026-12-06'
    summary: >-
      The task header was produced by the Harpia sign_task operation before the
      task body was authored.
  - type: planning-decision-confirmed
    date: '2026-12-06'
    summary: >-
      The operator confirmed the four-category catalog scope, inclusion of
      no-framework and no-auxiliary-store sentinels, exclusion of
      no-primary-database from the compatibility catalog, and structured
      available_ids diagnostics.
  - type: optional-gates-selected
    date: '2026-12-06'
    summary: >-
      The operator explicitly selected mcp-specialist and qa-engineer. The
      mandatory independent reviewer pair remains required.
    selected_gates:
      - mcp-specialist
      - qa-engineer
  - type: gate-selection-tool-failure
    date: '2026-12-06'
    summary: >-
      The architect attempted the Harpia select_gates operation with the
      registered optional gate IDs, but the operation failed with "Unable to
      select gates for the supplied project". The operator's explicit gate
      selection is retained; the failed tool call is not evidence that gate
      selection passed.
    attempted_gate_ids:
      - qa-engineer
      - security-reviewer
      - mcp-specialist
      - database-reviewer
      - design-reviewer
  - type: implementation-complete
    date: '2026-12-06'
    summary: >-
      The named python implementer completed the authorized whitelist without
      commits, pushes, task-history edits, or application filesystem writes.
      The architect inspected the changed paths and retained the implementation
      for independent verification.
  - type: independent-review-complete
    date: '2026-12-06'
    summary: >-
      Reviewer, reviewer-2, mcp-specialist, and qa-engineer completed isolated
      read-only reviews of the current repository, task, diff, acceptance
      criteria, and fresh verification evidence. Three reports independently
      confirmed the same Medium output-schema deviation; qa-engineer reported
      no confirmed QA deviations.
  - type: operator-disposition
    date: '2026-12-06'
    summary: >-
      The operator requested a corrective cycle for the confirmed Medium
      output-schema deviation HARPIA-MCP-STACK-CATALOG-001-MED-001. The
      implementation was not approved for promotion.
  - type: corrective-cycle-requested
    date: '2026-12-06'
    summary: >-
      The original task is deprecated without rewriting its review history. A
      replacement corrective task will address only the accepted output-schema
      finding. The operator explicitly selected no optional gates; the
      mandatory reviewer pair remains required.
    accepted_findings:
      - HARPIA-MCP-STACK-CATALOG-001-MED-001
```

## Status and authorization

- Status: deprecated after operator-requested correction.
- Type: standard.
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-06.
- Origin task: none.
- Replacement task: `.harpia/tasks/current.md` (corrective replacement).
- Task-authoring skill: loaded before authoring.
- Prior promoted task: archived at
  `.harpia/tasks/past/2026-12-06-HARPIA-INIT-AGENT-ROUTING-001.md`.

## Objective

Make the stack catalog discoverable through MCP and make the
`check_stack_compatibility` contract self-describing:

1. Add a no-argument `list_stack_catalog` tool.
2. Publish the four valid compatibility categories in the MCP schema.
3. Return useful, structured information for unsupported technology names.
4. Document how `decide_stack`, `check_stack_compatibility`, and
   `implement_stack` relate while preserving their separate responsibilities.

## Context and approved decisions

- The declarative catalog is loaded and validated from
  `catalog/stacks/technologies.yml`.
- The existing compatibility categories are exactly `language`, `framework`,
  `database`, and `auxiliary_store`.
- `check_stack_compatibility` is a read-only individual technology lookup. It
  does not approve complete combinations, evaluate versions, or inspect a
  project.
- `decide_stack` returns catalog-backed proposals and unresolved information.
  It does not approve a stack or write files.
- `implement_stack` consumes explicit canonical catalog IDs in contextual plan
  fields and materializes approved agents and skills. It does not generate
  application source.
- Canonical IDs are the preferred cross-tool contract. Existing aliases remain
  accepted by the compatibility lookup unless a focused implementation finding
  demonstrates an explicit contract conflict.
- `list_stack_catalog` is limited to the four compatibility categories. It
  includes `no-framework` and `no-auxiliary-store`, deduplicated and ordered
  deterministically. It does not expose `no-primary-database`, which is a data
  model selection sentinel rather than a concrete database.
- Unknown technology results should expose structured `available_ids` in
  addition to a human-readable reason.
- Invalid category diagnostics must identify the accepted categories without
  echoing unsafe or malformed caller values.
- Existing project-independent behavior, alias normalization, and accepted
  sentinel semantics must remain intact.

Relevant context:

- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`

## Scope and non-goals

### Included

- A typed engine request/use case/result boundary for catalog listing.
- Dispatcher routing for the catalog-list request.
- MCP `list_stack_catalog` registration with no required arguments.
- Closed, protocol-safe catalog-list output containing category entries with
  canonical `id` and `label`.
- Shared category typing for the compatibility request and MCP declaration.
- Compatibility diagnostics that identify available IDs for an unknown name.
- Safe, category-specific invalid-input messaging.
- Documentation of the three stack tools and their distinct input/output
  contracts.
- Focused catalog, engine, MCP, schema, error, sentinel, and consistency tests.

### Excluded

- Complete stack-combination compatibility approval.
- Version or runtime compatibility evaluation.
- New technology, framework, database, runtime, or frontend catalog entries.
- Renaming existing `implement_stack` fields.
- Removing or changing existing aliases.
- Adding frontend, runtime, or data-model categories to
  `check_stack_compatibility`.
- Application source generation or stack starter templates.
- Filesystem writes, project configuration changes, or registry changes.
- Changes to installer, harness registration, permissions, or unrelated MCP
  tools.
- Automatic invocation of any agent or review gate.

## Permitted files

- `src/harpia/catalog/loader.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/check_stack_compatibility.py`
- `src/harpia/engine/use_cases/list_stack_catalog.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/test_catalog_loader.py`
- `tests/test_catalog_resources.py`
- `tests/test_check_stack_compatibility.py`
- `tests/test_mcp_check_stack_compatibility.py`
- `tests/test_mcp_list_stack_catalog.py`
- `tests/test_mcp_decide_stack.py`
- `tests/test_mcp_implement_stack.py`
- `tests/test_approved_stack_planning.py`
- `README.md`
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final
  `context-reviewer` handoff.

No catalog manifest change is authorized unless an implementation blocker
demonstrates that the existing validated catalog cannot express the approved
contract.

## Acceptance criteria

- [ ] `list_stack_catalog` is exposed through MCP with no required arguments.
- [ ] Its output contains exactly the four approved compatibility categories.
- [ ] Every listed entry has a canonical catalog `id` and human-readable
      `label`.
- [ ] Catalog listing is deterministic and deduplicates shared
      `no-framework` entries.
- [ ] `no-framework` and `no-auxiliary-store` are listed; `no-primary-database`
      is not listed as a concrete database.
- [ ] The MCP schema for `check_stack_compatibility.category` declares the
      accepted enum values.
- [ ] Invalid categories produce a safe diagnostic naming the accepted values.
- [ ] Unknown technology names return `supported: false`, retain the existing
      category/name context, and expose deterministic `available_ids`.
- [ ] Existing supported IDs and aliases continue resolving to the same
      canonical IDs.
- [ ] Ambiguous aliases remain unsupported and never select an entry.
- [ ] `decide_stack`, `check_stack_compatibility`, and `implement_stack` are
      documented with their distinct boundaries and shared canonical IDs.
- [ ] The new and changed MCP outputs remain JSON-safe and do not expose
      internal catalog or skill objects.
- [ ] No complete compatibility approval, application generation, or project
      write is introduced.
- [ ] Focused verification and the complete test suite pass.

## Errors and confirmation behavior

- Existing malformed MCP argument sanitization remains active and must not echo
  raw invalid values.
- Invalid categories use a fixed safe diagnostic listing the four accepted
  categories.
- Unknown technology names remain a structured unsupported result rather than a
  tool execution failure.
- Catalog loading or serialization failures are translated into bounded MCP
  diagnostics without exposing internal exceptions.
- No new confirmation prompt or destructive behavior is introduced.

## Verification

- `.venv/bin/python -m pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/catalog/loader.py src/harpia/engine/requests.py src/harpia/engine/dispatcher.py src/harpia/engine/use_cases/check_stack_compatibility.py src/harpia/engine/use_cases/list_stack_catalog.py src/harpia/adapters/mcp/contracts.py src/harpia/adapters/mcp/translator.py src/harpia/adapters/mcp/server.py tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

Record exact commands, exit codes, warnings, and limitations. Full-suite
verification is a hard gate before review launch or promotion.

## Optional gate selection

- Operator-selected optional gates for the original task:
  `mcp-specialist`, `qa-engineer`.
- Available registered gates passed to selection: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer`.
- The selected gates are limited to MCP protocol/schema translation and
  acceptance/regression verification.
- The `select_gates` MCP attempt failed with
  `Unable to select gates for the supplied project`; this is recorded as a
  governance-tool limitation, not as a passing gate-selection result. The
  operator explicitly selected the two gates manually.
- The mandatory independent reviewer pair and final context review remain
  required.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated until architect consolidation.
- Optional gates: `mcp-specialist`, `qa-engineer`.
- Context reviewer: required after implementation, verification, and review.
- Model-family diversity is not claimed unless independently established.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this task before acting.

## Worktree plan

Not parallelized. The catalog projection, shared category contract, MCP
translation, diagnostics, documentation, and tests share one API boundary and
should be implemented and verified together.

## Risks and open decisions

- FastMCP may validate an enum before entering the tool body; the implementation
  must preserve the approved safe category diagnostic at that boundary.
- Adding `available_ids` changes the compatibility result payload and requires
  corresponding focused MCP assertions.
- The catalog contains nested and repeated framework entries; flattening must
  preserve stable ordering and avoid duplicate IDs.
- Runtimes, frontend modes/technologies, and data models remain outside the
  compatibility-list contract by operator decision.
- Live external harness interoperability and live Ollaya behavior are outside
  this task.

No unresolved operator decision remains for the approved scope.

## Completion evidence

- Implementer report: `python-implementer` reported the bounded implementation
  complete with 52 focused tests, 621 full-suite tests, Ruff, mypy, and diff
  checks passing. This report is not treated as proof without fresh architect
  verification.
- Architect inspection: application changes are limited to the approved catalog,
  engine, MCP adapter, tests, and README paths. The promoted prior task archive
  is an expected governance artifact. No catalog manifest, installer,
  harness, permission, or unrelated MCP application file was changed.
- Fresh verification:
  - `.venv/bin/python -m pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
    — exit 0; 52 passed in 3.33s; no warnings reported.
  - `.venv/bin/python -m pytest`
    — exit 0; 621 passed in 72.92s; no warnings reported.
  - `.venv/bin/python -m ruff check src/harpia/catalog/loader.py src/harpia/engine/requests.py src/harpia/engine/dispatcher.py src/harpia/engine/use_cases/check_stack_compatibility.py src/harpia/engine/use_cases/list_stack_catalog.py src/harpia/adapters/mcp/contracts.py src/harpia/adapters/mcp/translator.py src/harpia/adapters/mcp/server.py tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
    — exit 0; `All checks passed!`.
  - `.venv/bin/python -m mypy`
    — exit 0; `Success: no issues found in 80 source files`.
  - `git diff --check`
    — exit 0; no output.
- Additional schema inspection:
  - `list_stack_catalog` exposes an argument-free input schema and
    `check_stack_compatibility.category` exposes the four-value enum.
  - The inferred output schemas currently allow additional properties; this is
    recorded for independent review against the task's protocol-safety
    contract and is not silently treated as a passing closed-schema assertion.

## Deviation report and operator disposition

### Independent review reports

#### reviewer

- Result: one confirmed Medium deviation.
- Scope: independently inspected the complete diff, task, whitelist,
  acceptance criteria, catalog behavior, MCP schemas, diagnostics, tests, and
  fresh verification.
- Limitation: mypy was not rerun by this reviewer; architect evidence records
  the passing mypy command.

#### reviewer-2

- Result: one confirmed Medium deviation.
- Scope: independently inspected the complete diff, task, whitelist,
  acceptance criteria, protocol schemas, deterministic catalog behavior,
  compatibility consistency, tests, and fresh verification.
- Limitation: no live external harness or Ollaya behavior was applicable.

#### mcp-specialist

- Result: one confirmed Medium deviation.
- Scope: independently inspected MCP input/output schemas, FastMCP behavior,
  translation, serialization, error sanitization, and protocol boundaries.
- Limitation: no live external harness interoperability was applicable.

#### qa-engineer

- Result: no confirmed deviations.
- Scope: independently verified the acceptance behavior, regression suite,
  deterministic catalog listing, sentinels, aliases, diagnostics, output
  safety, and fresh verification evidence.
- Limitation: no live external harness or Ollaya behavior was applicable.

### Consolidated deviation report

Findings are ordered by severity. No Critical or High findings were reported.

#### Medium

##### HARPIA-MCP-STACK-CATALOG-001-MED-001 — MCP output schemas are open

- **Source:** `reviewer`, `reviewer-2`, `mcp-specialist`; independently
  confirmed as the same finding. `qa-engineer` did not report a separate QA
  deviation.
- **File and line:** `src/harpia/adapters/mcp/server.py:295-305` for
  `list_stack_catalog` and `src/harpia/adapters/mcp/server.py:308-319` for
  `check_stack_compatibility`; payload construction at
  `src/harpia/adapters/mcp/translator.py:444-449` and
  `src/harpia/adapters/mcp/translator.py:112-125`.
- **Violated criterion:** The scope requirement for closed, protocol-safe
  catalog output and acceptance criterion requiring changed MCP outputs to
  remain JSON-safe under an explicit contract. The task's approved contract
  requires closed output behavior.
- **Evidence:** Fresh schema inspection reported
  `list_stack_catalog` output as
  `{"type": "object", "additionalProperties": true}` and
  `check_stack_compatibility` output as
  `{"type": "object", "additionalProperties": true}`. Runtime payloads contain
  the intended fields, but the advertised schemas permit undeclared fields and
  arbitrary category keys.
- **Cause:** Both tools use inferred output typing through `@mcp.tool()` without
  explicit closed `output_schema` declarations.
- **Impact:** MCP clients cannot rely on the documented exact categories,
  fields, or nested `id`/`label` structure. Future accidental fields could
  cross the protocol boundary.
- **Potential solution:** Add explicit closed FastMCP output schemas for
  `list_stack_catalog` and `check_stack_compatibility`, requiring the exact
  category and result fields, nested string `id`/`label` entries, the
  `available_ids` array, and `additionalProperties: false` at each object
  level. Add schema assertions and rerun all declared verification.
- **Disposition:** Confirmed deviation; pending operator disposition. Not
  corrected automatically.

### Rejected, duplicate, out-of-scope, and environment observations

- The three reports about open output schemas are consolidated into the single
  finding above; they are not separate deviations.
- QA's absence of an additional finding does not reject the independently
  confirmed protocol-schema deviation.
- Live external harness interoperability and live Ollaya behavior were not
  applicable to this read-only catalog/MCP contract task.
- No catalog manifest, application source generation, project write, installer,
  harness registration, permission, or unrelated MCP change was observed.

### Operator disposition

The operator requested a corrective cycle for
`HARPIA-MCP-STACK-CATALOG-001-MED-001` and explicitly selected no optional
gates for that corrective cycle. The original task is deprecated and must not
be promoted. Its review history is preserved in the archived task record.
