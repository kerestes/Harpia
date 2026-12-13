---
signature_version: 2
task_id: HARPIA-MCP-RUNTIME-CORRECTION
kind: corrective
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Correct the confirmed deviations from the origin task while preserving
  the implemented MCP runtime, launcher, harness adapter, and ownership contracts.
scope_summary: MCP runtime correction
keywords:
- adapter
- and
- confirmed
- contracts
- correct
- correction
- deviations
- from
- harness
- implemented
- launcher
- mcp
- origin
- ownership
- preserving
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-MCP-RUNTIME-AND-HARNESS-REGISTRATION.md
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-MCP-UNINSTALL-AND-ROLLBACK-CORRECTION.md
accepted_findings:
- harpia-qa-001
- harpia-qa-002
- harpia-qa-003
- mcp-launcher-001
- mcp-ownership-001
- mcp-rev-002
- mcp-rev-003
- mcp-rev-004
- mcp-rev-005
- mcp-uninstall-001
- r2-001
- r2-002
- r2-003
- r2-004
- r2-005
- sec-001
- sec-002
- sec-003
- sec-004
- sec-005
- sec-006
- sec-007
result_summary: null
verification_summary: null
source_path: null
---
# Task: MCP runtime correction

## Status and authorization

- Status: deprecated
- Type: corrective
- Authorization: Operator explicitly requested a correction-only cycle on 2026-11-28: "perfeito, uma task corretiva sera necessaria ... pode lançar o ciclo corretivo"
- Origin task: `.harpia/tasks/past/2026-11-28-mcp-runtime-and-harness-registration.md`
- Replacement task: `.harpia/tasks/current.md` — MCP uninstall and rollback correction

This is a correction-only task. It must not broaden the original MCP runtime
scope, add new harnesses, or implement future project/bootstrap behavior.

## Objective

Correct the confirmed deviations from the origin task while preserving the
implemented MCP runtime, launcher, harness adapter, and ownership contracts.

Corrections are grouped by logical axes to keep implementation bounded. Every
origin finding remains an explicit acceptance check below; a grouped fix is
complete only when all checks in its axis pass.

The operator explicitly confirmed that no legacy migration or compatibility
behavior is required. The correction targets the current clean-install
contract only.

## Context and evidence

