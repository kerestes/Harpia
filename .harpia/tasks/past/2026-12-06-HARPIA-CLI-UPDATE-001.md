---
signature_version: 2
task_id: HARPIA-CLI-UPDATE-001
kind: standard
status: deprecated
date: '2026-12-06'
module: install.update
objective: Add a fail-safe harpia update CLI command that promotes a verified replacement
  virtual environment without exposing update through MCP.
scope_summary: Implement CLI-only source checkout update with candidate venv creation,
  dependency/import verification, rollback-safe promotion, focused tests, and documentation.
keywords:
- cli
- dependencies
- fail-safe
- import
- rollback
- update
- virtual-environment
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-06-HARPIA-CLI-UPDATE-001-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: src/harpia/install/updater.py
---
# Task: Fail-safe CLI update

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-CLI-UPDATE-001
kind: standard
status: deprecated
date: '2026-12-06'
module: install.update
objective: Add a fail-safe harpia update CLI command that promotes a verified replacement
  virtual environment without exposing update through MCP.
scope_summary: Implement CLI-only source checkout update with candidate venv creation,
  dependency/import verification, rollback-safe promotion, focused tests, and documentation.
keywords:
- cli
- dependencies
- fail-safe
- import
- rollback
- update
- virtual-environment
origin_task: null
replacement_task: .harpia/tasks/current.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: src/harpia/install/updater.py
```

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-06 after confirming the current checkout as the update source, the candidate-venv promotion and rollback design, CLI-only exposure, and the selected security and QA gates.
- Origin task: none
- Replacement task: `.harpia/tasks/current.md` (corrective task
  `HARPIA-CLI-UPDATE-001-CORR-001`)

## Objective

Add `harpia update` for the Harpia checkout. The command must build and verify a
replacement Python virtual environment from the current source, promote it only
after all required checks pass, and restore the previous environment if the
post-promotion verification fails. The update operation must be available only
through the CLI and must not add an MCP tool.

## Context and approved decisions

- The managed installation uses `<managed-root>/.venv/bin/python` from direct
  launchers; replacing the `.venv` at that stable path updates future CLI and MCP
  processes without recreating launchers or harness registrations.
- The existing installer uses a clean source copy, managed-interpreter package
  commands, staging, backup, promotion, and recovery in
  `src/harpia/install/staging.py`.
- The update source is the current working directory and must be a valid Harpia
  checkout. No alternate source-path option is part of this task.
- The update creates a candidate virtual environment beside the active one,
  installs the current Harpia wheel and its declared dependencies there, and
  verifies the candidate before promotion.
- Any failed verification stops the update. A failed candidate is discarded
  without changing the active environment. After promotion, failed final
  verification must trigger restoration of the previous environment; if
  restoration fails, both the failure and recovery state must be reported.
- The command updates the Python runtime only. It does not modify global
  configuration, launchers, project registry data, harness configuration,
  Ollaya state, native agent/skill files, or MCP adapter schemas.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Register `harpia update` in the Typer CLI.
- Validate the current directory as the Harpia source checkout.
- Locate and validate the existing managed installation and interpreter.
- Build one wheel from a clean source copy.
- Create and validate a candidate virtual environment.
- Verify package dependencies and CLI/MCP imports before promotion.
- Promote the candidate `.venv` through backup and rollback-safe filesystem
  operations.
- Run final verification through the promoted interpreter.
- Add focused CLI and updater tests using isolated temporary roots and injected
  command boundaries.
- Document the command and its fail-safe behavior.

### Excluded

- Any MCP `update` tool or MCP schema change.
- Re-running Ollaya onboarding or model discovery.
- Recreating the managed root outside its `.venv`.
- Rewriting launchers or re-registering the `harpia` MCP server.
- Updating project registry, global configuration, harness configuration,
  agents, skills, or project files.
- An arbitrary `--repo-root` or other alternate source-path option.
- Changes to the normal install or uninstall contract.
- Git commits, pushes, or release/version changes.

## Permitted files

- `src/harpia/adapters/cli/app.py`
- `src/harpia/install/updater.py`
- `tests/test_cli.py`
- `tests/test_install_update.py`
- `README.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`

No other application or governance files may be changed without an approved
scope update.

## Acceptance criteria

- [ ] `harpia update` is registered in the CLI and is absent from the MCP
  adapter's tool surface.
- [ ] Running the command outside a valid Harpia checkout fails before any
  managed-environment mutation.
- [ ] Missing or invalid active managed-environment prerequisites fail before
  promotion.
- [ ] The candidate environment is built from a clean source copy that excludes
  generated build artifacts and the active `.venv`.
- [ ] The candidate installs the current Harpia package and declared
  dependencies using the managed Python boundary.
- [ ] Candidate dependency verification, CLI import verification, and MCP import
  verification all pass before promotion.
- [ ] Any candidate-stage failure leaves the active `.venv` unchanged.
- [ ] Promotion keeps the stable `<managed-root>/.venv` path used by existing
  launchers.
- [ ] Final verification runs against the promoted environment before deleting
  the backup.
- [ ] Final verification failure attempts to restore the previous environment
  and reports recovery failures without claiming success.
- [ ] The update does not modify global configuration, launchers, registry data,
  harness files, Ollaya state, or project files.
- [ ] Tests cover success, invalid source, dependency/check failure, import
  failure, promotion, rollback, and preservation of unrelated managed files.
- [ ] User-facing documentation describes the current-checkout requirement and
  fail-safe behavior.

## Verification

- `pytest -q tests/test_cli.py tests/test_install_update.py`
- `pytest -q`
- `ruff check src/harpia tests`
- `mypy`
- `git diff --check`

All commands must pass before review launch. Verification must use isolated
temporary roots and synthetic/injected collaborators; it must not mutate real
user configuration, installation roots, or harness state.

## Optional gate selection

The operator explicitly selected `security-reviewer` and `qa-engineer`.
Launch only those optional gates in addition to the mandatory independent
reviewer pair. No other optional gate is selected.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `catalog-curator`
- Ollaya gate answers: `qa-engineer: yes`, `security-reviewer: yes`
- Suggested gates: `qa-engineer`, `security-reviewer`
- Operator confirmation for unclear results: not required; the operator
  explicitly selected both gates
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion

## Worktree plan

Not parallelized. The implementer owns the permitted application and test
files in the current worktree. Reviewers and selected gates are read-only and
review the current repository after implementation and fresh verification.

## Risks and open decisions

- Directory promotion is a bounded multi-step replacement rather than a single
  atomic replacement of a non-empty directory. The implementation must preserve
  the old environment until final verification and attempt restoration on
  failure.
- Concurrent invocations of update or external launchers during the swap are
  outside the required guarantee unless the implementation can safely provide a
  Linux-compatible update lock without broadening the scope.
- An already-running Python/MCP process retains its loaded modules; the update
  affects new processes.
- No open operator decisions remain for this task.

## Completion evidence

- Initial environment attempt:
  - `pytest -q tests/test_cli.py tests/test_install_update.py` — exit code 127;
    `pytest` was not on `PATH`.
  - `pytest -q` — not run after the focused test command failed.
  - `ruff check src/harpia tests` — exit code 46; the Snap launcher could not
    create `/run/user/1000/snap.ruff` because of permission denial.
  - `mypy` — exit code 127; `mypy` was not on `PATH`.
  - `git diff --check` — exit code 0.
- After the operator authorized use of the repository `.venv`:
  - `source .venv/bin/activate && pytest -q tests/test_cli.py tests/test_install_update.py`
    — exit code 0; 15 passed.
  - `source .venv/bin/activate && pytest -q` — exit code 0; 606 passed.
  - `source .venv/bin/activate && ruff check src/harpia tests` — exit code 0;
    all checks passed.
  - `source .venv/bin/activate && mypy` — exit code 0; no issues in 80 source
    files.
  - `git diff --check` — exit code 0.
- No live managed installation, dependency network installation, or native
  harness interoperability run was performed. Tests used isolated temporary
  roots and injected collaborators.
- The implementer reported matching focused/full, Ruff, mypy, and diff results;
  that report was not treated as proof until the architect's rerun passed.
- All four selected review reports were received. `reviewer-2` reported the
  `mimo-v2.6-pro` family; the implementer and first reviewer family identities
  were not established, so full implementer/reviewer family diversity is not
  claimed.

## Deviation report and operator disposition

The following report consolidates the independent reviewer pair, QA gate, and
security gate. Duplicate observations are combined and their sources are
identified. No correction has been authorized or started. Operator disposition
is pending.

### Critical

None.

### High

#### SEC-CLI-UPDATE-001 — Lookalike source checkout accepted

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/updater.py:83-94, 181-213`
- **Violated criterion:** Invalid or lookalike source directories must be rejected
  before managed-runtime mutation.
