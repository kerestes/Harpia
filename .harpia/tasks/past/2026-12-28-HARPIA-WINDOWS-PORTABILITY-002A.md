---
signature_version: 2
task_id: HARPIA-WINDOWS-PORTABILITY-002A
kind: standard
status: promoted
date: '2026-12-28'
module: platform paths
objective: Establish a path interface with a Linux implementation and migrate approved
  consumers while preserving existing Linux behavior.
scope_summary: Centralize managed, durable, interpreter and launcher path selection
  with dependency-light bootstrap and explicit roots; do not implement Windows or
  redesign filesystem operations.
keywords:
- bootstrap
- linux
- paths
- platform
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Operator directed promotion of Linux path interface and approved consumer
  migration with Low QA-PATHS-001 accepted as uncorrected; independent reviewer pair
  skipped; security and filesystem gates reported no findings without persisted batches.
verification_summary: 'Architect complete suite passed after correction: 2286 passed,
  2 FastMCP deprecation warnings; previous suite failed with one test. QA submitted
  one Low finding. Standalone advisory required human review with finding_malformed.
  Final context handoff validated; Windows behavior unimplemented and unverified.'
source_path: .harpia/tasks/future/windows-portability/002a-path-interface-linux.md
---

## Objective
Establish a small path-resolution interface and a Linux implementation, and route the approved active consumers through it while preserving observable Linux behavior.

## Plan objectives
- OBJ-001: Implement a dependency-light path interface and Linux implementation supporting explicit active, staging, prior, and candidate roots.
- OBJ-002: Migrate approved Linux path producers and consumers while preserving lifecycle behavior, durable data separation, compatibility and bootstrap.

## Approved decisions and scope
The operator approved the 002A plan and explicitly launched the canonical cycle. Use interfaces grounded in actual consumers, not a generic filesystem wrapper. Resolve managed and durable roots, configuration, secrets and coordination index, venv interpreters, managed and external launchers. Preserve the existing public path functions and compatibility reexports. Existing platformdirs behavior remains authoritative when available; retain dependency-light Linux XDG and home fallbacks. A new platform-implementation selector should fail explicitly for an unimplemented platform, without silently taking away existing non-Linux behavior of legacy public functions. Preserve current Linux temporary-workspace behavior and leave portable workspace policy to a later task. The context file was modified during the operator-directed planning replan before this task; do not overwrite or treat that preexisting change as implementation work.

## Non-goals
No Windows implementation or Windows-support claim, no changes to launcher content, ownership semantics, safety checks, symlink policy, permission roots, temporary workspace policy, shell bootstrap or lifecycle/recovery behavior. No generic filesystem read/write abstraction, credentials backend changes, or refactor of legacy manifest/managed session. Do not remove platformdirs compatibility, silently change non-Linux legacy behavior, or change lifecycle ordering.

## Permitted files
Application: `src/harpia/config/paths.py`, `src/harpia/config/global_config.py`, new `src/harpia/config/platform_paths.py` if needed, `src/harpia/install/paths.py`, `src/harpia/install/cli.py`, `src/harpia/install/installer.py`, `src/harpia/install/staging.py`, `src/harpia/install/continuation.py`, `src/harpia/install/finalization.py`, `src/harpia/install/registration.py`, `src/harpia/install/updater.py`, `src/harpia/install/uninstaller.py`, `src/harpia/engine/use_cases/harness_reconcile.py`.
Tests: `tests/test_install_paths.py`, new `tests/test_platform_paths.py` if needed, `tests/test_project_config.py`, `tests/test_install_script.py`, `tests/test_install_lifecycle_stage1_stage2.py`, `tests/test_mcp_runtime_corrections.py`, `tests/test_install_real.py`, `tests/test_install_update.py`, `tests/test_install_update_stable.py`, `tests/test_uninstaller.py`, `tests/test_harness_reconcile.py`. No other application or test files without operator authorization. Architect appends lifecycle evidence to this task; final context handoff has separate context-only scope.

## Acceptance criteria
- The approved consumers use the shared interface for in-scope path construction; any remaining in-scope literals are justified individually. Paths match existing Linux behavior, including distinct explicit active, staging, prior and candidate roots.
- Managed installation, global configuration and bootstrap agree; durable secrets and coordination index retain existing data domains and separation checks. Merely resolving paths does not perform filesystem writes.
- `platformdirs` availability, XDG/default fallback, lazy imports and existing function and reexport compatibility are preserved. No config or engine dependency on `install.flow` is introduced.
- The new selector clearly handles unimplemented platforms without changing legacy public non-Linux behavior; existing Linux platform guards and diagnostics stay unchanged. No Windows support is claimed.
- Creation, validation, registration, recognition, rollback and removal agree on launcher/interpreter paths; Linux launcher bytes, forwarding, conflict preservation, safety and recovery semantics are unchanged.
- The Linux temporary workspace policy is unchanged and future portable policy remains unresolved. Focused regression tests cover the affected contracts and lifecycle consumers.

