---
signature_version: 2
task_id: HARPIA-STACK-HARNESS-MATERIALIZATION-001
kind: standard
status: promoted
date: '2026-12-04'
module: stack-implementation
objective: Materialize implement_stack agents and skills only for the harness selected
  in the installation's central global configuration.
scope_summary: Use global harness.name as the sole materialization target; preserve
  bounded writes, inventory, and existing-file behavior.
keywords:
- agents
- harness
- implement-stack
- materialization
- skills
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented selected-only harness materialization using the central
  installation configuration. Operator approved promotion with three unresolved test-evidence
  gaps accepted as residuals; no runtime defect was observed.
verification_summary: Focused 53 passed; full suite 462 passed; Ruff, mypy (81 source
  files), and git diff checks passed. Reviewer pair and selected QA/MCP gates completed.
  Context handoff reviewed before promotion.
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-04: “pode lancar o ciclo canonico como gates vamos de qa e mcp specialist”.
- Origin task: none
- Replacement task: none
- Gate selection: The operator explicitly selected `qa-engineer` and `mcp-specialist`.
- Selector attempt: MCP `select_gates` was called with the operator-selected gate IDs and repository directory, but returned `Unable to select gates for the supplied project`. This is not recorded as successful selector evidence. The operator's explicit gate selection remains authoritative.

## Objective

Change `implement_stack` so its agent and skill materialization targets only the
harness selected by `harness.name` in Harpia's installation-wide global
configuration.

## Context and approved decisions

- The current implementation loops over OpenCode, Codex, and Claude Code
  unconditionally in `src/harpia/engine/use_cases/implement_stack.py`.
- `src/harpia/config/global_config.py` defines `load_global_config()` and
  validates the central harness name as OpenCode, Codex, or Claude Code.
- The operator confirmed that the central installation configuration is the
  source of truth for harness selection. Do not select the target from
  project-local `.harpia/project.yml` or add a harness parameter to MCP.
- Harness-specific agent and skill destinations are defined by their
  materialization modules. The existing bounded writer, inventory merge,
  preservation, and rollback behavior must remain in effect.
- Current tests in `tests/test_agent_materialization.py` assert that all three
  harness destinations are created; replace that expectation with selected-only
  behavior.
- Application source scaffolding and dependency installation remain outside
  this task.

## Scope and non-goals

### Included

- Load the validated global configuration in `implement_stack` and use its
  selected harness as the sole agent and skill materialization target.
- Fail before project writes when the central configuration cannot be loaded or
  validated.
- Update focused tests to cover each supported configured harness and verify
  unselected harness destinations are not created or modified.
- Preserve agent selection, skill resolution, project inventory merging,
  idempotency, no-overwrite behavior, and transaction rollback.

### Excluded

- Changes to the MCP tool schema, typed request, catalog, agent/skill registry,
  native materialization formats, or central configuration schema.
- Choosing a harness from project-local metadata or adding a caller-supplied
  harness override.
- Creating application directories/files, framework scaffolds, or installing
  dependencies.
- Persisting stack identity or changing stack-agent selection rules.

## Permitted files

- `src/harpia/engine/use_cases/implement_stack.py`
- `tests/test_agent_materialization.py`
- `tests/test_init.py` only if needed to provide controlled central-config
  fixtures for existing `implement_stack` integration coverage

Any additional file requires prior operator approval.

## Acceptance criteria

- [x] With each supported central harness value, `implement_stack` creates
  agent and skill files only at that harness's native destinations.
- [x] Unselected harness destinations are neither created nor modified.
- [x] Project-local harness metadata does not override the central harness.
- [x] Missing or invalid central configuration fails before any project write.
- [x] Existing agent inventory entries are retained and selected entries are
  merged as before.
- [x] Existing user files remain preserved; repeated application remains
  idempotent.
- [x] Writer failure rollback and symlink/path safety behavior remain covered.
- [x] No application-source scaffold or dependency-installation behavior is
  introduced.

## Verification

- `uv run pytest tests/test_agent_materialization.py tests/test_init.py tests/test_mcp_implement_stack.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy src/harpia`
- `git diff --check`

