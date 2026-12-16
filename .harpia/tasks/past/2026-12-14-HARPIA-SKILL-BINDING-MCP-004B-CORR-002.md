---
signature_version: 2
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
kind: corrective
status: promoted
date: '2026-12-14'
module: agents/materialization/filesystem/mcp
objective: Correct the remaining skill-binding baseline, native-target safety, and
  receipt/contract findings from HARPIA-SKILL-BINDING-MCP-004B-CORR-001.
scope_summary: Unify init/bind baselines, enforce no-follow and write-boundary ownership
  checks, correct receipts/diagnostics/tests, and document accepted concurrency/interruption
  limits.
keywords:
- baseline
- binding
- corrective
- filesystem
- receipt
origin_task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
replacement_task: null
accepted_findings:
- corr-baseline-001
- corr-cas-race-001
- corr-diagnostic-001
- corr-evidence-001
- corr-interruption-001
- corr-lifecycle-race-001
- corr-ownership-001
- corr-receipt-001
- corr-symlink-read-001
result_summary: Corrective cycle completed the accepted skill-binding baseline, filesystem
  safety, receipt/diagnostic, documentation, and test-evidence fixes. The operator
  approved promotion with five Low/Informational residual findings and no new corrective
  cycle.
verification_summary: 'Focused correction perimeter passed; final architect gate:
  uv run pytest -q 1548 passed in 13m40.09s, uv run ruff check . passed, uv run mypy
  passed. Independent reviewers and selected MCP/filesystem/system gates were consolidated;
  final context-reviewer handoff completed and its diff was validated.'
source_path: null
---

# HARPIA-SKILL-BINDING-MCP-004B-CORR-002 — Final corrective scope

## Lifecycle events

events: []

## Status and authorization

- Status: active.
- Type: corrective.
- Authorization: The operator requested this corrective cycle on 2026-12-14.
- Origin task: `HARPIA-SKILL-BINDING-MCP-004B-CORR-001`
- Replacement task: none.

## Objective

Close the remaining skill-binding defects through three focused axes without
building a general transaction, locking, or power-loss recovery framework.

## Correction axes

### Axis 1 — Canonical baseline generation

- Make planner/adopter ownership baselines use the exact renderer that produced
  their files during `harpia init` and prepared-project materialization.
- Preserve byte-identical ownership checks for stack-component agents.
- Add end-to-end tests that initialize/materialize planner and adopter, then
  bind each successfully; modified files must still fail closed.

### Axis 2 — Native target and metadata read/write safety

- Read existing agent targets and project metadata with no-follow descriptor
  semantics before trusting their bytes.
- Carry verified agent baseline bytes as `expected_bytes` to the bounded writer.
- Anchor project configuration expected bytes to the same semantic snapshot that
  produced the parsed configuration.
- Keep symlink, special-file, user-edit, and deterministic conflict behavior
  fail closed.
- Do not add a general lock/journal system or durable power-loss recovery.
  Concurrent phase overlap and process-kill recovery remain documented
  limitations; the supported lifecycle remains sequential.

### Axis 3 — Receipts, diagnostics, and evidence

- Do not report rewritten `project.yml` as preserved; expose only an accurate
  closed receipt shape.
- Report a clear one-time-binding refusal when a second target agent is
  requested after completion.
- Remove or rewrite the misleading signature-only composition test.
- Add focused tests for the final receipt and diagnostic contracts.

## Correction loop

- Named implementer: `backend-developer`.
- The implementer runs focused tests only and does not run the full repository
  suite.
- The architect inspects the complete diff and runs focused checks after each
  implementer result. If any axis remains incomplete, the architect appends
  the remaining scope and delegates the same implementer again.
- Only after the architect finds no remaining issue will the full suite run,
  application/test files freeze, and the same gates launch:
  `mcp-protocol-reviewer`, `filesystem-reviewer`, and
  `system-design-reviewer`, plus the independent reviewer pair.

## Excluded

- New skills, registry/catalog changes, stage-006 work, or unrelated cleanup.
- A general concurrency lock/journal framework.
- Durable process-kill or power-loss recovery beyond ordinary bounded-writer
  rollback.
- Backward-compatibility migration or a second binding file.
- Permission-model changes.

## Permitted files

- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/bind_skills.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/config/project_origin.py` and
  `src/harpia/config/project_config.py` only for binding read safety
- `src/harpia/scaffolding/writer.py`
- `src/harpia/adapters/mcp/translator.py`
- `tests/test_skill_binding_mcp.py`
- `tests/test_project_config.py`
- `tests/test_project_origin.py`
- `tests/test_project_writer.py`
- `tests/test_architect_cycle_contract.py`
- `docs/mcp-interface.md`
- `.harpia/context/**` only through final context-reviewer maintenance

Do not modify registry, catalog, skill package bodies, or stage-006 content.

## Acceptance criteria

- [ ] Planner/adopter bindings succeed against pristine files produced by
      `harpia init` and reject modified/unowned files.
- [ ] Agent and project metadata reads do not follow unsafe symlink targets,
      and expected-byte checks reach the actual replacement boundary.
- [ ] Receipts distinguish changed and preserved paths accurately.
- [ ] One-time binding refusal uses the correct diagnostic.
- [ ] Misleading signature-only evidence is removed or rewritten.
- [ ] The focused correction perimeter passes before the architect full suite.
- [ ] Concurrency overlap and abrupt process termination limitations are
      documented and not presented as guaranteed behavior.

## Verification

### Implementer perimeter

- Focused binding, materialization, project-origin, writer, MCP, and contract
  tests via `uv run pytest <files> -q`.

### Architect gate

- Inspect all three axes and run the complete focused perimeter.
- If incomplete, append scope and repeat delegation.
- After completion: `uv run pytest`, `uv run ruff check .`, `uv run mypy`.

## Architect correction analysis — blocking FIFO

- The architect confirmed that the focused perimeter hangs at
  `test_symlink_and_special_agent_targets_are_rejected_before_read`.
- Root cause: `_read_native_regular_bytes` calls `os.open(... O_RDONLY |
  O_NOFOLLOW ...)` before `fstat`.
- A FIFO blocks in that open even with `O_NOFOLLOW`, so the planned
  regular-file check is unreachable.
- Required correction: open native targets with `O_NONBLOCK` (and
  `O_NOFOLLOW`), `fstat` the descriptor before reading, and reject every
  non-regular target immediately.
- Add/keep deterministic timeout evidence for the FIFO case; the test must
  fail closed without blocking the suite.
- No full suite or review cycle may start until the focused perimeter completes
  without intervention.
- Architect rerun after FIFO correction and test simplification:
  `uv run pytest -q` without an external timeout — exit 0, 1548 passed in
  13m40.09s.

## Final corrective review submissions

- `resume_findings` returned three participants actually present:
  - `reviewer`: 3 findings, SHA-256
    `eae13193a5a07a1d0344eb22fbb95c0a1ef51a2e16e147ac46ce53c93f6efac4`.
  - `reviewer-2`: 1 finding, SHA-256
    `9fd39b5a93b60258c82d5280c98fcfe94696512b9da10f7deab78b566ef1852c`.
  - `mcp-protocol-reviewer`: 1 finding, SHA-256
    `9f0e5086e82d4d02ee1b5626bd76b58449c0c9c7d5393e35d857583052deccb7`.
- `filesystem-reviewer` and `system-design-reviewer` completed their gates
  without submitting a participant batch because they found no applicable
  confirmed finding; they are not inferred as present participants.
- Corrected advisory submission returned `human_review_required` for all five
  consolidated entries, with no automatic correction or promotion.

## Operator disposition: approve with accepted residual findings

- On 2026-12-14 the operator explicitly approved promotion with the following
  accepted residuals and requested no new corrective cycle:
  - `CORR002-SPECIAL-BLOCK-001` (Low)
  - `CORR002-MCP-DIAGNOSTIC-001` (Low)
  - `CORR002-EVIDENCE-INIT-001` (Low)
  - `CORR002-DIAGNOSTIC-PATH-001` (Informational)
  - `CORR002-RECEIPT-CHANGED-001` (Informational)
- The next step is the final `context-reviewer` handoff, architect validation
  of its context diff, and then `promote_task`.
- Architect lint after that rerun:
  `uv run ruff check .` — exit 0, all checks passed.
- Architect types after that rerun:
  `uv run mypy` — exit 0, no issues found in 102 source files.
- Application and test files are frozen for the final corrective review.
- Operator decision after the FIFO analysis: remove the dedicated FIFO
  deadline test rather than pay its runtime/complexity cost for a hypothetical
  local concurrency scenario. The symlink target test and production
  `O_NONBLOCK` hardening remain.
