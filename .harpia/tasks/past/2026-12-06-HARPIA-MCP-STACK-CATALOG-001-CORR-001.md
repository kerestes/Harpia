---
signature_version: 2
task_id: HARPIA-MCP-STACK-CATALOG-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-06'
module: adapters.mcp
objective: Close the MCP output schemas for list_stack_catalog and check_stack_compatibility.
scope_summary: Add explicit closed FastMCP output schemas, assert the published contracts,
  and rerun the bounded verification.
keywords:
- catalog
- mcp
- output-contract
- schema
origin_task: .harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001.md
replacement_task: null
accepted_findings:
- harpia-mcp-stack-catalog-001-med-001
result_summary: Corrected the accepted Medium MCP output-schema finding by publishing
  explicit closed schemas for both catalog tools.
verification_summary: 15 focused tests, 54 extended tests, 623 full-suite tests, Ruff,
  mypy, diff check, independent reviews, and final context handoff passed.
source_path: .harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001.md
---

# Corrective task: Close MCP stack-catalog output schemas

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-authorized
    date: '2026-12-06'
    summary: >-
      The operator authorized a corrective cycle limited to the accepted Medium
      finding HARPIA-MCP-STACK-CATALOG-001-MED-001.
  - type: origin-task-archived
    date: '2026-12-06'
    summary: >-
      The original task was marked deprecated and archived without rewriting
      its review history.
    origin_task: .harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001.md
  - type: task-signature-created
    date: '2026-12-06'
    summary: >-
      The corrective task header was produced by the Harpia sign_task operation
      before the task body was authored.
  - type: optional-gates-selected
    date: '2026-12-06'
    summary: >-
      The operator explicitly selected no optional gates for this corrective
      cycle. The mandatory independent reviewer pair remains required.
    selected_gates: []
  - type: gate-selection-tool-failure
    date: '2026-12-06'
    summary: >-
      The architect attempted the Harpia select_gates operation with an empty
      available-gate list, but the operation failed with "Unable to select gates
      for the supplied project". The operator's explicit no-gates decision is
      retained; the failed tool call is not evidence that gate selection passed.
  - type: implementation-complete
    date: '2026-12-06'
    summary: >-
      The named python implementer completed the corrective whitelist without
      commits, pushes, or unrelated task-history edits. The architect inspected
      the changed paths and retained the correction for independent review.
  - type: independent-review-complete
    date: '2026-12-06'
    summary: >-
      Reviewer and reviewer-2 completed isolated read-only reviews of the
      corrective repository, task, accepted finding, whitelist, acceptance
      criteria, and fresh verification evidence. Neither reviewer reported a
      confirmed deviation; both confirmed that the accepted output-schema
      finding is corrected.
  - type: operator-disposition
    date: '2026-12-06'
    summary: >-
      The operator approved promotion after the corrective implementation,
      fresh verification, and two independent reviews reported no confirmed
      deviations.
  - type: context-review
    date: '2026-12-06'
    summary: >-
      The context-reviewer updated current_state.md, architecture.md,
      modules.md, and decisions.md with the final catalog-tool and closed-schema
      facts. The architect reviewed the context-only diff, including the
      follow-up module-map and MCP-summary correction, and found it factual,
      scoped, and consistent. index.md required no change.
  - type: promotion
    date: '2026-12-06'
    summary: >-
      The corrective task was promoted after the accepted origin finding was
      corrected, verification passed, isolated mandatory reviews reported no
      confirmed deviations, the operator approved promotion, and the final
      context handoff was validated.
