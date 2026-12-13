---
signature_version: 2
task_id: HARPIA-LIFECYCLE-ROLLBACK-AND-CONTINUATION-CORRECTION
kind: corrective
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: 'Correct the real lifecycle failures identified after the two-stage disposable
  installer implementation:'
scope_summary: lifecycle rollback and continuation correction
keywords:
- after
- and
- continuation
- correct
- correction
- disposable
- failures
- identified
- implementation
- installer
- lifecycle
- real
- rollback
- stage
- the
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-TWO-STAGE-DISPOSABLE-LIFECYCLE.md
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-LIFECYCLE-STAGING-AND-ROLLBACK-CORRECTION.md
accepted_findings:
- harpia-lifecycle-high-003
- harpia-lifecycle-high-005
- harpia-lifecycle-low-001
- harpia-lifecycle-low-002
- harpia-lifecycle-low-003
- harpia-lifecycle-medium-001
- harpia-lifecycle-medium-002
result_summary: null
verification_summary: null
source_path: null
---
# Task: lifecycle rollback and continuation correction

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: Operator explicitly requested a new correction-only cycle on 2026-11-28
- Origin task: `.harpia/tasks/past/2026-11-28-two-stage-disposable-lifecycle.md`
- Replacement task: `.harpia/tasks/current.md` — staging and rollback correction

This is a correction-only task. The implementer must read the updated
`.harpia/context/architecture.md` and use its lifecycle invariant as the
primary implementation rule.

## Primary invariant

**Never remove the managed runtime while a `harpia` registration may still
point to it.**

This rule applies to install failure, reinstall, continuation failure,
uninstall, external launchers, and harness configuration.

## Objective

Correct the real lifecycle failures identified after the two-stage disposable
installer implementation:

- preserve a working installation until a replacement is ready;
- prevent stale MCP registrations and launchers after failed continuation;
- validate the managed continuation result before claiming completion;
- order registration, external-launcher, and managed-root removal safely;
- add the focused regression coverage needed for these invariants.

## Scope decision

### Included

- `HARPIA-LIFECYCLE-HIGH-003`: failed reinstall/continuation leaves stale MCP
  references.
- `HARPIA-LIFECYCLE-HIGH-005`: continuation failure leaves registrations
  before root cleanup.
- `HARPIA-LIFECYCLE-MEDIUM-001`: continuation completion protocol is not
  validated.
- `HARPIA-LIFECYCLE-MEDIUM-002`: managed root is removed before external
  launcher cleanup.
- `HARPIA-LIFECYCLE-LOW-001`: host/managed dependency boundary coverage.
- `HARPIA-LIFECYCLE-LOW-002`: failed-install retry coverage.
- `HARPIA-LIFECYCLE-LOW-003`: prompt and retry cleanup coverage.

### Excluded and accepted outside this cycle

- `HARPIA-LIFECYCLE-HIGH-001`: arbitrary programmatic managed-root paths.
- `HARPIA-LIFECYCLE-HIGH-002`: unreadable harness registration handling.
- `HARPIA-LIFECYCLE-HIGH-004`: uninstall cleanup when the root is already
  absent.
- General descriptor-relative filesystem hardening.
- Real harness CLI interoperability.

These exclusions are scope decisions, not claims that the behaviors are
impossible or ideal.

## Mandatory context

