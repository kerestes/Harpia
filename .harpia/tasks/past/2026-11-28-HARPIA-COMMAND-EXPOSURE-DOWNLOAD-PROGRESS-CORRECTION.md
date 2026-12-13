---
signature_version: 2
task_id: HARPIA-COMMAND-EXPOSURE-DOWNLOAD-PROGRESS-CORRECTION
kind: corrective
status: promoted
date: '2026-11-28'
module: legacy-archive
objective: Make the installed `harpia` command available through the user's existing
  user-local command path and make Ollaya model downloads visibly progressive, while
  preserving safe ownership, conflict handling, uninstall behavior, and a clear final
  shell-refresh message.
scope_summary: Correct command exposure and model-download progress
keywords:
- a
- and
- available
- behavior
- clear
- command
- conflict
- correct
- download
- downloads
- existing
- exposure
- final
- handling
- harpia
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-OLLAYA-FIRST-ONBOARDING.md
replacement_task: null
accepted_findings:
- onboard-path-001
- onboard-progress-001
result_summary: null
verification_summary: null
source_path: null
---
# Task: Correct command exposure and model-download progress

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: `Proceed with the canonical cycle` (2026-11-28)
- Origin task: `.harpia/tasks/past/2026-11-28-ollaya-first-onboarding.md`
- Replacement task: none

## Objective

Make the installed `harpia` command available through the user's existing
user-local command path and make Ollaya model downloads visibly progressive,
while preserving safe ownership, conflict handling, uninstall behavior, and a
clear final shell-refresh message.

## Context and accepted findings

- The repository and all maintained content must remain in English.
- The operator communicates with the architect in Portuguese; delegated agent
  instructions and repository changes must be in English.
- The promoted Ollaya-first onboarding flow is functionally working.
- The managed wrapper currently works at
  `~/.config/harpia/bin/harpia`, but that directory is not in the user's PATH.
  The user selected `~/.local/bin/harpia` as the exposure mechanism.
- The current machine already has `~/.local/bin` in PATH. Other machines may
  not, so the installer must report that condition without modifying shell
  startup files.
- `ollaya pull MODEL` currently runs through a captured subprocess. A large
  download shows only the initial status message until the process exits.
- Accepted finding: **Medium — ONBOARD-PATH-001**, the installed command is not
  available as `harpia` through the existing user command path.
- Accepted finding: **Medium — ONBOARD-PROGRESS-001**, model download progress is
  hidden by subprocess output capture.
- The operator requested this corrective cycle to proceed through implementation,
  verification, and independent review without another manual-validation pause.

## Scope and non-goals

### Included

- Create a user-facing launcher at the exact path `$HOME/.local/bin/harpia`.
- Make the launcher invoke the managed `.venv` interpreter directly, without
  relying on the current working directory.
- Create the user-local bin directory only through validated, non-symlinked
  components; never overwrite an existing conflicting file or symlink.
- Extend the canonical ownership representation with a bounded external-launcher
  entry for exactly `$HOME/.local/bin/harpia`, including a SHA-256 digest, so
  uninstall can remove only an unchanged Harpia-created launcher.
- Preserve compatibility with existing manifests that do not contain the new
  launcher entry.
- Update uninstall planning/application and tests for the external launcher
  ownership and conflict behavior.
- Stream or otherwise render live `ollaya pull` progress while retaining the
  exit code and actionable failure output; do not leave the terminal silent
  during a long download.
- Keep the pull implementation deterministic and testable through injected
  subprocess boundaries; tests must not download a live model.
- Print a final English message explaining that a new terminal or shell command
  refresh may be needed if `harpia` is not immediately found.
- Preserve the existing Ollaya-only onboarding, explicit confirmations, model
  selection, typed readiness verification, configuration schema, and manifest
  safety rules outside this correction scope.

### Excluded

- Editing `.bashrc`, `.zshrc`, `.profile`, or any other shell startup file.
- Installing system packages, changing distro configuration, using `sudo`, or
  modifying systemd services.
- Adding providers, API-key support, model catalogs, or new onboarding branches.
- Changing model recommendations, endpoint selection, CPU/GPU policy, or typed
  readiness semantics except where required to display download progress.
