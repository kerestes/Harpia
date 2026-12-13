---
signature_version: 2
task_id: HARPIA-INSTALL-STAGING-LIFECYCLE-001
kind: standard
status: deprecated
date: '2026-12-02'
module: install
objective: Extract the installer's staging, promotion, backup cleanup, and failure
  recovery lifecycle into a focused component without changing behavior.
scope_summary: Isolate managed venv/package staging and rollback while preserving
  Installer coordination, injected seams, and disposable-root safety.
keywords:
- continuation
- installer
- lifecycle
- rollback
- staging
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001-CORR-001.md
accepted_findings:
- harpia-staging-low-001
- harpia-staging-low-002
- harpia-staging-low-003
result_summary: null
verification_summary: null
source_path: .harpia/tasks/future/014-installer-staging-lifecycle.md
---

# Task: Isolate installer staging and rollback

## Lifecycle events

```yaml
events:
  - type: corrective-cycle-opened
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Correct the three Low review findings HARPIA-STAGING-LOW-001, HARPIA-STAGING-LOW-002, and HARPIA-STAGING-LOW-003; exclude informational observations."
    replacement_task: ".harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001-CORR-001.md"
    skipped_stages: []
    reason: "The operator explicitly requested a focused corrective cycle for the three Low findings."
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator explicitly authorized launching the canonical development cycle on 2026-12-02.
- Origin task: none
- Replacement task:
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-STAGING-LIFECYCLE-001-CORR-001.md`

## Objective

Move staging-root creation, managed virtual-environment/package setup,
promotion, backup cleanup, and failure recovery out of the main installer
orchestrator into `src/harpia/install/staging.py` or an equivalently focused
module. Keep `Installer` as the public entrypoint and coordinator, with no
observable lifecycle behavior change.

## Context and approved decisions

- Future task: `.harpia/tasks/future/014-installer-staging-lifecycle.md`.
- Project context: `.harpia/context/index.md`, `current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`.
- The dependency task 013 is promoted and committed; the worktree was clean
  before this cycle.
- The canonical managed root is disposable and rebuildable. Installation
  creates and finalizes a staging root before promotion, then performs
  canonical finalization/registration through the existing managed
  continuation.
- Preserve the invariant: do not remove a runtime while a supported
  registration may still point to it.
- Keep the continuation protocol and typed, non-secret state unchanged.
- Preserve the injected command-runner and virtual-environment-builder seams.
- This is a focused extraction, not a generic transaction framework and not a
  broadening of the path-safety contract.
- Existing accepted OpenCode multi-layer rollback limitations remain unresolved
  unless strictly necessary to preserve behavior; do not claim them fixed.

## Scope and non-goals

### Included

- Extract staging-root creation, virtual-environment/package setup, staging
  continuation, promotion, backup cleanup, and rollback coordination into one
  focused lifecycle component.
- Keep `Installer` as public entrypoint and coordinator.
- Preserve current success, reinstall, failure, cleanup-warning, and retry
  behavior.
- Add or update deterministic success, pre-promotion failure,
  post-promotion failure, reinstall, and failure-then-success retry coverage.
- Use `tests/test_mcp_runtime_corrections.py` only if the extracted boundary is
  covered there.

### Excluded

- Changing Ollaya onboarding, endpoint selection, or authorization behavior.
- Changing canonical path authorization, symlink policy, or disposable-root
  semantics.
- Replacing or broadening the continuation protocol.
- Fixing accepted OpenCode multi-layer rollback residuals except as required to
  preserve current behavior.
- Introducing generic transaction abstractions.
- Modifying context files during implementation; context changes are reserved
  for the final `context-reviewer` handoff.

## Permitted files

- `src/harpia/install/installer.py`
- New `src/harpia/install/staging.py` or equivalently named focused module
- `src/harpia/install/continuation_state.py`
- `src/harpia/install/paths.py`
- `tests/test_install_real.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`, only if the extracted boundary is
  covered there
- `.harpia/tasks/current.md` for evidence and disposition only

Do not modify other application files, tests, context, catalogs, configuration
schemas, or task history.

## Acceptance criteria

- [ ] `Installer` delegates the staging/promotion/rollback procedure to the
      focused lifecycle component.
- [ ] Clean install and reinstall preserve existing observable behavior.
- [ ] A failed pre-promotion install leaves the prior managed root intact.
- [ ] A failed post-promotion install follows the existing safe reference
      restoration and root recovery order.
- [ ] Cleanup failure retains and reports the previous backup without
      misreporting installation failure after a usable replacement is committed.
- [ ] Failure-then-success retry is covered deterministically.
- [ ] Injected runner and venv-builder seams remain usable.
- [ ] No changes broaden destructive operations beyond the existing canonical
      managed-root boundary.
- [ ] Known OpenCode rollback residuals remain explicitly unresolved.
- [ ] Changes remain within the task whitelist.

## Verification

