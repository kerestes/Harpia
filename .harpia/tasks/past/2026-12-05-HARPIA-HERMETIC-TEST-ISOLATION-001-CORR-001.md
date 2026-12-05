---
signature_version: 2
task_id: HARPIA-HERMETIC-TEST-ISOLATION-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-05'
module: test-isolation
objective: Correct the accepted test-isolation and audit findings, enforce test-only
  simulated filesystem guidance in testing skills, and keep all required checks green
  before review launch.
scope_summary: Isolate installer harness snapshots; complete the filesystem-effects
  audit; fix Ruff and the authorized mypy cast; strengthen testing skills and require
  all checks pass before reviewers.
keywords:
- corrective
- filesystem
- isolation
- mypy
- ruff
- testing
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-HERMETIC-TEST-ISOLATION-001.md
replacement_task: null
accepted_findings:
- h1
- l1
- l4
- m1
- operator-test-simulation-rule
result_summary: Corrective isolation, audit, testing-skill, Ruff, and authorized
  mypy findings were resolved. C1 was corrected directly by the architect; C2
  remains an accepted non-blocking observation.
verification_summary: Full suite 468 passed in an isolated sandbox; C1 final
  verification preserved real user configuration and pre-existing build artifacts.
source_path: .harpia/tasks/current.md
---

## Lifecycle events

```yaml
events:
- type: corrective_cycle_requested
  date: '2026-12-05'
  authorization: The operator requested correction of H1, M1, and the changed-file
    Ruff failure L1; required absolute test-simulation rules in the relevant testing
    skills; and authorized the minimal correction for the existing mypy failure L4.
  origin_task: .harpia/tasks/past/2026-12-05-HARPIA-HERMETIC-TEST-ISOLATION-001.md
  accepted_findings:
  - H1
  - M1
  - L1
  - L4
  - OPERATOR-TEST-SIMULATION-RULE
- type: operator_bypass
  date: '2026-12-05'
  authorization: The operator authorized the architect to add the single C1
    audit line directly, skip a new implementer/reviewer/gate cycle, run the
    suite, and promote if it passed.
  scope: Documentation-only C1 correction and final sandboxed full-suite verification.
  skipped:
  - implementer
  - reviewer
  - reviewer-2
  - qa-engineer
  - mcp-specialist
  - context-reviewer
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator explicitly requested this corrective cycle on
  2026-12-05 after reviewing the deviation report. The operator selected H1 and
  M1 for correction, required strict simulation-only testing rules in the
  relevant skills, required Ruff to be green before review launch, and then
  explicitly authorized the minimal mypy correction for L4.
- Origin task:
  `.harpia/tasks/past/2026-12-05-HARPIA-HERMETIC-TEST-ISOLATION-001.md`
- Replacement task: none
- Accepted findings: H1, M1, L1, L4, and the operator-directed
  `OPERATOR-TEST-SIMULATION-RULE`.
- Explicitly not accepted into this correction: L2 and L3 optional hardening;
  I1-I3 informational observations.

## Objective

Correct the accepted isolation, audit, Ruff, and mypy findings from the origin
task. Make the relevant testing skills state an absolute rule that tests are
simulations over test-owned fixtures/copies and must not access the developer's
real local user, configuration, install, or project state as test data or
mutable targets.

## Context and approved decisions

- The origin review identified installer tests that call `Installer.install()`
  without isolating the home directory, an incomplete filesystem-effects audit,
  a Ruff E501 on a changed test signature, and a mypy redundant-cast diagnostic
  in `src/harpia/adapters/cli/app.py:133`.
- The operator explicitly requires tests to be simulations. Tests must not
  read, write, mutate, or depend on real host/user files or directories as
  fixtures or expected state; use synthetic data, fakes, test-owned temporary
  directories, or temporary copies instead. Production source code/resources
  may be read as the code under test, but the live checkout must not serve as a
  mutable fixture or target.
- The operator explicitly authorized the minimal change to
  `src/harpia/adapters/cli/app.py` needed to clear the existing mypy finding.
  No other production behavior changes are authorized.
- The operator imposed a review-launch hard gate: all task-declared tests and
  static checks must pass before any reviewer or gate is launched. If Ruff
  fails, append the exact failure/command/result to this current task and
  delegate the narrow fix to `python-implementer` again. Repeat verification
  and that append/delegation loop until the checks are green. Do not start
  reviewers while any declared verification remains failing.
- The prior task's optional gates were `qa-engineer` and `mcp-specialist`;
  these remain the operator-selected gates for this corrective cycle.
- The root `opencode.jsonc` deletion predates these tasks and must remain
  untouched.

## Scope and non-goals

### Included

- Isolate identified `Installer.install()` tests with fixture-owned `HOME` and
  the applicable XDG paths, including failure/rollback scenarios.
- Complete the filesystem-effects audit by recording the remaining
  subprocesses and path references identified in the origin review, with
  evidence for read-only/non-mutating behavior or additional isolation where
  inspection shows writes.
- Fix the changed test signature Ruff E501.
- Fix only the redundant cast at `src/harpia/adapters/cli/app.py:133` needed for
  the authorized `mypy src/harpia` check; no unrelated application edits.
- Strengthen these testing-related skills with the operator's simulation-only
  prohibition:
  - `libraries/skills/testing-strategy/SKILL.md`
  - `libraries/skills/test-driven-development/SKILL.md`
  - `libraries/skills/cli-application-development/SKILL.md`
  - `libraries/skills/qa-gate/SKILL.md`
  - `libraries/skills/verification/SKILL.md`
- Include the accepted L1/Ruff remediation in the same verification loop:
  record each failure in this task, call `python-implementer` for only the
  failing in-scope correction, and rerun checks before review launch.

### Excluded

- Changes to installer/uninstaller runtime behavior or harness adapters.
- Any production change beyond the single authorized redundant-cast correction.
- Editing `tests/test_install_script.py`, `tests/test_install_paths.py`, or
  `tests/test_install_onboarding.py` unless the audit demonstrates a write-capable
  effect that cannot be documented as read-only; any such expansion requires
  operator approval first.
- Optional findings L2/L3 and informational observations I1-I3.
- Touching the user's real home/configuration/managed installation, other
  repositories, or root `opencode.jsonc`.

## Permitted files

- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_mcp_runtime_corrections.py`
- `tests/test_uninstall_script.py`
- `tests/test_skill_packaging.py`
- `src/harpia/adapters/cli/app.py` — only the redundant cast at line 133
- `libraries/skills/testing-strategy/SKILL.md`
- `libraries/skills/test-driven-development/SKILL.md`
- `libraries/skills/cli-application-development/SKILL.md`
- `libraries/skills/qa-gate/SKILL.md`
- `libraries/skills/verification/SKILL.md`
- `.harpia/tasks/current.md`