- **Evidence:** Source validation checks only for `pyproject.toml` and
  `src/harpia/__init__.py`; a directory with those files can build and install
  arbitrary package/dependency content.
- **Cause:** No canonical project metadata or checkout identity validation.
- **Impact:** A lookalike directory can replace the managed Harpia runtime.
- **Potential solution:** Validate canonical project metadata and repository
  markers, then verify wheel metadata and installed package provenance before
  promotion.
- **Disposition:** Confirmed, new, unaccepted, blocking.

#### SEC-CLI-UPDATE-003 — Import verification can be shadowed

- **Sources:** `security-reviewer`, `reviewer`, `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:113-128, 181-219,
  227-229`
- **Violated criterion:** Candidate and final CLI/MCP import checks must verify
  the promoted installed package.
- **Evidence:** Verification runs with `cwd=source` and inherits the process
  environment. A checkout-level module or `PYTHONPATH` can shadow the candidate
  package; the same source cwd can also affect `python -m pip`.
- **Cause:** No neutral working directory, sanitized import environment, or
  installed-package provenance assertion.
- **Impact:** Broken or unintended code can pass verification and be promoted.
- **Potential solution:** Use a neutral cwd, remove import-path overrides,
  use isolated interpreter flags where supported, and assert the imported
  package path/distribution metadata.
