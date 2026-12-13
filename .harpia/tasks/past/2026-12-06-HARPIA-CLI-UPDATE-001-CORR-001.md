---
signature_version: 2
task_id: HARPIA-CLI-UPDATE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-06'
module: install.update
objective: Harden the CLI-only Harpia update promotion and verification boundaries
  without expanding the local MVP into a general concurrency transaction.
scope_summary: Correct source identity/overlap, managed-path and interpreter preflight,
  isolated import checks, interruption-safe rollback, recovery reporting, CLI error
  channel, and affected context.
keywords:
- cli
- corrective
- import-isolation
- rollback
- source-validation
- update
origin_task: .harpia/tasks/past/2026-12-06-HARPIA-CLI-UPDATE-001.md
replacement_task: null
accepted_findings:
- f-001
- f-003
- hrv-2r-02
- hrv-2r-03
- hrv-2r-05
- qa-cli-update-001
- sec-cli-update-001
- sec-cli-update-002
- sec-cli-update-003
- sec-cli-update-005
result_summary: Promoted after corrective implementation, independent verification,
  reviewer pair, QA/security gates, and final context handoff.
verification_summary: 31 focused tests and 622 full-suite tests passed; Ruff, mypy,
  and diff checks passed.
source_path: src/harpia/install/updater.py
---
# Task: CLI update corrective hardening

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-CLI-UPDATE-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-06'
module: install.update
objective: Harden the CLI-only Harpia update promotion and verification boundaries
  without expanding the local MVP into a general concurrency transaction.
scope_summary: Correct source identity/overlap, managed-path and interpreter preflight,
  isolated import checks, interruption-safe rollback, recovery reporting, CLI error
  channel, and affected context.
keywords:
- cli
- corrective
- import-isolation
- rollback
- source-validation
- update
origin_task: .harpia/tasks/past/2026-12-06-HARPIA-CLI-UPDATE-001.md
replacement_task: null
accepted_findings:
- f-001
- f-003
- hrv-2r-02
- hrv-2r-03
- hrv-2r-05
- qa-cli-update-001
- sec-cli-update-001
- sec-cli-update-002
- sec-cli-update-003
- sec-cli-update-005
result_summary: Promoted after corrective implementation, independent verification, reviewer pair, QA/security gates, and final context handoff.
verification_summary: 31 focused tests and 622 full-suite tests passed; Ruff, mypy, and diff checks passed.
source_path: src/harpia/install/updater.py
```

## Lifecycle events

```yaml
events:
- type: corrective_cycle
  origin_task: .harpia/tasks/past/2026-12-06-HARPIA-CLI-UPDATE-001.md
  accepted_findings:
  - SEC-CLI-UPDATE-001
  - SEC-CLI-UPDATE-002
  - SEC-CLI-UPDATE-003
  - SEC-CLI-UPDATE-005
  - QA-CLI-UPDATE-001
  - F-001
  - HRV-2R-02
  - HRV-2R-03
  - F-003
  - HRV-2R-05
  operator_authorization: "The operator requested the scope analysis and authorized the corrective cycle on 2026-12-06."
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized the corrective cycle on 2026-12-06 after requesting a scope analysis that excludes overengineering and local-MVP-out-of-scope hardening.
- Origin task: `.harpia/tasks/past/2026-12-06-HARPIA-CLI-UPDATE-001.md`
- Replacement task: none

## Objective

Correct the accepted fail-safe and boundary findings in the CLI-only
`harpia update` command. Preserve the existing candidate virtual-environment
promotion design while ensuring source/runtime validation, import verification,
interruption recovery, recovery reporting, and CLI error presentation meet the
bounded local Linux MVP contract.

## Logical correction axes

### Axis 1: Source and managed-path boundary

Correct:

- `SEC-CLI-UPDATE-001`: validate canonical Harpia project metadata for the
  current source checkout.
- `QA-CLI-UPDATE-001`: reject equality or containment overlap between the
  source checkout and managed installation.
- `SEC-CLI-UPDATE-002`: reject symlinked managed-root path components before
  candidate creation or cleanup.

This axis does not add cryptographic source provenance or a general filesystem
transaction framework.

### Axis 2: Runtime and import verification