```bash
uv run pytest tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Record exact commands, exit codes, warnings, and limitations; do not claim
unrun checks passed.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `qa-engineer` and
  `security-reviewer`.
- Optional gates declined: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and review, before
  promotion.

## Worktree plan

Serial task 3 of 5; not parallelized. Depends on completed task 013 and
precedes task 015.

## Risks and open decisions

- Rollback ordering is correctness- and data-integrity-sensitive.
- An extraction does not itself fix accepted registration rollback limitations.
- Do not convert an accepted residual into a claim of verification or repair.
- No unresolved implementation-design decision is recorded.

## Completion evidence

The Harpia MCP `sign_task` tool was not available in the exposed tool catalog;
the task header was authored using the repository's existing version-2 format.
No signing tool result is claimed.

- `uv run pytest tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py`
  — exit 0; 27 passed.
- `uv run pytest` — exit 0; 285 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 74 source files.
- `git diff --check` — exit 0; clean.
- The implementer independently reported the focused 27-test suite, Ruff,
  mypy, and diff checks passing; full-suite pytest was not run by the
  implementer. No review or implementation agent performed Git write
  operations.
- `reviewer-2` independently reran all five verification commands with matching
  results. `qa-engineer` independently reran all five with matching results.
  `security-reviewer` independently ran the focused suite (27 passed) and
  `git diff --check`. `reviewer` inspected task evidence but did not rerun
  tests. No review agent modified files.
- Review-family limitation: `reviewer-2` reported MiMo
  (`mimo-v2.6-pro`); the implementer and `reviewer` model families are
  unknown. Cross-family diversity for the whole review set is not claimed.

## Deviation report and operator disposition

### Confirmed acceptance deviations

None. `reviewer`, `reviewer-2`, `qa-engineer`, and `security-reviewer` found
the acceptance criteria met. No Critical, High, or Medium deviations were
reported. The accepted OpenCode multi-layer rollback residual remains
unresolved and was not claimed as fixed.

### Low observations

#### HARPIA-STAGING-LOW-001 — Continuation artifact path duplicates the config filename literal

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/staging.py:37`; existing
  `CONFIG_FILENAME` remains in `src/harpia/install/installer.py:53`.
- **Violated criterion:** None directly; behavior-preservation and extraction
  quality observation.
- **Evidence:** `_continuation_artifacts` uses `"config.yml"` directly rather
  than the existing constant.
- **Cause:** Importing the installer constant would create a dependency cycle;
  `contracts.py` was outside this task's whitelist.
- **Impact:** No current behavior difference; the values match. A future
  filename change could cause drift.
- **Potential solution:** In a separately authorized task, establish a shared
  constant owner or pass the expected artifact path into staging.
- **Disposition:** Non-blocking observation; pending operator disposition.

#### HARPIA-STAGING-LOW-002 — Runner protocols are duplicated and staging return type uses `Any`

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/staging.py:16-33` and
  `src/harpia/install/installer.py:56-79`.
- **Violated criterion:** None directly; the injected seams remain usable as
  required, but the extraction-quality contract is less precise.
- **Evidence:** Staging defines its own runner/result/venv protocols and
  declares `CommandRunner.run` as returning `Any`, while installer has typed
  equivalents.
- **Cause:** Avoiding an import cycle while keeping the change within the
  approved whitelist.
- **Impact:** No runtime issue was found; the two interfaces can drift, and
  static checking at the staging runner boundary is weaker.
- **Potential solution:** Type the result as `CommandResultLike`; consolidate
  shared runner/result contracts in a separately authorized scope.
- **Disposition:** Non-blocking maintainability observation; pending operator
  disposition.

#### HARPIA-STAGING-LOW-003 — Continuation state is reconstructed field-by-field

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/install/staging.py:113-121`.
- **Violated criterion:** None directly; the typed state protocol is unchanged
  today.
- **Evidence:** All current fields are copied and existing tests pin the JSON
  field set, but the copy is manual.
- **Cause:** The extraction retained the original inline state construction.
- **Impact:** If a future defaulted field is added, the reconstruction may
  silently take its default instead of preserving a supplied value.
- **Potential solution:** Consider `dataclasses.replace(continuation,
  managed_root=continuation_root)` in a separately scoped refinement.
- **Disposition:** Non-blocking future-hardening observation; pending operator
  disposition.

### Informational observations

- **HARPIA-STAGING-INFO-001 — Snapshot timing:** `old_present` is now
  determined after reference snapshotting. `reviewer-2` found no intervening
  operation that touches the managed root; no behavior impact or action is
  identified.
- **HARPIA-STAGING-INFO-002 — Private test seams:** Tests call private
  continuation/reference-restoration helpers. This is consistent with existing
  test practice and creates only minor rename coupling.
- **Review diversity:** `reviewer-2` reported MiMo; implementer and `reviewer`
  model families are unknown. No cross-family diversity claim is made.

**Operator disposition:** The operator authorized a focused corrective cycle
on 2026-12-02 for the three Low findings listed in `accepted_findings`.
Informational observations were excluded. The original task and its reports
remain preserved as the correction origin.
