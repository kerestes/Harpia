---
participant_id: qa-regression-reviewer
task_id: HARPIA-INIT-OPTIONAL-REVIEWER-MODELS
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 7f3dfea231b8b4685f21b502b31130bd4b78ac2359bbc22cbb794953769f7e20
findings:
- id: QA-OPTIONAL-001
  level: Medium
  position: 0
  summary: Public init tests do not verify populated native reviewer models
  cause: The optional-model tests assert live resolver assignments but ignore the separately generated native reviewer fields and materialization status.
  impact: Incorrectly omitted, stale, swapped, or globally sourced native models after init can pass the new acceptance matrix despite violating native materialization semantics.
  potential_solution: Extend the public init matrix to parse both generated native reviewer definitions or assert matched materialized values from show for empty-local global fallback, sole local and distinct two-local selections, including order and local precedence.
  references:
  - tests/test_init_optional_models.py:32
  - tests/test_init_optional_models.py:48
  - tests/test_init_optional_models.py:74
  - tests/test_init_optional_models.py:93
  - tests/test_reviewer_model_resolution.py:336
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-OPTIONAL-002
  level: Low
  position: 1
  summary: Repeatable-option preview and local two-model results lack discriminating assertions
  cause: Preview checks use single-letter substring presence and the only persisted two-option order assertion uses global scope.
  impact: A wrong or incomplete dry-run preview, or reversed two-model local persistence, can pass the added tests despite explicit scope, dry-run, and ordering requirements.
  potential_solution: Use distinctive model identifiers, assert the exact ordered parsed after-value in each scope's preview, and apply two local options and inspect persisted declarations in order; retain the before/after byte checks.
  references:
  - tests/test_cli_models.py:83
  - tests/test_cli_models.py:108
  - tests/test_cli_models.py:121
  - src/harpia/adapters/cli/commands/models.py:143
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INIT-OPTIONAL-REVIEWER-MODELS
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 7f3dfea231b8b4685f21b502b31130bd4b78ac2359bbc22cbb794953769f7e20

## Finding Medium — QA-OPTIONAL-001

- Level: Medium
- Position: 0
- Summary: Public init tests do not verify populated native reviewer models
- Cause: The optional-model tests assert live resolver assignments but ignore the separately generated native reviewer fields and materialization status.
- Impact: Incorrectly omitted, stale, swapped, or globally sourced native models after init can pass the new acceptance matrix despite violating native materialization semantics.
- Evidence: The four public init cases check project.yml and the models show reviewer model fields at tests/test_init_optional_models.py:32-52; the only native-file assertion at lines 74-76 covers both sources empty. The two-global and two-local summary cases at lines 93-131 do not inspect native files. Resolver tests separately construct materialization fixtures rather than exercising this init path.
- References:
  - tests/test_init_optional_models.py:32
  - tests/test_init_optional_models.py:48
  - tests/test_init_optional_models.py:74
  - tests/test_init_optional_models.py:93
  - tests/test_reviewer_model_resolution.py:336
- Violated criterion: Existing local/global fallback and native materialization semantics remain unchanged and verified through public flows and resolver tests.
- Detail: The show model property is the live assignment, not the native artifact; materialized_model and materialized_status are distinct. Consequently a defect in passing the selected list into init materialization would not be detected by these public cases, even though saved configuration and live resolution remain correct. Existing separate drift tests create their own files and cannot prove the init wiring. No actual product malfunction is asserted.
- Potential solution: Extend the public init matrix to parse both generated native reviewer definitions or assert matched materialized values from show for empty-local global fallback, sole local and distinct two-local selections, including order and local precedence.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 325.8406829991145
- Token usage: input: 1544; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.77; probabilities: aligned=0.87, inconsistent=0.02, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.62; margin=0.31; probabilities: evidence_missing=0.31, reachable=0.62, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.01, missing=0.02, unclear=0.0

## Finding Low — QA-OPTIONAL-002

- Level: Low
- Position: 1
- Summary: Repeatable-option preview and local two-model results lack discriminating assertions
- Cause: Preview checks use single-letter substring presence and the only persisted two-option order assertion uses global scope.
- Impact: A wrong or incomplete dry-run preview, or reversed two-model local persistence, can pass the added tests despite explicit scope, dry-run, and ordering requirements.
- Evidence: tests/test_cli_models.py:109-113 checks only that a and b occur somewhere in the entire preview output; those characters also occur in ordinary preview labels. Lines 121-125 apply only one local model, while lines 83-91 verify two-model order only globally.
- References:
  - tests/test_cli_models.py:83
  - tests/test_cli_models.py:108
  - tests/test_cli_models.py:121
  - src/harpia/adapters/cli/commands/models.py:143
- Violated criterion: Repeatable --model works for both scopes and dry-run, preserves order, and focused tests cover flows and CLI parser.
- Detail: The byte snapshots do verify no config write, but do not establish that the ordered requested list appears as the proposed after-value. The two-option local path is not observed after an actual write by this test, so an implementation applying a reversed or truncated local list could satisfy it. This is a test-evidence gap, not an observed production failure.
- Potential solution: Use distinctive model identifiers, assert the exact ordered parsed after-value in each scope's preview, and apply two local options and inspect persisted declarations in order; retain the before/after byte checks.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 239.8322079970967
- Token usage: input: 1496; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.77; probabilities: aligned=0.88, inconsistent=0.01, insufficient=0.11, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=evidence_missing; dominant_probability=0.76; margin=0.55; probabilities: evidence_missing=0.76, reachable=0.21, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