Correct:

- `F-001`: validate that the active interpreter is executable and functional
  before creating a candidate.
- `SEC-CLI-UPDATE-003`: run candidate and final checks from a neutral working
  directory with import-path overrides removed, and verify that imports resolve
  from the intended managed environment.

The package remains installed through the candidate interpreter. No MCP update
tool is added.

### Axis 3: Promotion and recovery

Correct:

- `SEC-CLI-UPDATE-005`: ensure interruption during promotion/final verification
  invokes cleanup and restoration.
- `HRV-2R-02`: validate the backup before moving the promoted environment aside.
- `HRV-2R-03`: distinguish successful restoration from cleanup-warning state.

This axis preserves the explicit MVP decision that concurrent update and
launcher activity is outside the guarantee; no update lock or general
descriptor-relative transaction is added.

### Axis 4: CLI and maintained context

Correct:

- `HRV-2R-05`: send update failure diagnostics to stderr.
- `F-003`: update the affected module/current-state context to describe the
  updater responsibility and stable entrypoints.

The final context-reviewer remains responsible for validating whether further
context changes are warranted.

## Context and approved decisions

- The original task was archived without rewriting its implementation,
  verification, review, or finding history.
- The operator accepted only the ten findings listed in the signed metadata for
  this corrective task.
- `SEC-CLI-UPDATE-004` (source-tree symlink rejection) is deferred because it
  would add local-MVP hardening and diverge from the established installer
  clean-copy behavior without a demonstrated current-checkout requirement.
- `HRV-2R-06` (progress output), `SEC-CLI-UPDATE-007` (generalized diagnostic
  sanitization), and the cache, naming, and extra-coverage observations are
  deferred as nonessential improvements.
- `SEC-CLI-UPDATE-006` is explicitly outside the local MVP concurrency
  guarantee.
- The initial verification environment failure was resolved by activating the
  repository `.venv`; it is not a code correction.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Harden `src/harpia/install/updater.py` along the four correction axes.
- Add regression tests for every accepted finding and preservation of unrelated
  managed files.
- Update the CLI error stream behavior.
- Update factual context ownership and current-state documentation as needed.

### Excluded

- Any MCP update tool or MCP schema change.
- A general concurrency lock or atomic transaction framework.
- Descriptor-relative filesystem redesign.
- Cryptographic package/source provenance.
- Rejection of every symlink in the source checkout.
- Progress presentation redesign.
- Generalized diagnostic-sanitization redesign.
- Cache-copy optimization, recovery-name cosmetics, or unenumerated coverage
  expansion unrelated to the accepted findings.
- Changes to normal install, uninstall, launcher, harness, Ollaya, registry,
  or project-management behavior.

## Permitted files

- `src/harpia/install/updater.py`
- `src/harpia/adapters/cli/app.py`
- `tests/test_install_update.py`
- `tests/test_cli.py`
- `README.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`

No other application or governance files may be changed without an approved
scope update.

## Acceptance criteria

- [ ] A non-Harpia source directory with lookalike files is rejected before
  managed-environment mutation using deterministic canonical project metadata.
- [ ] Source and managed-root equality or containment is rejected before
  candidate creation.
- [ ] Symlinked managed-root path components are rejected before writes,
  promotion, or cleanup.
- [ ] The active interpreter is validated for executable, functional use before
  candidate creation.
- [ ] Candidate and final dependency/import verification cannot be satisfied by
  the source checkout or inherited import-path overrides.
- [ ] Interruption during promotion or final verification attempts cleanup and
  restoration, and does not silently report success.
- [ ] Recovery validates the backup before moving the promoted environment
  aside.
- [ ] Recovery output distinguishes restoration failure from cleanup warnings.
- [ ] Update failures are presented on stderr with a nonzero exit code.
- [ ] The module map and affected current-state context accurately describe
  `install.updater` and `harpia update`.
- [ ] Existing success, candidate-failure, final-failure, rollback, CLI-only,
  and preservation behavior remains passing.
- [ ] No MCP update tool or unrelated runtime/configuration/harness behavior is
  introduced.

## Verification

