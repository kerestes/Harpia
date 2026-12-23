---
participant_id: qa-regression-reviewer
task_id: HARPIA-HARNESS-RECONCILE-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 32e6e3fbb7ee231e0de9d92361da583df39ae6f22467403d5e730e95b63a432a
findings:
- id: QA-HARNESS-RECONCILE-001
  level: Medium
  position: 0
  summary: Rollback can report a clean restoration while a newly created non-regular target survives.
  cause: The shared restoration helper treats a non-regular or symlinked target as equivalent to an absent target when the snapshot was absent.
  impact: A failed or interrupted registration can leave partial external state while the result says the previous configuration was restored, misleading the user about recovery and the state to inspect before retry.
  potential_solution: Verify lexical absence using lstat for an originally missing target; if any entry remains, report rollback failure without deleting an unsafe or unknown object. Add an isolated failing-adapter regression that creates a non-regular target and checks the disclosed recovery result and preserved entry.
  references:
  - src/harpia/engine/use_cases/harness_reconcile.py:69
  - src/harpia/install/registration.py:258
  - src/harpia/install/registration.py:275
  - tests/test_harness_reconcile.py:306
  - tests/test_harness_reconcile.py:509
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-HARNESS-RECONCILE-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 32e6e3fbb7ee231e0de9d92361da583df39ae6f22467403d5e730e95b63a432a

## Finding Medium — QA-HARNESS-RECONCILE-001

- Level: Medium
- Position: 0
- Summary: Rollback can report a clean restoration while a newly created non-regular target survives.
- Cause: The shared restoration helper treats a non-regular or symlinked target as equivalent to an absent target when the snapshot was absent.
- Impact: A failed or interrupted registration can leave partial external state while the result says the previous configuration was restored, misleading the user about recovery and the state to inspect before retry.
- Evidence: An isolated custom check under /tmp/opencode/HARPIA-HARNESS-RECONCILE-002 invoked the real _register with a synthetic adapter whose initially absent config target became a directory containing a partial file before the adapter returned failed. _register returned ('registration failed; previous configuration restored', False) while the directory and its content remained. This demonstrates a failure-state classification defect, not that any particular real harness normally creates a directory.
- References:
  - src/harpia/engine/use_cases/harness_reconcile.py:69
  - src/harpia/install/registration.py:258
  - src/harpia/install/registration.py:275
  - tests/test_harness_reconcile.py:306
  - tests/test_harness_reconcile.py:509
- Violated criterion: Per-harness failures and rollback failures must be disclosed with safe retry; failure and partial-completion tests must verify the declared recovery state.
- Detail: _register snapshots a missing path as None, calls the adapter, and delegates unsuccessful registration compensation to _restore_targets. The helper only unlinks a regular, non-symlink target, then maps all other extant types to None during verification. A directory, symlink, or other non-regular entry created during an attempted registration therefore compares equal to the missing snapshot and restoration returns normally. The user receives the explicit previous-configuration-restored message even though the path is still occupied and partial data may remain. The existing failure and interruption tests only create ordinary files, so they cannot distinguish this defective verification. The interrupted-registration path also calls this helper and can similarly omit the rollback-failed diagnostic. The reproduction uses a deliberately synthetic adapter; real-host occurrence is not established.
- Potential solution: Verify lexical absence using lstat for an originally missing target; if any entry remains, report rollback failure without deleting an unsafe or unknown object. Add an isolated failing-adapter regression that creates a non-regular target and checks the disclosed recovery result and preserved entry.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 261.56154599993897
- Token usage: input: 1875; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.88; probabilities: evidence_missing=0.04, reachable=0.92, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
