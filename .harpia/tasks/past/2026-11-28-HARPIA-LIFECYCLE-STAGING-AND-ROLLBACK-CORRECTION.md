---
signature_version: 2
task_id: HARPIA-LIFECYCLE-STAGING-AND-ROLLBACK-CORRECTION
kind: corrective
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Correct the production staging and reinstall lifecycle while preserving
  the architecture defined in `.harpia/context/architecture.md`.
scope_summary: staging and rollback correction
keywords:
- and
- architecture
- context
- correct
- correction
- defined
- harpia
- in
- lifecycle
- md
- preserving
- production
- reinstall
- rollback
- staging
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-LIFECYCLE-ROLLBACK-AND-CONTINUATION-CORRECTION.md
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-LAUNCHER-HARNESS-REGISTRATION-CORRECTION.md
accepted_findings:
- harpia-cycle5-critical-001
- harpia-cycle5-high-001
- harpia-cycle5-high-002
- harpia-cycle5-low-001
- harpia-cycle5-low-002
- harpia-cycle5-medium-001
result_summary: null
verification_summary: null
source_path: null
---
# Task: staging and rollback correction

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: Operator explicitly authorized a new correction-only cycle on 2026-11-28
- Origin task: `.harpia/tasks/past/2026-11-28-lifecycle-rollback-and-continuation-correction.md`
- Replacement task: none

## Objective

Correct the production staging and reinstall lifecycle while preserving the
architecture defined in `.harpia/context/architecture.md`.

The implementation is split into two sequential phases:

1. **Phase 1 — Canonical launcher finalization:** eliminate staging-path
   launchers and prove that final launchers point to the canonical managed root.
2. **Phase 2 — Swap, rollback, and stale-reference safety:** validate Phase 1
   independently, then implement safe replacement, rollback, external
   launcher migration, harness registration handling, and final regression
   coverage.

The Phase 1 implementer must stop after Phase 1. A new implementer instance
will independently validate Phase 1 and implement Phase 2 before reviewers are
launched.

## Primary invariant

**Never remove the managed runtime while a `harpia` registration may still
point to it.**

This rule governs staging, reinstall, continuation failure, rollback, external
launchers, harness registrations, and uninstall.

## Mandatory context

