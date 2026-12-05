---
signature_version: 2
task_id: HARPIA-HERMETIC-TEST-ISOLATION-001
kind: standard
status: deprecated
date: '2026-12-05'
module: test-isolation
objective: Make host-facing and packaging tests hermetic so they cannot modify user
  configuration or generated artifacts in the source checkout.
scope_summary: Isolate uninstall, CLI/installer and packaging test effects; audit
  subprocess and home access; verify the full suite in sandboxed user/cache/temp directories.
keywords:
- filesystem
- isolation
- packaging
- testing
- uninstall
origin_task: null
replacement_task: HARPIA-HERMETIC-TEST-ISOLATION-001-CORR-001
accepted_findings:
- H1
- M1
- L1
- L4
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
- type: corrective_cycle_requested
  date: '2026-12-05'
  authorization: The operator requested a corrective cycle, including H1, M1,
    and L1; required absolute test-simulation rules in the relevant testing skills;
    and authorized the minimal mypy correction for L4.
  accepted_findings:
  - H1
  - M1
  - L1
  - L4
  - OPERATOR-TEST-SIMULATION-RULE
  replacement_task: HARPIA-HERMETIC-TEST-ISOLATION-001-CORR-001
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator explicitly authorized the canonical development
  cycle on 2026-12-05: “perfeito, pode lancar o ciclo de dev canonico e como gate
  vamos de qa e mcp specialist”.
- Origin task: none; this was a newly discovered test-isolation task, not a
  corrective task from a prior review finding.
- Replacement task: `HARPIA-HERMETIC-TEST-ISOLATION-001-CORR-001`
- Optional gate selection: The operator explicitly selected `qa-engineer` and
  `mcp-specialist`. No other optional gate is selected.

## Objective

Make tests that exercise installation, uninstallation, launchers, or packaging
read and write only within test-owned temporary directories or temporary
checkout copies. They must not access the developer's real harness
configuration for mutation or leave build metadata in the source checkout.

## Context and approved decisions

- The operator approved the task plan and explicitly launched the canonical
  development cycle with `qa-engineer` and `mcp-specialist` as optional gates.
- `tests/test_uninstall_script.py` currently sets `XDG_CONFIG_HOME` but inherits
  `HOME`; its apply subprocess calls `uninstall.sh --apply`.
- `src/harpia/install/uninstaller.py` discovers harness adapters using
  `Path.home()` in `build_uninstall_plan()` and again in `apply_uninstall()`.
  Therefore XDG isolation alone does not isolate harness configuration.
- `tests/test_install_lifecycle_stage1_stage2.py` launches `harpia --version`
  without overriding home/XDG variables. The CLI entrypoint calls
  `configure_logging()` with its default managed root.
- Installer tests in the same file and `tests/test_mcp_runtime_corrections.py`
  must be audited for default-home harness snapshots and any write-capable path.
- `tests/test_skill_packaging.py` runs `uv build` with `cwd=ROOT`. Its wheel
  output is temporary, but build intermediates may be written to the source
  checkout. Existing ignored `build/` and `src/harpia_framework.egg-info` are
  not proof that this particular test created them.
- Existing isolation patterns include temporary `HOME` fixtures in
  `tests/test_uninstaller.py` and `tests/test_install_real.py`.
- Current `.harpia/tasks/current.md` was absent before this task. The repository
  was clean except for a pre-existing deletion of root `opencode.jsonc`; that
  unrelated deletion is outside this whitelist and must remain untouched.
- The project architecture and logging behavior are documented in
  `.harpia/context/architecture.md`, `.harpia/context/current_state.md`, and
  `.harpia/context/observability.md`. No production behavior change is approved.

## Scope and non-goals

### Included

- Isolate all subprocesses in `tests/test_uninstall_script.py` with temporary
  `HOME` and `XDG_CONFIG_HOME`, including dry-run and apply.
