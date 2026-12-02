---
signature_version: 2
task_id: HARPIA-INSTALL-INTEGRATION-001
kind: standard
status: promoted
date: '2026-12-02'
module: install
objective: Verify and integrate the installer module boundaries while preserving
  the distinct network-free shell dry-run and gateway-backed planning contracts.
scope_summary: Remove only superseded installer wiring, preserve approved imports
  and endpoint selection, test dry-run/planner side effects, and refresh verified
  installer context.
keywords:
- dry-run
- installer
- integration
- ollaya
- planning
- context
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Integrated and documented the installer boundaries; retained flow.py
  as the gateway-backed planner and compatibility re-export owner; accepted two
  test-coverage residuals explicitly.
verification_summary: bash -n install.sh; focused 96 passed; full suite 293 passed;
  Ruff, mypy (76 source files), and git diff --check passed. reviewer-2 reran all
  five; QA and MCP gates completed. Context handoff reviewed by architect. D-001
  and D-002 remain accepted, unresolved test-coverage residuals.
source_path: .harpia/tasks/future/016-installer-integration-and-context.md
---

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Manually author the version-2 header for this task because Harpia MCP sign_task is unavailable."
    skipped_stages:
      - sign_task
    reason: "The operator explicitly authorized the architect to write the task header directly."
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Accept test-coverage findings D-001 and D-002 without a corrective cycle; proceed to final context handoff for D-003 and promotion."
    skipped_stages:
      - corrective-cycle-for-D-001
      - corrective-cycle-for-D-002
    reason: "The operator explicitly authorized bypass of these two test-coverage corrections and directed the context reviewer to resolve D-003."
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-02 (“pode seguir com o ciclo canonico”).
- Origin task: none
- Replacement task: none
- Header override: The operator explicitly authorized the architect to write the
  task header manually because `harpia-mcp`/`sign_task` is unavailable. The
  header was not produced by the signing tool; this bypass is recorded above.

## Objective

Verify the completed installer module boundaries, keep shell dry-run behavior
distinct from gateway-backed planning, remove only superseded internal wiring,
and update factual project context to the final verified structure.

## Context and approved decisions

- The installer integration sequence tasks 012–015 are complete or accepted;
  task 015 is committed at `HEAD bf621c3`.
- `install.sh --dry-run` validates/displays inputs without contacting Ollaya and
  remains non-destructive.
- `InstallerFlow.plan()` receives an `OllayaGateway`, performs model discovery
  and typed readiness validation, and does not apply filesystem changes.
- Shared pure validators should be reused; the CLI dry-run must not contact
  external services.
- An explicitly selected alternate Ollaya endpoint is probed first; if
  unavailable, onboarding reports this and asks the user to choose another
  source rather than silently switching to localhost.
- The approved decision in `.harpia/context/decisions.md` keeps planning-specific
  orchestration and flow-specific failures in `install.flow`, which re-exports
  relocated symbols for import compatibility. `flow.py` currently owns the
  actual `InstallerFlow` implementation; it is not merely an obsolete facade.
- The context reviewer performs the final context handoff; context edits must
  reflect verified final code.
- Relevant context: `.harpia/context/index.md`,
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Check final imports and responsibilities across `installer.py`,
  `onboarding.py`, `staging.py`, `continuation.py`, finalization/registration,
  path/contracts modules, and `uninstaller.py`.
- Remove obsolete internal helpers/imports left by completed extractions only
  when the current call graph proves they are superseded; preserve established
  public imports.
- Add or update tests documenting distinct side-effect contracts for
  `install.sh --dry-run` and `InstallerFlow.plan()`.
- Preserve the approved `install.flow` planning owner and compatibility
  re-exports unless the operator makes a separate explicit decision.
- Update `.harpia/context/current_state.md`, `architecture.md`, and `modules.md`
  only where verified facts require it.

### Excluded

- Making dry-run perform live network checks.
- Changing Ollaya endpoint/source-selection behavior established by task 013.
- Removing `install/manifest.py` or its residual display/API fields.
- Fixing accepted security, OpenCode, or real-harness interoperability
  residuals outside the completed task scopes.
- Updating context from unverified assumptions or treating old test evidence as
  current.

## Permitted files