- `source .venv/bin/activate && pytest -q tests/test_cli.py tests/test_install_update.py`
- `source .venv/bin/activate && pytest -q`
- `source .venv/bin/activate && ruff check src/harpia tests`
- `source .venv/bin/activate && mypy`
- `git diff --check`

All commands must pass before review launch. Tests must use isolated temporary
roots and injected collaborators. No real user configuration, managed
installation, harness state, or network dependency installation may be used.

## Optional gate selection

The operator selected `security-reviewer` and `qa-engineer` for the origin task;
the same two gates are selected for this correction scope. No other optional
gate is selected.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated
- Optional gates: `security-reviewer` and `qa-engineer`
- Context reviewer: required after implementation, tests, and code review,
  before promotion
- Severity vocabulary: Informational, Low, Medium, High, Critical

## Worktree plan

Not parallelized. The implementer owns the whitelisted files in the current
worktree. Reviewers and selected gates are read-only and review only the
corrective scope and its fresh evidence.

## Risks and open decisions

- The correction intentionally does not guarantee safety against concurrent
  update/launcher activity, power loss during multi-step rename, or complete
  symlink-resistant descriptor-relative filesystem races.
- Canonical source validation is deterministic metadata validation, not
  cryptographic provenance authentication.
- No open operator decisions remain for this corrective scope.

## Completion evidence

The first corrective implementation reported 26 focused tests, 617 full-suite tests,
Ruff, mypy,
and diff checks passing. The architect independently reran the declared
verification in the repository `.venv`:

- `source .venv/bin/activate && pytest -q tests/test_cli.py tests/test_install_update.py`
  — exit code 0; 31 passed after the promotion-recovery follow-up.
- `source .venv/bin/activate && pytest -q` — exit code 0; 622 passed after the
  promotion-recovery follow-up.
- `source .venv/bin/activate && ruff check src/harpia tests` — exit code 0;
  all checks passed.
- `source .venv/bin/activate && mypy` — exit code 0; no issues in 80 source
  files.
- `git diff --check` — exit code 0.

The architect's corrective-completeness audit confirmed the following accepted
findings as implemented and covered by code/tests: `SEC-CLI-UPDATE-001`,
`SEC-CLI-UPDATE-002`, `SEC-CLI-UPDATE-003`, `QA-CLI-UPDATE-001`, `F-001`,
`SEC-CLI-UPDATE-005`, `HRV-2R-02`, `HRV-2R-03`, `HRV-2R-05`, and `F-003`.
The follow-up implementation moved candidate wheel-build and package-install
commands to the neutral directory with sanitized environment and isolation
flags, with focused regression coverage.

The architect's second corrective-completeness audit confirmed the appended
promotion/recovery/source-validation/test findings are implemented:
`SEC-CORR-CLI-UPDATE-001`, `HRV-2R-03-R1`, `R2-CORR-001`, and `R2-CORR-007`.
The audit specifically confirmed filesystem-state reconciliation after an
interrupted active-to-backup rename and the direct regression test for that
window.

No live managed-installation update or concurrent-operation test was performed;
those remain outside the approved local MVP boundary.

## Deviation report and operator disposition

This task contains only the accepted findings from the archived origin task
plus the explicitly authorized follow-up findings. The promotion-recovery
follow-up is complete; all correction-scope findings have been independently
confirmed before review relaunch.

## Implementation follow-up append

- **Reason:** The architect's required post-implementation completeness audit
  found that `SEC-CLI-UPDATE-003` was only partially corrected.
- **Pending correction:** Run candidate wheel-build and package-install
  subprocesses from a neutral directory with the sanitized environment, while
  preserving the source path as an explicit package input.
- **Required evidence:** Add focused regression coverage proving that all
  managed-interpreter package commands cannot resolve `pip` or import-path
  overrides from the source checkout. Re-run every declared verification
  command.
- **Operator authorization:** The operator authorized this follow-up behavior
  on 2026-12-06 by directing the architect to append incomplete corrective
  work and launch a new implementer instance before review.
- **Completion:** The fresh implementer completed this pending sub-scope. The
  architect reran all declared verification commands with exit code 0 and
  confirmed that no accepted corrective finding remains incomplete.
- **Review status:** The first corrective review found the promotion-window
  defect and related follow-up items. A second implementation instance
  corrected them, and review/gate relaunch is now authorized by the task
  process.

