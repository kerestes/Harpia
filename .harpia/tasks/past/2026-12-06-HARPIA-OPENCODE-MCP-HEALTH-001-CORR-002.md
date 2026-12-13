---
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-06'
module: install.staging-managed-environment
objective: Prevent checkout PYTHONPATH leakage from masking missing Harpia wheel installation.
scope_summary: Isolate managed subprocesses, preserve dated OpenCode registration,
  and complete regression verification.
keywords:
- installer
- managed-environment
- opencode
- pythonpath
- wheel
origin_task: .harpia/tasks/past/2026-12-05-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-opencode-mcp-health-001-corr-002-high-001
- harpia-opencode-mcp-health-001-corr-002-medium-001
result_summary: Managed subprocess environment isolation corrected; package-origin
  diagnostics added; OpenCode compatibility and dated protocol behavior preserved;
  reviewed residuals accepted and retired health-check cleanup recorded as backlog.
verification_summary: 595 tests passed; focused suites passed; Ruff, Mypy, and git
  diff --check passed; context handoff completed and reviewed.
source_path: .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md
---
# Task: Correct managed interpreter environment isolation

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002
kind: corrective
status: promoted
date: 2026-12-06
module: install.staging-managed-environment
objective: Prevent checkout PYTHONPATH leakage from masking missing Harpia wheel installation.
scope_summary: Isolate managed subprocesses, preserve dated OpenCode registration, and complete regression verification.
keywords:
  - pythonpath
  - managed-environment
  - wheel
  - installer
  - opencode
origin_task: .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md
replacement_task: null
accepted_findings:
  - HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002-HIGH-001
  - HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002-MEDIUM-001
result_summary: Managed subprocess environment isolation corrected; package-origin diagnostics added; OpenCode compatibility and dated protocol behavior preserved; reviewed residuals accepted and retired health-check cleanup recorded as backlog.
verification_summary: 595 tests passed; focused suites passed; Ruff, Mypy, and git diff --check passed; context handoff completed and reviewed.
source_path: .harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002.md
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorization
    date: 2026-12-06
    summary: Operator authorized architect-authored regression tests and a new corrective cycle after the direct real-install diagnosis.
  - type: operator_process_override
    date: 2026-12-06
    summary: The architect directly added temporary package checkpoints and regression tests before delegating the correction cycle; implementation-agent work and review remained separate.
  - type: scope_clarification
    date: 2026-12-06
    summary: The correction whitelist was expanded to include the existing runtime-correction fixture because its fake OpenCode executable does not satisfy the approved compatibility gate, preventing the declared continuation-cleanup test from reaching its assertion.
  - type: operator_review_disposition
    date: 2026-12-06
    summary: The operator rejected the stale-migration finding because no old records or migration flow exist, accepted the concurrency observation as inapplicable to the installation scenario, and stated that no review finding warrants a corrective cycle. Unused health-check residue was deferred for explicit cleanup and retesting.
  - type: operator_promotion_authorization
    date: 2026-12-06
    summary: The operator authorized backlog registration for the potentially dead installer health-check code and promotion of this completed corrective task with the reviewed residual findings accepted.
  - type: context_handoff
    date: 2026-12-06
    summary: context-reviewer updated current_state.md, architecture.md, modules.md, and decisions.md from the final implementation, verification, review, operator dispositions, and backlog evidence; the architect reviewed the context diff and found it consistent.
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: `create regression tests and launch the correction cycle`
- Origin task: `.harpia/tasks/past/2026-12-06-HARPIA-OPENCODE-MCP-HEALTH-001-CORR-001.md`
- Replacement task: none
- Promotion: authorized after context-reviewer handoff

## Objective

Ensure every managed-interpreter package command and continuation runs without
the checkout's `PYTHONPATH` or `PYTHONHOME` overrides. The installer must
validate that `harpia` resolves from the managed virtual environment rather
than the source checkout, so a missing wheel installation cannot pass an import
smoke test and become an OpenCode registration.

The approved OpenCode compatibility gate and explicit
`protocol: 2026-07-28` registration remain in force. No MCP connection or
launcher health test is added.

