---
signature_version: 2
task_id: HARPIA-INIT-PERMISSION-UX-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-04'
module: adapters/cli
objective: Correct the misleading permission-summary description for direct_agent_installation_access.
scope_summary: Change only the direct_agent_installation_access summary wording and
  add a focused regression assertion.
keywords:
- correction
- description
- init
- permission
- summary
origin_task: HARPIA-INIT-PERMISSION-UX-001
replacement_task: null
accepted_findings:
- r2-002
result_summary: Corrected the direct_agent_installation_access summary description
  and added a regression assertion. Operator accepted R2-001 as residual; it remains
  unresolved.
verification_summary: 'Focused tests: 36 passed; full suite: reviewer-2 reports 462
  passed; Ruff and git diff --check passed. QA/MCP gates and independent reviewers
  reported no blocking findings. Context handoff updated current_state.md, architecture.md,
  and decisions.md; architect reviewed the context diff.'
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-INIT-PERMISSION-UX-001
    origin_task: .harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md
    accepted_findings:
      - R2-002
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator requested that the `direct Harpia installation access` wording be corrected and the task promoted afterward on 2026-12-04.
- Origin task: `.harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md`
- Replacement task: none
- Explicit promotion disposition: R2-001 remains unresolved and is accepted as residual under the operator's explicit instruction to promote after this correction. I1 remains informational. Neither is described as fixed.

## Objective

Correct the inaccurate summary text for `direct_agent_installation_access` and add a focused test protecting the corrected wording.

## Context and approved decisions

- The original task and its full review report are preserved in `.harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md`, marked deprecated with this task as its replacement.
- Accepted finding addressed: R2-002. The permission is about direct agent installation access, not direct Harpia installation access.
- The operator explicitly asked to correct this wording and promote afterward. R2-001 (missing focused test assertions for descriptions/layout) is not part of this correction and remains an accepted residual; the implementation is not to be broadened to add those assertions.
- Previous explicitly selected gates carry forward for this correction: `qa-engineer` and `mcp-specialist`. No other optional gate is selected.

## Scope and non-goals

### Included

- Replace the inaccurate description of `direct_agent_installation_access` with accurate English text indicating direct agent installation access.
- Add one focused regression assertion for the corrected policy-summary description.

### Excluded

- Addressing R2-001 or changing broader prompt, description, or spacing test coverage.
- Addressing informational I1 or altering prompt labels/layout.
- Changing permission semantics, values, fields, defaults, or other summary descriptions.
- Changes to MCP behavior, application use cases, registry writes, or unrelated files.

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `tests/test_cli.py`
- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md` (required archival status/replacement metadata and final disposition only)

## Acceptance criteria

- [x] Summary describes `direct_agent_installation_access` accurately as direct agent installation access, in English.
- [x] A focused regression assertion fails for the previous misleading wording and passes for the corrected wording.
- [x] No other policy description, prompt behavior, permission value, or default changes.

## Verification

- `pytest tests/test_init.py tests/test_cli.py`
- `ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`
- `git diff --check`

## Optional gate selection

- Operator-selected gates carried forward: `qa-engineer`, `mcp-specialist`.
- Automatic gate selector failed again with `Unable to select gates for the supplied project`; the operator's explicit gate selection is recorded and governs. This failure is not review evidence.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must remain isolated.
- Selected optional gates: `qa-engineer`, `mcp-specialist`.
- Context reviewer: required after correction implementation, tests, and reviews, before promotion.

## Worktree plan

Not parallelized. One implementer owns the source and regression test.

## Risks and open decisions

- R2-001 remains an accepted residual and must remain visible in the final promotion record; do not claim its coverage gap was corrected.
- The automatic gate selector failure remains a process limitation; use only the operator-selected gates carried forward.

## Completion evidence

- Implementer changed the `direct_agent_installation_access` summary description and added a regression assertion in the existing policy-summary CLI test. No other implementation scope was changed.
- Architect ran the declared `pytest tests/test_init.py tests/test_cli.py`; exit 127 (`pytest: command not found`).
- Architect ran the declared `ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; exit 127 (`ruff: command not found`).
- Architect ran `.venv/bin/pytest tests/test_init.py tests/test_cli.py`; exit 0, 36 passed.
- Architect ran `.venv/bin/ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; exit 0, all checks passed.
- Architect ran `git diff --check`; exit 0.
- Reviewer-2 independently ran `.venv/bin/python -m pytest -q`; exit 0, 462 passed. The architect did not independently run the full suite.
- MCP specialist independently ran `.venv/bin/python -m pytest -q tests/test_init.py tests/test_cli.py tests/test_mcp_*.py`; 81 passed, and `git diff --check` was clean.
- QA independently ran `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py -q`; 36 passed, `.venv/bin/ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; passed, and `git diff --check`; passed.
- Reviewer-1 independently ran `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py -q`; 36 passed, `.venv/bin/python -m ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; passed, and `git diff --check`; clean.
- Reviewer-2 independently ran `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py -q`; 36 passed, `.venv/bin/python -m pytest -q`; 462 passed, `.venv/bin/python -m ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; passed, and `git diff --check`; clean.
- After context handoff, architect re-ran `.venv/bin/pytest tests/test_init.py tests/test_cli.py -q`; exit 0, 36 passed, `.venv/bin/ruff check src/harpia/adapters/cli/app.py tests/test_cli.py`; exit 0, all checks passed, and `git diff --check`; exit 0.
- The automatic gate selector failed with `Unable to select gates for the supplied project`; the operator-selected QA and MCP gates were run manually. Selector failure is not review evidence.
- The baseline includes the prior uncommitted permission-UX work; reviewer-2 could not produce a byte-level origin-to-correction diff. The correction scope was triangulated using the origin archive and current source/test anchors. No commit was made.
- System `pytest`/`ruff` entrypoints were unavailable on PATH; repository virtual-environment entrypoints passed. No live interactive terminal was run.
- Reviewer-2's family was reported as Mimo; reviewer-1 and implementer model-family identities are not established in available evidence. No claim of model-family diversity is made.
- Context reviewer updated only `.harpia/context/current_state.md`, `architecture.md`, and `decisions.md`; no index change was needed. Architect reviewed the diff and confirmed the update accurately describes behavior and preserves the unresolved R2-001 residual.