The archived origin task is preserved at
`.harpia/tasks/past/2026-12-05-HARPIA-HERMETIC-TEST-ISOLATION-001.md`.
No other files may be modified without prior operator approval.

## Acceptance criteria

- [x] The identified installer tests use test-owned HOME/XDG directories; no
  `Installer.install()` path in the in-scope tests reads the developer's real
  harness configs or launcher directory.
- [x] The complete filesystem-effects audit lists all remaining relevant
  subprocesses and local path references from the origin review, classifies
  each as isolated or read-only with evidence, and records any new finding
  instead of assuming safety.
- [x] Ruff passes, including the corrected test signature.
- [x] `mypy src/harpia` passes after only the authorized minimal cast correction.
- [x] Each relevant skill uses normative, unambiguous language prohibiting
  tests from accessing real developer/user/local-project state as fixtures,
  targets, or expected mutable state; test files and subprocesses use synthetic
  values and test-owned temporary paths/copies.
- [x] The focused tests and complete suite pass under sandboxed HOME, XDG,
  pytest temp/cache, bytecode, uv cache/environment, and temporary build
  directories.
- [x] Before review launch, every task-declared test, Ruff, mypy, and diff-check
  command passes. On any failure, record its exact command/output in this
  active task, delegate the bounded correction to the implementer again, and
  rerun verification; no reviewer/gate launches until all are green.