Before acting, the implementer must read:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/architecture.md`
- `.harpia/context/current_state.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-two-stage-disposable-lifecycle.md`
- this task

The updated architecture document is authoritative for the two-stage
continuation, disposable root, external boundaries, and primary invariant.

## Correction axes

### Axis A — Safe reinstall and failure recovery

- [ ] A failed reinstall does not destroy the previously working managed root
      before the replacement is finalized.
- [ ] The implementation uses staging, backup/restore, or an equivalent
      narrow mechanism that preserves the old runtime until success.
- [ ] A continuation failure does not remove the only usable runtime while a
      reserved `harpia` registration may remain.
- [ ] External launchers and reserved harness registrations are restored,
      removed, or retained consistently with the primary invariant.
- [ ] A failed installation can be retried successfully without stale
      registrations or deleted-runtime launchers.

### Axis B — Continuation protocol and registration ordering

- [ ] Continuation output must be valid JSON with `status: completed`.
- [ ] Missing, malformed, or non-completed status is a non-success result.
- [ ] Required managed artifacts are verified before installation success is
      reported.
- [ ] Continuation diagnostics are written to `stderr`; protocol output remains
      machine-readable.
- [ ] Harness registration does not remain pointing to a deleted root after
      continuation failure.
- [ ] Uninstall removes reserved registrations before removing external
      launchers or the managed root.
- [ ] External launcher cleanup failure prevents deletion of the managed root,
      or provides an equivalent safe compensation.

### Axis C — Regression coverage

- [ ] The production continuation is exercised under a host environment
      without `platformdirs` and `pydantic`, while the managed environment
      provides them.
- [ ] Tests cover failed installation followed by successful retry.
- [ ] Tests cover continuation failure after registration attempts.
- [ ] Tests cover external launcher cleanup failure ordering.
- [ ] Tests assert the exact optional preference prompt wording and blank-line
      termination.

## Non-goals

- Do not reintroduce manifest/digest ownership.
- Do not implement a generic transaction framework.
- Do not implement `harpia init`, planner, stacks, catalog, or scaffolding.
- Do not broaden harness support or MCP transports.
- Do not fix excluded findings unless required to preserve the primary
  invariant in the included failure paths.
- Do not modify unrelated project-management modules.

## Permitted files

- `src/harpia/install/**`
- `src/harpia/adapters/harness/**`, only for included registration ordering or
  rollback behavior
- `src/harpia/config/global_config.py`, only for the managed dependency
  boundary
- `install.sh` and `uninstall.sh`, only when required by included lifecycle
  behavior
- relevant installer, continuation, uninstaller, harness, and lifecycle tests
- new focused tests under `tests/`
- `.harpia/context/**`, only for factual updates required by the final
  context handoff

Do not modify future tasks, planner files, catalogs, stack templates, or
unrelated MCP application behavior.

## Acceptance criteria

- [ ] The primary invariant is preserved in every included install failure,
      reinstall, continuation failure, and uninstall path.
- [ ] A working previous installation remains usable when a replacement
      install fails before finalization.
- [ ] No reserved MCP registration points to a deleted managed runtime after
      a failed continuation.
- [ ] Continuation completion is validated by structured status and artifact
      checks.
- [ ] Protocol output and diagnostics use separate streams.
- [ ] External launcher removal cannot leave a launcher pointing to a deleted
      interpreter.
- [ ] Retry after failed installation is deterministic and covered by tests.
- [ ] Prompt wording and blank-input behavior are covered by tests.
- [ ] The excluded findings remain outside the implementation diff.
- [ ] All declared verification commands pass before review.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

No reviewer or optional gate may start while a declared verification command
fails.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`
- Optional gates selected by the operator:
  `security-reviewer`, `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: none
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`,
`.harpia/context/architecture.md`, and this task before acting.

## Worktree plan

Not parallelized. All correction axes share installer, continuation,
uninstaller, harness adapter, and lifecycle-test ownership.

## Risks and open decisions

- Staging or restore must remain simpler than a general transaction system.
- The implementation must preserve the primary invariant even when cleanup
  itself fails.
- Excluded risks must not be silently described as resolved.
- Real harness CLIs remain an environment limitation unless available.

## Completion evidence

Architect verification after the corrective implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit code 0; 58 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 78 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 41 source files.
- `git diff --check`
  — exit code 0.

Limitations:

- Real OpenCode, Codex, and Claude Code CLIs were not invoked.
- Excluded lifecycle findings remain outside this correction scope.
- No commit or push was performed.

Implementation report: received from `python-implementer`; the architect
inspected the repository and independently reran every declared verification
command. The selected optional gates were `security-reviewer`,
`qa-engineer`, and `mcp-specialist`.

## Deviation report and operator disposition

The architect consolidated the reports from `reviewer`, `reviewer-2`,
`security-reviewer`, `qa-engineer`, and `mcp-specialist`. Duplicate findings
were unified while retaining all source identifiers.

Model-family limitation: reviewer-2 reports that implementer and reviewer-1
model families are unknown. No cross-family diversity claim is made.

### Critical

#### HARPIA-CYCLE5-CRITICAL-001 — Staging launchers retain the temporary path

- **Source:** `reviewer` HARPIA-CORRECTIVE-HIGH-001;
  `reviewer-2` R2-LIFECYCLE-HIGH-001; `qa-engineer`; `mcp-specialist`
- **File and line:** `src/harpia/install/continuation.py:85-97`,
  `src/harpia/install/installer.py:1027-1050`
- **Violated criterion:** A clean installation must finalize all required
  managed artifacts successfully.
- **Evidence:** The staging continuation creates launchers containing the
  staging interpreter path. After the staging root is renamed to the final
  root, finalization computes different launcher content and raises
  `RuntimeError: Managed launcher conflict`.
- **Cause:** Path-bound launchers are generated before the staging-to-final
  rename and are not rewritten or made relocatable.
- **Impact:** Real production installation fails during final continuation.
- **Potential solution:** Do not generate final path-bound launchers during
  staging, or rewrite them after the final swap before validation. Add a
  production-continuation test across the rename.
- **MVP assessment:** Direct production blocker.
- **Overengineering assessment:** Narrow staging/path correction; no general
  transaction framework is needed.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### High

#### HARPIA-CYCLE5-HIGH-001 — Failed swap can strand the previous runtime

- **Source:** `security-reviewer`; `reviewer`
  HARPIA-CORRECTIVE-HIGH-002
- **File and line:** `src/harpia/install/installer.py:1045-1071`
- **Violated criterion:** Failed reinstall must preserve the previous working
  runtime and the primary lifecycle invariant.
- **Evidence:** The old root is renamed to a backup before the new root is
  swapped in. If the second rename fails, rollback removes the new root and
  then fails to restore the backup.
- **Cause:** Rollback state does not independently track that the old root was
  moved, and restoration has no compensation path.
- **Impact:** Existing registrations and launchers still reference a canonical
  root that no longer exists.
- **Potential solution:** Track `old_root_moved` independently, restore the
  backup before deleting the new root, and retain or compensate for the new
  root if restoration fails.
- **MVP assessment:** Real lifecycle integrity defect.
- **Overengineering assessment:** Narrow rename-compensation logic.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE5-HIGH-002 — Reinstall preserves stale external and MCP references

- **Source:** `security-reviewer`, `mcp-specialist`, `qa-engineer`
- **File and line:** `src/harpia/install/continuation.py:23-40, 134-160`,
  `src/harpia/install/installer.py:1045-1052`
- **Violated criterion:** No external launcher or `harpia` registration may
  reference a deleted managed runtime.
- **Evidence:** An existing external launcher referencing the old root is
  treated as a conflict and preserved. Existing harness registrations can also
  remain while the old root is deleted.
- **Cause:** The reinstall does not recognize and update exact Harpia
  launchers/registrations that reference the previous managed root.
- **Impact:** Direct `harpia-mcp` invocation and harness MCP calls can fail
  after an apparently successful reinstall.
- **Potential solution:** Update exact old Harpia references before deleting
  the backup, or fail finalization and retain the previous runtime when
  references cannot be safely updated.
- **MVP assessment:** Real lifecycle-integrity defect.
- **Overengineering assessment:** Narrow old-root reference migration or
  precondition check.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Medium

#### HARPIA-CYCLE5-MEDIUM-001 — Backup cleanup can damage rollback

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/installer.py:1049-1071`
- **Violated criterion:** The primary invariant must survive cleanup failure.
- **Evidence:** Backup deletion occurs inside the transactional try block. A
  cleanup failure can leave the old backup damaged before rollback restores it.
- **Cause:** Obsolete-backup deletion is treated as part of the commit.
- **Impact:** A previously working installation can be partially destroyed after
  replacement finalization fails during backup cleanup.
- **Potential solution:** Make backup deletion post-commit best-effort, or retain
  the finalized replacement when backup cleanup fails.
- **MVP assessment:** Meaningful failure-path risk.
- **Overengineering assessment:** Small cleanup-order correction.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE5-MEDIUM-002 — Continuation completion protocol is not validated

- **Source:** `reviewer-2` R2-CONT-001; `mcp-specialist`
- **File and line:** `src/harpia/install/continuation.py:105-116`,
  `src/harpia/install/installer.py:929-963`
- **Violated criterion:** Failed continuation must not claim complete
  installation.
- **Evidence:** Empty output, malformed output, or
  `{"status":"failed"}` with exit code 0 can be accepted as successful
  completion. Diagnostics can be mixed with protocol output.
- **Cause:** Completion JSON is parsed only as optional warnings.
- **Impact:** Installation can report success without a finalized runtime.
- **Potential solution:** Require valid JSON with `status: completed`, validate
  required artifacts, and keep diagnostics on stderr.
- **MVP assessment:** Real protocol correctness risk.
- **Overengineering assessment:** Small validation fix.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE5-MEDIUM-003 — External launcher removal can follow root deletion

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/uninstaller.py:298-334`
- **Violated criterion:** Partial uninstall must not leave an external launcher
  pointing to a deleted interpreter.
- **Evidence:** The managed root is removed before exact external launchers. A
  launcher unlink failure can leave a launcher referencing a deleted runtime.
- **Cause:** External cleanup occurs after root deletion.
- **Impact:** Uninstall can fail with a broken launcher still present.
- **Potential solution:** Remove or preflight external launchers before root
  deletion, or block root deletion when external cleanup cannot complete.
- **MVP assessment:** Real narrow lifecycle defect.
- **Overengineering assessment:** Simple ordering/precondition fix.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Low

#### HARPIA-CYCLE5-LOW-001 — Production dependency-boundary coverage is incomplete

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:85-103`,
  `tests/test_install_real.py:221-239`
- **Violated criterion:** The production continuation must be exercised across
  the host/managed dependency boundary.
- **Evidence:** The host test blocks imports, but the installed continuation
  fixture is synthetic and does not import production dependencies or the
  production continuation.
- **Cause:** The test proves interpreter selection rather than production
  continuation execution.
- **Impact:** The original host dependency failure and staging launcher defect
  can regress without detection.
- **Potential solution:** Execute the production continuation from an isolated
  managed environment while blocking host imports.
- **MVP assessment:** Relevant coverage gap.
- **Overengineering assessment:** Proportionate focused test.
- **Disposition:** Confirmed Low gap; non-blocking but recommended.

#### HARPIA-CYCLE5-LOW-002 — Registration-failure rollback coverage is incomplete

- **Source:** `reviewer-2` R2-COVERAGE-LOW-001; `qa-engineer`
- **File and line:** lifecycle tests and `tests/test_mcp_runtime_corrections.py`
- **Violated criterion:** Partial registration failure and retry paths require
  deterministic regression tests.
- **Evidence:** Existing failures occur before registration attempts; no test
  injects one successful registration followed by a later failure.
- **Cause:** Snapshot restoration is not exercised in the required partial
  registration state.
- **Impact:** Registration rollback and stale-reference prevention can regress.
- **Potential solution:** Add fake adapters where one registration succeeds and
  a later one fails, then assert restoration, retained runtime, and retry.
- **MVP assessment:** Relevant coverage gap.
- **Overengineering assessment:** Small deterministic test.
- **Disposition:** Confirmed Low gap; non-blocking but recommended.

#### HARPIA-CYCLE5-LOW-003 — Model identifiers allow leading hyphens

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/flow.py:74-83`,
  `src/harpia/install/installer.py:605-652`
- **Violated criterion:** Subprocess model arguments should not be interpreted
  as CLI options.
- **Evidence:** Model validation permits values beginning with `-`, passed as
  positional argv values to `ollaya pull` and `ollaya run`.
- **Cause:** Validation does not reject leading hyphens.
- **Impact:** A malicious response or manual model input could alter CLI option
  parsing. Shell injection is not present because structured argv is used.
- **Potential solution:** Reject leading hyphens or use the documented
  end-of-options delimiter.
- **MVP assessment:** Low practical risk.
- **Overengineering assessment:** Minimal validation.
- **Disposition:** Confirmed Low gap; non-blocking and outside the core
  lifecycle correction.

### Informational

#### HARPIA-CYCLE5-INFORMATIONAL-001 — Real harness CLIs were not invoked

- **Source:** All reviewers and gates
- **Criterion:** None; environment limitation.
- **Evidence:** OpenCode, Codex, and Claude Code real CLIs were not executed.
- **Disposition:** Informational limitation; no real CLI validation claim.

#### HARPIA-CYCLE5-INFORMATIONAL-002 — Context requires final lifecycle update

- **Source:** `reviewer`
- **Criterion:** Maintained context must describe the current implementation.
- **Evidence:** Context handoff has not reconciled all lifecycle rewrite details.
- **Disposition:** Pending `context-reviewer`; not a code defect.

## Consolidated disposition

- The staging launcher defect is a Critical functional blocker.
- High and Medium findings block promotion.
- No correction was applied automatically.
- The final context-reviewer handoff is not authorized while these findings
  remain unresolved.

## Operator disposition

Pending. The operator must request another correction-only cycle or approve
with explicit accepted residual findings. Promotion is blocked.

## Corrective-cycle disposition

On 2026-11-28, the operator requested another correction-only cycle split into
two implementation phases. Phase 1 must fix canonical launcher finalization;
Phase 2 must validate Phase 1 and fix swap, rollback, stale-reference, and
coverage behavior.

This task is deprecated without rewriting its implementation or review history.