## Deviation report and operator disposition

### Critical

None.

### High

None.

### Medium

None for this corrective task. Origin finding R2-001 remains an accepted unresolved residual per the operator's prior explicit promotion instruction; it was not addressed by this correction.

### Low

None.

### Informational

- **F-01 — Source:** `reviewer-2`; **file/line:** `.harpia/tasks/current.md:17,20`, `.harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md:20`. **Criterion:** No corrective acceptance criterion is violated; task-authoring guidance expects stable finding IDs and lineage references. **Evidence:** The signed task header uses a bare origin task ID and lower-case `r2-002`, while the lifecycle event preserves `R2-002`; archive replacement metadata is a bare ID, while body references use paths. **Cause:** The returned signed header was kept as the task's first content; the normalizer's exact behavior is not established by this task. **Impact:** Header lineage may not resolve as paths and case variation weakens literal finding-ID consistency; the task body and lifecycle event remain content-accurate. **Potential solution:** If governance requires it, define and implement consistent path/case normalization through the authorized task-signing workflow. **Disposition:** Informational, no corrective scope expansion; not a promotion blocker.
- **F-02 — Source:** `reviewer-2`; **file/line:** `tests/test_cli.py:53,109–112`; `.harpia/tasks/current.md:61–62,80–82`. **Criterion:** No acceptance criterion is violated: task scope asks for one regression assertion, while criterion 2 says a focused test. **Evidence:** The exact corrected line is asserted within the existing complete-policy CLI test; it would fail with the prior description but is not a separate test function. **Cause:** The correction deliberately adds one narrow assertion rather than broadening the test scope. **Impact:** Failure is reported by the broader policy-summary test rather than a dedicated wording-only test. **Potential solution:** Extract the assertion into a dedicated test only if separately authorized. **Disposition:** Informational and scope-conformant; not a promotion blocker.
- **L-1 — Source:** `qa-engineer` and `reviewer-2`; **file/line:** current diff in `src/harpia/adapters/cli/app.py` and `tests/test_cli.py`; origin anchors in `.harpia/tasks/past/2026-12-04-HARPIA-INIT-PERMISSION-UX-001.md`. **Criterion:** No acceptance criterion is violated. **Evidence:** Origin and corrective changes remain together as uncommitted changes; there is no commit boundary to provide an isolated byte-level origin-to-correction diff. Reviewer-2 triangulated the narrow correction against archived line anchors and current content. **Cause:** The origin cycle was not committed before this correction. **Impact:** Scope attribution relies on the task archive and anchor comparison rather than an isolated correction diff. **Potential solution:** Future cycles may establish a clean baseline before correction, when authorized. **Disposition:** Environment/history limitation, disclosed; reviewer-2 found no out-of-scope correction. It is not proof of separate baseline verification.
- Reviewer-1 reported no findings.
- QA reported no corrective-scope finding; it explicitly confirmed R2-001 and I1 remain unfixed.
- MCP specialist reported no MCP boundary finding.

**Operator disposition:** Promoted under the operator's explicit instruction to correct the R2-002 wording and then promote. R2-002 is resolved by this correction. R2-001 remains an accepted residual; I1 remains informational. Neither is represented as fixed. F-01, F-02, and L-1 remain informational observations with no corrective action; the context handoff is complete and its diff was reviewed.
