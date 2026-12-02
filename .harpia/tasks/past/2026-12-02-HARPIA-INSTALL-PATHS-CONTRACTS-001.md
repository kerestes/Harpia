---
signature_version: 2
task_id: HARPIA-INSTALL-PATHS-CONTRACTS-001
kind: standard
status: promoted
date: '2026-12-02'
module: install
objective: Move managed installation path helpers to a neutral configuration-path
  module and centralize shared installer contracts and pure validation without changing
  behavior.
scope_summary: Decouple config and engine from install.flow; retain dependency-light
  bootstrap and compatible public imports.
keywords:
- bootstrap
- configuration
- contracts
- installer
- paths
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implementation, verification, independent reviews, and final
  context handoff completed; operator approved promotion.
verification_summary: Focused 94 tests and full 276 tests passed; Ruff, mypy,
  import-boundary, diff checks, and context review passed.
source_path: .harpia/tasks/future/012-installer-paths-and-contracts.md
---

# Task: Decouple installer paths and shared contracts

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: `ok. então pode seguir com o ciclo canonico` (2026-12-02)
- Origin task: none
- Replacement task: none

## Objective

Move managed-installation and virtual-environment path ownership out of
`install.flow`, and establish one canonical home for shared installer/Ollaya
types and pure validation. Preserve installation behavior, dependency-light
bootstrap, and existing imports used by Harpia.

## Context and approved decisions

- The operator approved the five-step installer refactoring plan and authorized
  this first canonical task.
- The operator selected `qa-engineer` and `security-reviewer` as optional gates
  for this task.
- Existing consumers in `config.project_origin`,
  `engine.use_cases.initialize_project`, the installer, CLI, continuation state,
  and uninstaller use path helpers or contracts from `install.flow`.
- The host bootstrap must remain usable without managed dependencies.
  `platformdirs` is currently imported lazily, with a fallback based on
  `XDG_CONFIG_HOME` or `~/.config/harpia`.
- The current decision to keep all installer validation in `install.flow` is
  superseded, for this bounded refactor, by the operator-approved plan to move
  reusable contracts and pure validation to `install.contracts`. `flow.py`
  remains responsible for planning behavior and flow-specific handling.
- Keep current endpoint, model, harness, authorization, platform, install,
  uninstall, and filesystem behavior. Do not remove `install/manifest.py`.

## Scope and non-goals

### Included

- Add `src/harpia/config/paths.py` as the canonical owner of
  `managed_installation_path()` and `virtual_environment_path()`.
- Preserve the canonical path calculation, including lazy `platformdirs`
  loading and the current fallback semantics.
- Add `src/harpia/install/contracts.py` as the canonical owner of shared
  endpoint/model/harness data types, relevant protocol/constants, and pure
  validation used by installation, continuation, CLI, and flow code.
- Keep planning-specific errors and orchestration in `flow.py` unless they
  must move to support the shared contract boundary.
- Update direct production imports to use the new owners. Keep current imports
  via `harpia.install.flow`, `harpia.install`, and existing test seams working
  through compatibility re-exports where needed.
- Add focused tests for canonical/fallback paths, import isolation, shared
  contract purity, and compatibility imports.

### Excluded

- Any change to Ollaya endpoint selection, onboarding prompts, network calls,
  model selection/download, or readiness semantics.
- Any change to `install.sh --dry-run` behavior or its network-free contract.
- Changes to staging, promotion, rollback, continuation protocol, MCP
  registration, uninstallation policy, or path-safety guarantees.
- Changes to supported platforms, package dependencies, configuration schema,
  or global/project configuration behavior.
- Removal or archival of `install/manifest.py`.
- Changes to unrelated engine, adapter, catalog, permission, or scaffolding
  modules.

## Permitted files

- `src/harpia/install/flow.py`
- `src/harpia/install/__init__.py`
- New `src/harpia/install/contracts.py`
- New `src/harpia/config/paths.py`
- `src/harpia/install/installer.py`
- `src/harpia/install/uninstaller.py`
- `src/harpia/install/cli.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/config/project_origin.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- New `tests/test_install_paths.py`
- `tests/test_install_flow.py`
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_script.py`
- `tests/test_install_onboarding.py`
- `tests/test_install_real.py`
- `tests/test_project_origin.py`
- `tests/test_init.py`
- `tests/test_project_registry.py`
- `tests/test_cli.py`
- `tests/test_uninstaller.py`
- `tests/test_uninstall_script.py`
- `tests/test_mcp_runtime_corrections.py`

Do not modify `.harpia/tasks/future/**`, `install/manifest.py`, shell scripts,
`pyproject.toml`, or context files in this implementation task. The final
context reviewer may update only `.harpia/context/**` if verified facts require
it.

## Acceptance criteria

- [ ] `config` and `engine` no longer import `harpia.install.flow`.
- [ ] `managed_installation_path()` returns the same canonical path as before,
      with `platformdirs` available and unavailable.
- [ ] `virtual_environment_path()` remains the canonical managed root plus
      `.venv`.
- [ ] Importing and using the path helper does not eagerly require
      `platformdirs`; the dependency-light host bootstrap test remains green.
