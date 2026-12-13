---
signature_version: 2
task_id: HARPIA-TWO-STAGE-DISPOSABLE-LIFECYCLE
kind: standard
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: 'Rewrite the Linux installation and removal lifecycle in two ordered stages:'
scope_summary: two-stage installer and disposable managed lifecycle
keywords:
- and
- disposable
- in
- installation
- installer
- lifecycle
- linux
- managed
- ordered
- removal
- rewrite
- stage
- stages
- the
- two
origin_task: null
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-LIFECYCLE-ROLLBACK-AND-CONTINUATION-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: two-stage installer and disposable managed lifecycle

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` — operator authorization on 2026-11-28
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` — lifecycle rollback and continuation correction

The operator explicitly approved replacing the current ownership-heavy MVP
lifecycle with a disposable managed installation model and a two-stage
installer. No legacy compatibility or migration is required.

## Objective

Rewrite the Linux installation and removal lifecycle in two ordered stages:

1. make the bootstrap create the managed virtual environment and then continue
   under the managed interpreter;
2. replace internal manifest/digest ownership with a safe canonical-directory
   reset and rebuild model, while preserving unrelated external harness
   configuration.

The implementation must also clarify the interactive model-preference prompt
and prevent a host-Python dependency failure after the managed environment has
been created.

## Why this task starts with Stage 1

Stage 1 must be implemented first because the current failure occurs at the
interpreter boundary. The host Python starts the installer, creates the
managed environment, installs the package, and then continues importing
dependency-heavy modules from the host interpreter. That makes the installer
depend on incidental host packages such as `platformdirs` and `pydantic`.

Once Stage 1 establishes the managed-interpreter continuation boundary, Stage 2
can simplify the lifecycle without preserving the current ownership machinery.
The stages share installer/uninstaller files and must not be parallelized.

## Context and approved decisions

Read before acting:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-11-28-mcp-uninstall-and-rollback-correction.md`
- `.harpia/tasks/backlog/README.md`
- `.harpia/tasks/backlog/mcp-uninstall-preserved-runtime-P1.md`
- this task

Operator decisions:

- The canonical managed Harpia directory is disposable.
- Reinstallation may delete and recreate all content inside the canonical
  managed directory, including `config.yml`.
- Uninstall may remove the entire canonical managed directory after explicit
  confirmation.
- External harness configuration files remain preserved except for the
  Harpia-specific MCP entry named `harpia`.
- Other MCP entries and unrelated harness settings must remain intact.
- The external launchers `$HOME/.local/bin/harpia` and
  `$HOME/.local/bin/harpia-mcp` remain outside the managed directory and need
  only minimal conflict-safe handling.
- The previous P1 backlog card
  `BACKLOG-MCP-UNINSTALL-PRESERVED-RUNTIME` is superseded by this disposable
  lifecycle decision and must be marked `cancelled` with a History entry once
  this task's behavior is verified.
- No database, plugin runtime, generic command manifest, or event bus is
  introduced.
- No legacy manifest migration or compatibility behavior is required.

## Scope and non-goals

### Included

#### Stage 1 — Managed-interpreter continuation

- Keep the host/bootstrap phase dependency-light.
- Create the managed `.venv`.
- Install the Harpia package and dependencies into that `.venv`.
- Transfer execution to the managed interpreter for all dependency-dependent
  installation work.
- Carry onboarding results and authorized inputs through a typed, non-secret
  continuation state.
- Validate existing or newly created global configuration only from the
  managed interpreter.
- Ensure a host Python without `platformdirs` or `pydantic` cannot fail after
  the managed package installation solely because the process continued under
  the host interpreter.
- Preserve clear failure and cleanup behavior if continuation cannot start.

#### Stage 2 — Disposable managed lifecycle

- Remove the internal manifest/digest ownership requirement.
- Treat the canonical managed directory as disposable and rebuildable.
- Reinstall by safely resetting the canonical managed directory and rebuilding
  its `.venv`, launchers, configuration, and runtime files.
- Uninstall by safely removing the canonical managed directory after explicit
  confirmation.
- Preserve unrelated external files and harness configuration.
- Modify only the named `harpia` MCP entry in supported harness configuration.
- Keep other MCP entries and unrelated settings intact.
- Handle the two external launchers with minimal exact-path and content
  conflict checks.
- Remove the superseded P1 backlog card after recording its cancellation
  reason.

#### User-facing prompt

Use clear English wording such as:

```text
Preferred harness model 1 (optional; press Enter to continue):
Preferred harness model 2 (optional; press Enter to continue):
Preferred harness model 3 (optional; press Enter to continue):
```

An empty submitted line ends preference collection and continues installation.

### Excluded

- `harpia init`.
- Project registration.
- Planner content or harness-local planner files.
- Stack catalog and templates.
- `decide_stack` and `implement_stack`.
- New harnesses or MCP transports.
- General descriptor-relative filesystem hardening.
- Preservation of old manifests or migration from the previous ownership model.
- Deleting unrelated MCP servers or unrelated harness configuration.
- Deleting arbitrary files outside the canonical managed directory and the two
  exact external launcher paths.
- Real CLI interoperability claims when harness executables are unavailable.

## Approved lifecycle contracts

### Stage 1 contract

The installer must have a clear process boundary:

```text
host Python
  -> Ollaya onboarding and authorization
  -> create managed .venv
  -> pip install .
  -> typed continuation state
  -> managed .venv/bin/python
  -> configuration, harness registration, and finalization
