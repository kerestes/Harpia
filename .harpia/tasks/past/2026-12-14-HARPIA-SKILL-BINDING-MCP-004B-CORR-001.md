---
signature_version: 2
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
kind: corrective
status: deprecated
date: '2026-12-14'
module: engine/mcp/skills/agents/filesystem
objective: Correct all accepted findings from HARPIA-SKILL-BINDING-MCP-004B across
  binding lifecycle, two-phase composition, filesystem safety, contract/test evidence,
  and governance records.
scope_summary: Fix retry/lifecycle marker, preserve phase-one composition, harden
  target ownership/type and config writes, complete MCP docs/tests, and align task
  records before re-review.
keywords:
- binding
- composition
- corrective
- filesystem
- idempotency
- mcp
origin_task: HARPIA-SKILL-BINDING-MCP-004B
replacement_task: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
accepted_findings:
- bind-composition-001
- bind-concurrency-001
- bind-contract-001
- bind-evidence-001
- bind-filesystem-001
- bind-filesystem-002
- bind-inventory-001
- bind-model-001
- bind-retry-001
- bind-scope-001
result_summary: Corrective cycle addressed lifecycle, composition, filesystem atomicity,
  marker consistency, contracts, tests, and governance. The corrective review found
  a new grouped set of baseline, no-follow, write-boundary, receipt, and evidence
  issues; the operator authorized a second corrective cycle limited to those axes.
verification_summary: 'Final architect gate: 1541 tests passed in 14m02.09s; ruff
  and mypy passed. Corrective reviews and gates submitted findings; no automatic correction
  or promotion occurred.'
source_path: null
---

# HARPIA-SKILL-BINDING-MCP-004B-CORR-001 — Corrective cycle

## Lifecycle events

events: []

## Status and authorization

- Status: active.
- Type: corrective.
- Authorization: The operator requested correction of all findings from
  `HARPIA-SKILL-BINDING-MCP-004B` on 2026-12-14.
- Origin task: `HARPIA-SKILL-BINDING-MCP-004B`
- Replacement task: none.

## Objective

Correct every accepted finding from the original skill-binding cycle before
running a new review cycle. Keep the two-phase lifecycle explicit:
`implement_stack` creates the fixed baseline once; `bind_skills` creates the
confirmed project extension once; a successful bind marks the project so a
later `implement_stack` call fails closed rather than rebuilding stale state.

## Correction axes

### Axis 1 — Binding lifecycle and idempotency

- Preserve the existing binding on an identical retry.
- Keep project.yml byte-identical on an identical retry.
- Continue rejecting divergent binding for the same target.
- Persist an explicit binding-completed marker in the existing project config.
- Make a later `implement_stack` call fail closed after binding, before writes.
- Add tests for identical retry, divergent retry, marker persistence, and
  post-bind implement_stack refusal.

### Axis 2 — Two-phase composition and inventory

- Preserve the complete phase-one approved-stack composition while adding bound
  skills in phase two.
- Ensure bound materialization and `agent_inventory` represent the same final
  composition.
- Ensure declared dependencies/conflicts are evaluated across role,
  approved-stack, bound, contextual, and verification groups.
- Add an end-to-end test for stack materialization followed by binding.

### Axis 3 — Filesystem safety and ownership

- Reject symlinks, FIFOs, and other non-regular targets before any read.
- Replace an existing generated agent file only when its current bytes are
  byte-identical to the canonical phase-one generated baseline.
- Preserve and report a closed conflict for user-modified or unowned files.
- Do not add a separate ownership file or migration format.
- Harden project.yml replacement against the identified write-boundary race
  within the bounded binding operation, or fail closed with a deterministic
  conflict.
- Add isolated tests for symlink, special-file, modified-target, and config
  conflict behavior.

### Axis 4 — Contract and evidence completeness

- Update `docs/mcp-interface.md` with `list_skills` and `bind_skills`, including
  read/write classification and the restart/`architect` handoff.
- Add focused tests for definition binding, bound permission preservation,
  deterministic composition order, planner/adopter two-phase wording, and the
  lifecycle marker.
- Replace signature-only composition assertions with observable plan assertions.

### Axis 5 — Governance records