Read before acting:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-mcp-runtime-and-harness-registration.md`
- this task

Origin verification evidence:

- Focused tests: 85 passed.
- Full tests: 129 passed.
- Ruff, mypy, and diff check passed.
- Real OpenCode, Codex, and Claude Code CLIs were not invoked.

The origin task's independent reports were produced by `reviewer`,
`reviewer-2`, `mcp-specialist`, `security-reviewer`, and `qa-engineer`.

## Scope and non-goals

### Included

- Correct launcher argument forwarding.
- Correct bounded external MCP launcher uninstall planning.
- Transactional or safely verified registration ownership persistence.
- Preservation of prior ownership across non-destructive retry outcomes.
- Canonical registration identity validation.
- Safe Codex table removal.
- Safe OpenCode configuration-layer handling.
- JSON-compatible registration definition validation.
- Complete partial-uninstall registration reporting.
- Safe ordering or compensation for launcher and registration removal.
- Correction of the identified harness-configuration race windows within the
  current filesystem safety model.
- Rejection of special-file targets before reads or writes.
- Required post-write digest verification.
- Regression tests for every individual origin finding.

### Excluded

- New MCP tools.
- `harpia init`.
- Project registration.
- Planner creation or behavior.
- Stack catalog or stack templates.
- Decider, Ollaya, or scaffolding behavior.
- New harness support.
- Real-harness interoperability claims when CLIs are unavailable.
- Unrelated refactors.
- Reopening accepted findings from older tasks that are not listed below.
- Automatic correction of Informational origin observations.

## Correction axes and individual checks

### Axis A — Launcher argument and external lifecycle

#### A-001 — Correct launcher argv forwarding

- Origin finding: `MCP-LAUNCHER-001`
- [ ] Generated `harpia` and `harpia-mcp` launchers pass a fixed program name
      before `"$@"`.
- [ ] The first option, subcommand, and all subsequent arguments reach Python
      unchanged.
- [ ] Tests cover both launchers and multiple argument shapes.

#### A-002 — Remove the external MCP launcher

- Origin findings: `MCP-UNINSTALL-001`, `R2-001`, `HARPIA-QA-001`
- [ ] Uninstall accepts only the two bounded external launcher paths:
      `harpia` and `harpia-mcp`.
- [ ] An unchanged owned `$HOME/.local/bin/harpia-mcp` is removable.
- [ ] A modified, symlinked, conflicting, or unverifiable MCP launcher is
      preserved and reported.
- [ ] The manifest is finalized consistently after successful removal.

### Axis B — Registration identity and ownership persistence

#### B-001 — Persist ownership transactionally

- Origin findings: `MCP-OWNERSHIP-001`, `MCP-REV-002`, `R2-003`,
  `HARPIA-QA-002`
- [ ] A successful harness registration cannot be reported as owned unless
      the current manifest contains matching ownership evidence.
- [ ] Manifest write failure causes a safe failure, rollback, or explicit
      non-success result; it cannot silently orphan a registration.
- [ ] Tests cover registration success followed by manifest persistence
      failure.

#### B-002 — Preserve ownership across retries

- Origin finding: `MCP-REV-003`
- [ ] Existing verified Harpia-owned registration records survive skipped,
      preserved, conflicting, or unavailable current attempts.
- [ ] A later successful registration can safely update a verified current
      manifest.
- [ ] A missing, invalid, or unverified manifest is never silently treated as
      Harpia-owned.
- [ ] Tests cover unavailable-harness-to-available-harness retries.

#### B-003 — Restrict registration identity

- Origin finding: `SEC-001`
- [ ] Manifest registration ownership is limited to supported harnesses.
- [ ] Ownership scope is restricted to the supported user scope.
- [ ] The registration name is restricted to `harpia`.
- [ ] The definition must match the adapter-generated current
      `harpia-mcp` definition.
- [ ] A crafted registration for an unrelated server is rejected or preserved
      and cannot be removed.

#### B-004 — Require post-write digest evidence

- Origin finding: `SEC-006`
- [ ] Failure to read a newly written launcher digest is a non-success outcome.
- [ ] The installer does not report successful ownership while omitting the
      launcher from the manifest.
- [ ] Regression coverage verifies the failed digest path.

### Axis C — Harness configuration safety

#### C-001 — Preserve Codex configuration after the Harpia table

- Origin finding: `R2-002`
- [ ] Codex removal recognizes table boundaries when comments are present.
- [ ] Unrelated following tables, comments, array tables, and settings remain
      byte-for-byte or semantically preserved according to the chosen writer
      contract.
- [ ] Ambiguous table boundaries cause safe preservation instead of deletion.
- [ ] Regression fixtures cover comments and following tables.

#### C-002 — Handle OpenCode configuration precedence

- Origin finding: `MCP-REV-004`
- [ ] When both supported OpenCode global config layers exist, the adapter
      observes their documented precedence.
- [ ] A conflicting effective definition is not silently hidden by editing the
      other file.
- [ ] The adapter either updates the effective layer safely or returns an
      explicit conflict/preservation result.
- [ ] Regression coverage includes both `opencode.json` and `opencode.jsonc`.

#### C-003 — Reject malformed registration definitions safely

- Origin findings: `MCP-REV-005`, `R2-005`, `SEC-007`,
  `HARPIA-QA-003`
- [ ] Registration definitions are recursively restricted to supported
      JSON-compatible values.
- [ ] Timestamp, set, object, and other unsupported YAML values cannot reach
      the digest function.
- [ ] Digest serialization failures become safe manifest rejection results.
- [ ] Uninstall planning returns a preservation/rejection result instead of a
      traceback.

#### C-004 — Eliminate or explicitly contain adapter mutation races

- Origin findings: `SEC-002`, `SEC-003`
- [ ] Adapter removal revalidates the exact ownership definition immediately
      before mutation.
- [ ] Configuration writes and removals use the strongest safe atomic or
      compare-and-replace behavior available within the current supported
      platform contract.
- [ ] Symlinked path components remain rejected.
- [ ] Tests cover replacement or changed-content detection between observation
      and mutation where deterministic simulation is possible.
- [ ] Any remaining path-based race is documented as a new explicit residual
      risk rather than described as fully hardened.

### Axis D — Uninstall transaction and reporting

#### D-001 — Avoid broken registrations after partial uninstall

- Origin finding: `SEC-004`
- [ ] Registration removal occurs before launcher removal, or an equivalent
      rollback/compensation mechanism guarantees no broken registration is left
      by a failed sequence.
- [ ] Failure of one registration preserves usable remaining launchers and
      reports all remaining targets.
- [ ] Regression coverage exercises registration-removal failure.

#### D-002 — Report remaining registrations

- Origin finding: `R2-004`
- [ ] Every early filesystem-failure return identifies registrations that were
      not attempted and remain present.
- [ ] Typed results and CLI output distinguish removed, failed, preserved, and
      remaining registrations.
- [ ] Regression coverage verifies the partial-result categories.

### Axis E — Target-type hardening

#### E-001 — Reject special-file targets before reading

- Origin finding: `SEC-005`
- [ ] FIFOs, sockets, devices, and other non-regular targets are rejected
      before content reads or writes.
- [ ] Such targets are preserved and reported without blocking.
- [ ] Regression coverage exercises at least one special-file disposition
      without hanging the test process.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/manifest.py`