- Automatic removal of a pre-existing or modified `$HOME/.local/bin/harpia`.
- Agent generation, harness file writes, database changes, or unrelated CLI/MCP
  behavior.

## Acceptance criteria

- [x] A successful installation creates `$HOME/.local/bin/harpia` when that
      path is safe and unoccupied, and `harpia --version` works from a shell
      whose PATH already contains `$HOME/.local/bin`.
- [x] An existing launcher, symlink, or unsafe path component is preserved and
      reported as a conflict; it is never overwritten.
- [x] The canonical manifest records the exact external launcher only when
      Harpia created it, with a valid SHA-256 digest and bounded path validation.
- [x] Uninstall removes an unchanged Harpia-created external launcher and
      preserves modified, conflicting, or unverifiable launchers.
- [x] Existing manifests without an external launcher remain valid and safe.
- [x] `ollaya pull MODEL` produces visible progress while it runs, and failures
      still report the exit code and captured diagnostics.
- [x] Tests cover streaming progress, successful pull, failed pull, launcher
      creation, idempotency, conflicts, manifest validation, and uninstall
      preservation/removal.
- [x] Installation ends with an English message explaining that opening a new
      terminal or refreshing shell command lookup may be necessary.
- [x] No shell startup file, system package, systemd service, live Ollaya
      endpoint, or live model download is touched by tests.
- [x] Existing installer, onboarding, configuration, manifest, and uninstaller
      tests remain green.

## Permitted files

- `src/harpia/install/**`
- `tests/test_install_*.py`
- `tests/test_uninstall_*.py`
- `tests/test_project_config.py` only if required by the manifest/configuration
  compatibility change
- `.harpia/tasks/current.md`

Do not modify archived task history, context documents, catalogs, templates,
libraries, agents, skills, `.opencode/**`, shell startup files, or user/system
files.

## Verification