- `src/harpia/install/**`, limited to integration and obsolete internal wiring
- `install.sh`, only if integration requires it and without changing modes
- `tests/test_install_*.py`
- `tests/test_uninstall_script.py`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`

Do not modify unrelated files outside this whitelist.

## Acceptance criteria

- [x] Each installation responsibility has one clear module owner and the
      `Installer` remains the public orchestration boundary.
- [x] The selected Ollaya endpoint is explicit and is not silently overridden
      by localhost discovery.
- [x] `install.sh --dry-run` remains dependency-light, non-destructive, and
      makes no external Ollaya call.
- [ ] Gateway-backed planning retains its explicitly tested contract and shares
      pure validators without duplicating validation rules.
- [x] Public imports used by supported entrypoints/tests remain compatible or
      have an explicitly approved and tested replacement.
- [x] Full installer, uninstall, CLI, and initialization regressions pass.
- [x] Context documents describe only the verified final structure and
      behavior.

## Verification

```bash
bash -n install.sh
uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_init.py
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
- Optional gates selected by the operator: `qa-engineer`, `mcp-specialist`.
- Gate selections declined by the operator: `security-reviewer`.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Model-family diversity must be checked and disclosed if unavailable.

## Worktree plan

Serial task 5 of 5; not parallelized. Depends on tasks 012–015 and is the
integration/context handoff stage.

## Risks and open decisions

- Preserve the dry-run network-free contract while sharing validation.
- The prior approved decision resolves `flow.py` ownership: retain it as the
  planning implementation with compatibility re-exports; do not treat it as
  obsolete or retire it under this task.
- `install/manifest.py` disposition remains a separate unresolved decision.
- Do not claim real Codex/Claude Code CLI interoperability without fresh
  evidence.
- The selected `qa-engineer` and `mcp-specialist` gates may review only their
  relevant acceptance boundaries and may not broaden task scope.

## Completion evidence

Canonical development cycle authorized on 2026-12-02. The operator explicitly
overrode the unavailable `sign_task` requirement and authorized manual task
header creation. The header was authored directly; signing-tool normalization
was skipped and is not claimed as completed.

Initial repository state: clean at `HEAD bf621c3`
(`refactor(install): separate finalization and registration`); no active task
existed.

Implementation was delegated to `python-implementer`. No obsolete helper or
import was removed because the inspected call graph did not prove any superseded
wiring. `install.flow` remains the gateway-backed planner and compatibility
re-export owner; `install/manifest.py` was untouched.

Fresh architect verification on 2026-12-02:

- `bash -n install.sh` — exit 0; no output.
- `uv run pytest tests/test_install_real.py tests/test_install_onboarding.py tests/test_install_flow.py tests/test_install_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py tests/test_init.py` — exit 0; 96 passed.
- `uv run pytest` — exit 0; 293 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 76 source files.
- `git diff --check` — exit 0; no output.

The implementer initially reported one Ruff failure caused by a missing test
import, corrected it, then reran the focused tests and Ruff successfully. No
live Ollaya service or real harness CLI interoperability was tested.

## Deviation report and operator disposition

Implementation and verification are complete. All reviews and selected gates
are complete. No production-behavior defect was confirmed. Three deviations are
consolidated below; `D-001` remains a Medium test-coverage deviation, while the
Low findings are test-strength and context-accuracy issues.

### Confirmed deviations

#### Medium — HARPIA-INSTALL-INTEGRATION-001-D-001: Ineffective no-filesystem-application test

- **Source:** `reviewer-2`; corroborated by `qa-engineer` and `reviewer`.
- **File and line:** `tests/test_install_flow.py:277-280, 294-295`;
  `src/harpia/install/flow.py:16-20, 140`.
- **Criterion:** Gateway-backed planning retains its explicitly tested
  contract; included scope requires testing the distinct side-effect contract
  of `InstallerFlow.plan()`.
- **Evidence:** `flow.py` imports `virtual_environment_path` directly into its
  module namespace. The test monkeypatches
  `harpia.config.paths.virtual_environment_path`, not
  `harpia.install.flow.virtual_environment_path`; therefore the plan does not
  use the test's `tmp_path`, and `assert not (tmp_path / ".venv").exists()`
  checks a path the planner did not calculate. The selected-endpoint/gateway
  assertions and `filesystem_effects == ()` assertion still pass.
- **Cause:** The monkeypatch targets the defining module after the consumer
  imported the function by value.
- **Impact:** The test does not protect against a future filesystem write by
  `InstallerFlow.plan()` to its actual planned location. Reviewers found no
  such write in current code; this is a test defect, not evidence of a current
  behavior defect.
- **Potential solution:** Patch `harpia.install.flow.virtual_environment_path`,
  assert `plan.virtual_environment_path` equals the temporary path, and compare
  filesystem state before and after planning.
- **Disposition:** The operator accepted this residual on 2026-12-02 and
  bypassed a corrective cycle. It remains unresolved as a test-coverage
  residual; the operator did not describe it as corrected.

#### Low — HARPIA-INSTALL-INTEGRATION-001-D-002: Dry-run test does not guard in-process network transports