```

The continuation must not rely on changing `sys.executable` or merely adding
the managed site-packages to `PYTHONPATH`. It must actually execute the
dependency-dependent phase with the managed interpreter.

The continuation state must not contain secrets, credentials, or tokens. A
failed continuation must return a non-success result and must not claim a
complete installation.

### Stage 2 contract

The canonical managed root is the only disposable Harpia-owned boundary.
Before reset or removal, validate its lexical path and reject symlinked path
components. The implementation must never recursively delete an arbitrary
user-provided path.

The supported harness adapters may update only the server entry named
`harpia`. They must preserve all other MCP servers and unrelated settings.
The adapters may remove an existing `harpia` entry during uninstall even when
that entry was modified, because the operator explicitly reserved that name
for Harpia's integration.

The exact external launcher paths remain:

```text
$HOME/.local/bin/harpia
$HOME/.local/bin/harpia-mcp
```

An occupied or unrelated external path must not be silently overwritten.

## Permitted files

- `install.sh`, only if required to invoke the two-stage Python flow
- `uninstall.sh`, only if required by the disposable lifecycle
- `src/harpia/install/**`
- `src/harpia/adapters/harness/**`
- `src/harpia/config/global_config.py`, only if required by the managed-phase
  boundary
- `pyproject.toml`, only for required entrypoint or package-data changes
- `tests/test_install_real.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_flow.py`
- `tests/test_install_script.py`
- `tests/test_uninstaller.py`
- `tests/test_uninstall_script.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`
- new focused installer lifecycle tests
- `.harpia/tasks/backlog/mcp-uninstall-preserved-runtime-P1.md`, only to record
  its operator-authorized cancellation

Do not modify planner, stack, catalog, project-init, or unrelated MCP
application code.

## Acceptance criteria

### Stage 1 — Managed-interpreter continuation

- [ ] A clean bootstrap creates the managed `.venv` and installs the package
      before dependency-dependent configuration validation.
- [ ] The continuation executes with the managed interpreter, not merely the
      host interpreter plus `PYTHONPATH`.
- [ ] A host Python without `platformdirs` and `pydantic` can complete the
      post-install phase when the managed environment contains the declared
      dependencies.
- [ ] Existing `config.yml` validation runs through the managed dependency
      environment.
- [ ] Continuation state contains no credentials, tokens, or secrets.
- [ ] Continuation failure returns non-success and does not claim complete
      installation.
- [ ] The preference prompts use the clarified optional/Enter wording.
- [ ] Blank preference input proceeds without an additional unexplained
      validation error.

### Stage 2 — Disposable managed lifecycle

- [ ] Reinstallation resets only the canonical managed root and rebuilds it
      from the repository source.
- [ ] Reinstallation may replace the existing managed `config.yml` and does
      not require the previous manifest or ownership proof.
- [ ] Uninstall removes the canonical managed root after explicit confirmation.
- [ ] Uninstall does not delete unrelated external files.
- [ ] Harness adapters preserve all MCP entries except the reserved `harpia`
      entry.
- [ ] Uninstall removes the `harpia` entry before deleting the managed runtime.
- [ ] Other OpenCode, Codex, and Claude Code settings remain intact.
- [ ] Occupied or unrelated external launcher paths are preserved and
      reported rather than silently overwritten.
- [ ] Clean install, reinstall, uninstall, partial failure, and retry paths
      have deterministic tests.
- [ ] The superseded P1 backlog card is marked `cancelled` and records this
      task as the reason.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Tests must include an isolated host/managed-interpreter boundary fixture.
Reviewers must not be launched while any declared verification command fails.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`
- Optional gates selected by the operator:
  `security-reviewer`, `qa-engineer`, `mcp-specialist`
- Gate selections declined by the operator: none
- Context reviewer: required after implementation, tests, and review, before
  promotion.

Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
this task before acting.

## Worktree plan

Not parallelized. Stage 1 and Stage 2 share installer, uninstaller, harness
adapter, and test ownership. Stage 2 begins only after Stage 1's focused
verification passes.

## Risks and open decisions

- The continuation mechanism must not duplicate Ollaya downloads or prompts.
- The reset boundary must remain restricted to the canonical managed root.
- Removing the reserved `harpia` entry from external harness configuration is
  an explicit MVP trade-off; unrelated entries must remain untouched.
- External launcher conflict behavior must remain conservative because those
  paths are outside the disposable root.
- The implementation must not claim that real harness CLIs were tested when
  only fixtures are available.

## Completion evidence

Architect verification after the implementer stopped:

- `uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py`
  — exit code 0; 48 passed; no warnings reported.
- `uv run pytest`
  — exit code 0; 72 passed; no warnings reported.
- `uv run ruff check .`
  — exit code 0; all checks passed.
- `uv run mypy`
  — exit code 0; no issues found in 41 source files.
- `git diff --check`
  — exit code 0.

Limitations and deviations:

- Real OpenCode, Codex, and Claude Code CLIs were not invoked.
- The implementer reported that Stage 2 was implemented before running the
  Stage 1-focused tests; the final declared verification is green.
- The superseded P1 backlog card was cancelled by the architect under the
  operator-approved disposable lifecycle decision.
- No commit or push was performed.

## Deviation report and operator disposition

The architect consolidated the reports from `reviewer`, `reviewer-2`,
`security-reviewer`, `qa-engineer`, and `mcp-specialist`. Duplicate findings
were unified while retaining all sources. No Critical finding was confirmed.

Model-family limitation: reviewer-2 reports that implementer and reviewer-1
model families are unknown. No cross-family diversity claim is made.

### High

#### HARPIA-LIFECYCLE-HIGH-001 — Destructive APIs accept arbitrary managed roots

- **Source:** `reviewer` LIFECYCLE-HIGH-001; `reviewer-2` R2-DISP-001;
  `security-reviewer`
- **File and line:** `src/harpia/install/installer.py:810-811`,
  `src/harpia/install/installer.py:883-889`,
  `src/harpia/install/uninstaller.py:168-205`,
  `src/harpia/install/uninstaller.py:261-305`,
  `src/harpia/install/continuation_state.py:70-83`
- **Violated criterion:** The canonical managed root must be the only
  disposable boundary; arbitrary user-provided paths must never be recursively
  deleted or used for managed writes.
- **Evidence:** `Installer.install()` and `apply_uninstall()` accept arbitrary
  `managed_root` values and only perform lexical/symlink checks before
  `shutil.rmtree()` or continuation writes. Isolated probes confirmed deletion
  and continuation writes outside the canonical root.
- **Cause:** No identity check requires the supplied path to equal
  `managed_installation_path()`.
- **Impact:** Programmatic callers can delete or populate an arbitrary
  non-symlinked directory.
- **Potential solution:** Enforce canonical-path equality at production
  boundaries and retain testability through an explicit internal test seam
  rather than an unrestricted destructive path argument.
- **MVP assessment:** Real safety defect with direct data-loss impact.
- **Overengineering assessment:** Narrow boundary validation; not
  overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-LIFECYCLE-HIGH-002 — Unreadable harness registration is treated as absent

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/uninstaller.py:110-113`,
  `src/harpia/install/uninstaller.py:212-246`,
  `src/harpia/install/uninstaller.py:272-305`
- **Violated criterion:** Uninstall must remove the reserved `harpia`
  registration before deleting the managed runtime.
- **Evidence:** Any adapter observation other than `"present"` becomes
  `registration_missing`, including `"unreadable"` and unsafe symlinked
  configuration. A symlinked Claude configuration probe produced
  `registration_preserved=0`, `registration_missing=3`, and successful root
  deletion.
- **Cause:** The disposable uninstaller does not distinguish absent entries
  from unreadable or unsafe configuration.
- **Impact:** The managed root and launchers can be deleted while an existing
  `harpia` registration remains.
- **Potential solution:** Treat unreadable, unsafe, and ambiguous observations
  as preserved and block runtime deletion until the registration state is
  safely determined.
- **MVP assessment:** Real lifecycle integrity defect.
- **Overengineering assessment:** Narrow state classification; not
  overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-LIFECYCLE-HIGH-003 — Failed reinstall/continuation leaves stale MCP references

- **Source:** `security-reviewer`, `mcp-specialist`, `qa-engineer`
- **File and line:** `src/harpia/install/installer.py:883-907`,
  `src/harpia/install/installer.py:918-956`,
  `src/harpia/install/continuation.py:86-102`
- **Violated criterion:** Partial failure and retry paths must not leave
  external launchers or harness registrations pointing to a deleted runtime.
- **Evidence:** Reinstall deletes the existing managed root before the new
  virtual environment, package, continuation, and registrations complete.
  Injected continuation failures left external launchers and OpenCode, Codex,
  and Claude Code `harpia` entries referencing a deleted
  `managed/bin/harpia-mcp`.
- **Cause:** There is no staging/swap or rollback of prior external launchers
  and reserved registrations after reset or continuation failure.
- **Impact:** A previously working installation can be destroyed by a failed
  reinstall, leaving broken harness integrations and no usable runtime.
- **Potential solution:** Build in a staging root and swap only after complete
  finalization, or preserve and restore the previous root, external launchers,
  and reserved registrations on failure.
- **MVP assessment:** Real current lifecycle defect.
- **Overengineering assessment:** A narrow rollback or staging solution is
  sufficient; a general transaction framework is unnecessary.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-LIFECYCLE-HIGH-004 — Uninstall skips external cleanup when root is absent

- **Source:** `qa-engineer`
- **File and line:** `src/harpia/install/uninstaller.py:385-398`
- **Violated criterion:** Uninstall must be idempotent and clean remaining
  reserved registrations and exact external launchers after partial failure.
- **Evidence:** With the canonical root absent but an existing `harpia`
  OpenCode entry, `uninstall.sh --apply` returned success and left the entry
  unchanged. Direct `apply_uninstall()` removes it, so the defect is in the
  shell/CLI path.
- **Cause:** `main()` returns immediately when `not plan.root_present`.
- **Impact:** A stale registration or launcher can remain after partial
  runtime deletion.
- **Potential solution:** Continue to apply cleanup when registrations or exact
  external launchers remain, even if the managed root is absent.
- **MVP assessment:** Real retry/uninstall defect.
- **Overengineering assessment:** Narrow control-flow fix; not
  overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-LIFECYCLE-HIGH-005 — Continuation failure can leave registrations before root cleanup

- **Source:** `qa-engineer`, `mcp-specialist`
- **File and line:** `src/harpia/install/continuation.py:86-102`,
  `src/harpia/install/installer.py:918-956`
- **Violated criterion:** Continuation failure must return non-success without
  leaving a harness registration pointing to a deleted runtime.
- **Evidence:** A failure during external launcher creation occurred after
  adapter registrations succeeded. Installer cleanup removed the managed root
  but did not roll back the registrations.
- **Cause:** Registration occurs before all continuation filesystem work has
  completed, and the host cleanup path removes the runtime without registration
  rollback.
- **Impact:** Harnesses retain broken MCP registrations after failed
  installation.
- **Potential solution:** Complete all fallible local work before registration,
  or rollback every completed registration before deleting the managed root and
  verify rollback outcomes.
- **MVP assessment:** Real integrity defect in partial failure.
- **Overengineering assessment:** A narrow ordering/rollback correction is
  sufficient.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Medium

#### HARPIA-LIFECYCLE-MEDIUM-001 — Continuation completion protocol is not validated

- **Source:** `reviewer-2` R2-CONT-001; `mcp-specialist`
- **File and line:** `src/harpia/install/continuation.py:105-116`,
  `src/harpia/install/installer.py:929-963`
- **Violated criterion:** Continuation failure must not claim a complete
  installation.
- **Evidence:** The installer checks only the subprocess exit code. Empty or
  malformed output, and `{"status":"failed"}` with exit code 0, can be accepted
  as successful completion. Continuation diagnostics are printed to stdout.
- **Cause:** Completion JSON is parsed only as optional warnings.
- **Impact:** A no-op or incompatible managed continuation can produce a
  successful `InstallResult` without required artifacts.
- **Potential solution:** Require a JSON object with `status == "completed"`,
  reject missing/malformed/non-completed responses, verify required artifacts,
  and send diagnostics to stderr.
- **MVP assessment:** Real protocol correctness risk.
- **Overengineering assessment:** Small validation change; not
  overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

#### HARPIA-LIFECYCLE-MEDIUM-002 — Root removal precedes external launcher removal

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/uninstaller.py:298-334`
- **Violated criterion:** Partial uninstall must not leave an exact external
  launcher pointing to a deleted interpreter.
- **Evidence:** `shutil.rmtree()` removes the managed root before exact external
  launchers are unlinked. Fault injection confirmed root removal followed by
  launcher unlink failure.
- **Cause:** External launcher cleanup is ordered after root deletion.
- **Impact:** Uninstall can return failure while leaving a launcher that points
  to a deleted runtime.
- **Potential solution:** Preflight/remove bounded external launchers before
  root deletion, or refuse root deletion when external cleanup cannot complete.
- **MVP assessment:** Real but narrow lifecycle defect.
- **Overengineering assessment:** Simple ordering/precondition fix; not
  overengineering.
- **Disposition:** Confirmed unresolved deviation; promotion blocked.

### Low

#### HARPIA-LIFECYCLE-LOW-001 — Host/managed dependency test is incomplete

- **Source:** `reviewer` STAGE1-LOW-001
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:77-94`,
  `tests/test_install_real.py:259-283`
- **Violated criterion:** A host Python lacking `platformdirs` and `pydantic`
  must still complete post-install work through managed dependencies.
- **Evidence:** The host test blocks imports only; the real continuation fixture
  uses a synthetic package that does not import production dependency-heavy
  modules.
- **Cause:** The test proves interpreter selection but not the production
  continuation under missing host dependencies.
- **Impact:** The original environment failure is not fully regression-tested.
- **Potential solution:** Execute the production continuation from an isolated
  managed environment while blocking those dependencies in the host process.
- **MVP assessment:** Relevant coverage gap, not a demonstrated runtime defect.
- **Overengineering assessment:** Proportionate if the host-dependency bug
  remains a supported boundary.
- **Disposition:** Confirmed Low gap; non-blocking but should be fixed.

#### HARPIA-LIFECYCLE-LOW-002 — Retry-path coverage is incomplete

- **Source:** `reviewer` LIFECYCLE-LOW-002; `reviewer-2` R2-TEST-001;
  `qa-engineer`
- **File and line:** `tests/test_install_real.py:154-180`,
  `tests/test_install_lifecycle_stage1_stage2.py:120-185`
- **Violated criterion:** Clean install, reinstall, partial failure, and retry
  paths must have deterministic tests.
- **Evidence:** Failure and reinstall are tested separately, but no test
  performs a failed install followed by a successful retry on the same root.
- **Cause:** Retry behavior is inferred from reset behavior.
- **Impact:** Reinstall recovery can regress without detection.
- **Potential solution:** Add a failure-then-success retry fixture covering root,
  launchers, configuration, external conflicts, and MCP entries.
- **MVP assessment:** Proportionate coverage gap.
- **Overengineering assessment:** Small fake-based test; real harness execution
  is not required.
- **Disposition:** Confirmed Low gap; non-blocking but recommended.

#### HARPIA-LIFECYCLE-LOW-003 — Prompt and retry cleanup coverage is incomplete

- **Source:** `qa-engineer`
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:41-53`,
  task acceptance criteria 226-228
- **Violated criterion:** Prompt wording and blank-input continuation must be
  deterministically covered.
- **Evidence:** Prompt fakes discard messages and always return blank text; no
  test asserts the exact wording or blank termination. No focused test covers
  shell uninstall retry with an absent root.
- **Cause:** Tests validate control flow but not the user-facing contract or
  retry cleanup path.
- **Impact:** Prompt and retry behavior can regress without detection.
- **Potential solution:** Add exact prompt-text, blank-input, absent-root
  uninstall, and partial-registration cleanup tests.
- **MVP assessment:** Coverage gap, not a demonstrated product failure.
- **Overengineering assessment:** Small deterministic tests are proportionate.
- **Disposition:** Confirmed Low gap; non-blocking but recommended.

### Informational

#### HARPIA-LIFECYCLE-INFORMATIONAL-001 — Context requires lifecycle rewrite

- **Source:** `reviewer` DOCS-INFO-001; `qa-engineer`
- **File and line:** `.harpia/context/current_state.md:39-56`,
  `.harpia/context/architecture.md:61-67`,
  `.harpia/context/modules.md:13`
- **Violated criterion:** Maintained context must describe current behavior.
- **Evidence:** Context still describes manifest/digest ownership and
  manifest-based uninstall, while the implementation uses disposable-root
  removal.
- **Cause:** Context handoff has not yet occurred for this task.
- **Impact:** Future contributors can rely on obsolete lifecycle guarantees.
- **Potential solution:** Update only affected context during the required
  context-reviewer handoff.
- **Disposition:** Pending context maintenance; not a code promotion decision.

#### HARPIA-LIFECYCLE-INFORMATIONAL-002 — Real harness CLIs were not invoked

- **Source:** All reviewers and gates
- **File and line:** harness fixtures and task evidence
- **Violated criterion:** None; explicit environment limitation.
- **Evidence:** OpenCode, Codex, and Claude Code real CLIs were not invoked.
- **Cause:** Codex and Claude are unavailable; fixture evidence was used.
- **Impact:** Installed-version interoperability remains unverified.
- **Potential solution:** Run isolated real-CLI checks when available.
- **Disposition:** Informational limitation; do not claim real CLI validation.

## Individual task disposition

- **Stage 1:** Managed continuation exists and tests pass, but completion
  protocol validation and production dependency-boundary coverage remain
  unresolved.
- **Stage 2:** Disposable reset exists and preserves unrelated settings in
  fixtures, but canonical path enforcement, unreadable registration handling,
  rollback ordering, and absent-root cleanup remain unresolved.
- No Critical finding was confirmed.
- Promotion is blocked by High and Medium findings.

## Operator disposition

Pending. No correction was applied automatically. The architect must wait for
operator approval with accepted residual findings or a new corrective decision.

## Corrective-cycle disposition

On 2026-11-28, the operator requested a new correction-only cycle focused on
the failed reinstall/continuation lifecycle, the two Medium findings, and the
Low coverage findings judged worthwhile for the MVP.

The replacement task does not reopen the following findings:

- arbitrary programmatic `managed_root` deletion;
- unreadable harness registration classification;
- uninstall cleanup when the managed root is already absent;
- real harness CLI interoperability;
- general path-based TOCTOU hardening.

Those observations remain recorded as accepted or deferred residual risks for
the current MVP scope. This task is deprecated without rewriting its
implementation or review history.