- Include `src/harpia/skills/__init__.py` and
  `src/harpia/skills/materialization.py` in the active correction perimeter.
- Record the operator-authorized normalization from
  `mimo/mimo-V2.6-pro` to `mimo/mimo-v2.6-pro`, successful reviewer submission,
  and absent harness attestation.
- Preserve the original findings bundle; do not rewrite archived history.

## Correction loop

- Named implementer: `backend-developer`.
- The implementer runs focused correction tests only and does not run the
  complete repository suite.
- After each implementer result, the architect independently inspects the full
  diff and runs the declared correction checks.
- If any correction axis is incomplete, the architect appends the remaining
  scope to this task and calls the same implementer again.
- The architect does not launch reviewers or optional gates while any axis is
  incomplete.
- Only after the architect determines every axis complete does the architect
  run the full suite once, freeze application/test files, and launch the
  independent reviewers and the already authorized gates:
  `mcp-protocol-reviewer`, `filesystem-reviewer`, and
  `system-design-reviewer`.

## Scope and non-goals

### Included

- All correction axes above and their focused tests.
- Existing project configuration, composition, materialization, MCP, agent
  contract, documentation, and bounded-writer paths needed to satisfy them.

### Excluded

- New skill content, registry redesign, catalog changes, stage-006 work, or
  unrelated cleanup.
- A second binding file, backward-compatibility migration, or generic hot
  reload.
- Automatic semantic skill selection or permission-model changes.

## Permitted files

- `src/harpia/engine/use_cases/bind_skills.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/config/project_config.py`
- `src/harpia/skills/composition.py`
- `src/harpia/skills/contextual.py`
- `src/harpia/skills/__init__.py`
- `src/harpia/skills/materialization.py`
- `src/harpia/agents/planning.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `libraries/agents/planner.md`
- `libraries/agents/adopter.md`
- `docs/mcp-interface.md`
- Focused correction tests, including existing contract and binding tests

Do not modify `libraries/skills/registry.yml`, catalog resources, skill
package bodies, or stage-006 content.

## Acceptance criteria

- [ ] All ten accepted findings from the origin task are corrected or
      explicitly covered by the lifecycle decision recorded above.
- [ ] Binding retry and post-bind implement_stack behavior are deterministic
      and fail closed as specified.
- [ ] Phase-two materialization preserves all phase-one stack skills and
      inventory state.
- [ ] Unsafe or user-modified native targets are never read/followed/
      overwritten silently.
- [ ] MCP documentation and focused evidence cover the new surface and the
      correction behavior.
- [ ] The corrected full suite, Ruff, and mypy pass before review launch.

## Verification

### Implementer task-perimeter tests

- Focused binding, project-config, composition, materialization, MCP, contract,
  and filesystem tests via `uv run pytest <files> -q`.
- No complete repository suite by the implementer.

### Architect pre-review checks

- Inspect the complete diff and every correction axis.
- Run all focused correction tests.
- If incomplete, append scope and repeat implementer delegation.

### Architect final gate

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`

The full suite is run only after the architect's correction analysis is
complete and application/test files are then frozen for review.

## Architect correction analysis — iteration 1

- Focused correction perimeter:
  `uv run pytest tests/test_project_config.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_materialization.py tests/test_mcp_skills.py tests/test_skill_binding_mcp.py tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_dev_setup.py tests/test_architect_cycle_contract.py -q`
  — exit 0, 303 passed, 11m17.93s.
- Remaining issue found by architect inspection:
  `_replace_config_if_unchanged` writes `.harpia/project.yml` in place with
  `ftruncate`/`write` rather than through the bounded writer's atomic
  temporary-file replacement. This satisfies a narrow compare-and-swap check
  but leaves a crash/partial-write window and bypasses the task's bounded
  project-file transaction boundary.
- Required correction: preserve the expected-byte/no-follow/concurrency
  protection while applying the project-config update through a recoverable
  bounded atomic write path; add focused failure evidence showing that a
  write failure or interruption does not leave a truncated project config or
  an unpaired native materialization.
- Review launch remains blocked until this issue is corrected and the
  architect repeats the focused perimeter inspection.

## Architect correction analysis — iteration 2