## Verification
Implementer uses TDD and runs the task-focused perimeter only: `uv run pytest -q tests/test_install_paths.py tests/test_project_config.py tests/test_install_script.py tests/test_install_lifecycle_stage1_stage2.py tests/test_mcp_runtime_corrections.py tests/test_install_real.py tests/test_install_update.py tests/test_install_update_stable.py tests/test_uninstaller.py tests/test_harness_reconcile.py`; if `tests/test_platform_paths.py` is created, additionally run `uv run pytest -q tests/test_platform_paths.py`. Report commands, exit codes, test counts, skips and failures. Implementer does not run the complete suite.
Architect inspects implementation and focused evidence, calls implementation_triage, then runs the complete hard gate exactly once: `uv run pytest -q`; record exact exit, warnings and duration. If it fails, stop and follow the authorized correction procedure. Reviewers/gates do not rerun repository suites unless specifically authorized. Freeze application and tests after the passing suite; later modifications invalidate evidence.

## Implementer and reviewers
Implementer: `backend-developer`. Independent reviewers: `reviewer`, `reviewer-2`; optional gates selected through Harpia MCP from registered, project-configured and harness-available gates. Final `context-reviewer` handoff after operator disposition. Every delegate reads `AGENTS.md`, `.harpia/context/index.md`, and this complete task before acting.

## Risks and limitations
Changing paths can desynchronize creation, validation and removal; candidate and staging roots must not resolve against the active root. Do not strengthen safety claims or change existing symlink policies. Focused and complete tests can depend on package builds/network; record failures, never relabel them as passes. Native Windows behavior is out of scope and unverified.

## Lifecycle events
2026-12-28: Operator authorized the canonical 002A cycle following the approved plan. `sign_task` created the signed header for exact instance `inst_13811393e0c642e9a1f1fd8b7a3120b3`, outcome `created`; no overwrite. Historical 001 full suite failed and four failures passed on isolated reruns under the recorded prior operator override; this is not evidence that the full suite passed. No implementation or review started before gate selection.

## Gate selection
2026-12-28: `select_gates` returned `selected` for the exact instance. Available registered/project-configured/harness-exposed optional IDs submitted: system-design-reviewer, security-reviewer, mcp-protocol-reviewer, cli-reviewer, filesystem-reviewer, qa-regression-reviewer. Answers: system-design-reviewer no; security-reviewer yes; mcp-protocol-reviewer no; cli-reviewer no; filesystem-reviewer yes; qa-regression-reviewer yes; no unclear answers. Suggested: security-reviewer, filesystem-reviewer, qa-regression-reviewer. Despite the tool's `operator_confirmation_required: false`, the architect's current three-gate rule requires operator choice before delegation. Awaiting operator decision whether to launch all or select a subset; no implementer or review participant has been launched.
2026-12-28: Operator explicitly authorized all three suggested optional gates: security-reviewer, filesystem-reviewer and qa-regression-reviewer. They will be launched as read-only independent gates after implementation and the architect-owned passing full suite, not before. The backend-developer may now be delegated under this task.
2026-12-28: Delegated implementation to registered and harness-exposed `backend-developer`, session `ses_d4122ac20ffeOzaRvgx4Jk5hx7`, using harness default; no explicit model requested and no model identity attested. `list_agents` reported project instance roles as not materialized; the role is nevertheless project-configured and exposed in this harness. Implementation and focused evidence pending.

## Implementation handoff and advisory triage
2026-12-29: Implementer session `ses_d4122ac20ffeOzaRvgx4Jk5hx7` reported the scoped implementation, new `platform_paths.py` and tests, 349 focused tests passed (exit 0; 53.50s) in an isolated HOME/XDG sandbox, six additional new tests passed, targeted Ruff and `git diff --check` exit 0. No full suite or review reported. Harpia `implementation_triage` returned `assessed` using `jev-1.14.0`: OBJ-001 `partial_or_unclear`, OBJ-002 `reported_coverage`; advisory comparison of an unverified report, not implementation proof. Architect inspected the path implementation, tests and application diff; see the correction below. The context change predates implementation.

