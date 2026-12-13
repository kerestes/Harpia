---
signature_version: 2
task_id: HARPIA-MCP-UNINSTALL-AND-ROLLBACK-CORRECTION
kind: corrective
status: promoted
date: '2026-11-28'
module: legacy-archive
objective: Ensure that the MCP installation and removal lifecycle never leaves a preserved
  harness registration pointing to a deleted launcher and never leaves a successful
  harness registration without a recoverable Harpia runtime and ownership state after
  installation failure.
scope_summary: MCP uninstall and rollback correction
keywords:
- a
- after
- and
- correction
- deleted
- ensure
- failure
- harness
- harpia
- installation
- launcher
- leaves
- lifecycle
- mcp
- never
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-MCP-RUNTIME-CORRECTION.md
replacement_task: null
accepted_findings:
- harpia-corr-high-001
- harpia-qa-002
- mcp-ownership-001
- mcp-rev-002
- mcp-rev-003
- r2-003
- r2-corr-001
- sec-004-r1
result_summary: null
verification_summary: null
source_path: null
---
# Task: MCP uninstall and rollback correction

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: Operator explicitly authorized a second correction-only cycle on 2026-11-28
- Origin task: `.harpia/tasks/past/2026-11-28-mcp-runtime-correction.md`
- Replacement task: none

This task is limited to two real product defects identified during the prior
corrective review. It must not reopen unrelated defensive hardening or
reporting improvements.

## Objective

Ensure that the MCP installation and removal lifecycle never leaves a
preserved harness registration pointing to a deleted launcher and never leaves
a successful harness registration without a recoverable Harpia runtime and
ownership state after installation failure.

## Approved scope decision

The operator evaluated the prior findings for practical probability, current
impact, and overengineering. Only these two findings are accepted into this
correction:

- `HARPIA-CORR-HIGH-001` / origin `SEC-004-R1` and `HARPIA-QA-D001`.
- `HARPIA-CORR-HIGH-002` / origin `R2-CORR-001` and
  `SEC-004-R2/B-001-R1`.

Explicitly excluded and accepted outside this cycle:

- incomplete uninstall registration reporting;
- recursive YAML definitions;
- special-file manifest/config reads;
- path-based TOCTOU residual behavior;
- real harness CLI interoperability evidence.

These exclusions are operator dispositions, not evidence that the excluded
observations are impossible.

## Context and evidence

