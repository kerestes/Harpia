---
signature_version: 2
task_id: HARPIA-INTERACTIVE-INSTALLER-OBSERVABILITY
kind: standard
status: deprecated
date: '2026-11-28'
module: legacy-archive
objective: Make the Linux installer communicate progress during slow virtual-environment
  and package-installation steps, prevent stale terminal input from being mistaken
  for a response to a later prompt, remove the module-execution warning, and clean
  up only runtime artifacts created by a failed installation attempt.
scope_summary: Make the interactive installer observable and recoverable
keywords:
- a
- and
- artifacts
- attempt
- being
- by
- clean
- communicate
- created
- during
- environment
- execution
- failed
- for
- from
origin_task: null
replacement_task: .harpia/tasks/past/2026-11-28-HARPIA-OLLAYA-PREREQUISITE-DIAGNOSTICS-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Make the interactive installer observable and recoverable

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-28)
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (corrective cycle)

## Objective

Make the Linux installer communicate progress during slow virtual-environment
and package-installation steps, prevent stale terminal input from being
mistaken for a response to a later prompt, remove the module-execution warning,
and clean up only runtime artifacts created by a failed installation attempt.

## Context and approved decisions

- The repository and all maintained content must remain in English.
- The operator communicates with the architect in Portuguese; delegated agent
  instructions and repository changes must be in English.
- `install.sh --apply` invokes `python -m harpia.install.installer`.
- `src/harpia/install/__init__.py` eagerly imports `installer`, which causes a
  `runpy` warning when `installer` is executed as a module.
- The installer currently creates `.venv` and runs `pip install .` before it
  asks for Ollaya authorization. Its subprocess runner captures output, so the
  terminal can appear idle during that work.
- Interactive prompts use `input()`. A pending Enter left in a TTY input queue
  can be consumed as the next prompt's empty response.
- An existing `.venv` without a valid Harpia ownership manifest must remain a
  runtime conflict and must not be deleted automatically.
- The approved Ollaya authorization remains explicit; the official command is
  never run without affirmative authorization.