- [x] Real user configuration, real project directories, pre-existing build
  artifacts, and the pre-existing deleted `opencode.jsonc` remain unchanged.

## Verification

Each run uses a unique sandbox under `/tmp/opencode`; set HOME, XDG config/data/
cache, TMPDIR, `PYTHONPYCACHEPREFIX`, `UV_CACHE_DIR`, `UV_PROJECT_ENVIRONMENT`,
and pytest `--basetemp` within it; set `PYTHONDONTWRITEBYTECODE=1` and disable
the pytest repository cache provider.

Focused:

```sh
uv run pytest -q -p no:cacheprovider --basetemp="$SANDBOX/pytest-focused" \
  tests/test_uninstall_script.py \
  tests/test_install_lifecycle_stage1_stage2.py \
  tests/test_mcp_runtime_corrections.py \
  tests/test_skill_packaging.py
```

Full suite:

```sh
uv run pytest -q -p no:cacheprovider --basetemp="$SANDBOX/pytest-full"
```

Static and diff checks:

```sh
uv run ruff check .
uv run mypy src/harpia
git diff --check
```

Record exact environment, commands, exit codes, test counts, warnings, and
before/after hashes for the real user configuration and pre-existing build
artifacts. Do not test against the real home or repository state.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- No other optional gate is selected.
- Reviewers and gates must not launch until every task-declared verification
  command passes.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers after all verification passes: `reviewer` and
  `reviewer-2`; initial reports remain isolated.
- Optional gates after all verification passes: `qa-engineer`,
  `mcp-specialist`.
- `select_gates` previously failed with `Unable to select gates for the supplied
  project` for both the origin task and this corrective task. Neither call is
  successful selector evidence; the operator's explicit selection of
  `qa-engineer` and `mcp-specialist` remains authoritative.
- Reviewer model-family identities are not available in this session; no
  cross-family diversity claim is made.
- Context reviewer: required after implementation, tests, reviews, and selected
  gates, before promotion.

## Worktree plan

Not parallelized. Test fixture isolation, audit evidence, skill rules, and the
single authorized type-checker fix require coordinated changes and verification.

## Risks and open decisions

- The app.py whitelist is limited to the single cast identified by mypy; if
  mypy reports additional findings, stop and request operator direction before
  expanding production scope.
- If the audit discovers any additional write-capable test targeting real
  local state in files outside the whitelist, stop and request scope
  authorization rather than editing them.
- Do not interpret skill prohibition as permission to alter unrelated test
  behavior or to use live user files as a test oracle.

## Completion evidence

### Implementer report

The implementer changed only permitted files: test isolation in
`tests/test_install_lifecycle_stage1_stage2.py` and
`tests/test_mcp_runtime_corrections.py`, the Ruff signature, the single
authorized cast in `src/harpia/adapters/cli/app.py`, and the five listed
testing-related skills. It reports a completed adjacent-test audit and all
task-declared checks passing. It did not edit task files or launch reviewers.

### Architect verification

The architect used a separate sandbox:
`/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-corr-architect`
with HOME, XDG config/data/cache, TMPDIR, `PYTHONPYCACHEPREFIX`,
`UV_CACHE_DIR`, `UV_PROJECT_ENVIRONMENT`, and pytest basetemp directed inside;
`PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` were set.

- Focused:
  `uv run pytest -q -p no:cacheprovider --basetemp=/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-corr-architect/pytest-focused tests/test_uninstall_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_skill_packaging.py`
  — exit 0; 40 passed in 10.38s.