Read before acting:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-mcp-runtime-correction.md`
- this task

The current implementation already passes the previous corrective verification
suite. The remaining work is behaviorally narrow and must not broaden the
runtime or harness scope.

## Scope and non-goals

### Included

- Prevent launcher deletion when a preserved or unverifiable Harpia
  registration still depends on that launcher.
- Ensure registration removal and launcher removal have a safe ordering or
  compensation rule.
- Make registration rollback verifiable.
- Keep newly created launchers when rollback cannot prove that a registration
  was removed.
- Ensure manifest/ownership persistence failure cannot report an install as
  successfully owned.
- Add focused regression tests for both origin findings.

### Excluded

- Uninstall reporting categories not required to prevent broken state.
- Recursive YAML cycle detection.
- Special-file rejection beyond behavior already implemented.
- Descriptor-relative filesystem hardening.
- New MCP tools.
- `harpia init`.
- Planner, stacks, decider, Ollaya, or scaffolding behavior.
- New harnesses or transports.
- Real CLI interoperability.
- Legacy migration or compatibility behavior.
- Unrelated refactoring.

## Correction axes and individual checks

### Axis A — Preserve launchers referenced by preserved registrations

#### A-001 — Preserved registrations block launcher removal

- Origin finding: `HARPIA-CORR-HIGH-001`
- [ ] If a manifest-owned Harpia registration is preserved, conflicting, or
      unverifiable, the corresponding managed and external launchers are not
      removed.
- [ ] If a registration is missing because it was already removed, launcher
      removal remains safe.
- [ ] If all registrations are removed successfully or are already absent,
      unchanged owned launchers can be removed.
- [ ] A regression test proves that a preserved registration and launcher
      cannot produce a successful state with the launcher deleted.

#### A-002 — Registration removal failure preserves runtime references

- Origin finding: `SEC-004-R1`
- [ ] If any registration removal fails, launchers referenced by the remaining
      registrations are retained.
- [ ] The result is non-success and does not claim complete removal.
- [ ] Existing unrelated files and harness configuration remain untouched.
- [ ] A regression test covers failure after at least one registration has
      already been removed.

### Axis B — Transactional installation ownership and rollback

#### B-001 — Registration success requires ownership persistence

- Origin finding: `MCP-OWNERSHIP-001` / `MCP-REV-002`
- [ ] A registration is not reported as successfully owned unless the current
      manifest contains matching ownership evidence.
- [ ] Manifest persistence failure produces a non-success installation result.
- [ ] The implementation does not silently leave a registration without
      ownership.
- [ ] A regression test forces manifest persistence failure after registration.

#### B-002 — Rollback is verified

- Origin finding: `R2-CORR-001` / `R2-003` / `HARPIA-QA-002`
- [ ] Every completed registration is included in rollback when installation
      ownership finalization fails.
- [ ] Every rollback result is checked.
- [ ] If rollback succeeds, newly created launchers and runtime are cleaned up
      consistently.
- [ ] If rollback fails, referenced launchers are retained rather than deleted.
- [ ] The result reports a non-success residual state without claiming clean
      installation.
- [ ] A regression test covers rollback failure and verifies that no
      registration points to a deleted launcher.

#### B-003 — Retry behavior remains safe

- Origin finding: prior ownership-persistence portion of
  `MCP-REV-003` / `R2-003`
- [ ] A failed installation can be retried without silently treating an
      unverified registration as owned.
- [ ] Existing verified ownership behavior from the prior corrective task
      remains passing.
- [ ] No new migration or legacy-manifest behavior is introduced.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/uninstaller.py`
- `src/harpia/install/manifest.py`, only if required to preserve ownership
  invariants
- `src/harpia/adapters/harness/**`, only if required for rollback/removal
  coordination