- Relevant context: `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Print flushed English progress messages before virtual-environment creation,
  package installation, Ollaya detection, and interactive authorization.
- Perform Ollaya detection and authorization before creating the managed
  virtual environment where the existing flow permits.
- Flush pending interactive TTY input immediately before showing a prompt, only
  for an interactive terminal; do not apply terminal flushing to piped or test
  input.
- Preserve explicit confirmation for the official Ollaya installer command.
- Track runtime creation by the current attempt and remove only that newly
  created `.venv` after a handled installation failure.
- Preserve pre-existing or unproven runtime content on failure.
- Remove the `runpy` warning without unnecessarily removing the package's
  supported installer exports.
- Add deterministic tests for progress output, input flushing behavior,
  failure cleanup, preservation of pre-existing runtimes, and warning-free
  module execution.

### Excluded

- Automatic deletion or forced reuse of an existing unproven `.venv`.
- A new recovery or `--force` command.
- Changes to the Ollaya API contract, model verification semantics, manifest
  schema, uninstall ownership policy, or shell startup files.
- Live Ollaya calls, execution of the official Ollaya installer, system package
  installation, service changes, or host-wide cleanup.
- Reviewer or optional-gate execution at the implementation checkpoint unless
  the operator later authorizes it.
- Context updates before the final context-reviewer handoff.

## Permitted files

- `src/harpia/install/installer.py`
- `src/harpia/install/__init__.py`
- `tests/test_install_real.py`
- `tests/test_install_script.py`
- `.harpia/tasks/current.md`

Do not modify archived task history, other application modules, catalogs,
libraries, agents, skills, `.opencode/**`, or user/system files.

## Acceptance criteria

- [x] The installer prints immediate English progress messages before slow
      virtual-environment and package-installation operations.
- [x] A failed authorization does not leave a `.venv` created by that same
      attempt, unless cleanup itself fails; cleanup failure is reported without
      claiming complete cleanup.
- [x] A pre-existing or unproven `.venv` remains untouched and is still
      rejected as a runtime conflict.
- [x] Pending input in an interactive TTY is flushed before each installer
      prompt, while piped and test input remains usable.
- [x] Ollaya authorization remains explicit and the official command is not
      invoked after a negative or empty response.
- [x] `python -m harpia.install.installer` no longer emits the eager-import
      `RuntimeWarning`.
- [x] Existing installer behavior and ownership safety remain covered by the
      relevant tests.
- [x] No live Ollaya installer, live Ollaya request, host package installation,
      service start, or user/system configuration change is performed by tests.

## Verification

- `bash -n install.sh`
- `uv run pytest tests/test_install_real.py tests/test_install_script.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect will run the declared verification after implementation and stop
at that checkpoint under the operator's explicit review deferral.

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
- Operator override: after implementation, run the declared verification and
  stop without launching reviewers or gates. This override skips independent
  review and final context handoff for now; it is not evidence of review or
  promotion.

## Worktree plan

Not parallelized. The implementation takes place in the current worktree with
exclusive ownership of the permitted files.

## Risks and open decisions

- TTY input flushing can discard keystrokes entered before a prompt is shown;
  it must be limited to the pending input immediately before an interactive
  prompt and must not affect non-interactive input.
- Cleanup after a failure can still leave artifacts if the process is forcibly
  terminated or filesystem deletion fails; the implementation must report that
  limitation accurately.
- Lazy installer exports must preserve the package-level API currently exposed
  by `harpia.install`.
- No decision is authorized to broaden the installer or uninstaller ownership
  contract.

## Completion evidence

Implementation completed by `python-implementer`. The architect inspected the
current diff and ran the complete declared verification suite:

- `bash -n install.sh` — exit 0.
- `uv run pytest tests/test_install_real.py tests/test_install_script.py` —
  exit 0; 33 passed.
- `uv run pytest` — exit 0; 101 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 32 source files.
- `git diff --check` — exit 0.

The targeted module-execution test passed with `RuntimeWarning` promoted to an
error. No verification command contacted live Ollaya, executed the official
Ollaya installer, installed host packages, started services, or modified user
system configuration. No reviewers, optional gates, or context reviewer were
launched, per the operator's explicit override. Manual operator testing is
pending; the task is not promoted.

Manual verification observation from the operator:

- `./install.sh --apply` reached explicit Ollaya authorization and the operator
  entered `y`.
- The official Ollaya command then ran, but Harpia reported only
  `Ollaya installation or detection failed`.
- The exact external-command exit code and captured output were not shown.
- The observation is not yet classified as an environment failure because the
  current implementation does not distinguish installer failure from a
  successful install whose binary is outside the current `PATH`.

Follow-up diagnostic evidence supplied by the operator:

- `glibc 2.39` satisfies the official Ollaya Linux installer requirement.
- `PATH` already contains `/home/kerestes/.local/bin`, so the standard
  non-root installation location is available to post-install detection.
- `command -v zstd` produced no path, and neither `command -v ollaya` nor the
  standard binary-location checks found an Ollaya executable.
- The official installer requires `zstd` on Linux before unpacking the release;
  the missing prerequisite is therefore the confirmed environment cause for
  this attempt, while the missing diagnostic reporting remains a Harpia defect.

## Deviation report and operator disposition

### Pending manual-test observation — Ollaya failure diagnostics

- **Source:** Operator manual test.
- **File/line:** `src/harpia/install/installer.py:154-170, 486-489`.
- **Violated criterion:** A failed installation must report enough evidence to
  distinguish the failed external command from a post-install detection issue.
- **Evidence:** The command returned only `Ollaya installation or detection
  failed` after explicit authorization; the subprocess output and exit code
  were not presented. Follow-up diagnostics show glibc 2.39 and a PATH that
  includes `$HOME/.local/bin`, but no `zstd` executable and no Ollaya binary.
- **Cause:** `SubprocessRunner.run_shell()` captures output, and the installer
  collapses both a non-zero command result and failed `ollaya --version`
  detection into one message.
- **Impact:** The operator cannot determine whether the cause is network,
  platform prerequisites, privilege, installation location, or `PATH`.
- **Potential solution:** Preserve or stream the authorized installer output,
  report its exit code, and separately report post-install binary detection;
  verify the standard install locations used by the official command without
  silently modifying `PATH`.
- **Disposition:** Environment cause confirmed as missing `zstd`; diagnostic
  reporting remains a confirmed Harpia deviation. Pending a new operator
  decision for an append-only corrective cycle; no correction has started.

Independent review was explicitly deferred at the operator's request.
Verification is green, but this is not a review approval or promotion. Manual
operator testing remains unresolved. Any additional test or manual-test
failure will be recorded before an append-only corrective cycle is proposed.

## Corrective-cycle disposition (append-only)

- Status transition: deprecated.
- Accepted finding: Medium — the authorized Ollaya installer boundary hides
  the external command's exit code and output, collapsing missing-prerequisite
  failures and post-install detection failures into one generic message.
- Corrective scope: expose actionable diagnostics for all missing-prerequisite
  messages reported by the official installer, including `zstd`, without
  automatically installing system packages or changing the official command.
- Operator decision: start this append-only corrective cycle, run verification,
  and stop without launching reviewers or gates so the operator can perform a
  new manual test.