- **Disposition:** Confirmed, corroborated across reports, unaccepted,
  blocking. The security report classified the risk High; lower-severity
  duplicate classifications were merged here.

### Medium

#### SEC-CLI-UPDATE-002 — Symlinked managed ancestors are not rejected

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/updater.py:97-111, 158-160,
  222-255`
- **Violated criterion:** Managed-path validation must prevent writes and
  cleanup outside the intended managed root.
- **Evidence:** Only the root and `.venv` are checked for symlinks; symlinked
  ancestor components are accepted before candidate, backup, rename, and
  cleanup operations.
- **Cause:** No ancestor `lstat` validation or descriptor-relative containment.
- **Impact:** A symlinked ancestor can redirect replacement or cleanup.
- **Potential solution:** Reject symlinked lexical ancestors and strengthen
  promotion/cleanup with no-follow, descriptor-relative operations where
  supported.
- **Disposition:** Confirmed, new, unaccepted, blocking.

#### SEC-CLI-UPDATE-004 — Source copy follows symlinks

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/updater.py:32-39, 83-94, 181`
- **Violated criterion:** The clean source copy must remain bounded to the
  checkout.
- **Evidence:** `is_file()` and `shutil.copytree(..., symlinks=False)` can
  follow symlinked source entries into external files.
- **Cause:** No no-follow source-tree walk or symlink rejection policy.
- **Impact:** External or attacker-controlled content can enter the build.
- **Potential solution:** Reject symlinks in the source tree or copy only
  verified regular files without following links.
- **Disposition:** Confirmed, new, unaccepted, blocking.

#### SEC-CLI-UPDATE-005 — Interruption bypasses rollback

- **Sources:** `security-reviewer`, `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:163-246`
- **Violated criterion:** Promotion and final verification must retain a
  recoverable active environment and report recovery state.
- **Evidence:** The rollback boundary catches `Exception`, not
  `KeyboardInterrupt` or other `BaseException` values. Interruption after
  promotion can leave the unverified candidate active.
- **Cause:** Narrow exception handling around the promotion transaction.
- **Impact:** Ctrl-C can bypass restoration and leave the stable path pointing
  to an unverified environment.
- **Potential solution:** Add interruption-aware cleanup/restoration handling,
  while preserving the original interruption semantics after recovery.
- **Disposition:** Confirmed, corroborated, unaccepted, blocking.

#### QA-CLI-UPDATE-001 — Source and managed-root overlap is allowed

- **Source:** `qa-engineer`
- **File and line:** `src/harpia/install/updater.py:156-181, 221-225`
- **Violated criterion:** The update must not modify project files and the
  source copy must exclude generated update artifacts.
- **Evidence:** If `repository_root == managed_root` or the managed root is
  inside the checkout, the candidate is created inside the checkout and can be
  copied into the clean source tree.
- **Cause:** No source/managed-root equality or containment validation.
- **Impact:** The command can mutate the Harpia checkout and build from its
  generated update artifacts.
- **Potential solution:** Resolve both paths and reject equal/contained
  managed roots before candidate creation; add regression tests.
- **Disposition:** Confirmed, new, unaccepted, blocking.

#### F-001 — Active interpreter is not functionally validated

- **Source:** `reviewer`
- **File and line:** `src/harpia/install/updater.py:97-111`
- **Violated criterion:** Missing or invalid active managed-environment
  prerequisites must fail before promotion.