- `tests/test_install_real.py`
- `tests/test_uninstaller.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- new correction-focused tests under `tests/`

Do not modify future tasks, planner content, catalog files, project
initialization, MCP schemas unrelated to lifecycle ownership, or harness
configuration behavior unrelated to launcher preservation.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

The architect must record exact exit codes, warnings, limitations, and the
focused regression evidence. No reviewer may start while any declared
verification command fails.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: none
- Gate selections declined by the operator:
  `mcp-specialist`, `security-reviewer`, `qa-engineer`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
this task before acting.

## Worktree plan

Not parallelized. Installer, uninstaller, ownership, and regression tests share
the same correction boundary. The implementer works in the current task
context. No other agent may modify the whitelist.

## Risks and open decisions

- The correction must not expand into general filesystem hardening.
- A rollback failure must leave a truthful, usable residual state even if full
  cleanup is impossible.
- The accepted reporting limitation must not be reintroduced as an implicit
  requirement unless a new operator decision authorizes it.
- The accepted TOCTOU limitation must remain documented and must not be
  described as descriptor-relative hardening.

## Completion evidence

Architect verification after the implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_uninstaller.py tests/test_install_script.py tests/test_uninstall_script.py tests/test_mcp_server.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
  — exit code 0; 139 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 179 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 38 source files.
- `git diff --check`
  — exit code 0.

Limitations:

- Real OpenCode, Codex, and Claude Code CLIs were not invoked.
- Previously accepted defensive and residual-risk exclusions remain outside
  this correction task.
- No commit or push was performed.

Implementation report: received from `python-implementer`; the architect
inspected the repository and independently reran every declared verification
command. Only `reviewer` and `reviewer-2` are selected for the next review
stage; all optional gates are declined for this cycle.

## Corrective review report

The two selected independent reviewers completed without optional gates.
Reviewer-2 independently reproduced two in-scope High findings. The architect
also reproduced the runtime-retention defect with a focused direct check.

Model-family limitation: reviewer-2 reports that implementer and reviewer-1
families are unknown. No cross-family diversity claim is made.

### High

#### HARPIA-CYCLE3-HIGH-001 — Preserved launcher can lose its managed runtime

- **Source:** `reviewer-2` HARPIA-CORR-HIGH-001; architect reproduction
- **File and line:** `src/harpia/install/uninstaller.py:441-487`
- **Violated criterion:** A-001 — preserved registrations must prevent deletion
  of the referenced launcher and runtime.
- **Evidence:** When `bin/harpia-mcp` is already in `preserved` and `.venv` is
  in `removable`, `_preserve_mcp_runtime_for_registrations()` returns without
  retaining `.venv`. The architect reproduction produced
  `venv_removable=True` and `launcher_preserved=True`. Reviewer-2 reproduced
  `apply_uninstall=True`, retained launcher, and deleted `.venv`.
- **Cause:** Runtime retention only checks whether an MCP launcher is still in
  `removable`; it does not retain the runtime when the launcher was already
  preserved.
- **Impact:** A preserved MCP registration keeps its launcher but loses the
  interpreter runtime referenced by that launcher, leaving the registration
  unusable.
- **Potential solution:** Retain `.venv` whenever a preserved or unverifiable
  registration references a retained managed MCP launcher. Add a regression
  test for a preserved launcher plus removable runtime.
- **Relevance assessment:** Real current product defect. This can occur when a
  user edits or conflicts with a harness registration and then uninstalls. It
  directly breaks the installed MCP runtime.
- **Overengineering assessment:** The required fix is narrow and local; it
  does not require general filesystem hardening.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-CYCLE3-HIGH-002 — Failed rollback leaves registration without ownership

- **Source:** `reviewer-2` HARPIA-CORR-HIGH-002; origin
  `R2-CORR-001` / `SEC-004-R2/B-001-R1`
- **File and line:** `src/harpia/install/installer.py:1393-1410`,
  `src/harpia/install/installer.py:1448-1477`
- **Violated criterion:** B-001/B-003 — failed installation must not leave a
  registration without recoverable ownership state or a safe retry path.
- **Evidence:** If manifest persistence fails and registration rollback also
  fails, the installer correctly retains the registration, runtime, and
  launcher, but no `manifest.yml` exists. A later retry therefore encounters
  an unproven `.venv` and cannot safely resume.
- **Cause:** Rollback-failure handling preserves runtime references but does
  not create or preserve durable ownership/recovery evidence.
- **Impact:** The surviving registration is outside Harpia's ownership
  management; uninstall cannot discover it and a retry cannot reconcile it.
- **Potential solution:** Add a durable transaction/recovery record, or retain
  a verified ownership manifest whenever residual registrations are
  intentionally kept. Provide an explicit recoverable retry path.
- **Relevance assessment:** Real current lifecycle defect, although triggered
  by a failure combination. It can leave a broken or unmanaged installation
  after a partial install.
- **Overengineering assessment:** A full transaction system would be excessive,
  but a minimal durable recovery state or safe retention contract is
  proportional to the ownership feature.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Medium

No Medium findings were confirmed by the selected reviewers.

### Low

#### HARPIA-CYCLE3-LOW-001 — Missing preserved-registration regression test

- **Source:** `reviewer` HARPIA-REVIEW-LOW-001
- **File and line:** `.harpia/tasks/current.md:103-104`,
  `tests/test_mcp_runtime_corrections.py:1241-1377`
- **Violated criterion:** A-001 regression-test requirement.
- **Evidence:** The tests do not cover a preserved/conflicting registration
  while proving that both the managed and external launchers and runtime are
  retained.
- **Cause:** Existing tests cover ownership retry and rollback, but not this
  preserved-registration state.
- **Impact:** The runtime-retention behavior can regress without detection.
- **Potential solution:** Add a deterministic preserved-registration uninstall
  fixture.
- **Relevance assessment:** Relevant test gap because the associated High
  behavior defect is real. It is not a separate product defect.
- **Overengineering assessment:** The test is small and proportionate; it
  should be added as part of the High correction.
- **Disposition:** Confirmed Low coverage gap; non-blocking by severity but
  should accompany the High correction.

#### HARPIA-CYCLE3-LOW-002 — Missing partial-registration-removal regression test

- **Source:** `reviewer` HARPIA-REVIEW-LOW-002
- **File and line:** `.harpia/tasks/current.md:113-114`,
  `tests/test_mcp_runtime_corrections.py:1241-1377`
- **Violated criterion:** A-002 regression-test requirement.
- **Evidence:** No test simulates one successful registration removal followed
  by a later removal failure while proving that referenced launchers remain.
- **Cause:** The implementation path exists, but the required failure-ordering
  fixture is absent.
- **Impact:** The launcher-retention guarantee after partial registration
  removal is not protected against regression.
- **Potential solution:** Add a fake-adapter fixture with one success followed
  by failure and assert non-success plus retained launchers and runtime.
- **Relevance assessment:** Relevant coverage gap for the rollback/removal
  safety invariant.
- **Overengineering assessment:** Small and proportionate; should be included
  with the High correction.
- **Disposition:** Confirmed Low coverage gap; non-blocking by severity but
  should accompany the High correction.

### Informational

#### HARPIA-CYCLE3-INFORMATIONAL-001 — Real harness CLIs remain uninvoked

- **Source:** Both reviewers
- **File and line:** `tests/test_harness_adapters.py`; task evidence
- **Violated criterion:** None; explicitly excluded by operator decision.
- **Evidence:** Focused and full tests use deterministic fixtures; real
  OpenCode, Codex, and Claude Code CLIs were not invoked.
- **Cause:** Environment limitation and explicit task scope.
- **Impact:** Installed-version interoperability remains unverified.
- **Potential solution:** Run real-CLI checks in a future environment where
  those CLIs are available.
- **Disposition:** Accepted informational limitation; not a blocker for this
  task.

## Individual-check disposition

- **A-001:** Unresolved because the runtime can be deleted when the launcher is
  already preserved; behavior and dedicated test remain incomplete.
- **A-002:** Ordering exists, but dedicated partial-failure coverage remains
  incomplete.
- **B-001:** Unresolved for combined manifest-persistence and rollback failure.
- **B-002:** Rollback outcomes are checked, but failed rollback leaves no
  recoverable ownership record.
- **B-003:** Normal verified retry behavior passes; failed-rollback retry
  remains unsafe.

## Deviation report and operator disposition

This task retains only the two accepted product defects as correction checks.
After implementation and review, the architect will report findings ordered by
severity and will explicitly evaluate their practical relevance and any
overengineering concern. No further corrective cycle may begin without a new
explicit operator decision.

## Final promotion record

- The operator approved this task with `HARPIA-CYCLE3-HIGH-001` deferred to
  `BACKLOG-MCP-UNINSTALL-PRESERVED-RUNTIME`.
- `HARPIA-CYCLE3-HIGH-002`, the Low coverage gaps, and the real-harness CLI
  limitation were accepted as residual or informational findings.
- The final `context-reviewer` handoff completed and updated only:
  `.harpia/context/index.md`, `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.
- Architect validation of the context-only diff passed:
  `git diff --check -- .harpia/context`.
- Fresh task verification remained successful: 139 focused tests, 179 full
  tests, Ruff, mypy, and diff check passed.
- Real OpenCode, Codex, and Claude Code CLIs remain untested.
- Promotion result: promoted with recorded accepted residual risks and one P1
  backlog card. No commit or push was performed.

## Operator disposition

On 2026-11-28, the operator approved this task with accepted residual findings.
`HARPIA-CYCLE3-HIGH-001` is deferred to
`.harpia/tasks/backlog/mcp-uninstall-preserved-runtime-P1.md`. The operator
accepted `HARPIA-CYCLE3-HIGH-002`, the Low coverage findings, and the
Informational limitation as residual risk for the current project state.

This approval is not a correction and does not claim that the accepted
findings are resolved. The required final context-reviewer handoff completed,
and the task was promoted with the recorded residual risks and backlog
reference.
