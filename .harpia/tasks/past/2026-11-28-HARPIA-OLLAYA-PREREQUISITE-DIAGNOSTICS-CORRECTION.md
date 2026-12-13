---
signature_version: 2
task_id: HARPIA-OLLAYA-PREREQUISITE-DIAGNOSTICS-CORRECTION
kind: corrective
status: promoted
date: '2026-11-28'
module: legacy-archive
objective: Make an authorized Ollaya installation failure actionable by preserving
  and presenting the external command's exit status and diagnostics, identifying missing
  prerequisites such as `zstd`, and distinguishing command failure from post-install
  executable detection failure.
scope_summary: Correct Ollaya prerequisite diagnostics
keywords:
- actionable
- an
- and
- as
- authorized
- by
- command
- correct
- detection
- diagnostics
- distinguishing
- executable
- exit
- external
- failure
origin_task: .harpia/tasks/past/2026-11-28-HARPIA-INTERACTIVE-INSTALLER-OBSERVABILITY.md
replacement_task: .harpia/tasks/current.md
accepted_findings:
- ollaya-diag-001
result_summary: null
verification_summary: null
source_path: null
---
# Task: Correct Ollaya prerequisite diagnostics

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: Operator-requested append-only corrective cycle (2026-11-28)
- Origin task: `.harpia/tasks/past/2026-11-28-interactive-installer-observability.md`
- Replacement task: `.harpia/tasks/current.md` (new Ollaya-first onboarding flow)

## Objective

Make an authorized Ollaya installation failure actionable by preserving and
presenting the external command's exit status and diagnostics, identifying
missing prerequisites such as `zstd`, and distinguishing command failure from
post-install executable detection failure.

## Context and accepted finding

- The repository and all maintained content must remain in English.
- The operator communicates with the architect in Portuguese; delegated agent
  instructions and repository changes must be in English.
- The previous task's verification suite passed, but manual testing showed:
  `Harpia installation failed: Ollaya installation or detection failed` after
  explicit authorization of the official command.
- Follow-up diagnostics showed glibc 2.39, `~/.local/bin` in `PATH`, no
  `ollaya` executable, and no `zstd` executable.
- The official Ollaya Linux installer requires `zstd` before unpacking and
  reports its own prerequisite error, but Harpia currently captures and hides
  that output.
- Accepted finding: **Medium — Ollaya installer diagnostics are lost.** The
  current boundary collapses a non-zero external command and failed
  post-install detection into one generic error.
- The correction must remain limited to this accepted finding. The previous
  task's warning removal, progress behavior, input flushing, and runtime
  cleanup are not to be redesigned in this cycle.
- Operator scope clarification: do not add distro detection, package-manager
  invocation, automatic dependency installation, or a maintained Harpia catalog
  of Ollaya dependencies. The official installer output is the dependency
  source of truth; Harpia may add a generic remediation sentence and preserve
  the named/raw diagnostic.

## Scope and non-goals

### Included

- Preserve the authorized official Ollaya command unchanged.
- Report the external command's exit code when it fails.
- Present the command's captured stdout/stderr, or stream the authorized
  command's output while retaining enough failure detail for the final error.
- Recognize and clearly label missing-prerequisite diagnostics when the output
  names them, including `zstd`, without hard-coding `zstd` as the only possible
  dependency.
- Preserve unknown external diagnostics instead of replacing them with a
  generic message.
- Report successful-command/post-install detection failure separately, including
  the executable lookup result and relevant standard install locations.
- Add deterministic tests for non-zero command results, missing-prerequisite
  output, successful command with failed detection, and preserved output.

### Excluded

- Automatic installation of `zstd`, system libraries, distribution packages, or
  any other host dependency.
- Choosing or invoking a package manager such as `apt`, `dnf`, or `pacman`.
- Changing the official Ollaya command, its authorization requirement, or its
  network/system-service behavior.
- Changing Ollaya API/model verification, Harpia manifest ownership, virtual
  environment cleanup, progress sequencing, input flushing, or uninstall logic.
- Live Ollaya installation, live Ollaya API calls, host package installation,
  service changes, or user/system configuration changes in tests.
- Reviewer, optional-gate, or context-reviewer execution at this checkpoint.

## Permitted files

- `src/harpia/install/installer.py`
- `tests/test_install_real.py`
- `tests/test_install_script.py` only if required for the diagnostic contract
- `.harpia/tasks/current.md`

Do not modify archived task history, other application modules, catalogs,
libraries, agents, skills, `.opencode/**`, or user/system files.

## Acceptance criteria

- [x] A non-zero official Ollaya installer result reports its exit code and
      available stdout/stderr instead of only a generic failure.