- **Evidence:** Validation checks only that `bin/python` is a regular file, not
  that it is executable or a functioning interpreter.
- **Cause:** File existence is used as the complete interpreter preflight.
- **Impact:** An invalid active environment can pass preflight and be replaced.
- **Potential solution:** Require the expected executable property and run an
  injected active-interpreter preflight before candidate creation.
- **Disposition:** Confirmed, new, unaccepted, blocking.

### Low

#### HRV-2R-02 — Restore checks the backup too late

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:141-146`
- **Violated criterion:** Recovery must preserve a usable stable path when
  restoration prerequisites are unavailable.
- **Evidence:** The promoted active environment is moved aside before the backup
  is validated.
- **Cause:** Destructive recovery step precedes backup precondition validation.
- **Impact:** A missing or symlinked backup can leave the stable `.venv` path
  empty.
- **Potential solution:** Validate the backup before moving the active candidate.
- **Disposition:** Confirmed, new, unaccepted, non-blocking but requires
  operator decision.

#### HRV-2R-03 — Recovery cleanup errors are reported as restore failures

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:147-151, 239-241`
- **Violated criterion:** Recovery reporting must accurately distinguish
  restoration failure from leftover cleanup failure.
- **Evidence:** Successful restoration followed by failed cleanup is reported
  as `recovery failed`.
- **Cause:** Restore and cleanup share one error channel.
- **Impact:** Operators may believe the previous environment was not restored.
- **Potential solution:** Report successful restoration plus a separate cleanup
  warning.
- **Disposition:** Confirmed, new, unaccepted, non-blocking but requires
  operator decision.

#### F-003 — Context module map omits the updater

- **Source:** `reviewer`
- **File and line:** `.harpia/context/modules.md:8-14`
- **Violated criterion:** The module map must be updated when a responsibility
  or stable entrypoint is added.
- **Evidence:** The new `install.updater` module and its entrypoints are absent
  from the module map; current-state context also does not describe the command.
- **Cause:** Context maintenance was not included before review.
- **Impact:** Maintainers and future agents receive incomplete ownership data.
- **Potential solution:** Update the affected context documents during the final
  context-reviewer handoff.
- **Disposition:** Confirmed, new, unaccepted, non-blocking but requires
  operator decision.

#### HRV-2R-05 — Update failures use stdout

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:280-281`
- **Violated criterion:** None explicitly; CLI error-channel consistency.
- **Evidence:** Failure diagnostics are printed to stdout rather than the
  established CLI stderr boundary.
- **Cause:** `main()` uses bare `print` for failures.
- **Impact:** Automation can misclassify failure diagnostics as normal output.
- **Potential solution:** Send failure output to stderr.
- **Disposition:** Confirmed, new, non-blocking improvement requiring operator
  decision.

#### HRV-2R-06 — Production progress callback is unused

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:261-264`
- **Violated criterion:** None explicitly; user feedback quality.
- **Evidence:** Production construction leaves the progress callback as a
  no-op even though update stages can take several minutes.
- **Cause:** The production factory does not wire progress presentation.
- **Impact:** Users receive no progress feedback and may interrupt the update.
- **Potential solution:** Wire bounded progress messages to the CLI.
- **Disposition:** Confirmed, new, non-blocking improvement requiring operator
  decision.

#### SEC-CLI-UPDATE-007 — Final diagnostics are not uniformly sanitized

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/updater.py:240-255, 275-280`
- **Violated criterion:** User-facing diagnostics should remain bounded and
  sanitized.
- **Evidence:** Subprocess diagnostics use `_safe_diagnostic`, but exception and
  cleanup text is interpolated directly.
- **Cause:** Sanitization is applied only to subprocess result text.
- **Impact:** Path/control-character injection or excessive filesystem detail
  can reach terminal output.
- **Potential solution:** Sanitize and bound final exception text and use the
  standard stderr diagnostic boundary.
- **Disposition:** Confirmed, new, non-blocking hardening requiring operator
  decision.

### Informational

#### SEC-CLI-UPDATE-006 — Concurrent replacement remains unprotected

- **Sources:** `security-reviewer`, `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:140-150, 222-255`
- **Violated criterion:** None; concurrent replacement is explicitly outside
  the approved guarantee.
- **Evidence:** No update lock or descriptor-relative transaction exists.
- **Cause:** Multi-step path-based promotion.
- **Impact:** Concurrent actors can interfere with replacement or cleanup.
- **Potential solution:** Future Linux update lock and stronger no-follow
  operations.
- **Disposition:** Explicitly out-of-scope residual; accepted for this task and
  not a claim of correction.

#### HRV-2R-08 — Clean copy includes extra repository caches

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:38`
- **Violated criterion:** None; the approved installer exclusion contract is
  satisfied.