- Additional state-consistency issue found during diff inspection:
  `ProjectConfig` permits non-empty `skill_bindings` while
  `skill_binding_completed` remains false. That invalid state bypasses the
  marker fast path and can re-enter the binding reconstruction path.
- Required correction: validate the marker/binding invariant at project-config
  load time (`bindings present` iff `skill_binding_completed`), add focused
  malformed-state tests, and preserve fail-closed behavior.
- Review launch remains blocked until this correction is implemented and the
  focused perimeter is rerun.

## Architect correction analysis — final

- The final diff was inspected after iterations 1 and 2.
- All five correction axes are represented in the implementation:
  lifecycle/idempotency and marker blocking, phase-two composition/inventory,
  filesystem ownership/type safety and atomic project persistence, MCP
  contract/focused evidence, and governance records.
- The project-config marker invariant is now fail-closed in the model.
- Final focused correction perimeter:
  `uv run pytest tests/test_project_config.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_materialization.py tests/test_mcp_skills.py tests/test_skill_binding_mcp.py tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_dev_setup.py tests/test_architect_cycle_contract.py -q`
  — exit 0, 306 passed, 12m24s.
- No additional implementation correction was identified by the architect.
- The complete repository suite and the corrective review cycle remain
  intentionally unrun and are the next gated steps.

## Architect final correction gate

- Corrective full suite:
  `uv run pytest` — exit 0, 1541 passed, 14m02.09s.
- Architect lint:
  `uv run ruff check .` — exit 0, all checks passed.
- Architect types:
  `uv run mypy` — exit 0, no issues found in 102 source files.
- The architect found no remaining correction issue before this gate.
- Application and test files are now frozen for the corrective review cycle.
  Any later authorized application/test change invalidates this evidence and
  requires another architect-owned full-suite run.

## Corrective review submissions

- `resume_findings` returned five participants:
  - `reviewer`: 5 findings, report persisted under
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B-CORR-001/reviewer.md`,
    SHA-256 `a5e5617bd6094792913fbacee2a44a97d3fe30d88a21813a703703e6feff1290`.
  - `reviewer-2`: 1 finding, report persisted under
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B-CORR-001/reviewer-2.md`,
    SHA-256 `8eb5ef5ba1d6edb88d6ebcb45b0260e82c6dcf5e54bf4ceeddcd5d8b6d88caa0`.
  - `mcp-protocol-reviewer`: 1 finding, report persisted under
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B-CORR-001/mcp-protocol-reviewer.md`,
    SHA-256 `a8a72f7add3faa85b0adb6f9f9f326ac4c50b6e690dd0af41fa7292c9f4d0`.
  - `filesystem-reviewer`: 4 findings, report persisted under
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B-CORR-001/filesystem-reviewer.md`,
    SHA-256 `509acb6b56d72481e99e6c28eb41bc9c1c409ece82f8a5b1d99cd26f23df6d30`.
  - `system-design-reviewer`: 1 finding, report persisted under
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B-CORR-001/system-design-reviewer.md`,
    SHA-256 `3a6fb3c284269da452d7e33850af3009754439285cdbab7a04e86af60406eb5e`.
- The corrected advisory submission returned `human_review_required` for all
  nine consolidated entries, with no automatic correction or promotion.

## Operator disposition: second corrective cycle requested

- On 2026-12-14 the operator requested another corrective cycle with the same
  gates: `mcp-protocol-reviewer`, `filesystem-reviewer`, and
  `system-design-reviewer`.
- Accepted correction axes:
  1. **Baseline generation:** make planner/adopter ownership baselines match
     the actual `harpia init` renderers and add real init-to-bind tests.
  2. **Native target safety:** add no-follow descriptor reads, write-boundary
     expected-byte checks, and metadata preflight before project-state reads.
  3. **Receipts and contracts:** correct updated/preserved reporting, the
     one-time-binding diagnostic, and the remaining misleading composition
     test.
- Explicitly accepted as out of scope for this cycle:
  - a general lock/journal system for concurrent `implement_stack` and
    `bind_skills`;
  - power-loss/process-kill durable recovery beyond ordinary bounded-writer
    rollback.
- The sequential lifecycle contract remains:
  `implement_stack` → `bind_skills` → harness restart.