- `src/harpia/install/uninstaller.py`
- `src/harpia/adapters/harness/**`
- `tests/test_install_real.py`
- `tests/test_uninstaller.py`
- `tests/test_install_script.py`
- `tests/test_uninstall_script.py`
- `tests/test_harness_adapters.py`
- new correction-focused tests under `tests/`

Do not modify `install.sh`, `uninstall.sh`, project initialization code,
planner content, catalog files, stack templates, engine use cases unrelated to
this correction, or future-task files.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py tests/test_harness_adapters.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

The architect must record exact exit codes, warnings, and limitations. No
reviewer or gate may start while any declared verification command fails.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator:
  `mcp-specialist`, `security-reviewer`, `qa-engineer`
- Gate selections declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
this task before acting.

## Worktree plan

Not parallelized. All correction axes share installer, manifest, uninstaller,
adapter, and test ownership. The implementer works in the current task
context. No other agent may modify the whitelist.

## Risks and open decisions

- The correction must not silently broaden supported harnesses or transports.
- Any chosen configuration writer must preserve unrelated user data according
  to a tested contract.
- If descriptor-relative no-follow operations are unavailable, the remaining
  race must be reported explicitly for operator disposition.
- A safe ownership update must distinguish a verified Harpia manifest from an
  invalid or unrelated manifest.
- Real harness CLI interoperability remains an environment limitation unless
  real CLIs become available.

## Completion evidence