- [ ] Shared endpoint/model/harness types and validators have one canonical
      implementation in `install.contracts`; parsing/validation makes no HTTP
      or filesystem calls.
- [ ] `flow.py` continues to provide `InstallerFlow` and preserves supported
      imports of relocated symbols through compatibility re-exports.
- [ ] `harpia.install` keeps its existing public exports.
- [ ] Existing installer, CLI, continuation, initialization, project-origin,
      and uninstall behavior remains unchanged.
- [ ] No changes are made to Ollaya behavior, dry-run behavior, lifecycle
      ordering, or manifest handling.

## Verification

Run exactly:

```bash
uv run pytest tests/test_install_paths.py tests/test_install_flow.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_script.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_project_origin.py tests/test_init.py tests/test_project_registry.py tests/test_cli.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
if grep -R -nE 'from harpia\.install\.flow import managed_installation_path|from harpia\.install import flow' src/harpia/config src/harpia/engine; then exit 1; fi
git diff --check
```

Tests must not contact live Ollaya, execute the official Ollaya installer,
download models, install host packages, start services, or modify user/system
configuration.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports must
  remain isolated.
- Optional gates selected by the operator: `qa-engineer`, `security-reviewer`
- Optional gates declined by the operator: none
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and reviews, before
  promotion.
- Model-family diversity: report only if model identities are available; do not
  claim cross-family diversity without evidence.

## Worktree plan

Not parallelized. Path and contract ownership plus their consumers and tests
overlap; one implementer owns the whitelist in this worktree.

## Risks and open decisions

- Path lookup must retain lazy dependency behavior and exact fallback semantics.
- Compatibility re-exports must avoid creating circular imports.
- Existing monkeypatch seams in initialization and CLI tests must remain usable.
- No open operator decision remains for this scope.

## Completion evidence

Architect verification after implementation:

- `uv run pytest tests/test_install_paths.py tests/test_install_flow.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_script.py tests/test_install_onboarding.py tests/test_install_real.py tests/test_project_origin.py tests/test_init.py tests/test_project_registry.py tests/test_cli.py tests/test_uninstaller.py tests/test_uninstall_script.py tests/test_mcp_runtime_corrections.py`
  — exit 0; 94 passed.
- `uv run pytest` — exit 0; 276 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues in 72 source files.
- `if grep -R -nE 'from harpia\.install\.flow import managed_installation_path|from harpia\.install import flow' src/harpia/config src/harpia/engine; then exit 1; fi`
  — exit 0; no matches.
- `git diff --check` — exit 0.

No live Ollaya calls, official installer execution, model downloads, host
package installation, services, or user/system configuration changes were
performed. No warnings were reported by these commands.

All four independent review reports were received. Reviewer 1 reported no
findings. Reviewer 2 independently reran focused and full verification and
reported one Low and five Informational observations. QA passed with a scope
observation concerning a pre-existing future-task README change. Security
review found no new security issue and made the same scope observation.
Reviewer-family diversity is not established: reviewer-2 reported the Mimo
family; the implementer and reviewer-1 families are unknown.

The `context-reviewer` completed the final handoff on 2026-12-02. It updated
only `.harpia/context/architecture.md`, `current_state.md`, `decisions.md`, and
`modules.md`; the architect reviewed the diff and confirmed the path ownership,
contract ownership, and dependency-boundary statements match the verified
implementation. `git diff --check -- .harpia/context` exited 0. No other context
updates were warranted.

## Deviation report and operator disposition

### Low

#### HARPIA-INSTALL-LOW-001 — Flow-level path monkeypatch seam no longer controls the venv path

- **Source:** `reviewer-2`, R2-001.
- **File and line:** `src/harpia/install/flow.py:16-21,141`;
  `src/harpia/config/paths.py:29-32`.
- **Violated criterion:** Current imports and existing test seams remain usable
  through compatibility re-exports (`current.md`, lines 82-84, 189-191).
- **Evidence:** `flow.virtual_environment_path` now reexports the function from
  `config.paths`; its call to `managed_installation_path()` resolves in
  `config.paths` globals. Previously, patching
  `harpia.install.flow.managed_installation_path` influenced the venv path
  returned by `InstallerFlow.plan()`. In-repository initialization and CLI
  monkeypatch seams remain intact; no production behavior difference was
  observed.
- **Cause:** Function relocation preserves the import name but changes which
  module global the function resolves.
- **Impact:** External tests or callers that patch the old flow-level helper
  may no longer control `virtual_environment_path()`.
- **Potential solution:** Either accept this narrow test-seam change and direct
  callers to patch `harpia.config.paths.managed_installation_path`, or retain a
  small compatibility wrapper in `flow.py` that resolves the flow-level name.
- **Disposition:** Rejected by the operator on 2026-12-02: Harpia has no
  backward-compatibility guarantee for external monkeypatch targets. Existing
  supported imports and in-repository test seams remain available. No
  correction was applied.

### Informational

#### HARPIA-INSTALL-INFO-001 — Import-boundary verification command is narrower than its criterion

