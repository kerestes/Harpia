---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-HARNESS-003
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 7a7c93087faa3191ac3586e180d26e648170b44f730b6c99f99af55f50c5caa9
findings:
- id: QA-HARNESS-001
  level: High
  position: 0
  summary: Safety and privacy regression checks are skipped despite the task's explicit restriction
  cause: Broad downstream skip markers suppress safety-specific assertions along with harness-dependent functionality.
  impact: The successful suite result no longer exercises important previously protected symlink, rollback, read-only and redaction behaviors; regressions can go undetected until reconciliation.
  potential_solution: Retain or adapt isolated safety tests to exercise the still-supported lower-level boundaries using synthetic configuration, or obtain an explicit operator disposition for each unavoidable safety-check bypass and track restoration before merge.
  references:
  - .harpia/tasks/current.md:55
  - .harpia/tasks/current.md:65
  - tests/test_skill_binding_mcp.py:347
  - tests/test_skill_binding_mcp.py:453
  - tests/test_diagnostics.py:258
  - tests/test_diagnostics.py:282
  - tests/test_cli_models.py:201
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-HARNESS-002
  level: Medium
  position: 1
  summary: A non-OS registration exception aborts before remaining compatible harnesses are attempted
  cause: The reusable registration loop restores and re-raises every Exception other than OSError instead of recording a failed registration and continuing.
  impact: One adapter raising a runtime or parsing exception prevents later available harnesses from registering, and the installer rolls back even if another harness could have succeeded.
  potential_solution: After successful restoration, convert expected adapter-level failures into sanitized failed outcomes and attempt remaining adapters; add a two-adapter test in which a non-OSError failure precedes a real observable successful registration, as well as a separate incomplete-rollback test.
  references:
  - src/harpia/install/registration.py:57
  - src/harpia/install/registration.py:70
  - tests/test_harness_detection_install.py:299
  - tests/test_harness_detection_install.py:370
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-HARNESS-003
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 7a7c93087faa3191ac3586e180d26e648170b44f730b6c99f99af55f50c5caa9

## Finding High — QA-HARNESS-001

- Level: High
- Position: 0
- Summary: Safety and privacy regression checks are skipped despite the task's explicit restriction
- Cause: Broad downstream skip markers suppress safety-specific assertions along with harness-dependent functionality.
- Impact: The successful suite result no longer exercises important previously protected symlink, rollback, read-only and redaction behaviors; regressions can go undetected until reconciliation.
- Evidence: The active task explicitly says not to silently skip security and safety checks. The recorded suite reports 116 skips; tests/test_skill_binding_mcp.py skips symlink-target and incomplete-rollback tests, tests/test_diagnostics.py skips URL credential redaction and read-only reconciliation, and tests/test_cli_models.py skips URL-shaped model secret redaction. The task discloses these gaps, but disclosure does not itself execute or preserve the checks.
- References:
  - .harpia/tasks/current.md:55
  - .harpia/tasks/current.md:65
  - tests/test_skill_binding_mcp.py:347
  - tests/test_skill_binding_mcp.py:453
  - tests/test_diagnostics.py:258
  - tests/test_diagnostics.py:282
  - tests/test_cli_models.py:201
- Violated criterion: The operator permits affected downstream skips but explicitly prohibits obscuring security and safety checks; regression verification must distinguish missing evidence from passes.
- Detail: The operator authorized intermediate workflow breakage and skips and requires later restoration, so the count alone is not a finding. However these specific safety checks are disabled and their assertions cannot guard the still-shipped shared code. The architect appropriately identified the gaps and did not claim they passed. The current task does not identify replacement tests establishing these same assertions, and the blanket skip reason does not establish that each safety property requires the removed global harness.
- Potential solution: Retain or adapt isolated safety tests to exercise the still-supported lower-level boundaries using synthetic configuration, or obtain an explicit operator disposition for each unavoidable safety-check bypass and track restoration before merge.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 173.04722300013964
- Token usage: input: 1587; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.8; margin=0.66; probabilities: aligned=0.8, inconsistent=0.05, insufficient=0.14, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.5; margin=0.16; probabilities: conflict=0.14, outside=0.34, unclear=0.02, within=0.5
  - reachability: choice=reachable; dominant_probability=0.55; margin=0.28; probabilities: evidence_missing=0.27, reachable=0.55, unclear=0.1, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.7; margin=0.54; probabilities: defensive_only=0.12, overengineering=0.01, proportionate=0.7, scope_expansion=0.16, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.75; margin=0.57; probabilities: aligned=0.75, mismatch=0.18, missing=0.06, unclear=0.01

## Finding Medium — QA-HARNESS-002

- Level: Medium
- Position: 1
- Summary: A non-OS registration exception aborts before remaining compatible harnesses are attempted
- Cause: The reusable registration loop restores and re-raises every Exception other than OSError instead of recording a failed registration and continuing.
- Impact: One adapter raising a runtime or parsing exception prevents later available harnesses from registering, and the installer rolls back even if another harness could have succeeded.
- Evidence: register_harnesses handles OSError as a failed outcome and continues, but lines 70-72 re-raise all other exceptions. The added test test_registration_exception_restores_prior_state explicitly expects RuntimeError to propagate and tests only a single adapter, while the subsequent multi-adapter continuation test covers OSError only.
- References:
  - src/harpia/install/registration.py:57
  - src/harpia/install/registration.py:70
  - tests/test_harness_detection_install.py:299
  - tests/test_harness_detection_install.py:370
- Violated criterion: Register in all detected compatible harnesses, report registration failures, and proceed if at least one registration succeeds.
- Detail: A two-adapter mapping whose first adapter writes partially and raises RuntimeError never invokes the second adapter; after per-target restoration the exception exits the loop and the outer installer rolls back. The existing test proves restoration but also encodes abort behavior rather than asserting the task's partial-success outcome. This finding concerns ordinary Exception instances, not KeyboardInterrupt or process termination; incomplete restoration must remain a hard failure.
- Potential solution: After successful restoration, convert expected adapter-level failures into sanitized failed outcomes and attempt remaining adapters; add a two-adapter test in which a non-OSError failure precedes a real observable successful registration, as well as a separate incomplete-rollback test.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 211.70686099958402
- Token usage: input: 1562; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.84; probabilities: aligned=0.9, inconsistent=0.03, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.01, outside=0.0, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.74; margin=0.53; probabilities: evidence_missing=0.21, reachable=0.74, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0