- Make the apply test use a fake OpenCode configuration under the temporary
  home and assert only fixture-owned registration/root changes.
- Isolate the installed-launcher smoke test and installer tests that inspect
  harness configurations or invoke the CLI.
- Run the packaging build from a temporary source-tree copy and preserve the
  existing wheel-content and skill-loading assertions.
- Audit tests that invoke production install/uninstall/CLI/build entrypoints,
  search for default-home lookups and subprocesses, and ensure all
  write-capable effects are test-owned.
- Run focused tests and the complete suite with user configuration, pytest
  temporary/cache paths, Python bytecode, and uv cache/environment sandboxed
  outside the real user configuration and source checkout.

### Excluded

- Changes to application code, installer/uninstaller semantics, logging
  behavior, or harness adapters.
- Reading for mutation or modifying the operator's real OpenCode/Harpia
  configuration, managed installation, launchers, or other repositories.
- Deleting or cleaning pre-existing ignored build/cache artifacts.
- Live network/Ollaya testing.
- Editing root `opencode.jsonc` or any file outside the whitelist.

## Permitted files

- `tests/test_uninstall_script.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`
- `tests/test_skill_packaging.py`

No application files are permitted. Any additional file requires prior operator
approval.

## Acceptance criteria

- [ ] Every `uninstall.sh` test subprocess supplies temporary `HOME` and
  `XDG_CONFIG_HOME`; none uses the developer's real harness configuration.
- [ ] The apply test proves that only the fixture's temporary OpenCode
  registration and managed root change, while unrelated fake settings remain.
- [ ] The launcher smoke test and installer tests that inspect harness state
  use temporary home/config directories and do not write to real managed logs
  or harness settings.
- [ ] The packaging build runs from a temporary checkout copy and does not
  create or update `build/` or `src/*.egg-info` in the original checkout.
- [ ] The audit covers test subprocesses, install/uninstall entrypoints,
  packaging builds, `Path.home()`/home lookup, and filesystem mutations;
  remaining outside-checkout accesses are documented as read-only and
  intentional.
- [ ] The complete test suite passes with HOME, XDG paths, pytest temp/cache,
  Python bytecode, and uv cache/environment sandboxed.
- [ ] Tests do not modify user configuration or unrelated pre-existing
  repository state.

## Verification

Use one unique sandbox root under `/tmp/opencode` for each verification run.
Focused test command:

```sh
uv run pytest -q tests/test_uninstall_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_skill_packaging.py
```

Full test suite:

```sh
uv run pytest -q
```