Record exact commands, exit codes, test counts, warnings, and limitations.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- Do not add, remove, or broaden optional gates without operator authorization.
- The mandatory independent reviewer pair and final context-reviewer remain
  separate from optional gate selection.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, `database-reviewer`, `design-reviewer`.
- Operator-selected optional gates: `qa-engineer`, `mcp-specialist`.
- MCP selector outcome: failed with `Unable to select gates for the supplied project`; direct operator selection is recorded independently.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The implementation and tests share the same bounded files.

## Risks and open decisions

- Existing project tests call the use case without an explicit harness input.
  Tests must supply deterministic central configuration without adding a public
  harness override to the request or MCP contract.
- Projects may have local harness metadata that differs from the current central
  setting. By operator decision, the central setting wins for this operation.

## Completion evidence

### Implementer report

The implementer changed only the permitted implementation and test files.
`implement_stack` now loads the central global configuration and materializes
only for its selected harness. Tests cover each supported harness, central
configuration precedence, failure before writes, and existing inventory and
writer behavior. No commit was made.

### Architect verification

- `uv run pytest tests/test_agent_materialization.py tests/test_init.py tests/test_mcp_implement_stack.py` — exit 0; 53 passed in 46.25s.
- `uv run pytest` — exit 0; 462 passed in 89.74s.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy src/harpia` — exit 0; no issues in 81 source files.
- `git diff --check` — exit 0; clean.

The MCP `select_gates` call returned `Unable to select gates for the supplied
project`. This is recorded as a selector failure, not successful evidence. The
operator directly selected `qa-engineer` and `mcp-specialist`, and that
selection was honored.

### Review and gate evidence

- `reviewer`: no confirmed deviations; independently verified 53 focused tests,
  462 full-suite tests, Ruff, mypy, and diff check.
- `reviewer-2`: confirmed findings F-01 (Medium), F-02 (Low), and F-03 (Low);
  independently verified the same five commands and results.
- `qa-engineer`: confirmed QA-001 (Low), duplicate coverage observation for
  F-01; independently verified the focused suite, full suite (462 passed),
  Ruff, mypy, and diff check.
- `mcp-specialist`: pass; no confirmed MCP boundary regression. It independently
  ran `uv run pytest tests/test_mcp_implement_stack.py` (exit 0; 3 passed) and
  `git diff --check` (exit 0).
- Reviewer model-family identity and diversity were not established; no
  cross-family review claim is made.

The context-reviewer updated `.harpia/context/current_state.md`,
`.harpia/context/architecture.md`, and `.harpia/context/decisions.md`; no
`index.md` or `modules.md` update was warranted. The architect reviewed the
context diff, confirmed it describes central selected-harness materialization
without implying full compatibility approval or source scaffolding, and
corrected its new task reference to the archived task path. Context
`git diff --check` passed; the final combined diff check also passed.

## Deviation report and operator disposition

### Medium — HARPIA-STACK-HARNESS-MATERIALIZATION-001-MED-001 — Existing unselected destinations lack preservation coverage

- **Source:** `qa-engineer` QA-001 and `reviewer-2` F-01 (duplicate reports).
- **File and line:** `tests/test_agent_materialization.py:311-314`.
- **Violated criterion:** Acceptance criterion 2 requires unselected harness
  destinations to be neither created nor modified.
- **Evidence:** Tests verify that unselected harness directories are absent in
  fresh projects, but do not seed existing files in unselected destinations and
  assert their content remains unchanged.
- **Cause:** Coverage exercises only the absent-destination case.
- **Impact:** A regression that modifies an existing unselected destination
  could pass. The implementation structurally plans materialization only for
  the selected harness; no such behavior defect was observed.
- **Potential solution:** Seed existing files under unselected harness
  destinations and assert byte-for-byte preservation and absence from the
  transaction's created paths.
- **Disposition:** Explicitly accepted by the operator as an unresolved
  test-coverage residual; not an observed implementation defect and not
  corrected.

### Low — HARPIA-STACK-HARNESS-MATERIALIZATION-001-LOW-001 — Rollback test retains a vacuous unselected-harness assertion

- **Source:** `reviewer-2` F-02.
- **File and line:** `tests/test_agent_materialization.py:468`.
- **Violated criterion:** The rollback acceptance criterion requires meaningful
  coverage that writer failure removes the selected harness's newly created
  paths.
- **Evidence:** The test selects OpenCode but asserts `.claude` is absent after
  failure; the Claude destination is never planned under selected-only behavior.
- **Cause:** The old all-harness assertion was not adapted after the behavior
  change.
- **Impact:** This assertion does not prove rollback for the selected harness.
  Other assertions still check restored project config, and the subsequent
  symlink case uses `.opencode`; rollback behavior is not otherwise reported as
  broken.
- **Potential solution:** Assert the selected `.opencode` destination was
  removed after the injected write failure.
- **Disposition:** Explicitly accepted by the operator as an unresolved
  test-quality residual; not a runtime defect and not corrected.

### Low — HARPIA-STACK-HARNESS-MATERIALIZATION-001-LOW-002 — Central-config failure test does not exercise the real loader failure

- **Source:** `qa-engineer` warning and `reviewer-2` F-03.
- **File and line:** `tests/test_agent_materialization.py:352-385`.
- **Violated criterion:** Acceptance criterion 4 covers missing or invalid central
  configuration failing before project writes.
- **Evidence:** The test replaces `load_global_config` with a stub that raises a
  synthetic `ValueError`; it does not drive a missing or invalid file through
  the real loader and use-case boundary.
- **Cause:** The test isolates call ordering by replacing the loader.
- **Impact:** The code invokes the loader before project processing, and the
  loader's validation is separately implemented, but this exact integration
  behavior lacks direct test evidence.
- **Potential solution:** Exercise `implement_stack` with a real
  `GlobalConfigError` produced by a missing or invalid temporary global-config
  file, while asserting no project writes.
- **Disposition:** Explicitly accepted by the operator as an unresolved
  evidence gap; not an observed runtime defect and not corrected.

### Informational — HARPIA-STACK-HARNESS-MATERIALIZATION-001-INFO-001 — MCP error-path coverage opportunity

- **Source:** `mcp-specialist`.
- **File and line:** `tests/test_mcp_implement_stack.py:15-48`.
- **Criterion:** None; this is an optional coverage observation, not a task
  acceptance failure.
- **Evidence:** The MCP routing test stubs dispatch and does not exercise a real
  global-config failure through the adapter. Use-case failure ordering is
  tested separately, and MCP errors remain sanitized in the adapter.
- **Cause:** Existing MCP tests focus on translation, result shape, and
  dispatch/error boundaries using stubs.
- **Impact:** No confirmed protocol or adapter regression.
- **Potential solution:** Optionally add an adapter test for sanitized
  propagation of a central-config failure in future MCP error-path coverage.
- **Disposition:** Out of scope and non-blocking; no MCP change is indicated by
  this review.

### Informational — HARPIA-STACK-HARNESS-MATERIALIZATION-001-INFO-002 — Current-state context is stale for harness selection

- **Source:** `reviewer-2` O-05.
- **File and line:** `.harpia/context/current_state.md:10-13`.
- **Criterion:** No implementation acceptance criterion is violated; the
  factual context is expected to reflect the promoted implementation.
- **Evidence:** The current-state summary says `implement_stack` materializes
  agents and skills for OpenCode, Codex, and Claude Code, while this changeset
  makes the installation's central harness the sole target.
- **Cause:** The context predates this behavior change.
- **Impact:** The context will be inaccurate if this change is promoted without
  a factual handoff.
- **Potential solution:** Have the required context-reviewer handoff update
  affected context after operator approval and before promotion.
- **Disposition:** Resolved as a documentation observation by the final
  context-reviewer handoff; architect reviewed the diff.

## Operator disposition

On 2026-12-04, after receiving the consolidated deviation report and confirming
that the new tests use temporary project roots and do not write to real project
repositories, the operator approved promotion with the following unresolved
coverage findings accepted as residuals:

- `HARPIA-STACK-HARNESS-MATERIALIZATION-001-MED-001`
- `HARPIA-STACK-HARNESS-MATERIALIZATION-001-LOW-001`
- `HARPIA-STACK-HARNESS-MATERIALIZATION-001-LOW-002`

These are accepted test-evidence gaps, not corrected findings and not observed
runtime defects. The final context-reviewer handoff completed, its context-only
diff was reviewed by the architect, and the task was promoted. No commit or push
was made.
