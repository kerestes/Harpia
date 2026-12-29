---
participant_id: qa-regression-reviewer
task_id: HARPIA-WINDOWS-PORTABILITY-002A
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_13811393e0c642e9a1f1fd8b7a3120b3
submission_sha256: 461a56dfedad3a4c637cc769c84b5963fd29ed6052a31db164d979d96863d80b
findings:
- id: QA-PATHS-001
  level: Low
  position: 0
  summary: Lifecycle tests do not distinguish shared interpreter-path routing from hard-coded Linux paths
  cause: The focused lifecycle fixtures and assertions use the same Linux paths that the new boundary returns, while substituted-path tests exercise registration and config artifacts but not the interpreter lifecycle.
  impact: A consumer can regress to a hard-coded interpreter path and the existing Linux lifecycle tests still pass, leaving the central interface migration and cross-stage agreement insufficiently protected.
  potential_solution: Add isolated synthetic lifecycle tests with an alternate interpreter layout supplied through the shared boundary, asserting the interpreter used for candidate verification and post-promotion verification and preservation on a forced failure; similarly cover the stage/continuation boundary where practical. Keep existing default Linux tests to verify compatibility.
  references:
  - tests/test_platform_paths.py:7
  - tests/test_platform_paths.py:31
  - tests/test_platform_paths.py:131
  - tests/test_install_update.py:242
  - tests/test_install_update.py:285
  - src/harpia/install/updater.py:568
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-WINDOWS-PORTABILITY-002A
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_13811393e0c642e9a1f1fd8b7a3120b3
- Submission SHA-256: 461a56dfedad3a4c637cc769c84b5963fd29ed6052a31db164d979d96863d80b

## Finding Low — QA-PATHS-001

- Level: Low
- Position: 0
- Summary: Lifecycle tests do not distinguish shared interpreter-path routing from hard-coded Linux paths
- Cause: The focused lifecycle fixtures and assertions use the same Linux paths that the new boundary returns, while substituted-path tests exercise registration and config artifacts but not the interpreter lifecycle.
- Impact: A consumer can regress to a hard-coded interpreter path and the existing Linux lifecycle tests still pass, leaving the central interface migration and cross-stage agreement insufficiently protected.
- Evidence: The new path tests at tests/test_platform_paths.py:7-20 check the selector directly; lines 31-40 substitute only config and inspect private artifact lists; lines 131-272 substitute external launcher paths for registration. In contrast tests/test_install_update.py:242-267 and 285-316 use and assert literal .venv/bin/python for candidate promotion and recovery. The updater now routes these through the interface at src/harpia/install/updater.py:470-474, 568-580, 645-648. Replacing these calls with the previous literal Linux expressions would leave those default-layout assertions unchanged.
- References:
  - tests/test_platform_paths.py:7
  - tests/test_platform_paths.py:31
  - tests/test_platform_paths.py:131
  - tests/test_install_update.py:242
  - tests/test_install_update.py:285
  - src/harpia/install/updater.py:568
- Violated criterion: The approved consumers use the shared interface for in-scope path construction; creation, validation, registration, recognition, rollback and removal agree on launcher/interpreter paths; focused regression tests cover affected contracts and lifecycle consumers.
- Detail: The existing lifecycle cases are valuable evidence of Linux default behavior, including success and restoration, but do not distinguish a migrated interpreter consumer from the old hard-coded implementation because both produce identical Linux paths. The only substituted staging/continuation test checks config paths through private artifact-list helpers, not interpreter creation, candidate checks, promotion or recovery. Registration's alternate-path tests cover external launchers, not interpreter lifecycle wiring. Therefore the successful full suite cannot by itself substantiate interface use across these lifecycle steps; this is a regression-evidence gap, not an observed Linux runtime failure or a demand for Windows support.
- Potential solution: Add isolated synthetic lifecycle tests with an alternate interpreter layout supplied through the shared boundary, asserting the interpreter used for candidate verification and post-promotion verification and preservation on a forced failure; similarly cover the stage/continuation boundary where practical. Keep existing default Linux tests to verify compatibility.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 348.7346050023916
- Token usage: input: 1784; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.51; margin=0.09; probabilities: evidence_missing=0.42, reachable=0.51, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
