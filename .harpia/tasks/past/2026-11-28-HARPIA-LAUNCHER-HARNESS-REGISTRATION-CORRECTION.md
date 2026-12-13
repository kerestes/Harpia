---
signature_version: 2
task_id: HARPIA-LAUNCHER-HARNESS-REGISTRATION-CORRECTION
kind: corrective
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: 'Correct the remaining production integration defects discovered through
  preflight tests and real installer execution:'
scope_summary: launcher and harness registration correction
keywords:
- and
- correct
- correction
- defects
- discovered
- execution
- harness
- installer
- integration
- launcher
- preflight
- production
- real
- registration
- remaining
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-LIFECYCLE-STAGING-AND-ROLLBACK-CORRECTION.md
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md
accepted_findings:
- harpia-cycle6-high-001
result_summary: null
verification_summary: null
source_path: null
---
# Task: launcher and harness registration correction

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: Operator explicitly authorized a new correction-only cycle on 2026-11-28
- Origin task: `.harpia/tasks/past/2026-11-28-lifecycle-staging-and-rollback-correction.md`
- Replacement task:
  `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`

## Corrective lifecycle event — 2026-12-02

- The previous promoted disposition and its accepted findings are preserved
  below without rewriting their report.
- The operator explicitly authorized a new correction cycle for
  `HARPIA-CYCLE7-MEDIUM-001` (JSONC string-value corruption) and
  `HARPIA-CYCLE7-MEDIUM-003` (missing OpenCode registration postcondition),
  together with the approved `2026-07-28` protocol requirement.
- Replacement:
  `.harpia/tasks/past/2026-12-02-HARPIA-OPENCODE-PROTOCOL-001-CORR-001.md`

## Objective

Correct the remaining production integration defects discovered through
preflight tests and real installer execution:

1. make the installed `harpia` and `harpia-mcp` launchers preserve the caller's
   arguments exactly;
2. register the OpenCode MCP through its documented global CLI contract,
   including valid JSONC configurations;
3. migrate exact old Harpia launcher and reserved MCP references during
   reinstall so no reference points to a deleted runtime.

## Primary invariant

**Never remove the managed runtime while a `harpia` registration may still
point to it.**

## Preflight evidence

The architect independently verified before opening this task:

- Direct managed launcher invocation with only `"$@"` returned `0.1.0`.
- A temporary PATH smoke test using the corrected launcher returned `0.1.0`.
- The documented OpenCode command succeeded against a temporary JSONC config:

  ```bash
  opencode mcp add harpia --global -- harpia-mcp
  ```

- The OpenCode test preserved an unrelated MCP entry and accepted trailing
  commas in JSONC.
- The current generated launcher still includes the incorrect extra
  `harpia` argument.
- The current OpenCode adapter still uses strict JSON parsing and does not use
  the verified official registration command.

## Mandatory context

