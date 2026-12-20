---
signature_version: 2
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
kind: corrective
status: promoted
date: '2026-12-19'
module: install, packaging, ci
objective: Complete the remote pinned installation correction by fixing signal, terminal,
  archive-safety oracle, checksum, workflow-consistency, and diagnostic findings.
scope_summary: Harden the three-file remote release boundary and complete hermetic
  regression evidence, then run the full architect suite and selected QA/CLI gates.
keywords:
- corrective-cycle
- remote-install
- signals
- testing
- tty
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001.md
replacement_task: null
accepted_findings:
- corr-remote-006-001
- r2c-001
- r2c-002
- r2c-003
- r2c-004
- r2c-005
- r2c-006
- r2c-007
- r2c-008
- r2c-009
result_summary: Operator conditionally approved promotion after direct architect corrections
  and a passing full suite. Updated metadata diagnostics and archive, signal, terminal
  and workflow test oracles. Deferred non-interactive and phase-coverage limitations
  remain; previous findings were not independently re-reviewed after changes. Post-change
  independent reviewers and optional gates bypassed by operator. Final context-reviewer
  handoff completed and architect validated the context diff.
verification_summary: 'Architect uv run pytest exit 0: 1777 passed, 104 skipped, two
  warnings in 438.32 seconds; skips are not passes. Post-change Ruff and mypy not
  run; prior mypy reported 18 downstream errors. No live GitHub release or clean-machine
  testing. Post-change independent reviews and optional gates explicitly bypassed.
  Final context diff check exited 0.'
source_path: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001.md
---

# Corrective task: Complete remote pinned installation hardening

## Lifecycle events

events:
  - type: operator-bypass
    authorized_at: "2026-12-19"
    authorized_by: operator
    scope: "Same-task architect correction of archive, signal and terminal test oracles, workflow tag oracle, and metadata diagnostics; promote only after the complete suite passes."
    skipped_stages:
      - new-corrective-task
      - implementer-delegation
      - post-change-independent-reviews
      - post-change-optional-gates
    reason: "Operator explicitly directed the architect to make the agreed corrections directly, run the complete suite, and promote if it passes, without another corrective cycle or code-review subagents. The operator subsequently retained the final context-reviewer handoff."
  - type: corrective-cycle
    root_task_id: HARPIA-INSTALL-REMOTE-PINNED-006
    origin_task: .harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001.md
    accepted_findings:
      - r2c-001
      - r2c-002
      - r2c-003
      - r2c-004
      - r2c-005
      - r2c-006
      - r2c-007
      - r2c-008
      - r2c-009
      - CORR-REMOTE-006-001

## Status and authorization

- Status: active
- Type: corrective
- Authorization: The operator explicitly authorized this corrective cycle on 2026-12-19, requested the complete verification cycle, and selected only `qa-regression-reviewer` and `cli-reviewer` as optional gates.
- Origin task: `.harpia/tasks/past/2026-12-19-HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001.md`
- Replacement task: none

## Objective

Complete the remote pinned installation correction by fixing the remaining signal, terminal, archive-safety oracle, checksum, workflow-consistency, and diagnostic findings without changing installer core behavior.

## Context and approved decisions

- CORR-001 was archived with a `deprecated` receipt after its final context handoff; its findings bundle is preserved under `.harpia/tasks/past/findings/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001/`.
- This task accepts all ten remaining corrective findings from CORR-001.
- The scope remains restricted to the release workflow, remote bootstrap, and focused remote-install tests.
- This cycle restores the normal architect full-suite hard gate after implementation. No prior verification bypass is carried forward.
- Only `qa-regression-reviewer` and `cli-reviewer` are available to gate selection for this cycle; no security gate is selected because the prior workflow action pin finding was corrected in the preceding cycle and this task focuses on the remaining findings.

## Scope and non-goals

### Included

- Fix bootstrap signal handling so termination before installer start aborts the run, forwarding signals to an installer child, waiting/reaping the child before cleanup, and preserving bounded cleanup.
- Remove raw `/dev/tty` diagnostics and make no-terminal and terminal branches hermetic and explicit.
- Strengthen archive-safety tests to prove unsafe members are rejected before extraction and cannot escape the extraction root.
- Strengthen duplicate-asset, prompt-dependent no-terminal, malformed checksum-manifest, workflow/YAML/version/README, and parser-diagnostic tests.
- Surface bounded parser diagnostics without masking malformed metadata or unexpected parser failures.
- Preserve the strict stable tag, main ancestry, immutable action pin, checksum, and installer delegation behavior.

### Excluded

- Any Python application code or installer-core change.
- Changes to `install.sh`, `src/harpia/install/`, `pyproject.toml`, `uv.lock`, README files, or `.harpia/context/**`.
- New release formats, PyPI publication, stable `harpia update`, live GitHub release testing, or clean-machine testing.
- Any optional gate other than `qa-regression-reviewer` and `cli-reviewer` if selected by the selector.

## Permitted files

- `.github/workflows/release.yml`
- `remote-install.sh`
- `tests/test_remote_installation.py`

Any additional file requires prior operator approval.

## Acceptance criteria