- `bash -n install.sh`
- `uv run pytest tests/test_install_real.py tests/test_install_flow.py tests/test_install_script.py tests/test_install_onboarding.py tests/test_uninstaller.py tests/test_uninstall_script.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect will run the declared verification before launching independent
reviewers. No live Ollaya command or model download is permitted.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; they must receive isolated
  initial prompts and inspect the current repository, task, diff, acceptance
  criteria, and fresh verification evidence.
- Optional gates selected by the operator: none.
- Gate selections declined by the operator: `qa-engineer`, `security-reviewer`,
  `mcp-specialist`, and `catalog-curator` are not selected for this cycle.
- Review context to include in each reviewer prompt: the origin task and its
  predecessor archives, especially the accepted onboarding and diagnostic
  findings in:
  - `.harpia/tasks/past/2026-11-28-interactive-installer-observability.md`
  - `.harpia/tasks/past/2026-11-28-ollaya-prerequisite-diagnostics-correction.md`
  - `.harpia/tasks/past/2026-11-28-ollaya-first-onboarding.md`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after review disposition and before promotion.
- Model-family diversity: disclose any limitation; do not claim diversity when
  model-family identities are unknown.
- Operator override: proceed directly through implementation, verification, and
  independent review without a manual-validation pause. This does not bypass
  the required ordered deviation report or operator disposition after review.

## Worktree plan

Not parallelized. Implementation takes place in the current worktree with
exclusive ownership of the permitted files.

## Risks and open decisions

- External ownership expands the manifest boundary beyond the managed root and
  must remain limited to the exact user-local launcher path.
- A shell already running cannot receive a PATH change from a child installer;
  the final message must describe the required refresh without claiming it was
  performed.
- Subprocess streaming must avoid deadlocks while preserving useful failure
  diagnostics and test seams.
- The prior failed attempt left an unowned managed wrapper; the correction must
  not silently claim or delete it.
- No automatic package installation or shell startup mutation is authorized.

## Completion evidence

Corrective implementation completed by `python-implementer`. The architect ran
the declared verification suite:

- `bash -n install.sh` — exit 0.
- `uv run pytest tests/test_install_real.py tests/test_install_flow.py tests/test_install_script.py tests/test_install_onboarding.py tests/test_uninstaller.py tests/test_uninstall_script.py` — exit 0; 105 passed.
- `uv run pytest` — exit 0; 125 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 32 source files.
- `git diff --check` — exit 0.

`reviewer` and `reviewer-2` completed isolated read-only reviews. Their
findings are recorded above. Model-family identities were unknown, so no
cross-family diversity claim is made. No optional gates were selected.

The `context-reviewer` completed the final handoff and updated only
`.harpia/context/**`; the architect inspected the context diff and
`git diff --check -- .harpia/context` passed. The context handoff reported no
additional blocker and recorded the operator-accepted residual findings.

No live Ollaya commands, model downloads, official installer execution, host
package installation, service start, or user/system configuration changes were
performed by verification or review.

## Deviation report and operator disposition

### Medium — ONBOARD-PATH-001: User command is not on PATH

- **Source:** Operator manual test after the promoted onboarding task.
- **File/line:** Managed wrapper behavior in `src/harpia/install/installer.py`
  and ownership behavior in `src/harpia/install/manifest.py` and
  `src/harpia/install/uninstaller.py`.
- **Violated criterion:** A successful installation must expose `harpia` as a
  normal user command without requiring the managed absolute path.
- **Evidence:** `harpia --version` returned `command not found`, while
  `~/.config/harpia/bin/harpia --version` returned `0.1.0`.
- **Cause:** The managed bin directory is not in PATH and no user-local
  launcher is created.
- **Impact:** Users cannot use the installed command normally.
- **Potential solution:** Create and safely own `$HOME/.local/bin/harpia`.
- **Disposition:** Accepted for this corrective-only cycle.

## Independent review findings

### Medium — EXT-OWN-001: Valid legacy manifest can leave the new launcher unowned

- **Source:** `reviewer-2` independent review.
- **File/line:** `src/harpia/install/installer.py:1213-1223, 1264-1279`.
- **Violated criterion:** A Harpia-created `$HOME/.local/bin/harpia` must be
  recorded in the canonical manifest so uninstall can remove it when unchanged;
  existing manifests without the launcher entry must remain compatible.
- **Evidence:** On reinstall with a valid older manifest lacking `external_paths`,
  the new launcher can be created while the changed manifest is preserved as a
  conflict. Uninstall then removes managed files but has no external entry and
  leaves the launcher behind.
- **Cause:** `_write_owned()` preserves any differing existing manifest even when
  it was successfully validated and `manifest_owned=True`.
- **Impact:** A newly created launcher becomes unowned and remains as a stale
  executable after uninstall.
- **Potential solution:** Safely update a validated Harpia-owned manifest when
  adding the bounded external entry, while preserving invalid or unverifiable
  manifests; add an old-manifest reinstall/uninstall regression test.
- **Disposition:** Confirmed blocking deviation; promotion pending operator
  decision.

### Medium — EXT-LAUNCHER-001: Special launcher conflict can block installation

- **Source:** `reviewer` independent review.
- **File/line:** `src/harpia/install/installer.py:1264-1277`.
- **Violated criterion:** An existing launcher, symlink, or unsafe path must be
  preserved and reported as a conflict rather than blocking indefinitely.
- **Evidence:** `_write_owned()` reads any existing non-symlink path before
  classifying it. A FIFO at `$HOME/.local/bin/harpia` can block indefinitely.
- **Cause:** No regular-file/type check occurs before reading an existing path.
- **Impact:** Installation can hang on a conflicting special file.
- **Potential solution:** Check for a regular file before reading; classify
  non-regular entries as preserved conflicts and add an isolated special-file
  test.
- **Disposition:** Confirmed deviation; promotion pending operator decision.

### Low — EXT-OWNERSHIP-002: Launcher digest failure can be silently unowned

- **Source:** `reviewer` independent review.
- **File/line:** `src/harpia/install/installer.py:1197-1211`.
- **Violated criterion:** A Harpia-created launcher must be recorded with a
  valid SHA-256 digest.
- **Evidence:** If reading the newly created launcher raises `OSError`, the code
  omits `external_paths` and still returns successful installation.
- **Cause:** Digest-read failure is converted to `None` without failing or
  reporting ownership loss.
- **Impact:** A created launcher may remain unowned and cannot be safely removed
  by uninstall.
- **Potential solution:** Fail the installation or report the launcher as
  unverifiable; never report success without recording the created launcher.
- **Disposition:** Confirmed edge-case deviation; promotion pending operator
  decision.

### Informational — EXT-VERIFY-001: PATH invocation not executed by tests

- **Source:** `reviewer` independent review.
- **File/line:** `tests/test_install_onboarding.py` launcher coverage.
- **Violated criterion:** The launcher should work as `harpia` when the user's
  PATH contains `$HOME/.local/bin`.
- **Evidence:** Tests cover launcher creation, conflicts, digest, and uninstall,
  but do not execute the launcher through a PATH containing the user-local bin
  directory.
- **Cause:** Coverage verifies file behavior but not shell command lookup.
- **Impact:** The implementation appears correct by inspection, but this exact
  user-facing path behavior is not directly tested.
- **Potential solution:** Add an isolated subprocess test with a temporary HOME
  and PATH containing the user-local bin directory.
- **Disposition:** Confirmed verification gap; promotion pending operator
  decision.

Review limitations: the reviewers reported unknown model-family identities, so
no cross-family diversity claim is made. No optional gates were selected or
launched. The task remains under review until the operator approves a
disposition or authorizes a corrective cycle.

### Medium — ONBOARD-PROGRESS-001: Model download progress is hidden

- **Source:** Operator manual test and current subprocess implementation.
- **File/line:** `src/harpia/install/installer.py:244-267, 637-642`.
- **Violated criterion:** A long model download must provide visible progress.
- **Evidence:** `ollaya pull pplx-decider:flash` remained active for a long
  period while Harpia displayed only the initial download message because
  subprocess output was captured.
- **Cause:** The generic subprocess runner uses `capture_output=True` for the
  model pull path.
- **Impact:** The user cannot distinguish an active download from a stalled
  installer.
- **Potential solution:** Add a testable streaming/progress subprocess seam and
  render pull progress while retaining failure diagnostics.
- **Disposition:** Accepted for this corrective-only cycle.

## Operator-directed model recommendation amendment (append-only)

- The model recommendation menu must present exactly three cross-hardware
  recommendations, with an alias, the real Ollaya model identifier, parameter
  scale, approximate weight size, and a concise CPU/GPU compatibility note.
- Current Ollaya documentation does not provide an exact 0.6B general decider;
  the approved small-tier substitute is `decima:small` (122M parameters,
  approximately 510 MB, ONNX CPU/GPU support).
- The approved three-tier mapping is:
  - `small` -> `decima:small` — 122M parameters, approximately 510 MB,
    CPU-friendly and GPU-compatible.
  - `recommended` -> `winnow:e4b` — approximately 4.6B parameters,
    approximately 8.0 GB, CPU-compatible but much slower, and GPU-compatible
    when memory permits.
  - `large` -> `winnow:12b` — 12B parameters, approximately 12.7 GB,
    CPU-compatible but much slower, and intended for GPUs with sufficient
    memory.
- The alias is an installer/menu label only. The persisted configuration and
  Ollaya commands must use the real model identifier, never the alias.
- `pplx-decider:flash` is not part of this three-item default recommendation
  menu because the operator reported GPU compatibility concerns; manual model
  entry remains available under the existing flow.
- The implementer must add deterministic tests for the exact mapping, displayed
  metadata, real identifier routing, and persistence of the real model name.

## Operator disposition

- The operator approved promotion with accepted residual findings.
- Operator severity override: the operator considers the reported Medium and
  Low findings non-blocking Low residual risks for this MVP. The original
  reviewer severities remain unchanged above; this override is recorded as
  disposition, not as new review evidence.
- EXT-OWN-001, EXT-LAUNCHER-001, EXT-OWNERSHIP-002, and EXT-VERIFY-001 are
  accepted as unresolved residual findings.
- No corrective cycle is authorized for these findings at this time.
- Promotion remains pending the required context-reviewer handoff and architect
  inspection of any context diff.
