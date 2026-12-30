---
signature_version: 2
task_id: HARPIA-UPDATE-BASE-PYTHON-001
kind: standard
status: promoted
date: '2026-12-30'
module: installer
objective: Fix managed virtual environment creation when the installed copied Python
  has an unavailable base executable while preserving portability boundaries.
scope_summary: Resolve and validate an installation-associated base interpreter, build
  copied virtual environments, improve update diagnostics, and verify an initial recovery
  path in isolation.
keywords:
- portability
- python
- recovery
- update
- venv
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Corrected managed base Python venv creation and update diagnostics;
  restored stable-update configuration test; operator accepted low-priority R2-BASE-001
  fallback limitation and explicitly bypassed missing reviewer and renewed independent
  review of a narrow post-review test edit.
verification_summary: 'Architect suite exit 0: 2300 passed, 1 native-Windows skip,
  716 warnings; focused restored test 48 passed; Ruff, mypy and diff checks passed
  with timing limitations recorded; final context reviewed. Native Windows and real
  install.sh recovery remain unverified.'
source_path: null
---

# Managed base Python update correction

## Authorization and decisions

The operator authorized the canonical cycle on 2026-12-30 for the latest implementation proposal and both final open-question recommendations. Earlier future-card claims of prior approval and its conflicting technical details are superseded by this task and the conversation. Resolve only candidates associated with the current installation; do not discover unrelated interpreters through PATH. Validate actual major/minor before use. Verify an initial application/reinstallation route in isolation and document actual limitations; never mutate the operator's installed Harpia without separate authorization.

## Scope

Fix LocalVenvBuilder creation of copied candidate environments when the current managed venv has a missing sys._base_executable. Use a validated associated base interpreter with argv-only subprocess invocation of Python's venv module, preserving copies and pip. Preserve VenvBuilder interface, existing installer behavior, update verification, cleanup and recovery. Produce actionable bounded errors and prevent duplicated update prefix. Respect platform boundaries without claiming native Windows support; do not add hardcoded Linux assumptions to new logic. Confirm the supported initial recovery/reinstall path with isolated fixtures and document evidence or limitations. No arbitrary PATH fallback, system package installation, real user installation changes, Windows lifecycle implementation, release changes, or unrelated refactoring.

## Permitted files