- [ ] Signals during download/parse/extraction abort the bootstrap and clean up without invoking the installer.
- [ ] Signals during installer execution are forwarded, the child is reaped, and cleanup does not race a live child.
- [ ] No-terminal fallback emits only bounded intentional diagnostics; terminal-dependent tests are hermetic in both interactive and non-interactive runners.
- [ ] Archive tests prove traversal, absolute, symlink, and hardlink members are rejected before extraction and cannot create paths outside the extraction root.
- [ ] Duplicate asset tests prove failure before downloads and installer invocation.
- [ ] Prompt-dependent no-terminal behavior is tested with an actual stdin read receiving EOF.
- [ ] Malformed checksum manifests are tested for fail-closed behavior and cleanup.
- [ ] Workflow tests derive README expectations from `harpia.__version__`, parse the workflow YAML, and verify artifact naming and strict tag/ancestry checks.
- [ ] Parser diagnostics are surfaced without losing the underlying failure reason.
- [ ] `uv run pytest tests/test_remote_installation.py` passes.
- [ ] The architect runs `uv run pytest` exactly once after focused tests pass and before review launch, recording the result, warnings, skips, and duration.
- [ ] Selected QA/CLI gates and the mandatory independent reviewer pair complete isolated reviews; no other optional gate is launched.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_remote_installation.py` — focused remote-installation tests only for the implementer TDD loop.

### Architect full-suite gate

- `uv run pytest` — exactly once after the focused tests pass and before reviewer/gate launch. Any application or test change afterward invalidates this evidence and requires a rerun.

### Other checks

- `uv run ruff check .` and `git diff --check` are architect-owned checks after implementation.
- Validate workflow YAML through the focused test oracle and record limitations; no live GitHub release test is authorized.
- Reviewers and gates do not rerun repository suites by default.

### Post-suite boundary

- After the architect records a passing full suite, freeze application, workflow, and test files for reviewers and gates.
- Any authorized change after that point invalidates the full-suite evidence and requires a new architect-owned full-suite run before review continuation.

## Optional gate selection

- Selector status: `selected`.
- Answers: `qa-regression-reviewer: yes`, `cli-reviewer: yes`.
- Suggested gates: `qa-regression-reviewer`, `cli-reviewer`; unclear gates: none;
  operator confirmation not required.
- Available optional gates for selector: `qa-regression-reviewer`, `cli-reviewer`.
- Operator requested only these two gate IDs; no other specialized gate is authorized.
- The mandatory independent reviewer pair and final context-reviewer remain required.

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated; model-family diversity disclosed from evidence, never assumed.
- Optional gates: `qa-regression-reviewer` and `cli-reviewer` only if selected.
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

- The corrective implementation uses the exact local instance and must not edit another worktree.
- Only the three permitted files may change.
- Review launch occurs only after the architect-owned full-suite run and selected gate result.

## Risks and open decisions

- Live GitHub and clean-machine release evidence remain unavailable in this cycle.
- The broader redesign's 104 skips and 18 known downstream mypy errors remain separate limitations and must be disclosed.
- The curl origin remains network-dependent and is not independently authenticated by the checksum.

## Completion evidence

- Same-task architect correction: added metadata validation reasons and
  strengthened the archive, installer-signal, terminal-input, and workflow
  tag test oracles. Application/test files remain frozen after the run below.
- Architect full suite after these changes: `uv run pytest`, exit 0,
  1777 passed, 104 skipped, 2 FastMCP deprecation warnings, 438.32 seconds.
  Skips are not passing evidence. No fresh Ruff, mypy, independent code review,
  or optional gates were run after these changes under the operator's override.
- Operator conditionally approved promotion if the full suite passed, with
  the previously discussed deferred coverage and non-interactive limitations
  disclosed and no post-change code review or gate. Other findings have not
  been independently re-evaluated. Final context-reviewer handoff is required.
- Final context-reviewer handoff completed: updated `current_state.md` and
  `architecture.md`; architect inspected the context diff and
  `git diff --check -- .harpia/context` exited 0. No application or test files
  were modified during handoff.
- Implementer perimeter: `uv run pytest tests/test_remote_installation.py` — 15
  passed in 1.72 seconds.
- Architect hard gate: `uv run pytest` — 1777 passed, 104 skipped, 2 warnings
  in 453.79 seconds. The skips are previously recorded redesign skips and are
  not passing evidence.
- `uv run ruff check .` — passed after formatting the corrective tests.
- `git diff --check` — passed.
- `uv run mypy` remains a known limitation from the redesign: 18 downstream
  `HarnessSettings.name` errors in six files; this is not attributed to the
  three-file corrective scope and is not passing evidence.
- No live GitHub release or clean-machine test was run.
- The predecessor corrective task was archived with a deprecated receipt, its
  context handoff was validated, and this task was created with `sign_task`.

## Finding analysis

- Participant reports were resumed for `reviewer`, `reviewer-2`, and
  `qa-regression-reviewer`; all three receipts were `created`.
- `cli-reviewer` found no confirmed findings and submitted no batch because
  empty participant batches are rejected. This is recorded as no participant
  receipt, not as a formal approval.
- Corrected advisory review returned `human_review_required` for all thirteen
  submitted positions, with no alerts, no automatic correction, and no
  automatic promotion.
- Consolidated findings:
  - High: `r22-001` (archive-safety oracle is vacuous; unsafe guards can be
    mutated while tests still pass).
  - Medium: `r22-002` (signal forwarding/reaping oracle), `r22-003`
    (metadata rejection reasons empty), `reviewer-corr002-no-terminal-not-hermetic`,
    `QA-REMOTE-ARCHIVE-ORACLE-001`, `QA-REMOTE-SIGNAL-COVERAGE-002`, and
    `QA-REMOTE-EVIDENCE-RECORD-003`.
  - Low: `r22-004` (strict-tag workflow oracle), `r22-005` (parse/extraction
    signal coverage), `r22-006` (stdin capture dependence),
    `reviewer-corr002-signal-oracle-does-not-prove-child-phase`, and
    `reviewer-corr002-archive-absolute-oracle-incomplete`.
- Operator disposition is pending. No corrective change or promotion is
  authorized by the review result.

## Deviation report and operator disposition

The ten accepted findings from CORR-001 are the only corrective scope. No new findings or disposition exist yet.