```

## Status and authorization

- Status: promoted.
- Type: corrective.
- Authorization: The operator explicitly authorized this corrective cycle on
  2026-12-06.
- Origin task: `.harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001.md`.
- Replacement task: none.
- Accepted finding: `HARPIA-MCP-STACK-CATALOG-001-MED-001`.
- Task-authoring skill: loaded before authoring the original and corrective
  task records.
- Optional gates: none, by explicit operator decision.
- The empty-list `select_gates` MCP attempt failed with
  `Unable to select gates for the supplied project`; this is recorded as a
  governance-tool limitation and does not change the operator's explicit
  no-gates selection.

## Origin finding and objective

The origin task's independent reviews confirmed that the MCP output schemas for
`list_stack_catalog` and `check_stack_compatibility` were inferred as open
objects with `additionalProperties: true`, despite the approved closed-output
contract.

Correct only that finding by publishing explicit closed FastMCP output schemas
and adding regression assertions for the advertised contracts.

## Scope and non-goals

### Included

- Explicit closed output schema for `list_stack_catalog`.
- Explicit closed output schema for `check_stack_compatibility`.
- Fixed category keys and nested `id`/`label` entry schema for catalog output.
- Exact compatibility result fields, nullable fields, and `available_ids`
  schema.
- `additionalProperties: false` at every output object level.
- Focused schema regression tests.
- Rerunning the required focused and complete verification.

### Excluded

- Any change to catalog contents or catalog resolution.
- Any change to `list_stack_catalog` category scope, sentinel handling, aliases,
  or deterministic ordering.
- Any change to compatibility behavior or error messages except what is needed
  to satisfy the output schema.
- Any change to `decide_stack` or `implement_stack`.
- Any new MCP tool or input schema.
- Complete stack-combination compatibility approval.
- Application source generation, project writes, installer, harness, permission,
  or unrelated MCP changes.
- Optional review gates.

## Permitted files

- `src/harpia/adapters/mcp/server.py`
- `tests/test_mcp_check_stack_compatibility.py`
- `tests/test_mcp_list_stack_catalog.py`
- `tests/test_mcp_server.py`
- `.harpia/tasks/current.md`
- Affected `.harpia/context/**` files only through the final
  `context-reviewer` handoff.

No other application or catalog files are authorized.

## Acceptance criteria

- [ ] `list_stack_catalog` advertises an explicit closed output schema.
- [ ] Its output schema requires exactly `categories`.
- [ ] `categories` requires exactly `language`, `framework`, `database`, and
      `auxiliary_store`.
- [ ] Each catalog category is an array of objects requiring exactly string
      `id` and `label`.
- [ ] `check_stack_compatibility` advertises an explicit closed output schema.
- [ ] Its output schema requires exactly `category`, `name`, `supported`,
      `canonical_id`, `reason`, and `available_ids`.
- [ ] Nullable output fields and the `available_ids` string array are declared
      explicitly.
- [ ] Every object in both schemas sets `additionalProperties: false`.
- [ ] Existing focused behavior and the complete test suite remain passing.
- [ ] No origin-task finding remains unresolved within this corrective scope.

## Error and confirmation behavior

- No new confirmation or destructive behavior is introduced.
- Existing safe diagnostics and runtime payload values remain unchanged.
- Schema inspection failures must fail the focused tests rather than being
  silently accepted.

## Verification

- `.venv/bin/python -m pytest tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_server.py`
- `.venv/bin/python -m pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/adapters/mcp/server.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_server.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

Record exact commands, exit codes, warnings, and limitations. The complete
suite remains a hard gate before review launch or promotion.

## Optional gate selection

- Operator-selected optional gates: none.
- The mandatory independent reviewer pair remains required.
- No `mcp-specialist` or `qa-engineer` gate is selected for this corrective
  scope, by explicit operator decision.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated until architect consolidation.
- Optional gates: none.
- Context reviewer: required after implementation, verification, and review.
- Model-family diversity is not claimed unless independently established.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this task before acting.

## Worktree plan

Not parallelized. The two output schemas and their MCP assertions share one
adapter boundary and one corrective finding.

## Risks and open decisions

- FastMCP schema syntax must remain compatible with the installed version.
- The corrective change must not alter runtime payload values or unrelated
  inferred tool schemas.
- Live external harness and Ollaya interoperability remain outside scope.

No unresolved operator decision remains for this corrective scope.

## Completion evidence

- Implementer report: `python-implementer` reported the corrective implementation
  complete with 15 focused MCP tests, 54 extended catalog/MCP tests, 623 full
  suite tests, Ruff, mypy, and diff checks passing. This report is not treated
  as proof without fresh architect verification.
- Architect inspection: corrective application changes are limited to
  `src/harpia/adapters/mcp/server.py`; corrective test changes are limited to
  `tests/test_mcp_check_stack_compatibility.py`,
  `tests/test_mcp_list_stack_catalog.py`, and `tests/test_mcp_server.py`.
  Existing origin-task changes and archived governance records remain present;
  no new catalog, engine, installer, harness, permission, or unrelated MCP
  changes were introduced by the corrective implementation.
- Fresh verification:
  - `.venv/bin/python -m pytest tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_server.py`
    — exit 0; 15 passed in 1.16s; no warnings reported.
  - `.venv/bin/python -m pytest tests/test_catalog_loader.py tests/test_catalog_resources.py tests/test_check_stack_compatibility.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_decide_stack.py tests/test_mcp_implement_stack.py tests/test_approved_stack_planning.py`
    — exit 0; 54 passed in 3.43s; no warnings reported.
  - `.venv/bin/python -m pytest`
    — exit 0; 623 passed in 72.54s; no warnings reported.
  - `.venv/bin/python -m ruff check src/harpia/adapters/mcp/server.py tests/test_mcp_check_stack_compatibility.py tests/test_mcp_list_stack_catalog.py tests/test_mcp_server.py`
    — exit 0; `All checks passed!`.
  - `.venv/bin/python -m mypy`
    — exit 0; `Success: no issues found in 80 source files`.
  - `git diff --check`
    — exit 0; no output.
- Direct MCP schema inspection:
  - `list_stack_catalog` now advertises fixed `categories`, all four required
    category keys, nested required `id`/`label`, and
    `additionalProperties: false` at each object level.
  - `check_stack_compatibility` now advertises the exact required result
    fields, nullable fields, `available_ids`, the category enum, and
    `additionalProperties: false`.

## Deviation report and operator disposition

### Independent review reports

#### reviewer

- Result: no confirmed deviations.
- Scope: inspected the corrective diff, task, archived origin, whitelist,
  acceptance criteria, explicit output schemas, nested closure, tests, and
  fresh verification.
- Limitation: live external harness and Ollaya interoperability were not
  applicable to this corrective MCP schema task.

#### reviewer-2

- Result: no confirmed deviations.
- Scope: independently inspected the repository, corrective diff, origin
  finding, runtime contracts, whitelist, schema closure, focused assertions,
  and complete verification.
- Limitation: the full working tree includes the archived origin-task changes,
  but the corrective application and test changes remain within the
  corrective whitelist; live external interoperability was not applicable.

### Consolidated deviation report

No Critical, High, Medium, Low, or Informational deviations were confirmed.

- The accepted origin finding
  `HARPIA-MCP-STACK-CATALOG-001-MED-001` is corrected.
- `list_stack_catalog` has a closed schema with exact categories and nested
  `id`/`label` objects.
- `check_stack_compatibility` has a closed schema with exact required fields,
  nullable fields, the category enum, and `available_ids`.
- Every relevant output object level sets `additionalProperties: false`.
- Corrective changes remain within the authorized application/test whitelist.

### Rejected, duplicate, out-of-scope, and environment observations

- No duplicate or contradictory review findings were reported.
- The archived origin implementation changes are expected baseline history and
  are not corrective-scope changes.
- Live external harness and Ollaya interoperability were not applicable.

### Operator disposition

The operator approved promotion on 2026-12-06. The accepted origin finding is
corrected, no residual findings were accepted, and the final context-only diff
was reviewed by the architect.