- **Source:** `reviewer`, `qa-engineer`, and `reviewer-2` (duplicate
  observations consolidated).
- **File and line:** `tests/test_install_script.py:86-108`;
  `src/harpia/install/cli.py:47-122`.
- **Criterion:** `install.sh --dry-run` makes no external Ollaya call.
- **Evidence:** The new test traps `curl` and `ollaya` executables in `PATH`.
  It does not detect Python-level HTTP calls such as `urllib.request` or
  `httpx`. Reviewers inspected the current CLI path and found it has no gateway
  or HTTP client call; no current network behavior defect was confirmed.
- **Cause:** The test detects selected subprocesses, not all network routes.
- **Impact:** A future refactor that adds an in-process network call could
  violate the contract while this test still passes.
- **Potential solution:** Add a deterministic network-denial/HTTP-call guard to
  the dry-run test, or otherwise assert that its runtime path cannot construct
  or invoke an Ollaya gateway.
- **Disposition:** The operator accepted this Low test-strength residual on
  2026-12-02 and bypassed a corrective cycle; no current behavior defect was
  identified.

#### Low — HARPIA-INSTALL-INTEGRATION-001-D-003: Stale architecture wording conflates the two planning paths

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/context/architecture.md:423-425`;
  updated distinction at `.harpia/context/architecture.md:227-231`.
- **Criterion:** Context documents describe only verified structure and
  behavior, including the distinction between shell dry-run and
  gateway-backed planning.
- **Evidence:** One architecture section now correctly distinguishes
  network-free `install.sh --dry-run` from injected-gateway
  `InstallerFlow.plan()`. A later target-responsibilities bullet still says
  `install.flow` owns “side-effect-free dry-run planning,” which mislabels
  gateway-backed discovery/readiness as the shell dry-run.
- **Cause:** The context edit updated one occurrence but left a second
  description unchanged.
- **Impact:** Readers may incorrectly conclude that `install.flow` is
  network-free, or conflate its contract with the shell CLI.
- **Potential solution:** Reword the target-responsibilities bullet to say
  `install.flow` owns injected-gateway discovery/readiness planning with no
  filesystem application, and retain the separate shell dry-run description.
- **Disposition:** Resolved as a documentation deviation: the context reviewer
  updated `.harpia/context/architecture.md:423-428` to describe the two paths
  accurately, and the architect reviewed the diff and ran `git diff --check`.

### Other review dispositions

- **No confirmed production-behavior defects.** Reviewer, reviewer-2, and
  `qa-engineer` found the current endpoint-selection, import compatibility,
  module ownership, and behavior contracts consistent with the task.
- **MCP gate:** `mcp-specialist` reported no findings; its focused 37-test run,
  `bash -n install.sh`, and `git diff --check` passed.
- **Verification:** The architect ran all declared checks successfully.
  `reviewer-2` independently reran the five task checks with matching results;
  QA ran 22 focused tests, the full 293-test suite, Ruff, mypy,
  `bash -n install.sh`, and `git diff --check`. Reviewer-1 did not rerun
  suites; it independently checked `git diff --check`.
- **Model-family disclosure:** `reviewer-2` reported Mimo family. The
  implementer and reviewer-1 families are unknown; cross-family diversity is
  not claimed.
- **Rejected/out-of-scope:** No proof established that obsolete internal
  wiring remained, so removing none is not a deviation. `install/manifest.py`
  remains explicitly outside scope. No live Ollaya service or real harness CLI
  interoperability was tested; this remains an environment limitation, not a
  passed check. Reviewer-2 also noted legacy “dry-run” wording in
  `InstallerFlow` action strings as an out-of-scope observation.
- **Header override:** The manual header creation and skipped `sign_task`
  normalization were explicitly authorized and recorded as an operator-bypass
  lifecycle event; no signature-tool validation is claimed.

### Final context handoff

The context reviewer completed its final handoff on 2026-12-02, editing only
`.harpia/context/architecture.md`. The stale target-responsibilities wording
now distinguishes injected-gateway discovery/readiness planning (without
filesystem application) from the shell's network-free dry-run input-validation
and presentation path. The architect inspected the exact diff and ran
`git diff --check` successfully. The context reviewer could not independently
run shell verification; no application or test files changed in this handoff.

### Operator disposition

On 2026-12-02, the operator approved proceeding with promotion while accepting
the two test-coverage residuals D-001 and D-002 and explicitly bypassing their
corrective cycles. The operator directed `context-reviewer` to resolve D-003;
the context handoff completed and the architect reviewed its diff. This is
approval with accepted residuals, not a corrective cycle. Promotion approved
on 2026-12-02; D-001 and D-002 remain unresolved coverage residuals.
