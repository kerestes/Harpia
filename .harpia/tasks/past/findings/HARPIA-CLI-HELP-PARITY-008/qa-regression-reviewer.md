---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-HELP-PARITY-008
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 4855eca8eea3561e7c31e11284e53448c1300ef6a009151c7ea138456e5b2098
findings:
- id: QA-001
  level: Medium
  position: 0
  summary: Preview integration tests do not prove that a removal plan is presented or protect removable external artifacts
  cause: The real-entrypoint fixture uses only an unrelated launcher and a registration without a Harpia entry, and checks neither preview output nor repeated invocation.
  impact: The new parity path could silently stop presenting its plan or damage removable external installation references while the new safety tests still pass.
  potential_solution: Use isolated HOME/XDG fixtures containing an exact recognized launcher and a reserved Harpia registration, assert their bytes survive two actual entrypoint previews, and assert output identifies the expected disposable root and removable registration.
  references:
  - tests/test_cli.py:39
  - tests/test_cli.py:61
  - tests/test_cli.py:107
  - src/harpia/install/uninstaller.py:140
  - src/harpia/install/uninstaller.py:235
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-002
  level: Low
  position: 1
  summary: Lifecycle ordering assertion can pass with init in the wrong listing position
  cause: The test searches the entire help text for the first occurrence of each command, rather than restricting the comparison to command listing entries.
  impact: A regression moving init after other lifecycle commands may remain undetected despite the help inventory claiming to cover listing order.
  potential_solution: Extract command names from the rendered command listing, or otherwise identify listing rows independently of introductory examples, then compare their ordered sequence.
  references:
  - tests/test_cli.py:89
  - src/harpia/adapters/cli/app.py:22
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CLI-HELP-PARITY-008
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 4855eca8eea3561e7c31e11284e53448c1300ef6a009151c7ea138456e5b2098

## Finding Medium — QA-001

- Level: Medium
- Position: 0
- Summary: Preview integration tests do not prove that a removal plan is presented or protect removable external artifacts
- Cause: The real-entrypoint fixture uses only an unrelated launcher and a registration without a Harpia entry, and checks neither preview output nor repeated invocation.
- Impact: The new parity path could silently stop presenting its plan or damage removable external installation references while the new safety tests still pass.
- Evidence: tests/test_cli.py:107-143 asserts exit 0, a root sentinel, an unrelated launcher, unrelated registration, and logging, but no preview content. Lines 39-58 likewise check only a managed-root sentinel; lines 61-73 replace the uninstaller with a mock. The real planner distinguishes exact Harpia launchers and reserved Harpia registrations at src/harpia/install/uninstaller.py:140-171, 235-269.
- References:
  - tests/test_cli.py:39
  - tests/test_cli.py:61
  - tests/test_cli.py:107
  - src/harpia/install/uninstaller.py:140
  - src/harpia/install/uninstaller.py:235
- Violated criterion: Acceptance criteria 3 and 4: preview forwards to the planner without removing artifacts and focused behavioral tests exercise isolated preview safety.
- Detail: A CLI implementation that returns success without calling the planner or displaying a plan would pass the real-entrypoint assertions; the separate mocked forwarding test cannot establish what the real planner presents. Likewise a defect that removes only recognized launchers or the reserved Harpia registration would not affect the deliberately unrelated fixture values. The test is also only run once, so it does not demonstrate repeat-preview preservation. This is a coverage and claim limitation, not an assertion that the current implementation actually removes those artifacts.
- Potential solution: Use isolated HOME/XDG fixtures containing an exact recognized launcher and a reserved Harpia registration, assert their bytes survive two actual entrypoint previews, and assert output identifies the expected disposable root and removable registration.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 310.1280310074799
- Token usage: input: 1561; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.65; margin=0.43; probabilities: evidence_missing=0.65, reachable=0.22, unclear=0.04, unreachable=0.09
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — QA-002

- Level: Low
- Position: 1
- Summary: Lifecycle ordering assertion can pass with init in the wrong listing position
- Cause: The test searches the entire help text for the first occurrence of each command, rather than restricting the comparison to command listing entries.
- Impact: A regression moving init after other lifecycle commands may remain undetected despite the help inventory claiming to cover listing order.
- Evidence: tests/test_cli.py:89-94 uses root.index('init'); src/harpia/adapters/cli/app.py:22-24 puts 'harpia init' in the introductory example before the command listing. Therefore the position used for init is the example, not necessarily its listing row.
- References:
  - tests/test_cli.py:89
  - src/harpia/adapters/cli/app.py:22
- Violated criterion: Acceptance criteria 1 and 4: root listing follows the lifecycle and the behavioral help inventory protects it.
- Detail: Because the first occurrence of init belongs to the pre-listing example, swapping the listing's init row with a later command does not move the measured init position. The production implementation currently specifies the intended order; the finding is limited to the regression test's inability to detect a plausible wrong order.
- Potential solution: Extract command names from the rendered command listing, or otherwise identify listing rows independently of introductory examples, then compare their ordered sequence.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 272.24616600142326
- Token usage: input: 1368; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.01, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.61; probabilities: evidence_missing=0.16, reachable=0.77, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.95, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