## Context and approved decisions

- The previous task is archived at the origin path above without rewritten
  history.
- The direct real-install checkpoint printed the checkout path
  `Harpia_Launch/src/harpia/__init__.py` at every managed checkpoint.
- `install.sh` exports `PYTHONPATH=<checkout>/src`; managed child commands used
  `env=None` and inherited it.
- The promoted managed venv had FastMCP dependencies but no `harpia` package.
- A clean wheel/venv probe showed the wheel itself contains and installs the
  Harpia package.
- The operator completed a real uninstall before the next installation probe.

## Accepted findings

### HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002-HIGH-001

The managed installer inherited the source checkout's `PYTHONPATH`, allowing
the managed import smoke test and continuation to import source files while
the managed venv lacked the installed Harpia distribution. The installer could
therefore register a launcher that later failed with
`ModuleNotFoundError: No module named 'harpia'`.

### HARPIA-OPENCODE-MCP-HEALTH-001-CORR-002-MEDIUM-001

The new dated-protocol implementation pass still has failing declared tests,
including fixture runners that do not accept the existing `env` protocol and
OpenCode registration tests that expose incomplete postcondition/migration
behavior. All declared verification commands must pass before review launch.

## Included behavior

- Continue isolating managed subprocesses from checkout import overrides.
- Keep `PYTHONNOUSERSITE=1` for managed commands.
- Keep bounded package-presence checkpoints during this direct debugging pass.
- Treat a source-checkout package path as not present in the managed venv.
- Add and preserve regression coverage for environment sanitization and
  package-origin classification.
- Correct only the test fixtures and bounded dated-protocol postcondition or
  migration behavior required to make the approved contract pass.
- Preserve the OpenCode version gate, explicit dated protocol, rollback, path
  safety, and no-connection-test strategy.

## Explicit non-goals

- Do not launch the MCP server as a health test.
- Do not call `opencode api mcp.list`.
- Do not switch Harpia back to legacy protocol.
- Do not modify the OpenCode executable or query the network.
- Do not change Ollaya onboarding, Codex, Claude Code, or unrelated installer
  behavior.
- Do not remove the package checkpoints until the operator approves a later
  cleanup task.

## Permitted files

- `src/harpia/install/staging.py`
- `src/harpia/adapters/harness/opencode.py`
- `src/harpia/install/contracts.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/continuation.py`
- `tests/test_harness_adapters.py`
  - `tests/test_install_mcp_resilience.py`
  - `tests/test_install_real.py`
  - `tests/test_install_lifecycle_stage1_stage2.py`
  - `tests/test_mcp_runtime_corrections.py`

No other application, context, agent, skill, catalog, template, or
harness-output files may be modified.

## Acceptance criteria

- [ ] Managed package commands receive an environment without `PYTHONPATH` or
      `PYTHONHOME` and with `PYTHONNOUSERSITE=1`.
- [ ] A source-checkout `harpia` path is reported as outside the managed venv.
- [ ] A wheel-installed `harpia` path under managed `site-packages` is reported
      as present.
- [ ] The managed wheel import smoke test cannot pass solely through the
      checkout source.
- [ ] Existing dated-protocol OpenCode registration behavior remains explicit
      and postcondition-validated.
- [ ] Existing rollback behavior remains covered.
- [ ] All declared verification commands pass.

## Verification