- **Source:** `reviewer-2`, R2-002.
- **File and line:** `.harpia/tasks/current.md:161`.
- **Violated criterion:** The acceptance criterion forbids `config` and `engine`
  imports of `harpia.install.flow` generally.
- **Evidence:** The declared grep checks only two import spellings and would
  miss other imports such as `import harpia.install.flow`. The dedicated
  `test_install_paths.py` scans for the module string, and the repository has
  no current violation.
- **Cause:** The shell verification expression is narrower than the acceptance
  wording and source test.
- **Impact:** A future alternate import spelling could escape this one check.
- **Potential solution:** Broaden the task verification grep to search for
  `harpia\.install\.flow` across `src/harpia/config` and
  `src/harpia/engine`.
- **Disposition:** Accepted as a non-blocking verification improvement; no
  current contract violation or code correction required.

#### HARPIA-INSTALL-INFO-002 — Contract-purity test guards only one network entry point

- **Source:** `qa-engineer` coverage note; `reviewer-2`, R2-003.
- **File and line:** `tests/test_install_paths.py:112-126`.
- **Violated criterion:** Shared parsing and validation are required to make no
  HTTP or filesystem calls.
- **Evidence:** The test makes `socket.create_connection` fail, but does not
  directly guard `open`, `os.open`, or `urllib.request.urlopen`. Reviewers
  inspected `contracts.py` and found only pure parsing/validation code with no
  I/O imports; no impurity was observed.
- **Cause:** The purity regression test instruments only one possible I/O
  entrypoint.
- **Impact:** A future accidental use of another I/O API might not be caught by
  this test.
- **Potential solution:** Extend the test to guard representative filesystem
  and HTTP entrypoints, or use another focused purity check.
- **Disposition:** Accepted as a non-blocking test-strength improvement; no
  current impurity was found.

#### HARPIA-INSTALL-INFO-003 — Pre-existing future-task README edit is outside this task

- **Source:** `qa-engineer` scope finding; `security-reviewer` scope note;
  `reviewer-2`, R2-004.
- **File and line:** `.harpia/tasks/future/README.md` (pre-existing 39-line
  addition; not part of the implementation whitelist).
- **Violated criterion:** The active implementation task excludes changes under
  `.harpia/tasks/future/**` (`current.md`, lines 127-129).
- **Evidence:** This README modification predates Task 012 and records the
  operator-authorized future-task planning request. The implementer was
  instructed not to modify it and left it untouched.
- **Cause:** The planning change remains in the same working tree as the
  implementation diff.
- **Impact:** Review tooling sees an unrelated out-of-scope change in the
  overall working tree; no application behavior or Task 012 implementation is
  affected.
- **Potential solution:** Keep the planning change separately attributed to the
  earlier governance-only authorization; do not revert or fold it into Task 012
  without operator direction.
- **Disposition:** Rejected as a Task 012 implementation deviation because it
  predates the task and is covered by separate operator authorization. It
  remains an out-of-scope working-tree observation and is not included in the
  implementation result.

#### HARPIA-INSTALL-INFO-004 — Relocated classes expose a new defining module

- **Source:** `reviewer-2`, R2-005.
- **File and line:** `src/harpia/install/contracts.py:19-33`;
  `src/harpia/install/__init__.py:41-46`.
- **Violated criterion:** None. The task requires import compatibility, which
  remains covered by identity tests and unchanged `__all__`.
- **Evidence:** Relocated error classes now report
  `__module__ == "harpia.install.contracts"`. Some planning names are lazily
  resolved through `__getattr__`; `dir(harpia.install)` may omit them.
- **Cause:** Shared contract ownership moved to the new module and selected
  package exports use lazy loading.
- **Impact:** Only introspection of class module names or `dir()` output may
  differ; imported names and tested object identities remain available.
- **Potential solution:** No change required for this task; an explicit
  `__dir__` could be considered if package introspection becomes a supported
  contract.
- **Disposition:** Accepted informational observation; no change requested.

#### HARPIA-INSTALL-INFO-005 — Similar `paths` module names may need clarification

- **Source:** `reviewer-2`, R2-006.
- **File and line:** `src/harpia/install/paths.py` and
  `src/harpia/config/paths.py`.
- **Violated criterion:** None; their module namespaces and responsibilities
  are distinct.
- **Evidence:** `install.paths` owns launcher paths/content while
  `config.paths` owns the managed installation and venv paths. Imports are
  unambiguous and checks pass.
- **Cause:** Both focused modules use the generic name `paths` within their
  respective packages.
- **Impact:** Minor contributor discoverability cost only.
- **Potential solution:** Keep the names as scoped modules; optionally add a
  short cross-reference if maintainers find it useful.
- **Disposition:** Accepted informational observation; no change requested.

## Operator disposition

On 2026-12-02, the operator approved promotion and explicitly rejected
`HARPIA-INSTALL-LOW-001` because Harpia has no backward-compatibility contract
for external monkeypatch targets. The informational observations are accepted
as non-blocking. The pre-existing future-task README change remains separately
attributed to its earlier governance-only authorization and is not included in
this implementation task. No corrective cycle was requested. Final context
handoff and architect review are complete; the task is promoted.