- src/harpia/install/installer.py
- src/harpia/install/updater.py
- tests/test_install_local_venv_builder.py (new)
- tests/test_install_update.py
- tests/test_install_update_stable.py
- tests/test_install_real.py
- docs/installation.md only for evidenced initial recovery instructions and limitations.
- .harpia/context/** only by final context reviewer.

## Acceptance criteria

- A real copied managed-venv regression with a missing base executable creates a functional candidate with matching actual Python major/minor and pip, without requiring /usr/bin/python.
- A valid system interpreter continues to work; candidates are associated with the existing installation and actually probed for major/minor; missing, incompatible, invalid or failing candidates fail closed with actionable bounded diagnostics. Do not select unrelated interpreters from PATH.
- No shell execution or process-global interpreter mutation; existing copied-venv and VenvBuilder contracts remain intact. Child import-path overrides are cleared; platform-shaped tests do not claim native Windows support.
- Both update source modes retain existing failure cleanup and preserve the active venv before promotion; builder errors print the update prefix once.
- Verify an initial recovery/reinstallation route using an isolated installation and local fixtures if feasible; document exact commands, results, safety boundaries and any blocker. No actual user installation modification.
- Relevant tests and complete suite pass; record any limitation rather than presenting simulated Windows as native evidence.

## Verification

Implementer focused perimeter: `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_install_local_venv_builder.py tests/test_install_real.py tests/test_install_update.py tests/test_install_update_stable.py -q` and isolated recovery evidence. Do not run full suite.

Architect full-suite hard gate: `uv run --frozen --python /usr/bin/python3.11 pytest -q` exactly once before review; rerun after application/test changes. Supplemental architect checks: `uv run --frozen --python /usr/bin/python3.11 ruff check src tests`, `uv run --frozen --python /usr/bin/python3.11 mypy`, `git diff --check`.

## Roles and risks

Implementer: backend-developer. Independent reviewers: reviewer and reviewer-2; optional gates selected by MCP; final context-reviewer before promotion. Preserve unverified Windows lifecycle and subprocess concurrency limitations; avoid unsupported assurance about interpreter provenance or system recovery. Report if isolated initial recovery cannot be established within scope. No bypass authorized.

## Gate selection — 2026-12-30

Harpia MCP select_gates returned status selected: yes: qa-regression-reviewer, filesystem-reviewer, security-reviewer; no: http-api-reviewer, mcp-protocol-reviewer, dba-reviewer, screen-design-reviewer, system-design-reviewer, auth-and-secrets-reviewer, cli-reviewer, performance-reviewer, concurrency-reviewer, observability-reviewer. No unclear answers. The receipt reported operator_confirmation_required=false; the architect's governing three-gate rule nevertheless requires operator choice before launching. Selected set pending operator choice. No implementation or review delegated.

Operator decision 2026-12-30: authorize all three suggested optional gates: qa-regression-reviewer, filesystem-reviewer, security-reviewer. Gates launch only after the architect-owned suite passes.

## Implementation triage and perimeter evidence

2026-12-30: implementation_triage returned not_evaluable, diagnostic missing_objectives; not successful triage or evidence. Manual comparison: implementer reports scoped builder and updater changes, tests for real copied venv, both update modes, isolated fixture reinstall and documentation. Architect inspected git diff and file list; detailed correctness remains subject to suite and independent reviews. Implementer reports 124 focused tests passed, targeted Ruff and git diff --check passed; local checkout .venv was recreated by uv; no managed user install changed. Isolated recovery does not test install.sh, real harness, clean machine, or native Windows.

## Architect complete-suite hard gate — 2026-12-30

Command: `uv run --frozen --python /usr/bin/python3.11 pytest -q`, run via `/usr/bin/time -p`; exit 1; real 1271.93 s; 3 failed, 2296 passed, 1 skipped, 716 warnings. Full output: `/tmp/opencode/harpia-update-suite.log`. Warnings include anyio Python 3.11 Future.cancel deprecations and FastMCP schema deprecations. Failed: `tests/test_coordination_index.py::test_oversized_integer_schema_version_loads_index_corrupt` (expected index_corrupt, got unsupported_schema_version); `tests/test_remote_installation.py::test_remote_real_install_apply_reaches_terminal_activity[False-y]` and `[True-y]` (fixture monkeypatches venv.EnvBuilder.create and expects synthetic venv failure; new builder uses subprocess and no longer triggers fixture hook). Causality of the coordination-index mismatch is not established. Remote installation tests and coordination-index tests/code are outside the approved file whitelist; no assumption of pre-existing status. Suite gate failed; no reviewers or gates launched, no corrective changes made. Operator disposition is required before work outside the perimeter.

## Operator-authorized pre-review correction amendment — 2026-12-30

The operator explicitly directed analysis of all three complete-suite failures, append to this task and relaunch the same developer. This is an explicit override expanding the original task perimeter to include `tests/test_remote_installation.py`, `tests/test_coordination_index.py`, and `src/harpia/config/coordination_index.py` only if necessary to address these failures; do not broaden further. No review or gate was skipped or launched; the failed suite remains recorded and is invalid for any subsequently changed code.

Evidence: two remote PTY tests inject `sitecustomize.py` that patches `venv.EnvBuilder.create` in the parent and expect `synthetic venv failure`. The new argv-only isolated venv subprocess no longer runs that parent patch, and execution advances into wheel preparation instead; the fixture archive lacks README.md and package preparation fails. Restore deterministic isolated failure injection at the appropriate new creation boundary while preserving PTY, consent, cleanup, no real install/network and terminal assertions; do not weaken behavior or production isolation just to make the test pass.

The coordination failure is independent of files changed so far: the full-suite Python `/usr/bin/python3.11` reports 3.11.0rc1 and has no `sys.get_int_max_str_digits`; PyYAML successfully parses the 5000-digit integer. Loader therefore reports `unsupported_schema_version`, whereas the test assumes integer parsing fails and expects `index_corrupt`. The architect reproduced with `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_coordination_index.py::test_oversized_integer_schema_version_loads_index_corrupt -q` (exit 1) and observed parser behavior directly. Fix the test's environment-dependent assumption in a deterministic way preserving and testing both existing parse-failure and unsupported-schema behavior, retaining preservation/no-write checks; do not invent a new integer-size limit or alter production contracts merely to satisfy the test. If evidence shows a real production defect requiring a contract change, stop and report before changing behavior.

Permitted correction files: original whitelist plus `tests/test_remote_installation.py`, `tests/test_coordination_index.py`, `src/harpia/config/coordination_index.py` solely if needed as above. Focused verification: `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_remote_installation.py tests/test_coordination_index.py tests/test_install_local_venv_builder.py tests/test_install_real.py tests/test_install_update.py tests/test_install_update_stable.py -q` and relevant lint. Implementer must not run full suite. Architect must rerun the previously declared complete suite after any application/test modification before review; prior suite evidence is invalid for changed code. Retain all prior task entries and evidence. Read the entire task and implement only this amendment.

## Amendment delivery and focused verification

Implementer reports only tests/test_remote_installation.py and tests/test_coordination_index.py changed for the amendment. Exact focused command from amendment passed 237 tests in 45.47s; targeted Ruff and git diff --check passed. Architect inspected the diff: PTY failure injection targets the isolated venv subprocess, and index test covers injected parser failure and actual parsed unsupported large schema while checking preservation. No production changes in the amendment. Previous full-suite result is invalid for changed tests.

## Architect complete-suite rerun and static checks — 2026-12-30

`uv run --frozen --python /usr/bin/python3.11 pytest -q`: exit 0; 2300 passed, 1 skipped, 716 warnings; 1234.24s pytest / 1235.19s wall. Warnings include anyio Future.cancel deprecations and FastMCP schema deprecations; full log `/tmp/opencode/harpia-update-suite-rerun.log`. No application/test changes after this suite.

Supplemental `uv run --frozen --python /usr/bin/python3.11 ruff check src tests`: exit 1, three findings in unchanged outside-perimeter files `src/harpia/config/paths.py` and `tests/test_windows_platform_paths.py`. `uv run --frozen --python /usr/bin/python3.11 mypy`: exit 1, two ctypes.WinDLL attr-defined errors in unchanged `src/harpia/config/windows_paths.py` (146 files checked). `git diff --check`: exit 0. No claim these checks passed or that prior baseline execution was observed. Reviewers should assess impact and operator disposition.

## Operator-authorized static-check correction — 2026-12-30

Operator explicitly authorized correcting the three Ruff findings and two mypy findings in the previously unchanged Windows portability files, with architect direct edits permitted only for formatting. This expands permitted files narrowly to `src/harpia/config/paths.py`, `tests/test_windows_platform_paths.py`, and `src/harpia/config/windows_paths.py`; this is an explicit process/perimeter override. Architect will fix Ruff-only import order and line length directly; backend-developer remains responsible for the mypy correction, which is not mere formatting. Preserve Windows runtime behavior and failure semantics; do not claim native Windows proof. The previous passing suite is invalid after any application/test modification; architect must rerun the complete suite before review. No reviewers/gates have launched.

The 1 skipped test was confirmed with `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_windows_platform_paths.py -q -rs`: 7 passed, 1 skipped (`requires native Windows`). Of 716 suite warnings, 714 are repeated AnyIO deprecation warnings (Task.cancel and Future.cancel; 357 each), and 2 are FastMCP deprecated schema-property access in tests. No warning remediation was authorized or claimed.

Architect direct formatting override applied: reordered imports in `src/harpia/config/paths.py` and `tests/test_windows_platform_paths.py`, split one long adjacent string in the latter without changing the resulting string. Focused Ruff on both files exit 0; `git diff --check` exit 0. No review or implementation validation bypass implied; full-suite rerun remains required.

Backend-developer amendment: resolve the two mypy `ctypes.WinDLL` attr-defined diagnostics in `src/harpia/config/windows_paths.py` without weakening runtime platform or error behavior. Implement only this mypy correction, keep changes limited to that file and, if needed, `tests/test_windows_platform_paths.py`; run focused `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_windows_platform_paths.py -q -rs`, `uv run --frozen --python /usr/bin/python3.11 ruff check src tests`, `uv run --frozen --python /usr/bin/python3.11 mypy` and `git diff --check`. Do not run full suite; architect reruns it after changes. Report native Windows testing unavailable if applicable.

Static-check amendment delivery: developer reports narrowly scoped `attr-defined` mypy suppressions on two Windows-only ctypes.WinDLL references, no runtime behavior change; focused Windows paths tests 7 passed, 1 skipped (native Windows required), repository Ruff passed, mypy passed 146 files, git diff --check passed. Architect inspected the diff. Prior full-suite evidence invalidated by subsequent changes; rerun required.

## Final architect verification after static-check amendment

`uv run --frozen --python /usr/bin/python3.11 pytest -q`: exit 0; 2300 passed, 1 skipped (native Windows), 716 warnings; 1261.09s pytest / 1262.12s wall; log `/tmp/opencode/harpia-update-suite-static-rerun.log`. Architect independently ran `uv run --frozen --python /usr/bin/python3.11 ruff check src tests` exit 0; `uv run --frozen --python /usr/bin/python3.11 mypy` exit 0 (146 files); `git diff --check` exit 0. No application/test changes after suite. Previously resolved reviewer slots both request mimo/mimo-v2.6-pro from project, shared semantics, materialized matched; launch is pending explicit model request required by the harness. Identity remains unattested until harness evidence, and no family diversity claim is possible.

## Reviewer model operator override — 2026-12-30

Operator explicitly requested reviewer=mimo/mimo-v2.6-pro and reviewer-2=openai/gpt-5.6-luna for this review only, overriding the live resolver's shared project assignment mimo/mimo-v2.6-pro for both slots (both materialized matched). Both requested model IDs were found active in the harness model catalog. Requested models are not attested by launch metadata; do not claim cross-family review based solely on requests. No reviewer or gate is skipped. Independent initial reports must remain isolated.

Review submission limitation: security-reviewer completed an independent review and reported no applicable security finding, but its attempted empty participant batch was rejected; no MCP report receipt exists for this participant. This is a missing persisted submission, not an accepted or fabricated report. Native Windows and interpreter provenance remain limitations.

Review submission limitation: filesystem-reviewer reported no confirmed filesystem finding but did not submit an MCP findings batch because empty batches are rejected. No participant report receipt exists; review is reported separately, not fabricated. Native Windows, concurrent writers and crash-durable recovery remain unverified.

Reviewer submission failure: reviewer launched requesting mimo/mimo-v2.6-pro (session ses_d386dbdcaffexo6QOZn01rMnuv), harness returned `quota exhausted`; no completed review or MCP submission. Requested model unattested. Reviewer-2 submitted a batch; QA submitted a batch. Await operator decision on reviewer relaunch or explicitly bypassing the missing independent review; do not fabricate completion.

Operator decision 2026-12-30: explicitly bypass the missing independent `reviewer` review following mimo quota exhaustion. This bypass applies only to reviewer; no completed report or model attestation is claimed. reviewer-2 and selected optional gates were not bypassed. Operator requests complete findings report and disposition analysis; no correction or promotion authorized.

## Consolidation and advisory — 2026-12-30

resume_findings returned two present participants, QA and reviewer-2, each with one Low finding. Security and filesystem reported no findings but no persisted batches because empty batches were rejected; reviewer was explicitly bypassed after quota exhaustion. QA-UPDATE-001: confirmed test success-path config assertion absent and moved to separate failure test. R2-BASE-001: confirmed nonzero first candidate immediately raises instead of trying later associated candidate; practical occurrence and safe retry/cleanup need assessment. Neither finding corrected or accepted yet.

Canonical advisory `harpia_review_findings` on the two consolidated structured findings returned `human_review_required` for both, diagnostics `finding_malformed`, empty alerts/dimensions; this is not a successful advisory judgment. Participant submission System One metadata separately reports consistent/no_suspicion_detected with no triage tags for both. Advisory does not alter severity or disposition. Await operator decision; no promotion or correction authorized by report request.

## Operator disposition and direct test-only override — 2026-12-30

Operator accepts R2-BASE-001 as residual low-priority risk, considering the exceptional fallback scenario disproportionate for this cycle; no production fix or claim of resolution. Operator directs architect to correct QA-UPDATE-001 directly in this same cycle if simple, and then promote. This explicitly overrides the normal post-review corrective-cycle separation and skips implementer delegation and renewed independent reviews for this narrow test-only assertion restoration; existing submitted reviews predate the change. Scope: add back the config.yml preservation assertion in the successful stable update test, retaining the failure assertion. Prior full-suite evidence becomes invalid for the changed tests; architect must rerun the declared complete suite before promotion, with focused verification and final context handoff. No other findings corrected, and no skipped review is represented as performed.

Architect restored the successful stable update's original config.yml preservation assertion in `tests/test_install_update_stable.py`, preserving the separate failure-path assertion. Focused `uv run --frozen --python /usr/bin/python3.11 pytest tests/test_install_update_stable.py -q`: exit 0, 48 passed. `uv run --frozen --python /usr/bin/python3.11 ruff check tests/test_install_update_stable.py`: exit 0. `git diff --check`: exit 0. Operator bypassed renewed independent review of this narrow test edit; full suite remains required.

## Final architect suite after direct test correction

`uv run --frozen --python /usr/bin/python3.11 pytest -q`: exit 0; 2300 passed, 1 skipped (native Windows), 716 warnings; 1524.93s pytest, 1525.92s wall; log `/tmp/opencode/harpia-update-suite-final-test-edit.log`. Earlier full Ruff and mypy passed before the test-only assertion addition; focused Ruff and diff check passed after it. No independent review repeated for the direct edit per operator override. QA-UPDATE-001 corrected by restoring test assertion and verified focused/full suite; R2-BASE-001 accepted as residual, not corrected. Awaiting final context handoff and promotion receipt.

## Final context handoff

context-reviewer updated `.harpia/context/current_state.md`, `installation.md`, `decisions.md`, and `decisions_installation.md` to reflect implemented builder, isolated recovery limitations and operator-accepted R2-BASE-001. Architect inspected the context diff against implementation and task decisions; `git diff --check -- .harpia/context` exit 0. No suite rerun by reviewer. Operator authorized direct test correction and bypassed renewed independent review of that edit; separate primary reviewer was explicitly bypassed after quota exhaustion. Windows native behavior, clean-machine install.sh recovery and real harness remain unverified. Context handoff complete; no promotion is claimed until receipt.
