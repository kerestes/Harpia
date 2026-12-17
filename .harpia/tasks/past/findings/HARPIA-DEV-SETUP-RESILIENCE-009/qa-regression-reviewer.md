---
participant_id: qa-regression-reviewer
task_id: HARPIA-DEV-SETUP-RESILIENCE-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 9985d2ce07ec6519fe1a683b077ece8aabdfeb6958c4b73784a776c289299253
findings:
- id: QA-009-001
  level: Medium
  position: 0
  summary: Preview mode matrix does not verify preservation of existing file and index bytes
  cause: The all-combinations preview test starts with absent metadata and index and compares only checkout path names, not file contents.
  impact: The required evidence cannot detect a preview that overwrites existing metadata, native files, or a coordination index without changing their paths, particularly for repair and refresh combinations.
  potential_solution: Add isolated parameterized CLI tests for all check/repair/refresh combinations against seeded valid and repairable metadata, existing changed native and unrelated files, and an existing coordination index; compare byte-exact snapshots before and after each invocation and assert corresponding preview classifications.
  references:
  - .harpia/tasks/current.md:55
  - tests/test_dev_setup.py:264
  - tests/test_dev_setup.py:279
  - tests/test_dev_setup.py:286
  - tests/test_dev_setup.py:478
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-DEV-SETUP-RESILIENCE-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 9985d2ce07ec6519fe1a683b077ece8aabdfeb6958c4b73784a776c289299253

## Finding Medium — QA-009-001

- Level: Medium
- Position: 0
- Summary: Preview mode matrix does not verify preservation of existing file and index bytes
- Cause: The all-combinations preview test starts with absent metadata and index and compares only checkout path names, not file contents.
- Impact: The required evidence cannot detect a preview that overwrites existing metadata, native files, or a coordination index without changing their paths, particularly for repair and refresh combinations.
- Evidence: tests/test_dev_setup.py:264-287 parameterizes all four flag combinations but constructs a fresh checkout, asserts classification absent, compares only sorted relative path names, and asserts that an initially absent index remains absent. Other preview tests exercise selected individual cases, not the complete mode matrix with byte snapshots of existing checkout and index state.
- References:
  - .harpia/tasks/current.md:55
  - tests/test_dev_setup.py:264
  - tests/test_dev_setup.py:279
  - tests/test_dev_setup.py:286
  - tests/test_dev_setup.py:478
- Violated criterion: --check covers all mode combinations with unchanged checkout/index snapshots; text/JSON agree.
- Detail: The matrix demonstrates no new checkout path and no index creation for an absent-metadata checkout. It does not assert preservation of the contents or metadata of existing files, and does not seed an existing index. In-place rewrites leave the relative-path list unchanged, so the test would pass even if a preview modified existing user or coordination data. The separate repair/graph and refresh tests cover some single combinations but do not establish the specified matrix against a populated checkout and index. This is an evidence gap, not a claim that the current implementation actually writes during preview.
- Potential solution: Add isolated parameterized CLI tests for all check/repair/refresh combinations against seeded valid and repairable metadata, existing changed native and unrelated files, and an existing coordination index; compare byte-exact snapshots before and after each invocation and assert corresponding preview classifications.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 352.33615202014334
- Token usage: input: 1682; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.78; probabilities: aligned=0.88, inconsistent=0.01, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.96; margin=0.94; probabilities: evidence_missing=0.96, reachable=0.02, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.01, missing=0.02, unclear=0.0