- **Evidence:** `.git`, `__pycache__`, and tool caches are copied, but package
  discovery/data-file declarations prevent them from entering the wheel.
- **Cause:** The updater matches the established staging ignore list.
- **Impact:** Additional temporary copy time and space only.
- **Potential solution:** Expand exclusions consistently in both installer and
  updater in a future scope.
- **Disposition:** Accepted informational observation; not a deviation from
  this task.

#### HRV-2R-09 — Recovery directory name has a double dot

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/updater.py:140`
- **Violated criterion:** None.
- **Evidence:** `.venv` combined with the generic dotted prefix produces
  `..venv.failed-*`.
- **Cause:** Naming helper composes a dotted directory name with another dot.
- **Impact:** Recovery forensics and stale-artifact discovery are less clear.
- **Potential solution:** Use the `.venv.failed-*` naming form.
- **Disposition:** Accepted informational observation; optional future cleanup.

#### HRV-2R-10 — Additional unenumerated test gaps

- **Source:** `reviewer-2`
- **File and line:** `tests/test_cli.py:208-220`,
  `tests/test_install_update.py` (whole)
- **Violated criterion:** None beyond the enumerated acceptance scenarios.
- **Evidence:** Several branches lack direct tests, including exact wheel
  cardinality, missing candidate interpreter, backup-retention warning, and
  the CLI failure presentation path.
- **Cause:** Focused tests cover the task-listed scenarios but not every branch.
- **Impact:** Some future regressions could evade focused tests.
- **Potential solution:** Add cases in a future coverage-hardening scope.
- **Disposition:** Accepted informational observation; not a confirmed
  acceptance failure.

#### ENV-CLI-UPDATE-001 — Initial shell verification mismatch

- **Source:** Architect verification log and security-gate limitation
- **File and line:** None; environment observation
- **Violated criterion:** None.
- **Evidence:** The initial bare commands resolved to system Python 3.10,
  `/snap/bin/ruff`, and no `pytest`/`mypy`; the repository `.venv` contained
  the required tools. After operator authorization, all declared commands
  passed using the activated `.venv`.
- **Cause:** The shell did not activate the repository development environment.
- **Impact:** Initial verification was unavailable; no code conclusion follows
  from that failed environment attempt.
- **Potential solution:** Activate `.venv` before repository verification.
- **Disposition:** Environment limitation resolved by authorized rerun; not a
  code deviation and not pending.

## Corrective-cycle disposition

The operator requested a scope analysis and authorized a corrective cycle on
2026-12-06. The following findings are accepted for correction because they
directly affect the approved fail-safe update contract or its required
source/runtime boundary:

- `SEC-CLI-UPDATE-001`, narrowed to deterministic canonical checkout metadata
  validation rather than cryptographic provenance.
- `SEC-CLI-UPDATE-002`.
- `SEC-CLI-UPDATE-003`.
- `SEC-CLI-UPDATE-005`.
- `QA-CLI-UPDATE-001`.
- `F-001`.
- `HRV-2R-02`.
- `HRV-2R-03`.
- `F-003`.
- `HRV-2R-05`.

The following observations are explicitly deferred from the corrective scope as
overengineering, cosmetic hardening, or outside this local Linux MVP:

- `SEC-CLI-UPDATE-004`: source-tree symlink rejection is not required for the
  local MVP and would diverge from the established clean-copy installer
  behavior without a demonstrated current-checkout need.
- `HRV-2R-06`: progress presentation is useful but not part of the update
  correctness or fail-safe contract.
- `SEC-CLI-UPDATE-007`: generalized diagnostic sanitization is defensive
  hardening beyond the current local CLI boundary.
- `SEC-CLI-UPDATE-006`: concurrent update/launcher protection is explicitly
  outside the approved MVP guarantee.
- `HRV-2R-08`, `HRV-2R-09`, and `HRV-2R-10`: cache-copy efficiency, naming
  cosmetics, and additional unenumerated coverage are deferred.
- `ENV-CLI-UPDATE-001`: environment limitation resolved; no code correction.

These deferred observations remain documented as residuals and are not
described as corrected. The replacement task is
`.harpia/tasks/current.md`, `HARPIA-CLI-UPDATE-001-CORR-001`.