Every implementer and reviewer must read:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/architecture.md`
- `.harpia/context/current_state.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-lifecycle-staging-and-rollback-correction.md`
- this task

## Accepted correction scope

### Included findings

- `HARPIA-CYCLE6-HIGH-001`: stale external and MCP references after reinstall.
- Operator-observed launcher argv defect.
- Operator-observed OpenCode JSONC registration defect.

### Explicitly excluded

- Arbitrary programmatic managed-root paths.
- Unreadable harness registration classification.
- Uninstall cleanup when the root is already absent.
- Leading-hyphen model identifiers.
- Hard-linked external launcher hardening.
- Descriptor-relative TOCTOU hardening.
- Real harness CLI interoperability beyond the verified temporary OpenCode CLI
  registration experiment.

## Correction axes

### Axis A — Exact launcher argument forwarding

- [ ] Generated `harpia` and `harpia-mcp` launchers invoke Python with only
      the caller's `"$@"` arguments.
- [ ] No synthetic `harpia` or `harpia-mcp` token is inserted into the
      application argument list.
- [ ] `harpia --version` works through the actual installed launcher.
- [ ] A PATH smoke test covers the installed launcher and a subcommand.
- [ ] The correction preserves the direct managed-interpreter execution model.

### Axis B — OpenCode registration through the documented contract

- [ ] OpenCode global registration uses the verified V2 command contract:

      `opencode mcp add harpia --global -- harpia-mcp`

- [ ] The adapter does not require strict JSON parsing for valid OpenCode
      JSONC configuration.
- [ ] Existing unrelated MCP servers and settings remain intact.
- [ ] The reserved server name is exactly `harpia`.
- [ ] The configured local command points to the supported `harpia-mcp`
      launcher contract.
- [ ] Missing OpenCode CLI, command failure, or unsafe configuration produces a
      non-success/warning result without claiming registration completed.
- [ ] Tests cover JSONC trailing commas and unrelated MCP preservation using a
      deterministic CLI fixture or injected structured subprocess boundary.

### Axis C — Stale-reference migration during reinstall

- [ ] Exact old Harpia external launchers pointing to the previous managed root
      are updated to the new canonical root.
- [ ] Unrelated or genuinely conflicting external launchers remain preserved.
- [ ] Existing reserved `harpia` harness entries are updated to the new
      canonical launcher before the old runtime is deleted.
- [ ] Harness registration update does not require the harness CLI when the
      supported file-backed entry can be safely inspected and updated.
- [ ] If an existing reserved reference cannot be safely updated, reinstall
      fails or retains the previous usable runtime.
- [ ] Tests cover old staging-path launchers, unavailable harness executables,
      and successful retry without stale references.

## Non-goals

- Do not implement planner, `harpia init`, stack catalog, or scaffolding.
- Do not reintroduce manifest/digest ownership.
- Do not add a generic JSONC parser framework.
- Do not broaden support to new harnesses or transports.
- Do not reopen excluded findings.

## Permitted files

- `src/harpia/install/**`
- `src/harpia/adapters/harness/**`
- relevant launcher, installer, harness, and lifecycle tests
- new focused tests under `tests/`
- `.harpia/context/**`, only for factual final handoff updates

Do not modify future-task files or unrelated application modules.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Additional required evidence:

- actual installed launcher PATH smoke test for `harpia --version`;
- deterministic OpenCode JSONC registration test;
- stale-reference reinstall test.

No reviewer or gate may start while declared verification fails.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`
- Optional gates selected by the operator:
  `security-reviewer`, `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: none
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every delegated agent must read `.harpia/context/architecture.md` before
acting.

## Worktree plan

Not parallelized. Launcher, OpenCode adapter, reinstall, and test changes share
the same correction boundary.

## Risks and open decisions

- The official OpenCode CLI must be invoked with structured argv, not shell
  interpolation.
- JSONC compatibility must remain specific to OpenCode's documented contract.
- External launcher migration must recognize exact old Harpia content without
  restoring the superseded ownership manifest.
- Real harness CLI interoperability remains limited to available evidence.

## Completion evidence

To be filled with fresh verification, implementation report, reviews, gates,
context handoff, and operator disposition.

Architect verification after the implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_install_lifecycle_stage1_stage2.py`
  — exit code 0; 69 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 89 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 41 source files.
- `git diff --check`
  — exit code 0.

Additional evidence:

- Corrected launcher content was independently executed through a temporary
  PATH smoke test; `harpia --version` returned `0.1.0`.
- Official OpenCode V2 registration was independently exercised with
  `opencode mcp add harpia --global -- harpia-mcp` against a temporary JSONC
  configuration; unrelated MCP settings were preserved.

Operator-run evidence after installation:

- Managed launchers correctly point to
  `/home/kerestes/.config/harpia/.venv/bin/python`.
- External launchers were preserved as conflicts and still point to the
  deleted `/tmp/tmp1zgz74ar/managed/.venv/bin/python`.
- `harpia --version` therefore failed with `exec: .../python: not found`.
- OpenCode contains a `harpia` entry; Codex and Claude Code were unavailable
  and were reported as skipped.

Limitations:

- Real OpenCode, Codex, and Claude Code CLI interoperability remains limited
  to the verified OpenCode command experiment and deterministic fixtures.
- No commit or push was performed.

## Deviation report and operator disposition

The architect consolidated the reports from `reviewer`, `reviewer-2`,
`security-reviewer`, `qa-engineer`, and `mcp-specialist`, plus the operator's
real installation evidence. Duplicate findings were unified.

Model-family limitation: reviewer-2 reports that implementer and reviewer-1
model families are unknown. No cross-family diversity claim is made.

### High

#### HARPIA-CYCLE7-HIGH-001 — OpenCode multi-layer rollback leaves stale registration

- **Source:** `reviewer` HARPIA-CYCLE7-HIGH-001; `reviewer-2`
  R2-LIFECYCLE-HIGH-001; `security-reviewer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:36-41, 87-130`,
  `src/harpia/install/continuation.py:63-89`,
  `src/harpia/install/installer.py:1061-1099`
- **Violated criterion:** Failed migration must restore every mutated harness
  configuration layer before restoring or deleting runtimes.
- **Evidence:** Migration updates both `opencode.json` and `opencode.jsonc`,
  while snapshots capture only `adapter.target`. A later registration failure
  restores one layer and leaves the other pointing to the replacement root.
- **Cause:** Layer enumeration and layer snapshot/restore are inconsistent.
- **Impact:** Rollback can leave a `harpia` registration pointing to a deleted
  runtime.
- **Potential solution:** Snapshot and restore every OpenCode layer that may be
  mutated, preferably through an adapter-owned snapshot boundary.
- **MVP assessment:** Direct lifecycle-integrity defect.
- **Overengineering assessment:** Narrow multi-layer snapshot/restore; no
  transaction framework is needed.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Medium

#### HARPIA-CYCLE7-MEDIUM-001 — JSONC migration can corrupt valid string values

- **Source:** `reviewer`, `reviewer-2` R2-JSONC-MEDIUM-001,
  `qa-engineer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:318-366`,
  `src/harpia/adapters/harness/opencode.py:87-130`
- **Violated criterion:** Valid JSONC and unrelated OpenCode settings must
  remain intact.
- **Evidence:** A valid value such as `"note": ",}"` becomes `"note": "}"`
  during stale-entry migration.
- **Cause:** Trailing-comma removal runs over quoted strings without tracking
  string state.
- **Impact:** Harpia registration migration can silently modify unrelated
  OpenCode settings.
- **Potential solution:** Use a string-aware scanner for trailing commas or a
  narrowly scoped JSONC parser.
- **MVP assessment:** Real but narrow OpenCode data-integrity defect.
- **Overengineering assessment:** Focused parser correction is appropriate;
  no generic parser framework is needed.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE7-MEDIUM-002 — Old-reference matching is broader than exact migration

- **Source:** `reviewer`, `reviewer-2` R2-MIGRATION-MEDIUM-002,
  `security-reviewer`, `qa-engineer`
- **File and line:** `src/harpia/install/paths.py:35-53`,
  `src/harpia/install/continuation.py:44-52, 185-196`,
  harness adapter stale checks, `src/harpia/install/installer.py:1061-1063`
- **Violated criterion:** Only exact old Harpia references may be migrated;
  unrelated/conflicting launchers and registrations must be preserved.
- **Evidence:** A launcher with a valid Harpia wrapper shape but an unrelated
  interpreter was migrated. Harness entries whose command merely has basename
  `harpia-mcp` can also be classified as stale.
- **Cause:** Matching relies on syntax/basename instead of captured exact
  previous-root reference. The previous-root argument is also passed after
  promotion rather than representing the old root.
- **Impact:** A separate Harpia-shaped launcher or MCP entry can be silently
  replaced.
- **Potential solution:** Capture exact old launcher/registration definitions
  before swap and migrate only those exact references; preserve or fail on
  unrelated conflicts.
- **MVP assessment:** Relevant ownership-safety issue.
- **Overengineering assessment:** Exact reference matching is proportionate.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE7-MEDIUM-003 — OpenCode registration is not postcondition-verified

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/adapters/harness/opencode.py:133-155, 181-197`
- **Violated criterion:** Registration must not be reported as complete unless
  the expected `harpia-mcp` entry exists afterward.
- **Evidence:** A zero exit code from `opencode mcp add` is treated as
  completion without rereading and validating the resulting entry.
- **Cause:** CLI result status is trusted without a postcondition check.
- **Impact:** A no-op, incompatible, or PATH-shadowed OpenCode command can
  produce a false successful registration.
- **Potential solution:** Reread the effective configuration and verify the
  reserved `harpia` entry and exact command after CLI execution.
- **MVP assessment:** Relevant correctness boundary.
- **Overengineering assessment:** Narrow postcondition validation.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE7-MEDIUM-004 — Production command differs from verified OpenCode command

- **Source:** `reviewer-2` R2-OPENCODE-MEDIUM-003
- **File and line:** `src/harpia/install/continuation.py:200-204`,
  `src/harpia/adapters/harness/opencode.py:133-155`
- **Violated criterion:** The production adapter must implement the documented
  and verified OpenCode registration contract.
- **Evidence:** The verified experiment used:

  ```bash
  opencode mcp add harpia --global -- harpia-mcp
  ```

  while production passes an absolute managed launcher path after `--`.
- **Cause:** The canonical server definition uses the managed absolute path.
- **Impact:** The absolute-path variant has not been verified against the real
  OpenCode CLI and differs from the approved documented command.
- **Potential solution:** Use the exact `harpia-mcp` command or explicitly
  verify and document the absolute-path variant.
- **MVP assessment:** Contract-conformance gap; no runtime failure was
  demonstrated.
- **Overengineering assessment:** Clarifying and testing the command contract
  is sufficient.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

### Low

#### HARPIA-CYCLE7-LOW-001 — PATH smoke test omits a subcommand

- **Source:** `reviewer-2` R2-LAUNCHER-LOW-001; `qa-engineer`
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:227-263`
- **Violated criterion:** Launcher coverage must include a command and a
  subcommand.
- **Evidence:** Tests execute only `harpia --version`.
- **Impact:** Subcommand argument regressions could pass undetected.
- **Potential solution:** Add a safe subcommand invocation such as
  `harpia uninstall` without `--apply`.
- **Disposition:** Confirmed Low coverage gap; non-blocking.

#### HARPIA-CYCLE7-LOW-002 — Missing-CLI branches lack direct tests

- **Source:** `reviewer-2` R2-HARNESS-LOW-002
- **File and line:** `tests/test_mcp_runtime_corrections.py:268-303`,
  `src/harpia/adapters/harness/opencode.py:161-197`
- **Violated criterion:** Missing CLI, command failure, and unsafe config
  behavior must be covered.
- **Evidence:** Existing tests cover stale migration but not fresh missing-CLI,
  command-failure, and unsafe-configuration branches.
- **Impact:** Warning/failure behavior could regress.
- **Potential solution:** Add injected-boundary tests for each branch.
- **Disposition:** Confirmed Low coverage gap; non-blocking.

#### HARPIA-CYCLE7-LOW-003 — Hard-linked external launchers are not rejected

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/continuation.py:31-47, 167-179`,
  `src/harpia/install/installer.py:897-910`
- **Violated criterion:** External launcher mutation must not overwrite an
  unrelated hard-linked file.
- **Evidence:** Regular files are accepted without checking `st_nlink`.
- **Impact:** Migration or rollback could overwrite another hard-linked file.
- **Solution:** Preserve files with `st_nlink != 1`.
- **Disposition:** Confirmed Low risk; non-blocking and optional for MVP.

### Informational

#### HARPIA-CYCLE7-INFORMATIONAL-001 — Real harness CLI interoperability remains limited

- **Source:** All reviewers and gates
- **Evidence:** Only the real OpenCode registration experiment was run;
  Codex and Claude CLIs were not invoked.
- **Disposition:** Accepted environment limitation.

#### HARPIA-CYCLE7-INFORMATIONAL-002 — Context handoff remains pending

- **Source:** Review reports
- **Evidence:** Context still contains parts of the former lifecycle
  description and requires the final context-reviewer handoff.
- **Disposition:** Pending context maintenance.

## Consolidated disposition

- No Critical finding was confirmed in the final integration review.
- One High and four Medium findings block promotion.
- The launcher itself is now confirmed functional through PATH smoke and
  subcommand evidence; the remaining High concerns multi-layer rollback.
- No automatic correction was applied.

## Operator disposition

The operator approved this task with the remaining findings accepted as MVP
residuals or deferred improvements:

- OpenCode multi-layer rollback;
- JSONC string-preservation edge cases;
- broad stale-reference matching in development-residue scenarios;
- OpenCode postcondition verification;
- absolute-path versus bare-command contract evidence;
- Low coverage gaps;
- hard-linked launcher handling;
- real Codex and Claude Code CLI interoperability.

The operator confirmed that clean reinstall now works and accepted these
findings because they are conditional, low-probability, deferred, or outside
the current MVP reliability boundary. This approval does not claim that the
accepted findings are resolved.

The final context-reviewer handoff is authorized.

## Final promotion record

- The operator approved the task with the remaining OpenCode multi-layer,
  JSONC, stale-reference, postcondition, command-contract, coverage,
  hard-link, and real-CLI findings accepted as MVP residuals or deferred
  improvements.
- The final `context-reviewer` handoff completed and updated only:
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.
- Architect validation of the context-only diff passed:
  `git diff --check -- .harpia/context`.
- Fresh verification remained successful: 69 focused tests, 89 full tests,
  Ruff, mypy, and diff check passed.
- The operator-run clean reinstall confirmed the managed lifecycle; stale
  development launcher residue remains an accepted limitation.
- Real Codex and Claude Code CLIs remain untested.
- Promotion result: promoted with recorded accepted residual risks. No commit
  or push was performed.