## Pre-review correction amendment — 2026-12-29
Evidence: `src/harpia/install/registration.py` still constructs `Path.home() / ".local" / "bin"` and appends the two launcher names for writes, while `_snapshot_external_launchers` uses `external_launcher_path()` and `external_mcp_launcher_path()`. The approved plan expressly requires writing, snapshots and recovery to agree through the path boundary. Matching Linux defaults alone do not prove this when the boundary is substituted or later extended.

Implement only this correction within the original task: have registration use the same external launcher path helpers for its two writes and preserve each launcher's existing module, name, prior-content, conflict and rollback behavior. Add a regression test that supplies alternate external paths through the boundary and demonstrates snapshot and write agreement without touching the actual HOME, including both launchers. Permitted correction files: `src/harpia/install/registration.py`, `tests/test_platform_paths.py`, and `tests/test_harness_reconcile.py` or `tests/test_install_real.py` if needed. Run `uv run pytest -q tests/test_platform_paths.py` and the task-declared complete focused perimeter, including any modified focused file; report exact commands, exit codes, test counts and failures. The architect must inspect the result and run the complete `uv run pytest -q` after correction before any reviews; any previous complete-suite evidence would be invalid after this change (none has been run for this task). Preserve all existing task entries; this is an append-only amendment, not a new task.
2026-12-29: Same implementer reported amendment correction in `registration.py` and `tests/test_platform_paths.py`; focused new tests 12 passed exit 0 and task perimeter 349 passed exit 0 in 66.62s with isolated HOME/XDG, Ruff and `git diff --check` exit 0. Architect inspected the amended diff and regression tests: both registration writes now call the same external path helpers used by snapshots, with synthetic success, rollback, migration and conflict cases. No post-correction complete suite has run. Native Windows and real harnesses remain unverified.

## Architect complete-suite hard gate
2026-12-29: Starting architect-owned `/usr/bin/time -p uv run pytest -q` (the declared complete suite with timing wrapper) in the repository worktree; result pending. No reviewer or optional gate may launch until it passes.
2026-12-29: Architect-owned `/usr/bin/time -p uv run pytest -q` exited 1: 2282 passed, 1 failed, 2 FastMCP deprecation warnings; pytest 2473.23s, real 2474.83s, user 2404.21s, sys 52.19s. Failure: `tests/test_coordination_index.py::test_coordination_index_path_is_under_user_data_not_managed` monkeypatches `harpia.config.paths.user_data_path` and expects `coordination_index_path()` to derive from it, but the changed function independently calls the selected implementation's data root. This is a failure, not a passed suite; progression to all reviews and gates is blocked.

## Pre-review correction amendment 2 — 2026-12-29
Evidence: the architect complete suite above failed because `coordination_index_path()` no longer respects the existing `user_data_path()` seam; inspection also shows `secret_directory_path()` no longer derives from that seam as it previously did. Preserve the existing public compatibility contract: both durable paths must derive from the existing `user_data_path()` result while keeping the agreed platform path boundary, data separation and Linux/non-Linux legacy behavior. Do not edit the existing failing test to weaken it. Add focused regression evidence for both secret and coordination paths using a substituted public `user_data_path`; preserve existing path-selection tests. Permitted correction files: `src/harpia/config/paths.py`, `src/harpia/config/platform_paths.py` if needed, and `tests/test_platform_paths.py`. Verification by implementer: `uv run pytest -q tests/test_coordination_index.py::test_coordination_index_path_is_under_user_data_not_managed tests/test_platform_paths.py`, plus the complete task-declared focused perimeter and any additional test named in it. Report exact commands, exits, counts, skips and failures. The architect will inspect and run the complete `uv run pytest -q` again before review. The previous complete-suite result failed and is invalid for any subsequently changed code; preserve that history. Do not broaden beyond the original task or modify the test suite outside the permitted files.
2026-12-29: Same implementer reported amendment 2 correction in `config/paths.py`, `config/platform_paths.py`, and `tests/test_platform_paths.py`. The previously failing coordination-index test plus the new path tests reported 16 passed, exit 0; `tests/test_platform_paths.py` alone 15 passed, exit 0; task-focused perimeter 349 passed, exit 0, 47.56s in isolated HOME/XDG; targeted Ruff and `git diff --check` exit 0. Architect inspected the amended code and confirmed that both durable public functions now pass `user_data_path()` into the platform path boundary. The original complete-suite failure remains recorded and is invalid for this changed code.
2026-12-29: Starting architect-owned complete-suite rerun `/usr/bin/time -p uv run pytest -q` after amendment 2; outcome pending. No review or gate may launch until it passes.
2026-12-29: Architect-owned `/usr/bin/time -p uv run pytest -q` after amendment 2 exited 0: 2286 passed, 2 FastMCP deprecation warnings; pytest 2470.36s, real 2471.93s, user 2384.15s, sys 41.75s. This is the complete suite for the corrected code. Application and test files are frozen; any later change invalidates this suite evidence and requires an architect-owned rerun. Reviews and gates use this evidence and must not rerun repository test suites by default.