## Corrective review deviation report

The second review set independently confirmed the original ten accepted
findings and the follow-up package-command isolation correction. It also found
one blocking promotion-window defect and related non-blocking observations.
Duplicate reports are consolidated below. No promotion is authorized.

### High

#### SEC-CORR-CLI-UPDATE-001 — Promotion interruption can strand `.venv`

- **Sources:** `security-reviewer`, `qa-engineer`, `reviewer`;
  corroborated by `reviewer-2` as `R2-CORR-002`.
- **File and line:** `src/harpia/install/updater.py:353-363`,
  `src/harpia/install/updater.py:238-251`.
- **Violated criterion:** Interruption during promotion must attempt cleanup
  and restoration without leaving the active environment missing.
- **Evidence:** `active.rename(backup)` completes before
  `old_root_moved = True`. An interruption in that interval leaves the flag
  false, so `_restore_previous()` returns without restoring. The active
  `.venv` is absent and the backup remains stranded.
- **Cause:** Recovery state relies on a post-rename Python flag rather than
  reconciling filesystem state.
- **Impact:** A narrow interruption window can break future CLI/MCP launches.
- **Potential solution:** Reconcile `active`, `candidate`, and `backup` paths
  during exception recovery, or use a promotion helper that records and
  restores completed rename state before re-raising the interruption. Add a
  direct regression test for interruption immediately after the rename.
- **Disposition:** Confirmed, new, corroborated, unaccepted, blocking.

### Low

#### HRV-2R-03-R1 — Cleanup details are lost when restoration also fails

- **Source:** `reviewer`
- **File and line:** `src/harpia/install/updater.py:374-389`.
- **Violated criterion:** Recovery output must distinguish restoration failures
  from cleanup warnings and retain useful recovery diagnostics.
- **Evidence:** Cleanup errors are collected, but the `restore_errors` branch
  raises only `recovery failed` and omits the cleanup details.
- **Cause:** Restoration error reporting takes precedence without aggregating
  cleanup diagnostics.
- **Impact:** Operators may not know that both restoration and cleanup failed.
- **Potential solution:** Include cleanup-warning details alongside restoration
  errors.
- **Disposition:** Confirmed, new, non-blocking, included in the next recovery
  follow-up because it belongs to the accepted recovery-reporting axis.

#### R2-CORR-001 — Invalid metadata encoding escapes the CLI failure boundary

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:153-156, 278,
  426-431`.
- **Violated criterion:** Invalid source metadata must fail closed with bounded
  nonzero CLI diagnostics.
- **Evidence:** `read_text(encoding="utf-8")` can raise `UnicodeDecodeError`,
  which is not caught before the CLI error handler.
- **Cause:** Metadata read/parse exception handling omits invalid encoding.
- **Impact:** A malformed checkout can produce a raw traceback instead of the
  normal stderr failure.
- **Potential solution:** Catch `UnicodeDecodeError`/appropriate `ValueError`
  and route the result through canonical invalid-checkout handling.
- **Disposition:** Confirmed, new, non-blocking, included in the next source
  validation/CLI axis because it is small and directly related.

#### R2-CORR-007 — Verification test uses a fixed temporary path

- **Source:** `reviewer-2`
- **File and line:** `tests/test_install_update.py:378, 405`.
- **Violated criterion:** None directly; corrective regression tests should
  remain portable and cover the implemented overlap boundary.
- **Evidence:** Tests assert `/tmp` instead of `tempfile.gettempdir()` and do
  not cover the source-inside-managed containment direction.
- **Cause:** Test assertions were tied to the current environment.
- **Impact:** Tests can fail under a different `TMPDIR`, and one implemented
  containment branch lacks direct regression coverage.
- **Potential solution:** Assert against `tempfile.gettempdir()` and add the
  reverse containment case.
- **Disposition:** Confirmed, new, non-blocking, included in the next source
  boundary/test axis.

### Informational

#### R2-CORR-003 — Test-double compatibility branch in production code

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:364-373`.
- **Violated criterion:** None.
- **Evidence:** The branch handles a legacy list returned only by a monkeypatched
  test double; production `_restore_previous()` returns `_RecoveryOutcome`.