Every implementer and reviewer must read:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/architecture.md`
- `.harpia/context/current_state.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-two-stage-disposable-lifecycle.md`
- `.harpia/tasks/past/2026-11-28-lifecycle-rollback-and-continuation-correction.md`
- this task

The architecture document is authoritative for the two-stage host/managed
interpreter boundary, disposable managed root, external boundaries, and
primary lifecycle invariant.

## Accepted correction scope

### Included findings

- `HARPIA-CYCLE5-CRITICAL-001`: staging launchers retain the temporary path.
- `HARPIA-CYCLE5-HIGH-001`: failed swap can strand the previous runtime.
- `HARPIA-CYCLE5-HIGH-002`: reinstall preserves stale external and MCP
  references.
- `HARPIA-CYCLE5-MEDIUM-001`: backup cleanup can damage rollback.
- `HARPIA-CYCLE5-LOW-001`: production dependency-boundary coverage.
- `HARPIA-CYCLE5-LOW-002`: registration-failure rollback coverage.

### Explicitly excluded

- `HARPIA-CYCLE5-MEDIUM-002`: continuation protocol validation is already
  implemented and verified in the current code.
- `HARPIA-CYCLE5-MEDIUM-003`: external launcher removal ordering is already
  correct in the current code.
- Arbitrary programmatic `managed_root` paths.
- Unreadable harness registration classification.
- Uninstall cleanup when the root is already absent.
- Leading-hyphen model identifiers.
- Descriptor-relative TOCTOU hardening.
- Real harness CLI interoperability.

Excluded items must not be silently described as resolved; they remain outside
this correction scope.

## Phase 1 — Canonical launcher finalization

### Requirements

- [ ] Staging never leaves a launcher containing the staging root as its
      permanent interpreter path.
- [ ] After staging promotion, managed launchers contain the canonical root
      interpreter path.
- [ ] Final continuation does not reject correct staged artifacts as a
      `Managed launcher conflict`.
- [ ] The continuation still runs through the managed interpreter.
- [ ] Production-like tests execute actual launcher-content generation.
- [ ] Phase 1 focused verification passes before Phase 1 stops.

The implementer may defer final launcher creation until after the canonical
swap or rewrite known Harpia staging launchers immediately after the swap.
Do not introduce a new relocatable-shell abstraction unless necessary.

At the end of Phase 1, the first implementer must stop and report files,
commands, exit codes, launcher contents before/after promotion, risks, and no
claim that Phase 2 is complete.

## Phase 2 — Swap, rollback, and stale-reference safety

The second implementer must first inspect the Phase 1 diff and evidence. It
must correct Phase 1 if necessary before implementing Phase 2.

### Requirements

- [ ] A failed swap restores the previous canonical root whenever the old root
      was moved to backup.
- [ ] Rollback tracks old-root movement independently from new-root promotion.
- [ ] The new root is not deleted before a safe restore path is established.
- [ ] Backup deletion is post-commit cleanup; cleanup failure cannot damage the
      usable runtime.
- [ ] A successful reinstall updates exact Harpia external launchers that
      reference the previous managed root.
- [ ] A successful reinstall updates reserved `harpia` harness entries to the
      new canonical launcher.
- [ ] Unrelated or genuinely conflicting external launchers remain preserved.
- [ ] Harness mutation failure does not delete the previous usable runtime or
      leave stale registrations.
- [ ] A failed continuation after registration attempts restores harness
      configuration or retains a runtime all remaining registrations can use.
- [ ] The primary invariant holds on success, failure, rollback, and retry.
- [ ] A failed installation followed by retry succeeds deterministically.
- [ ] Tests cover production continuation across staging promotion.
- [ ] Tests cover partial registration failure and rollback.
- [ ] Tests cover old external launcher migration and true conflict
      preservation.

### Non-goals

- No general transaction framework.
- No manifest/digest ownership.
- No `harpia init`, planner, stack catalog, or scaffolding.
- No new harnesses or transports.
- No excluded finding is reopened.

## Permitted files

- `src/harpia/install/**`
- `src/harpia/adapters/harness/**`, only for included registration/rollback
- relevant lifecycle tests under `tests/`
- new focused tests under `tests/`
- `.harpia/context/**`, only for factual final handoff updates

Do not modify future tasks, planner content, stack catalogs, or unrelated
application modules.

## Verification

### Phase 1

```bash
uv run pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py
uv run ruff check .
uv run mypy
git diff --check
```

### Final Phase 2

```bash
uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

No reviewer or gate may start while any final verification command fails.

## Agents, reviewers, and context

- Phase 1 implementer: `python-implementer`
- Phase 2 implementer: a new `python-implementer` instance
- Independent reviewers: `reviewer`, `reviewer-2`
- Optional gates selected by the operator:
  `security-reviewer`, `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: none
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every implementer and reviewer must read `.harpia/context/architecture.md`
before acting.

## Worktree plan

Not parallelized. Phase 2 depends on and reuses Phase 1. No reviewer or gate
is launched between implementation phases; the second implementer performs
the Phase 1 validation handoff.

## Risks and open decisions

- The replacement strategy must not leave a registration pointing to a path
  that no longer exists.
- External launcher migration must distinguish exact old Harpia launchers from
  unrelated commands without restoring the old ownership machinery.
- Backup cleanup must remain simpler than a general transaction system.
- The disposable managed-root model must remain intact.
- Real harness CLI interoperability remains an environment limitation.

## Completion evidence

Architect verification after both implementers stopped:

- Phase 1: `uv run pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py`
  — exit code 0; 12 passed.
- Final focused:
  `uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit code 0; 65 passed.
- `uv run pytest`
  — exit code 0; 85 passed.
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

Phase 1 and Phase 2 implementer reports were received. Final reviewer and gate
selection remains pending.

## Final review report

The architect consolidated the reports from `reviewer`, `reviewer-2`,
`security-reviewer`, `qa-engineer`, and `mcp-specialist`. Duplicate stale
reference findings were unified while retaining all source identifiers.

Model-family limitation: reviewer-2 reports that implementer and reviewer-1
model families are unknown. No cross-family diversity claim is made.

### High

#### HARPIA-CYCLE6-HIGH-001 — Reinstall can preserve stale launcher and MCP references

- **Source:** `qa-engineer` HARPIA-QA-HIGH-001; `security-reviewer`;
  `mcp-specialist`; `reviewer-2` R2-HARNESS-MEDIUM-001
- **File and line:** `src/harpia/install/continuation.py:107-123`,
  `src/harpia/install/continuation.py:167-195`,
  `src/harpia/install/installer.py:1045-1063`,
  harness adapter `register()` methods
- **Violated criterion:** A successful reinstall must update reserved Harpia
  launchers and `harpia` registrations so none points to a deleted runtime.
- **Evidence:**
  - an external launcher containing a previous staging path is treated as a
    conflict and preserved after the old root is removed;
  - an existing reserved registration can remain unchanged when the harness
    executable is unavailable because adapters return `skipped`;
  - when both OpenCode configuration layers exist, only the selected layer is
    updated and a lower-precedence stale entry can remain.
- **Cause:** Previous launcher content is not migrated from the old managed
  root, and adapter registration checks executable availability before
  inspecting/updating existing file-backed reserved entries.
- **Impact:** Reinstall can report success while `harpia` or `harpia-mcp`
  points to an old staging/runtime path.
- **Potential solution:** Capture exact previous Harpia launcher contents before
  swap, migrate them to the new canonical path, inspect existing reserved
  harness entries independently of CLI availability, and update every relevant
  writable OpenCode layer. Abort or retain the previous runtime when a
  reserved reference cannot be safely updated.
- **MVP assessment:** Real lifecycle-integrity defect.
- **Overengineering assessment:** Narrow reference migration and preflight;
  no transaction framework is required.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE6-HIGH-002 — Public launcher forwards an extra command argument

- **Source:** Operator-run installation and direct `harpia --version` execution
- **File and line:** `src/harpia/install/paths.py:17-25`
- **Violated criterion:** The installed launcher must preserve the caller's
  arguments and invoke the CLI with the same argument list.
- **Evidence:** The generated launcher invokes Python with an extra `harpia`
  argument before `"$@"`:

  ```sh
  python -c '...' harpia "$@"
  ```

  Running `harpia --version` produced `Usage: -c` and
  `No such command 'harpia'`.
- **Cause:** The extra token is treated as a real CLI argument; Python's
  `-c` mode does not use it as a replaceable `argv[0]`.
- **Impact:** The installed `harpia` command is discoverable through `PATH` but
  its normal command-line invocation is broken.
- **Potential solution:** Remove the synthetic `harpia`/`harpia-mcp` argument
  and pass only `"$@"`; add an actual executable PATH smoke test.
- **MVP assessment:** Direct production blocker.
- **Overengineering assessment:** One-line launcher correction and a smoke
  test; not overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Medium

#### HARPIA-CYCLE6-MEDIUM-001 — OpenCode JSONC configuration is rejected

- **Source:** Operator-run installation output and
  `~/.config/opencode/opencode.json`
- **File and line:** `src/harpia/adapters/harness/base.py:112-139`,
  `src/harpia/adapters/harness/opencode.py:54-72`
- **Violated criterion:** The OpenCode adapter must register the reserved
  `harpia` MCP entry while preserving valid OpenCode configuration.
- **Evidence:** The existing OpenCode configuration contains a trailing comma
  accepted by the OpenCode JSONC contract. Harpia calls `json.loads()` and
  reports:

  ```text
  Configuration is not valid JSON:
  Expecting property name enclosed in double quotes
  ```

  Installation completes with a warning, but the Harpia MCP is not registered.
- **Cause:** The adapter treats OpenCode JSONC as strict JSON and does not
  support comments/trailing commas or a safe JSONC writer.
- **Impact:** A valid OpenCode configuration can prevent automatic Harpia MCP
  registration.
- **Potential solution:** Use a JSONC-compatible parser/writer, invoke the
  documented OpenCode configuration command, or safely preserve/report
  unsupported JSONC rather than claiming successful integration.
- **MVP assessment:** Real integration defect for OpenCode users with JSONC.
- **Overengineering assessment:** A narrow compatibility fix is appropriate;
  a generic configuration parser framework is not.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Low

#### HARPIA-CYCLE6-LOW-001 — Production dependency-boundary coverage remains incomplete

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:85-103`,
  `tests/test_install_real.py:221-239`
- **Violated criterion:** Production continuation must be exercised across the
  host/managed dependency boundary.
- **Evidence:** Host imports are blocked in one test, but the installed
  continuation fixture is synthetic and does not run production continuation
  imports.
- **Cause:** Tests prove interpreter selection rather than full production
  continuation execution.
- **Impact:** The original host-dependency failure could regress undetected.
- **Potential solution:** Run the production continuation in an isolated managed
  environment while blocking host imports.
- **MVP assessment:** Relevant coverage gap.
- **Overengineering assessment:** Proportionate focused test.
- **Disposition:** Confirmed Low gap; non-blocking.

#### HARPIA-CYCLE6-LOW-002 — Registration-failure rollback coverage remains incomplete

- **Source:** `reviewer-2` R2-COVERAGE-LOW-001; `qa-engineer`
- **File and line:** lifecycle tests and `tests/test_mcp_runtime_corrections.py`
- **Violated criterion:** Partial registration failure and retry require
  deterministic regression tests.
- **Evidence:** Existing failure tests do not inject one successful registration
  followed by a later registration failure.
- **Cause:** Snapshot restoration is not exercised in the required state.
- **Impact:** Rollback and stale-reference prevention can regress undetected.
- **Potential solution:** Add fake adapters with success-then-failure behavior
  and assert restoration, retained runtime, and retry.
- **MVP assessment:** Relevant coverage gap.
- **Overengineering assessment:** Small deterministic test.
- **Disposition:** Confirmed Low gap; non-blocking.

#### HARPIA-CYCLE6-LOW-003 — Hard-linked external launchers are not rejected

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/continuation.py:31-47, 167-179`,
  `src/harpia/install/installer.py:897-910`
- **Violated criterion:** External launcher mutation must not overwrite an
  unrelated user file.
- **Evidence:** Regular files are accepted without checking `st_nlink`.
- **Cause:** Launcher conflict checks do not reject hard-linked files.
- **Impact:** Migration or rollback could write launcher content into another
  hard-linked file.
- **Potential solution:** Treat regular files with `st_nlink != 1` as conflicts
  and preserve them.
- **MVP assessment:** Low practical risk.
- **Overengineering assessment:** Small defensive check, optional for this MVP.
- **Disposition:** Confirmed Low gap; non-blocking and not required for the
  current correction.

### Informational

#### HARPIA-CYCLE6-INFORMATIONAL-001 — Context handoff remains pending

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`
- **File and line:** `.harpia/context/current_state.md`,
  `.harpia/context/modules.md`, `.harpia/context/decisions.md`
- **Violated criterion:** Maintained context must describe current behavior.
- **Evidence:** Context still contains portions of the former manifest/digest
  lifecycle description.
- **Disposition:** Pending `context-reviewer`; not a runtime defect.

#### HARPIA-CYCLE6-INFORMATIONAL-002 — Real harness CLIs were not invoked

- **Source:** All reviewers and gates
- **Criterion:** None; environment limitation.
- **Evidence:** OpenCode, Codex, and Claude Code real CLIs were not invoked.
- **Disposition:** Accepted limitation; no real CLI interoperability claim.

## Additional reviewed dispositions

- The staging launcher Critical finding from the prior cycle is resolved and
  independently covered.
- Swap rollback, backup cleanup, continuation rollback, and uninstall ordering
  were positively assessed in the final review.
- The continuation protocol validation finding was not reopened because the
  current code validates status, artifacts, and streams.
- The external-launcher ordering finding was not reopened because the current
  code removes registrations, external launchers, and then the managed root.
- Excluded arbitrary-root, unreadable-registration, absent-root, TOCTOU,
  leading-hyphen, and real-CLI scopes remain excluded.

## Operator disposition

Pending. `HARPIA-CYCLE6-HIGH-001` blocks promotion. No automatic correction was
applied, and the final `context-reviewer` handoff is not authorized while the
High finding remains unresolved.

## Corrective-cycle disposition

On 2026-11-28, the operator authorized another correction-only cycle after
preflight tests confirmed two additional production integration defects:

- the installed launcher forwards an extra `harpia` argument;
- the OpenCode adapter rejects valid JSONC/trailing-comma configuration instead
  of using the documented OpenCode MCP registration command.

The replacement task also retains the stale-reference migration finding from
this task. This task is deprecated without rewriting its implementation or
review history.

## Phase 1 handoff evidence

- Phase 1 implementer stopped after the launcher-finalization scope.
- `uv run pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py`
  — exit code 0; 12 passed.
- `uv run ruff check .`
  — exit code 0.
- `uv run mypy`
  — exit code 0.
- `git diff --check`
  — exit code 0.
- Independent architect inspection confirmed staging does not create the final
  path-bound launchers and final continuation writes canonical-root launcher
  content.
- Phase 2 has not yet been implemented.

## Deviation report and operator disposition

Findings must be ordered by severity and evaluated for practical MVP relevance
and overengineering. No further corrective cycle may begin without a new
explicit operator decision.