## Review launch preparation
2026-12-29: Frozen tracked application/test diff SHA-256 `9e690a3153d4abc42e5383895c6053e9693b93f25fdbf70892b6b16b4b130d4a`; untracked `src/harpia/config/platform_paths.py` SHA-256 `9b9c55d4b51a2cb38d8e6e10e030ac1357ffb32af5406e1b4836009fa2182a4b`, `tests/test_platform_paths.py` SHA-256 `a95cacd71da9ac1ff93c8fc24f7c9bdd5fad50eface4b71053e64822665ab236`. `git diff --check` exit 0. Preexisting context planning modification is outside frozen app/test inventory.
2026-12-29: Live `resolve_reviewer_models` for the exact instance returned semantics `distinct`, project-sourced requested assignments `reviewer=openai/gpt-5.6-luna` and `reviewer-2=mimo/mimo-v2.6-pro`, both materialized status `model_absent`, no drift. Model identities are not attested; no cross-family diversity claim. Harness subagent model parameter may only be set on an explicit user request for those models; awaiting such a request before launching the reviewer pair. Selected gates may begin independently without peer reports.
2026-12-29: Launched operator-authorized independent optional gates after passing suite, harness-default models with identities unattested: `security-reviewer` session `ses_d40c5ac4effemqbq40dtOm8bAN`; `filesystem-reviewer` session `ses_d40c593f9ffeF9ZwuYlC4B984z`; `qa-regression-reviewer` session `ses_d40c57c6bffe6oAnjmicsOviPm`. Each instructed to submit one independent batch and not inspect peers' reports. Outcomes pending.

## Partial review evidence and advisory analysis — operator report request
2026-12-29: `security-reviewer` session `ses_d40c5ac4effemqbq40dtOm8bAN` reported no applicable security findings, matching frozen hashes and no suite rerun; no participant batch or receipt because empty batches were rejected. `filesystem-reviewer` session `ses_d40c593f9ffeF9ZwuYlC4B984z` reported no confirmed applicable findings, matching frozen hashes and no suite rerun; likewise no participant batch or receipt. These conversational assessments are not persisted gate submissions and not claimed as passed gates.
2026-12-29: `qa-regression-reviewer` submitted one Low finding, `QA-PATHS-001`, receipt outcome created, SHA-256 `461a56dfedad3a4c637cc769c84b5963fd29ed6052a31db164d979d96863d80b`. `resume_findings` returned only this actual participant. Participant System One status `no_suspicion_detected`, disposition `consistent`, triage none, alerts none, diagnostics none. Advisory only; no automatic severity or disposition change.
2026-12-29: Canonical advisory `harpia_review_findings` called on the structured finding without participant_id returned overall and per-finding `human_review_required`, diagnostic `finding_malformed`, no alerts, no model; this is not a successful substantive assessment. No correction or promotion performed. The independent reviewer pair was not launched: live-resolved model assignments were presented to the operator for explicit model request required by this harness; pending response. This report is limited to evidence received, not a complete independent review.

## Operator disposition — 2026-12-29
After receiving the partial findings report including Low `QA-PATHS-001`, the operator explicitly directed promotion. Treat the finding as an uncorrected residual accepted for this promotion, not as fixed. The operator was informed that the independent `reviewer` and `reviewer-2` were not launched pending explicit model request; both independent reviews are skipped for this promotion. The selected security and filesystem gates reported no findings conversationally but have no submitted batch; QA submitted its finding. The separate advisory returned `human_review_required`/`finding_malformed`; no substantive advisory success claimed. Run final context-reviewer handoff and validate its diff before `promote_task`.
2026-12-29: Final `context-reviewer` handoff launched in session `ses_d3f9cc17fffeE0GXXRJYjhuHcj` using harness default; model identity unattested. Outcome and architect validation pending.
2026-12-29: Final context-reviewer session `ses_d3f9cc17fffeE0GXXRJYjhuHcj` updated `.harpia/context/current_state.md`, `modules.md`, and `decisions.md`; preserved preexisting `.harpia/context/windows_portability.md` planning changes. Architect inspected the complete three-file context diff against implementation, suite, QA finding and operator disposition. `git diff --check -- .harpia/context` exit 0. Frozen app/test tracked diff and both new-file hashes match the recorded post-suite hashes. No suite was rerun by context reviewer; no native Windows support or review completion is claimed. Final context handoff validated; promotion receipt pending.