- Full suite:
  `uv run pytest -q -p no:cacheprovider --basetemp=/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-corr-architect/pytest-full`
  — exit 0; 468 passed in 89.28s.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy src/harpia` — exit 0; no issues in 81 source files.
- `git diff --check` — exit 0; clean.
- SHA-256 snapshots before/after checks showed no changes to real OpenCode
  `opencode.json`/`opencode.jsonc`, the Harpia log, or existing `build/` and
  `src/harpia_framework.egg-info` artifacts.
- The pre-existing deleted root `opencode.jsonc` remains untouched.

### Filesystem-effects audit evidence

- `tests/test_install_script.py:15-30`: subprocess wrapper inherits the parent
  environment, but tests invoke dry-run, missing-mode, or rejected-platform
  paths; none passes `--apply`. The dry-run configured cwd is either `tmp_path`
  or the source root used as the code under test. `src/harpia/install/cli.py:50`
  configures logging with `file_logging=False`; inspection confirms these
   paths do not apply filesystem changes. The test with `cwd=tmp_path` checks
   its tree remains unchanged.
- `tests/test_install_script.py:107-160`: the in-process
  `installer_module.main(["--apply", "--repo-root", str(tmp_path)])` call is
  isolated by a `FakeInstaller`, a `managed_installation_path` patched to
  `tmp_path`, and `file_logging=False`; it does not invoke the real installer
  or use the developer's home/configuration.
- `tests/test_install_paths.py:62-73`: subprocess imports source modules and
  checks `sys.modules`; no project/user paths are used as write targets.
  `tests/test_install_paths.py:76-83` reads Harpia source files to check import
  boundaries; this is read-only inspection of code under test.
- `tests/test_install_onboarding.py:247-265,289-324,355-362`: the cited
  `/tmp/harpia-onboarding-test` values and `Path.cwd()` are request data for
  `_onboard`/`coordinate_onboarding`, with fake gateway/runner/venv collaborators.
  The tests do not invoke `Installer.install()` or materialize those managed
  roots; the onboarding path inspected is decision/prompt coordination only.
- `tests/test_install_lifecycle_stage1_stage2.py:268-277`: the launcher smoke
  test obtains `purelib` through `sysconfig.get_paths()` to construct
  `PYTHONPATH`; this is a read-only interpreter path lookup. Its subprocess
  HOME/XDG values and launcher are fixture-owned.
- In the in-scope lifecycle and MCP runtime files, every `Installer.install()`
  call now runs with fixture-owned HOME and applicable XDG paths. Other
  `/tmp/...` path literals in those tests are serialized values or non-mutated
  test data, not existing local files used as fixtures.
- No additional write-capable access outside the permitted files was found in
  this audit. No attempt was made to read or mutate real user files during
  tests; external config/artifact hashes were only used to verify unchanged
  state.

All task-declared checks are green after the corrective implementation.

### C1 direct-correction verification

Under the operator's explicit no-cycle instruction, the architect ran:

```sh
uv run pytest -q -p no:cacheprovider --basetemp=/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-c1-final/pytest-full
```

with HOME, XDG paths, TMPDIR, Python bytecode, uv cache/environment, and
pytest basetemp directed into the unique sandbox
`/tmp/opencode/HARPIA-HERMETIC-TEST-ISOLATION-001-c1-final`. The command exited
0 with **468 passed in 89.52s**. `git diff --check` also exited 0, and
before/after SHA-256 snapshots confirmed no change to the real OpenCode/Harpia
configuration or pre-existing build artifacts. No additional implementer,
reviewer, optional gate, or context-reviewer was launched for C1, as explicitly
authorized by the operator.

### Independent reviews and gates

- `reviewer`: no findings. Independently reran 40 focused and 468 full-suite
  tests, Ruff, mypy (81 source files), and `git diff --check`; all passed in an
  isolated sandbox. It did not independently hash real user config/build
  artifacts.
- `qa-engineer`: no applicable findings. Independently reran the same
  task-declared checks; all passed. It did not access real user config; unchanged
  external-state hashes remain architect evidence.
- `mcp-specialist`: no findings. Independently ran the MCP/runtime, MCP server,
  and harness-adapter focused group; 51 passed. It confirmed no MCP/protocol
  implementation change.
- `reviewer-2`: reported two Low observations and one Informational bookkeeping
  observation. It independently reran 40 focused and 468 full-suite tests,
  Ruff, mypy (81 source files), and `git diff --check`; all passed in a fresh
  sandbox. It independently hashed 10 OpenCode config files, the user-local
  launchers, and existing build/egg-info artifacts; all were unchanged.
- Reports were launched independently and initial reports remained isolated.
  Model-family identities are unknown; no cross-family diversity claim is
  made.

## Deviation report and operator disposition

Status: promoted. The operator explicitly
authorized the architect to resolve C1 directly, skip a new implementer,
reviewer, and optional-gate cycle, run the suite, and promote if verification
passes. C2 remains an accepted non-blocking observation and was not changed.

### Low

#### C1 — Audit omits the in-process install `--apply` test

- **Source:** `reviewer-2` independent review.
- **File and line:** `.harpia/tasks/current.md:291-297`;
  `tests/test_install_script.py:107-160`, apply invocation at line 153.
- **Violated criterion:** Acceptance criterion 2's complete classification of
  audited entrypoints and evidence.
- **Evidence:** The audit says the `tests/test_install_script.py` subprocess
  wrapper invokes no `--apply`, which is true for `run_script()`. The same file
  separately calls `installer_module.main(["--apply", ...])`. This call is
  isolated by replacing the production installer with `FakeInstaller`, patching
  `managed_installation_path` to `tmp_path`, and using `file_logging=False`
  inside `installer.main`.
- **Cause:** The audit classified the subprocess helper's modes but did not
  separately identify this in-process CLI entrypoint call.
- **Impact:** The behavior is contained, but the audit is incomplete at the
  file/invocation level and a later maintainer could mistake the apply call for
  an unexamined path.
- **Potential solution:** Append a precise audit line documenting the fake
  installer, patched managed root, and disabled file logging.
- **Disposition:** Resolved by the architect under the operator's explicit
  instruction on 2026-12-05 to add the missing audit line without calling the
  implementer, reviewers, or optional gates. This was documentation-only; no
  test or application behavior changed.

#### C2 — Skill rule has wording ambiguity against the operator's absolute ban

- **Source:** `reviewer-2` independent review.
- **File and line:** The “Mandatory simulation-only test boundary” sections in
  all five permitted skill files, e.g.
  `libraries/skills/testing-strategy/SKILL.md:14-23`.
- **Violated criterion:** Acceptance criterion 5 requires normative,
  unambiguous wording; the operator explicitly prohibited testing against real
  local files/state.
- **Evidence:** The wording prohibits real files as fixtures, targets, or
  expected “mutable state.” The qualifier could be read to allow reading live
  user/project state as an immutable expected-state oracle. “Arbitrary
  repository files” could also be misread to prohibit legitimate fixture files
  committed to and owned by the test suite.
- **Cause:** The wording used “expected mutable state” rather than the broader
  “expected state or test data” and did not explicitly distinguish committed,
  test-owned fixture files from real local state.
- **Impact:** A future test could use real local state as a read-only oracle
  while claiming compliance, or an overbroad interpretation could forbid
  legitimate test-owned fixture data.
- **Potential solution:** Replace “expected mutable state” with “expected state
  or test data”; explicitly permit committed fixtures owned by the test suite
  while continuing to prohibit developer/user/local-project state.
- **Disposition:** Accepted as a non-blocking residual by the operator's
  decision to correct only C1 directly in this step. C2 was not changed; its
  separate text-only skill correction remains a future operator-authorized
  action.

### Informational

#### C3 — Task bookkeeping and archive inclusion

- **Source:** `reviewer-2` independent review.
- **File and line:** `.harpia/tasks/current.md:23-28,44-49`;
  `.harpia/tasks/past/2026-12-05-HARPIA-HERMETIC-TEST-ISOLATION-001.md`.
- **Violated criterion:** None; task-record consistency and future integration
  bookkeeping.
- **Evidence:** The signed front matter uses lower-case
  `operator-test-simulation-rule`, while the lifecycle event spells the same
  finding in upper-case. The origin archive is a new untracked file and
  `.harpia/tasks/current.md` is gitignored.
- **Cause:** The signed header normalizes the finding identifier, while the
  manually authored lifecycle event retains the uppercase display ID; the
  archive is newly created by the corrective cycle.
- **Impact:** Cosmetic metadata inconsistency. If a later commit is requested,
  the untracked archive will not be included by `git commit -a` alone.
- **Potential solution:** Normalize the identifier spelling in active task
  metadata; ensure the archive is explicitly included if the operator
  authorizes a commit.
- **Disposition:** Informational; no commit or staging was requested.