Run both pytest commands with `HOME`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`,
`XDG_CACHE_HOME`, `TMPDIR`, `PYTHONPYCACHEPREFIX`, `UV_CACHE_DIR`,
`UV_PROJECT_ENVIRONMENT`, and pytest `--basetemp` directed under the unique
sandbox root; set `PYTHONDONTWRITEBYTECODE=1` and disable pytest's repository
cache provider with `-p no:cacheprovider`. The exact expanded commands and
resulting environment must be recorded before execution.

Additional verification:

```sh
uv run ruff check .
uv run mypy src/harpia
git diff --check
```

Record exact commands, exit codes, test counts, warnings, limitations, and
before/after status or metadata for the original checkout's build artifacts and
user configuration. Do not remove pre-existing artifacts.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- No other optional gate is selected.
- The independent reviewer pair and final context reviewer are mandatory and
  separate from optional gate selection.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gate IDs to validate: `qa-engineer`, `mcp-specialist`.
- Gate selector outcome: the MCP `select_gates` call failed with
  `Unable to select gates for the supplied project`. This is not successful
  selector evidence. The operator's explicit selection of `qa-engineer` and
  `mcp-specialist` remains authoritative and is honored.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. Changes share test fixtures and containment assertions.

## Risks and open decisions

- A temporary packaging copy must include all declared build inputs while
  excluding ignored outputs from the original checkout; keep wheel-content
  assertions equivalent.
- The uv sandbox may need access to existing dependencies or fetch dependencies.
  Record environment limitations; do not silently relax the requirement that
  all declared tests pass.
- The root `opencode.jsonc` deletion predates this task and is not authorized
  for restoration or other modification.

## Completion evidence

### Implementer report

The implementer changed only `tests/test_uninstall_script.py`,
`tests/test_install_lifecycle_stage1_stage2.py`, and
`tests/test_skill_packaging.py`. It reported fixture-owned HOME/XDG values for
uninstall subprocesses and the launcher smoke path, a fake OpenCode apply
fixture preserving unrelated settings, and wheel build from a temporary source
copy. It audited `tests/test_mcp_runtime_corrections.py` and found its harness
paths already use temporary homes. The implementer's focused run reported 40
passed and `git diff --check` passed; its exact command is in the implementer
report. No commit was made.

### Architect verification

The architect created the unique sandbox
`/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-architect` and exported:

```text
HOME=$ROOT/home
XDG_CONFIG_HOME=$ROOT/config
XDG_DATA_HOME=$ROOT/data
XDG_CACHE_HOME=$ROOT/cache
TMPDIR=$ROOT/tmp
PYTHONPYCACHEPREFIX=$ROOT/pycache
PYTHONDONTWRITEBYTECODE=1
UV_CACHE_DIR=$ROOT/uv-cache
UV_PROJECT_ENVIRONMENT=$ROOT/venv
```

Commands and results:

- `uv run pytest -q -p no:cacheprovider --basetemp=$ROOT/pytest-focused tests/test_uninstall_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_skill_packaging.py` — exit 0; 40 passed in 9.06s.
- `uv run pytest -q -p no:cacheprovider --basetemp=$ROOT/pytest-full` — exit 0; 468 passed in 90.20s.
- `uv run ruff check .` — exit 1; `tests/test_install_lifecycle_stage1_stage2.py:94` has E501, line length 90 > 88, in the changed test signature.
- `uv run mypy src/harpia` — exit 1; existing, unmodified `src/harpia/adapters/cli/app.py:133` reports redundant cast to `Literal['allow', 'approve', 'deny']`.
- `git diff --check` — exit 0; clean.
- SHA-256 snapshots before/after focused and full pytest runs showed no change to the user's OpenCode JSON/JSONC or Harpia log, sandbox home configs, or existing `build/` and `src/harpia_framework.egg-info` files.
- The test run did not alter the pre-existing deleted `opencode.jsonc`. No tests were run against the real home.

The Ruff failure is in a modified permitted test file. The mypy failure is in
unmodified application code outside the task whitelist; neither failure is
represented as passed.

### Independent review and gate reports

- `reviewer`: reported one Low Ruff finding at
  `tests/test_install_lifecycle_stage1_stage2.py:94`. Fresh focused 40-pass and
  diff-check results were independently verified; full suite and mypy outcomes
  were taken from architect evidence.
- `reviewer-2`: reported High F1 (installer tests still read default-home
  harness/launcher paths), Medium F2 (audit record incomplete/inaccurate), Low
  F3 (same changed-line Ruff failure), Low F4 (JSON string concatenation
  brittleness), Low F5 (apply test lacks whole-home snapshot), Low F6 (mypy
  command fails on unmodified source), and informational I1-I3. It independently
  checked the repository and diff, reran `git diff --check`, and did not run
  tests or Ruff/mypy.
- `qa-engineer`: confirmed one Low finding duplicating the Ruff issue; inspected
  acceptance coverage and did not independently rerun the full suite or the
  sandbox hash measurements.
- `mcp-specialist`: no findings; verified the fake OpenCode configuration and
  absence of production MCP/protocol changes.
- Reports were launched independently and initial reports remained isolated.
  Findings below consolidate duplicates without treating any failed check as
  passed.

## Deviation report and operator disposition

At deprecation, the operator requested a correction cycle. H1, M1, L1, and L4
were accepted into the replacement task. The operator also explicitly required
that tests be treated only as simulations and authorized adding a strict
prohibition to the relevant testing skills. The reported L2/L3 optional
hardening findings and I1-I3 informational observations were not accepted into
the replacement task.

### High

#### H1 — Installer tests still inspect default-home targets

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:157,337`;
  `tests/test_mcp_runtime_corrections.py:123-135`.