- `uv run pytest -q tests/test_harness_adapters.py`
- `uv run pytest -q tests/test_install_mcp_resilience.py`
- `uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py`
- `uv run pytest -q tests/test_mcp_runtime_corrections.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The implementer must report exact exit codes, warnings, limitations, and
changed files. Tests must use synthetic data and fixture-owned temporary
roots/HOME/XDG paths.

## Agents, reviewers, and context

- Implementer: a new `python-implementer` instance.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must
  remain isolated.
- Optional gates selected by the operator: none.
- Gate selections declined by the operator: none.
- Recommended later gate: `mcp-specialist`; not selected yet.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- The architect-authored tests and temporary diagnostics are an explicit
  operator override. The skipped implementer stage applies only to those
  preliminary test/debug edits; the new correction implementation itself uses
  the delegated implementer.

## Worktree plan

Not parallelized. The implementer owns the whitelist in this task.

## Risks and open decisions

- The direct real-install run proved the import-path masking mechanism, but a
  clean lifecycle run after the environment sanitization still must be
  performed.
- The compatibility-gate fixture in
  `tests/test_mcp_runtime_corrections.py` must advertise the supported
  OpenCode version so its continuation-failure assertion exercises cleanup
  rather than failing during prerequisite validation.
- Package checkpoints are temporary diagnostic output and may be removed only
  by a later explicit operator decision.
- Successful installation without MCP health verification remains limited
  evidence; it does not prove a later OpenCode connection.

## Completion evidence

Pre-cycle architect evidence:

- Direct real install before sanitization: exit 0, but checkpoints resolved
  `harpia` from the checkout source.
- `printf 'y\n' | ./uninstall.sh --apply`: exit 0; managed root, user-local
  launchers, and reserved registration removed.
- Architect-authored regression tests were added for environment cleanup,
  package-command environment propagation, and package-origin checkpoint
  classification.
- Focused resilience verification after test additions: exit 1 because the
  existing task still has dated-protocol expectation failures and fixture
  runners requiring correction; the new regression tests themselves passed.
- Reviewers completed independent read-only reviews; no optional gate was
  selected.
- The context-reviewer updated only `.harpia/context/**`; the architect reviewed
  its diff. No real installation, MCP launch, network query, or commit/push was
  performed.

## Deviation report and operator disposition

The origin task's blocked verification is preserved in its archive. Fresh
verification completed before review:

```text
uv run pytest -q tests/test_harness_adapters.py
30 passed
uv run pytest -q tests/test_install_mcp_resilience.py
80 passed
uv run pytest -q tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py
34 passed
uv run pytest -q tests/test_mcp_runtime_corrections.py
15 passed
uv run pytest
595 passed
uv run ruff check .
All checks passed
uv run mypy
Success: no issues found in 77 source files
git diff --check
exit 0
```

Independent review reports were completed by `reviewer` and `reviewer-2`.
Cross-family diversity is not claimed for `reviewer`; `reviewer-2` disclosed
the `mimo` family, while the implementer and first reviewer families were
unknown.

The operator rejected the duplicated stale-migration finding
`R1-MED-001`/`F-01` as out of scope and factually inapplicable: the operator
states that no old records exist and no migration occurs. It must not be
treated as a promotion blocker or a request for corrective work.

The remaining review observations requiring operator disposition are:

- `F-02` — Medium: already-matching registration discards a follow-up
  postcondition-verification failure.
- `F-03` — Medium: the package-origin checkpoint reports source imports but
  does not itself gate the smoke test against a future top-level checkout
  package layout.
- `F-04` — Medium, inherited/out of scope: retired launcher-health code and
  related tests remain without production callers.
- `F-05` — Low: the OpenCode version gate has no explicit timeout and the
  protocol constant is unused.
- `F-06` — Low: venv bootstrap inherits the parent environment before managed
  package commands are sanitized.
- `F-07` and `F-08` — Informational: stale test names and the intentional
  guarded-write behavior for already-matching registrations.

The operator's current disposition is that no finding warrants a corrective
cycle. `F-01` is rejected because migration does not exist in the supported
scenario. `F-02` is accepted as inapplicable residual risk because concurrent
installation/configuration changes are not part of the scenario. `F-03`,
`F-05`, and `F-06` are accepted as non-actionable residual observations for
this cycle. `F-04` cleanup is deferred: the operator requested the exact
unused-code locations before removing it manually and rerunning the tests.
The deferred cleanup is recorded in
`.harpia/tasks/backlog/install-retired-health-code-P3.md`. No application files
were changed in response to this disposition.

The operator authorized promotion with these dispositions. The final
context-reviewer handoff completed successfully, and its context diff was
reviewed by the architect.