Architect verification after the corrective implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py tests/test_harness_adapters.py`
  — exit code 0; 92 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 143 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 38 source files.
- `git diff --check`
  — exit code 0.
- Additional architect reproduction:
  `uv run python - <<'PY' ... json_compatible_definition(...) ... PY`
  with `definition: &x {self: *x}` — exit code 1; raw
  `RecursionError: maximum recursion depth exceeded` was reproduced.

Limitations:

- Real OpenCode, Codex, and Claude Code CLIs were not invoked. Adapter behavior
  remains covered by deterministic fixtures.
- Descriptor-relative no-follow filesystem guarantees remain unavailable; the
  implementer reports that the residual path-based TOCTOU risk is documented
  for handoff.
- No commit or push was performed.

Implementation report: received from `python-implementer`; the architect
inspected the current repository and independently reran every declared
verification command. Corrective review reports, gate reports, and the final
context-reviewer handoff remain pending.

## Deviation report and operator disposition

The architect consolidated the independent reports from `reviewer`,
`reviewer-2`, `mcp-specialist`, `security-reviewer`, and `qa-engineer`.
Duplicate reports were unified while retaining all source identifiers.
No Critical finding was confirmed.

Model-family limitation: reviewer-2 identified the implementer and reviewer
families as unknown. The reports do not establish cross-family diversity, so
the architect makes no cross-family diversity claim.

### High

#### HARPIA-CORR-HIGH-001 — Preserved registrations can leave broken launchers

- **Source:** `security-reviewer` SEC-004-R1; `qa-engineer`
  HARPIA-QA-D001
- **File and line:** `src/harpia/install/uninstaller.py:372-414`,
  `src/harpia/install/uninstaller.py:464-534`
- **Violated criterion:** D-001 — uninstall must not leave a preserved MCP
  registration pointing to a removed launcher.
- **Evidence:** Non-exact observations are placed in
  `registration_preserved`, but `apply_uninstall()` processes only
  `registration_removable` and continues to delete launchers. A deterministic
  probe produced `applied=True`, `launcher_exists=False`,
  `preserved_regs=1`, and `manifest_exists=True`.
- **Cause:** Preserved or unreadable registrations do not block launcher
  removal.
- **Impact:** A modified or conflicting registration can continue to reference
  `harpia-mcp` after its launcher has been deleted.
- **Potential solution:** Preserve referenced launchers whenever any
  registration is preserved, or provide verified compensation before removing
  the launcher.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

#### HARPIA-CORR-HIGH-002 — Registration rollback can orphan the MCP

- **Source:** `reviewer-2` R2-CORR-001; `security-reviewer`
  SEC-004-R2/B-001-R1
- **File and line:** `src/harpia/install/installer.py:1301-1351`,
  `src/harpia/install/installer.py:1400-1415`,
  `src/harpia/install/installer.py:1455-1480`
- **Violated criterion:** B-001/B-004 — registration and launcher ownership
  must remain consistent when manifest persistence or digest verification
  fails.
- **Evidence:** Registrations are changed before launcher digest collection.
  If digest collection or manifest persistence fails, rollback removal
  outcomes are not verified. The cleanup can remove newly created launchers
  while a harness registration remains.
- **Cause:** Digest generation and rollback verification are not fully inside
  one verified transaction.
- **Impact:** A failed install can leave a global MCP registration pointing to
  a deleted launcher without a valid ownership manifest.
- **Potential solution:** Complete digest generation and manifest construction
  before final registration success, verify every rollback result, and retain
  referenced launchers when rollback cannot be proven complete.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

#### HARPIA-CORR-HIGH-003 — Adapter path-based TOCTOU remains

- **Source:** `security-reviewer` SEC-002/SEC-003-R1;
  `mcp-specialist` MCP-GATE-002
- **File and line:** `src/harpia/adapters/harness/base.py:43-57`,
  `src/harpia/adapters/harness/base.py:142-178`,
  adapter removal paths, `src/harpia/install/uninstaller.py:452-520`
- **Violated criterion:** C-004 — eliminate or explicitly contain adapter
  mutation races.
- **Evidence:** Immediate content revalidation and atomic replacement exist,
  but temporary-file creation and replacement remain path-based and do not
  provide descriptor-relative no-follow guarantees.
- **Cause:** The supported platform implementation does not use directory
  descriptors or openat-style mutation.
- **Impact:** A concurrent parent-path or target replacement can still redirect
  a write or removal.
- **Potential solution:** Use descriptor-relative no-follow operations,
  inode comparisons, and compare-and-replace semantics.
- **Disposition:** Confirmed residual risk, not silently accepted. The task
  documents the limitation, but explicit operator acceptance is still pending.

### Medium

#### HARPIA-CORR-MEDIUM-001 — Uninstall registration reporting is incomplete

- **Source:** `reviewer` D002-001; `reviewer-2` R2-CORR-002;
  `mcp-specialist` MCP-GATE-001; `security-reviewer` R2-004-R1;
  `qa-engineer` HARPIA-QA-D002
- **File and line:** `src/harpia/install/uninstaller.py:92-103`,
  `src/harpia/install/uninstaller.py:457-495`,
  `src/harpia/install/uninstaller.py:507-533`,
  `src/harpia/install/uninstaller.py:555-563`,
  `src/harpia/install/uninstaller.py:655-676`
- **Violated criterion:** D-002 — typed results and CLI output must
  distinguish removed, preserved, failed, and remaining registrations.
- **Evidence:** `UninstallResult` has no explicit preserved-registration
  result field. Preserved registrations are available only through the plan,
  `remaining_registrations` can remain empty after filesystem failure, and
  successful CLI output does not print `removed_registrations`.
- **Cause:** Apply-time result aggregation tracks mainly removable and failed
  registrations.
- **Impact:** Programmatic callers and users cannot reliably determine which
  registrations were removed, preserved, failed, or remain.
- **Potential solution:** Add explicit preserved and remaining registration
  fields, populate all categories on every early return, and print removed,
  preserved, failed, and remaining registrations.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

#### HARPIA-CORR-MEDIUM-002 — Recursive YAML definitions can crash uninstall

- **Source:** `reviewer` C003-001; origin findings `MCP-REV-005`,
  `R2-005`, `SEC-007`, `HARPIA-QA-003`
- **File and line:** `src/harpia/adapters/harness/registration.py:79-100`,
  `src/harpia/install/manifest.py:230-253`
- **Violated criterion:** C-003 — malformed registration definitions must
  produce safe rejection results, never a traceback.
- **Evidence:** A recursive YAML anchor such as
  `definition: &x {self: *x}` can cause `build_uninstall_plan()` to raise
  `RecursionError`.
- **Cause:** Recursive mappings are not cycle-checked, and parsing catches
  `TypeError`/`ValueError` but not recursion failures.
- **Impact:** Uninstall planning can terminate unexpectedly instead of
  preserving and reporting the malformed registration.
- **Potential solution:** Track visited object identities or impose a recursion
  limit during JSON normalization, converting cycles and depth failures into
  `ManifestError`.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

### Low

#### HARPIA-CORR-LOW-001 — Manifest and global config special files are not rejected before reads

- **Source:** `reviewer-2` R2-CORR-003; `security-reviewer` SEC-005-R1
- **File and line:** `src/harpia/install/uninstaller.py:191-211`,
  `src/harpia/install/manifest.py:88-100`,
  `src/harpia/install/installer.py:1570-1587`
- **Violated criterion:** E-001 — special-file targets must be rejected before
  reads or writes.
- **Evidence:** The uninstaller can pass a FIFO or device manifest to
  `inspect_manifest()` before checking that it is a regular file. Existing
  `config.yml` is also passed to the canonical loader without a regular-file
  check. The special-file regression covers launcher and harness targets but
  not these reads.
- **Cause:** Regular-file checks were added to some target paths but not all
  manifest and configuration reads.
- **Impact:** FIFO reads can block; other special files can produce unsafe or
  misleading behavior.
- **Potential solution:** Use `lstat()` and require regular files before every
  manifest and global-config read, preserving and reporting non-regular
  targets.
- **Disposition:** Confirmed unresolved deviation; promotion blocked pending
  operator disposition.

### Informational

#### HARPIA-CORR-INFORMATIONAL-001 — Real harness CLIs were not invoked

- **Source:** All five reviewers and gates
- **File and line:** `tests/test_harness_adapters.py`; task verification
  evidence
- **Violated criterion:** None; environment limitation.
- **Evidence:** Focused and full tests use deterministic fixtures. Real
  OpenCode, Codex, and Claude Code executables were not invoked.
- **Cause:** No fresh real-harness interoperability evidence was available.
- **Impact:** Installed-version CLI behavior remains unverified.
- **Potential solution:** Run isolated real-CLI checks when those executables
  are available, without treating fixture tests as equivalent evidence.
- **Disposition:** Informational environment limitation; do not claim real
  harness interoperability.

#### HARPIA-CORR-INFORMATIONAL-002 — Context handoff remains pending

- **Source:** Corrective review process
- **File and line:** `.harpia/context/**`
- **Violated criterion:** None; required finalization stage.
- **Evidence:** The context reviewer has not yet reviewed the corrected
  repository.
- **Cause:** Operator disposition is required before the final handoff.
- **Impact:** Context documents have not yet been updated with the corrected
  implementation state.
- **Potential solution:** After operator disposition, run `context-reviewer`
  and inspect its context-only diff.
- **Disposition:** Pending; not an implementation finding.

## Individual corrective-check disposition

- **Resolved:** A-001, A-002, B-002, B-003, B-004, C-001, C-002, C-004
  conditionally, and D-001's registration-before-launcher ordering.
- **Unresolved:** B-001 rollback completion, C-003 recursive-definition safety,
  D-001 preserved-registration precondition, D-002 reporting completeness, and
  E-001 manifest/global-config special-file coverage.
- **Residual pending operator acceptance:** C-004 path-based TOCTOU risk.
- **Origin findings still unresolved:** `MCP-OWNERSHIP-001`,
  `MCP-REV-002`, `R2-003`, `HARPIA-QA-002`, `SEC-004`, `R2-004`, and
  `SEC-005`.
- **No Critical finding identified.**

## Consolidation notes

- Duplicate reports were unified by logical correction axis.
- No finding was rejected.
- The 103-test augmented MCP gate run is additional evidence and does not
  replace the task's declared verification commands.
- The task remains under review.

## Operator disposition

Pending. The architect must wait for the operator to approve with accepted
residual findings or request another correction-only cycle. Promotion and the
final context-reviewer handoff are blocked.

## Corrective-cycle disposition

On 2026-11-28, the operator evaluated the remaining findings by practical
impact and authorized a new correction-only cycle limited to the two confirmed
product defects:

1. preserved registrations must prevent removal of their referenced launchers;
2. registration/ownership rollback must not orphan a harness registration.

The incomplete uninstall reporting finding is accepted outside this correction
scope as a lower-priority operational improvement. Recursive YAML definitions,
special-file reads, path-based TOCTOU behavior, and real-harness CLI evidence
are accepted outside this correction scope as defensive, residual, or
environment observations.

This task is deprecated without rewriting its implementation or review history.
The replacement task contains only the two accepted correction findings.
