---
participant_id: qa-regression-reviewer
task_id: HARPIA-WINDOWS-PORTABILITY-002B
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_13811393e0c642e9a1f1fd8b7a3120b3
submission_sha256: 3a655d05157150d3d4cc72803a541413529bb8e8d86d32e9ee09bf433b93de96
findings:
- id: QA-WIN-002B-001
  level: Low
  position: 0
  summary: Native test does not independently verify the Local AppData location
  cause: The native test derives both expected layout roots from the implementation's own returned paths rather than an independent Local AppData oracle.
  impact: The reported native pass would not detect querying a different valid Windows known folder, leaving the central native path-location acceptance incompletely verified.
  potential_solution: Add a read-only native comparison against an independent known-folder oracle, preserving the no-real-application-write boundary, and rerun the authorized focused native check with recorded results.
  references:
  - tests/test_windows_platform_paths.py:24
  - tests/test_windows_platform_paths.py:125
  - tests/test_windows_platform_paths.py:130
  - tests/test_windows_platform_paths.py:151
  - src/harpia/config/windows_paths.py:13
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-WINDOWS-PORTABILITY-002B
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_13811393e0c642e9a1f1fd8b7a3120b3
- Submission SHA-256: 3a655d05157150d3d4cc72803a541413529bb8e8d86d32e9ee09bf433b93de96

## Finding Low — QA-WIN-002B-001

- Level: Low
- Position: 0
- Summary: Native test does not independently verify the Local AppData location
- Cause: The native test derives both expected layout roots from the implementation's own returned paths rather than an independent Local AppData oracle.
- Impact: The reported native pass would not detect querying a different valid Windows known folder, leaving the central native path-location acceptance incompletely verified.
- Evidence: The native test asserts only that both paths are absolute, that managed equals data.parent / Programs / Harpia, and that data ends in Harpia; public functions and the -S subprocess are then compared against those same implementation-produced values. Other layout tests replace _local_app_data with a synthetic path. A wrong GUID resolving any other absolute known folder would satisfy these checks.
- References:
  - tests/test_windows_platform_paths.py:24
  - tests/test_windows_platform_paths.py:125
  - tests/test_windows_platform_paths.py:130
  - tests/test_windows_platform_paths.py:151
  - src/harpia/config/windows_paths.py:13
- Violated criterion: Managed and durable roots derive from the real Windows Local AppData known location; native Windows focused tests verify actual supported path behavior.
- Detail: The actual Windows API is exercised, but the result is never compared to a separately established Local AppData value. The layout, selector, public wrappers and dependency-light agreement are meaningful checks, yet they all remain green if both roots consistently originate from an incorrect known folder such as Roaming AppData. This is an evidence defect, not an assertion that the current GUID or observed production result is incorrect. Native test queries real user-path metadata but makes no path creation claim.
- Potential solution: Add a read-only native comparison against an independent known-folder oracle, preserving the no-real-application-write boundary, and rerun the authorized focused native check with recorded results.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 2726.6146510010003
- Token usage: input: 1640; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.59; margin=0.27; probabilities: evidence_missing=0.59, reachable=0.32, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
