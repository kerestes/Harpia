---
participant_id: qa-regression-reviewer
task_id: HARPIA-UPDATE-BASE-PYTHON-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: bad12fbe2300c2ef4dcc544380055c992e211aa78e803af106a1d0d6362d1088
findings:
- id: QA-UPDATE-001
  level: Low
  position: 0
  summary: Stable-update success test lost its configuration-preservation assertion
  cause: The new builder-failure test was inserted before an existing assertion, moving that assertion into the failure scenario.
  impact: A successful stable update that damages the existing configuration can now pass this previously protective regression test.
  potential_solution: Restore the config.yml preservation assertion in the successful stable update test, retaining the separate failure-path assertion.
  references:
  - tests/test_install_update_stable.py:108
  - tests/test_install_update_stable.py:114
  - tests/test_install_update_stable.py:131
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-UPDATE-BASE-PYTHON-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: bad12fbe2300c2ef4dcc544380055c992e211aa78e803af106a1d0d6362d1088

## Finding Low — QA-UPDATE-001

- Level: Low
- Position: 0
- Summary: Stable-update success test lost its configuration-preservation assertion
- Cause: The new builder-failure test was inserted before an existing assertion, moving that assertion into the failure scenario.
- Impact: A successful stable update that damages the existing configuration can now pass this previously protective regression test.
- Evidence: The diff moves the existing config.yml equality assertion out of test_gitless_stable_archive_reaches_candidate_promotion; it now executes only after the new BrokenBuilder failure path, where promotion never occurs.
- References:
  - tests/test_install_update_stable.py:108
  - tests/test_install_update_stable.py:114
  - tests/test_install_update_stable.py:131
- Violated criterion: Preserve existing installer behavior, update verification, cleanup and recovery; re-exercise neighboring behavior and preserve pre-existing user data.
- Detail: The successful stable archive test ends after checking the promoted Python. Its former assertion that config.yml remains 'keep: true\n' is now indented under test_stable_builder_failure_cleans_candidate_and_preserves_active. That failure case is useful but cannot detect corruption during successful promotion because BrokenBuilder raises before promotion. This is a confirmed test-evidence regression, not a claim that production currently corrupts configuration.
- Potential solution: Restore the config.yml preservation assertion in the successful stable update test, retaining the separate failure-path assertion.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 260.6128049956169
- Token usage: input: 1497; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.65; margin=0.39; probabilities: aligned=0.65, inconsistent=0.05, insufficient=0.26, unclear=0.04
  - scope_relation: choice=within; dominant_probability=0.82; margin=0.66; probabilities: conflict=0.01, outside=0.16, unclear=0.01, within=0.82
  - reachability: choice=reachable; dominant_probability=0.52; margin=0.16; probabilities: evidence_missing=0.36, reachable=0.52, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.86; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.91, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.77; margin=0.66; probabilities: aligned=0.77, mismatch=0.11, missing=0.1, unclear=0.02