- **Violated criterion:** Acceptance criterion 3 and included scope item to
  isolate installer tests that inspect harness state.
- **Evidence:** These `Installer.install()` tests do not set temporary HOME/XDG.
  The install path snapshots adapters through `Path.home()` and checks
  `~/.local/bin` launchers. The inspected paths are currently read-only in
  these cases and failure restoration is gated on a completed swap, but their
  behavior depends on real-home state and the restoration path could write
  there if reached.
- **Cause:** Isolation was added to the launcher smoke/import tests, but not to
  all installer invocation tests. The earlier audit statement that relevant
  MCP runtime installer harness paths were already temporary was inaccurate
  for the test at lines 123-135.
- **Impact:** Tests read real user configuration and launcher metadata; some
  state-dependent failures could write to real files during rollback.
- **Potential solution:** Set fixture-owned HOME and applicable XDG paths in
  each of the identified installer tests, then verify every invocation and
  restoration target remains under `tmp_path`.
- **Disposition:** Pending operator decision; no correction started.

### Medium

#### M1 — Filesystem-effects audit record is incomplete

- **Source:** `reviewer-2` independent review.
- **File and line:** `.harpia/tasks/current.md:64-65,216-218`;
  related tests `tests/test_install_script.py:15-30`,
  `tests/test_install_paths.py:70`,
  `tests/test_install_onboarding.py:261,307,358`, and
  `tests/test_install_lifecycle_stage1_stage2.py:267`.
- **Violated criterion:** Acceptance criterion 5, requiring remaining
  outside-checkout accesses to be documented with read-only justification.
- **Evidence:** The task's audit record omitted the identified install-script
  subprocesses, a Python import subprocess, onboarding placeholder managed
  paths, and purelib lookup. Reviewer-2 inspected the install dry-run as
  dependency-safe/non-mutating, onboarding calls as non-writing, and purelib
  lookup as read-only; the current audit does not state these facts.
- **Cause:** The audit conclusion was limited to the four candidate modules and
  did not enumerate adjacent subprocesses and read-only path references.
- **Impact:** Future maintainers cannot distinguish inspected read-only
  accesses from unexamined effects.
- **Potential solution:** Complete the audit record with each remaining access
  and evidence for its read-only/non-mutating behavior, or isolate any case
  found to be write-capable within the authorized whitelist.
- **Disposition:** Pending operator decision; no correction started.

### Low

#### L1 — Ruff failure on changed test signature

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer` (duplicate reports
  consolidated).
- **File and line:** `tests/test_install_lifecycle_stage1_stage2.py:94`.
- **Violated criterion:** Task verification command `uv run ruff check .`.
- **Evidence:** Ruff exited 1 with E501; the changed test function signature
  is 90 characters against the configured 88-character limit.
- **Cause:** Adding the `tmp_path` parameter made the signature exceed the
  configured line length.
- **Impact:** Repository Ruff verification is red due to a change in this task.
- **Potential solution:** Wrap the function signature and rerun Ruff.
- **Disposition:** Pending operator decision; no correction started.

#### L2 — Apply fixture JSON uses string concatenation

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_uninstall_script.py:64-69`.
- **Violated criterion:** None directly; robustness of the fixture supporting
  acceptance criterion 2.
- **Evidence:** The temporary executable path is interpolated into a JSON
  string by concatenation rather than serialized from a mapping.
- **Cause:** Fixture construction uses a hand-built JSON literal.
- **Impact:** A temporary path containing JSON-significant characters can
  produce an invalid fixture and false test failure.