- **Cause:** Existing test was preserved instead of updated to the new result
  type.
- **Impact:** Dead compatibility logic increases maintenance surface.
- **Potential solution:** Update the test double and remove the branch.
- **Disposition:** Accepted informational residual; outside the required
  fail-safe correction.

#### R2-CORR-004 — Recovery failure omits retained artifact paths

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:250-263, 379-381`.
- **Violated criterion:** None; recovery failure is already distinguished.
- **Evidence:** Failure messages do not include retained backup or failed-path
  names.
- **Cause:** Recovery diagnostics report the error but not artifact locations.
- **Impact:** Manual recovery requires knowledge of the naming convention.
- **Potential solution:** Include retained paths in a future diagnostic
  improvement.
- **Disposition:** Accepted informational residual; outside this follow-up.

#### R2-CORR-005 — Pip configuration remains inherited

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:22-23, 95-101,
  311-348`.
- **Violated criterion:** None; the authorized correction required import-path
  sanitization, neutral cwd, and interpreter isolation.
- **Evidence:** `PIP_*` variables remain available to pip.
- **Cause:** Environment sanitization is intentionally limited to Python
  import-path overrides.
- **Impact:** Dependency resolution can follow caller pip configuration.
- **Potential solution:** Future allowlisted pip environment or vendored
  dependency policy.
- **Disposition:** Accepted informational residual; consistent with the local
  MVP and established installer behavior.

#### R2-CORR-006 — Boolean precedence readability trap

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:162-165`.
- **Violated criterion:** None; current later predicates preserve behavior.
- **Evidence:** The `.git` marker expression relies on operator precedence.
- **Cause:** Missing explicit parentheses.
- **Impact:** Latent maintenance risk only.
- **Potential solution:** Parenthesize the expression in future cleanup.
- **Disposition:** Accepted informational residual.

#### R2-CORR-008 — Cosmetic and base-interpreter consistency notes

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:188, 411, 438-439`;
  `tests/test_cli.py:220-223`.
- **Violated criterion:** None.
- **Evidence:** Grammar/spacing, success-warning stream, and base-interpreter
  pedigree observations do not violate the accepted contract.
- **Cause:** Minor presentation and established installer-pattern details.
- **Impact:** No confirmed runtime or acceptance impact.
- **Potential solution:** Future polish only.
- **Disposition:** Accepted informational residual.

## Follow-up authorization

The operator's standing instruction for this task requires an append and a new
implementer instance whenever the corrective audit finds an incomplete
correction. The blocking promotion-window defect and the two small axis-related
follow-up items above are therefore appended to the corrective scope before
review relaunch:

- `SEC-CORR-CLI-UPDATE-001`
- `HRV-2R-03-R1`
- `R2-CORR-001`
- `R2-CORR-007`

The existing deferred MVP observations remain deferred. No review or gate will
be considered complete until this follow-up is reviewed again and all reports
are consolidated.

## Promotion-recovery follow-up completion

- **Trigger:** `SEC-CORR-CLI-UPDATE-001`, `QA-CORR-CLI-UPDATE-001`, and
  `SEC-CLI-UPDATE-005-R1` independently identified the interruption window
  after `active.rename(backup)`.
- **Implemented correction:** Recovery now reconciles the backup filesystem
  state even when the in-memory promotion flag was not updated. Cleanup
  diagnostics are aggregated with restoration failures, invalid UTF-8 metadata
  follows the bounded source-validation error path, and the containment/temp
  path tests are portable and cover both directions.
- **Fresh evidence:**
  - Focused tests: 31 passed.
  - Full suite: 622 passed.
  - Ruff: passed.
  - Mypy: passed for 80 source files.
  - `git diff --check`: passed.
- **Remaining review status:** No new review reports have been launched after
  this completion. The previous reports remain historical evidence; a fresh
  independent review pair and the selected QA/security gates are required.

## Final review evidence

The relaunch produced four independent reports:

- `reviewer`: no findings.
- `reviewer-2`: one Low finding and three Informational observations.
- `qa-engineer`: no findings.
- `security-reviewer`: PASS, no findings.

Fresh evidence was independently reproduced:

- `pytest -q tests/test_cli.py tests/test_install_update.py`: exit code 0;
  31 passed.