- [x] A missing-prerequisite message such as the official `zstd` diagnostic is
      surfaced with an actionable English instruction to install the named
      prerequisite and rerun the installer, without maintaining a dependency
      inventory in Harpia.
- [x] The implementation preserves diagnostics for future or unknown missing
      libraries/tools; it does not assume `zstd` is the only dependency.
- [x] A zero exit code followed by failed `ollaya --version` detection is
      reported as a separate post-install detection failure, including the
      checked result/locations.
- [x] The official command remains unchanged and is never executed without
      explicit authorization.
- [x] Tests do not execute the official command, contact live Ollaya, install
      host packages, start services, or modify user/system configuration.
- [x] The previous installer test suite remains green.

## Verification

- `bash -n install.sh`
- `uv run pytest tests/test_install_real.py tests/test_install_script.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect will run these commands after implementation and stop at the
implementation checkpoint under the operator's explicit review deferral.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2` — deferred by operator;
  not launched at the implementation checkpoint.
- Optional gates selected by the operator: none at the implementation
  checkpoint; QA and security review are deferred.
- Gate selections declined by the operator: none; the operator requested a
  temporary review deferral rather than a permanent gate decision.
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: deferred and required before any future promotion.
- Model-family diversity: no claim is made because reviewers are not being
  launched in this checkpoint.
- Operator override: after corrective implementation, run the declared
  verification and stop without launching reviewers or gates. This skips
  independent review and final context handoff for now; it is not evidence of
  review or promotion.

## Worktree plan

Not parallelized. The correction takes place in the current worktree with
exclusive ownership of the permitted files.

## Risks and open decisions

- External installer output may contain paths or environment-specific details;
  the implementation must not invent or transform diagnostics into unsupported
  claims.
- A missing-prerequisite classifier must remain broader than a single `zstd`
  special case while preserving unknown output.
- No host package-manager contract is approved; Harpia reports remediation but
  does not perform it.
- No decision is authorized to broaden the installer or uninstaller ownership
  contract.

## Completion evidence

Corrective implementation completed by `python-implementer`. The architect ran
the complete declared verification suite:

- `bash -n install.sh` — exit 0.
- `uv run pytest tests/test_install_real.py tests/test_install_script.py` —
  exit 0; 37 passed.
- `uv run pytest` — exit 0; 105 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 32 source files.
- `git diff --check` — exit 0.

No official Ollaya command, package manager, live Ollaya request, host package
installation, service start, or user/system configuration change was performed
by verification. No reviewers, optional gates, or context reviewer were
launched, per the operator's explicit override. The manual test confirmed the
diagnostic correction; the task is promoted with review and context handoff
explicitly skipped.

Additional manual evidence from the operator after installing `zstd`:

- The official Ollaya installation completed far enough for Harpia to create
  the managed virtual environment and install the Harpia package.
- The flow then requested `Ollaya endpoint [http://127.0.0.1:11435]` before
  discovering local server availability or models.
- This confirms the corrective diagnostic behavior and exposes a separate,
  out-of-scope onboarding-flow improvement: default local endpoint probing and
  model bootstrap should precede an arbitrary endpoint prompt.

Promotion evidence:

- The operator confirmed that the corrective task resolved the reported
  diagnostic defect and approved promotion.
- The operator explicitly bypassed `reviewer`, `reviewer-2`, optional gates,
  and the final context-reviewer handoff for this promotion.
- This bypass is recorded as skipped validation; it is not evidence that those
  reviews passed.
- The promoted changes are limited to actionable Ollaya installer diagnostics;
  the new onboarding flow is delegated to the replacement task.

## Deviation report and operator disposition

### Medium — OLLAYA-DIAG-001: Authorized installer diagnostics are hidden

- **Source:** Operator manual test and follow-up environment diagnostics.
- **File/line:** `src/harpia/install/installer.py:154-170, 486-489` in the
  origin task's changeset.
- **Violated criterion:** Installation failures must identify the failed
  external operation and preserve actionable prerequisite diagnostics.
- **Evidence:** The authorized command produced only
  `Ollaya installation or detection failed`; its exit code and output were not
  presented. The host had glibc 2.39 and `~/.local/bin` on `PATH`, but no
  `zstd` or Ollaya executable.
- **Cause:** The shell boundary captures output and the installer merges a
  non-zero command result with failed post-install detection.
- **Impact:** The operator cannot know which prerequisite or external condition
  blocked installation.
- **Potential solution:** Expose exit status and output, classify named missing
  prerequisites generically, preserve unknown diagnostics, and separate
  post-install detection reporting without automatic package installation.
- **Disposition:** Resolved by the corrective changes, verified by the
  declared suite and manual diagnostic test, and promoted with independent
  review and context handoff explicitly skipped by operator override.