- **Potential solution:** Construct the Python mapping and serialize it with
  `json.dumps`.
- **Disposition:** Optional hardening; pending operator decision.

#### L3 — Apply test does not snapshot the entire fixture home

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_uninstall_script.py:83-89`.
- **Violated criterion:** Criterion 2's broad “only fixture-owned registration
  and root change” proof is only partially observable.
- **Evidence:** The test asserts root removal and exact OpenCode document
  contents, but does not compare the full temporary home tree before/after.
- **Cause:** The apply assertions target the expected two paths only.
- **Impact:** An unexpected additional write elsewhere inside the fixture home
  could go unnoticed by that test.
- **Potential solution:** Add a home-tree snapshot/assertion that allows only
  the expected root and registration changes.
- **Disposition:** Optional strengthening; pending operator decision.

#### L4 — Mypy fails outside the permitted scope

- **Source:** Architect verification; independently noted by `reviewer-2`.
- **File and line:** `src/harpia/adapters/cli/app.py:133`.
- **Violated criterion:** Task's declared `uv run mypy src/harpia` verification
  command did not pass; no application files are permitted.
- **Evidence:** Mypy exited 1 with “Redundant cast to
  `Literal['allow', 'approve', 'deny']`”. The file is unmodified in this
  changeset.
- **Cause:** Current type-checker finding in application code outside the
  authorized whitelist; no pre-task baseline run established when it
  originated.
- **Impact:** Declared static verification is not fully green, although the
  failure is outside the task changes and scope.
- **Potential solution:** Accept as a residual for this task or authorize a
  separate bounded application correction; do not expand this task's
  whitelist implicitly.
- **Disposition:** Pending operator decision; not claimed as passed.

### Informational

#### I1 — Build-copy exclusions must track future packaging inputs

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_skill_packaging.py:25-37`.
- **Violated criterion:** None currently; observation related to criterion 4.
- **Evidence:** The source-copy ignore list excludes VCS, caches, virtualenv,
  and build outputs; the current wheel build passed from that copy.
- **Cause:** The copy strategy uses an explicit ignore list.
- **Impact:** Future packaging changes could need an additional source input
  or revised exclusion.
- **Potential solution:** Keep the list and the wheel build assertion aligned
  with declared package inputs in future changes.
- **Disposition:** Informational; no change requested for this cycle.

#### I2 — Shared placeholder paths in onboarding tests

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_install_onboarding.py:261,307,358`.
- **Violated criterion:** None established; outside current whitelist.
- **Evidence:** Tests refer to the fixed placeholder `/tmp/harpia-onboarding-test`;
  reviewer inspection found the onboarding coordinator does not materialize
  those paths.
- **Cause:** Placeholder managed roots are hardcoded in test setup.
- **Impact:** No current write or collision was demonstrated; future test
  changes could make the placeholder less isolated.
- **Potential solution:** Consider using `tmp_path` in a separately authorized
  cleanup task if those placeholders become write-capable.
- **Disposition:** Out of scope; informational only.

#### I3 — Test helper permits environment override of isolation variables

- **Source:** `reviewer-2` independent review.
- **File and line:** `tests/test_uninstall_script.py:16-21`.
- **Violated criterion:** None currently; all present callers pass no
  conflicting overrides.
- **Evidence:** Optional `env` values are applied after helper defaults and
  could replace HOME/XDG values.
- **Cause:** The helper preserves general environment-injection flexibility.
- **Impact:** A future caller could unintentionally defeat the isolation
  contract.
- **Potential solution:** Remove conflicting override capability or assert
  isolation variables remain rooted in the fixture.
- **Disposition:** Optional hardening; pending operator decision.

The dispositions above are preserved as the original review record. The
operator's later corrective-cycle request supersedes only the pending
disposition for H1, M1, L1, and L4, as recorded in the lifecycle event.