- `pytest -q`: exit code 0; 622 passed.
- `ruff check src/harpia tests`: exit code 0.
- `mypy`: exit code 0; no issues in 80 source files.
- `git diff --check`: exit code 0.
- `reviewer-2` additionally ran the focused update tests with `TMPDIR=/var/tmp`
  and confirmed 22 passed, plus isolated filesystem-state probes for every
  promotion boundary.

### Final review findings

#### Low

##### L-1 — Active-environment guard branches are not isolated by tests

- **Source:** `reviewer-2`
- **File and line:** `tests/test_install_update.py:366-378`;
  `src/harpia/install/updater.py:198, 200, 202-203`.
- **Violated criterion:** None directly; this is a test-precision gap within
  the F-001 regression coverage.
- **Evidence:** One test combines a non-executable interpreter and a failed
  `--version` probe, while matching a message fragment shared by both failure
  paths. Symlink guards for `.venv` and `bin/python` lack isolated tests.
- **Cause:** Multiple guard conditions are covered by one ambiguous assertion.
- **Impact:** A future refactor could remove one guard without the test
  detecting it.
- **Potential solution:** Split executable, `.venv` symlink, and interpreter
  symlink cases with distinct expected errors.
- **Disposition:** Confirmed, new, non-blocking test-hardening observation.
  No automatic correction is authorized or started.

#### Informational

##### I-1 — Degenerate managed-path resolution can bypass bounded CLI errors

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:436-443`.
- **Violated criterion:** None strictly; relates to bounded diagnostic quality
  in degenerate environments.
- **Evidence:** A `RuntimeError` from managed-path resolution can occur before
  the `try` block and is not caught by the `(UpdateError, OSError)` handler.
- **Cause:** Narrow exception handling and pre-try default-path evaluation.
- **Impact:** An unusual environment can produce a raw traceback.
- **Potential solution:** Move path evaluation inside the handler or broaden the
  bounded CLI exception handling in a future polish scope.
- **Disposition:** Accepted residual, non-blocking, outside this MVP correction.

##### I-2 — Symlinked config ancestors intentionally disable update

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:75-92`.
- **Violated criterion:** None; this is the explicit fail-safe behavior of the
  accepted managed-path criterion.
- **Evidence:** Any symlinked lexical ancestor, including a legal symlinked
  XDG config directory, causes the command to refuse the update.
- **Cause:** Deliberate symlink rejection.
- **Impact:** Users with symlinked config paths cannot use this update command.
- **Potential solution:** None for this MVP; a future path-policy decision could
  define a safe supported symlink model.
- **Disposition:** Accepted behavior, non-blocking, not a defect.

##### I-3 — Previously dispositioned residuals remain present

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:162-165, 188, 261,
  364-377`; `tests/test_cli.py:220-223`.
- **Violated criterion:** None.
- **Evidence:** The deferred test-double branch, precedence readability,
  double-dot recovery name, cosmetic spacing/grammar, retained-artifact path
  reporting, and inherited `PIP_*` behavior remain as previously documented.
- **Cause:** These observations were explicitly excluded or accepted in the
  correction scope.
- **Impact:** Maintenance/cosmetic or future-hardening limitations only.
- **Potential solution:** Future separate polish or threat-model scope.
- **Disposition:** Accepted/deferred residuals; not reclassified or claimed as
  corrected.

No Critical, High, or Medium findings remain. The only Low finding is
non-blocking test hardening. The operator must now approve promotion, approve
with this residual, or request a new corrective cycle. No corrective cycle will
be started automatically.

## Promotion disposition

- **Operator decision:** The operator authorized promotion on 2026-12-06.
- **Accepted residuals:** `L-1`, `I-1`, `I-2`, and `I-3` remain documented
  residual boundaries and are not described as corrected.
- **Context handoff:** `context-reviewer` completed the required final handoff.
  The architect reviewed its diff: `architecture.md`, `current_state.md`,
  `decisions.md`, and `modules.md` changes are factual, within the context
  ownership boundaries, and consistent with the final code, tests, and approved
  disposition. No `index.md` update was warranted.
- **Final result:** Promoted successfully. No commit or push was performed.
